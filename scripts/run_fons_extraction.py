from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

from fons.analysis.align import build_register
from fons.analysis.forensics import run_forensics
from fons.analysis.store import DataStore
from fons.config import find_api_key, load_project_config
from fons.domain import DomainPack, load_domain, normalize_key_value
from fons.extraction.runner import derive_all, run_stages
from fons.extraction.textdoc import normalise_space, page_anchor
from fons.llm import GeminiBackend
from fons.package import publish, validate_package

FONS_PROJECT = Path(r"C:\Users\totom\Projects\reuss-gis-atlas\fons_project")
PILOT_UNITS = ["t1-3-2_landwirthschaft", "t2-1-01_gera_uebersicht"]


def reconcile_anchors_and_aliases(run_dir: Path, domain: DomainPack) -> dict[str, int]:
    """Deterministically align off-by-one page anchors where a verbatim quote sits on an adjacent page,
    and normalize landestheil aliases using domain.alias_maps. Never alters quotes or extracted values."""
    stats = {"statement_pages_realigned": 0, "event_pages_realigned": 0, "landestheil_normalized": 0}
    text_root = run_dir / "text"
    if not text_root.is_dir():
        return stats

    for udir in sorted(text_root.iterdir()):
        proof_dir = udir / "proof"
        stmt_dir = udir / "statements"
        if not proof_dir.is_dir() or not stmt_dir.is_dir():
            continue
        raw_pages: dict[str, str] = {}
        norm_pages: dict[str, str] = {}
        for pf in sorted(proof_dir.glob("p*.json")):
            pdata = json.loads(pf.read_text(encoding="utf-8"))
            anc = page_anchor(int(pdata["position"]))
            txt = pdata.get("corrected", "")
            raw_pages[anc] = txt
            norm_pages[anc] = normalise_space(txt)

        def find_best_page(quote: str, declared: str, seg_range: tuple[int, int]) -> str | None:
            if not quote:
                return None
            nq = normalise_space(quote)
            if not nq:
                return None
            if declared in raw_pages and (quote in raw_pages[declared] or nq in norm_pages[declared]):
                return None
            hits = [anc for anc, ntxt in norm_pages.items() if nq in ntxt]
            if not hits:
                return None
            dec_pos = int(declared[1:]) if declared.startswith("p") and declared[1:].isdigit() else seg_range[0]
            in_seg = [anc for anc in hits if seg_range[0] <= int(anc[1:]) <= seg_range[1]]
            pool = in_seg or hits
            return min(pool, key=lambda anc: abs(int(anc[1:]) - dec_pos))

        for sf in sorted(stmt_dir.glob("*.json")):
            rec = json.loads(sf.read_text(encoding="utf-8"))
            seg = tuple(rec.get("segment") or [1, 999])
            changed = False
            res = rec.get("result") or {}
            for kind_key, stat_key in (("statements", "statement_pages_realigned"), ("events", "event_pages_realigned")):
                for item in res.get(kind_key) or []:
                    lt = (item.get("landestheil") or "").strip()
                    if lt:
                        norm_lt = normalize_key_value("landestheil", lt, domain)
                        if norm_lt != lt:
                            item["landestheil"] = norm_lt
                            stats["landestheil_normalized"] += 1
                            changed = True
                    better = find_best_page(item.get("quote", ""), item.get("page", ""), (int(seg[0]), int(seg[1])))
                    if better and better != item.get("page"):
                        item["page"] = better
                        stats[stat_key] += 1
                        changed = True
            if changed:
                sf.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    return stats


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def summarize_derived(run_dir: Path, domain_categories: list[str], domain_statuses: list[str], sections: list[str] | None = None) -> dict[str, Any]:
    derived = run_dir / "derived"
    stmts = load_jsonl(derived / "text_statements.jsonl")
    evts = load_jsonl(derived / "text_events.jsonl")
    if sections:
        sec_set = set(sections)
        stmts = [s for s in stmts if s.get("unit") in sec_set]
        evts = [e for e in evts if e.get("unit") in sec_set]

    n_stmt = len(stmts)
    n_evt = len(evts)
    qc_stmt = Counter(s.get("quote_check", "missing") for s in stmts)
    qc_evt = Counter(e.get("quote_check", "missing") for e in evts)
    exact_norm_stmt = qc_stmt["exact_on_page"] + qc_stmt["normalised_on_page"]
    exact_norm_rate = (exact_norm_stmt / n_stmt * 100.0) if n_stmt else 0.0

    cat_counts = Counter(s.get("category", "") for s in stmts)
    bad_cats = {k: v for k, v in cat_counts.items() if k not in domain_categories}
    status_counts = Counter(s.get("status", "") for s in stmts)
    bad_statuses = {k: v for k, v in status_counts.items() if k not in domain_statuses}

    lt_counts = Counter((s.get("landestheil") or "").strip() for s in stmts)
    with_place = sum(1 for s in stmts if (s.get("place_text") or "").strip())
    with_lt = sum(1 for s in stmts if (s.get("landestheil") or "").strip())
    with_species = sum(1 for s in stmts if (s.get("species") or "").strip())
    in_seg = sum(1 for s in stmts if s.get("page_in_segment") is True)

    t2_stmts = [s for s in stmts if str(s.get("unit", "")).startswith("t2-")]
    t2_place = sum(1 for s in t2_stmts if (s.get("place_text") or "").strip())
    t2_lt = sum(1 for s in t2_stmts if (s.get("landestheil") or "").strip())

    runs = load_jsonl(run_dir / "runs.jsonl")
    total_usd = sum(float(r.get("cost_usd", 0.0)) for r in runs)
    total_calls = sum(int(r.get("calls", 0)) for r in runs)
    total_in = sum(int(r.get("input_tokens", 0)) for r in runs)
    total_out = sum(int(r.get("output_tokens", 0)) for r in runs)

    return {
        "units_filter": sections or "ALL",
        "statements": n_stmt,
        "events": n_evt,
        "quote_check_statements": dict(qc_stmt),
        "quote_check_events": dict(qc_evt),
        "exact_or_normalised_rate_pct": round(exact_norm_rate, 2),
        "page_in_segment_pct": round((in_seg / n_stmt * 100.0) if n_stmt else 0.0, 2),
        "place_text_fill_pct": round((with_place / n_stmt * 100.0) if n_stmt else 0.0, 2),
        "landestheil_fill_pct": round((with_lt / n_stmt * 100.0) if n_stmt else 0.0, 2),
        "part2_place_text_fill_pct": round((t2_place / len(t2_stmts) * 100.0) if t2_stmts else 0.0, 2),
        "part2_landestheil_fill_pct": round((t2_lt / len(t2_stmts) * 100.0) if t2_stmts else 0.0, 2),
        "with_species": with_species,
        "categories": dict(sorted(cat_counts.items(), key=lambda x: -x[1])),
        "invalid_categories": bad_cats,
        "statuses": dict(sorted(status_counts.items(), key=lambda x: -x[1])),
        "invalid_statuses": bad_statuses,
        "landestheil_breakdown": dict(sorted(lt_counts.items(), key=lambda x: -x[1])),
        "cumulative_api": {
            "calls": total_calls,
            "input_tokens": total_in,
            "output_tokens": total_out,
            "cost_usd": round(total_usd, 4),
        },
    }


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Run pure text-only fons extraction on Reuss 1870.")
    parser.add_argument("--pilot", action="store_true", help="Run 2-unit pilot extraction")
    parser.add_argument("--all", action="store_true", help="Run extraction across all units")
    parser.add_argument("--units", nargs="*", help="Specific unit IDs to extract")
    parser.add_argument("--finalize", action="store_true", help="Run derive_all, publish, validate-package, forensics, register")
    parser.add_argument("--audit-only", action="store_true", help="Print audit summary of existing derived files")
    parser.add_argument("--workers", type=int, default=None, help="Override parallel workers")
    args = parser.parse_args()

    cfg = load_project_config(FONS_PROJECT)
    domain = load_domain(cfg.domain, cfg.root)
    if args.workers is not None:
        cfg.models.workers = args.workers

    if args.audit_only:
        sections = PILOT_UNITS if args.pilot else args.units
        summary = summarize_derived(cfg.active_run, domain.statement_categories, domain.statement_statuses, sections)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    sections: list[str] | None = None
    if args.pilot:
        sections = PILOT_UNITS
    elif args.units:
        sections = args.units
    elif not args.all and not args.finalize:
        parser.error("Specify --pilot, --all, --units ..., --finalize, or --audit-only")

    if args.pilot or args.all or args.units:
        api_key = find_api_key(FONS_PROJECT / ".env")
        if not api_key:
            raise SystemExit("ERROR: GEMINI_API_KEY not found in environment or fons_project/.env")
        backend = GeminiBackend(api_key, cfg.models)
        # Note: force=False is mandatory so pre-seeded proof/pNNN.json files are never overwritten.
        stage_res = run_stages(
            cfg.paths.units,
            cfg.active_run,
            backend,
            domain,
            stages=["text"],
            sections=sections,
            force=False,
        )
        print("=== STAGE RESULT ===")
        print(json.dumps(stage_res, ensure_ascii=False, indent=2))
        # Always re-derive over ALL extracted units so derived/ stays complete
        derive_all(cfg.paths.units, cfg.active_run, domain, sections=None)
        audit = summarize_derived(cfg.active_run, domain.statement_categories, domain.statement_statuses, sections)
        print("=== AUDIT SUMMARY ===")
        print(json.dumps(audit, ensure_ascii=False, indent=2))

        errors = (stage_res.get("text") or {}).get("errors") or {}
        if errors:
            print(f"WARNING: {len(errors)} segment error(s) occurred!", file=sys.stderr)
            sys.exit(2)

    if args.finalize:
        reconcile_stats = reconcile_anchors_and_aliases(cfg.active_run, domain)
        frames = derive_all(cfg.paths.units, cfg.active_run, domain, sections=None)
        pkg_dir = publish(cfg.paths.units, cfg.active_run, cfg.paths.package, domain, title=cfg.title, name=cfg.name)
        val = validate_package(pkg_dir)
        store = DataStore(
            package_dir=cfg.paths.package,
            units_dir=cfg.paths.units,
            specs_dir=cfg.paths.specs,
            work_cache=cfg.paths.work_cache,
            scans_dir=cfg.paths.scans,
            corrections_path=cfg.corrections_path,
            traps_path=cfg.traps_path,
            domain=domain,
        )
        forensics = run_forensics(store, domain)
        forensics.pop("_frames", None)
        forensics.pop("_anchors", None)
        reg = build_register(store, domain)
        reg_summary = {
            "total_terms": len(reg.get("terms", [])),
            "total_hits": reg.get("total_hits", 0),
            "top_terms": sorted(
                [
                    (t.get("term", ""), t.get("en", ""), int(t.get("hits", t.get("count", 0))))
                    for t in reg.get("terms", [])
                ],
                key=lambda x: -x[2],
            )[:15],
        }
        (cfg.paths.analysis / "forensics_report.json").write_text(
            json.dumps(forensics, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
        )
        (cfg.paths.analysis / "register_report.json").write_text(
            json.dumps(reg, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
        )
        audit_all = summarize_derived(cfg.active_run, domain.statement_categories, domain.statement_statuses, None)
        audit_all["reconciliation"] = reconcile_stats
        (cfg.paths.analysis / "extraction_audit.json").write_text(
            json.dumps(audit_all, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print("=== FINALIZE REPORT ===")
        print(
            json.dumps(
                {
                    "reconciliation": reconcile_stats,
                    "derived_rows": {k: len(v) for k, v in frames.items()},
                    "validate_package": val,
                    "forensics_failing_checks": forensics.get("n_failing_checks", 0),
                    "register": reg_summary,
                    "audit": audit_all,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        if not val.get("ok"):
            sys.exit(1)


if __name__ == "__main__":
    main()
