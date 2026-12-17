(function (global) {
  'use strict';

  var Atlas = global.ReussAtlas = global.ReussAtlas || {};

  var DEFAULT_BOUNDS = [[50.34, 11.43], [50.99, 12.17]];

  function cssVar(name, fallback) {
    var v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return v || fallback;
  }

  function isDark() {
    var explicit = document.documentElement.getAttribute('data-theme');
    if (explicit === 'dark') return true;
    if (explicit === 'light') return false;
    return !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
  }

  function elevationColor(props) {
    var p = props || {};
    var val = p.elev_min != null ? Number(p.elev_min)
      : p.min_m != null ? Number(p.min_m)
      : p.elevation != null ? Number(p.elevation)
      : p.band_index != null ? Number(p.band_index) * 100 + 200
      : 200;
    if (val >= 700) return cssVar('--elev-5', '#b7a585');
    if (val >= 600) return cssVar('--elev-4', '#c5b698');
    if (val >= 500) return cssVar('--elev-3', '#d1c6ab');
    if (val >= 400) return cssVar('--elev-2', '#ddd3bc');
    if (val >= 300) return cssVar('--elev-1', '#e7decb');
    return cssVar('--elev-0', '#efe8da');
  }

  function districtColor(name) {
    var s = String(name || '').toLowerCase();
    if (s.indexOf('gera') >= 0) return cssVar('--dist-gera', '#b8766c');
    if (s.indexOf('schleiz') >= 0) return cssVar('--dist-schleiz', '#b89b4e');
    if (s.indexOf('lobenstein') >= 0 || s.indexOf('ebersdorf') >= 0) return cssVar('--dist-lobenstein', '#749163');
    return cssVar('--rule-strong', '#bdb09a');
  }

  function centroidOfFeature(feature) {
    if (!feature || !feature.geometry) return null;
    var g = feature.geometry;
    var rings = g.type === 'Polygon' ? [g.coordinates[0]]
      : g.type === 'MultiPolygon' ? g.coordinates.map(function (p) { return p[0]; })
      : [];
    if (!rings.length) return null;
    var best = rings[0];
    rings.forEach(function (r) { if (r.length > best.length) best = r; });
    var sumLat = 0, sumLon = 0;
    best.forEach(function (pt) { sumLon += pt[0]; sumLat += pt[1]; });
    return [sumLat / best.length, sumLon / best.length];
  }

  function midpointOfLine(feature, ratio) {
    if (!feature || !feature.geometry) return null;
    var g = feature.geometry;
    var pts = g.type === 'LineString' ? g.coordinates
      : (g.type === 'MultiLineString' && g.coordinates.length ? g.coordinates[Math.floor(g.coordinates.length / 2)] : []);
    if (!pts.length) return null;
    var r = ratio != null ? ratio : 0.5;
    var idx = Math.max(0, Math.min(pts.length - 1, Math.floor(pts.length * r)));
    var pt = pts[idx];
    return [pt[1], pt[0]];
  }

  var DISTRICT_LABEL_POS = {
    'Gera': [50.938, 12.11],
    'Schleiz': [50.625, 11.87],
    'Lobenstein-Ebersdorf': [50.422, 11.55]
  };

  var RIVER_LABEL_RATIO = {
    'Wisenta': 0.25,
    'Wettera': 0.72,
    'Weiße Elster': 0.18,
    'Saale': 0.58,
    'Sormitz': 0.45
  };

  function createEngine(containerId, onOfflineNotice) {
    var map = L.map(containerId, {
      zoomControl: false,
      zoomSnap: 0.25,
      zoomDelta: 0.5,
      minZoom: 8,
      maxZoom: 16,
      preferCanvas: true
    });

    map.createPane('reliefPane').style.zIndex = 210;
    map.createPane('territoryPane').style.zIndex = 230;
    map.createPane('waterPane').style.zIndex = 250;
    map.createPane('railPane').style.zIndex = 270;
    map.createPane('basePlacePane').style.zIndex = 290;
    map.createPane('labelPane').style.zIndex = 310;
    map.getPane('labelPane').style.pointerEvents = 'none';

    map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
    L.control.scale({ metric: true, imperial: false, position: 'bottomright', maxWidth: 120 }).addTo(map);

    var atlasGroup = L.layerGroup();
    var overlayHydroGroup = L.layerGroup();
    var overlayTerritoryGroup = L.layerGroup();
    var basePlacesGroup = L.layerGroup();
    var labelGroup = L.layerGroup();
    var tileLayer = null;
    var mode = 'atlas';
    var currentBundle = null;
    var tileProviderIndex = 0;
    var tileErrors = 0;

    function buildTiles(index) {
      var cls = isDark() ? 'topplus-dark-tiles' : 'topplus-light-tiles';
      if (index === 0) {
        return L.tileLayer('https://sgx.geodatenzentrum.de/wmts_topplus_open/tile/1.0.0/web_grau/default/WEBMERCATOR/{z}/{y}/{x}.png', {
          maxZoom: 17,
          className: cls,
          attribution: '<a href="https://gdz.bkg.bund.de">TopPlusOpen</a> &copy; BKG (dl-de/by-2-0)'
        });
      }
      return L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        className: cls,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
      });
    }

    function addAtlasVector(bundle) {
      atlasGroup.clearLayers();
      overlayHydroGroup.clearLayers();
      overlayTerritoryGroup.clearLayers();
      basePlacesGroup.clearLayers();
      labelGroup.clearLayers();

      var bm = (bundle && bundle.basemap) || {};
      var waterCol = cssVar('--water', '#284868');
      var waterWash = cssVar('--water-wash', '#8ba5b8');
      var inkCol = cssVar('--ink', '#262420');
      var mutedCol = cssVar('--muted', '#70685b');

      if (bm.relief && bm.relief.features && bm.relief.features.length) {
        L.geoJSON(bm.relief, {
          pane: 'reliefPane',
          interactive: false,
          style: function (feat) {
            return {
              stroke: false,
              fill: true,
              fillColor: elevationColor(feat.properties),
              fillOpacity: 0.92
            };
          }
        }).addTo(atlasGroup);
      }

      var ruleCol = cssVar('--rule-strong', '#bdb09a');
      var graticuleOpts = { pane: 'reliefPane', interactive: false, color: ruleCol, weight: 0.55, opacity: 0.32, dashArray: '2 4' };
      for (var lat = 50.25; lat <= 51.25; lat += 0.25) {
        L.polyline([[lat, 10.6], [lat, 13.0]], graticuleOpts).addTo(atlasGroup);
      }
      for (var lon = 10.75; lon <= 12.75; lon += 0.25) {
        L.polyline([[50.0, lon], [51.3, lon]], graticuleOpts).addTo(atlasGroup);
      }

      if (bm.territories && bm.territories.features && bm.territories.features.length) {
        var makeTerritory = function (target, subtleOnly) {
          L.geoJSON(bm.territories, {
            pane: 'territoryPane',
            interactive: false,
            style: function (feat) {
              var name = (feat.properties && (feat.properties.landestheil || feat.properties.name || feat.properties.district)) || '';
              var col = districtColor(name);
              return {
                color: col,
                weight: subtleOnly ? 2 : 5.5,
                opacity: subtleOnly ? 0.65 : 0.34,
                fillColor: col,
                fillOpacity: subtleOnly ? 0.05 : 0.1
              };
            }
          }).addTo(target);
          L.geoJSON(bm.territories, {
            pane: 'territoryPane',
            interactive: false,
            style: function (feat) {
              var name = (feat.properties && (feat.properties.landestheil || feat.properties.name || feat.properties.district)) || '';
              return {
                color: districtColor(name),
                weight: 1.25,
                opacity: 0.85,
                fill: false
              };
            }
          }).addTo(target);
        };
        makeTerritory(atlasGroup, false);
        makeTerritory(overlayTerritoryGroup, true);

        var seenLabels = {};
        bm.territories.features.forEach(function (feat) {
          var p = feat.properties || {};
          var name = p.label || p.landestheil || p.name || '';
          if (!name || seenLabels[name] || p.exclave) return;
          seenLabels[name] = true;
          var pos = DISTRICT_LABEL_POS[name] || ((p.label_lat != null && p.label_lon != null) ? [p.label_lat, p.label_lon] : centroidOfFeature(feat));
          if (!pos) return;
          L.marker(pos, {
            pane: 'labelPane',
            interactive: false,
            icon: L.divIcon({
              className: 'map-label-district',
              html: Atlas.i18n.esc(name),
              iconSize: [200, 18],
              iconAnchor: [100, 9]
            })
          }).addTo(labelGroup);
        });
      }

      if (bm.ponds && bm.ponds.features && bm.ponds.features.length) {
        L.geoJSON(bm.ponds, {
          pane: 'waterPane',
          interactive: false,
          style: {
            color: waterCol,
            weight: 0.9,
            opacity: 0.8,
            fillColor: waterCol,
            fillOpacity: 0.36
          }
        }).addTo(overlayHydroGroup);
      }

      if (bm.rivers && bm.rivers.features && bm.rivers.features.length) {
        L.geoJSON(bm.rivers, {
          pane: 'waterPane',
          interactive: false,
          style: function (feat) {
            var p = feat.properties || {};
            var rank = p.rank || (p.major ? 1 : 2);
            return {
              color: rank <= 2 ? waterCol : waterWash,
              weight: rank === 1 ? 2.3 : (rank === 2 ? 1.45 : 0.95),
              opacity: rank === 1 ? 0.9 : (rank === 2 ? 0.78 : 0.65),
              lineCap: 'round',
              lineJoin: 'round'
            };
          }
        }).addTo(overlayHydroGroup);

        var riverSeen = {};
        bm.rivers.features.forEach(function (feat) {
          var p = feat.properties || {};
          var rName = p.name || '';
          if (!rName || riverSeen[rName]) return;
          if ((p.rank || 3) > 2 && !/elster|saale|wisenta|sormitz|wettera/i.test(rName)) return;
          riverSeen[rName] = true;
          var mid = midpointOfLine(feat, RIVER_LABEL_RATIO[rName]);
          if (!mid) return;
          L.marker(mid, {
            pane: 'labelPane',
            interactive: false,
            icon: L.divIcon({
              className: 'map-label-river',
              html: Atlas.i18n.esc(rName),
              iconSize: [110, 14],
              iconAnchor: [55, 7]
            })
          }).addTo(labelGroup);
        });
      }

      if (bm.railways && bm.railways.features && bm.railways.features.length) {
        L.geoJSON(bm.railways, {
          pane: 'railPane',
          interactive: false,
          style: function (feat) {
            var p = feat.properties || {};
            var pending = p.status_1870 === 'opening_1871';
            return {
              color: mutedCol,
              weight: pending ? 1.2 : 1.55,
              opacity: pending ? 0.62 : 0.82,
              dashArray: pending ? '2 4' : '6 4'
            };
          }
        }).addTo(atlasGroup);
      }

      if (Array.isArray(bm.neighbours)) {
        bm.neighbours.forEach(function (nb) {
          if (nb.lat == null || nb.lon == null) return;
          L.marker([nb.lat, nb.lon], {
            pane: 'labelPane',
            interactive: false,
            icon: L.divIcon({
              className: 'map-label-neighbour',
              html: Atlas.i18n.esc(nb.name || ''),
              iconSize: [130, 16],
              iconAnchor: [65, 8]
            })
          }).addTo(labelGroup);
        });
      }

      if (bundle && Array.isArray(bundle.places)) {
        bundle.places.forEach(function (pl) {
          if (pl.lat == null || pl.lon == null) return;
          var isTown = /stadt|residenz/i.test(pl.kind || '') || (pl.inhabitants_1867 || 0) >= 1800;
          L.circleMarker([pl.lat, pl.lon], {
            pane: 'basePlacePane',
            radius: isTown ? 2.8 : 1.7,
            color: inkCol,
            weight: isTown ? 1.1 : 0.7,
            opacity: isTown ? 0.55 : 0.3,
            fillColor: inkCol,
            fillOpacity: isTown ? 0.25 : 0.14,
            interactive: false
          }).addTo(basePlacesGroup);

          if (isTown) {
            L.marker([pl.lat, pl.lon], {
              pane: 'labelPane',
              interactive: false,
              icon: L.divIcon({
                className: 'map-label-town',
                html: Atlas.i18n.esc(pl.name),
                iconSize: [100, 14],
                iconAnchor: [-6, 12]
              })
            }).addTo(labelGroup);
          }
        });
      }
    }

    function applyMode() {
      if (tileLayer && map.hasLayer(tileLayer)) map.removeLayer(tileLayer);
      if (map.hasLayer(atlasGroup)) map.removeLayer(atlasGroup);
      if (map.hasLayer(overlayHydroGroup)) map.removeLayer(overlayHydroGroup);
      if (map.hasLayer(overlayTerritoryGroup)) map.removeLayer(overlayTerritoryGroup);
      if (map.hasLayer(basePlacesGroup)) map.removeLayer(basePlacesGroup);
      if (map.hasLayer(labelGroup)) map.removeLayer(labelGroup);

      if (mode === 'topplus') {
        tileProviderIndex = 0;
        tileErrors = 0;
        attachTiles();
        overlayTerritoryGroup.addTo(map);
      } else {
        atlasGroup.addTo(map);
        overlayHydroGroup.addTo(map);
        basePlacesGroup.addTo(map);
        labelGroup.addTo(map);
      }
    }

    function attachTiles() {
      if (tileLayer && map.hasLayer(tileLayer)) map.removeLayer(tileLayer);
      tileLayer = buildTiles(tileProviderIndex);
      tileLayer.on('tileerror', function () {
        tileErrors++;
        if (tileErrors === 4) {
          if (tileProviderIndex === 0) {
            tileProviderIndex = 1;
            tileErrors = 0;
            attachTiles();
          } else {
            mode = 'atlas';
            applyMode();
            if (onOfflineNotice) onOfflineNotice();
          }
        }
      });
      tileLayer.addTo(map);
    }

    function setBundle(bundle) {
      currentBundle = bundle;
      addAtlasVector(bundle);
      applyMode();
      resetExtent(false);
    }

    function setMode(nextMode) {
      mode = nextMode === 'topplus' ? 'topplus' : 'atlas';
      applyMode();
    }

    function refreshTheme() {
      if (currentBundle) addAtlasVector(currentBundle);
      applyMode();
    }

    function resetExtent(animate) {
      var b = (currentBundle && currentBundle.meta && currentBundle.meta.bounds) || DEFAULT_BOUNDS;
      map.fitBounds(b, { padding: [22, 22], animate: !!animate });
    }

    return {
      map: map,
      setBundle: setBundle,
      setMode: setMode,
      getMode: function () { return mode; },
      refreshTheme: refreshTheme,
      resetExtent: resetExtent
    };
  }

  Atlas.basemap = {
    createEngine: createEngine
  };
})(window);
