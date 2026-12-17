import argparse
import datetime
import json
import pathlib
import re
from collections import Counter, defaultdict

ROOT = pathlib.Path(r"C:\Users\totom\Projects\reuss-gis-atlas")
EDITION = pathlib.Path(r"C:\Users\totom\Projects\reuss-edition\data")
GEO_DIR = ROOT / "geo"
DATA_DIR = ROOT / "data"
SITE_DATA_DIR = ROOT / "site" / "data"
SITE_LAYERS_DIR = SITE_DATA_DIR / "layers"

EDITION_BASE_URL = "https://maelkolb.github.io/Thuringia-digital-edition"
ATLAS_BOUNDS = [[50.35, 11.44], [50.99, 12.16]]

REALMS = [
    {"id": "nature", "de": "Natur & Ökologie", "en": "Nature & Ecology", "color": "#2d7a61"},
    {"id": "landuse", "de": "Landnutzung & Landwirtschaft", "en": "Land Use & Agriculture", "color": "#8b6d2e"},
    {"id": "economy", "de": "Gewerbe & Bergbau", "en": "Mining & Industry", "color": "#9a4a35"},
    {"id": "society", "de": "Gesellschaft & Kultur", "en": "Society & Culture", "color": "#4b6189"},
    {"id": "history", "de": "Geschichte & Staat", "en": "History & State", "color": "#724d78"},
]

LAYER_DEFS = [
    {"id": "relief_geology", "realm": "nature", "de": "Relief & Geologie", "en": "Relief & Geology", "color": "#6e6148", "symbol": "triangle"},
    {"id": "hydrology_waters", "realm": "nature", "de": "Gewässer & Hydrologie", "en": "Waters & Hydrology", "color": "#2c6d99", "symbol": "line"},
    {"id": "climate_weather", "realm": "nature", "de": "Klima & Witterung", "en": "Climate & Weather", "color": "#4a8c99", "symbol": "ring"},
    {"id": "flora_vegetation", "realm": "nature", "de": "Flora & Vegetation", "en": "Flora & Vegetation", "color": "#2d7a61", "symbol": "circle"},
    {"id": "fauna_wildlife", "realm": "nature", "de": "Fauna & Tierwelt", "en": "Fauna & Wildlife", "color": "#3d8f58", "symbol": "diamond"},
    {"id": "land_use_cover", "realm": "landuse", "de": "Bodennutzung & Flur", "en": "Land Cover & Use", "color": "#8b6d2e", "symbol": "square"},
    {"id": "agriculture_crops", "realm": "landuse", "de": "Ackerbau & Kulturen", "en": "Arable Crops & Farming", "color": "#b0892e", "symbol": "circle"},
    {"id": "livestock_pastoral", "realm": "landuse", "de": "Viehzucht & Teichwirtschaft", "en": "Livestock & Fishponds", "color": "#5e7f3a", "symbol": "diamond"},
    {"id": "forestry_timber", "realm": "landuse", "de": "Forstwirtschaft & Flößerei", "en": "Forestry & Timber", "color": "#275e3c", "symbol": "triangle"},
    {"id": "mining_quarrying", "realm": "economy", "de": "Bergbau, Brüche & Hämmer", "en": "Mining, Quarries & Forges", "color": "#8c3b2b", "symbol": "hex"},
    {"id": "industry_mills_trade", "realm": "economy", "de": "Gewerbe, Mühlen & Verkehr", "en": "Industry, Mills & Transport", "color": "#b85d38", "symbol": "square"},
    {"id": "demography_settlement", "realm": "society", "de": "Bevölkerung & Siedlung", "en": "Demography & Settlement", "color": "#3d5580", "symbol": "circle"},
    {"id": "housing_dress_diet", "realm": "society", "de": "Hausbau, Tracht & Kost", "en": "Housing, Dress & Diet", "color": "#5f6e94", "symbol": "square"},
    {"id": "dialect_custom_folklore", "realm": "society", "de": "Mundart, Brauch & Sage", "en": "Dialect, Custom & Folklore", "color": "#5c4d8a", "symbol": "ring"},
    {"id": "health_church_school", "realm": "society", "de": "Gesundheit, Kirche & Schule", "en": "Health, Church & Schools", "color": "#3f7085", "symbol": "cross"},
    {"id": "state_jurisdiction", "realm": "history", "de": "Territorium & Verwaltung", "en": "Territory & Jurisdiction", "color": "#6c4875", "symbol": "hex"},
    {"id": "historical_event", "realm": "history", "de": "Historische Ereignisse", "en": "Historical Events", "color": "#8f3d5e", "symbol": "diamond"},
    {"id": "monument_antiquity", "realm": "history", "de": "Burgen, Funde & Denkmäler", "en": "Castles, Finds & Monuments", "color": "#7a5338", "symbol": "triangle"},
]

LAYER_BY_ID = {l["id"]: l for l in LAYER_DEFS}

PRESETS = [
    {
        "id": "ecology_altitude",
        "de": "Natur & Höhenstufen",
        "en": "Nature & Altitude Gradient",
        "layers": ["relief_geology", "flora_vegetation", "fauna_wildlife"],
        "basemap": "atlas",
        "note_de": "Höhenstufen vom Elster-Unterland (ca. 195 m) bis zum Frankenwald-Oberland (über 700 m) mit Relief, Flora und Fauna.",
        "note_en": "Altitude gradient from the Elster lowland (~195 m) to the Franconian Forest upland (>700 m) with relief, flora, and fauna.",
    },
    {
        "id": "landuse_agriculture",
        "de": "Landnutzung & Landwirtschaft",
        "en": "Land Use & Agriculture",
        "layers": ["land_use_cover", "agriculture_crops", "livestock_pastoral"],
        "basemap": "atlas",
        "note_de": "Flurverteilung, Ackerbau, Obst- und Hopfenkulturen, Viehzucht und Teichwirtschaft um 1870.",
        "note_en": "Field structure, arable crops, orchards and hops, livestock husbandry, and pond fisheries c. 1870.",
    },
    {
        "id": "waters_forests",
        "de": "Gewässer, Teiche & Forste",
        "en": "Waters, Ponds & Forests",
        "layers": ["hydrology_waters", "forestry_timber", "livestock_pastoral"],
        "basemap": "atlas",
        "note_de": "Flusssysteme von Saale, Weißer Elster und Wisenta, Plothener Teichplatte, Forstwirtschaft und Flößerei.",
        "note_en": "River basins of the Saale, Weiße Elster, and Wisenta, the Plothen fishpond plateau, forestry, and timber rafting.",
    },
    {
        "id": "mining_industry",
        "de": "Bergbau, Hämmer & Gewerbe",
        "en": "Mining, Forges & Industry",
        "layers": ["mining_quarrying", "industry_mills_trade"],
        "basemap": "atlas",
        "note_de": "Schieferbrüche, Eisenhämmer, Saline Heinrichshall, Textilgewerbe Gera, Mühlen und Eisenbahnverkehr.",
        "note_en": "Slate quarries, iron forges, Heinrichshall saltworks, Gera textiles, mills, and railway transport.",
    },
    {
        "id": "society_settlements",
        "de": "Gesellschaft, Siedlung & Brauchtum",
        "en": "Society, Settlements & Folklore",
        "layers": ["demography_settlement", "housing_dress_diet", "dialect_custom_folklore", "health_church_school"],
        "basemap": "atlas",
        "note_de": "Volkszählung 1867, Wüstungen, Hausbau, Mundarten, Bräuche, Kirchen und Schulen im Fürstenthum.",
        "note_en": "1867 census, deserted villages (Wüstungen), rural housing, dialects, customs, churches, and schools.",
    },
    {
        "id": "historical_events",
        "de": "Historische Ereignisse 999–1870",
        "en": "Historical Events 999–1870",
        "layers": ["historical_event", "monument_antiquity", "state_jurisdiction"],
        "basemap": "atlas",
        "note_de": "Urkundliche Ersterwähnungen, Kriege, Stadtbrände, Burgen und Herrschaftsgrenzen von 999 bis 1870.",
        "note_en": "Charters, wars, town fires, castles, and territorial jurisdiction from 999 to 1870.",
    },
]

VALID_STATUSES = {"observed", "historical", "declining_extinct", "expanding_new", "assessed", "unknown"}

DISTRICT_PATTERNS = [
    ("Gera", re.compile(r"\b(landest?h(?:eil|\.)?\s+gera|landraths?(?:amts)?bezirk\s+gera|bezirk\s+gera|herrschaft\s+gera|f[üu]rstenthum\s+gera|geraer\s+(?:gebiet|landestheil|bezirk|kreis)|unterland|pflege\s+langenberg|amt\s+gera)\b", re.I)),
    ("Schleiz", re.compile(r"\b(landest?h(?:eil|\.)?\s+schleiz|landraths?(?:amts)?bezirk\s+schleiz|bezirk\s+schleiz|herrschaft\s+schleiz|f[üu]rstenthum\s+schleiz|schleizer\s+(?:gebiet|landestheil|bezirk)|wisentaland|pflege\s+reichenfels|pflege\s+saalburg|herrschaft\s+saalburg|amt\s+schleiz)\b", re.I)),
    ("Lobenstein-Ebersdorf", re.compile(r"\b(landest?h(?:eil|\.)?\s+lobenstein(?:-ebersdorf)?|lobenstein[- ]ebersdorfer?\s+(?:gebiet|landestheil|bezirk)?|f[üu]rstenthum\s+lobenstein(?:-ebersdorf)?|herrschaft\s+lobenstein(?:-ebersdorf)?|herrschaft\s+ebersdorf|herrschaft\s+hirschberg|oberland|frankenwald|amt\s+lobenstein|amt\s+hirschberg)\b", re.I)),
]

PURE_DISTRICT_RE = re.compile(
    r"^(?:der\s+|das\s+|die\s+|im\s+|in\s+dem\s+|in\s+der\s+)?(?:"
    r"landest?h(?:eil|\.)?\s+(?:gera|schleiz|lobenstein(?:-ebersdorf)?)|"
    r"landraths?(?:amts)?bezirk\s+(?:gera|schleiz|lobenstein(?:-ebersdorf)?)|"
    r"(?:bezirk|herrschaft|f[üu]rstenthum|amt|landschaft)\s+(?:gera|schleiz|lobenstein(?:-ebersdorf)?|ebersdorf|saalburg|hirschberg)|"
    r"(?:geraer|schleizer|lobensteiner|lobenstein-ebersdorfer)\s+(?:gebiet|landestheil|bezirk|kreis|oberland|unterland|land)|"
    r"(?:lobenstein-ebersdorf|unterland|oberland|wisentaland|pflege\s+(?:langenberg|reichenfels|saalburg))"
    r")\.?$",
    re.I,
)

PURE_TERRITORY_RE = re.compile(
    r"^(?:das\s+|der\s+|die\s+|im\s+|in\s+)?(?:"
    r"f[üu]rstenthum(?:\s+reu[ßs](?:\s*j\.?\s*l\.?|\s+j[üu]ngerer\s+linie)?)?|"
    r"reu[ßs]\s*(?:j\.?\s*l\.?|j[üu]ngerer\s+linie)|"
    r"unterland\s+und\s+oberland|oberland\s+und\s+unterland|"
    r"ganze[ns]?\s+land|lande?sgebiet|norddeutscher?\s+bund|deutsches?\s+reich|zollverein|th[üu]ringen|vogtland|voigtland|sachsen|preu[ßs]en|bayern"
    r")\.?$",
    re.I,
)

TERRITORY_PATTERNS = re.compile(
    r"\b(f[üu]rstenthum|reu[ßs]\s*j\.?\s*l\.?|ganze[ns]?\s+land|im\s+lande|des\s+landes|f[üu]rstenthums|allgemein|th[üu]ringen|vogtland|norddeutscher?\s+bund)\b",
    re.I,
)


def norm_key(s: str) -> str:
    s = (s or "").strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


def norm_ascii(s: str) -> str:
    t = norm_key(s)
    for a, b in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]:
        t = t.replace(a, b)
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def load_basemap():
    return {
        "territories": json.loads((GEO_DIR / "territories.geojson").read_text(encoding="utf-8")),
        "relief": json.loads((GEO_DIR / "relief.geojson").read_text(encoding="utf-8")),
        "rivers": json.loads((GEO_DIR / "rivers.geojson").read_text(encoding="utf-8")),
        "ponds": json.loads((GEO_DIR / "ponds.geojson").read_text(encoding="utf-8")),
        "railways": json.loads((GEO_DIR / "railways.geojson").read_text(encoding="utf-8")),
        "neighbours": json.loads((GEO_DIR / "neighbours.json").read_text(encoding="utf-8")),
    }


def load_part2_page_map():
    """Map Part II printed page number -> list of (place_id, landestheil) articles appearing on that page."""
    page_map = defaultdict(list)
    for g in ["G1.json", "G2.json", "G3.json", "G4.json", "G5.json", "G6.json"]:
        data = json.loads((EDITION / "gazetteer" / g).read_text(encoding="utf-8"))["entries"]
        for e in data:
            sp = (e.get("start") or {}).get("page")
            ep = (e.get("end") or {}).get("page")
            if sp and str(sp).isdigit():
                p0 = int(sp)
                p1 = int(ep) if ep and str(ep).isdigit() else p0
                for p in range(p0, p1 + 1):
                    page_map[p].append((e["id"], e.get("landestheil") or ""))
    return page_map


class GazetteerMatcher:
    def __init__(self, gaz_doc):
        self.gaz = gaz_doc
        self.by_id = {p["id"]: p for p in gaz_doc["places"]}
        self.alias_index = gaz_doc["alias_index"]
        self.subplace_index = gaz_doc["subplace_index"]
        self.page_map = load_part2_page_map()

        # Pre-compile longest-first tokens for phrase extraction (len >= 4)
        self.known_aliases = sorted(
            [k for k in self.alias_index.keys() if len(k) >= 4],
            key=len,
            reverse=True,
        )

    def _pick_best(self, cand_ids, landestheil_hint="", prefer_water=False, page_num=None):
        cands = [self.by_id[cid] for cid in cand_ids if cid in self.by_id]
        if not cands:
            return None
        # Exclude district overviews from point matches unless nothing else exists
        non_ov = [c for c in cands if not c.get("is_district_overview")]
        if non_ov:
            cands = non_ov

        page_ids = set()
        if page_num is not None and page_num in self.page_map:
            page_ids = {pid for pid, _ in self.page_map[page_num]}

        def score(p):
            s = 0
            if p["id"] in page_ids:
                s += 100
            if landestheil_hint and p.get("landestheil") == landestheil_hint:
                s += 30
            if p.get("source_group") == "part2_gazetteer":
                s += 20
            elif p.get("source_group") == "registry_nature":
                s += 18 if prefer_water else 12
            if p.get("lat") is not None:
                s += 15
            if prefer_water and p.get("coord_precision") == "water_feature":
                s += 25
            if p.get("in_principality"):
                s += 8
            return s

        cands.sort(key=score, reverse=True)
        return cands[0]

    def _infer_landestheil_from_text(self, text, page_num=None, fallback=""):
        if fallback in ("Gera", "Schleiz", "Lobenstein-Ebersdorf"):
            return fallback
        if text:
            for lt, pat in DISTRICT_PATTERNS:
                if pat.search(text):
                    return lt
        if page_num is not None:
            if 407 <= page_num <= 569:
                return "Gera"
            if 570 <= page_num <= 705:
                return "Schleiz"
            if 706 <= page_num <= 825:
                return "Lobenstein-Ebersdorf"
        return ""

    def match(self, place_text="", place_canonical="", landestheil="", page="", unit="", layer=""):
        page_num = int(page) if str(page).isdigit() else None
        lt_hint = self._infer_landestheil_from_text(f"{place_canonical} {place_text} {unit}", page_num, landestheil)
        prefer_water = layer in ("hydrology_waters", "fauna_wildlife")

        # 0. Guard pure district-level or territory-wide phrases BEFORE town-name matching
        primary = (place_canonical or place_text or "").strip()
        if primary:
            if PURE_DISTRICT_RE.match(primary):
                lt_d = self._infer_landestheil_from_text(primary, page_num, lt_hint)
                return None, lt_d or lt_hint, "district_level", "district_pattern"
            if PURE_TERRITORY_RE.match(primary):
                return None, "", "territory_wide", "territory_pattern"

        # 1. Exact lookup on place_canonical and place_text (including cleaned variants)
        raw_candidates = []
        for raw in (place_canonical, place_text):
            if not raw:
                continue
            raw_candidates.append(raw)
            # Strip common German geographic prefixes/qualifiers
            cleaned = re.sub(
                r"^(stadt|dorf|flecken|marktflecken|schlo[ßs]|burg|rittergut|kammergut|vorwerk|amt|pflege|flur|gemeinde|kirchspiel|pfarrei|w[üu]stung|gut|saline|hammer|m[üu]hle)\s+",
                "",
                raw.strip(),
                flags=re.I,
            )
            if cleaned != raw.strip():
                raw_candidates.append(cleaned)
            # Extract after "bei ", "zu ", "in ", "an der ", "am ", "im "
            for m in re.finditer(r"\b(?:bei|zu|in|am|an der|an dem|im|von|um|zwischen|oberhalb|unterhalb|nahe)\s+([A-ZÄÖÜ][a-zäöüß\-]+(?:\s+[A-ZÄÖÜ][a-zäöüß\-]+)?)", raw):
                raw_candidates.append(m.group(1))
            # Split compound lists like "Gera und Köstritz", "Weiße Elster bei Gera"
            for part in re.split(r"[,;/()]+|\bund\b|\bbis\b|\bbei\b", raw):
                part = part.strip()
                if len(part) >= 3:
                    raw_candidates.append(part)

        for cand in raw_candidates:
            for k in (norm_key(cand), norm_ascii(cand)):
                if k in self.alias_index:
                    p = self._pick_best(self.alias_index[k], lt_hint, prefer_water, page_num)
                    if p:
                        if p.get("lat") is not None:
                            return p["id"], p.get("landestheil") or lt_hint, p["coord_precision"], "alias_exact"
                        # Unlocated Wüstung or district overview -> honest district_level
                        return None, p.get("landestheil") or lt_hint, "district_level", "unlocated_gazetteer_entry"
                if k in self.subplace_index:
                    p = self._pick_best(self.subplace_index[k], lt_hint, prefer_water, page_num)
                    if p and p.get("lat") is not None:
                        return p["id"], p.get("landestheil") or lt_hint, "exact_place", "subplace_match"

        # 2. Substring token search inside place_text/place_canonical (word-boundary guarded)
        combo = norm_key(f"{place_canonical} {place_text}")
        if combo and len(combo) >= 4:
            for tok in self.known_aliases:
                if tok in combo:
                    if re.search(rf"(?:^|[^a-zäöüß]){re.escape(tok)}(?:$|[^a-zäöüß])", combo):
                        p = self._pick_best(self.alias_index[tok], lt_hint, prefer_water, page_num)
                        if p and p.get("lat") is not None:
                            return p["id"], p.get("landestheil") or lt_hint, p["coord_precision"], "phrase_token"

        # 3. Check explicit district-level or territory-wide phrasing BEFORE Part II page fallback
        if place_text or place_canonical:
            check_s = f"{place_canonical} {place_text}"
            for lt, pat in DISTRICT_PATTERNS:
                if pat.search(check_s):
                    return None, lt, "district_level", "district_pattern"
            if TERRITORY_PATTERNS.search(check_s):
                return None, lt_hint, "territory_wide", "territory_pattern"

        # 4. Part II single-article page fallback (only when page has a clear Part II settlement article)
        if page_num is not None and page_num in self.page_map:
            arts = [
                (pid, lt)
                for pid, lt in self.page_map[page_num]
                if pid in self.by_id and not self.by_id[pid].get("is_district_overview")
            ]
            # Unambiguous single settlement article on this page
            if len(arts) == 1:
                pid, lt = arts[0]
                p = self.by_id[pid]
                if p.get("lat") is not None:
                    return pid, p.get("landestheil") or lt, "exact_place", "part2_page_context"
                return None, p.get("landestheil") or lt, "district_level", "part2_unlocated_page"

        # 5. District-level fallback if Landestheil is known (e.g. Part II multi-entry page or district heading)
        if lt_hint:
            return None, lt_hint, "district_level", "district_context"

        return None, "", "territory_wide", "territory_default"


def parse_year(time_text, date_edtf=""):
    for s in (str(date_edtf or ""), str(time_text or "")):
        m = re.search(r"\b(9\d{2}|1[0-8]\d{2})\b", s)
        if m:
            y = int(m.group(1))
            if 900 <= y <= 1875:
                return y
    return None


def infer_part(unit: str, page: str) -> str:
    if unit and unit.startswith("t2"):
        return "t2"
    if unit and unit.startswith("t1"):
        return "t1"
    if str(page).isdigit():
        p = int(page)
        if 405 <= p <= 825:
            return "t2"
        if 1 <= p <= 404:
            return "t1"
    return "back"


def build_bundle(gaz_doc, records, events, total_units, is_sample=False):
    basemap = load_basemap()
    by_id = {p["id"]: p for p in gaz_doc["places"]}

    # Count per place and per layer
    place_layer_counts = defaultdict(Counter)
    layer_stmt_counts = Counter()
    layer_geo_counts = Counter()
    layer_places = defaultdict(set)
    layer_subjects = defaultdict(Counter)
    layer_subject_en = {}
    district_layer_counts = {
        "Gera": Counter(),
        "Schleiz": Counter(),
        "Lobenstein-Ebersdorf": Counter(),
    }

    for r in records:
        lay = r["layer"]
        layer_stmt_counts[lay] += 1
        subj = (r.get("subject") or "").strip()
        if subj:
            layer_subjects[lay][subj] += 1
            if r.get("subject_en") and subj not in layer_subject_en:
                layer_subject_en[subj] = r["subject_en"]
        pid = r.get("place_id")
        if pid and pid in by_id and by_id[pid].get("lat") is not None:
            layer_geo_counts[lay] += 1
            layer_places[lay].add(pid)
            place_layer_counts[pid][lay] += 1
        lt = r.get("landestheil")
        if lt in district_layer_counts:
            district_layer_counts[lt][lay] += 1

    for ev in events:
        lay = ev.get("layer") or "historical_event"
        layer_stmt_counts[lay] += 1
        subj = (ev.get("type") or ev.get("extent") or "").strip()
        if subj:
            layer_subjects[lay][subj] += 1
        pid = ev.get("place_id")
        if pid and pid in by_id and by_id[pid].get("lat") is not None:
            layer_geo_counts[lay] += 1
            layer_places[lay].add(pid)
            place_layer_counts[pid][lay] += 1
        lt = ev.get("landestheil")
        if lt in district_layer_counts:
            district_layer_counts[lt][lay] += 1

    # Assemble places list: all geocoded Part II places + any geocoded registry_nature/registry_place with >= 1 record
    # (plus key in-principality water/mountain features)
    bundle_places = []
    for p in gaz_doc["places"]:
        if p.get("lat") is None or p.get("lon") is None:
            continue
        pid = p["id"]
        c_by_l = dict(place_layer_counts.get(pid, {}))
        tot = sum(c_by_l.values())
        include = (
            p["source_group"] == "part2_gazetteer"
            or tot > 0
            or (p["source_group"] == "registry_nature" and p.get("in_principality") and p.get("kind") in ("Fluss", "Teichgebiet", "Teich"))
        )
        if not include:
            continue
        bundle_places.append({
            "id": pid,
            "name": p["name"],
            "landestheil": p["landestheil"],
            "kind": p["kind"],
            "kind_en": p["kind_en"],
            "lat": p["lat"],
            "lon": p["lon"],
            "coord_precision": p["coord_precision"],
            "coord_source": p["coord_source"],
            "geonames": p["geonames"],
            "inhabitants_1867": p["inhabitants_1867"],
            "houses_1867": p["houses_1867"],
            "elevation_fuss": p["elevation_fuss"],
            "elevation_m": p["elevation_m"],
            "wuestung": p["wuestung"],
            "gazetteer_page": p["gazetteer_page"],
            "edition_url": p["edition_url"],
            "counts_by_layer": c_by_l,
            "total_records": tot,
        })

    # Assemble layers list
    layers_out = []
    for ldef in LAYER_DEFS:
        lid = ldef["id"]
        top_s = [
            {"subject": s, "subject_en": layer_subject_en.get(s, s), "count": cnt}
            for s, cnt in layer_subjects[lid].most_common(8)
        ]
        layers_out.append({
            **ldef,
            "statement_count": int(layer_stmt_counts[lid]),
            "geocoded_count": int(layer_geo_counts[lid]),
            "place_count": len(layer_places[lid]),
            "top_subjects": top_s,
        })

    # Assemble districts
    districts_out = {}
    for lt, dinfo in gaz_doc["districts"].items():
        districts_out[lt] = {
            "de": dinfo["de"],
            "en": dinfo["en"],
            "mean_elev_m": dinfo["mean_elev_m"],
            "inhabitants_1867": dinfo["inhabitants_1867"],
            "houses_1867": dinfo["houses_1867"],
            "counts_by_layer": dict(district_layer_counts[lt]),
        }

    # Exact/normalised quote rate
    all_items = records + events
    q_ok = sum(1 for x in all_items if x.get("quote_check") in ("exact_on_page", "normalised_on_page", "exact", "normalised"))
    exact_quote_rate = round(q_ok / len(all_items), 4) if all_items else 0.0

    geo_stmts = sum(1 for r in records if r.get("place_id") and r["place_id"] in by_id and by_id[r["place_id"]].get("lat") is not None)
    geo_evs = sum(1 for e in events if e.get("place_id") and e["place_id"] in by_id and by_id[e["place_id"]].get("lat") is not None)

    bundle = {
        "meta": {
            "title_de": "Themenatlas Reuß j. L. (Brückner 1870)",
            "title_en": "Thematic GIS Atlas of Reuss Younger Line (Brückner 1870)",
            "edition_base_url": EDITION_BASE_URL,
            "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "is_sample": is_sample,
            "total_pages": 856,
            "total_units": total_units,
            "total_statements": len(records),
            "total_events": len(events),
            "geocoded_statements": geo_stmts,
            "geocoded_events": geo_evs,
            "exact_quote_rate": exact_quote_rate,
            "bounds": ATLAS_BOUNDS,
        },
        "realms": REALMS,
        "layers": layers_out,
        "presets": PRESETS,
        "places": bundle_places,
        "records": records,
        "events": events,
        "districts": districts_out,
        "basemap": basemap,
    }
    return bundle


def write_per_layer_geojsons(bundle):
    SITE_LAYERS_DIR.mkdir(parents=True, exist_ok=True)
    place_map = {p["id"]: p for p in bundle["places"]}
    by_layer = defaultdict(list)
    for r in bundle["records"]:
        by_layer[r["layer"]].append(r)
    for ev in bundle["events"]:
        by_layer[ev.get("layer", "historical_event")].append(ev)

    for ldef in LAYER_DEFS:
        lid = ldef["id"]
        feats = []
        for item in by_layer.get(lid, []):
            pid = item.get("place_id")
            if not pid or pid not in place_map:
                continue
            p = place_map[pid]
            props = {k: v for k, v in item.items() if k != "species"}
            if "species" in item:
                props["species"] = item["species"]
            props["place_name"] = p["name"]
            props["elevation_m"] = p["elevation_m"]
            feats.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [p["lon"], p["lat"]]},
                "properties": props,
            })
        fc = {"type": "FeatureCollection", "name": lid, "features": feats}
        (SITE_LAYERS_DIR / f"{lid}.geojson").write_text(
            json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )


def make_sample_records_and_events():
    """60+ realistic sample records & events across all 5 realms and all 18 layers grounded in Brückner (1870)."""
    def rec(idx, layer, subj, subj_en, attr, val, unit_s, species, status, time_t, year, pid, ptxt, lt, prec, part, u, pg, quote):
        return {
            "id": f"st_{idx:05d}",
            "kind": "statement",
            "layer": layer,
            "realm": LAYER_BY_ID[layer]["realm"],
            "subject": subj,
            "subject_en": subj_en,
            "attribute": attr,
            "value": val,
            "value_unit": unit_s,
            "species": species,
            "status": status,
            "time_text": time_t,
            "year": year,
            "place_id": pid,
            "place_text": ptxt,
            "landestheil": lt,
            "precision": prec,
            "part": part,
            "unit": u,
            "page": str(pg),
            "quote": quote,
            "quote_check": "exact_on_page",
            "confidence": "high",
            "edition_url": f"{EDITION_BASE_URL}/seite/{pg}.html",
        }

    records = [
        # 1. relief_geology
        rec(1, "relief_geology", "Kulm-Thonschiefer", "Culm clay slate", "Gesteinsart", "mächtige Thonschieferlager", "", [], "observed", "1870", 1870, "lobenstein", "Lobenstein", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-1-5_geognosie", 29, "Die Culmformation mit ihren Dachschieferlagern bildet den Grundstock des Lobensteiner Oberlandes."),
        rec(2, "relief_geology", "Zechstein", "Zechstein limestone", "Aufschluss", "Dolomit und Gyps", "", [], "observed", "1870", 1870, "gera", "Gera", "Gera", "exact_place", "t1", "t1-1-5_geognosie", 36, "Bei Gera tritt die Zechsteinformation mit Dolomit, Rauchwacke und Gyps deutlich zu Tage."),
        rec(3, "relief_geology", "Sieglitzberg", "Sieglitzberg peak", "Höhe", "1925", "Fuß", [], "observed", "1870", 1870, "wurzbach", "Wurzbach / Sieglitzberg", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-1-4_plastik", 22, "Der Sieglitzberg bei Wurzbach erhebt sich als eine der höchsten Kuppen des Oberlandes."),
        rec(4, "relief_geology", "Buntsandstein", "Bunter sandstone", "Verbreitung", "Nordwestrand des Unterlandes", "", [], "observed", "1870", 1870, "koestritz", "Köstritz", "Gera", "exact_place", "t2", "t2-1_gera_nord", 495, "Bei Köstritz lagert der bunte Sandstein über dem Zechstein und speist fruchtbare Thalgründe."),

        # 2. hydrology_waters
        rec(5, "hydrology_waters", "Weiße Elster", "Weiße Elster river", "Flusslauf", "Hauptfluss des Unterlandes", "", [], "observed", "1870", 1870, "gera", "Weiße Elster bei Gera", "Gera", "water_feature", "t1", "t1-1-6_bewaesserung", 48, "Die weiße Elster durchströmt den Landestheil Gera in breiter, fruchtbarer Thalaue."),
        rec(6, "hydrology_waters", "Saale", "Saale river", "Gefälle & Lauf", "tief eingeschnittenes Schieferthal", "", [], "observed", "1870", 1870, "saalburg", "Saale bei Saalburg", "Schleiz", "water_feature", "t1", "t1-1-6_bewaesserung", 43, "Bei Saalburg windet sich die Saale tief zwischen steilen, bewaldeten Schieferwänden hindurch."),
        rec(7, "hydrology_waters", "Plothener Teiche", "Plothen ponds", "Gewässeranzahl", "über 500 Teiche", "Teiche", [], "observed", "1870", 1870, "reg-plothen", "Plothen", "Schleiz", "water_feature", "t1", "t1-1-6_bewaesserung", 52, "Auf der Hochfläche von Plothen breitet sich eine ausgedehnte Gruppe von Fischteichen aus."),
        rec(8, "hydrology_waters", "Mineralquelle", "Mineral spring", "Nutzung", "eisenhaltige Heilquelle", "", [], "observed", "1870", 1870, "lobenstein", "Lobenstein", "Lobenstein-Ebersdorf", "exact_place", "t2", "t2-3_lobenstein", 715, "Die stahlhaltige Mineralquelle zu Lobenstein wird zu Bade- und Trinkkuren genutzt."),

        # 3. climate_weather
        rec(9, "climate_weather", "Jahresmitteltemperatur", "Mean annual temperature", "Temperatur", "6,8", "°R", [], "observed", "1870", 1870, "gera", "Gera", "Gera", "exact_place", "t1", "t1-1-7_klima", 58, "Im Elsterthale bei Gera ist das Klima mild und gestattet frühen Beginn der Feldarbeiten."),
        rec(10, "climate_weather", "Schneelage", "Snow cover duration", "Dauer", "bis spät in den April", "", [], "observed", "1870", 1870, "wurzbach", "Wurzbach", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-1-7_klima", 62, "Auf den Höhen des Oberlandes liegt der Schnee oft bis tief in den Frühling hinein."),
        rec(11, "climate_weather", "Höhenklima", "Upland climate", "Charakteristik", "rauher als im Unterland", "", [], "assessed", "1870", 1870, None, "Oberland (Lobenstein-Ebersdorf)", "Lobenstein-Ebersdorf", "district_level", "t1", "t1-1-7_klima", 60, "Zwischen dem Unterlande und dem Oberlande macht sich ein bedeutender Unterschied der Wärme und Reifezeit bemerkbar."),

        # 4. flora_vegetation
        rec(12, "flora_vegetation", "Fichte", "Norway spruce", "Dominanz", "herrschender Waldbaum des Oberlandes", "", ["Picea abies"], "observed", "1870", 1870, "ebersdorf", "Ebersdorf", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-1-8_vegetation", 73, "Im Oberlande herrscht die Fichte in geschlossenen, dunklen Beständen vor."),
        rec(13, "flora_vegetation", "Weinrebe", "Grapevine", "Anbau", "ehemals an sonnigen Hängen, jetzt aufgegeben", "", ["Vitis vinifera"], "declining_extinct", "1870", 1870, "gera", "Gera / Hainberg", "Gera", "exact_place", "t1", "t1-1-8_vegetation", 78, "Der frühere Weinbau an den sonnigen Abhängen bei Gera ist bis auf geringe Spuren verschwunden."),
        rec(14, "flora_vegetation", "Arnika", "Mountain arnica", "Vorkommen", "auf Gebirgswiesen häufig", "", ["Arnica montana"], "observed", "1870", 1870, "tanna", "Tanna", "Schleiz", "exact_place", "t1", "t1-1-8_vegetation", 76, "Auf den höheren Bergwiesen des Oberlandes wächst Arnica montana in Menge."),
        rec(15, "flora_vegetation", "Rotbuche", "European beech", "Bestand", "gemischte Laubholzbestände", "", ["Fagus sylvatica"], "observed", "1870", 1870, "osterstein", "Osterstein / Hainberg", "Gera", "exact_place", "t2", "t2-1_gera_stadt", 416, "Der waldreiche Hainberg unter dem Residenzschloss Osterstein trägt schöne Buchen- und Eichenbestände."),

        # 5. fauna_wildlife
        rec(16, "fauna_wildlife", "Flussperlmuschel", "Freshwater pearl mussel", "Vorkommen", "in der Weißen Elster, stark abnehmend", "", ["Margaritifera margaritifera"], "declining_extinct", "1870", 1870, "gera", "Weiße Elster bei Gera", "Gera", "water_feature", "t1", "t1-1-9_fauna", 87, "Die Flussperlmuschel kommt in der weißen Elster nur noch vereinzelt vor und nimmt stetig ab."),
        rec(17, "fauna_wildlife", "Lachs", "Atlantic salmon", "Wanderung", "stieg früher in die Saale und Elster auf", "", ["Salmo salar"], "declining_extinct", "1870", 1870, "saalburg", "Saale bei Saalburg", "Schleiz", "water_feature", "t1", "t1-1-9_fauna", 86, "Der Lachs, der ehemals bis in die obere Saale heraufstieg, wird durch die Wehre immer seltener."),
        rec(18, "fauna_wildlife", "Auerhahn", "Western capercaillie", "Vorkommen", "in den großen Waldungen des Oberlandes", "", ["Tetrao urogallus"], "observed", "1870", 1870, "wurzbach", "Wurzbacher Forst", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-1-9_fauna", 84, "In den stillen Fichtenforsten um Wurzbach und Lobenstein hält sich noch der Auerhahn."),
        rec(19, "fauna_wildlife", "Wolf", "Grey wolf", "Ausrottung", "im 17. Jahrhundert ausgerottet", "", ["Canis lupus"], "declining_extinct", "17. Jh.", 1650, None, "Fürstenthum Reuß j. L.", "", "territory_wide", "t1", "t1-1-9_fauna", 82, "Wölfe und Bären, welche noch nach dem dreißigjährigen Kriege die Waldungen unsicher machten, sind längst ausgerottet."),
        rec(20, "fauna_wildlife", "Bachforelle", "Brown trout", "Vorkommen", "reichlich in Gebirgsbächen", "", ["Salmo trutta"], "observed", "1870", 1870, "hirschberg", "Saale und Sormitz bei Hirschberg", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-1-9_fauna", 86, "Die klaren Gebirgsbäche des Oberlandes sind reich an schmackhaften Forellen."),

        # 6. land_use_cover
        rec(21, "land_use_cover", "Flurverteilung", "Field land-cover ratio", "Ackerlandanteil", "vorwiegend fruchtbares Ackerland", "", [], "observed", "1870", 1870, "lusan", "Lusan", "Gera", "exact_place", "t2", "t2-1_gera_sued", 451, "Die Flur von Lusan umfasst vorzügliches, ebenes Acker- und Wiesenland in der Elsteraue."),
        rec(22, "land_use_cover", "Waldanteil", "Forest cover share", "Flächenanteil", "über die Hälfte Wald", "%", [], "observed", "1870", 1870, None, "Landestheil Lobenstein-Ebersdorf", "Lobenstein-Ebersdorf", "district_level", "t1", "t1-3-4_forstwirthschaft", 237, "Im Landestheile Lobenstein-Ebersdorf bedecken die Waldungen einen überwiegenden Theil der Bodenfläche."),
        rec(23, "land_use_cover", "Separation", "Land consolidation", "Durchführung", "Zusammenlegung der Grundstücke im Gange", "", [], "expanding_new", "1870", 1870, "schleiz", "Schleiz", "Schleiz", "exact_place", "t1", "t1-3-2_landwirthschaft", 218, "Die Zusammenlegung der zerstückelten Fluren schreitet auch im Landestheile Schleiz merklich voran."),

        # 7. agriculture_crops
        rec(24, "agriculture_crops", "Weizen", "Wheat", "Anbau", "ergiebiger Anbau auf Lehmboden", "", ["Triticum aestivum"], "observed", "1870", 1870, "koestritz", "Köstritz", "Gera", "exact_place", "t1", "t1-3-2_landwirthschaft", 222, "Im Unterlande bei Köstritz und Gera gedeihen Weizen, Gerste und Raps in reichem Ertrage."),
        rec(25, "agriculture_crops", "Hafer und Kartoffeln", "Oats and potatoes", "Hauptfrüchte", "vorherrschend auf Höhenböden", "", ["Avena sativa", "Solanum tuberosum"], "observed", "1870", 1870, "saaldorf", "Saaldorf", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-3-2_landwirthschaft", 224, "Auf den rauheren Höhen des Oberlandes bilden Hafer, Roggen und Kartoffeln die Hauptfeldfrüchte."),
        rec(26, "agriculture_crops", "Blumen- und Gemüsebau", "Floriculture and market gardening", "Spezialkultur", "berühmte Dahlien- und Rosenzucht", "", [], "expanding_new", "1870", 1870, "koestritz", "Köstritz", "Gera", "exact_place", "t2", "t2-1_gera_nord", 497, "Köstritz genießt weit über die Landesgrenzen hinaus Ruf durch seine Handelsgärtnereien und Dahlienzucht."),
        rec(27, "agriculture_crops", "Flachs", "Flax", "Anbau", "bedeutender Flachsbau", "", ["Linum usitatissimum"], "observed", "1870", 1870, "hohenleuben", "Hohenleuben", "Schleiz", "exact_place", "t2", "t2-2_reichenfels", 634, "In der Pflege Reichenfels um Hohenleuben wird starker Flachsbau betrieben."),

        # 8. livestock_pastoral
        rec(28, "livestock_pastoral", "Karpfenzucht", "Carp farming", "Teichwirtschaft", "große fürstliche und bäuerliche Fischteiche", "", ["Cyprinus carpio"], "observed", "1870", 1870, "dittersdorf", "Dittersdorf / Plothener Teiche", "Schleiz", "exact_place", "t1", "t1-3-3_viehzucht", 235, "Die Plothener Teiche liefern alljährlich reiche Erträge an Karpfen und Schleien."),
        rec(29, "livestock_pastoral", "Voigtländisches Rindvieh", "Vogtland cattle", "Rasse", "kräftiges Arbeits- und Zugvieh", "", ["Bos taurus"], "observed", "1870", 1870, "schleiz", "Schleiz", "Schleiz", "exact_place", "t1", "t1-3-3_viehzucht", 232, "Im Wisentalande herrscht der rothbraune voigtländische Rindviehschlag vor."),
        rec(30, "livestock_pastoral", "Schafzucht", "Sheep farming", "Bestand", "veredelte Merinoschäfereien auf Rittergütern", "", ["Ovis aries"], "observed", "1870", 1870, "ebersdorf", "Ebersdorf", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-3-3_viehzucht", 233, "Die größeren Güter unterhalten veredelte Schafheerden, wenngleich die Schafzucht neuerdings abnimmt."),

        # 9. forestry_timber
        rec(31, "forestry_timber", "Saalflößerei", "Saale timber rafting", "Holztransport", "Scheit- und Langholzflößerei auf der Saale", "", [], "observed", "1870", 1870, "saalburg", "Saalburg", "Schleiz", "exact_place", "t1", "t1-3-4_forstwirthschaft", 240, "Auf der Saale werden alljährlich tausende Klaftern Scheitholz und Stämme aus dem Oberlande geflößt."),
        rec(32, "forestry_timber", "Fürstliche Forste", "Princely forests", "Bewirtschaftung", "geregelte Hochwaldwirthschaft", "", [], "observed", "1870", 1870, "wurzbach", "Wurzbach", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-3-4_forstwirthschaft", 238, "Die fürstlichen Forstreviere des Oberlandes liefern Bauholz, Bretter und Brennholz weithin in das Tiefland."),
        rec(33, "forestry_timber", "Pechsiederei", "Pitch boiling", "Nebennutzung", "früher verbreitet, jetzt stark zurückgedrängt", "", [], "declining_extinct", "1870", 1870, "harra", "Harra", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-3-4_forstwirthschaft", 239, "Das ehemals übliche Harzscharren und Pechsieden ist aus Rücksicht auf den Holzzuwachs stark eingeschränkt."),

        # 10. mining_quarrying
        rec(34, "mining_quarrying", "Saline Heinrichshall", "Heinrichshall saltworks", "Produktion", "Soleförderung und Siedesalz", "", [], "expanding_new", "1870", 1870, "heinrichshall", "Heinrichshall", "Gera", "exact_place", "t2", "t2-1_gera_nord", 506, "Die Saline Heinrichshall bei Köstritz gewinnt reiche Sole aus dem Zechstein und verbindet damit chemische Fabrikation."),
        rec(35, "mining_quarrying", "Dachschieferbrüche", "Roofing slate quarries", "Abbau", "bedeutende Brüche im Culmschiefer", "", [], "expanding_new", "1870", 1870, "wurzbach", "Wurzbach", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-3-5_bergbau", 249, "Die Dachschieferbrüche bei Wurzbach und Oßla liefern vorzüglichen Schiefer für den weiten Versand."),
        rec(36, "mining_quarrying", "Eisenhämmer", "Iron hammer forges", "Betrieb", "mehrere alte Hammerwerke eingegangen", "", [], "declining_extinct", "1870", 1870, "harra", "Harra / Saalhammer", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-3-5_bergbau", 245, "Manche der früher blühenden Eisenhämmer an der Saale und Sormitz konnten dem auswärtigen Steinkohleneisen nicht standhalten."),
        rec(37, "mining_quarrying", "Silber- und Kupferbergbau", "Silver and copper mining", "Geschichte", "ehemals bei Lobenstein betrieben, jetzt auflässig", "", [], "declining_extinct", "1870", 1870, "lobenstein", "Lobenstein", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-3-5_bergbau", 243, "Der alte Erzbergbau auf Silber, Kupfer und Kobalt bei Lobenstein liegt größtentheils darnieder."),

        # 11. industry_mills_trade
        rec(38, "industry_mills_trade", "Kammgarn- und Wollweberei", "Worsted and woollen weaving", "Fabrikation", "führender Industriezweig des Landes", "", [], "expanding_new", "1870", 1870, "gera", "Gera", "Gera", "exact_place", "t1", "t1-3-6_industrie", 253, "Gera bildet mit seinen Kammgarnspinnereien, Wollwebereien, Färbereien und Appreturanstalten den gewerblichen Mittelpunkt des Fürstenthums."),
        rec(39, "industry_mills_trade", "Lederfabrikation", "Leather tanning", "Gewerbe", "bedeutende Weiß- und Lohgerbereien", "", [], "expanding_new", "1870", 1870, "hirschberg", "Hirschberg", "Lobenstein-Ebersdorf", "exact_place", "t2", "t2-3_hirschberg", 810, "Hirschberg an der Saale ist durch seine ausgedehnten Lederfabriken und Gerbereien weit bekannt."),
        rec(40, "industry_mills_trade", "Eisenbahn Weißenfels–Gera", "Weißenfels–Gera Railway", "Eröffnung", "1859 eröffnet, 1865 Anschluss nach Gößnitz", "", [], "expanding_new", "1859–1865", 1859, "gera", "Gera", "Gera", "exact_place", "t1", "t1-3-7_handel", 260, "Durch die Eisenbahnen nach Weißenfels (1859) und Gößnitz (1865) hat der Verkehr Geras mächtigen Aufschwung genommen."),
        rec(41, "industry_mills_trade", "Bierbrauerei Köstritz", "Köstritz brewery", "Gewerbe", "berühmtes Schwarzbier", "", [], "observed", "1870", 1870, "koestritz", "Köstritz", "Gera", "exact_place", "t2", "t2-1_gera_nord", 496, "Die fürstliche Brauerei zu Köstritz versendet ihr dunkles Bier weithin durch Deutschland."),

        # 12. demography_settlement
        rec(42, "demography_settlement", "Einwohnerzahl Gera", "Population of Gera", "Zählung 1867", "16283", "Einwohner", [], "expanding_new", "1867", 1867, "gera", "Gera", "Gera", "exact_place", "t2", "t2-1_gera_stadt", 428, "Die Stadt Gera zählt nach der Volkszählung von 1867 bereits 16.283 Einwohner in 1.087 Häusern."),
        rec(43, "demography_settlement", "Wüstung Triemsdorf", "Deserted village Triemsdorf", "Siedlungsstatus", "seit dem Spätmittelalter wüst", "", [], "declining_extinct", "1870", 1870, "triemsdorf", "Triemsdorf", "Schleiz", "exact_place", "t2", "t2-2_schleiz", 609, "Triemsdorf zwischen Oettersdorf und Pörmitz besteht nur noch als wüste Markung."),
        rec(44, "demography_settlement", "Wüstung Rödel", "Deserted village Rödel", "Siedlungsstatus", "wüste Dorfstelle bei Kleinaga", "", [], "declining_extinct", "1870", 1870, "roedel", "Rödel bei Kleinaga", "Gera", "exact_place", "t2", "t2-1_gera_nord", 522, "Oestlich von Kleinaga bezeichnet der Rödelgrund noch die Stelle des eingegangenen Ortes Rödel."),
        rec(45, "demography_settlement", "Gesamtbevölkerung", "Total population", "Volkszählung 1867", "88097", "Einwohner", [], "observed", "1867", 1867, None, "Fürstenthum Reuß j. L.", "", "territory_wide", "t1", "t1-2-1_statistik", 93, "Das Fürstenthum Reuß jüngerer Linie zählte im December 1867 im Ganzen 88.097 Einwohner."),

        # 13. housing_dress_diet
        rec(46, "housing_dress_diet", "Schieferverkleidung", "Slate cladding", "Bauweise", "Wände und Dächer mit blauem Schiefer gedeckt", "", [], "observed", "1870", 1870, "wurzbach", "Wurzbach", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-2-2_wohnen", 124, "Im Oberlande schützt man Häuser und Giebel gegen Regen und Schnee durch dunkle Schieferbekleidung."),
        rec(47, "housing_dress_diet", "Altenburger und Geraer Tracht", "Traditional peasant dress", "Wandel", "ländliche Tracht weicht städtischer Kleidung", "", [], "declining_extinct", "1870", 1870, "langenberg", "Langenberg", "Gera", "exact_place", "t1", "t1-2-4_kleid_kost", 156, "Im Unterlande weicht die ältere Bauerntracht mehr und mehr der modernen städtischen Kleidung."),
        rec(48, "housing_dress_diet", "Kartoffel- und Klößekost", "Potato and dumpling diet", "Volkskost", "Hauptnahrung im Oberland", "", [], "observed", "1870", 1870, "lobenstein", "Lobenstein", "Lobenstein-Ebersdorf", "exact_place", "t1", "t1-2-4_kleid_kost", 159, "Im Oberlande bilden Kartoffeln in mannigfacher Zubereitung und grüne Klöße die tägliche Hauptkost."),

        # 14. dialect_custom_folklore
        rec(49, "dialect_custom_folklore", "Fränkisch-Voigtländische Mundart", "Franconian-Vogtland dialect", "Sprachgrenze", "Übergang zum Oberfränkischen am Rennsteig", "", [], "observed", "1870", 1870, "tanna", "Tanna / Oberland", "Schleiz", "exact_place", "t1", "t1-2-3_mundart", 142, "Im Oberlande klingt die Mundart entschieden fränkisch und unterscheidet sich merklich von der geraer Redeweise."),
        rec(50, "dialect_custom_folklore", "Sagen vom Schloss Reichenfels", "Legends of Reichenfels Castle", "Sage", "Schatz- und Geistersagen an der Ruine", "", [], "observed", "1870", 1870, "schloss-reichenfels", "Schloss Reichenfels", "Schleiz", "exact_place", "t1", "t1-2-8_sage", 201, "An die alte Burgruine Reichenfels knüpfen sich zahlreiche Volkssagen von versunkenen Schätzen."),

        # 15. health_church_school
        rec(51, "health_church_school", "Herrnhuter Brüdergemeine", "Moravian Church community", "Kirchliche Anstalt", "Erziehungsanstalten und Gemeinde seit 1746", "", [], "observed", "1870", 1870, "ebersdorf", "Ebersdorf", "Lobenstein-Ebersdorf", "exact_place", "t2", "t2-3_ebersdorf", 734, "Die evangelische Brüdergemeine zu Ebersdorf unterhält angesehene Erziehungsanstalten und geordnete Werkstätten."),
        rec(52, "health_church_school", "Rutheneum Gera", "Rutheneum Gymnasium Gera", "Schulwesen", "fürstliches Gymnasium seit 1608", "", [], "observed", "1870", 1870, "gera", "Gera", "Gera", "exact_place", "t1", "t1-4-6_schule", 297, "Das fürstliche Gymnasium Rutheneum zu Gera bildet seit 1608 die oberste gelehrte Bildungsanstalt des Landes."),
        rec(53, "health_church_school", "Landeskrankenhaus", "District hospital", "Gesundheitswesen", "städtisches Krankenhaus und Armenpflege", "", [], "observed", "1870", 1870, "schleiz", "Schleiz", "Schleiz", "exact_place", "t1", "t1-4-8_armenwesen", 306, "In den Hauptstädten Gera, Schleiz und Lobenstein bestehen geordnete Kranken- und Armenanstalten."),

        # 16. state_jurisdiction
        rec(54, "state_jurisdiction", "Landrathsamtsbezirk Gera", "District administration Gera", "Verwaltung", "einer der drei Landestheile", "", [], "observed", "1870", 1870, None, "Landestheil Gera", "Gera", "district_level", "t1", "t1-4-3_verwaltung", 274, "Das Fürstenthum gliedert sich in die drei Landrathsamtsbezirke Gera, Schleiz und Lobenstein-Ebersdorf."),
        rec(55, "state_jurisdiction", "Residenzschloss Osterstein", "Osterstein Residential Palace", "Regierungssitz", "fürstliche Residenz über Gera", "", [], "observed", "1870", 1870, "osterstein", "Osterstein", "Gera", "exact_place", "t2", "t2-1_gera_stadt", 415, "Schloss Osterstein auf dem Hainberge ist die Residenz des regierenden Fürsten Reuß jüngerer Linie."),

        # 18. monument_antiquity
        rec(56, "monument_antiquity", "Burgruine Reichenfels", "Reichenfels Castle ruins", "Denkmal & Verein", "Sitz des Voigtländischen Alterthumsforschenden Vereins", "", [], "observed", "1870", 1870, "schloss-reichenfels", "Schloss Reichenfels", "Schleiz", "exact_place", "t2", "t2-2_reichenfels", 630, "Auf der Ruine Reichenfels bewahrt der Voigtländische Alterthumsforschende Verein seine Sammlungen und Urkunden."),
        rec(57, "monument_antiquity", "Alterthumsfunde", "Prehistoric grave finds", "Bodenfunde", "Urnen und Bronzegeräthe im Orla- und Elstergebiet", "", [], "historical", "vorhistorisch", None, "hohenleuben", "Hohenleuben", "Schleiz", "exact_place", "t1", "t1-4-7_sammlungen", 301, "In der Sammlung zu Hohenleuben werden zahlreiche Urnen und Bronzefunde aus der Umgegend verwahrt."),
    ]

    events = [
        {
            "id": "ev_00001", "type": "charter", "layer": "historical_event", "realm": "history",
            "year": 999, "date_text": "999", "date_edtf": "0999",
            "extent": "Erste urkundliche Erwähnung der Provinz Gera (Schenkung an Stift Quedlinburg)",
            "place_id": "gera", "place_text": "Gera", "landestheil": "Gera", "precision": "exact_place",
            "part": "t1", "unit": "t1-5-1_geschichte", "page": "315",
            "quote": "Im Jahre 999 eignet Kaiser Otto III. die Provinz Gera dem Stifte Quedlinburg zu.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/315.html",
        },
        {
            "id": "ev_00002", "type": "war_destruction", "layer": "historical_event", "realm": "history",
            "year": 1450, "date_text": "16. October 1450", "date_edtf": "1450-10-16",
            "extent": "Zerstörung Geras im Sächsischen Bruderkrieg",
            "place_id": "gera", "place_text": "Gera", "landestheil": "Gera", "precision": "exact_place",
            "part": "t1", "unit": "t1-5-2_geschichte", "page": "338",
            "quote": "Am 16. October 1450 wurde Gera im sächsischen Bruderkriege erstürmt, geplündert und in Asche gelegt.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/338.html",
        },
        {
            "id": "ev_00003", "type": "reformation", "layer": "historical_event", "realm": "history",
            "year": 1533, "date_text": "1533", "date_edtf": "1533",
            "extent": "Einführung der Reformation im Lande Reuß",
            "place_id": "schleiz", "place_text": "Schleiz", "landestheil": "Schleiz", "precision": "exact_place",
            "part": "t1", "unit": "t1-4-5_kirche", "page": "290",
            "quote": "Seit 1533 fand die evangelische Lehre in den reußischen Herrschaften allgemeine Einführung.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/290.html",
        },
        {
            "id": "ev_00004", "type": "dynasty", "layer": "historical_event", "realm": "history",
            "year": 1647, "date_text": "1647", "date_edtf": "1647",
            "extent": "Landestheilung und Gründung der Herrschaft Saalburg",
            "place_id": "saalburg", "place_text": "Saalburg", "landestheil": "Schleiz", "precision": "exact_place",
            "part": "t2", "unit": "t2-2_saalburg", "page": "662",
            "quote": "Von 1647 bis 1666 war Saalburg Residenz einer eigenen reußischen Linie.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/662.html",
        },
        {
            "id": "ev_00005", "type": "fire", "layer": "historical_event", "realm": "history",
            "year": 1780, "date_text": "18. September 1780", "date_edtf": "1780-09-18",
            "extent": "Großer Stadtbrand in Gera",
            "place_id": "gera", "place_text": "Gera", "landestheil": "Gera", "precision": "exact_place",
            "part": "t2", "unit": "t2-1_gera_stadt", "page": "433",
            "quote": "Der furchtbare Stadtbrand vom 18. September 1780 legte fast die ganze Stadt Gera in Schutt und Asche.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/433.html",
        },
        {
            "id": "ev_00006", "type": "war_battle", "layer": "historical_event", "realm": "history",
            "year": 1806, "date_text": "9. October 1806", "date_edtf": "1806-10-09",
            "extent": "Gefecht bei Schleiz zu Beginn des Feldzugs 1806",
            "place_id": "schleiz", "place_text": "Schleiz", "landestheil": "Schleiz", "precision": "exact_place",
            "part": "t1", "unit": "t1-5-3_geschichte", "page": "388",
            "quote": "Am 9. October 1806 kam es bei Schleiz zum ersten blutigen Gefechte zwischen Preußen und Franzosen.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/388.html",
        },
        {
            "id": "ev_00007", "type": "fire", "layer": "historical_event", "realm": "history",
            "year": 1837, "date_text": "3. Juli 1837", "date_edtf": "1837-07-03",
            "extent": "Großer Brand in Schleiz",
            "place_id": "schleiz", "place_text": "Schleiz", "landestheil": "Schleiz", "precision": "exact_place",
            "part": "t2", "unit": "t2-2_schleiz", "page": "584",
            "quote": "Am 3. Juli 1837 zerstörte eine verheerende Feuersbrunst einen großen Theil der Stadt Schleiz.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/584.html",
        },
        {
            "id": "ev_00008", "type": "political", "layer": "historical_event", "realm": "history",
            "year": 1848, "date_text": "1. October 1848", "date_edtf": "1848-10-01",
            "extent": "Vereinigung der Landestheile unter Fürst Heinrich LXII. zu Reuß j. L.",
            "place_id": "ebersdorf", "place_text": "Ebersdorf", "landestheil": "Lobenstein-Ebersdorf", "precision": "exact_place",
            "part": "t1", "unit": "t1-5-3_geschichte", "page": "396",
            "quote": "Durch die Abdankung Fürst Heinrichs LXXII. zu Ebersdorf am 1. October 1848 wurden alle Landestheile Reuß j. L. unter einer Regierung vereinigt.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/396.html",
        },
        {
            "id": "ev_00009", "type": "fire", "layer": "historical_event", "realm": "history",
            "year": 1862, "date_text": "24. August 1862", "date_edtf": "1862-08-24",
            "extent": "Großer Stadtbrand in Lobenstein",
            "place_id": "lobenstein", "place_text": "Lobenstein", "landestheil": "Lobenstein-Ebersdorf", "precision": "exact_place",
            "part": "t2", "unit": "t2-3_lobenstein", "page": "717",
            "quote": "Am 24. August 1862 wurde der größte Theil der inneren Stadt Lobenstein ein Raub der Flammen.",
            "quote_check": "exact_on_page", "edition_url": f"{EDITION_BASE_URL}/seite/717.html",
        },
    ]
    return records, events


def load_jsonl(path: pathlib.Path):
    rows = []
    if not path.exists():
        return rows
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_units_manifest():
    mpath = ROOT / "fons_project" / "units_manifest.json"
    if not mpath.exists():
        return {}, {}
    doc = json.loads(mpath.read_text(encoding="utf-8"))
    page_lookup = {}
    unit_meta = {}
    for u in doc.get("units", []):
        uid = u["id"]
        unit_meta[uid] = u
        for pg in u.get("pages", []):
            anchor = pg.get("anchor")
            if anchor:
                page_lookup[(uid, anchor)] = pg
            label = str(pg.get("label") or "")
            if label:
                page_lookup[(uid, label)] = pg
    return page_lookup, unit_meta


def compile_from_fons(gaz_doc, derived_dir: pathlib.Path):
    matcher = GazetteerMatcher(gaz_doc)
    page_lookup, unit_meta = load_units_manifest()
    raw_stmts = load_jsonl(derived_dir / "text_statements.jsonl")
    raw_events = load_jsonl(derived_dir / "text_events.jsonl")

    units_seen = set()
    rule_counts = Counter()
    prec_counts = Counter()
    records = []
    events = []

    def resolve_page_meta(unit, raw_page):
        rp = str(raw_page or "").strip()
        pg_info = page_lookup.get((unit, rp))
        if not pg_info and "-" in rp:
            pg_info = page_lookup.get((unit, rp.split("-", 1)[0].strip()))
        if pg_info:
            label = str(pg_info.get("label") or rp)
            url = pg_info.get("edition_url") or f"{EDITION_BASE_URL}/seite/{pg_info.get('slug') or label}.html"
            um = unit_meta.get(unit, {})
            part = um.get("part") or infer_part(unit, label)
            active = pg_info.get("active_places") or []
            return label, url, part, active
        return rp, (f"{EDITION_BASE_URL}/seite/{rp}.html" if rp else EDITION_BASE_URL), infer_part(unit, rp), []

    def clean_lt(val):
        v = (val or "").strip()
        if v in ("Gera", "Schleiz", "Lobenstein-Ebersdorf"):
            return v
        return ""

    for i, s in enumerate(raw_stmts, start=1):
        cat = (s.get("category") or s.get("layer") or "").strip()
        if cat not in LAYER_BY_ID:
            cat = "demography_settlement" if "settle" in cat or "demog" in cat else "state_jurisdiction"
        unit = str(s.get("unit") or s.get("unit_id") or "")
        if unit:
            units_seen.add(unit)
        raw_page = str(s.get("page") or s.get("page_label") or "")
        page, edition_url, part, active_places = resolve_page_meta(unit, raw_page)
        status = (s.get("status") or "unknown").strip()
        if status not in VALID_STATUSES:
            status = "unknown"

        p_text = (s.get("place_text") or s.get("place") or "").strip()
        p_canon = (s.get("place_canonical") or "").strip()
        lt_in = clean_lt(s.get("landestheil"))

        pid, lt, prec, rule = matcher.match(
            place_text=p_text,
            place_canonical=p_canon,
            landestheil=lt_in,
            page=page,
            unit=unit,
            layer=cat,
        )
        # If still unlocated on a Part II page with an unambiguous active_place in manifest, try that
        if pid is None and prec != "territory_wide" and len(active_places) == 1:
            ap_name = active_places[0] if isinstance(active_places[0], str) else (active_places[0].get("name") or active_places[0].get("id") or "")
            if ap_name:
                pid2, lt2, prec2, _ = matcher.match(place_text=ap_name, landestheil=lt_in, page=page, unit=unit, layer=cat)
                if pid2:
                    pid, lt, prec, rule = pid2, lt2, prec2, "manifest_active_place"

        rule_counts[rule] += 1
        prec_counts[prec] += 1

        species_raw = s.get("species") or []
        if isinstance(species_raw, str):
            species = [x.strip() for x in re.split(r"[;,]", species_raw) if x.strip()]
        elif isinstance(species_raw, list):
            species = [str(x).strip() for x in species_raw if str(x).strip()]
        else:
            species = []

        time_t = str(s.get("time_text") or s.get("date_text") or "").strip()
        time_edtf = str(s.get("time_edtf") or s.get("date_edtf") or "").strip()
        year = s.get("year")
        if year is None:
            year = parse_year(time_t, time_edtf)

        records.append({
            "id": str(s.get("id") or f"st_{i:05d}"),
            "kind": "statement",
            "layer": cat,
            "realm": LAYER_BY_ID[cat]["realm"],
            "subject": (s.get("subject") or "").strip(),
            "subject_en": (s.get("subject_en") or s.get("subject") or "").strip(),
            "attribute": (s.get("attribute") or "").strip(),
            "value": str(s.get("value") if s.get("value") is not None else "").strip(),
            "value_unit": (s.get("value_unit") or s.get("unit_of_measure") or "").strip(),
            "species": species,
            "status": status,
            "time_text": time_t,
            "year": year,
            "place_id": pid,
            "place_text": p_text or p_canon,
            "landestheil": lt,
            "precision": prec,
            "part": part,
            "unit": unit,
            "page": page,
            "quote": (s.get("quote") or "").strip(),
            "quote_check": (s.get("quote_check") or "unchecked").strip(),
            "confidence": (s.get("confidence") or "medium").strip(),
            "edition_url": edition_url,
        })

    for i, ev in enumerate(raw_events, start=1):
        unit = str(ev.get("unit") or ev.get("unit_id") or "")
        if unit:
            units_seen.add(unit)
        raw_page = str(ev.get("page") or ev.get("page_label") or "")
        page, edition_url, part, active_places = resolve_page_meta(unit, raw_page)
        p_text = (ev.get("place_text") or ev.get("place") or "").strip()
        p_canon = (ev.get("place_canonical") or "").strip()
        lt_in = clean_lt(ev.get("landestheil"))

        pid, lt, prec, rule = matcher.match(
            place_text=p_text,
            place_canonical=p_canon,
            landestheil=lt_in,
            page=page,
            unit=unit,
            layer="historical_event",
        )
        if pid is None and prec != "territory_wide" and len(active_places) == 1:
            ap_name = active_places[0] if isinstance(active_places[0], str) else (active_places[0].get("name") or active_places[0].get("id") or "")
            if ap_name:
                pid2, lt2, prec2, _ = matcher.match(place_text=ap_name, landestheil=lt_in, page=page, unit=unit, layer="historical_event")
                if pid2:
                    pid, lt, prec, rule = pid2, lt2, prec2, "manifest_active_place"

        rule_counts[f"ev:{rule}"] += 1
        prec_counts[f"ev:{prec}"] += 1

        date_t = str(ev.get("date_text") or ev.get("time_text") or "").strip()
        date_edtf = str(ev.get("date_edtf") or "").strip()
        year = ev.get("year")
        if year is None:
            year = parse_year(date_t, date_edtf)

        events.append({
            "id": str(ev.get("id") or f"ev_{i:05d}"),
            "type": (ev.get("type") or ev.get("event_type") or "event").strip(),
            "layer": "historical_event",
            "realm": "history",
            "year": year,
            "date_text": date_t,
            "date_edtf": date_edtf,
            "extent": (ev.get("extent") or ev.get("summary") or ev.get("description") or "").strip(),
            "place_id": pid,
            "place_text": p_text or p_canon,
            "landestheil": lt,
            "precision": prec,
            "part": part,
            "unit": unit,
            "page": page,
            "quote": (ev.get("quote") or "").strip(),
            "quote_check": (ev.get("quote_check") or "unchecked").strip(),
            "edition_url": edition_url,
        })

    audit = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "total_units": len(units_seen),
        "total_statements": len(records),
        "total_events": len(events),
        "precision_counts": dict(prec_counts),
        "geocode_rule_counts": dict(rule_counts),
        "quote_check_statements": dict(Counter(r["quote_check"] for r in records)),
        "quote_check_events": dict(Counter(e["quote_check"] for e in events)),
        "layer_counts": dict(Counter(r["layer"] for r in records) + Counter(e["layer"] for e in events)),
    }
    return records, events, len(units_seen), audit


def main():
    parser = argparse.ArgumentParser(description="Geocode fons output and compile Reuss 1870 GIS Atlas bundles.")
    parser.add_argument("--sample", action="store_true", help="Write data/gis_bundle_sample.json (and site/data/gis_bundle_sample.js) with realistic sample records.")
    parser.add_argument("--derived-dir", type=pathlib.Path, default=ROOT / "fons_project" / "runs" / "main" / "derived")
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    gaz_doc = json.loads((GEO_DIR / "master_gazetteer.json").read_text(encoding="utf-8"))

    if args.sample:
        records, events = make_sample_records_and_events()
        bundle = build_bundle(gaz_doc, records, events, total_units=42, is_sample=True)
        out_json = DATA_DIR / "gis_bundle_sample.json"
        out_json.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        # Also write site/data/gis_bundle.js temporarily only if not yet written, plus site/data/gis_bundle_sample.js
        out_js = SITE_DATA_DIR / "gis_bundle_sample.js"
        payload = "window.REUSS_GIS = " + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n"
        out_js.write_text(payload, encoding="utf-8")
        if not (DATA_DIR / "gis_bundle.json").exists():
            (SITE_DATA_DIR / "gis_bundle.js").write_text(payload, encoding="utf-8")
        write_per_layer_geojsons(bundle)
        print(
            f"[sample] Wrote {out_json} ({out_json.stat().st_size/1024:.1f} KB) & {out_js.name}: "
            f"{len(bundle['places'])} places, {len(records)} statements, {len(events)} events across all 18 layers."
        )
        return

    records, events, total_units, audit = compile_from_fons(gaz_doc, args.derived_dir)
    bundle = build_bundle(gaz_doc, records, events, total_units=total_units, is_sample=False)

    out_json = DATA_DIR / "gis_bundle.json"
    compact = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    out_json.write_text(compact, encoding="utf-8")

    out_js = SITE_DATA_DIR / "gis_bundle.js"
    out_js.write_text("window.REUSS_GIS = " + compact + ";\n", encoding="utf-8")

    write_per_layer_geojsons(bundle)

    audit["bundle_json_kb"] = round(out_json.stat().st_size / 1024, 1)
    audit["bundle_js_kb"] = round(out_js.stat().st_size / 1024, 1)
    audit["geocoded_statements"] = bundle["meta"]["geocoded_statements"]
    audit["geocoded_events"] = bundle["meta"]["geocoded_events"]
    audit["exact_quote_rate"] = bundle["meta"]["exact_quote_rate"]
    (DATA_DIR / "audit_summary.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"[full] Compiled {out_json.name} ({audit['bundle_json_kb']} KB), {out_js.name} ({audit['bundle_js_kb']} KB), "
        f"18 GeoJSON layers, audit_summary.json | "
        f"stmts={len(records)} (geo={bundle['meta']['geocoded_statements']}), "
        f"events={len(events)} (geo={bundle['meta']['geocoded_events']}), "
        f"quote_ok={bundle['meta']['exact_quote_rate']*100:.1f}%"
    )


if __name__ == "__main__":
    main()
