(function (global) {
  'use strict';

  var Atlas = global.ReussAtlas = global.ReussAtlas || {};

  var DISTRICT_KEYS = ['Gera', 'Schleiz', 'Lobenstein-Ebersdorf'];

  function districtColorVar(key) {
    if (key === 'Gera') return 'var(--dist-gera)';
    if (key === 'Schleiz') return 'var(--dist-schleiz)';
    return 'var(--dist-lobenstein)';
  }

  function shortDistrictLabel(key) {
    var en = Atlas.i18n.getLang() === 'en';
    if (key === 'Gera') return en ? 'Gera (Lowland)' : 'Gera (Unterland)';
    if (key === 'Schleiz') return en ? 'Schleiz (Wisenta Land)' : 'Schleiz (Wisentaland)';
    return en ? 'Lobenstein-Ebersdorf (Upland)' : 'Lobenstein-Ebersdorf (Oberland)';
  }

  function buildElevationChart(rows) {
    var i18n = Atlas.i18n;
    var esc = i18n.esc;
    var maxElev = Math.max.apply(null, rows.map(function (r) { return r.mean_elev_m || 0; }).concat([650]));
    var w = 720, barH = 22, gap = 14, left = 228, right = 66;
    var chartW = w - left - right;
    var h = rows.length * (barH + gap) + 12;

    var bars = rows.map(function (r, idx) {
      var y = 6 + idx * (barH + gap);
      var bw = Math.max(4, Math.round((r.mean_elev_m / maxElev) * chartW));
      return '<g>' +
        '<text x="' + (left - 12) + '" y="' + (y + 15) + '" text-anchor="end" fill="var(--ink)" font-size="12" font-family="var(--serif)">' + esc(shortDistrictLabel(r.key)) + '</text>' +
        '<rect x="' + left + '" y="' + y + '" width="' + chartW + '" height="' + barH + '" fill="var(--paper-2)" rx="2"/>' +
        '<rect x="' + left + '" y="' + y + '" width="' + bw + '" height="' + barH + '" fill="' + districtColorVar(r.key) + '" fill-opacity="0.82" rx="2"/>' +
        '<text x="' + (left + bw + 8) + '" y="' + (y + 15) + '" fill="var(--ink)" font-size="12" font-family="var(--sans)" class="num">' + i18n.fmt(Math.round(r.mean_elev_m)) + ' m</text>' +
      '</g>';
    }).join('');

    return '<svg class="svg-chart" viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + esc(i18n.t('district_profile_title')) + '">' + bars + '</svg>';
  }

  function buildRealmDensityChart(rows, realms) {
    var i18n = Atlas.i18n;
    var esc = i18n.esc;
    var w = 720, left = 228, right = 56, barH = 18, gap = 14;
    var chartW = w - left - right;
    var h = rows.length * (barH + gap) + 34;

    var maxTotal = Math.max.apply(null, rows.map(function (r) { return r.total_records || 0; }).concat([1]));

    var legend = realms.map(function (rm, i) {
      var lx = left + i * 94;
      return '<g transform="translate(' + lx + ', 6)">' +
        '<rect width="9" height="9" y="1" rx="1.5" fill="' + esc(rm.color) + '"/>' +
        '<text x="13" y="9.5" fill="var(--ink-2)" font-size="10.5" font-family="var(--sans)">' + esc(i18n.pick(rm).split('&')[0].trim()) + '</text>' +
      '</g>';
    }).join('');

    var bars = rows.map(function (r, idx) {
      var y = 28 + idx * (barH + gap);
      var x = left;
      var segs = realms.map(function (rm) {
        var c = r.byRealm[rm.id] || 0;
        var sw = (c / maxTotal) * chartW;
        var out = sw > 0.5
          ? '<rect x="' + x.toFixed(1) + '" y="' + y + '" width="' + sw.toFixed(1) + '" height="' + barH + '" fill="' + esc(rm.color) + '" fill-opacity="0.88"><title>' + esc(i18n.pick(rm)) + ': ' + c + '</title></rect>'
          : '';
        x += sw;
        return out;
      }).join('');
      return '<g>' +
        '<text x="' + (left - 12) + '" y="' + (y + 13) + '" text-anchor="end" fill="var(--ink)" font-size="12" font-family="var(--serif)">' + esc(shortDistrictLabel(r.key)) + '</text>' +
        '<rect x="' + left + '" y="' + y + '" width="' + chartW + '" height="' + barH + '" fill="var(--paper-2)" rx="2"/>' +
        segs +
        '<text x="' + (x + 7).toFixed(1) + '" y="' + (y + 13) + '" fill="var(--ink-2)" font-size="11.5" font-family="var(--sans)" class="num">' + i18n.fmt(r.total_records) + '</text>' +
      '</g>';
    }).join('');

    return '<svg class="svg-chart" viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + esc(i18n.t('realm_density_title')) + '">' + legend + bars + '</svg>';
  }

  function renderCompareTab(container, ctx) {
    var i18n = Atlas.i18n;
    var esc = i18n.esc;
    var bundle = ctx.bundle;
    var districts = bundle.districts || {};

    var rows = DISTRICT_KEYS.map(function (key) {
      var d = districts[key] || {};
      var places = (bundle.places || []).filter(function (p) { return p.landestheil === key; });
      var wuestungen = places.filter(function (p) { return p.wuestung; }).length;
      var recs = ctx.allItems.filter(function (r) { return r.landestheil === key; });
      var byRealm = {};
      recs.forEach(function (r) {
        var rm = r.realm || (ctx.layerMap[r.layer] && ctx.layerMap[r.layer].realm) || 'nature';
        byRealm[rm] = (byRealm[rm] || 0) + 1;
      });
      var elevSum = 0, elevN = 0;
      places.forEach(function (p) { if (p.elevation_m != null) { elevSum += p.elevation_m; elevN++; } });
      var meanElev = d.mean_elev_m != null ? d.mean_elev_m : (elevN ? elevSum / elevN : 0);
      var pop = d.inhabitants_1867 || places.reduce(function (acc, p) { return acc + (p.inhabitants_1867 || 0); }, 0);
      return {
        key: key,
        label: i18n.pick(d) || key,
        mean_elev_m: meanElev,
        inhabitants_1867: pop,
        place_count: places.length,
        wuestungen: wuestungen,
        total_records: recs.length,
        byRealm: byRealm
      };
    });

    var tableRows = rows.map(function (r) {
      return '<tr>' +
        '<td><span class="dist-swatch" style="background:' + districtColorVar(r.key) + '"></span><span class="serif">' + esc(r.label) + '</span></td>' +
        '<td class="num">' + i18n.fmt(Math.round(r.mean_elev_m)) + ' m</td>' +
        '<td class="num">' + i18n.fmt(r.inhabitants_1867) + '</td>' +
        '<td class="num">' + i18n.fmt(r.place_count) + '</td>' +
        '<td class="num">' + i18n.fmt(r.wuestungen) + '</td>' +
        '<td class="num">' + i18n.fmt(r.total_records) + '</td>' +
      '</tr>';
    }).join('');

    container.innerHTML =
      '<section class="compare-section">' +
        '<h3>' + esc(i18n.t('district_profile_title')) + '</h3>' +
        '<table class="data-table">' +
          '<thead><tr>' +
            '<th>' + esc(i18n.t('col_district')) + '</th>' +
            '<th class="num">' + esc(i18n.t('col_elev')) + '</th>' +
            '<th class="num">' + esc(i18n.t('col_pop')) + '</th>' +
            '<th class="num">' + esc(i18n.t('col_places')) + '</th>' +
            '<th class="num">' + esc(i18n.t('col_wuestungen')) + '</th>' +
            '<th class="num">' + esc(i18n.t('col_records')) + '</th>' +
          '</tr></thead>' +
          '<tbody>' + tableRows + '</tbody>' +
        '</table>' +
      '</section>' +
      '<section class="compare-section">' +
        buildElevationChart(rows) +
      '</section>' +
      '<section class="compare-section">' +
        '<h3>' + esc(i18n.t('realm_density_title')) + '</h3>' +
        buildRealmDensityChart(rows, ctx.realms) +
      '</section>';
  }

  function renderRegionalTab(container, ctx) {
    var i18n = Atlas.i18n;
    var esc = i18n.esc;
    var regionalItems = ctx.allItems.filter(function (r) {
      return !r.place_id || r.precision === 'district_level' || r.precision === 'territory_wide';
    });

    var layerOptions = ctx.layers.map(function (l) {
      return '<option value="' + esc(l.id) + '">' + esc(i18n.pick(l)) + '</option>';
    }).join('');

    container.innerHTML =
      '<div class="regional-toolbar">' +
        '<select id="reg-dist">' +
          '<option value="all">' + esc(i18n.t('regional_all_districts')) + '</option>' +
          '<option value="territory">' + esc(i18n.t('regional_territory')) + '</option>' +
          '<option value="Gera">Gera</option>' +
          '<option value="Schleiz">Schleiz</option>' +
          '<option value="Lobenstein-Ebersdorf">Lobenstein-Ebersdorf</option>' +
        '</select>' +
        '<select id="reg-layer">' +
          '<option value="all">' + esc(i18n.t('regional_all_layers')) + '</option>' +
          layerOptions +
        '</select>' +
        '<input type="search" id="reg-search" placeholder="' + esc(i18n.t('regional_search')) + '">' +
        '<span class="filter-count num" id="reg-count"></span>' +
      '</div>' +
      '<div class="regional-list" id="reg-list"></div>';

    var distSel = container.querySelector('#reg-dist');
    var layerSel = container.querySelector('#reg-layer');
    var searchInp = container.querySelector('#reg-search');
    var countEl = container.querySelector('#reg-count');
    var listEl = container.querySelector('#reg-list');
    var shownLimit = 80;

    function drawList(resetLimit) {
      if (resetLimit) shownLimit = 80;
      var dVal = distSel.value;
      var lVal = layerSel.value;
      var q = searchInp.value.trim();
      var qFold = i18n.fold(q);
      var filtered = regionalItems.filter(function (r) {
        if (dVal === 'territory' && r.landestheil) return false;
        if (dVal !== 'all' && dVal !== 'territory' && r.landestheil !== dVal) return false;
        if (lVal !== 'all' && r.layer !== lVal) return false;
        if (qFold) {
          var hay = i18n.fold([r.subject, r.subject_en, r.attribute, r.value, r.quote, r.place_text, r.extent].join(' '));
          if (hay.indexOf(qFold) < 0) return false;
        }
        return true;
      });
      countEl.textContent = i18n.fmt(filtered.length) + ' ' + i18n.t('records_unit');
      if (!filtered.length) {
        listEl.innerHTML = '<p class="empty-note">' + esc(i18n.t('regional_none')) + '</p>';
        return;
      }
      var html = filtered.slice(0, shownLimit).map(function (r) {
        return Atlas.inspector.renderRecordCard(r, { query: q, editionBaseUrl: ctx.editionBaseUrl });
      }).join('');
      if (filtered.length > shownLimit) {
        var remaining = filtered.length - shownLimit;
        var moreLbl = i18n.getLang() === 'en'
          ? 'Show more (' + i18n.fmt(remaining) + ' remaining)'
          : 'Weitere anzeigen (' + i18n.fmt(remaining) + ' weitere)';
        html += '<div style="padding:12px 0"><button type="button" class="tool-pill" id="reg-more">' + esc(moreLbl) + '</button></div>';
      }
      listEl.innerHTML = html;
      var moreBtn = listEl.querySelector('#reg-more');
      if (moreBtn) {
        moreBtn.addEventListener('click', function () {
          shownLimit += 100;
          drawList(false);
        });
      }
    }

    distSel.addEventListener('change', function () { drawList(true); });
    layerSel.addEventListener('change', function () { drawList(true); });
    searchInp.addEventListener('input', function () { drawList(true); });
    drawList(true);
  }

  function renderAuditTab(container, ctx) {
    var i18n = Atlas.i18n;
    var esc = i18n.esc;
    var meta = ctx.bundle.meta || {};
    var all = ctx.allItems;
    var totalAll = all.length || 1;
    var precCounts = { exact_place: 0, water_feature: 0, district_level: 0, territory_wide: 0 };
    all.forEach(function (r) {
      var p = r.precision || (r.place_id ? 'exact_place' : (r.landestheil ? 'district_level' : 'territory_wide'));
      if (precCounts[p] == null) precCounts[p] = 0;
      precCounts[p]++;
    });
    var geocodedTotal = (precCounts.exact_place || 0) + (precCounts.water_feature || 0);

    var metricRows = [
      [i18n.t('metric_pages'), i18n.fmt(meta.total_pages || 856)],
      [i18n.t('metric_units'), i18n.fmt(meta.total_units || 0)],
      [i18n.t('metric_statements'), i18n.fmt(meta.total_statements || (ctx.bundle.records || []).length)],
      [i18n.t('metric_events'), i18n.fmt(meta.total_events || (ctx.bundle.events || []).length)],
      [i18n.t('metric_quote_rate'), i18n.fmtPct(meta.exact_quote_rate || 0)],
      [i18n.t('metric_geocoded'), i18n.fmt(geocodedTotal) + ' (' + i18n.fmtPct(geocodedTotal / totalAll) + ')']
    ].map(function (pair) {
      return '<tr><td>' + esc(pair[0]) + '</td><td class="num">' + esc(pair[1]) + '</td></tr>';
    }).join('');

    var precRows = ['exact_place', 'water_feature', 'district_level', 'territory_wide'].map(function (k) {
      var n = precCounts[k] || 0;
      return '<tr><td>' + esc(i18n.t('prec_' + k)) + '</td><td class="num">' + i18n.fmt(n) + '</td><td class="num">' + i18n.fmtPct(n / totalAll) + '</td></tr>';
    }).join('');

    var layerDownloads = ctx.layers.map(function (l) {
      var count = all.filter(function (r) { return r.layer === l.id; }).length;
      return '<a class="download-link" href="data/layers/' + esc(l.id) + '.geojson" download="' + esc(l.id) + '.geojson">' +
        '<span>' + esc(i18n.pick(l)) + '</span>' +
        '<span class="count num">' + i18n.fmt(count) + '</span>' +
      '</a>';
    }).join('');

    container.innerHTML =
      '<section class="compare-section">' +
        '<h3>' + esc(i18n.t('audit_metrics_title')) + '</h3>' +
        '<table class="data-table"><tbody>' + metricRows + '</tbody></table>' +
      '</section>' +
      '<section class="compare-section">' +
        '<h3>' + esc(i18n.t('audit_precision_title')) + '</h3>' +
        '<table class="data-table"><tbody>' + precRows + '</tbody></table>' +
      '</section>' +
      '<section class="compare-section">' +
        '<h3>' + esc(i18n.t('audit_downloads_title')) + '</h3>' +
        '<a class="download-link" href="#download-bundle" id="btn-dl-bundle">' +
          '<span><strong>' + esc(i18n.t('bundle_full')) + '</strong></span>' +
          '<span class="count mono">JSON</span>' +
        '</a>' +
        '<div class="download-grid">' + layerDownloads + '</div>' +
      '</section>';

    var dlBtn = container.querySelector('#btn-dl-bundle');
    if (dlBtn) {
      dlBtn.addEventListener('click', function (e) {
        e.preventDefault();
        var blob = new Blob([JSON.stringify(ctx.bundle)], { type: 'application/json' });
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = 'reuss_1870_gis_bundle.json';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      });
    }
  }

  function renderTab(tab, ctx) {
    var body = document.getElementById('modal-body');
    if (tab === 'regional') renderRegionalTab(body, ctx);
    else if (tab === 'audit') renderAuditTab(body, ctx);
    else renderCompareTab(body, ctx);
  }

  Atlas.compare = {
    renderTab: renderTab
  };
})(window);
