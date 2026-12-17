(function (global) {
  'use strict';

  var Atlas = global.ReussAtlas = global.ReussAtlas || {};

  function editionPageUrl(baseUrl, page) {
    var root = (baseUrl || 'https://maelkolb.github.io/Thuringia-digital-edition').replace(/\/+$/, '');
    return root + '/seite/' + encodeURIComponent(String(page)) + '.html';
  }

  var PREUSS_DEC_FUSS_M = 0.3766242;

  function metricElevationNote(rec, vStr, uStr) {
    var combined = (vStr + ' ' + uStr).trim();
    if (!combined || /\b\d+\s*m\b|meter|metre/i.test(combined)) return '';
    var isFuss = /fuß|fuss|decimalfuß|decimalfuss/i.test(combined) ||
      (/'/.test(vStr) && /elev|altit|höhe|gipfel|quell/i.test((rec.attribute || '') + ' ' + (rec.subject || '')));
    if (!isFuss) return '';
    var rangeMatch = vStr.match(/(\d[\d.,]*)\s*[–—-]\s*(\d[\d.,]*)/);
    if (rangeMatch) {
      var a = parseFloat(rangeMatch[1].replace(/\./g, '').replace(',', '.'));
      var b = parseFloat(rangeMatch[2].replace(/\./g, '').replace(',', '.'));
      if (!isNaN(a) && !isNaN(b) && a > 50 && b > 50) {
        return ' (' + Atlas.i18n.fmt(Math.round(a * PREUSS_DEC_FUSS_M)) + '\u2013' + Atlas.i18n.fmt(Math.round(b * PREUSS_DEC_FUSS_M)) + ' m)';
      }
    }
    var singleMatch = vStr.match(/(\d[\d.,]*)/);
    if (singleMatch) {
      var n = parseFloat(singleMatch[1].replace(/\./g, '').replace(',', '.'));
      if (!isNaN(n) && n > 50) {
        return ' (' + Atlas.i18n.fmt(Math.round(n * PREUSS_DEC_FUSS_M)) + ' m)';
      }
    }
    return '';
  }

  function renderRecordCard(rec, opts) {
    var i18n = Atlas.i18n;
    var esc = i18n.esc;
    var subject = i18n.getLang() === 'en' && rec.subject_en ? rec.subject_en : (rec.subject || rec.extent || rec.type || '');
    var statusCode = rec.status || (rec.kind === 'event' ? 'historical' : 'observed');
    var statusTxt = i18n.statusLabel(statusCode);
    var attrLabel = i18n.translateAttribute(rec.attribute);
    var valWithUnit = '';
    if (rec.value) {
      var vStr = String(rec.value).trim();
      var uStr = String(rec.value_unit || '').trim();
      var metric = metricElevationNote(rec, vStr, uStr);
      valWithUnit = esc(vStr) +
        (uStr && vStr.toLowerCase().slice(-uStr.length) !== uStr.toLowerCase() ? ' ' + esc(uStr) : '') +
        (metric ? '<span class="num">' + esc(metric) + '</span>' : '');
    }
    var kvText = '';
    if (attrLabel && valWithUnit) {
      kvText = '<b>' + esc(attrLabel) + '</b>: ' + valWithUnit;
    } else if (attrLabel) {
      kvText = '<b>' + esc(attrLabel) + '</b>';
    } else if (valWithUnit) {
      kvText = valWithUnit;
    }
    var detailParts = [];
    if (kvText) detailParts.push(kvText);
    if (rec.kind === 'event' && rec.extent && rec.extent !== subject) {
      detailParts.push(esc(rec.extent));
    }
    var timeTxt = rec.date_text || rec.time_text || (rec.year ? String(rec.year) : '');
    if (timeTxt) detailParts.push('<span class="num">' + esc(timeTxt) + '</span>');

    var speciesHtml = '';
    if (Array.isArray(rec.species) && rec.species.length) {
      speciesHtml = '<div class="rec-species">' + esc(rec.species.join(', ')) + '</div>';
    }

    var quoteHtml = '';
    if (rec.quote) {
      quoteHtml = '<blockquote class="rec-quote">' + i18n.highlightText(rec.quote, opts.query) + '</blockquote>';
    }

    var pageLink = rec.edition_url || (rec.page ? editionPageUrl(opts.editionBaseUrl, rec.page) : '');
    var pageLabel = rec.page ? i18n.t('edition_page') + ' ' + esc(rec.page) : '';
    var partTag = rec.part === 't1' ? i18n.t('part_t1_short') : (rec.part === 't2' ? i18n.t('part_t2_short') : '');
    var checkTag = rec.quote_check === 'exact_on_page'
      ? i18n.t('quote_exact')
      : (rec.quote_check === 'normalised_on_page' || rec.quote_check === 'normalised' || rec.quote_check === 'normalized' ? i18n.t('quote_norm') : '');

    var citeLeft = [partTag, checkTag].filter(Boolean).join(', ');
    var citeRight = pageLink && pageLabel
      ? '<a href="' + esc(pageLink) + '" target="_blank" rel="noopener" class="num">' + pageLabel + '</a>'
      : '<span class="num">' + pageLabel + '</span>';

    return '<article class="rec-item">' +
      '<div class="rec-top">' +
        '<span class="rec-subject">' + i18n.highlightText(subject, opts.query) + '</span>' +
        '<span class="rec-status status-' + esc(statusCode) + '">' + esc(statusTxt) + '</span>' +
      '</div>' +
      (detailParts.length ? '<div class="rec-kv">' + detailParts.join(', ') + '</div>' : '') +
      speciesHtml +
      quoteHtml +
      '<div class="rec-cite"><span>' + esc(citeLeft) + '</span>' + citeRight + '</div>' +
    '</article>';
  }

  function renderPlaceInspector(ctx) {
    var i18n = Atlas.i18n;
    var sym = Atlas.symbology;
    var esc = i18n.esc;
    var place = ctx.place;
    var headerEl = document.getElementById('inspector-header');
    var controlsEl = document.getElementById('inspector-controls');
    var bodyEl = document.getElementById('inspector-body');

    var metaParts = [];
    if (place.landestheil) metaParts.push(esc(place.landestheil));
    var kindLabel = i18n.getLang() === 'en' && place.kind_en ? place.kind_en : place.kind;
    if (kindLabel) metaParts.push(esc(kindLabel));
    if (place.wuestung) metaParts.push(esc(i18n.t('wuestung_tag')));
    if (place.elevation_m != null) {
      var elev = '<span class="num">' + i18n.fmt(Math.round(place.elevation_m)) + ' m</span>';
      if (place.elevation_fuss != null) {
        elev += ' (<span class="num">' + i18n.fmt(Math.round(place.elevation_fuss)) + '</span> ' + esc(i18n.t('preuss_fuss')) + ')';
      }
      metaParts.push(elev);
    }
    if (place.inhabitants_1867 != null && place.inhabitants_1867 > 0) {
      metaParts.push('<span class="num">' + i18n.fmt(place.inhabitants_1867) + '</span> ' + esc(i18n.t('inhabitants')));
    }
    if (place.houses_1867 != null && place.houses_1867 > 0) {
      metaParts.push('<span class="num">' + i18n.fmt(place.houses_1867) + '</span> ' + esc(i18n.t('houses')));
    }

    var links = [];
    var gazUrl = place.edition_url || (place.gazetteer_page ? editionPageUrl(ctx.editionBaseUrl, place.gazetteer_page) : '');
    if (gazUrl && place.gazetteer_page) {
      links.push('<a href="' + esc(gazUrl) + '" target="_blank" rel="noopener">' + esc(i18n.t('gazetteer_page')) + ' <span class="num">' + esc(place.gazetteer_page) + '</span></a>');
    }
    if (place.geonames) {
      links.push('<a href="https://www.geonames.org/' + encodeURIComponent(place.geonames) + '" target="_blank" rel="noopener">' + esc(i18n.t('geonames')) + ' <span class="mono">' + esc(place.geonames) + '</span></a>');
    }

    headerEl.innerHTML =
      '<h2 class="place-name">' + esc(place.name) + '</h2>' +
      (metaParts.length ? '<div class="place-meta">' + metaParts.map(function (m) { return '<span>' + m + '</span>'; }).join('') + '</div>' : '') +
      (links.length ? '<div class="place-links">' + links.join('') + '</div>' : '');

    controlsEl.innerHTML =
      '<div class="seg-control" role="group">' +
        '<button type="button" class="seg-btn" data-insp-scope="active" aria-pressed="' + (!ctx.showAllLayers ? 'true' : 'false') + '">' +
          esc(i18n.t('active_layers_only')) + ' (<span class="num">' + i18n.fmt(ctx.activeRecords.length) + '</span>)</button>' +
        '<button type="button" class="seg-btn" data-insp-scope="all" aria-pressed="' + (ctx.showAllLayers ? 'true' : 'false') + '">' +
          esc(i18n.t('all_layers_here')) + ' (<span class="num">' + i18n.fmt(ctx.allRecords.length) + '</span>)</button>' +
      '</div>';

    controlsEl.querySelectorAll('[data-insp-scope]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        ctx.onToggleScope(btn.getAttribute('data-insp-scope') === 'all');
      });
    });

    var list = ctx.showAllLayers ? ctx.allRecords : ctx.activeRecords;
    if (!list.length) {
      bodyEl.innerHTML = '<p class="empty-note">' + esc(i18n.t('no_records_place')) + '</p>';
      return;
    }

    var byLayer = {};
    var order = [];
    list.forEach(function (rec) {
      var lid = rec.layer || 'unknown';
      if (!byLayer[lid]) {
        byLayer[lid] = [];
        order.push(lid);
      }
      byLayer[lid].push(rec);
    });

    var html = order.map(function (lid) {
      var lMeta = ctx.layerMap[lid] || { id: lid, de: lid, en: lid };
      var items = byLayer[lid];
      return '<section class="rec-group">' +
        '<div class="rec-group-head">' +
          '<span class="layer-glyph">' + sym.svgGlyph(lid, { size: 15, layerMeta: lMeta }) + '</span>' +
          '<h3>' + esc(i18n.pick(lMeta)) + '</h3>' +
          '<span class="rec-group-count num">' + i18n.fmt(items.length) + '</span>' +
        '</div>' +
        items.map(function (r) {
          return renderRecordCard(r, { query: ctx.query, editionBaseUrl: ctx.editionBaseUrl });
        }).join('') +
      '</section>';
    }).join('');

    bodyEl.innerHTML = html;
  }

  Atlas.inspector = {
    renderPlaceInspector: renderPlaceInspector,
    renderRecordCard: renderRecordCard,
    editionPageUrl: editionPageUrl
  };
})(window);
