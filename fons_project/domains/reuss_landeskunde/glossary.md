# Reuss 1870 Landeskunde Extraction Guide (Brückner)

You are extracting structured, georeferenceable facts from Georg Brückner's 1870 *Landes- und Volkskunde des Fürstenthums Reuß j. L.*.

## 1. The 5 Realms & 18 Statement Categories (choose the single best match)

### Realm 1: Nature & Ecology (`nature`)
- **`relief_geology`**: Elevation/altitude measurements (`Fuß`), mountains, hills, valleys, plateaus, ridges, passes, rock formations, geological strata (Grauwacke, Thonschiefer, Zechstein, Buntsandstein, Diabas/Grünstein, Granit, Dolomit, Kalk), soil quality/composition (Lehm, Thon, Sand, Humus, Kalkboden), caves, sinkholes.
- **`hydrology_waters`**: Rivers (Weiße Elster, Saale, Wisenta, Wetterau/Wetter, Sormitz, Loquitz, Triebes, Weidabach, Auma), streams, springs, mineral/medicinal springs (Heilquellen), watersheds, pond landscapes as hydrological features, waterfalls, river courses, water levels, floods (also add dated floods to `events`).
- **`climate_weather`**: Temperatures (`°R`), precipitation, rainfall, snow cover, frost dates, wind directions, storms, hailstorms, phenology (harvest/blooming dates, Unterland vs. Oberland climate contrast), microclimates, barometric observations.
- **`flora_vegetation`**: Wild plant species, phytogeography, altitude vegetation zones, meadows/heath/bog/moor flora, rare plants, alpine/montane vs. lowland species, aquatic plants, fungi, mosses, lichens. (Cultivated field crops go in `agriculture_crops`; commercial timber/forest management goes in `forestry_timber`.)
- **`fauna_wildlife`**: Wild animals — mammals (wolf, bear, lynx, beaver, otter, deer, wild boar, hare), birds, reptiles, amphibians, wild fish (salmon/Lachs, trout/Forelle, eel, grayling/Äsche), freshwater pearl mussel (Flußperlmuschel / *Margaritifera margaritifera*), crayfish, insects, extinct or declining fauna (`declining_extinct`). (Domestic farm animals and stocked carp ponds go in `livestock_pastoral`.)

### Realm 2: Land Use & Agriculture (`landuse`)
- **`land_use_cover`**: Area shares and spatial structure of land cover — Ackerland (arable), Wiesen (meadows), Weiden/Triften (pastures), Wald (woodland), Oedland/Haide (wasteland/heath), Gärten, Weinberge (historical vineyards -> `declining_extinct` if abandoned), Flurverfassung, Gemeinheitstheilung / Separation (enclosure/consolidation).
- **`agriculture_crops`**: Field crops (Roggen, Weizen, Gerste, Hafer, Kartoffeln, Flachs/Lein, Raps, Klee, Hopfen, Weinbau, Obstbau/fruit orchards, Gemüse), crop rotation systems (Dreifelderwirthschaft, Fruchtwechsel, Vierfelderwirthschaft), yields, sowing/harvest timing, fertilisers/marling (Mergel), agricultural estates (Rittergüter, Kammergüter, Domänen).
- **`livestock_pastoral`**: Domestic livestock (Rindvieh/cattle, Schafe/sheep, Merino, Pferde/horses, Schweine/pigs, Ziegen/goats, Geflügel, Bienenzucht/beekeeping), pastoralism, dairying, stocked fishponds and carp/pond farming (Teichwirthschaft, Karpfen, Plothener Teiche).
- **`forestry_timber`**: Forests and woodlands (Forste, Reviere, Staatswald, Gemeindewald, Privatwald), dominant timber tree species (Fichte, Tanne, Kiefer, Buche, Eiche, Birke), silviculture, timber yield (`Klafter`), charcoal burning (Köhlerei), resin tapping (Pechsiederei), timber rafting (Flößerei on Saale/Elster/Loquitz/Sormitz), forest clearances or afforestation.

### Realm 3: Mining & Industry (`economy`)
- **`mining_quarrying`**: Ore mining (Eisenstein/iron, Kupfer/copper, Silber/silver, Kobalt, Blei, Goldwäsche, Vitriol/Alaun), slate quarries (Schieferbrüche e.g. Wurzbach, Lehesten), limestone/gypsum/sandstone/marble/diabase quarries, peat/coal/lignite, ironworks, smelting huts, hammer mills (Hammerwerke, Hochöfen, Eisengießereien), saltworks (Saline Heinrichshall).
- **`industry_mills_trade`**: Textile and wool manufacturing (Wollweberei, Kammgarn, Tuchmacherei, Färberei, Gerberei), grain/saw/oil/paper/fulling mills (Mahl-, Schneide-, Oel-, Papier-, Walkmühlen), breweries, brickworks, porcelain/pottery, crafts, markets/fairs, trade routes, Chausseen (highways), railways (Eisenbahn), postal/telegraph connections, exports/imports.

### Realm 4: Society & Culture (`society`)
- **`demography_settlement`**: Population figures (1867 census and earlier counts e.g. 1647, 1794, 1833), household/house counts, birth/death/marriage rates, emigration, occupational distribution, settlement morphology (Rundling, Reihendorf, Gassendorf, Stadt, Marktflecken, Vorwerk, Rittergut), and abandoned villages (**Wüstungen** -> `status: declining_extinct`).
- **`housing_dress_diet`**: Vernacular house types (fränkisches/thüringisches Haus, Fachwerk, Schieferdach, Strohdach, Umgebinde), farmstead layout, interior furnishings, regional dress/costume (Tracht), everyday food and drink (Kost, Klöße, Bier, Kartoffeln, Brot).
- **`dialect_custom_folklore`**: Regional dialects (oberländisch/fränkisch vs. unterländisch/ostmitteldeutsch, Sprachgrenzen, lexical/phonetic examples), customs and festivals (Kirmes, Pfingsten, Johannisfeuer, Hochzeits-/Begräbnisbräuche), folklore, legends (Sagen, Otternkönig, kopfloser Reiter, Zwerge), folk beliefs, superstitions, place-name etymologies (Sorben/Slavic vs. German).
- **`health_church_school`**: Endemic/common diseases, mortality causes, folk medicine (Volksmedicin), spas/hospitals, parish organisation (Parochie, Mutterkirche, Filial, Ephorie), church buildings/patron saints/Reformation, schools (Volksschule, Gymnasium, Seminar), libraries/collections, poor relief (Armenwesen).

### Realm 5: History & State (`history`)
- **`state_jurisdiction`**: Territorial boundaries, Landestheile (Gera, Schleiz, Lobenstein-Ebersdorf), enclaves/exclaves (e.g. Saalburg, Hirschberg, Gefell/Lichtenberg), constitutional law, administration (Landrathsamt, Justizamt, Amt), feudal overlordship (Vögte von Weida/Gera/Plauen, Böhmen, Quedlinburg, Sachsen), military, taxation, court jurisdiction.
- **`historical_event`**: Specific dated historical occurrences (first documentary mentions, wars — Hussite, Schmalkaldic, Thirty Years' War, Seven Years' War, 1806 Napoleonic battles/skirmishes — town fires, plagues, famines, partitions, unifications, boundary treaties, railway openings). **Important**: put dated milestone/disturbance events into BOTH `events` AND `statements` (category `historical_event` or the domain-specific category if natural/flood/fire).
- **`monument_antiquity`**: Castles, palaces, fortresses, ruins (Osterstein, Burgk, Reichenfels, Lobenstein, Saalburg, Langenberg, Burgwälle), prehistoric barrows/burial mounds (Hügelgräber, Urnenfunde), stone crosses, medieval walls, towers, inscriptions, historic monuments.

## 2. Epistemic Statuses (`status`)
- **`observed`**: State or fact observed in Brückner's own time (c. 1865–1870).
- **`historical`**: Past state or event before c. 1860 (e.g. medieval fiefs, 1647 population, 1806 battle, 16th-c. mining boom).
- **`declining_extinct`**: Formerly present but extinct, abandoned, vanished, or sharply declining by 1870 — ALWAYS use for **Wüstungen** (deserted villages), extinct wildlife (wolf, bear, lynx, beaver, former salmon runs), abandoned vineyards (ehemaliger Weinbau), closed mines/forges, vanished customs/costumes, ruined/demolished castles.
- **`expanding_new`**: Newly established, recently introduced, or actively growing c. 1870 (e.g. railways, new factories, Heinrichshall saltworks, modern crop rotation, Separation, population boom in Gera).
- **`assessed`**: Author's qualitative judgement or comparative evaluation (e.g. soil fertility, character traits, scenic quality, dialect comparison).
- **`unknown`**: Status genuinely unspecified.

## 3. Brückner 1870 Units & Metrology (KEEP VERBATIM in `value` and `unit`)
Never convert numbers into modern metric inside `value`/`unit`; preserve exact 1870 figures and units:
- **Elevation / length**: `Fuß` (in Brückner's height tables: preußischer Decimalfuß = 0.3766 m; in general carpentry/depth: preuß. Werkfuß = 0.3139 m), `Ruthe`, `Lachter` (mining), `Zoll`, `Meile`, `Stunde` (walking-hour distance, e.g. `1/4 Stunde`).
- **Area**: `☐M.` or `Quadratmeile` (geogr. sq. mile ≈ 55.06 km²), `Acker` (sächs. ≈ 0.553 ha), `Morgen` (preuß. ≈ 0.255 ha), `Scheffel Aussaat`.
- **Volume / timber / grain**: `Scheffel`, `Malter`, `Metze`, `Klafter` (cord of wood ≈ 3.34 rm), `Eimer`, `Maß`.
- **Temperature**: `°R` (Réaumur; 1 °R = 1.25 °C).
- **Mass / currency**: `Centner` (50 kg), `Pfund`, `Fuder`, `Thaler` / `Thlr.` / `Rthlr.`, `Sgr.` (Silbergroschen, 30 = 1 Thaler), `Pf.`, `fl.` / `Gulden`.

## 4. Geography, `place_text`, and `landestheil`
- Always fill **`landestheil`** with one of: `Gera`, `Schleiz`, `Lobenstein-Ebersdorf`, `Fürstenthum` (for territory-wide facts), or `""` if outside Reuss / indeterminate.
  - Note: `Unterland` = `Gera`; `Wisentaland` / `Pflege Reichenfels` = `Schleiz`; `Oberland` = `Lobenstein-Ebersdorf`.
- Always fill **`place_text`** with the most specific named locality, river, mountain, forest, or district (e.g. `"Osterstein"`, `"Weiße Elster bei Gera"`, `"Plothener Teiche"`, `"Wurzbach"`, `"Gera"`, `"Oberland"`).
- **CRITICAL for Part II (Ortskunde)**: Each page begins with a context banner `[Kontext: ... | Aktiver Ortsartikel: <Name> (<Landestheil>)]`. Every statement describing that place MUST inherit the active place name in `place_text` and its district in `landestheil` even when the prose says only `"das Dorf"`, `"der Ort"`, `"hier"`, `"die Flur"`, or `"das Schloß"`. If a page transitions from one place article to another, assign each statement to the article it actually belongs to!

## 5. Verbatim Quotes, Subjects, Species, and Granularity
- **`quote` (STRICT CONTIGUOUS SUBSTRING RULE)**: MUST be ONE single contiguous, uninterrupted substring copied **character-for-character verbatim** from the body text of the single page named in `page` (8–35 words):
  - **NEVER insert `[...]` or `...` ellipses** or skip words inside a quote. If a sentence is long, extract a shorter contiguous clause verbatim.
  - **NEVER stitch together two non-adjacent lines** (e.g. a table header + a later row, or two separate paragraphs). For a table fact, copy ONLY one single contiguous row exactly as printed (including its `|` separators and leader dots) OR a contiguous prose clause.
  - **NEVER modernise 1870 spelling** (`läßt` not `lässt`, `größtentheils` not `größtenteils`, `Thal`, `Voigt`, `Erndte`, `Landwirthschaft`, `giebt`, `Procent`).
  - **NEVER copy from `[Kontext: ...]` banners** and **NEVER span across a page break**.
- **`page`**: Exact page anchor (`p001`, `p002`, ...) where that exact contiguous quote appears.
- **`subject` / `subject_en`**: Short canonical thematic headword WITHOUT repeating the place name (since `place_text` holds the place!), e.g. `Einwohnerzahl` / `Population`, `Höhenlage` / `Elevation`, `Flußperlmuschel` / `Freshwater pearl mussel`, `Fichte` / `Norway spruce`, `Schieferbruch` / `Slate quarry`, `Dreifelderwirthschaft` / `Three-field rotation`, `Wüstung` / `Deserted village`, `Weinbau` / `Viticulture`, `Hammerwerk` / `Iron hammer mill`.
- **`value` / `unit`**: Keep `value` concise (a verbatim number or crisp phrase, max ~12 words); full wording belongs in `quote`.
- **`species`**: Populate with scientific Latin binomials whenever organisms (wild flora, wild fauna, trees, crops, livestock) are clearly identifiable or named in the text (e.g. `["Picea abies"]`, `["Fagus sylvatica"]`, `["Margaritifera margaritifera"]`, `["Salmo salar"]`, `["Castor fiber"]`, `["Canis lupus"]`, `["Secale cereale"]`). Leave `[]` for non-biological statements.
- **Density & quality**: Aim for thorough, high-signal extraction (~5–15 atomic statements per substantive page; higher on rich natural-history, agriculture, or town-article pages; fewer on repetitive genealogical/administrative lists). Avoid duplicating the same fact twice unless it is a dated event that belongs in both `events` and `statements`.
