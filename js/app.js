(function (global) {
  'use strict';

  var Atlas = global.ReussAtlas = global.ReussAtlas || {};

  var state = {
    bundle: null,
    realms: [],
    layers: [],
    layerMap: {},
    presets: [],
    placesById: {},
    allItems: [],
    activeLayers: new Set(['relief_geology', 'flora_vegetation', 'fauna_wildlife']),
    activePreset: 'ecology_altitude',
    statusFilter: 'all',
    partFilter: 'all',
    query: '',
    timelineEnabled: false,
    yearMin: 999,
    yearMax: 1870,
    basemap: 'atlas',
    selectedPlaceId: null,
    inspectorShowAll: false,
    modalTab: null,
    collapsedRealms: new Set(),
    legendCollapsed: false
  };

  var engine = null;
  var markerGroup = null;
  var highlightGroup = null;
  var searchIndex = [];
  var lastFiltered = null;

  function initTheme() {
    var btn = document.getElementById('btn-theme');
    btn.addEventListener('click', function () {
      var cur = document.documentElement.getAttribute('data-theme');
      var darkNow = cur === 'dark' || (!cur && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
      var next = darkNow ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      try { localStorage.setItem('reuss_atlas_theme', next); } catch (e) {}
      if (engine) engine.refreshTheme();
      renderLegend();
    });
  }

  function initLang() {
    var btn = document.getElementById('btn-lang');
    btn.addEventListener('click', function () {
      var next = Atlas.i18n.getLang() === 'en' ? 'de' : 'en';
      document.documentElement.setAttribute('data-ui', next);
      document.documentElement.setAttribute('lang', next);
      try { localStorage.setItem('reuss_atlas_lang', next); } catch (e) {}
      Atlas.i18n.applyDomTranslations();
      renderAll();
    });
  }

  function showRibbon(message, ms) {
    var el = document.getElementById('status-ribbon');
    el.textContent = message;
    el.hidden = false;
    if (ms) {
      setTimeout(function () { el.hidden = true; }, ms);
    }
  }

  function parseHash() {
    var raw = (location.hash || '').replace(/^#/, '');
    if (!raw) return {};
    var params = {};
    raw.split('&').forEach(function (part) {
      var idx = part.indexOf('=');
      if (idx < 0) return;
      var k = decodeURIComponent(part.slice(0, idx));
      var v = decodeURIComponent(part.slice(idx + 1));
      params[k] = v;
    });
    return params;
  }

  function writeHash() {
    var parts = [];
    if (state.activePreset) {
      parts.push('preset=' + encodeURIComponent(state.activePreset));
    } else {
      parts.push('layers=' + encodeURIComponent(Array.from(state.activeLayers).join(',')));
    }
    if (state.selectedPlaceId) parts.push('place=' + encodeURIComponent(state.selectedPlaceId));
    if (state.statusFilter !== 'all') parts.push('status=' + encodeURIComponent(state.statusFilter));
    if (state.partFilter !== 'all') parts.push('part=' + encodeURIComponent(state.partFilter));
    if (state.timelineEnabled) parts.push('year=' + state.yearMin + '-' + state.yearMax);
    if (state.basemap !== 'atlas') parts.push('base=' + encodeURIComponent(state.basemap));
    if (state.query) parts.push('q=' + encodeURIComponent(state.query));
    if (state.modalTab) parts.push('view=' + encodeURIComponent(state.modalTab));
    var next = '#' + parts.join('&');
    if (location.hash !== next) {
      try { history.replaceState(null, '', next); } catch (e) {}
    }
  }

  function applyHash(params) {
    if (params.preset) {
      var pr = state.presets.find(function (p) { return p.id === params.preset; });
      if (pr) {
        state.activePreset = pr.id;
        state.activeLayers = new Set(pr.layers);
        if (pr.timeline || (pr.layers && pr.layers[0] === 'historical_event')) state.timelineEnabled = true;
      }
    } else if (params.layers != null) {
      state.activePreset = null;
      var ids = params.layers ? params.layers.split(',').filter(function (id) { return !!state.layerMap[id]; }) : [];
      state.activeLayers = new Set(ids);
    }
    if (params.status) state.statusFilter = params.status;
    if (params.part) state.partFilter = params.part;
    if (params.base === 'topplus' || params.base === 'atlas') state.basemap = params.base;
    if (params.q != null) state.query = params.q;
    if (params.year) {
      var m = params.year.match(/^(\d{3,4})-(\d{3,4})$/);
      if (m) {
        state.timelineEnabled = true;
        state.yearMin = Math.max(999, Math.min(1870, parseInt(m[1], 10)));
        state.yearMax = Math.max(state.yearMin, Math.min(1870, parseInt(m[2], 10)));
      }
    }
    if (params.place && state.placesById[params.place]) {
      state.selectedPlaceId = params.place;
    }
    if (params.view === 'compare' || params.view === 'regional' || params.view === 'audit') {
      state.modalTab = params.view;
    }
  }

  function normaliseBundle(bundle) {
    state.bundle = bundle;
    state.realms = (bundle.realms && bundle.realms.length) ? bundle.realms : Atlas.i18n.DEFAULT_REALMS;

    var bundleLayers = {};
    (bundle.layers || []).forEach(function (l) { bundleLayers[l.id] = l; });
    state.layers = Atlas.i18n.DEFAULT_LAYERS.map(function (def) {
      var bl = bundleLayers[def.id] || {};
      return {
        id: def.id,
        realm: bl.realm || def.realm,
        de: bl.de || def.de,
        en: bl.en || def.en,
        color: bl.color || def.color,
        symbol: bl.symbol || def.symbol
      };
    });
    state.layerMap = {};
    state.layers.forEach(function (l) { state.layerMap[l.id] = l; });

    state.presets = (bundle.presets && bundle.presets.length) ? bundle.presets : Atlas.i18n.DEFAULT_PRESETS;
    state.placesById = {};
    (bundle.places || []).forEach(function (p) { state.placesById[p.id] = p; });

    var items = [];
    (bundle.records || []).forEach(function (r) {
      var item = Object.assign({ kind: 'statement' }, r);
      item._search = Atlas.i18n.fold([r.subject, r.subject_en, r.attribute, r.value, r.place_text, r.quote, (r.species || []).join(' ')].join(' '));
      items.push(item);
    });
    (bundle.events || []).forEach(function (ev) {
      var item = Object.assign({
        kind: 'event',
        layer: ev.layer || 'historical_event',
        realm: ev.realm || 'history',
        subject: ev.extent || ev.type || 'Ereignis',
        status: ev.status || 'historical'
      }, ev);
      item._search = Atlas.i18n.fold([item.subject, ev.type, ev.date_text, ev.place_text, ev.quote].join(' '));
      items.push(item);
    });
    state.allItems = items;

    searchIndex = (bundle.places || []).map(function (p) {
      return { kind: 'place', id: p.id, label: p.name, meta: p.landestheil || '', fold: Atlas.i18n.fold(p.name) };
    });
  }

  function itemMatchesNonLayerFilters(item) {
    if (state.statusFilter !== 'all') {
      var st = item.status || (item.kind === 'event' ? 'historical' : 'observed');
      if (st !== state.statusFilter) return false;
    }
    if (state.partFilter !== 'all' && item.part && item.part !== state.partFilter) {
      return false;
    }
    if (state.timelineEnabled) {
      if (item.year == null) return false;
      if (item.year < state.yearMin || item.year > state.yearMax) return false;
    }
    if (state.query) {
      var qFold = Atlas.i18n.fold(state.query);
      var pl = item.place_id ? state.placesById[item.place_id] : null;
      var plFold = pl ? Atlas.i18n.fold(pl.name) : '';
      if (item._search.indexOf(qFold) < 0 && plFold.indexOf(qFold) < 0) return false;
    }
    return true;
  }

  function computeFiltered() {
    var byLayerCount = {};
    var byLayerMapped = {};
    var byPlaceActive = {};
    var byPlaceAll = {};
    var matchingActiveCount = 0;
    var matchingActiveMapped = 0;

    state.allItems.forEach(function (item) {
      if (!itemMatchesNonLayerFilters(item)) return;
      var lid = item.layer;
      byLayerCount[lid] = (byLayerCount[lid] || 0) + 1;

      if (item.place_id && state.placesById[item.place_id]) {
        byLayerMapped[lid] = (byLayerMapped[lid] || 0) + 1;
        if (!byPlaceAll[item.place_id]) byPlaceAll[item.place_id] = [];
        byPlaceAll[item.place_id].push(item);
        if (state.activeLayers.has(lid)) {
          matchingActiveCount++;
          matchingActiveMapped++;
          if (!byPlaceActive[item.place_id]) byPlaceActive[item.place_id] = {};
          if (!byPlaceActive[item.place_id][lid]) byPlaceActive[item.place_id][lid] = [];
          byPlaceActive[item.place_id][lid].push(item);
        }
      } else if (state.activeLayers.has(lid)) {
        matchingActiveCount++;
      }
    });

    return {
      byLayerCount: byLayerCount,
      byLayerMapped: byLayerMapped,
      byPlaceActive: byPlaceActive,
      byPlaceAll: byPlaceAll,
      matchingActiveCount: matchingActiveCount,
      matchingActiveMapped: matchingActiveMapped
    };
  }

  function renderPresets() {
    var i18n = Atlas.i18n;
    var sym = Atlas.symbology;
    var el = document.getElementById('preset-list');
    el.innerHTML = state.presets.map(function (pr) {
      var active = state.activePreset === pr.id;
      var dots = pr.layers.slice(0, 4).map(function (lid) {
        var st = sym.styleFor(lid, state.layerMap[lid]);
        return '<span class="preset-dot" style="background:' + st.color + '"></span>';
      }).join('');
      return '<button type="button" class="preset-btn' + (active ? ' active' : '') + '" data-preset="' + i18n.esc(pr.id) + '" aria-pressed="' + (active ? 'true' : 'false') + '">' +
        '<span>' + i18n.esc(i18n.pick(pr)) + '</span>' +
        '<span class="preset-swatches">' + dots + '</span>' +
      '</button>';
    }).join('');

    el.querySelectorAll('[data-preset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var pid = btn.getAttribute('data-preset');
        var pr = state.presets.find(function (p) { return p.id === pid; });
        if (!pr) return;
        state.activePreset = pr.id;
        state.activeLayers = new Set(pr.layers);
        state.timelineEnabled = !!(pr.timeline || (pr.layers && pr.layers[0] === 'historical_event'));
        if (pr.basemap) setBasemap(pr.basemap);
        syncFilterControls();
        renderAll();
        writeHash();
      });
    });
  }

  function renderLayerComposer(byLayerCount) {
    var i18n = Atlas.i18n;
    var sym = Atlas.symbology;
    var esc = i18n.esc;
    var el = document.getElementById('realm-list');

    el.innerHTML = state.realms.map(function (rm) {
      var rLayers = state.layers.filter(function (l) { return l.realm === rm.id; });
      var rTotal = rLayers.reduce(function (acc, l) { return acc + (byLayerCount[l.id] || 0); }, 0);
      var collapsed = state.collapsedRealms.has(rm.id);
      var rows = rLayers.map(function (l) {
        var checked = state.activeLayers.has(l.id);
        var cnt = byLayerCount[l.id] || 0;
        return '<label class="layer-row' + (checked ? ' checked' : '') + '">' +
          '<input type="checkbox" data-layer="' + esc(l.id) + '"' + (checked ? ' checked' : '') + '>' +
          '<span class="layer-glyph">' + sym.svgGlyph(l.id, { size: 15, layerMeta: l }) + '</span>' +
          '<span class="layer-name">' + esc(i18n.pick(l)) + '</span>' +
          '<span class="layer-count num">' + i18n.fmt(cnt) + '</span>' +
        '</label>';
      }).join('');

      return '<div class="realm-group' + (collapsed ? ' collapsed' : '') + '" data-realm="' + esc(rm.id) + '">' +
        '<button type="button" class="realm-header" aria-expanded="' + (!collapsed ? 'true' : 'false') + '">' +
          '<span class="realm-header-left"><span class="realm-caret">&#9662;</span><span>' + esc(i18n.pick(rm)) + '</span></span>' +
          '<span class="realm-count num">' + i18n.fmt(rTotal) + '</span>' +
        '</button>' +
        '<div class="realm-layers">' + rows + '</div>' +
      '</div>';
    }).join('');

    el.querySelectorAll('.realm-header').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var grp = btn.closest('.realm-group');
        var rid = grp.getAttribute('data-realm');
        if (state.collapsedRealms.has(rid)) state.collapsedRealms.delete(rid);
        else state.collapsedRealms.add(rid);
        grp.classList.toggle('collapsed');
        btn.setAttribute('aria-expanded', grp.classList.contains('collapsed') ? 'false' : 'true');
      });
    });

    el.querySelectorAll('[data-layer]').forEach(function (cb) {
      cb.addEventListener('change', function () {
        var lid = cb.getAttribute('data-layer');
        if (cb.checked) state.activeLayers.add(lid);
        else state.activeLayers.delete(lid);
        state.activePreset = null;
        if (lid === 'historical_event' && cb.checked && state.activeLayers.size === 1) {
          state.timelineEnabled = true;
          syncFilterControls();
        }
        renderAll();
        writeHash();
      });
    });
  }

  function renderMapMarkers(filtered) {
    var i18n = Atlas.i18n;
    var sym = Atlas.symbology;
    var esc = i18n.esc;
    markerGroup.clearLayers();
    highlightGroup.clearLayers();

    var byPlaceActive = filtered.byPlaceActive;
    var activeCount = state.activeLayers.size;
    var isDemographyOnly = activeCount === 1 && state.activeLayers.has('demography_settlement');
    var showWuestungen = state.activeLayers.has('demography_settlement') || state.activeLayers.has('historical_event') || state.activeLayers.has('monument_antiquity');

    if (showWuestungen && state.bundle && Array.isArray(state.bundle.places)) {
      state.bundle.places.forEach(function (pl) {
        if (!pl.wuestung || pl.lat == null || pl.lon == null) return;
        if (byPlaceActive[pl.id]) return;
        var icon = L.divIcon({
          className: 'gis-marker-wrap',
          html: '<span class="gis-marker-btn" title="' + esc(pl.name) + '">' + sym.wuestungSvg(13, '#70685b') + '</span>',
          iconSize: [13, 13],
          iconAnchor: [6, 6]
        });
        var wm = L.marker([pl.lat, pl.lon], { icon: icon, zIndexOffset: 50 });
        wm.bindTooltip('<div class="tt-name">' + esc(pl.name) + '</div><div class="tt-meta">' + esc(i18n.t('wuestung_tag')) + (pl.landestheil ? ', ' + esc(pl.landestheil) : '') + '</div>', { className: 'atlas-tooltip', direction: 'top', offset: [0, -6] });
        wm.on('click', function () { selectPlace(pl.id, true); });
        wm.addTo(markerGroup);
      });
    }

    var placeIds = Object.keys(byPlaceActive);
    placeIds.forEach(function (pid) {
      var pl = state.placesById[pid];
      if (!pl || pl.lat == null || pl.lon == null) return;
      var layerBuckets = byPlaceActive[pid];
      var lids = Object.keys(layerBuckets);
      var isSelected = state.selectedPlaceId === pid;

      if (lids.length > 1) {
        L.circleMarker([pl.lat, pl.lon], {
          radius: 2.3,
          color: '#262420',
          weight: 1,
          fillColor: '#f8f4ec',
          fillOpacity: 0.9,
          interactive: false
        }).addTo(highlightGroup);
      }

      var tooltipRows = lids.map(function (lid) {
        var lm = state.layerMap[lid] || { id: lid, de: lid, en: lid };
        return '<div class="tt-layer-row">' +
          sym.svgGlyph(lid, { size: 11, layerMeta: lm }) +
          '<span>' + esc(i18n.pick(lm)) + '</span>' +
          '<span class="num">(' + i18n.fmt(layerBuckets[lid].length) + ')</span>' +
        '</div>';
      }).join('');

      var ttMeta = [pl.landestheil, pl.elevation_m != null ? Math.round(pl.elevation_m) + ' m' : ''].filter(Boolean).join(', ');
      var ttHtml = '<div class="tt-name">' + esc(pl.name) + (pl.wuestung ? ' &dagger;' : '') + '</div>' +
        (ttMeta ? '<div class="tt-meta">' + esc(ttMeta) + '</div>' : '') +
        '<div class="tt-layers">' + tooltipRows + '</div>';

      lids.forEach(function (lid, idx) {
        var recs = layerBuckets[lid];
        var lm = state.layerMap[lid];
        var allDeclining = recs.every(function (r) { return r.status === 'declining_extinct'; });
        var size = sym.markerSize(recs.length, isDemographyOnly, pl);
        if (lids.length > 1) size = Math.max(10, Math.min(17, size - 2));
        var offset = sym.radialOffset(idx, lids.length, lids.length <= 3 ? 7.5 : 9.5);

        var html = '<span class="gis-marker-btn' + (isSelected ? ' selected' : '') + '">' +
          sym.svgGlyph(lid, { size: size, layerMeta: lm, declining: allDeclining, selected: isSelected }) +
          '</span>';

        var icon = L.divIcon({
          className: 'gis-marker-wrap',
          html: html,
          iconSize: [size, size],
          iconAnchor: [Math.round(size / 2) - offset[0], Math.round(size / 2) - offset[1]]
        });

        var mk = L.marker([pl.lat, pl.lon], {
          icon: icon,
          zIndexOffset: isSelected ? 900 : Math.max(30, 420 - Math.min(360, recs.length * 4))
        });
        mk.bindTooltip(ttHtml, { className: 'atlas-tooltip', direction: 'top', offset: [offset[0], offset[1] - Math.round(size / 2)] });
        mk.on('click', function () { selectPlace(pid, false); });
        mk.addTo(markerGroup);
      });
    });

    var summaryEl = document.getElementById('active-summary');
    var recStr = filtered.matchingActiveMapped === filtered.matchingActiveCount
      ? i18n.fmt(filtered.matchingActiveCount)
      : i18n.fmt(filtered.matchingActiveMapped) + ' / ' + i18n.fmt(filtered.matchingActiveCount);
    summaryEl.textContent = i18n.fmt(placeIds.length) + ' ' + i18n.t('places_unit') + ', ' + recStr + ' ' + i18n.t('records_unit');
  }

  function renderLegend(byLayerCount, byLayerMapped) {
    if (!byLayerCount && lastFiltered) {
      byLayerCount = lastFiltered.byLayerCount;
      byLayerMapped = lastFiltered.byLayerMapped;
    }
    var i18n = Atlas.i18n;
    var sym = Atlas.symbology;
    var esc = i18n.esc;
    var body = document.getElementById('legend-body');
    var activeList = state.layers.filter(function (l) { return state.activeLayers.has(l.id); });

    var itemsHtml = activeList.length
      ? '<div class="legend-items">' + activeList.map(function (l) {
          var tot = byLayerCount ? (byLayerCount[l.id] || 0) : null;
          var mapCnt = byLayerMapped ? (byLayerMapped[l.id] || 0) : null;
          var countLabel = tot == null ? '' : (mapCnt != null && mapCnt !== tot ? i18n.fmt(mapCnt) + ' / ' + i18n.fmt(tot) : i18n.fmt(tot));
          return '<div class="legend-item">' +
            '<span class="layer-glyph">' + sym.svgGlyph(l.id, { size: 14, layerMeta: l }) + '</span>' +
            '<span>' + esc(i18n.pick(l)) + '</span>' +
            (countLabel ? '<span class="legend-item-count num">' + countLabel + '</span>' : '') +
          '</div>';
        }).join('') + '</div>'
      : '<div class="legend-item">' + esc(i18n.t('legend_empty')) + '</div>';

    var modHtml = '<div class="legend-modifiers">' +
      '<span class="legend-mod">' + sym.decliningLegendSvg(12) + '<span>' + esc(i18n.t('legend_declining')) + '</span></span>' +
      '<span class="legend-mod">' + sym.wuestungSvg(12, 'currentColor') + '<span>' + esc(i18n.t('legend_wuestung')) + '</span></span>' +
    '</div>';

    var hypsoHtml = '';
    if (state.basemap === 'atlas') {
      hypsoHtml = '<div class="legend-hypso">' +
        '<div class="legend-hypso-label">' + esc(i18n.t('legend_elevation')) + '</div>' +
        '<div class="hypso-strip">' +
          '<span style="background:var(--elev-0)"></span>' +
          '<span style="background:var(--elev-1)"></span>' +
          '<span style="background:var(--elev-2)"></span>' +
          '<span style="background:var(--elev-3)"></span>' +
          '<span style="background:var(--elev-4)"></span>' +
          '<span style="background:var(--elev-5)"></span>' +
        '</div>' +
        '<div class="hypso-ticks num"><span>&lt;300</span><span>400</span><span>500</span><span>600</span><span>700+</span></div>' +
      '</div>';
    }

    body.innerHTML = itemsHtml + modHtml + hypsoHtml;
  }

  function focusPlaceInOpenCanvas(pl, zoomTo) {
    if (!pl || pl.lat == null || pl.lon == null || !engine) return;
    var map = engine.map;
    var z = zoomTo ? Math.max(map.getZoom(), 11.5) : map.getZoom();
    var pt = map.project([pl.lat, pl.lon], z);
    if (window.innerWidth > 900) {
      pt.x += 180;
    } else if (window.innerWidth <= 600) {
      pt.y += 235;
    }
    map.setView(map.unproject(pt, z), z, { animate: !!zoomTo });
  }

  function selectPlace(placeId, panTo) {
    state.selectedPlaceId = placeId;
    var pl = state.placesById[placeId];
    if (!pl) return;
    var insp = document.getElementById('inspector');
    insp.hidden = false;
    document.getElementById('map-stage').classList.add('inspector-open');
    if (panTo) focusPlaceInOpenCanvas(pl, true);
    renderAll();
    writeHash();
  }

  function closeInspector() {
    state.selectedPlaceId = null;
    document.getElementById('inspector').hidden = true;
    document.getElementById('map-stage').classList.remove('inspector-open');
    renderAll();
    writeHash();
  }

  function openModal(tab) {
    state.modalTab = tab || 'compare';
    var overlay = document.getElementById('modal-overlay');
    overlay.hidden = false;
    overlay.querySelectorAll('[data-tab]').forEach(function (btn) {
      btn.setAttribute('aria-selected', btn.getAttribute('data-tab') === state.modalTab ? 'true' : 'false');
    });
    Atlas.compare.renderTab(state.modalTab, {
      bundle: state.bundle,
      allItems: state.allItems,
      realms: state.realms,
      layers: state.layers,
      layerMap: state.layerMap,
      editionBaseUrl: (state.bundle && state.bundle.meta && state.bundle.meta.edition_base_url) || ''
    });
    writeHash();
  }

  function closeModal() {
    state.modalTab = null;
    document.getElementById('modal-overlay').hidden = true;
    writeHash();
  }

  function setBasemap(next) {
    state.basemap = next === 'topplus' ? 'topplus' : 'atlas';
    document.querySelectorAll('[data-base]').forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-base') === state.basemap ? 'true' : 'false');
    });
    if (engine) engine.setMode(state.basemap);
    renderLegend();
  }

  function syncFilterControls() {
    document.getElementById('filter-status').value = state.statusFilter;
    document.getElementById('filter-part').value = state.partFilter;
    document.getElementById('search-input').value = state.query;
    document.getElementById('search-clear').hidden = !state.query;
    document.getElementById('timeline-enable').checked = state.timelineEnabled;
    document.getElementById('year-min').value = state.yearMin;
    document.getElementById('year-max').value = state.yearMax;
    document.getElementById('timeline-controls').classList.toggle('disabled', !state.timelineEnabled);
    document.getElementById('timeline-readout').textContent = state.yearMin + '\u2013' + state.yearMax;
    var pctMin = ((state.yearMin - 999) / (1870 - 999)) * 100;
    var pctMax = ((state.yearMax - 999) / (1870 - 999)) * 100;
    var fill = document.getElementById('range-fill');
    fill.style.left = pctMin + '%';
    fill.style.width = Math.max(0, pctMax - pctMin) + '%';
  }

  function renderAll() {
    if (!state.bundle) return;
    var filtered = computeFiltered();
    lastFiltered = filtered;
    renderPresets();
    renderLayerComposer(filtered.byLayerCount);
    renderMapMarkers(filtered);
    renderLegend(filtered.byLayerCount, filtered.byLayerMapped);

    if (state.selectedPlaceId && state.placesById[state.selectedPlaceId]) {
      var pl = state.placesById[state.selectedPlaceId];
      var activeMap = filtered.byPlaceActive[state.selectedPlaceId] || {};
      var activeRecs = [];
      Object.keys(activeMap).forEach(function (k) { activeRecs = activeRecs.concat(activeMap[k]); });
      var allRecs = filtered.byPlaceAll[state.selectedPlaceId] || [];
      Atlas.inspector.renderPlaceInspector({
        place: pl,
        activeRecords: activeRecs,
        allRecords: allRecs,
        showAllLayers: state.inspectorShowAll,
        layerMap: state.layerMap,
        query: state.query,
        editionBaseUrl: (state.bundle.meta && state.bundle.meta.edition_base_url) || '',
        onToggleScope: function (showAll) {
          state.inspectorShowAll = showAll;
          renderAll();
        }
      });
    }

    if (state.modalTab) {
      Atlas.compare.renderTab(state.modalTab, {
        bundle: state.bundle,
        allItems: state.allItems,
        realms: state.realms,
        layers: state.layers,
        layerMap: state.layerMap,
        editionBaseUrl: (state.bundle.meta && state.bundle.meta.edition_base_url) || ''
      });
    }
  }

  function wireControls() {
    var workspace = document.getElementById('workspace');
    var backdrop = document.getElementById('backdrop');
    var panelBtn = document.getElementById('btn-panel');

    function setMobileSidebar(open) {
      workspace.classList.toggle('mobile-sidebar-open', open);
      backdrop.hidden = !open;
      panelBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    panelBtn.addEventListener('click', function () {
      if (window.innerWidth <= 900) {
        setMobileSidebar(!workspace.classList.contains('mobile-sidebar-open'));
      } else {
        var collapsed = workspace.classList.toggle('sidebar-collapsed');
        panelBtn.setAttribute('aria-expanded', collapsed ? 'false' : 'true');
        setTimeout(function () { if (engine) engine.map.invalidateSize(); }, 180);
      }
    });

    backdrop.addEventListener('click', function () { setMobileSidebar(false); });

    document.querySelectorAll('[data-base]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        setBasemap(btn.getAttribute('data-base'));
        writeHash();
      });
    });

    document.getElementById('btn-zoom-in').addEventListener('click', function () { engine.map.zoomIn(); });
    document.getElementById('btn-zoom-out').addEventListener('click', function () { engine.map.zoomOut(); });
    document.getElementById('btn-reset-extent').addEventListener('click', function () { engine.resetExtent(true); });

    var legendPlate = document.getElementById('legend-plate');
    var legendCollapseBtn = document.getElementById('btn-legend-collapse');
    legendCollapseBtn.addEventListener('click', function () {
      state.legendCollapsed = !state.legendCollapsed;
      legendPlate.classList.toggle('collapsed', state.legendCollapsed);
      legendCollapseBtn.setAttribute('aria-expanded', state.legendCollapsed ? 'false' : 'true');
      legendCollapseBtn.innerHTML = state.legendCollapsed ? '+' : '&minus;';
    });

    var mobileLegendBtn = document.getElementById('btn-legend-toggle');
    if (mobileLegendBtn) {
      if (window.innerWidth <= 600) legendPlate.classList.add('mobile-hidden');
      mobileLegendBtn.addEventListener('click', function () {
        legendPlate.classList.toggle('mobile-hidden');
      });
    }

    document.getElementById('btn-close-inspector').addEventListener('click', closeInspector);
    document.getElementById('btn-compare').addEventListener('click', function () { openModal('compare'); });
    document.getElementById('btn-close-modal').addEventListener('click', closeModal);
    document.getElementById('modal-overlay').addEventListener('click', function (e) {
      if (e.target.id === 'modal-overlay') closeModal();
    });
    document.querySelectorAll('[data-tab]').forEach(function (btn) {
      btn.addEventListener('click', function () { openModal(btn.getAttribute('data-tab')); });
    });

    document.getElementById('filter-status').addEventListener('change', function (e) {
      state.statusFilter = e.target.value;
      renderAll();
      writeHash();
    });
    document.getElementById('filter-part').addEventListener('change', function (e) {
      state.partFilter = e.target.value;
      renderAll();
      writeHash();
    });

    document.getElementById('timeline-enable').addEventListener('change', function (e) {
      state.timelineEnabled = e.target.checked;
      syncFilterControls();
      renderAll();
      writeHash();
    });

    var yMin = document.getElementById('year-min');
    var yMax = document.getElementById('year-max');
    yMin.addEventListener('input', function () {
      state.yearMin = Math.min(parseInt(yMin.value, 10), state.yearMax);
      syncFilterControls();
      renderAll();
      writeHash();
    });
    yMax.addEventListener('input', function () {
      state.yearMax = Math.max(parseInt(yMax.value, 10), state.yearMin);
      syncFilterControls();
      renderAll();
      writeHash();
    });

    document.getElementById('btn-clear-layers').addEventListener('click', function () {
      state.activePreset = null;
      state.activeLayers = new Set();
      renderAll();
      writeHash();
    });
    document.getElementById('btn-all-layers').addEventListener('click', function () {
      state.activePreset = null;
      state.activeLayers = new Set(state.layers.map(function (l) { return l.id; }));
      renderAll();
      writeHash();
    });
    document.getElementById('btn-reset-all').addEventListener('click', function () {
      var first = state.presets[0] || Atlas.i18n.DEFAULT_PRESETS[0];
      state.activePreset = first.id;
      state.activeLayers = new Set(first.layers);
      state.statusFilter = 'all';
      state.partFilter = 'all';
      state.query = '';
      state.timelineEnabled = false;
      state.yearMin = 999;
      state.yearMax = 1870;
      closeInspector();
      syncFilterControls();
      engine.resetExtent(true);
      renderAll();
      writeHash();
    });

    var searchInput = document.getElementById('search-input');
    var searchClear = document.getElementById('search-clear');
    var dropdown = document.getElementById('search-dropdown');
    var searchTimer = null;

    function updateDropdown() {
      var q = searchInput.value.trim();
      if (q.length < 2) {
        dropdown.hidden = true;
        return;
      }
      var qFold = Atlas.i18n.fold(q);
      var matchedPlaces = searchIndex.filter(function (item) { return item.fold.indexOf(qFold) >= 0; }).slice(0, 8);
      if (!matchedPlaces.length) {
        dropdown.hidden = true;
        return;
      }
      var esc = Atlas.i18n.esc;
      dropdown.innerHTML =
        '<div class="search-group-label">' + esc(Atlas.i18n.t('places_group')) + '</div>' +
        matchedPlaces.map(function (m) {
          return '<button type="button" class="search-item" data-jump-place="' + esc(m.id) + '">' +
            '<span class="search-item-main">' + esc(m.label) + '</span>' +
            '<span class="search-item-meta">' + esc(m.meta) + '</span>' +
          '</button>';
        }).join('');
      dropdown.hidden = false;
      dropdown.querySelectorAll('[data-jump-place]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          dropdown.hidden = true;
          selectPlace(btn.getAttribute('data-jump-place'), true);
        });
      });
    }

    searchInput.addEventListener('input', function () {
      searchClear.hidden = !searchInput.value;
      updateDropdown();
      clearTimeout(searchTimer);
      searchTimer = setTimeout(function () {
        state.query = searchInput.value.trim();
        renderAll();
        writeHash();
      }, 140);
    });
    searchClear.addEventListener('click', function () {
      searchInput.value = '';
      searchClear.hidden = true;
      dropdown.hidden = true;
      state.query = '';
      renderAll();
      writeHash();
      searchInput.focus();
    });
    document.addEventListener('click', function (e) {
      if (!e.target.closest('.search-wrap')) dropdown.hidden = true;
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        if (state.modalTab) closeModal();
        else if (state.selectedPlaceId) closeInspector();
        else if (workspace.classList.contains('mobile-sidebar-open')) setMobileSidebar(false);
        else dropdown.hidden = true;
      } else if (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'SELECT') {
        e.preventDefault();
        searchInput.focus();
      } else if (e.key === '0' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'SELECT') {
        engine.resetExtent(true);
      }
    });

    window.addEventListener('hashchange', function () {
      applyHash(parseHash());
      syncFilterControls();
      setBasemap(state.basemap);
      if (state.selectedPlaceId) {
        document.getElementById('inspector').hidden = false;
        document.getElementById('map-stage').classList.add('inspector-open');
        focusPlaceInOpenCanvas(state.placesById[state.selectedPlaceId], false);
      }
      if (state.modalTab) openModal(state.modalTab);
      renderAll();
    });

    window.addEventListener('resize', function () {
      Atlas.i18n.applyDomTranslations();
    });
  }

  function loadBundle() {
    if (global.REUSS_GIS) return Promise.resolve(global.REUSS_GIS);
    return fetch('data/gis_bundle.json')
      .then(function (r) { if (!r.ok) throw new Error('missing'); return r.json(); })
      .catch(function () {
        return fetch('../data/gis_bundle_sample.json').then(function (r) {
          if (!r.ok) throw new Error('missing');
          return r.json();
        });
      });
  }

  function boot() {
    Atlas.i18n.applyDomTranslations();
    initTheme();
    initLang();
    engine = Atlas.basemap.createEngine('map', function () {
      state.basemap = 'atlas';
      document.querySelectorAll('[data-base]').forEach(function (btn) {
        btn.setAttribute('aria-pressed', btn.getAttribute('data-base') === 'atlas' ? 'true' : 'false');
      });
      showRibbon(Atlas.i18n.t('tiles_offline_notice'), 4500);
      renderLegend();
    });
    highlightGroup = L.layerGroup().addTo(engine.map);
    markerGroup = L.layerGroup().addTo(engine.map);
    wireControls();

    loadBundle().then(function (bundle) {
      normaliseBundle(bundle);
      var first = state.presets[0];
      if (first) {
        state.activePreset = first.id;
        state.activeLayers = new Set(first.layers);
      }
      applyHash(parseHash());
      engine.setBundle(bundle);
      setBasemap(state.basemap);
      syncFilterControls();
      if (state.selectedPlaceId) {
        document.getElementById('inspector').hidden = false;
        document.getElementById('map-stage').classList.add('inspector-open');
        focusPlaceInOpenCanvas(state.placesById[state.selectedPlaceId], false);
      }
      renderAll();
      if (state.modalTab) openModal(state.modalTab);
    }).catch(function () {
      showRibbon(Atlas.i18n.t('loading_error'), 0);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})(window);
