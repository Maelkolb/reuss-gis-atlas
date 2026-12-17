# Reuss 1870 Fons GIS Atlas — Shared Data Contract

## Paths
- Project root: `C:\Users\totom\Projects\reuss-gis-atlas`
- Source edition (read-only): `C:\Users\totom\Projects\reuss-edition`
- Live edition base URL: `https://maelkolb.github.io/Thuringia-digital-edition`
- `fons` repository (read-only core): `C:\Users\totom\Projects\fons`
- `fons` project: `C:\Users\totom\Projects\reuss-gis-atlas\fons_project`
- Custom domain pack: `C:\Users\totom\Projects\reuss-gis-atlas\fons_project\domains\reuss_landeskunde`
- Geographic base layers: `C:\Users\totom\Projects\reuss-gis-atlas\geo`
- Compiled GIS data: `C:\Users\totom\Projects\reuss-gis-atlas\data`
- Static web GIS output: `C:\Users\totom\Projects\reuss-gis-atlas\site`

## 5 Thematic Realms & 18 Fons Categories

| Realm ID | Realm DE | Realm EN | Category ID | Layer DE | Layer EN |
|---|---|---|---|---|---|
| `nature` | Natur & Ökologie | Nature & Ecology | `relief_geology` | Relief & Geologie | Relief & Geology |
| `nature` | Natur & Ökologie | Nature & Ecology | `hydrology_waters` | Gewässer & Hydrologie | Waters & Hydrology |
| `nature` | Natur & Ökologie | Nature & Ecology | `climate_weather` | Klima & Witterung | Climate & Weather |
| `nature` | Natur & Ökologie | Nature & Ecology | `flora_vegetation` | Flora & Vegetation | Flora & Vegetation |
| `nature` | Natur & Ökologie | Nature & Ecology | `fauna_wildlife` | Fauna & Tierwelt | Fauna & Wildlife |
| `landuse` | Landnutzung & Landwirtschaft | Land Use & Agriculture | `land_use_cover` | Bodennutzung & Flur | Land Cover & Use |
| `landuse` | Landnutzung & Landwirtschaft | Land Use & Agriculture | `agriculture_crops` | Ackerbau & Kulturen | Arable Crops & Farming |
| `landuse` | Landnutzung & Landwirtschaft | Land Use & Agriculture | `livestock_pastoral` | Viehzucht & Teichwirtschaft | Livestock & Fishponds |
| `landuse` | Landnutzung & Landwirtschaft | Land Use & Agriculture | `forestry_timber` | Forstwirtschaft & Flößerei | Forestry & Timber |
| `economy` | Gewerbe & Bergbau | Mining & Industry | `mining_quarrying` | Bergbau, Brüche & Hämmer | Mining, Quarries & Forges |
| `economy` | Gewerbe & Bergbau | Mining & Industry | `industry_mills_trade` | Gewerbe, Mühlen & Verkehr | Industry, Mills & Transport |
| `society` | Gesellschaft & Kultur | Society & Culture | `demography_settlement` | Bevölkerung & Siedlung | Demography & Settlement |
| `society` | Gesellschaft & Kultur | Society & Culture | `housing_dress_diet` | Hausbau, Tracht & Kost | Housing, Dress & Diet |
| `society` | Gesellschaft & Kultur | Society & Culture | `dialect_custom_folklore` | Mundart, Brauch & Sage | Dialect, Custom & Folklore |
| `society` | Gesellschaft & Kultur | Society & Culture | `health_church_school` | Gesundheit, Kirche & Schule | Health, Church & Schools |
| `history` | Geschichte & Staat | History & State | `state_jurisdiction` | Territorium & Verwaltung | Territory & Jurisdiction |
| `history` | Geschichte & Staat | History & State | `historical_event` | Historische Ereignisse | Historical Events |
| `history` | Geschichte & Staat | History & State | `monument_antiquity` | Burgen, Funde & Denkmäler | Castles, Finds & Monuments |

## Epistemic Statuses
- `observed` — state observed c. 1870
- `historical` — past condition before c. 1860
- `declining_extinct` — formerly present, extinct/abandoned/declining by 1870
- `expanding_new` — newly established or growing c. 1870
- `assessed` — author's qualitative evaluation
- `unknown` — unspecified

## Compiled GIS Bundle (`data/gis_bundle.json` and `site/data/gis_bundle.js` via `window.REUSS_GIS = ...`)

```json
{
  "meta": {
    "title_de": "Themenatlas Reuß j. L. (Brückner 1870)",
    "title_en": "Thematic GIS Atlas of Reuss Younger Line (Brückner 1870)",
    "edition_base_url": "https://maelkolb.github.io/Thuringia-digital-edition",
    "generated_at": "ISO-8601",
    "total_pages": 856,
    "total_units": 0,
    "total_statements": 0,
    "total_events": 0,
    "geocoded_statements": 0,
    "geocoded_events": 0,
    "exact_quote_rate": 0.0,
    "bounds": [[50.35, 11.44], [50.99, 12.16]]
  },
  "realms": [
    {"id": "nature", "de": "Natur & Ökologie", "en": "Nature & Ecology", "color": "#278a6c"}
  ],
  "layers": [
    {
      "id": "flora_vegetation",
      "realm": "nature",
      "de": "Flora & Vegetation",
      "en": "Flora & Vegetation",
      "color": "#278a6c",
      "symbol": "circle|diamond|square|triangle|cross|ring|hex|line",
      "statement_count": 0,
      "geocoded_count": 0,
      "place_count": 0,
      "top_subjects": [{"subject": "Fichte", "subject_en": "Spruce", "count": 42}]
    }
  ],
  "presets": [
    {
      "id": "ecology_altitude",
      "de": "Natur & Höhenstufen",
      "en": "Nature & Altitude Gradient",
      "layers": ["relief_geology", "flora_vegetation", "fauna_wildlife"],
      "basemap": "atlas",
      "note_de": "...",
      "note_en": "..."
    }
  ],
  "places": [
    {
      "id": "gera",
      "name": "Gera",
      "landestheil": "Gera",
      "kind": "Stadt",
      "kind_en": "Town",
      "lat": 50.88029,
      "lon": 12.08187,
      "coord_precision": "exact_place",
      "coord_source": "reuss-edition/coords.json",
      "geonames": 2921232,
      "inhabitants_1867": 16323,
      "houses_1867": 1200,
      "elevation_fuss": 518,
      "elevation_m": 195,
      "wuestung": false,
      "gazetteer_page": "416",
      "edition_url": "https://maelkolb.github.io/Thuringia-digital-edition/seite/416.html",
      "counts_by_layer": {"flora_vegetation": 4},
      "total_records": 42
    }
  ],
  "records": [
    {
      "id": "st_00001",
      "kind": "statement",
      "layer": "fauna_wildlife",
      "realm": "nature",
      "subject": "Flussperlmuschel",
      "subject_en": "Freshwater pearl mussel",
      "attribute": "Vorkommen",
      "value": "in der weißen Elster",
      "value_unit": "",
      "species": ["Margaritifera margaritifera"],
      "status": "observed",
      "time_text": "1870",
      "year": 1870,
      "place_id": "gera",
      "place_text": "Weiße Elster bei Gera",
      "landestheil": "Gera",
      "precision": "exact_place",
      "part": "t1",
      "unit": "t1-1-9_fauna",
      "page": "87",
      "quote": "...",
      "quote_check": "exact_on_page",
      "confidence": "high",
      "edition_url": "https://maelkolb.github.io/Thuringia-digital-edition/seite/87.html"
    }
  ],
  "events": [
    {
      "id": "ev_00001",
      "type": "war_battle",
      "layer": "historical_event",
      "realm": "history",
      "year": 1806,
      "date_text": "9. October 1806",
      "date_edtf": "1806-10-09",
      "extent": "Gefecht bei Schleiz",
      "place_id": "schleiz",
      "place_text": "Schleiz",
      "landestheil": "Schleiz",
      "precision": "exact_place",
      "part": "t1",
      "unit": "t1-5-3_geschichte",
      "page": "388",
      "quote": "...",
      "quote_check": "exact_on_page",
      "edition_url": "https://maelkolb.github.io/Thuringia-digital-edition/seite/388.html"
    }
  ],
  "districts": {
    "Gera": {"de": "Landestheil Gera (Unterland)", "en": "District of Gera (Lowland)", "mean_elev_m": 275, "inhabitants_1867": 38147, "houses_1867": 4023, "counts_by_layer": {}},
    "Schleiz": {"de": "Landestheil Schleiz (Wisentaland)", "en": "District of Schleiz (Wisenta Land)", "mean_elev_m": 445, "inhabitants_1867": 25000, "houses_1867": 0, "counts_by_layer": {}},
    "Lobenstein-Ebersdorf": {"de": "Landestheil Lobenstein-Ebersdorf (Oberland)", "en": "District of Lobenstein-Ebersdorf (Upland)", "mean_elev_m": 565, "inhabitants_1867": 25000, "houses_1867": 0, "counts_by_layer": {}}
  },
  "basemap": {
    "territories": {"type": "FeatureCollection", "features": []},
    "relief": {"type": "FeatureCollection", "features": []},
    "rivers": {"type": "FeatureCollection", "features": []},
    "ponds": {"type": "FeatureCollection", "features": []},
    "railways": {"type": "FeatureCollection", "features": []},
    "neighbours": [
      {"name": "Sachsen-Weimar", "lat": 50.76, "lon": 11.72}
    ]
  }
}
```
