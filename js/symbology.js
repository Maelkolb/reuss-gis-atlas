(function (global) {
  'use strict';

  var Atlas = global.ReussAtlas = global.ReussAtlas || {};

  var LAYER_STYLE = {
    relief_geology:          { color: '#7d6245', glyph: 'triangle' },
    hydrology_waters:        { color: '#284868', glyph: 'wave' },
    climate_weather:         { color: '#457896', glyph: 'ring' },
    flora_vegetation:        { color: '#278a6c', glyph: 'leaf' },
    fauna_wildlife:          { color: '#1e6f5c', glyph: 'circle' },
    land_use_cover:          { color: '#6a7f1c', glyph: 'square' },
    agriculture_crops:       { color: '#b07d0c', glyph: 'diamond' },
    livestock_pastoral:      { color: '#8f6a28', glyph: 'hex' },
    forestry_timber:         { color: '#2e6438', glyph: 'pine' },
    mining_quarrying:        { color: '#474b6e', glyph: 'pick' },
    industry_mills_trade:    { color: '#c0582c', glyph: 'cog' },
    demography_settlement:   { color: '#8e4f9a', glyph: 'pop' },
    housing_dress_diet:      { color: '#a85c74', glyph: 'house' },
    dialect_custom_folklore: { color: '#7456a3', glyph: 'star4' },
    health_church_school:    { color: '#2f6aa6', glyph: 'cross' },
    state_jurisdiction:      { color: '#3a4f8f', glyph: 'shield' },
    historical_event:        { color: '#b8393f', glyph: 'star8' },
    monument_antiquity:      { color: '#8c3b2b', glyph: 'tower' }
  };

  function styleFor(layerId, bundleLayer) {
    var base = LAYER_STYLE[layerId] || { color: '#6b4423', glyph: 'circle' };
    return {
      color: (bundleLayer && bundleLayer.color) || base.color,
      glyph: base.glyph
    };
  }

  function shapeMarkup(glyph, fill, stroke, sw, fillOpacity, dash) {
    var da = dash ? ' stroke-dasharray="2.4 1.6"' : '';
    var common = 'fill="' + fill + '" fill-opacity="' + fillOpacity + '" stroke="' + stroke + '" stroke-width="' + sw + '"' + da + ' stroke-linejoin="round"';
    switch (glyph) {
      case 'triangle':
        return '<polygon points="10,2.2 17.6,16.4 2.4,16.4" ' + common + '/>';
      case 'wave':
        return '<path d="M10 2.2 C10 2.2 16.4 8.8 16.4 12.6 A6.4 6.4 0 1 1 3.6 12.6 C3.6 8.8 10 2.2 10 2.2 Z" ' + common + '/>';
      case 'ring':
        return '<circle cx="10" cy="10" r="6.8" fill="' + fill + '" fill-opacity="' + (dash ? 0.1 : 0.22) + '" stroke="' + stroke + '" stroke-width="' + (sw + 0.5) + '"' + da + '/><circle cx="10" cy="10" r="2.3" fill="' + stroke + '"/>';
      case 'leaf':
        return '<path d="M16.5 3.5 C10 3.2 4.4 7.5 4 16 C12.5 15.6 16.8 10 16.5 3.5 Z" ' + common + '/><path d="M5 15 L12.5 7.5" fill="none" stroke="' + stroke + '" stroke-width="1" opacity="0.65"/>';
      case 'square':
        return '<rect x="3.4" y="3.4" width="13.2" height="13.2" rx="1.4" ' + common + '/>';
      case 'diamond':
        return '<polygon points="10,2 18,10 10,18 2,10" ' + common + '/>';
      case 'hex':
        return '<polygon points="10,2.2 16.8,6.1 16.8,13.9 10,17.8 3.2,13.9 3.2,6.1" ' + common + '/>';
      case 'pine':
        return '<polygon points="10,1.8 15.6,9.8 12.6,9.8 16.8,16.4 3.2,16.4 7.4,9.8 4.4,9.8" ' + common + '/>';
      case 'pick':
        return '<polygon points="10,2.4 17.4,10 10,17.6 2.6,10" fill="' + fill + '" fill-opacity="' + fillOpacity + '" stroke="' + stroke + '" stroke-width="' + sw + '"' + da + '/><path d="M6.8 6.8 L13.2 13.2 M13.2 6.8 L6.8 13.2" stroke="#f8f4ec" stroke-width="1.35" stroke-linecap="round"/>';
      case 'cog':
        return '<circle cx="10" cy="10" r="6.4" ' + common + '/><circle cx="10" cy="10" r="2.2" fill="#f8f4ec" stroke="' + stroke + '" stroke-width="1"/>';
      case 'pop':
        return '<circle cx="10" cy="10" r="7.2" ' + common + '/>';
      case 'house':
        return '<polygon points="10,2.4 17,8.2 17,17 3,17 3,8.2" ' + common + '/>';
      case 'star4':
        return '<polygon points="10,1.6 12.5,7.5 18.4,10 12.5,12.5 10,18.4 7.5,12.5 1.6,10 7.5,7.5" ' + common + '/>';
      case 'cross':
        return '<path d="M7.6 2.6 H12.4 V7.6 H17.4 V12.4 H12.4 V17.4 H7.6 V12.4 H2.6 V7.6 H7.6 Z" ' + common + '/>';
      case 'shield':
        return '<path d="M3.5 3.2 H16.5 V9.5 C16.5 13.8 13.2 16.5 10 17.8 C6.8 16.5 3.5 13.8 3.5 9.5 Z" ' + common + '/>';
      case 'star8':
        return '<polygon points="10,1.6 12,6.4 16.8,4.6 13.8,9.2 18.4,11.6 13.2,12.8 14.4,17.8 10,14.4 5.6,17.8 6.8,12.8 1.6,11.6 6.2,9.2 3.2,4.6 8,6.4" ' + common + '/>';
      case 'tower':
        return '<path d="M4 17 V6.5 H6.4 V3.5 H8.8 V6.5 H11.2 V3.5 H13.6 V6.5 H16 V17 Z" ' + common + '/>';
      case 'wuestung':
        return '<path d="M10 3 V17 M5.5 7.5 H14.5" fill="none" stroke="' + stroke + '" stroke-width="2" stroke-linecap="round"/>';
      default:
        return '<circle cx="10" cy="10" r="6.8" ' + common + '/>';
    }
  }

  function svgGlyph(layerId, opts) {
    opts = opts || {};
    var st = styleFor(layerId, opts.layerMeta);
    var size = opts.size || 16;
    var declining = !!opts.declining;
    var selected = !!opts.selected;
    var fill = st.color;
    var stroke = opts.stroke || (declining ? st.color : (selected ? '#262420' : '#f8f4ec'));
    var fillOpacity = declining ? 0.16 : 0.88;
    var sw = declining ? 1.8 : (selected ? 1.8 : 1.25);
    var halo = selected
      ? '<circle cx="10" cy="10" r="9.4" fill="none" stroke="' + st.color + '" stroke-width="1.5" opacity="0.75"/>'
      : '';
    return '<svg width="' + size + '" height="' + size + '" viewBox="0 0 20 20" aria-hidden="true">' +
      halo +
      shapeMarkup(st.glyph, fill, stroke, sw, fillOpacity, declining) +
      '</svg>';
  }

  function wuestungSvg(size, color) {
    var c = color || 'currentColor';
    return '<svg width="' + size + '" height="' + size + '" viewBox="0 0 20 20" aria-hidden="true">' +
      shapeMarkup('wuestung', 'none', c, 2, 0, false) +
      '</svg>';
  }

  function decliningLegendSvg(size) {
    return '<svg width="' + size + '" height="' + size + '" viewBox="0 0 20 20" aria-hidden="true">' +
      '<circle cx="10" cy="10" r="6.8" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-width="1.8" stroke-dasharray="2.6 1.7"/>' +
      '</svg>';
  }

  function markerSize(count, isDemographyOnly, place) {
    if (isDemographyOnly && place && place.inhabitants_1867 > 0) {
      return Math.round(Math.max(10, Math.min(25, 8.5 + Math.sqrt(place.inhabitants_1867) * 0.125)));
    }
    return Math.round(Math.max(11, Math.min(23, 9.5 + Math.sqrt(Math.max(1, count)) * 2.0)));
  }

  function radialOffset(index, total, radiusPx) {
    if (total <= 1) return [0, 0];
    var r = radiusPx || (total <= 3 ? 7.5 : total <= 6 ? 10 : 12.5);
    var angle = (-Math.PI / 2) + (2 * Math.PI * index) / total;
    return [Math.round(Math.cos(angle) * r), Math.round(Math.sin(angle) * r)];
  }

  Atlas.symbology = {
    LAYER_STYLE: LAYER_STYLE,
    styleFor: styleFor,
    svgGlyph: svgGlyph,
    wuestungSvg: wuestungSvg,
    decliningLegendSvg: decliningLegendSvg,
    markerSize: markerSize,
    radialOffset: radialOffset
  };
})(window);
