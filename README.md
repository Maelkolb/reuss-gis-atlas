# Reuss 1870 GIS Atlas (Brückner)

Live atlas: https://maelkolb.github.io/reuss-gis-atlas/

Source digital edition: https://maelkolb.github.io/Thuringia-digital-edition/

An interactive thematic Web GIS of the Principality of Reuss Younger Line (*Fürstenthum Reuß jüngerer Linie*), compiled from Georg Brückner's *Volks- und Landeskunde des Fürstenthums Reuß j. L.* (Gera: Köhler, 1870; 856 pages). Every plotted symbol links directly back to Brückner's verbatim 1870 text and the corresponding printed page in the digital edition.

The atlas covers the three historic *Landestheile* of Gera (Unterland, mean elevation 275 m), Schleiz (Wisentaland, 465 m), and Lobenstein-Ebersdorf (Oberland, 550 m). Readers can combine thematic layers across physical geography, land use, mining and crafts, society, and dated historical events from 999 to 1870.

## Ontology and text-only extraction

Structured statements and dated events were extracted from the verified digital edition text using `fons` in pure text-only mode, with no image or scan processing. All 856 book pages were grouped into 49 document units (830 substantive text pages pre-seeded with `has_image: false`; 26 blank, index, and subscriber pages skipped) and processed in 187 segments using a custom domain pack in `fons_project/domains/reuss_landeskunde/` (`domain.yaml`, `glossary.md`, `register.yaml`) that extends `generic`. For Part II (*Ortskunde*), each page was pre-seeded with its active place-article heading and *Landestheil* so statements inherit local provenance.

The ontology organises 18 statement categories into five realms:

- Nature and Ecology: `relief_geology`, `hydrology_waters`, `climate_weather`, `flora_vegetation`, `fauna_wildlife`
- Land Use and Agriculture: `land_use_cover`, `agriculture_crops`, `livestock_pastoral`, `forestry_timber`
- Mining and Industry: `mining_quarrying`, `industry_mills_trade`
- Society and Culture: `demography_settlement`, `housing_dress_diet`, `dialect_custom_folklore`, `health_church_school`
- History and State: `state_jurisdiction`, `historical_event`, `monument_antiquity`

Each statement carries an epistemic status (`observed`, `historical`, `declining_extinct`, `expanding_new`, `assessed`, or `unknown`), verbatim historical units (preußischer Decimalfuß = 0.37662 m, Réaumur, Quadratmeile, Acker, Klafter, Scheffel), and a verbatim quote checked against the source page.

Across the full book, the pipeline produced 3,525 atomic statements and 685 dated events (4,210 records in total, including 328 biological records with Latin binomials) at a recorded API cost of $7.14 (`gemini-3.8-flash`, 196 calls). All 49 units pass `fons spec-check`, the Frictionless Data Package in `fons_project/package/` passes `fons validate-package` with zero errors, and `fons forensics` reports zero failing checks. After exact-substring anchor alignment, 94.70% of statements (3,322 exact, 16 normalised) and 96.06% of events (656 exact, 2 normalised) match the cited page verbatim, for a combined exact or normalised quote rate of 94.92% (3,996 of 4,210 records).

## Geocoding and cartographic basemap

Spatial resolution joins the extracted records against `geo/master_gazetteer.json`, built from the digital edition's Part II gazetteer, entity registry, Wikidata links, and OpenStreetMap water features. Five upstream GeoNames mismatches (`naundorf`, `reichenbach`, `etzdorf`, `hohendorf`, `dittersdorf-tanna`) were corrected, and 16 previously unlocated places were resolved via Nominatim and Wikidata.

Records are mapped only where Brückner's text warrants point coordinates. Of the 4,210 records, 3,208 (76.2%) resolve to point locations across 258 active places (2,605 `exact_place` and 32 `water_feature` statements; 566 `exact_place` and 5 `water_feature` events). All 184 living settlements in Part II are located. Thirty unlocated abandoned villages (*Wüstungen*) and six district overviews remain tagged at `district_level` (372 records combined, 8.8%), while general principality-wide statements remain `territory_wide` (630 records, 15.0%) and are browsable in the regional comparison drawer rather than placed on arbitrary centroids.

The atlas ships with an offline vector basemap rendered in Leaflet from `geo/`: three non-overlapping *Landestheil* polygons with *Grenzkolorit* border washes, six hypsometric elevation bands derived from Terrarium DEM tiles (under 300 m to over 700 m), 13 ranked rivers, 84 Plothener Teiche pond polygons, three c. 1870 railway lines, and seven neighbouring-state anchors. Readers can switch to online TopPlusOpen Grey tiles (BKG WMTS `web_grau`, with OpenStreetMap fallback) when connected.

## Repository layout

| Path | Contents |
|---|---|
| `fons_project/domains/reuss_landeskunde/` | Custom `fons` ontology (`domain.yaml`), metrology glossary (`glossary.md`), and register (`register.yaml`) |
| `fons_project/package/` | Validated Frictionless Data Package (`datapackage.json`) and CSV tables (`units`, `pages`, `text_pages`, `text_statements`, `text_events`) |
| `fons_project/analysis/` | Extraction audit (`extraction_audit.json`), forensics report, and register report |
| `geo/` | Master gazetteer and archival vector basemap GeoJSON layers |
| `data/` | Compiled `gis_bundle.json` and geocoding audit (`audit_summary.json`) |
| `scripts/` | Pipeline scripts for `fons` preparation, extraction, basemap generation, geocoding, and site verification |
| `site/` | Static Web GIS application (`index.html`, `css/`, `js/`, vendored Leaflet and fonts, `data/gis_bundle.js`, and 18 downloadable GeoJSON layers) |
| `tools/` | Automated QA verification script (`qa_verify.mjs`) |
| `DESIGN.md`, `SCHEMA.md` | Cartographic design specification and shared JSON data contract |

## Running locally and reproducing the build

The static site has no external CDN dependencies and runs directly from disk by opening `site/index.html` in a browser (`site/data/gis_bundle.js` exposes `window.REUSS_GIS` so `file://` works without CORS errors). To serve it locally at `http://127.0.0.1:8765/`:

```bash
python scripts/build_site.py
python -m http.server 8765 --directory site
```

To run the automated headless Edge verification (checks HTTP and `file://` modes, zero console errors, bundle-to-UI consistency, accessibility hooks, and 390 px mobile overflow):

```bash
node tools/qa_verify.mjs
```

To rebuild the geocoded bundle and GeoJSON layer exports from the derived `fons` JSONL records (requires Python 3.12+):

```bash
python scripts/geocode_and_layers.py
python scripts/build_site.py
```

Re-running the upstream `fons` extraction requires the local digital edition source (`reuss-edition`), `fons`, and a `GEMINI_API_KEY` inside `fons_project/.env`:

```bash
python scripts/prepare_fons_project.py
python scripts/run_fons_extraction.py
```

## Licences

Code and scripts in this repository are released under the MIT Licence. The custom `reuss_landeskunde` domain pack, Frictionless Data Package, compiled GIS bundle, and GeoJSON layers are released under CC BY 4.0. See `LICENSE` for full terms and third-party attributions (Georg Brückner 1870 public domain text via the Thuringia Digital Edition, GeoNames, Wikidata, OpenStreetMap, Terrarium DEM, BKG TopPlusOpen, Leaflet, and SIL OFL fonts).
