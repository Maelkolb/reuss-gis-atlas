(function (global) {
  'use strict';

  var Atlas = global.ReussAtlas = global.ReussAtlas || {};

  var STRINGS = {
    de: {
      page_title: 'Themenatlas Reuß j. L. (Brückner 1870)',
      skip_map: 'Zur Karte springen',
      toggle_layers: 'Ebenen- und Filterleiste umschalten',
      atlas_title: 'Reuß j. L. 1870',
      atlas_sub: 'Themenatlas nach Brückner',
      search_placeholder: 'Ort, Art, Kultur, Zitat suchen',
      search_aria: 'Atlas durchsuchen',
      clear_search: 'Suche leeren',
      basemap_switch: 'Kartengrundlage wählen',
      base_atlas: 'Atlas',
      base_topplus: 'TopPlus',
      compare_audit: 'Vergleich & Nachweis',
      compare_short: 'Vergleich',
      edition_link: 'Edition',
      switch_lang: 'Sprache wechseln',
      switch_theme: 'Hell- und Dunkelmodus umschalten',
      presets_heading: 'Themenkarten',
      reset_all: 'Zurücksetzen',
      filters_heading: 'Filter',
      filter_status: 'Zeitstand',
      status_all: 'Alle',
      status_observed: 'um 1870',
      status_historical: 'Historisch',
      status_declining: 'Rückgängig / erloschen',
      status_expanding: 'Zunehmend / neu',
      status_assessed: 'Bewertet',
      status_unknown: 'Unbestimmt',
      filter_part: 'Werkteil',
      part_all: 'Gesamtwerk',
      part_t1: 'Teil I (Landeskunde)',
      part_t2: 'Teil II (Ortskunde)',
      timeline_label: 'Zeitraum',
      year_from: 'Anfangsjahr',
      year_to: 'Endjahr',
      layers_heading: 'Ebenen',
      clear_layers: 'Keine',
      all_layers: 'Alle',
      map_aria: 'Interaktive Themenkarte des Fürstenthums Reuß jüngerer Linie',
      zoom_in: 'Vergrößern',
      zoom_out: 'Verkleinern',
      reset_extent: 'Gesamtansicht',
      toggle_legend: 'Legende umschalten',
      legend_heading: 'Legende',
      collapse_legend: 'Legende ein- oder ausklappen',
      close_inspector: 'Ortsansicht schließen',
      close_modal: 'Fenster schließen',
      tab_compare: 'Unterland & Oberland',
      tab_regional: 'Landes- & Bezirksaussagen',
      tab_audit: 'Methodik & Daten',
      legend_declining: 'Rückgängig / erloschen',
      legend_wuestung: 'Wüstung',
      legend_size: 'Größe nach Belegzahl',
      legend_elevation: 'Höhenstufen (m ü. NN)',
      legend_empty: 'Keine Ebene ausgewählt',
      places_group: 'Orte',
      subjects_group: 'Themen & Arten',
      regional_group: 'Überregionale Aussagen',
      inhabitants: 'Einwohner',
      houses: 'Häuser',
      preuss_fuss: 'preuß. Fuß',
      gazetteer_page: 'Ortsartikel S.',
      geonames: 'GeoNames',
      edition_page: 'Brückner 1870, S.',
      active_layers_only: 'Aktive Ebenen',
      all_layers_here: 'Alle Ebenen am Ort',
      no_records_place: 'Keine Einträge für die gewählten Filter an diesem Ort.',
      wuestung_tag: 'Wüstung',
      quote_exact: 'wortgetreu belegt',
      quote_norm: 'normalisiert belegt',
      district_profile_title: 'Höhenprofil und Belegdichte der drei Landestheile',
      realm_density_title: 'Themenverteilung nach Sachbereichen',
      col_district: 'Landestheil',
      col_elev: 'Mittl. Höhe',
      col_pop: 'Einwohner 1867',
      col_places: 'Orte',
      col_wuestungen: 'Wüstungen (kartiert)',
      col_records: 'Belege',
      regional_all_districts: 'Alle Räume',
      regional_territory: 'Gesamtstaat / überregional',
      regional_all_layers: 'Alle Ebenen',
      regional_search: 'Aussagen und Zitate filtern',
      regional_none: 'Keine überregionalen Aussagen für diese Auswahl.',
      audit_metrics_title: 'Extraktions- und Geokodierungsnachweis (fons)',
      audit_precision_title: 'Räumliche Zuordnung',
      audit_downloads_title: 'Datenexport (JSON & GeoJSON)',
      metric_pages: 'Ausgewertete Buchseiten',
      metric_units: 'Texteinheiten (Units)',
      metric_statements: 'Extrahierte Sachaussagen',
      metric_events: 'Datierte historische Ereignisse',
      metric_quote_rate: 'Wortgetreue Zitatprüfung',
      metric_geocoded: 'Punktgenau / gewässerbezogen verortet',
      prec_exact_place: 'Ortsgenau (exact_place)',
      prec_water_feature: 'Gewässer / Flur (water_feature)',
      prec_district_level: 'Landestheil / Bezirk (district_level)',
      prec_territory_wide: 'Gesamtstaat (territory_wide)',
      bundle_full: 'Gesamtpaket (gis_bundle.json)',
      loading_error: 'Kein Datenpaket gefunden. Bitte build_site.py oder geocode_and_layers.py ausführen.',
      tiles_offline_notice: 'Kartendienst nicht erreichbar, Atlas-Vektorkarte aktiv.',
      part_t1_short: 'Teil I',
      part_t2_short: 'Teil II',
      records_unit: 'Belege',
      places_unit: 'Orte',
      basemap_mobile_label: 'Kartengrundlage'
    },
    en: {
      page_title: 'Thematic GIS Atlas of Reuss Younger Line (Brückner 1870)',
      skip_map: 'Skip to map',
      toggle_layers: 'Toggle layers and filters panel',
      atlas_title: 'Reuss Younger Line 1870',
      atlas_sub: 'Thematic Atlas after Brückner',
      search_placeholder: 'Search place, species, crop, quote',
      search_aria: 'Search atlas',
      clear_search: 'Clear search',
      basemap_switch: 'Select basemap',
      base_atlas: 'Atlas',
      base_topplus: 'TopPlus',
      compare_audit: 'Compare & Audit',
      compare_short: 'Compare',
      edition_link: 'Edition',
      switch_lang: 'Switch language',
      switch_theme: 'Toggle light and dark theme',
      presets_heading: 'Thematic maps',
      reset_all: 'Reset',
      filters_heading: 'Filters',
      filter_status: 'Temporal status',
      status_all: 'All',
      status_observed: 'c. 1870',
      status_historical: 'Historical',
      status_declining: 'Declining / extinct',
      status_expanding: 'Expanding / new',
      status_assessed: 'Assessed',
      status_unknown: 'Unspecified',
      filter_part: 'Book part',
      part_all: 'Whole book',
      part_t1: 'Part I (Thematic)',
      part_t2: 'Part II (Topography)',
      timeline_label: 'Time span',
      year_from: 'Start year',
      year_to: 'End year',
      layers_heading: 'Layers',
      clear_layers: 'None',
      all_layers: 'All',
      map_aria: 'Interactive thematic map of the Principality of Reuss Younger Line',
      zoom_in: 'Zoom in',
      zoom_out: 'Zoom out',
      reset_extent: 'Reset extent',
      toggle_legend: 'Toggle legend',
      legend_heading: 'Legend',
      collapse_legend: 'Collapse or expand legend',
      close_inspector: 'Close place inspector',
      close_modal: 'Close dialogue',
      tab_compare: 'Lowland & Upland',
      tab_regional: 'Regional & Territorial',
      tab_audit: 'Method & Data',
      legend_declining: 'Declining / extinct',
      legend_wuestung: 'Deserted village',
      legend_size: 'Sized by record count',
      legend_elevation: 'Elevation bands (m a.s.l.)',
      legend_empty: 'No layers selected',
      places_group: 'Places',
      subjects_group: 'Subjects & taxa',
      regional_group: 'Regional statements',
      inhabitants: 'inhabitants',
      houses: 'houses',
      preuss_fuss: 'Prussian ft',
      gazetteer_page: 'Place article p.',
      geonames: 'GeoNames',
      edition_page: 'Brückner 1870, p.',
      active_layers_only: 'Active layers',
      all_layers_here: 'All layers here',
      no_records_place: 'No records match the current filters at this place.',
      wuestung_tag: 'Deserted settlement',
      quote_exact: 'verbatim verified',
      quote_norm: 'normalised match',
      district_profile_title: 'Elevation profile and record density across the three districts',
      realm_density_title: 'Thematic distribution by realm',
      col_district: 'District',
      col_elev: 'Mean elev.',
      col_pop: 'Population 1867',
      col_places: 'Places',
      col_wuestungen: 'Deserted (mapped)',
      col_records: 'Records',
      regional_all_districts: 'All areas',
      regional_territory: 'Whole principality / supra-regional',
      regional_all_layers: 'All layers',
      regional_search: 'Filter statements and quotes',
      regional_none: 'No regional statements match this selection.',
      audit_metrics_title: 'Extraction and geocoding provenance (fons)',
      audit_precision_title: 'Spatial precision breakdown',
      audit_downloads_title: 'Data downloads (JSON & GeoJSON)',
      metric_pages: 'Pages processed',
      metric_units: 'Text units',
      metric_statements: 'Extracted statements',
      metric_events: 'Dated historical events',
      metric_quote_rate: 'Verbatim quote verification',
      metric_geocoded: 'Exact place or water feature',
      prec_exact_place: 'Exact settlement (exact_place)',
      prec_water_feature: 'Water or terrain feature (water_feature)',
      prec_district_level: 'District level (district_level)',
      prec_territory_wide: 'Whole principality (territory_wide)',
      bundle_full: 'Full bundle (gis_bundle.json)',
      loading_error: 'No data bundle found. Run build_site.py or geocode_and_layers.py.',
      tiles_offline_notice: 'Tile service unavailable; using offline Atlas vector basemap.',
      part_t1_short: 'Part I',
      part_t2_short: 'Part II',
      records_unit: 'records',
      places_unit: 'places',
      basemap_mobile_label: 'Basemap'
    }
  };

  var DEFAULT_REALMS = [
    { id: 'nature', de: 'Natur & Ökologie', en: 'Nature & Ecology', color: '#278a6c' },
    { id: 'landuse', de: 'Landnutzung & Landwirtschaft', en: 'Land Use & Agriculture', color: '#6a7f1c' },
    { id: 'economy', de: 'Gewerbe & Bergbau', en: 'Mining & Industry', color: '#c0582c' },
    { id: 'society', de: 'Gesellschaft & Kultur', en: 'Society & Culture', color: '#8e4f9a' },
    { id: 'history', de: 'Geschichte & Staat', en: 'History & State', color: '#b8393f' }
  ];

  var DEFAULT_LAYERS = [
    { id: 'relief_geology', realm: 'nature', de: 'Relief & Geologie', en: 'Relief & Geology', color: '#7d6245', symbol: 'triangle' },
    { id: 'hydrology_waters', realm: 'nature', de: 'Gewässer & Hydrologie', en: 'Waters & Hydrology', color: '#284868', symbol: 'wave' },
    { id: 'climate_weather', realm: 'nature', de: 'Klima & Witterung', en: 'Climate & Weather', color: '#457896', symbol: 'ring' },
    { id: 'flora_vegetation', realm: 'nature', de: 'Flora & Vegetation', en: 'Flora & Vegetation', color: '#278a6c', symbol: 'leaf' },
    { id: 'fauna_wildlife', realm: 'nature', de: 'Fauna & Tierwelt', en: 'Fauna & Wildlife', color: '#1e6f5c', symbol: 'circle' },
    { id: 'land_use_cover', realm: 'landuse', de: 'Bodennutzung & Flur', en: 'Land Cover & Use', color: '#6a7f1c', symbol: 'square' },
    { id: 'agriculture_crops', realm: 'landuse', de: 'Ackerbau & Kulturen', en: 'Arable Crops & Farming', color: '#b07d0c', symbol: 'diamond' },
    { id: 'livestock_pastoral', realm: 'landuse', de: 'Viehzucht & Teichwirtschaft', en: 'Livestock & Fishponds', color: '#8f6a28', symbol: 'hex' },
    { id: 'forestry_timber', realm: 'landuse', de: 'Forstwirtschaft & Flößerei', en: 'Forestry & Timber', color: '#2e6438', symbol: 'pine' },
    { id: 'mining_quarrying', realm: 'economy', de: 'Bergbau, Brüche & Hämmer', en: 'Mining, Quarries & Forges', color: '#474b6e', symbol: 'pick' },
    { id: 'industry_mills_trade', realm: 'economy', de: 'Gewerbe, Mühlen & Verkehr', en: 'Industry, Mills & Transport', color: '#c0582c', symbol: 'cog' },
    { id: 'demography_settlement', realm: 'society', de: 'Bevölkerung & Siedlung', en: 'Demography & Settlement', color: '#8e4f9a', symbol: 'pop' },
    { id: 'housing_dress_diet', realm: 'society', de: 'Hausbau, Tracht & Kost', en: 'Housing, Dress & Diet', color: '#a85c74', symbol: 'house' },
    { id: 'dialect_custom_folklore', realm: 'society', de: 'Mundart, Brauch & Sage', en: 'Dialect, Custom & Folklore', color: '#7456a3', symbol: 'star4' },
    { id: 'health_church_school', realm: 'society', de: 'Gesundheit, Kirche & Schule', en: 'Health, Church & Schools', color: '#2f6aa6', symbol: 'cross' },
    { id: 'state_jurisdiction', realm: 'history', de: 'Territorium & Verwaltung', en: 'Territory & Jurisdiction', color: '#3a4f8f', symbol: 'shield' },
    { id: 'historical_event', realm: 'history', de: 'Historische Ereignisse', en: 'Historical Events', color: '#b8393f', symbol: 'star8' },
    { id: 'monument_antiquity', realm: 'history', de: 'Burgen, Funde & Denkmäler', en: 'Castles, Finds & Monuments', color: '#8c3b2b', symbol: 'tower' }
  ];

  var DEFAULT_PRESETS = [
    { id: 'ecology_altitude', de: 'Natur & Höhenstufen', en: 'Nature & Altitude', layers: ['relief_geology', 'flora_vegetation', 'fauna_wildlife'], basemap: 'atlas' },
    { id: 'landuse_farming', de: 'Landnutzung & Ackerbau', en: 'Land Use & Farming', layers: ['land_use_cover', 'agriculture_crops', 'livestock_pastoral'], basemap: 'atlas' },
    { id: 'waters_forests', de: 'Gewässer & Wälder', en: 'Waters & Forests', layers: ['hydrology_waters', 'forestry_timber', 'livestock_pastoral'], basemap: 'atlas' },
    { id: 'mining_crafts', de: 'Bergbau & Gewerbe', en: 'Mining & Industry', layers: ['mining_quarrying', 'industry_mills_trade'], basemap: 'atlas' },
    { id: 'society_settlements', de: 'Gesellschaft & Siedlung', en: 'Society & Settlements', layers: ['demography_settlement', 'dialect_custom_folklore', 'health_church_school'], basemap: 'atlas' },
    { id: 'history_timeline', de: 'Geschichte 999–1870', en: 'Historical Events 999–1870', layers: ['historical_event', 'monument_antiquity', 'state_jurisdiction'], basemap: 'atlas', timeline: true }
  ];

  function getLang() {
    return document.documentElement.getAttribute('data-ui') === 'en' ? 'en' : 'de';
  }

  function t(key) {
    var lang = getLang();
    return (STRINGS[lang] && STRINGS[lang][key]) || STRINGS.de[key] || key;
  }

  function pick(obj, deKey, enKey) {
    if (!obj) return '';
    if (getLang() === 'en') return obj[enKey || 'en'] || obj[deKey || 'de'] || '';
    return obj[deKey || 'de'] || obj[enKey || 'en'] || '';
  }

  function fmt(n) {
    if (n == null || isNaN(n)) return '–';
    return Number(n).toLocaleString(getLang() === 'en' ? 'en-GB' : 'de-DE');
  }

  function fmtPct(ratio) {
    if (ratio == null || isNaN(ratio)) return '–';
    var val = ratio <= 1 ? ratio * 100 : ratio;
    return val.toLocaleString(getLang() === 'en' ? 'en-GB' : 'de-DE', { maximumFractionDigits: 1 }) + ' %';
  }

  function esc(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function fold(str) {
    return String(str == null ? '' : str)
      .toLowerCase()
      .replace(/ß/g, 'ss')
      .replace(/ä/g, 'a')
      .replace(/ö/g, 'o')
      .replace(/ü/g, 'u')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');
  }

  function highlightText(text, query) {
    var safe = esc(text);
    if (!query || query.length < 2) return safe;
    var escaped = query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    try {
      var re = new RegExp('(' + escaped + ')', 'gi');
      return safe.replace(re, '<mark>$1</mark>');
    } catch (e) {
      return safe;
    }
  }

  var ATTR_DE = {
    'elevation': 'Höhenlage',
    'altitude': 'Höhenlage',
    'source elevation': 'Quellhöhe',
    'summit elevation': 'Gipfelhöhe',
    'altitude range': 'Höhenspanne',
    'hypsometric elevation range': 'Höhenspanne',
    'area': 'Fläche',
    'total area': 'Gesamtfläche',
    'population': 'Einwohnerzahl',
    'population count': 'Einwohnerzahl',
    'total population': 'Gesamtbevölkerung',
    'headcount': 'Personenzahl',
    'number of inhabitants': 'Einwohnerzahl',
    'presence': 'Vorkommen',
    'occurrence': 'Vorkommen',
    'count': 'Anzahl',
    'livestock inventory': 'Viehbestand',
    'livestock numbers': 'Viehbestand',
    'livestock count': 'Viehbestand',
    'paving material': 'Pflastermaterial',
    'soil': 'Bodenbeschaffenheit',
    'location': 'Lage',
    'habitat': 'Standort',
    'crop': 'Anbaufrucht',
    'yield': 'Ertrag',
    'depth': 'Tiefe',
    'length': 'Länge',
    'width': 'Breite',
    'foundation': 'Gründung',
    'establishment': 'Errichtung',
    'construction year': 'Baujahr',
    'composition': 'Zusammensetzung',
    'damage': 'Schaden',
    'destruction': 'Zerstörung',
    'destruction by fire': 'Brandzerstörung',
    'extent of destruction': 'Ausmaß der Zerstörung',
    'extent': 'Umfang',
    'pupil count': 'Schülerzahl',
    'capital amount': 'Kapitalbetrag',
    'remains': 'Überreste',
    'deserted settlement': 'Wüstung'
  };

  function translateAttribute(attr) {
    if (!attr) return '';
    if (getLang() === 'en') return attr;
    var key = String(attr).trim().toLowerCase();
    return ATTR_DE[key] || attr;
  }

  function statusLabel(code) {
    var map = {
      observed: 'status_observed',
      historical: 'status_historical',
      declining_extinct: 'status_declining',
      expanding_new: 'status_expanding',
      assessed: 'status_assessed',
      unknown: 'status_unknown'
    };
    return t(map[code] || 'status_unknown');
  }

  function applyDomTranslations() {
    document.title = t('page_title');
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var key = el.getAttribute('data-i18n');
      if (el.id === 'btn-compare' && window.innerWidth <= 600) {
        el.textContent = t('compare_short');
      } else {
        el.textContent = t(key);
      }
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach(function (el) {
      el.setAttribute('placeholder', t(el.getAttribute('data-i18n-placeholder')));
    });
    document.querySelectorAll('[data-i18n-aria]').forEach(function (el) {
      el.setAttribute('aria-label', t(el.getAttribute('data-i18n-aria')));
    });
    var langBtn = document.getElementById('btn-lang');
    if (langBtn) langBtn.textContent = getLang() === 'en' ? 'DE' : 'EN';
  }

  Atlas.i18n = {
    getLang: getLang,
    t: t,
    pick: pick,
    fmt: fmt,
    fmtPct: fmtPct,
    esc: esc,
    fold: fold,
    highlightText: highlightText,
    statusLabel: statusLabel,
    translateAttribute: translateAttribute,
    applyDomTranslations: applyDomTranslations,
    DEFAULT_REALMS: DEFAULT_REALMS,
    DEFAULT_LAYERS: DEFAULT_LAYERS,
    DEFAULT_PRESETS: DEFAULT_PRESETS
  };
})(window);
