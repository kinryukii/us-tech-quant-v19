from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


OUT_DIR = "outputs/v19/replay"
OUT_MATRIX = f"{OUT_DIR}/V19_17_RECOMPUTE_INPUT_READINESS_MATRIX.csv"
OUT_DEP = f"{OUT_DIR}/V19_17_LINEAGE_DEPENDENCY_SUMMARY.csv"
OUT_BLOCK = f"{OUT_DIR}/V19_17_RECOMPUTE_DRY_RUN_BLOCKERS.csv"
OUT_DECISION = f"{OUT_DIR}/V19_17_RECOMPUTE_DRY_RUN_DECISION.csv"
OUT_VALID = f"{OUT_DIR}/V19_17_VALIDATION_REQUIREMENTS.csv"
OUT_NEXT = f"{OUT_DIR}/V19_17_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_17_RECOMPUTE_DRY_RUN_READINESS_REVIEW_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_RECOMPUTE_DRY_RUN_READINESS_REVIEW.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_17_READ_FIRST.txt"

NEXT_STEP = "V19.18_HISTORICAL_INPUT_BACKFILL_DECISION_OR_V20_CLEANUP_PLAN"

STAGES = {
    "V19.12": {
        "group": "FACTOR_SOURCE_HISTORY",
        "read_first": "outputs/v19/ops/V19_12_READ_FIRST.txt",
        "blockers": "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_BLOCKERS.csv",
        "scaffold": "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_MINIMAL_SCAFFOLD.csv",
        "blocked_id": "FSH_BLOCKED_001",
        "id_col": "factor_source_history_id",
    },
    "V19.13": {
        "group": "SCORE_COMPONENT_HISTORY",
        "read_first": "outputs/v19/ops/V19_13_READ_FIRST.txt",
        "blockers": "outputs/v19/replay/V19_13_SCORE_COMPONENT_HISTORY_BLOCKERS.csv",
        "scaffold": "outputs/v19/replay/V19_13_SCORE_COMPONENT_HISTORY_MINIMAL_SCAFFOLD.csv",
        "blocked_id": "SCH_BLOCKED_001",
        "id_col": "score_component_history_id",
    },
    "V19.14": {
        "group": "FORMULA_WEIGHT_VERSION_LINEAGE",
        "read_first": "outputs/v19/ops/V19_14_READ_FIRST.txt",
        "blockers": "outputs/v19/replay/V19_14_FORMULA_WEIGHT_VERSION_BLOCKERS.csv",
        "scaffold": "outputs/v19/replay/V19_14_FORMULA_WEIGHT_VERSION_MINIMAL_SCAFFOLD.csv",
        "blocked_id": "FWV_BLOCKED_001",
        "id_col": "formula_weight_version_lineage_id",
    },
    "V19.15": {
        "group": "SOURCE_QUALITY_HISTORY",
        "read_first": "outputs/v19/ops/V19_15_READ_FIRST.txt",
        "blockers": "outputs/v19/replay/V19_15_SOURCE_QUALITY_HISTORY_BLOCKERS.csv",
        "scaffold": "outputs/v19/replay/V19_15_SOURCE_QUALITY_HISTORY_MINIMAL_SCAFFOLD.csv",
        "blocked_id": "SQH_BLOCKED_001",
        "id_col": "source_quality_history_id",
    },
    "V19.16": {
        "group": "EXCLUSION_ELIGIBILITY_LINEAGE",
        "read_first": "outputs/v19/ops/V19_16_READ_FIRST.txt",
        "blockers": "outputs/v19/replay/V19_16_EXCLUSION_ELIGIBILITY_BLOCKERS.csv",
        "scaffold": "outputs/v19/replay/V19_16_EXCLUSION_ELIGIBILITY_MINIMAL_SCAFFOLD.csv",
        "blocked_id": "EEL_BLOCKED_001",
        "id_col": "exclusion_eligibility_lineage_id",
    },
}

PROTECTED = [
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
]

FALSE_FLAGS = [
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


def run(root: Path) -> int:
    stage_rows: list[dict[str, object]] = []
    missing_inputs: list[str] = []

    for stage, spec in STAGES.items():
        rf_path = root / spec["read_first"]
        blockers_path = root / spec["blockers"]
        scaffold_path = root / spec["scaffold"]
        if not rf_path.exists():
            missing_inputs.append(str(spec["read_first"]))
        if not blockers_path.exists():
            missing_inputs.append(str(spec["blockers"]))
        if not scaffold_path.exists():
            missing_inputs.append(str(spec["scaffold"]))

        rf = read_kv(rf_path)
        blockers, _, block_status = read_csv(blockers_path)
        scaffold, _, scaffold_status = read_csv(scaffold_path)
        status_ok = clean(rf.get("STATUS")).upper() in {"WARN", "WARN_ACCEPTED_NO_PATCH_NEEDED"}
        flags_ok = all(clean(rf.get(k)).upper() == "FALSE" for k in FALSE_FLAGS)
        blocked_only = bool(scaffold) and clean(scaffold[0].get(str(spec["id_col"]))) == str(spec["blocked_id"])
        stage_rows.append(
            {
                "stage": stage,
                "input_group": spec["group"],
                "read_first_status": clean(rf.get("STATUS")),
                "status_accepted": b(status_ok),
                "execution_result_flags_false": b(flags_ok),
                "blocker_file_status": block_status,
                "scaffold_file_status": scaffold_status,
                "blocked_only_scaffold": b(blocked_only),
                "blocker_count": len(blockers),
                "usable_now": "FALSE",
                "safe_for_future_recompute_input": "FALSE",
            }
        )

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    prior_inputs_ok = not missing_inputs and all(r["status_accepted"] == "TRUE" and r["execution_result_flags_false"] == "TRUE" for r in stage_rows)
    critical_ready = all(r["usable_now"] == "TRUE" and r["safe_for_future_recompute_input"] == "TRUE" for r in stage_rows)
    dry_run_ready = prior_inputs_ok and critical_ready

    matrix_rows = [
        {
            "input_group": "PRICE_HISTORY_UP_TO_AS_OF",
            "source_stage": "V19.6/V19.10",
            "required_for_recompute": "TRUE",
            "prior_stage_status": "WARN",
            "usable_now": "PARTIAL_REVIEW_REQUIRED",
            "safe_for_future_recompute_input": "FALSE",
            "blocked_reason": "price history alone cannot support ranked recompute",
            "dependency_notes": "price-only reconstruction blocked by prior guardrails",
            "recompute_allowed_now": "FALSE",
        },
        {
            "input_group": "TICKER_UNIVERSE_AS_OF",
            "source_stage": "V19.6/V19.10",
            "required_for_recompute": "TRUE",
            "prior_stage_status": "WARN",
            "usable_now": "PARTIAL_REVIEW_REQUIRED",
            "safe_for_future_recompute_input": "FALSE",
            "blocked_reason": "full as-of eligibility lineage remains unavailable",
            "dependency_notes": "requires V19.16 exclusion/eligibility lineage",
            "recompute_allowed_now": "FALSE",
        },
    ]
    for row in stage_rows:
        matrix_rows.append(
            {
                "input_group": row["input_group"],
                "source_stage": row["stage"],
                "required_for_recompute": "TRUE",
                "prior_stage_status": row["read_first_status"],
                "usable_now": "FALSE",
                "safe_for_future_recompute_input": row["safe_for_future_recompute_input"],
                "blocked_reason": "blocked-only prior scaffold; safe as-of lineage not proven",
                "dependency_notes": f"{row['stage']} blocker count: {row['blocker_count']}",
                "recompute_allowed_now": "FALSE",
            }
        )
    matrix_rows.extend(
        [
            {
                "input_group": "AS_OF_CALENDAR",
                "source_stage": "V19.3/V19.4/V19.7",
                "required_for_recompute": "TRUE",
                "prior_stage_status": "WARN",
                "usable_now": "DESIGN_ONLY",
                "safe_for_future_recompute_input": "FALSE",
                "blocked_reason": "calendar design is not enough without safe lineage inputs",
                "dependency_notes": "cannot authorize recompute dry run",
                "recompute_allowed_now": "FALSE",
            },
            {
                "input_group": "CURRENT_ALIASES_REFERENCE_ONLY",
                "source_stage": "V18_CURRENT",
                "required_for_recompute": "FALSE",
                "prior_stage_status": "REFERENCE_ONLY",
                "usable_now": "FALSE",
                "safe_for_future_recompute_input": "FALSE",
                "blocked_reason": "current aliases cannot be used as historical truth",
                "dependency_notes": "protected hashes must remain unchanged",
                "recompute_allowed_now": "FALSE",
            },
        ]
    )

    dep_rows = [
        ("FACTOR_SOURCE_TO_SCORE_COMPONENT", "V19.12", "score component recompute", "BLOCKED", "TRUE", "factor source history is prerequisite for score component recompute"),
        ("SCORE_COMPONENT_TO_RANKED", "V19.13", "ranked recompute", "BLOCKED", "TRUE", "score component history is prerequisite for ranked recompute"),
        ("FORMULA_WEIGHT_VERSION_TO_SCORE_INTERPRETATION", "V19.14", "score interpretation", "BLOCKED", "TRUE", "formula/weight/version lineage is prerequisite for score interpretation"),
        ("SOURCE_QUALITY_TO_CONFIDENCE", "V19.15", "as-of source confidence", "BLOCKED", "TRUE", "source quality history is prerequisite for source confidence/as-of quality"),
        ("EXCLUSION_ELIGIBILITY_TO_UNIVERSE", "V19.16", "universe membership and blocker logic", "BLOCKED", "TRUE", "exclusion/eligibility lineage is prerequisite for universe membership and blocker logic"),
        ("CURRENT_ALIASES_REFERENCE_ONLY", "V18_CURRENT", "reference checks only", "REFERENCE_ONLY", "TRUE", "current aliases cannot be used as historical truth"),
    ]
    dependency_rows = [
        {
            "dependency_name": name,
            "upstream_stage": stage,
            "downstream_usage": usage,
            "current_status": status,
            "blocks_recompute": blocks,
            "reason": reason,
        }
        for name, stage, usage, status, blocks, reason in dep_rows
    ]

    blocker_names = [
        "NO_SAFE_FACTOR_SOURCE_HISTORY",
        "NO_SAFE_SCORE_COMPONENT_HISTORY",
        "NO_SAFE_FORMULA_WEIGHT_VERSION_LINEAGE",
        "NO_SAFE_SOURCE_QUALITY_HISTORY",
        "NO_SAFE_EXCLUSION_ELIGIBILITY_LINEAGE",
        "CURRENT_SNAPSHOT_LEAKAGE_BLOCKED",
        "CURRENT_ALIASES_REFERENCE_ONLY",
        "PRICE_ONLY_RECONSTRUCTION_BLOCKED",
        "REPORT_ONLY_REFERENCES_BLOCKED",
        "MISSING_EFFECTIVE_AS_OF_LINEAGE",
        "FACTOR_EVIDENCE_DISABLED",
        "DYNAMIC_WEIGHTS_DISABLED",
        "RECOMPUTE_RANKING_TOP20_REPLAY_DISABLED_IN_V19_17",
        "BROKER_ORDER_TRADING_DISABLED",
        "PERFORMANCE_CLAIMS_DISABLED",
    ]
    blocker_rows = [
        {
            "blocker_id": f"RDR_B{i:03d}",
            "blocker_name": name,
            "severity": "HIGH",
            "blocks_recompute_dry_run": "TRUE",
            "source_stage": "V19.12-V19.16",
            "notes": "carried forward from blocked lineage/readiness stages",
        }
        for i, name in enumerate(blocker_names, start=1)
    ]

    decision_rows = [
        {
            "decision_id": "RDR_DECISION_001",
            "recompute_dry_run_ready": b(dry_run_ready),
            "point_in_time_recompute_ready": "FALSE",
            "historical_ranked_recompute_ready": "FALSE",
            "replay_feature_matrix_ready": "FALSE",
            "factor_evidence_ready": "FALSE",
            "dynamic_weighting_ready": "FALSE",
            "simulated_buy_sell_ready": "FALSE",
            "official_recommendation_ready": "FALSE",
            "trading_ready": "FALSE",
            "performance_claim_ready": "FALSE",
            "final_decision": "RECOMPUTE_DRY_RUN_NOT_READY",
            "next_recommended_step": NEXT_STEP,
            "decision_reason": "critical lineage inputs from V19.12-V19.16 remain blocked-only",
        }
    ]

    validation_items = [
        "ALL_CRITICAL_LINEAGE_INPUTS_HAVE_AS_OF_EFFECTIVE_DATE_PROOF",
        "NO_CURRENT_ALIAS_LEAKAGE",
        "NO_CURRENT_SNAPSHOT_ONLY_SOURCE_USED_AS_HISTORICAL_TRUTH",
        "NO_PRICE_ONLY_RECONSTRUCTION_OF_RANKED_TOP20_ELIGIBILITY",
        "FACTOR_SOURCE_HISTORY_SAFE",
        "SCORE_COMPONENT_HISTORY_SAFE",
        "FORMULA_WEIGHT_VERSION_LINEAGE_SAFE",
        "SOURCE_QUALITY_HISTORY_SAFE",
        "EXCLUSION_ELIGIBILITY_LINEAGE_SAFE",
        "PROTECTED_HASHES_UNCHANGED",
        "FORBIDDEN_OUTPUT_SCAN_CLEAN",
        "NO_FORWARD_RETURNS",
        "NO_FACTOR_EVIDENCE",
        "NO_DYNAMIC_WEIGHTS",
        "NO_SIMULATED_BUY_SELL",
        "NO_OFFICIAL_RECOMMENDATION",
        "NO_TRADING",
        "NO_PERFORMANCE_CLAIMS",
    ]
    validation_rows = [
        {
            "validation_id": f"RDR_VLD_{i:03d}",
            "validation_name": item,
            "required_before_future_dry_run": "TRUE",
            "current_status": "NOT_READY",
            "notes": "",
        }
        for i, item in enumerate(validation_items, start=1)
    ]

    next_rows = [
        {
            "current_patch": "V19.17",
            "status": "WARN",
            "readiness_review_only": "TRUE",
            "recompute_dry_run_ready": b(dry_run_ready),
            "critical_lineage_inputs_ready": b(critical_ready),
            "recommended_next_patch": NEXT_STEP,
            "rationale": "V19.12-V19.16 critical historical lineage inputs remain blocked-only",
            "notes": "real recompute is not recommended",
        }
    ]

    write_csv(root / OUT_MATRIX, matrix_rows, ["input_group", "source_stage", "required_for_recompute", "prior_stage_status", "usable_now", "safe_for_future_recompute_input", "blocked_reason", "dependency_notes", "recompute_allowed_now"])
    write_csv(root / OUT_DEP, dependency_rows, ["dependency_name", "upstream_stage", "downstream_usage", "current_status", "blocks_recompute", "reason"])
    write_csv(root / OUT_BLOCK, blocker_rows, ["blocker_id", "blocker_name", "severity", "blocks_recompute_dry_run", "source_stage", "notes"])
    write_csv(root / OUT_DECISION, decision_rows, ["decision_id", "recompute_dry_run_ready", "point_in_time_recompute_ready", "historical_ranked_recompute_ready", "replay_feature_matrix_ready", "factor_evidence_ready", "dynamic_weighting_ready", "simulated_buy_sell_ready", "official_recommendation_ready", "trading_ready", "performance_claim_ready", "final_decision", "next_recommended_step", "decision_reason"])
    write_csv(root / OUT_VALID, validation_rows, ["validation_id", "validation_name", "required_before_future_dry_run", "current_status", "notes"])
    write_csv(root / OUT_NEXT, next_rows, ["current_patch", "status", "readiness_review_only", "recompute_dry_run_ready", "critical_lineage_inputs_ready", "recommended_next_patch", "rationale", "notes"])

    report = "\n".join(
        [
            "# V19.17 Recompute Dry Run Readiness Review Report",
            "",
            "## Scope",
            "- V19.17 is reporting/readiness-review/design only.",
            "- No recompute, ranking, top20 selection, replay matrix, evidence, trading, or performance outputs are created.",
            "",
            "## Decision",
            "- Recompute dry run ready: `FALSE`.",
            "- Point-in-time recompute ready: `FALSE`.",
            "- Critical lineage inputs ready: `FALSE`.",
            "- Final decision: `RECOMPUTE_DRY_RUN_NOT_READY`.",
            "",
            "## Key Blockers",
            "- V19.12 factor source history remains blocked-only.",
            "- V19.13 score component history remains blocked-only.",
            "- V19.14 formula/weight/version lineage remains blocked-only.",
            "- V19.15 source quality history remains blocked-only.",
            "- V19.16 exclusion/eligibility lineage remains blocked-only.",
            "",
            "## Next Step",
            f"- `{NEXT_STEP}`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf = [
        "STATUS: WARN",
        "REPORTING_ONLY: TRUE",
        "READINESS_REVIEW_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "RECOMPUTE_DRY_RUN_EXECUTED: FALSE",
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
        f"RECOMPUTE_DRY_RUN_READY: {b(dry_run_ready)}",
        "POINT_IN_TIME_RECOMPUTE_READY: FALSE",
        f"CRITICAL_LINEAGE_INPUTS_READY: {b(critical_ready)}",
        f"PROTECTED_TOP20_HASH: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_RANKED_HASH: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_ACTION_PACKET_HASH: {protected_after[PROTECTED[2]]}",
        f"NEXT_RECOMMENDED_STEP: {NEXT_STEP}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print("STATUS: WARN")
    print(f"PRIOR_INPUTS_OK: {b(prior_inputs_ok)}")
    print(f"CRITICAL_LINEAGE_INPUTS_READY: {b(critical_ready)}")
    print(f"RECOMPUTE_DRY_RUN_READY: {b(dry_run_ready)}")
    print("RECOMPUTE_DRY_RUN_EXECUTED: FALSE")
    print(f"NEXT_RECOMMENDED_STEP: {NEXT_STEP}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="V19.17 recompute dry run readiness review")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
