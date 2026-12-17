from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = ROOT / "data"

REQUIRED_FILES = [
    "index.html",
    "css/atlas.css",
    "js/i18n.js",
    "js/symbology.js",
    "js/basemap.js",
    "js/inspector.js",
    "js/compare.js",
    "js/app.js",
    "vendor/leaflet/leaflet.css",
    "vendor/leaflet/leaflet.js",
    "vendor/fonts/source-serif-4-latin-opsz-normal.woff2",
    "vendor/fonts/source-serif-4-latin-opsz-italic.woff2",
    "vendor/fonts/source-sans-3-latin-wght-normal.woff2",
    "vendor/fonts/ibm-plex-mono-latin-400-normal.woff2",
]

CDN_RE = re.compile(r"https?://(?:unpkg\.com|cdn\.jsdelivr\.net|cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)", re.I)


def ensure_nojekyll() -> None:
    target = SITE / ".nojekyll"
    if not target.exists():
        target.write_text("", encoding="utf-8")


def check_required_files() -> list[str]:
    missing = []
    for rel in REQUIRED_FILES:
        if not (SITE / rel).is_file():
            missing.append(rel)
    return missing


def check_hygiene() -> list[str]:
    issues: list[str] = []
    for path in list(SITE.glob("*.html")) + list((SITE / "css").glob("*.css")) + list((SITE / "js").glob("*.js")):
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        if "\u00b7" in text:
            issues.append(f"{rel}: contains forbidden middot character")
        if CDN_RE.search(text):
            issues.append(f"{rel}: contains external CDN reference")
        if path.suffix == ".html" and 'type="module"' in text:
            issues.append(f"{rel}: uses ES module script tag incompatible with file://")
    return issues


def check_js_syntax() -> list[str]:
    node = shutil.which("node")
    if not node:
        return []
    errors = []
    for js_file in sorted((SITE / "js").glob("*.js")):
        res = subprocess.run([node, "--check", str(js_file)], capture_output=True, text=True)
        if res.returncode != 0:
            errors.append(f"{js_file.name}: {res.stderr.strip()}")
    return errors


def stage_sample_if_needed(allow_sample: bool) -> str:
    bundle_js = SITE / "data" / "gis_bundle.js"
    bundle_json = SITE / "data" / "gis_bundle.json"
    if bundle_js.is_file():
        size_kb = bundle_js.stat().st_size / 1024
        return f"present ({size_kb:.1f} KB)"

    full_json = DATA / "gis_bundle.json"
    sample_json = DATA / "gis_bundle_sample.json"
    src = full_json if full_json.is_file() else (sample_json if allow_sample and sample_json.is_file() else None)
    if src is None:
        return "missing (awaiting @geo-cartographer)"

    payload = json.loads(src.read_text(encoding="utf-8"))
    (SITE / "data").mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, bundle_json)
    bundle_js.write_text("window.REUSS_GIS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    size_kb = bundle_js.stat().st_size / 1024
    return f"staged from {src.name} ({size_kb:.1f} KB)"


def verify_bundle() -> tuple[dict[str, int], list[str]]:
    stats: dict[str, int] = {}
    warnings: list[str] = []
    bundle_js = SITE / "data" / "gis_bundle.js"
    bundle_json = SITE / "data" / "gis_bundle.json"
    data = None
    if bundle_json.is_file():
        data = json.loads(bundle_json.read_text(encoding="utf-8"))
    elif bundle_js.is_file():
        raw = bundle_js.read_text(encoding="utf-8").strip()
        prefix = "window.REUSS_GIS ="
        if raw.startswith(prefix):
            raw = raw[len(prefix):].strip().rstrip(";")
            data = json.loads(raw)
        else:
            warnings.append("site/data/gis_bundle.js does not start with window.REUSS_GIS =")

    if data is not None:
        stats["places"] = len(data.get("places", []))
        stats["records"] = len(data.get("records", []))
        stats["events"] = len(data.get("events", []))
        stats["layers"] = len(data.get("layers", []))
        bm = data.get("basemap", {})
        stats["relief_features"] = len((bm.get("relief") or {}).get("features", []))
        stats["territory_features"] = len((bm.get("territories") or {}).get("features", []))
        stats["river_features"] = len((bm.get("rivers") or {}).get("features", []))
        stats["pond_features"] = len((bm.get("ponds") or {}).get("features", []))
    return stats, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify and bundle Reuss 1870 GIS Atlas site assets.")
    parser.add_argument("--allow-sample", action="store_true", help="Stage data/gis_bundle_sample.json into site/data/ if full bundle is not yet present.")
    args = parser.parse_args()

    ensure_nojekyll()
    missing = check_required_files()
    hygiene = check_hygiene()
    js_errors = check_js_syntax()
    bundle_status = stage_sample_if_needed(args.allow_sample)
    stats, warnings = verify_bundle()

    print(f"Site root: {SITE}")
    print(f"Bundle status: {bundle_status}")
    if stats:
        print("Bundle summary:", ", ".join(f"{k}={v}" for k, v in stats.items()))
    for w in warnings:
        print(f"WARNING: {w}")

    problems = missing + hygiene + js_errors
    if problems:
        for p in problems:
            print(f"ERROR: {p}", file=sys.stderr)
        return 1

    print("Verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
