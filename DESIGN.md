# Reuss 1870 Fons GIS Atlas — Design Brief

Subject: a thematic historical Web GIS of the Principality of Reuss Younger Line (*Fürstenthum Reuß jüngerer Linie*), compiled from Georg Brückner's *Landes- und Volkskunde des Fürstenthums Reuß j. L.* (Gera 1870, 856 pp.) via `fons` text extraction.
Audience: historians, historical geographers, ecologists, regional researchers, and readers of the digital edition (`maelkolb.github.io/Thuringia-digital-edition`).
Job: show where natural conditions, land use, industry, society, and dated historical events occur across the three historic *Landestheile* (Gera, Schleiz, Lobenstein-Ebersdorf), let readers combine thematic layers freely, and keep Brückner's verbatim 1870 text and exact page citation within one click of every symbol.

## Aesthetic direction

Archival edition cartography: the map and the 1870 text are the subjects; chrome stays thin, quiet, and consistent.
- Warm rag paper ground (`--paper`), iron-gall ink (`--ink`), Prussian-blue hydrography (`--water`), muted hypsometric relief bands, and watercolour border washes (*Grenzkolorit*) for the three *Landestheile*.
- No decorative clutter: no middot (`·`) separators, no uppercase kicker or eyebrow labels, no explanatory filler sentences under controls, no hero KPI cards, no rounded card grids, no onboarding tours, no gradient washes.
- Sentence case for UI labels. Tabular lining numerals (`font-variant-numeric: tabular-nums`) for counts, elevations, populations, and years; en dashes (`–`) for ranges.
- Period cartographic labelling on the Atlas basemap: water names in italic, *Landestheil* and neighbouring state names in letter-spaced small caps (`font-variant: small-caps`), settlement names in upright roman.

## Colour tokens

| Token | Light | Dark | Role |
|---|---|---|---|
| `--paper` | `#f3ede2` | `#1c1b18` | Map canvas ground and primary page paper |
| `--paper-2` | `#eae2d3` | `#24221e` | Recessed controls, secondary rows, hover washes |
| `--surface` | `#f8f4ec` | `#211f1b` | Slender sidebars, inspector drawer, legend plate |
| `--ink` | `#262420` | `#e4dccb` | Primary text, crisp borders, active labels |
| `--ink-2` | `#4c473e` | `#bfb5a3` | Secondary metadata, inactive tab text |
| `--muted` | `#70685b` | `#958c7b` | Subtle counts, citations, scale bar text |
| `--rule` | `#d8cebc` | `#38342c` | Hairline 1 px dividers |
| `--rule-strong` | `#bdb09a` | `#4f493e` | Control borders and active outlines |
| `--accent` | `#6b4423` | `#d9a877` | Edition links and active state underlines |
| `--water` | `#284868` | `#86a9c9` | Primary rivers and ponds |
| `--water-wash` | `#8ba5b8` | `#465f75` | Minor streams and quiet hydrography |
| `--focus` | `#2a78d6` | `#6aa8f0` | Keyboard focus rings |

### Hypsometric elevation bands (Atlas basemap)

| Elevation band | Light | Dark |
|---|---|---|
| `< 300 m` | `#efe8da` | `#1f1d19` |
| `300–400 m` | `#e7decb` | `#25221d` |
| `400–500 m` | `#ddd3bc` | `#2b2721` |
| `500–600 m` | `#d1c6ab` | `#322d25` |
| `600–700 m` | `#c5b698` | `#393329` |
| `700+ m` | `#b7a585` | `#423a2e` |

### Grenzkolorit (*Landestheile* borders)

| Landestheil | Stroke / border wash (light) | Stroke / border wash (dark) |
|---|---|---|
| Gera (Unterland) | `#b8766c` | `#cc8a80` |
| Schleiz (Wisentaland) | `#b89b4e` | `#cfb468` |
| Lobenstein-Ebersdorf (Oberland) | `#749163` | `#8fad7d` |

### Thematic pigment palette and cartographic symbology (5 realms, 18 layers)

Each layer carries a distinct mineral pigment harmonised with `reuss-edition` and a factual geometric SVG glyph so stacked layers stay distinguishable even for colour-blind readers.

| Realm | Layer ID | Pigment | Glyph |
|---|---|---|---|
| Nature & Ecology | `relief_geology` | `#7d6245` | Upward triangle |
| Nature & Ecology | `hydrology_waters` | `#284868` | Droplet / wave diamond |
| Nature & Ecology | `climate_weather` | `#457896` | Ring with centre dot |
| Nature & Ecology | `flora_vegetation` | `#278a6c` | Botanical leaf |
| Nature & Ecology | `fauna_wildlife` | `#1e6f5c` | Solid circle |
| Land Use & Agriculture | `land_use_cover` | `#6a7f1c` | Parcel square |
| Land Use & Agriculture | `agriculture_crops` | `#b07d0c` | Upright diamond |
| Land Use & Agriculture | `livestock_pastoral` | `#8f6a28` | Hexagon |
| Land Use & Agriculture | `forestry_timber` | `#2e6438` | Conifer double-triangle |
| Mining & Industry | `mining_quarrying` | `#474b6e` | Crossed pick / rotated square |
| Mining & Industry | `industry_mills_trade` | `#c0582c` | Cog / notched disc |
| Society & Culture | `demography_settlement` | `#8e4f9a` | Proportional circle |
| Society & Culture | `housing_dress_diet` | `#a85c74` | House pentagon |
| Society & Culture | `dialect_custom_folklore` | `#7456a3` | Four-point star |
| Society & Culture | `health_church_school` | `#2f6aa6` | Greek cross |
| History & State | `state_jurisdiction` | `#3a4f8f` | Shield |
| History & State | `historical_event` | `#b8393f` | Eight-point / sharp star |
| History & State | `monument_antiquity` | `#8c3b2b` | Bastion square with dot |

Modifiers:
- **Proportional sizing**: glyph radius scales softly with `sqrt(matching_records)` (or `sqrt(inhabitants_1867)` when `demography_settlement` is active alone), bounded cleanly so dense towns never obscure neighbouring villages.
- **Declining / extinct**: hollow fill (`fill-opacity: 0.14`) with a crisp dashed perimeter when all matching records for a layer at a place are `declining_extinct` (or when filtered to declining/extinct).
- **Wüstungen**: delicate dagger/cross marker (`†`) rendered on abandoned settlements.
- **Co-location radial layout**: when $k > 1$ active layers occupy the same place, symbols arrange in a tight pixel-space ring around a subtle 2 px anchor point at the true coordinate (`L.divIcon` anchor offsets), preventing overlap at every zoom level.

## Typography

- **Source Serif 4** (variable optical size woff2, self-hosted in `site/vendor/fonts/`): atlas title, map labels, place headings, verbatim 1870 Brückner quotes, scholarly prose.
- **Source Sans 3** (variable woff2, self-hosted in `site/vendor/fonts/`): compact layer controls, filter selectors, tabular numbers, legend labels, technical metadata.
- **IBM Plex Mono** (woff2, self-hosted in `site/vendor/fonts/`): page numbers, coordinates, audit metrics, GeoNames IDs.

## Layout & viewport contract

### Desktop (1400 px)

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ Reuß j. L. 1870  [Atlas | TopPlus]  [Search…]   [Compare & Audit] [DE/EN] [◑]│ 46 px
├──────────────────────┬───────────────────────────────────────────────────────┤
│ Left Panel (304 px,  │ Full-viewport interactive Leaflet GIS                 │
│ collapsible)         │                                                       │
│ - Presets (6)        │   [+][-][Reset] (top-right)                          │
│ - Filters (Status,   │                                                       │
│   Part, Timeline)    │                       ┌─────────────────────────────┐ │
│ - 5 Realms / 18      │                       │ Slide-over Place Inspector  │ │
│   Layers composer    │                       │ (390 px, overlays right     │ │
│                      │  [Dynamic Legend]     │  edge when place selected)  │ │
│                      │  (bottom-left)        └─────────────────────────────┘ │
└──────────────────────┴───────────────────────────────────────────────────────┘
```

### Mobile (390 px)

- Compact single-row header (46 px) with menu button for the Layer & Filter drawer, title, and compact language/theme toggles; no horizontal overflow.
- Map fills viewport below header (`100dvh - 46px`).
- Left Layer panel slides over from the left (width `min(320px, 88vw)`); Place Inspector opens as a clean bottom sheet (`max-height: 76dvh`) with a clear close handle and header; Compare & Audit opens as a full-height sheet modal.

## URL hash contract

State is reflected live in `location.hash` using stable query-like key-value pairs:
- `#preset=<id>` — curated multi-layer combination
- `#layers=<id1>,<id2>` — explicit custom layer set
- `#place=<place_id>` — selected place open in inspector
- `#status=observed|historical|declining_extinct|expanding_new`
- `#part=t1|t2`
- `#year=<min>-<max>` — active timeline filter (e.g. `1600-1870`)
- `#base=atlas|topplus`
- `#q=<search>` — active search query
- `#view=compare|regional|audit` — secondary drawer tab

## Offline & deployment contract

- Zero external CDN dependencies for the core app: Leaflet (`site/vendor/leaflet/`), fonts (`site/vendor/fonts/`), and compiled dataset (`site/data/gis_bundle.js` defining `window.REUSS_GIS`) load locally on both `file://` and HTTPS GitHub Pages, with `fetch('data/gis_bundle.json')` fallback if `window.REUSS_GIS` is absent.
- Atlas Vector Basemap operates 100% offline. TopPlusOpen Grey (`wmts_topplus_open/tile/1.0.0/web_grau`) falls back gracefully to OSM and then to the offline Atlas canvas if tiles fail.
- All code is readable vanilla ES6+ with near-zero comments.
