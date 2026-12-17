import os
os.environ["MPLBACKEND"] = "Agg"

import json
import math
import pathlib
import re
from collections import defaultdict

import contourpy
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import Delaunay, cKDTree

ROOT = pathlib.Path(r"C:\Users\totom\Projects\reuss-gis-atlas")
EDITION = pathlib.Path(r"C:\Users\totom\Projects\reuss-edition\data")
GEO_DIR = ROOT / "geo"
GEO_DIR.mkdir(parents=True, exist_ok=True)

EDITION_BASE_URL = "https://maelkolb.github.io/Thuringia-digital-edition"
PREUSS_FUSS_M = 0.3766242
BBOX = (50.30, 11.38, 51.04, 12.24)  # min_lat, min_lon, max_lat, max_lon

# Verified OSM Nominatim / Wikidata coordinate resolutions and fixes for upstream coords.json
VERIFIED_COORD_OVERRIDES = {
    "naundorf": {
        "lat": 50.91394,
        "lon": 12.19120,
        "source": "OSM Nominatim (node/2178404930; Nauendorf bei Großenstein)",
    },
    "reichenbach": {
        "lat": 50.94619,
        "lon": 12.08474,
        "source": "OSM Nominatim (node/283051000; Gera-Reichenbach)",
    },
    "cuba": {
        "lat": 50.88620,
        "lon": 12.06940,
        "wikidata": "Q1142864",
        "source": "Wikidata Q1142864 / OSM Nominatim (Gera-Cuba)",
    },
    "roschitz": {
        "lat": 50.90780,
        "lon": 12.08321,
        "source": "OSM Nominatim (Gera-Roschütz)",
    },
    "pforten": {
        "lat": 50.85826,
        "lon": 12.09036,
        "source": "OSM Nominatim (Gera-Pforten)",
    },
    "duerrenberg": {
        "lat": 50.91713,
        "lon": 12.01090,
        "source": "OSM Nominatim (Dürrenberg, Hartmannsdorf/Bad Köstritz)",
    },
    "koestritzer-bahnhof": {
        "lat": 50.93168,
        "lon": 12.02891,
        "source": "OSM Nominatim (Bahnhof Bad Köstritz)",
    },
    "heinrichshall": {
        "lat": 50.92967,
        "lon": 12.03857,
        "source": "OSM Nominatim (Heinrichshall, Bad Köstritz)",
    },
    "chemische-fabrik": {
        "lat": 50.92866,
        "lon": 12.03894,
        "source": "OSM Nominatim (Chemiewerk Heinrichshall, Bad Köstritz)",
    },
    "goldener-kranich": {
        "lat": 50.93378,
        "lon": 12.08830,
        "source": "OSM Nominatim (node/7061724425; Am Trotz bei Reichenbach/Gera)",
    },
    "culm": {
        "lat": 50.92162,
        "lon": 12.15606,
        "source": "OSM Nominatim (Culm, Brahmenau)",
    },
    "kleinfalke": {
        "lat": 50.81260,
        "lon": 12.13210,
        "wikidata": "Q1311543",
        "source": "Wikidata Q1311543 / OSM Nominatim (Gera-Kleinfalke)",
    },
    "wuestfalke": {
        "lat": 50.81200,
        "lon": 12.13070,
        "wikidata": "Q2597157",
        "source": "Wikidata Q2597157 (Gera-Wüstfalke)",
    },
    "schloss-reichenfels": {
        "lat": 50.70719,
        "lon": 12.03888,
        "source": "OSM Nominatim (Burgruine Reichenfels, Hohenleuben)",
    },
    "neuaergerniss": {
        "lat": 50.65876,
        "lon": 12.05577,
        "source": "OSM Nominatim (Neuärgerniß, Langenwetzendorf)",
    },
    "niederboehmsdorf": {
        "lat": 50.66427,
        "lon": 12.02398,
        "source": "OSM Nominatim (Niederböhmersdorf, Zeulenroda-Triebes)",
    },
    "roedel": {
        "lat": 50.96185,
        "lon": 12.12256,
        "source": "OSM Nominatim (Naturschutzgebiet Rödel, Gera)",
    },
    "triemsdorf": {
        "lat": 50.62175,
        "lon": 11.82984,
        "source": "OSM Nominatim (Triemsdorf, Oettersdorf)",
    },
}

# Upstream GeoNames false positives on unlocated Wüstungen (strip to district_level rather than show wrong village)
INVALID_UPSTREAM_COORDS = {"etzdorf", "hohendorf", "dittersdorf-tanna"}


def norm_key(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


def norm_ascii(s: str) -> str:
    t = norm_key(s)
    for a, b in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]:
        t = t.replace(a, b)
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def dp_simplify(pts, tol):
    if len(pts) <= 2:
        return pts
    arr = np.asarray(pts, dtype=float)
    keep = np.zeros(len(arr), dtype=bool)
    keep[0] = True
    keep[-1] = True
    stack = [(0, len(arr) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a <= 1:
            continue
        p0, p1 = arr[a], arr[b]
        seg = p1 - p0
        seg_len2 = float(seg[0] * seg[0] + seg[1] * seg[1])
        sub = arr[a + 1 : b]
        if seg_len2 < 1e-18:
            d2 = np.sum((sub - p0) ** 2, axis=1)
        else:
            t = np.clip(np.sum((sub - p0) * seg, axis=1) / seg_len2, 0.0, 1.0)
            proj = p0 + np.outer(t, seg)
            d2 = np.sum((sub - proj) ** 2, axis=1)
        idx = int(np.argmax(d2))
        if math.sqrt(float(d2[idx])) > tol:
            split = a + 1 + idx
            keep[split] = True
            stack.append((a, split))
            stack.append((split, b))
    return arr[keep].tolist()


def simplify_ring(ring, tol, min_pts=4, round_dec=4):
    if len(ring) < 4:
        return None
    closed = ring[0][0] == ring[-1][0] and ring[0][1] == ring[-1][1]
    pts = ring[:-1] if closed else list(ring)
    if len(pts) < 3:
        return None
    # Split ring at farthest vertex from index 0 so DP preserves closed loop nicely
    arr = np.asarray(pts, dtype=float)
    d2 = np.sum((arr - arr[0]) ** 2, axis=1)
    mid = int(np.argmax(d2))
    if mid == 0:
        return None
    part1 = dp_simplify(pts[: mid + 1], tol)
    part2 = dp_simplify(pts[mid:] + [pts[0]], tol)
    merged = part1[:-1] + part2
    out = [[round(float(x), round_dec), round(float(y), round_dec)] for x, y in merged]
    # Remove consecutive duplicates
    dedup = [out[0]]
    for p in out[1:]:
        if p != dedup[-1]:
            dedup.append(p)
    if dedup[0] != dedup[-1]:
        dedup.append(dedup[0])
    if len(dedup) < min_pts:
        return None
    return dedup


def ring_area(ring):
    if len(ring) < 4:
        return 0.0
    xs = np.array([p[0] for p in ring], dtype=float)
    ys = np.array([p[1] for p in ring], dtype=float)
    return 0.5 * float(np.sum(xs[:-1] * ys[1:] - xs[1:] * ys[:-1]))


def dem_interpolator(dem_doc):
    lats = np.asarray(dem_doc["lats"], dtype=float)
    lons = np.asarray(dem_doc["lons"], dtype=float)
    grid = np.asarray(dem_doc["elev_m"], dtype=float)

    def sample(lat, lon):
        if lat < lats[0] or lat > lats[-1] or lon < lons[0] or lon > lons[-1]:
            return None
        i = int(np.searchsorted(lats, lat)) - 1
        j = int(np.searchsorted(lons, lon)) - 1
        i = max(0, min(len(lats) - 2, i))
        j = max(0, min(len(lons) - 2, j))
        fy = (lat - lats[i]) / (lats[i + 1] - lats[i])
        fx = (lon - lons[j]) / (lons[j + 1] - lons[j])
        v00 = grid[i, j]
        v01 = grid[i, j + 1]
        v10 = grid[i + 1, j]
        v11 = grid[i + 1, j + 1]
        val = (1 - fy) * ((1 - fx) * v00 + fx * v01) + fy * ((1 - fx) * v10 + fx * v11)
        return int(round(float(val)))

    return sample


def build_master_gazetteer(dem_sample):
    coords_raw = json.loads((EDITION / "gazetteer/coords.json").read_text(encoding="utf-8"))["coords"]
    kinds_en = json.loads((EDITION / "entities/kinds_en.json").read_text(encoding="utf-8"))
    registry = json.loads((EDITION / "entities/registry.json").read_text(encoding="utf-8"))["entities"]
    wd_by_gn = json.loads((EDITION / "entities/wikidata_by_geonames.json").read_text(encoding="utf-8"))

    # Index registry by geonames and normalized label/forms
    reg_by_gn = {}
    reg_by_name = defaultdict(list)
    for ent in registry:
        if ent.get("class") not in ("place", "nature"):
            continue
        if ent.get("geonames"):
            reg_by_gn[int(ent["geonames"])] = ent
        names = [ent.get("label", "")]
        if ent.get("modern"):
            names.append(ent["modern"])
        names.extend(ent.get("forms", {}).keys())
        for nm in names:
            k = norm_key(nm)
            if k:
                reg_by_name[k].append(ent)

    entries = []
    for g in ["G1.json", "G2.json", "G3.json", "G4.json", "G5.json", "G6.json"]:
        entries.extend(json.loads((EDITION / "gazetteer" / g).read_text(encoding="utf-8"))["entries"])

    places = []
    used_reg_ids = set()
    gaz_ids = set()

    for e in entries:
        pid = e["id"]
        gaz_ids.add(pid)
        lt = e.get("landestheil") or ""
        kind = e.get("type") or "Ort"
        kind_en = kinds_en.get(kind, kind)
        is_district_entry = (kind == "Landestheil") or pid.startswith("pflege-")
        wuestung = bool(e.get("wuestung", False))
        page = str((e.get("start") or {}).get("page") or "")

        lat = lon = None
        coord_precision = "district_level"
        coord_source = "district_overview" if is_district_entry else "unlocated_wuestung"
        geonames = None
        wikidata = None

        if pid in VERIFIED_COORD_OVERRIDES:
            ov = VERIFIED_COORD_OVERRIDES[pid]
            lat, lon = ov["lat"], ov["lon"]
            coord_precision = "exact_place"
            coord_source = ov["source"]
            wikidata = ov.get("wikidata")
        elif pid in coords_raw and pid not in INVALID_UPSTREAM_COORDS:
            c = coords_raw[pid]
            lat = round(float(c["lat"]), 5)
            lon = round(float(c["lon"]), 5)
            coord_precision = "exact_place"
            coord_source = f"reuss-edition/coords.json ({c.get('source', 'verified')})"
            geonames = c.get("geonames")
            if geonames and str(geonames) in wd_by_gn:
                wd_info = wd_by_gn[str(geonames)]
                if isinstance(wd_info, dict) and wd_info.get("id"):
                    wikidata = wd_info["id"]

        # Link matching registry entity to harvest spelling aliases & wikidata
        matched_reg = None
        if geonames and int(geonames) in reg_by_gn:
            matched_reg = reg_by_gn[int(geonames)]
        else:
            cands = reg_by_name.get(norm_key(e["name"]), [])
            for c_ent in cands:
                if c_ent.get("class") == "place" and c_ent.get("in_principality"):
                    matched_reg = c_ent
                    break
        if matched_reg:
            used_reg_ids.add(matched_reg["id"])
            if not wikidata and matched_reg.get("wikidata"):
                wikidata = matched_reg["wikidata"]
            if not geonames and matched_reg.get("geonames") and pid not in INVALID_UPSTREAM_COORDS and pid not in VERIFIED_COORD_OVERRIDES:
                geonames = matched_reg["geonames"]

        # Elevation: Brückner absolute Fuß (1 preuß. Decimalfuß = 0.3766242 m) or Terrarium DEM
        elev_fuss = None
        elev_m = None
        elev_source = None
        el = e.get("elevation")
        if isinstance(el, dict) and el.get("unit") == "Fuß" and el.get("value") is not None:
            elev_fuss = int(round(float(el["value"])))
            elev_m = int(round(elev_fuss * PREUSS_FUSS_M))
            elev_source = "brueckner_1870"
        elif lat is not None and lon is not None:
            elev_m = dem_sample(lat, lon)
            if elev_m is not None:
                elev_source = "terrarium_dem"

        # Gather all spelling aliases
        alias_set = set()
        alias_set.add(e["name"])
        if e.get("dialect_form"):
            alias_set.add(str(e["dialect_form"]).strip())
        for hf in e.get("historic_forms") or []:
            if isinstance(hf, dict) and hf.get("form"):
                alias_set.add(str(hf["form"]).strip())
            elif isinstance(hf, str):
                alias_set.add(hf.strip())
        subplace_names = []
        for sp in e.get("subplaces") or []:
            if isinstance(sp, dict) and sp.get("name"):
                subplace_names.append(str(sp["name"]).strip())
        if matched_reg:
            alias_set.add(matched_reg.get("label", ""))
            if matched_reg.get("modern"):
                alias_set.add(matched_reg["modern"])
            for f in (matched_reg.get("forms") or {}).keys():
                alias_set.add(f)

        aliases = sorted(a for a in alias_set if a and len(a) >= 2)

        places.append({
            "id": pid,
            "source_group": "part2_gazetteer",
            "in_principality": True,
            "name": e["name"],
            "landestheil": lt,
            "kind": kind,
            "kind_en": kind_en,
            "wuestung": wuestung,
            "is_district_overview": is_district_entry,
            "lat": lat,
            "lon": lon,
            "coord_precision": coord_precision,
            "coord_source": coord_source,
            "geonames": geonames,
            "wikidata": wikidata,
            "inhabitants_1867": e.get("inhabitants"),
            "houses_1867": e.get("houses"),
            "elevation_fuss": elev_fuss,
            "elevation_m": elev_m,
            "elevation_source": elev_source,
            "first_mention_year": e.get("first_mention_year"),
            "gazetteer_page": page,
            "edition_url": f"{EDITION_BASE_URL}/seite/{page}.html" if page else None,
            "aliases": aliases,
            "subplaces": subplace_names,
        })

    # Nearest-landestheil classifier for verified registry nature & place entities
    lt_pts = []
    lt_names = []
    for p in places:
        if p["lat"] is not None and p["landestheil"]:
            lt_pts.append([p["lat"], p["lon"] * math.cos(math.radians(50.65))])
            lt_names.append(p["landestheil"])
    lt_tree = cKDTree(np.asarray(lt_pts))

    def infer_landestheil(lat, lon):
        dist, idx = lt_tree.query([lat, lon * math.cos(math.radians(50.65))])
        if dist < 0.12:
            return lt_names[int(idx)]
        return ""

    # Add verified nature features (mountains, rivers, brooks, valleys, rocks, ponds) and extra places from registry.json
    extra_nature = 0
    extra_places = 0
    for ent in registry:
        if ent["id"] in used_reg_ids:
            continue
        cls = ent.get("class")
        if cls not in ("place", "nature"):
            continue
        c = ent.get("coords")
        if not c or len(c) != 2:
            continue
        lat, lon = round(float(c[0]), 5), round(float(c[1]), 5)
        # Keep features within broader Reuss / Thuringia-Vogtland frame
        if not (50.15 <= lat <= 51.25 and 11.15 <= lon <= 12.50):
            continue
        in_p = bool(ent.get("in_principality", False))
        # Include all verified nature features and all in_principality places + regional places inside Reuss bbox
        if cls == "place" and not in_p and not (BBOX[0] <= lat <= BBOX[2] and BBOX[1] <= lon <= BBOX[3]):
            continue

        raw_slug = ent["id"].split(":", 1)[1]
        pid = f"{'nat' if cls == 'nature' else 'reg'}-{raw_slug}"
        if pid in gaz_ids:
            pid = f"{pid}-2"
        gaz_ids.add(pid)

        kind = ent.get("kind") or ("Naturmerkmal" if cls == "nature" else "Ort")
        kind_en = ent.get("kind_en") or kinds_en.get(kind, kind)
        is_water = kind in ("Fluss", "Bach", "Teich", "Teichgebiet", "Gewässer", "Quelle", "Flussgebiet")
        precision = "water_feature" if is_water else "exact_place"
        pages = ent.get("pages") or []
        page = str(ent.get("register_page") or (pages[0] if pages else ""))
        elev_m = dem_sample(lat, lon)

        alias_set = {ent.get("label", "")}
        if ent.get("modern"):
            alias_set.add(ent["modern"])
        for f in (ent.get("forms") or {}).keys():
            alias_set.add(f)
        aliases = sorted(a for a in alias_set if a and len(a) >= 2)

        places.append({
            "id": pid,
            "source_group": "registry_nature" if cls == "nature" else "registry_place",
            "in_principality": in_p,
            "name": ent.get("label") or raw_slug,
            "landestheil": infer_landestheil(lat, lon) if in_p else "",
            "kind": kind,
            "kind_en": kind_en,
            "wuestung": (kind == "Wüstung"),
            "is_district_overview": False,
            "lat": lat,
            "lon": lon,
            "coord_precision": precision,
            "coord_source": "reuss-edition/registry.json",
            "geonames": ent.get("geonames"),
            "wikidata": ent.get("wikidata"),
            "inhabitants_1867": None,
            "houses_1867": None,
            "elevation_fuss": None,
            "elevation_m": elev_m,
            "elevation_source": "terrarium_dem" if elev_m is not None else None,
            "first_mention_year": None,
            "gazetteer_page": page,
            "edition_url": f"{EDITION_BASE_URL}/seite/{page}.html" if page else None,
            "aliases": aliases,
            "subplaces": [],
        })
        if cls == "nature":
            extra_nature += 1
        else:
            extra_places += 1

    # Add verified OSM river & pond-cluster water_feature anchors (for hydrology/fauna statements naming Reuss rivers/ponds)
    osm_water_anchors = [
        ("water-saale", "Saale", "Lobenstein-Ebersdorf", "Fluss", "River", 50.4785, 11.7205, ["Saale", "obere Saale", "Saalethal", "Saalthal"]),
        ("water-weisse-elster", "Weiße Elster", "Gera", "Fluss", "River", 50.8920, 12.0695, ["Weiße Elster", "weisse Elster", "weiße Elster", "Elster", "Weiße Elster im Unterlande"]),
        ("water-wisenta", "Wisenta", "Schleiz", "Fluss", "River", 50.5780, 11.8150, ["Wisenta", "Wiesenta"]),
        ("water-sormitz", "Sormitz", "Lobenstein-Ebersdorf", "Fluss", "River", 50.4680, 11.5450, ["Sormitz", "Sormitzthal"]),
        ("water-wettera", "Wettera", "Schleiz", "Bach", "Brook", 50.5150, 11.7750, ["Wettera", "Wetterabach"]),
        ("water-plothener-teiche", "Plothener Teiche", "Schleiz", "Teichgebiet", "Pond area", 50.6380, 11.7720, ["Plothener Teiche", "plothener Teichrevier", "Plothener Teichgebiet", "Plothener Teichplatte"]),
    ]
    for wid, wname, wlt, wkind, wkind_en, wlat, wlon, wali in osm_water_anchors:
        if wid in gaz_ids:
            continue
        gaz_ids.add(wid)
        places.append({
            "id": wid,
            "source_group": "registry_nature",
            "in_principality": True,
            "name": wname,
            "landestheil": wlt,
            "kind": wkind,
            "kind_en": wkind_en,
            "wuestung": False,
            "is_district_overview": False,
            "lat": wlat,
            "lon": wlon,
            "coord_precision": "water_feature",
            "coord_source": "OSM Overpass (geo/rivers.geojson & geo/ponds.geojson centerline)",
            "geonames": None,
            "wikidata": None,
            "inhabitants_1867": None,
            "houses_1867": None,
            "elevation_fuss": None,
            "elevation_m": dem_sample(wlat, wlon),
            "elevation_source": "terrarium_dem",
            "first_mention_year": None,
            "gazetteer_page": "41",
            "edition_url": f"{EDITION_BASE_URL}/seite/41.html",
            "aliases": wali,
            "subplaces": [],
        })
        extra_nature += 1

    # Build normalized alias index with priority: part2_gazetteer > registry_nature > registry_place
    prio = {"part2_gazetteer": 0, "registry_nature": 1, "registry_place": 2}
    alias_index = defaultdict(list)
    subplace_index = defaultdict(list)
    sorted_places = sorted(places, key=lambda p: (prio[p["source_group"]], 0 if p["lat"] is not None else 1, p["id"]))
    for p in sorted_places:
        for a in p["aliases"]:
            for k in (norm_key(a), norm_ascii(a)):
                if k and p["id"] not in alias_index[k]:
                    alias_index[k].append(p["id"])
        for sp in p["subplaces"]:
            for k in (norm_key(sp), norm_ascii(sp)):
                if k and p["id"] not in subplace_index[k]:
                    subplace_index[k].append(p["id"])

    # Compute exact district stats from Part II entries
    districts = {}
    dist_meta = {
        "Gera": {
            "de": "Landestheil Gera (Unterland)",
            "en": "District of Gera (Lowland)",
            "overview_id": "landestheil-gera",
        },
        "Schleiz": {
            "de": "Landestheil Schleiz (Wisentaland)",
            "en": "District of Schleiz (Wisenta Land)",
            "overview_id": "landestheil-schleiz",
        },
        "Lobenstein-Ebersdorf": {
            "de": "Landestheil Lobenstein-Ebersdorf (Oberland)",
            "en": "District of Lobenstein-Ebersdorf (Upland)",
            "overview_id": "landestheil-lobenstein-ebersdorf",
        },
    }
    by_id = {p["id"]: p for p in places}
    for lt, dm in dist_meta.items():
        ov = by_id[dm["overview_id"]]
        lt_places = [p for p in places if p["source_group"] == "part2_gazetteer" and p["landestheil"] == lt and not p["is_district_overview"]]
        elevs = [p["elevation_m"] for p in lt_places if p["elevation_m"] is not None]
        sum_houses = sum(p["houses_1867"] for p in lt_places if p["houses_1867"])
        sum_inh = sum(p["inhabitants_1867"] for p in lt_places if p["inhabitants_1867"])
        districts[lt] = {
            "de": dm["de"],
            "en": dm["en"],
            "mean_elev_m": ov["elevation_m"] or (int(round(sum(elevs) / len(elevs))) if elevs else 0),
            "inhabitants_1867": ov["inhabitants_1867"] or sum_inh,
            "houses_1867": ov["houses_1867"] or sum_houses,
            "place_count": len(lt_places),
            "geocoded_place_count": sum(1 for p in lt_places if p["lat"] is not None),
            "wuestung_count": sum(1 for p in lt_places if p["wuestung"]),
        }

    p2 = [p for p in places if p["source_group"] == "part2_gazetteer"]
    p2_loc = [p for p in p2 if p["lat"] is not None]
    p2_living = [p for p in p2 if not p["wuestung"] and not p["is_district_overview"]]
    p2_living_loc = [p for p in p2_living if p["lat"] is not None]

    gaz_doc = {
        "meta": {
            "part2_total": len(p2),
            "part2_geocoded": len(p2_loc),
            "part2_living_total": len(p2_living),
            "part2_living_geocoded": len(p2_living_loc),
            "registry_nature_added": extra_nature,
            "registry_place_added": extra_places,
            "total_entries": len(places),
            "preuss_fuss_to_m": PREUSS_FUSS_M,
        },
        "districts": districts,
        "places": places,
        "alias_index": dict(alias_index),
        "subplace_index": dict(subplace_index),
    }
    out = GEO_DIR / "master_gazetteer.json"
    out.write_text(json.dumps(gaz_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[gazetteer] {len(p2)} Part II ({len(p2_loc)} geocoded, {len(p2_living_loc)}/{len(p2_living)} living), "
        f"+{extra_nature} nature, +{extra_places} registry places -> {out.stat().st_size/1024:.1f} KB"
    )
    return gaz_doc


def extract_filled_polygons(lons, lats, field, lo, hi, simplify_tol=0.0022, min_area=1.5e-5, round_dec=4):
    cg = contourpy.contour_generator(x=lons, y=lats, z=field, fill_type=contourpy.FillType.OuterOffset)
    filled = cg.filled(lo, hi)
    polys = []
    for verts, offsets in zip(filled[0], filled[1]):
        if len(offsets) < 2:
            continue
        rings = []
        for k in range(len(offsets) - 1):
            seg = verts[offsets[k] : offsets[k + 1]]
            sring = simplify_ring(seg.tolist(), simplify_tol, min_pts=4, round_dec=round_dec)
            if sring is None:
                continue
            area = abs(ring_area(sring))
            if k == 0 and area < min_area:
                rings = []
                break
            if k > 0 and area < min_area * 0.5:
                continue
            rings.append(sring)
        if rings:
            polys.append(rings)
    return polys


def build_territories(gaz_doc):
    # Fine grid over Reuss region in metric km space (cos(50.65°))
    cos_lat = math.cos(math.radians(50.65))
    lats = np.linspace(50.34, 51.02, 260)
    lons = np.linspace(11.42, 12.24, 280)
    LON, LAT = np.meshgrid(lons, lats)
    GX = LON * 111.0 * cos_lat
    GY = LAT * 111.0
    grid_xy = np.column_stack([GX.ravel(), GY.ravel()])

    lt_specs = [
        ("Gera", "Landestheil Gera (Unterland)", "District of Gera (Lowland)", "#9e4234", 50.895, 12.055),
        ("Schleiz", "Landestheil Schleiz (Wisentaland)", "District of Schleiz (Wisenta Land)", "#4a6b53", 50.565, 11.825),
        ("Lobenstein-Ebersdorf", "Landestheil Lobenstein-Ebersdorf (Oberland)", "District of Lobenstein-Ebersdorf (Upland)", "#7c5e3a", 50.455, 11.635),
    ]

    # Collect verified settlement points per Landestheil
    lt_points_km = {}
    lt_trees = {}
    lt_inside_mask = {}
    all_pts_km = []
    all_pts_lt = []

    for lt, _, _, _, _, _ in lt_specs:
        pts = [
            (p["lon"] * 111.0 * cos_lat, p["lat"] * 111.0)
            for p in gaz_doc["places"]
            if p["source_group"] == "part2_gazetteer" and p["landestheil"] == lt and p["lat"] is not None
        ]
        arr = np.asarray(pts, dtype=float)
        lt_points_km[lt] = arr
        lt_trees[lt] = cKDTree(arr)
        for pt in arr:
            all_pts_km.append(pt)
            all_pts_lt.append(lt)

        # Alpha-shape mask (Delaunay triangles with max edge <= 6.8 km) OR 2.1 km buffer around settlements
        tri = Delaunay(arr)
        valid_simplices = set()
        for s_idx, simp in enumerate(tri.simplices):
            a, b, c = arr[simp[0]], arr[simp[1]], arr[simp[2]]
            e1 = float(np.hypot(*(a - b)))
            e2 = float(np.hypot(*(b - c)))
            e3 = float(np.hypot(*(c - a)))
            if max(e1, e2, e3) <= 6.8:
                valid_simplices.add(s_idx)

        found_simp = tri.find_simplex(grid_xy)
        in_alpha = np.isin(found_simp, list(valid_simplices))
        dists, _ = lt_trees[lt].query(grid_xy)
        in_buf = dists <= 2.15
        lt_inside_mask[lt] = (in_alpha | in_buf).reshape(LAT.shape)

    # Voronoi ownership across all Reuss settlements so Schleiz & Lobenstein-Ebersdorf share a crisp border
    all_tree = cKDTree(np.asarray(all_pts_km))
    _, nearest_idx = all_tree.query(grid_xy)
    nearest_lt = np.asarray([all_pts_lt[i] for i in nearest_idx]).reshape(LAT.shape)

    features = []
    for lt, de_name, en_name, color, l_lat, l_lon in lt_specs:
        owned = lt_inside_mask[lt] & (nearest_lt == lt)
        smooth = gaussian_filter(owned.astype(float), sigma=1.1)
        polys = extract_filled_polygons(lons, lats, smooth, 0.48, 2.0, simplify_tol=0.0014, min_area=8.0e-5, round_dec=4)
        dinfo = gaz_doc["districts"][lt]
        features.append({
            "type": "Feature",
            "properties": {
                "id": lt.lower().replace("-", "_"),
                "landestheil": lt,
                "name_de": de_name,
                "name_en": en_name,
                "color": color,
                "label_lat": l_lat,
                "label_lon": l_lon,
                "mean_elev_m": dinfo["mean_elev_m"],
                "inhabitants_1867": dinfo["inhabitants_1867"],
            },
            "geometry": {
                "type": "MultiPolygon",
                "coordinates": polys,
            },
        })

    fc = {"type": "FeatureCollection", "features": features}
    out = GEO_DIR / "territories.geojson"
    out.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[territories] {len(features)} Landestheile ({[len(f['geometry']['coordinates']) for f in features]} parts) -> {out.stat().st_size/1024:.1f} KB")
    return fc


def build_relief(dem_doc):
    lats = np.asarray(dem_doc["lats"], dtype=float)
    lons = np.asarray(dem_doc["lons"], dtype=float)
    grid = np.asarray(dem_doc["elev_m"], dtype=float)
    smooth = gaussian_filter(grid, sigma=1.0)

    bands = [
        ("200-300", 200.0, 300.0, "200–300 m"),
        ("300-400", 300.0, 400.0, "300–400 m"),
        ("400-500", 400.0, 500.0, "400–500 m"),
        ("500-600", 500.0, 600.0, "500–600 m"),
        ("600-700", 600.0, 700.0, "600–700 m"),
        ("700+", 700.0, 1200.0, "700+ m"),
    ]
    features = []
    for bid, lo, hi, label in bands:
        polys = extract_filled_polygons(lons, lats, smooth, lo, hi, simplify_tol=0.0018, min_area=3.0e-5, round_dec=4)
        features.append({
            "type": "Feature",
            "properties": {
                "band": bid,
                "min_m": int(lo),
                "max_m": int(hi) if hi < 1000 else None,
                "label": label,
            },
            "geometry": {
                "type": "MultiPolygon",
                "coordinates": polys,
            },
        })

    fc = {"type": "FeatureCollection", "features": features}
    out = GEO_DIR / "relief.geojson"
    out.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[relief] {len(features)} hypsometric bands -> {out.stat().st_size/1024:.1f} KB")
    return fc


def chain_ways(ways, snap_dec=5):
    """Chain contiguous OSM way coordinate lists into longer LineStrings."""
    segs = [w for w in ways if len(w) >= 2]
    if not segs:
        return []
    used = [False] * len(segs)

    def key(pt):
        return (round(pt[0], snap_dec), round(pt[1], snap_dec))

    endpoints = defaultdict(list)
    for i, s in enumerate(segs):
        endpoints[key(s[0])].append((i, 0))
        endpoints[key(s[-1])].append((i, 1))

    chains = []
    for i in range(len(segs)):
        if used[i]:
            continue
        used[i] = True
        chain = list(segs[i])
        # Extend forward
        while True:
            k = key(chain[-1])
            nxt = None
            for j, end_idx in endpoints[k]:
                if not used[j]:
                    nxt = (j, end_idx)
                    break
            if nxt is None:
                break
            j, end_idx = nxt
            used[j] = True
            s = segs[j] if end_idx == 0 else list(reversed(segs[j]))
            chain.extend(s[1:])
        # Extend backward
        while True:
            k = key(chain[0])
            nxt = None
            for j, end_idx in endpoints[k]:
                if not used[j]:
                    nxt = (j, end_idx)
                    break
            if nxt is None:
                break
            j, end_idx = nxt
            used[j] = True
            s = list(reversed(segs[j])) if end_idx == 0 else segs[j]
            chain = s[:-1] + chain
        chains.append(chain)
    return chains


def clip_line_to_bbox(line, bbox):
    min_lat, min_lon, max_lat, max_lon = bbox
    pieces = []
    cur = []
    for lon, lat in line:
        inside = (min_lat <= lat <= max_lat) and (min_lon <= lon <= max_lon)
        if inside:
            cur.append([lon, lat])
        else:
            if len(cur) >= 2:
                pieces.append(cur)
            cur = []
    if len(cur) >= 2:
        pieces.append(cur)
    return pieces


def build_rivers():
    osm1 = json.loads((EDITION / "analyses/_shared/rivers_osm.json").read_text(encoding="utf-8"))["elements"]
    osm2 = json.loads((GEO_DIR / "_osm_rivers_extra.json").read_text(encoding="utf-8"))["elements"]

    river_rank = {
        "Saale": 1,
        "Weiße Elster": 1,
        "Wisenta": 2,
        "Weida": 2,
        "Orla": 2,
        "Selbitz": 2,
        "Sormitz": 2,
        "Loquitz": 2,
        "Auma": 3,
        "Wettera": 3,
        "Brahme": 3,
        "Erlbach": 3,
        "Triebes": 3,
    }

    by_name = defaultdict(list)
    seen_way_ids = set()
    for el in osm1 + osm2:
        wid = el.get("id")
        if wid in seen_way_ids:
            continue
        seen_way_ids.add(wid)
        name = (el.get("tags") or {}).get("name")
        if name not in river_rank:
            continue
        geom = el.get("geometry") or []
        if len(geom) < 2:
            continue
        by_name[name].append([[p["lon"], p["lat"]] for p in geom])

    features = []
    for name, ways in sorted(by_name.items(), key=lambda kv: (river_rank[kv[0]], kv[0])):
        chains = chain_ways(ways, snap_dec=4)
        lines = []
        for ch in chains:
            for piece in clip_line_to_bbox(ch, BBOX):
                simp = dp_simplify(piece, 0.0009)
                if len(simp) >= 2:
                    # Skip tiny stray tributaries (< 0.008 deg total length)
                    total_len = sum(math.hypot(simp[k+1][0]-simp[k][0], simp[k+1][1]-simp[k][1]) for k in range(len(simp)-1))
                    if total_len >= 0.006 or river_rank[name] == 1:
                        lines.append([[round(p[0], 4), round(p[1], 4)] for p in simp])
        if lines:
            features.append({
                "type": "Feature",
                "properties": {
                    "name": name,
                    "rank": river_rank[name],
                },
                "geometry": {
                    "type": "MultiLineString",
                    "coordinates": lines,
                },
            })

    fc = {"type": "FeatureCollection", "features": features}
    out = GEO_DIR / "rivers.geojson"
    out.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[rivers] {len(features)} rivers -> {out.stat().st_size/1024:.1f} KB")
    return fc


def build_ponds():
    raw = json.loads((GEO_DIR / "_osm_ponds.json").read_text(encoding="utf-8"))["elements"]
    features = []
    for el in raw:
        if el.get("type") != "way":
            continue
        geom = el.get("geometry") or []
        if len(geom) < 4:
            continue
        ring = [[p["lon"], p["lat"]] for p in geom]
        if ring[0] != ring[-1]:
            continue
        area = abs(ring_area(ring))
        if area < 1.2e-6:
            continue
        sring = simplify_ring(ring, 0.00025, min_pts=4, round_dec=4)
        if not sring:
            continue
        tags = el.get("tags") or {}
        features.append({
            "type": "Feature",
            "properties": {
                "name": tags.get("name") or "",
                "cluster": "Plothener Teiche",
                "area_ha": round(area * 111.0 * 70.5 * 100.0, 2),
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [sring],
            },
        })

    fc = {"type": "FeatureCollection", "features": features}
    out = GEO_DIR / "ponds.geojson"
    out.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[ponds] {len(features)} Plothener Teiche ponds -> {out.stat().st_size/1024:.1f} KB")
    return fc


def deduplicate_parallel_tracks(lines, grid_deg=0.0035):
    """Keep a single clean centerline where double-track OSM ways run parallel."""
    occupied = set()
    kept = []
    # Prefer longer chains first
    for ln in sorted(lines, key=lambda l: -len(l)):
        new_pts = 0
        cells = []
        for x, y in ln:
            c = (int(round(x / grid_deg)), int(round(y / grid_deg)))
            cells.append(c)
            if c not in occupied:
                new_pts += 1
        if len(ln) == 0 or (new_pts / len(ln)) < 0.35:
            continue
        for c in cells:
            occupied.add(c)
        kept.append(ln)
    return kept


def build_railways():
    raw = json.loads((GEO_DIR / "_osm_railways.json").read_text(encoding="utf-8"))["elements"]
    groups = {
        "weissenfels_gera": {
            "name_de": "Weißenfels–Gera (1859)",
            "name_en": "Weißenfels–Gera (1859)",
            "opened_year": 1859,
            "status_1870": "operational",
            "ways": [],
        },
        "gera_goessnitz": {
            "name_de": "Gera–Gößnitz (1865)",
            "name_en": "Gera–Gößnitz (1865)",
            "opened_year": 1865,
            "status_1870": "operational",
            "ways": [],
        },
        "gera_eichicht": {
            "name_de": "Gera–Eichicht (1871)",
            "name_en": "Gera–Eichicht (1871)",
            "opened_year": 1871,
            "status_1870": "opening_1871",
            "ways": [],
        },
    }

    for el in raw:
        tags = el.get("tags") or {}
        if tags.get("service"):
            continue
        ref = tags.get("ref")
        geom = el.get("geometry") or []
        if len(geom) < 2:
            continue
        coords = [[p["lon"], p["lat"]] for p in geom]
        mid_lat = coords[len(coords) // 2][1]
        if ref == "6383":
            if mid_lat >= 50.880:
                groups["weissenfels_gera"]["ways"].append(coords)
            else:
                groups["gera_eichicht"]["ways"].append(coords)
        elif ref == "6268":
            groups["gera_goessnitz"]["ways"].append(coords)

    features = []
    for gid, g in groups.items():
        chains = chain_ways(g["ways"], snap_dec=4)
        clipped = []
        for ch in chains:
            for piece in clip_line_to_bbox(ch, BBOX):
                simp = dp_simplify(piece, 0.0012)
                if len(simp) >= 2:
                    clipped.append([[round(p[0], 4), round(p[1], 4)] for p in simp])
        deduped = deduplicate_parallel_tracks(clipped, grid_deg=0.004)
        features.append({
            "type": "Feature",
            "properties": {
                "id": gid,
                "name_de": g["name_de"],
                "name_en": g["name_en"],
                "opened_year": g["opened_year"],
                "status_1870": g["status_1870"],
            },
            "geometry": {
                "type": "MultiLineString",
                "coordinates": deduped,
            },
        })

    fc = {"type": "FeatureCollection", "features": features}
    out = GEO_DIR / "railways.geojson"
    out.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[railways] {len(features)} historic lines -> {out.stat().st_size/1024:.1f} KB")
    return fc


def build_neighbours():
    neighbours = [
        {"name": "Sachsen-Weimar", "lat": 50.745, "lon": 11.790},
        {"name": "Sachsen-Altenburg", "lat": 50.935, "lon": 11.835},
        {"name": "Preußen", "lat": 51.020, "lon": 12.165},
        {"name": "Reuß ä. L.", "lat": 50.625, "lon": 12.145},
        {"name": "Sachsen-Meiningen", "lat": 50.560, "lon": 11.455},
        {"name": "Königreich Sachsen", "lat": 50.505, "lon": 12.055},
        {"name": "Königreich Bayern", "lat": 50.320, "lon": 11.615},
    ]
    out = GEO_DIR / "neighbours.json"
    out.write_text(json.dumps(neighbours, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[neighbours] {len(neighbours)} anchors -> {out.name}")
    return neighbours


def main():
    dem_doc = json.loads((GEO_DIR / "_elevation_grid.json").read_text(encoding="utf-8"))
    dem_sample = dem_interpolator(dem_doc)
    gaz_doc = build_master_gazetteer(dem_sample)
    build_territories(gaz_doc)
    build_relief(dem_doc)
    build_rivers()
    build_ponds()
    build_railways()
    build_neighbours()
    print("All basemap & master gazetteer outputs generated successfully.")


if __name__ == "__main__":
    main()
