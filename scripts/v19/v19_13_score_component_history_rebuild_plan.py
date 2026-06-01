from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.13"
PATCH_NAME = "SCORE_COMPONENT_HISTORY_REBUILD_PLAN"

OUT_DIR = "outputs/v19/replay"
OUT_INV = f"{OUT_DIR}/V19_13_SCORE_COMPONENT_HISTORY_SOURCE_INVENTORY.csv"
OUT_PLAN = f"{OUT_DIR}/V19_13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN.csv"
OUT_CLASS = f"{OUT_DIR}/V19_13_SCORE_COMPONENT_CANDIDATE_SAFETY_CLASSIFICATION.csv"
OUT_SCAFFOLD = f"{OUT_DIR}/V19_13_SCORE_COMPONENT_HISTORY_MINIMAL_SCAFFOLD.csv"
OUT_VALID = f"{OUT_DIR}/V19_13_SCORE_COMPONENT_HISTORY_VALIDATION_REQUIREMENTS.csv"
OUT_BLOCK = f"{OUT_DIR}/V19_13_SCORE_COMPONENT_HISTORY_BLOCKERS.csv"
OUT_NEXT = f"{OUT_DIR}/V19_13_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_SCORE_COMPONENT_HISTORY_REBUILD_PLAN.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_13_READ_FIRST.txt"

REQ: dict[str, str] = {
    "v19_12_read_first": "outputs/v19/ops/V19_12_READ_FIRST.txt",
    "v19_12_next": "outputs/v19/replay/V19_12_NEXT_STEP_DECISION_SUMMARY.csv",
    "v19_12_blockers": "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_BLOCKERS.csv",
    "v19_12_scaffold": "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_MINIMAL_SCAFFOLD.csv",
}

PROTECTED = [
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
]


def clean(v: object) -> str:
    return str(v or "").strip()


def b(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str], str]:
    if not path.exists():
        return [], [], "MISSING"
    for enc in ("utf-8-sig", "utf-8", "cp932", "latin-1"):
        try:
            with path.open("r", encoding=enc, newline="", errors="replace") as f:
                r = csv.DictReader(f)
                return [dict(x) for x in r], list(r.fieldnames or []), "OK"
        except Exception:
            continue
    return [], [], "UNREADABLE"


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fields})


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")


def sha256(path: Path) -> str:
    if not path.exists():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            x = f.read(1024 * 1024)
            if not x:
                break
            h.update(x)
    return h.hexdigest().upper()


def contains_any(items: list[str], needles: list[str]) -> bool:
    hay = " ".join(x.lower() for x in items)
    return any(n.lower() in hay for n in needles)


def first_col(fields: list[str], options: list[str]) -> str:
    m = {f.lower(): f for f in fields}
    for o in options:
        if o.lower() in m:
            return m[o.lower()]
    return ""


def run(root: Path) -> int:
    missing_req = [k for k, rel in REQ.items() if not (root / rel).exists()]
    if missing_req:
        raise RuntimeError("Missing required inputs: " + ", ".join(missing_req))

    rf12 = read_kv(root / REQ["v19_12_read_first"])
    _, _, s_next = read_csv(root / REQ["v19_12_next"])
    _, _, s_block = read_csv(root / REQ["v19_12_blockers"])
    v12_scaffold_rows, _, s_scaf = read_csv(root / REQ["v19_12_scaffold"])
    if any(s != "OK" for s in [s_next, s_block, s_scaf]):
        raise RuntimeError("Unreadable required V19.12 inputs.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    v12_status_ok = clean(rf12.get("STATUS")).upper() in {"WARN", "WARN_ACCEPTED_NO_PATCH_NEEDED"}
    required_false_flags = [
        "FACTOR_SOURCE_HISTORY_REBUILD_EXECUTED",
        "POINT_IN_TIME_RECOMPUTE_EXECUTED",
        "HISTORICAL_RANKED_CREATED",
        "HISTORICAL_TOP20_CREATED",
        "REPLAY_FEATURE_MATRIX_CREATED",
        "FORWARD_RETURNS_CREATED",
        "FACTOR_EVIDENCE_CREATED",
        "DYNAMIC_WEIGHTS_CREATED",
        "SIMULATED_BUY_SELL_CREATED",
        "OFFICIAL_RECOMMENDATION_CREATED",
        "BROKER_API_USED",
        "ORDER_EXECUTION_USED",
        "TRADING_ENABLED",
        "PERFORMANCE_CLAIMS_CREATED",
    ]
    v12_safe_boundary = all(clean(rf12.get(k)).upper() == "FALSE" for k in required_false_flags)

    prior_stage_ok = v12_status_ok and v12_safe_boundary
    prior_blocked_reason = ""
    if not prior_stage_ok:
        prior_blocked_reason = "V19_12_PRECONDITION_NOT_SATISFIED"
    elif v12_scaffold_rows and clean(v12_scaffold_rows[0].get("factor_source_history_id")) == "FSH_BLOCKED_001":
        prior_blocked_reason = "V19_12_FACTOR_SOURCE_HISTORY_BLOCKED_ONLY"

    candidates = [
        "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
        "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
        "outputs/v19/historical_sources/V19_8_TOP20_RANKED_REBUILD_SOURCE_INVENTORY.csv",
        "outputs/v19/replay/V19_10_RECOMPUTE_FEATURE_SOURCE_AVAILABILITY.csv",
        "outputs/v19/replay/V19_11_HISTORICAL_INPUT_DEPENDENCY_MAP.csv",
        "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_MINIMAL_SCAFFOLD.csv",
        "outputs/v19/replay/V19_12_CANDIDATE_SAFETY_CLASSIFICATION.csv",
        "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_SOURCE_INVENTORY.csv",
        "outputs/v19/registry/V19_1_UNIVERSAL_FACTOR_REGISTRY.csv",
        "outputs/v19/read_center/V19_CURRENT_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD.md",
        "outputs/v19/read_center/V19_12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD_REPORT.md",
    ]

    csv_by_name = list((root / "outputs").rglob("*score*.csv"))
    md_by_name = list((root / "outputs").rglob("*score*.md"))
    for p in csv_by_name + md_by_name:
        rel = str(p.relative_to(root)).replace("\\", "/")
        if rel not in candidates:
            candidates.append(rel)

    inv_rows: list[dict[str, object]] = []
    class_rows: list[dict[str, object]] = []
    scaffold_rows: list[dict[str, object]] = []
    safe_count = 0

    score_tokens = [
        "factor_score",
        "technical_score",
        "quality_score",
        "risk_score",
        "component_score",
        "score_component",
        "value_score",
        "momentum_score",
        "growth_score",
        "score",
    ]
    asof_tokens = ["as_of_date", "snapshot_date", "effective_date", "date", "timestamp"]

    for i, rel in enumerate(candidates, start=1):
        p = root / rel
        exists = p.exists()
        suffix = p.suffix.lower()
        fields: list[str] = []
        rows: list[dict[str, str]] = []
        status = "MISSING"
        if exists and suffix == ".csv":
            rows, fields, status = read_csv(p)
        elif exists:
            status = "OK_NONCSV"

        has_ticker = False
        has_rank = False
        has_score_fields = False
        has_asof = False
        has_hist_seq = False
        appears_report_only = suffix in {".md", ".txt"}
        appears_current_snapshot_only = "current" in rel.lower() or "top_ranked" in rel.lower()
        appears_price_only = False
        appears_score_relevant = "score" in rel.lower() or "ranked" in rel.lower()
        source_category = "UNKNOWN"
        blocked_reason = ""
        classification = "UNKNOWN_REVIEW_REQUIRED"
        safe_candidate = False

        if exists and suffix == ".csv" and status == "OK":
            lfields = [f.lower() for f in fields]
            has_ticker = first_col(fields, ["ticker", "symbol", "security_id"]) != ""
            has_rank = contains_any(lfields, ["rank"])
            has_score_fields = contains_any(lfields, score_tokens)
            asof_col = first_col(fields, asof_tokens)
            has_asof = asof_col != ""
            appears_score_relevant = appears_score_relevant or has_score_fields
            appears_price_only = contains_any(lfields, ["open", "high", "low", "close", "volume"]) and not has_score_fields
            if has_asof:
                vals = {clean(r.get(asof_col)) for r in rows if clean(r.get(asof_col))}
                has_hist_seq = len(vals) > 1
            appears_current_snapshot_only = appears_current_snapshot_only or contains_any(lfields, ["current", "top20", "action_packet"])
            source_category = "score_csv_candidate"
        elif exists and appears_report_only:
            source_category = "report_or_notes"
        elif exists:
            source_category = "non_csv_artifact"
        else:
            source_category = "missing_source"

        if not exists:
            classification = "NOT_RELEVANT"
            blocked_reason = "SOURCE_MISSING"
        elif appears_price_only:
            classification = "PRICE_ONLY_NOT_SCORE_COMPONENT"
            blocked_reason = "price-only source not valid for score component history"
        elif appears_report_only:
            classification = "REPORT_ONLY_REVIEW_REQUIRED"
            blocked_reason = "report-only artifact not executable source lineage"
        elif not appears_score_relevant:
            classification = "NOT_RELEVANT"
            blocked_reason = "not score-component relevant"
        elif appears_current_snapshot_only:
            classification = "CURRENT_SNAPSHOT_ONLY_BLOCKED"
            blocked_reason = "current snapshot/ranked/top20 alias leakage risk"
        elif has_score_fields and has_ticker and has_asof and has_hist_seq:
            classification = "SAFE_AS_OF_SCORE_COMPONENT_CANDIDATE"
            safe_candidate = True
        elif has_score_fields and (not has_asof or not has_hist_seq):
            classification = "PARTIAL_TIMESTAMP_REVIEW_REQUIRED"
            blocked_reason = "missing as-of completeness or historical sequence"
        else:
            classification = "UNKNOWN_REVIEW_REQUIRED"
            blocked_reason = "insufficient safe lineage evidence"

        if not prior_stage_ok and safe_candidate:
            safe_candidate = False
            classification = "UNKNOWN_REVIEW_REQUIRED"
            blocked_reason = prior_blocked_reason or "prior stage not safe"

        if safe_candidate:
            safe_count += 1

        inv_rows.append(
            {
                "source_id": f"SCH_SRC_{i:03d}",
                "source_path": rel,
                "source_exists": b(exists),
                "source_category": source_category,
                "has_ticker": b(has_ticker),
                "has_rank": b(has_rank),
                "has_score_component_fields": b(has_score_fields),
                "has_as_of_date_or_snapshot_date": b(has_asof),
                "has_historical_sequence": b(has_hist_seq),
                "appears_current_snapshot_only": b(appears_current_snapshot_only),
                "appears_price_only": b(appears_price_only),
                "appears_report_only": b(appears_report_only),
                "appears_score_component_relevant": b(appears_score_relevant),
                "safe_as_of_candidate": b(safe_candidate),
                "blocked_reason": blocked_reason,
            }
        )
        class_rows.append(
            {
                "source_id": f"SCH_SRC_{i:03d}",
                "source_path": rel,
                "safety_classification": classification,
                "safe_as_of_candidate": b(safe_candidate),
                "blocked_reason": blocked_reason,
                "required_review_or_fix": "prove as-of lineage, historical sequence, and no current-snapshot leakage",
            }
        )

    if safe_count == 0:
        scaffold_rows.append(
            {
                "score_component_history_id": "SCH_BLOCKED_001",
                "source_path": "",
                "source_row_reference": "",
                "ticker_or_security_id": "",
                "as_of_or_snapshot_timestamp": "",
                "score_component_group": "NONE",
                "score_component_field": "NONE",
                "safe_for_future_recompute_input": "FALSE",
                "not_for_recompute_execution_now": "TRUE",
                "recompute_allowed": "FALSE",
                "ranking_allowed": "FALSE",
                "top20_selection_allowed": "FALSE",
                "factor_evidence_allowed": "FALSE",
                "replay_allowed": "FALSE",
                "blocked_reason": "NO_SAFE_AS_OF_SCORE_COMPONENT_CANDIDATE_FOUND",
            }
        )

    rebuild_plan_rows = [
        {
            "input_group": "SCORE_COMPONENT_HISTORY",
            "planning_scope_only": "TRUE",
            "required_source_lineage": "historical score component source files linked to ticker and as-of dates",
            "required_as_of_timestamp_proof": "as_of_date/snapshot_date/effective_date with no forward leakage",
            "required_formula_weight_linkage": "formula and weight version lineage mapped to each score component",
            "required_ticker_universe_linkage": "ticker-level linkage to point-in-time universe snapshots",
            "required_validation_checks": "schema completeness, historical continuity, and guardrail conformance",
            "required_no_future_data_checks": "post-as-of source exclusion with auditability",
            "required_manual_review_items": "lineage exceptions and partial timestamps",
            "rebuild_executed_now": "FALSE",
            "recompute_authorized_now": "FALSE",
            "usable_for_recompute_now": "FALSE",
            "next_required_stage": "V19.14_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD",
        }
    ]

    validation_rows = []
    validation_items = [
        "AS_OF_DATE_COMPLETENESS",
        "TICKER_LEVEL_LINEAGE",
        "SCORE_COMPONENT_SCHEMA_COMPLETENESS",
        "NO_CURRENT_ALIAS_LEAKAGE",
        "NO_POST_AS_OF_SOURCE_USAGE",
        "NO_PRICE_ONLY_RECONSTRUCTION",
        "CONSISTENT_WITH_V19_9_V19_10_V19_11_GUARDRAILS",
        "PROTECTED_HASHES_UNCHANGED",
        "FORBIDDEN_OUTPUT_SCAN_CLEAR",
    ]
    for i, item in enumerate(validation_items, start=1):
        validation_rows.append(
            {
                "validation_id": f"SCH_VLD_{i:03d}",
                "validation_name": item,
                "required_in_v19_13": "TRUE",
                "pass_condition": "must be TRUE before any future execution stage",
                "notes": "",
            }
        )

    blockers = [
        ("SCH_B01", "NO_SAFE_AS_OF_SCORE_COMPONENT_CANDIDATE", "HIGH"),
        ("SCH_B02", "CURRENT_SNAPSHOT_LEAKAGE_BLOCKED", "HIGH"),
        ("SCH_B03", "PARTIAL_TIMESTAMP_OR_NO_HISTORY", "HIGH"),
        ("SCH_B04", "RECOMPUTE_RANKING_TOP20_REPLAY_DISABLED_IN_V19_13", "HIGH"),
        ("SCH_B05", "FACTOR_EVIDENCE_AND_TRADING_OUTPUTS_DISABLED", "HIGH"),
    ]
    blocker_rows = [
        {
            "blocker_id": bid,
            "blocker_name": name,
            "severity": sev,
            "blocks_recompute_execution": "TRUE",
            "required_fix_or_condition": "address in later rebuild stages with guardrails preserved",
            "notes": prior_blocked_reason if bid == "SCH_B01" and prior_blocked_reason else "",
        }
        for bid, name, sev in blockers
    ]

    next_step = "V19.14_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD"
    next_rows = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "planning_only": "TRUE",
            "score_component_history_rebuild_executed": "FALSE",
            "score_component_history_usable_for_recompute_now": "FALSE",
            "recommended_next_patch": next_step,
            "rationale": "planning completed; score component history remains not execution-ready",
            "notes": prior_blocked_reason,
        }
    ]

    write_csv(
        root / OUT_INV,
        inv_rows,
        [
            "source_id",
            "source_path",
            "source_exists",
            "source_category",
            "has_ticker",
            "has_rank",
            "has_score_component_fields",
            "has_as_of_date_or_snapshot_date",
            "has_historical_sequence",
            "appears_current_snapshot_only",
            "appears_price_only",
            "appears_report_only",
            "appears_score_component_relevant",
            "safe_as_of_candidate",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_PLAN,
        rebuild_plan_rows,
        [
            "input_group",
            "planning_scope_only",
            "required_source_lineage",
            "required_as_of_timestamp_proof",
            "required_formula_weight_linkage",
            "required_ticker_universe_linkage",
            "required_validation_checks",
            "required_no_future_data_checks",
            "required_manual_review_items",
            "rebuild_executed_now",
            "recompute_authorized_now",
            "usable_for_recompute_now",
            "next_required_stage",
        ],
    )
    write_csv(
        root / OUT_CLASS,
        class_rows,
        ["source_id", "source_path", "safety_classification", "safe_as_of_candidate", "blocked_reason", "required_review_or_fix"],
    )
    write_csv(
        root / OUT_SCAFFOLD,
        scaffold_rows,
        [
            "score_component_history_id",
            "source_path",
            "source_row_reference",
            "ticker_or_security_id",
            "as_of_or_snapshot_timestamp",
            "score_component_group",
            "score_component_field",
            "safe_for_future_recompute_input",
            "not_for_recompute_execution_now",
            "recompute_allowed",
            "ranking_allowed",
            "top20_selection_allowed",
            "factor_evidence_allowed",
            "replay_allowed",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_VALID,
        validation_rows,
        ["validation_id", "validation_name", "required_in_v19_13", "pass_condition", "notes"],
    )
    write_csv(
        root / OUT_BLOCK,
        blocker_rows,
        ["blocker_id", "blocker_name", "severity", "blocks_recompute_execution", "required_fix_or_condition", "notes"],
    )
    write_csv(
        root / OUT_NEXT,
        next_rows,
        [
            "current_patch",
            "status",
            "planning_only",
            "score_component_history_rebuild_executed",
            "score_component_history_usable_for_recompute_now",
            "recommended_next_patch",
            "rationale",
            "notes",
        ],
    )

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    protected_ok = all(protected_before[p] == protected_after[p] for p in PROTECTED)

    status = "WARN"
    if not protected_ok:
        status = "FAIL"

    report = "\n".join(
        [
            "# V19.13 Score Component History Rebuild Plan Report",
            "",
            "## Scope",
            "- V19.13 is reporting/planning/design only.",
            "- No point-in-time recompute, ranking, top20 selection, replay matrix, evidence, trading, or performance outputs are created.",
            "",
            "## Current Conclusion",
            f"- Prior-stage gate status acceptable: `{b(prior_stage_ok)}`.",
            f"- Safe as-of score component candidates found: `{safe_count}`.",
            "- Score component history usable now: `FALSE`.",
            "",
            "## Blockers",
            "- Safe historical score-component lineage is incomplete or blocked.",
            "- Current-snapshot leakage and partial timestamp risks remain blocked.",
            "",
            "## Next Step",
            f"- `{next_step}`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf = [
        f"STATUS: {status}",
        "REPORTING_ONLY: TRUE",
        "PLANNING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "SCORE_COMPONENT_HISTORY_REBUILD_EXECUTED: FALSE",
        "POINT_IN_TIME_RECOMPUTE_EXECUTED: FALSE",
        "HISTORICAL_RANKED_CREATED: FALSE",
        "HISTORICAL_TOP20_CREATED: FALSE",
        "REPLAY_FEATURE_MATRIX_CREATED: FALSE",
        "FORWARD_RETURNS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "DYNAMIC_WEIGHTS_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "TRADING_ENABLED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        f"PROTECTED_TOP20_HASH: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_RANKED_HASH: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_ACTION_PACKET_HASH: {protected_after[PROTECTED[2]]}",
        f"NEXT_RECOMMENDED_STEP: {next_step}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_INVENTORY_ROWS: {len(inv_rows)}")
    print(f"SAFE_ASOF_SCORE_COMPONENT_CANDIDATES: {safe_count}")
    print("SCORE_COMPONENT_HISTORY_REBUILD_EXECUTED: FALSE")
    print("POINT_IN_TIME_RECOMPUTE_EXECUTED: FALSE")
    print(f"PROTECTED_HASHES_UNCHANGED: {b(protected_ok)}")
    print(f"NEXT_RECOMMENDED_STEP: {next_step}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.13 score component history rebuild plan")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
