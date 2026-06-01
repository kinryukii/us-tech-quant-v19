from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.18"
PATCH_NAME = "HISTORICAL_INPUT_BACKFILL_DECISION_OR_V20_CLEANUP_PLAN"

OUT_DIR = "outputs/v19/replay"
OUT_DECISION = f"{OUT_DIR}/V19_18_HISTORICAL_INPUT_BACKFILL_DECISION.csv"
OUT_FEAS = f"{OUT_DIR}/V19_18_BACKFILL_FEASIBILITY_MATRIX.csv"
OUT_SCOPE = f"{OUT_DIR}/V19_18_V20_CLEANUP_CANDIDATE_SCOPE.csv"
OUT_FREEZE = f"{OUT_DIR}/V19_18_CONTRACT_FREEZE_REQUIREMENTS.csv"
OUT_RISK = f"{OUT_DIR}/V19_18_REMAINING_BLOCKERS_AND_RISKS.csv"
OUT_PLAN = f"{OUT_DIR}/V19_18_SAFE_NEXT_STAGE_PLAN.csv"
OUT_NEXT = f"{OUT_DIR}/V19_18_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_18_HISTORICAL_INPUT_BACKFILL_DECISION_OR_V20_CLEANUP_PLAN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_HISTORICAL_INPUT_BACKFILL_DECISION_OR_V20_CLEANUP_PLAN.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_18_READ_FIRST.txt"

NEXT_STEP = "V19.19_V20_CLEANUP_AND_CONTRACT_FREEZE_PLAN"

REQ = {
    "read_first": "outputs/v19/ops/V19_17_READ_FIRST.txt",
    "matrix": "outputs/v19/replay/V19_17_RECOMPUTE_INPUT_READINESS_MATRIX.csv",
    "deps": "outputs/v19/replay/V19_17_LINEAGE_DEPENDENCY_SUMMARY.csv",
    "blockers": "outputs/v19/replay/V19_17_RECOMPUTE_DRY_RUN_BLOCKERS.csv",
    "decision": "outputs/v19/replay/V19_17_RECOMPUTE_DRY_RUN_DECISION.csv",
    "next": "outputs/v19/replay/V19_17_NEXT_STEP_DECISION_SUMMARY.csv",
}

PROTECTED = [
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
]

FALSE_FLAGS = [
    "RECOMPUTE_DRY_RUN_EXECUTED",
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
    missing = [rel for rel in REQ.values() if not (root / rel).exists()]
    rf17 = read_kv(root / REQ["read_first"])
    matrix_rows, _, matrix_status = read_csv(root / REQ["matrix"])
    dep_rows, _, dep_status = read_csv(root / REQ["deps"])
    blocker_rows17, _, blocker_status = read_csv(root / REQ["blockers"])
    decision17_rows, _, decision_status = read_csv(root / REQ["decision"])
    next17_rows, _, next_status = read_csv(root / REQ["next"])

    status_ok = clean(rf17.get("STATUS")).upper() in {"WARN", "WARN_ACCEPTED_NO_PATCH_NEEDED", "PASS_WITH_WARNINGS"}
    false_flags_ok = all(clean(rf17.get(k)).upper() == "FALSE" for k in FALSE_FLAGS)
    readiness_false = (
        clean(rf17.get("RECOMPUTE_DRY_RUN_READY")).upper() == "FALSE"
        and clean(rf17.get("POINT_IN_TIME_RECOMPUTE_READY")).upper() == "FALSE"
        and clean(rf17.get("CRITICAL_LINEAGE_INPUTS_READY")).upper() == "FALSE"
    )
    prior_decision = clean(decision17_rows[0].get("final_decision")) if decision17_rows else ""
    decision_blocked = prior_decision == "RECOMPUTE_DRY_RUN_NOT_READY"
    inputs_ok = (
        not missing
        and all(s == "OK" for s in [matrix_status, dep_status, blocker_status, decision_status, next_status])
        and status_ok
        and false_flags_ok
        and readiness_false
        and decision_blocked
    )

    protected_after = {p: sha256(root / p) for p in PROTECTED}

    critical_groups = {
        "FACTOR_SOURCE_HISTORY",
        "SCORE_COMPONENT_HISTORY",
        "FORMULA_WEIGHT_VERSION_LINEAGE",
        "SOURCE_QUALITY_HISTORY",
        "EXCLUSION_ELIGIBILITY_LINEAGE",
    }
    broad_lineage_gaps = sum(1 for r in matrix_rows if clean(r.get("input_group")) in critical_groups and clean(r.get("usable_now")).upper() == "FALSE")
    v20_cleanup = broad_lineage_gaps >= 3
    contract_freeze = bool(inputs_ok and v20_cleanup)
    should_prepare_backfill_plan = not v20_cleanup and inputs_ok
    final_decision = "V20_CLEANUP_AND_CONTRACT_FREEZE_RECOMMENDED" if v20_cleanup else "V19_BACKFILL_PLANNING_ONLY_RECOMMENDED"

    decision_rows = [
        {
            "decision_id": "HIB_DECISION_001",
            "v19_17_status": clean(rf17.get("STATUS")),
            "recompute_dry_run_ready": "FALSE",
            "critical_lineage_inputs_ready": "FALSE",
            "historical_backfill_executable_now": "FALSE",
            "should_execute_backfill_now": "FALSE",
            "should_prepare_backfill_plan": b(should_prepare_backfill_plan),
            "should_enter_v20_cleanup_plan": b(v20_cleanup),
            "should_freeze_v19_contracts": b(contract_freeze),
            "final_decision": final_decision,
            "decision_reason": "V19.12-V19.16 critical lineage gaps are too broad for safe V19 backfill execution",
            "next_recommended_step": NEXT_STEP,
        }
    ]

    feasibility = [
        ("FACTOR_SOURCE_HISTORY", "BLOCKED", "V19.12", "FALSE", "FALSE", "TRUE", "TRUE", "TRUE", "TRUE", "P0", "V20 schema/backfill contract redesign", "no safe factor source history"),
        ("SCORE_COMPONENT_HISTORY", "BLOCKED", "V19.13", "FALSE", "FALSE", "TRUE", "TRUE", "TRUE", "TRUE", "P0", "V20 schema/backfill contract redesign", "no safe score component history"),
        ("FORMULA_WEIGHT_VERSION_LINEAGE", "BLOCKED", "V19.14", "FALSE", "FALSE", "TRUE", "FALSE", "TRUE", "TRUE", "P0", "V20 effective-date lineage contract", "no safe formula/weight/version lineage"),
        ("SOURCE_QUALITY_HISTORY", "BLOCKED", "V19.15", "FALSE", "FALSE", "TRUE", "FALSE", "TRUE", "TRUE", "P1", "V20 source quality history contract", "no safe source quality history"),
        ("EXCLUSION_ELIGIBILITY_LINEAGE", "BLOCKED", "V19.16", "FALSE", "FALSE", "TRUE", "TRUE", "TRUE", "TRUE", "P0", "V20 eligibility lineage contract", "no safe exclusion/eligibility lineage"),
        ("PRICE_HISTORY_UP_TO_AS_OF", "PARTIAL_REVIEW_REQUIRED", "V19.6/V19.10", "PARTIAL", "FALSE", "TRUE", "FALSE", "TRUE", "TRUE", "P1", "retain as supporting input only", "price alone cannot authorize recompute"),
        ("TICKER_UNIVERSE_AS_OF", "PARTIAL_REVIEW_REQUIRED", "V19.6/V19.10", "PARTIAL", "FALSE", "TRUE", "FALSE", "TRUE", "TRUE", "P0", "merge into V20 eligibility contract", "universe lacks complete eligibility lineage"),
        ("AS_OF_CALENDAR", "DESIGN_ONLY", "V19.3/V19.4/V19.7", "PARTIAL", "FALSE", "TRUE", "FALSE", "TRUE", "FALSE", "P1", "freeze calendar contract before execution", "calendar cannot compensate for missing lineage"),
        ("CURRENT_ALIASES_REFERENCE_ONLY", "REFERENCE_ONLY", "V18_CURRENT", "FALSE", "FALSE", "TRUE", "FALSE", "FALSE", "FALSE", "P0", "preserve protected baseline; do not use as history", "current aliases are not historical truth"),
    ]
    feasibility_rows = [
        {
            "input_group": g,
            "current_status": status,
            "source_stage": stage,
            "backfill_feasible_in_v19": feasible,
            "backfill_execution_allowed_now": allowed,
            "needs_manual_review": manual,
            "needs_external_historical_source": external,
            "needs_schema_contract": schema,
            "needs_effective_date_lineage": effective,
            "priority": priority,
            "recommended_treatment": treatment,
            "blocked_reason": reason,
        }
        for g, status, stage, feasible, allowed, manual, external, schema, effective, priority, treatment, reason in feasibility
    ]

    scope_items = [
        ("V20_SCOPE_001", "artifact_consolidation", "consolidate V19 replay/readiness artifacts", "reduce contract drift", "P1", "FALSE", NEXT_STEP),
        ("V20_SCOPE_002", "protected_baseline", "freeze V18 protected baselines", "preserve current aliases", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_003", "blocked_readiness", "freeze V19 blocked-readiness contracts", "make blocked state auditable", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_004", "paths", "normalize output path conventions", "avoid contract mismatch", "P1", "FALSE", NEXT_STEP),
        ("V20_SCOPE_005", "read_first", "normalize READ_FIRST safety flags", "standardize gate review", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_006", "snapshot_separation", "separate current-snapshot artifacts from historical-as-of artifacts", "prevent leakage", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_007", "ingestion_contract", "define future historical source ingestion contract", "safe backfill prerequisite", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_008", "factor_source_schema", "define future factor source history schema", "blocked V19.12 prerequisite", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_009", "score_component_schema", "define future score component history schema", "blocked V19.13 prerequisite", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_010", "formula_weight_schema", "define formula/weight/version effective-date schema", "blocked V19.14 prerequisite", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_011", "source_quality_schema", "define source quality history schema", "blocked V19.15 prerequisite", "P1", "FALSE", NEXT_STEP),
        ("V20_SCOPE_012", "eligibility_schema", "define exclusion/eligibility lineage schema", "blocked V19.16 prerequisite", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_013", "validation_harness", "define no-future-data validation harness", "execution gate prerequisite", "P0", "FALSE", NEXT_STEP),
        ("V20_SCOPE_014", "execution_disabled", "keep recompute/replay/evidence/dynamic weights disabled until V20 contract review", "preserve safety boundary", "P0", "FALSE", NEXT_STEP),
    ]
    scope_rows = [
        {
            "scope_id": sid,
            "scope_area": area,
            "description": desc,
            "reason": reason,
            "priority": priority,
            "execution_allowed_in_v19_18": allowed,
            "recommended_stage": stage,
        }
        for sid, area, desc, reason, priority, allowed, stage in scope_items
    ]

    freeze_items = [
        "PRESERVE_PROTECTED_V18_HASHES",
        "PRESERVE_V19_12_V19_17_BLOCKED_STATE_EVIDENCE",
        "FREEZE_CURRENT_READ_FIRST_SAFETY_FLAG_VOCABULARY",
        "FREEZE_OUTPUT_PATH_NAME_CONVENTIONS",
        "REQUIRE_EXACT_ARTIFACT_CONTRACTS_FOR_FUTURE_STAGES",
        "REQUIRE_HISTORICAL_AS_OF_PROOF_BEFORE_RECOMPUTE",
        "REQUIRE_NO_CURRENT_ALIAS_LEAKAGE",
        "REQUIRE_NO_PRICE_ONLY_RECONSTRUCTION_OF_RANKED_TOP20_ELIGIBILITY",
        "REQUIRE_FORBIDDEN_OUTPUT_SCAN_BEFORE_ACCEPTANCE",
        "REQUIRE_FORMAL_REVIEW_BEFORE_EXECUTION_STAGE_TRANSITION",
    ]
    freeze_rows = [
        {
            "requirement_id": f"FREEZE_{i:03d}",
            "requirement_name": item,
            "required_for_v20_cleanup": "TRUE",
            "execution_allowed_in_v19_18": "FALSE",
            "notes": "",
        }
        for i, item in enumerate(freeze_items, start=1)
    ]

    risk_items = [
        "NO_SAFE_FACTOR_SOURCE_HISTORY",
        "NO_SAFE_SCORE_COMPONENT_HISTORY",
        "NO_SAFE_FORMULA_WEIGHT_VERSION_LINEAGE",
        "NO_SAFE_SOURCE_QUALITY_HISTORY",
        "NO_SAFE_EXCLUSION_ELIGIBILITY_LINEAGE",
        "CURRENT_SNAPSHOT_LEAKAGE_RISK",
        "CURRENT_ALIASES_REFERENCE_ONLY",
        "PRICE_ONLY_RECONSTRUCTION_BLOCKED",
        "REPORT_ONLY_REFERENCES_BLOCKED",
        "MISSING_EFFECTIVE_AS_OF_LINEAGE",
        "INSUFFICIENT_HISTORICAL_SOURCE_CONTRACTS",
        "RECOMPUTE_REPLAY_EVIDENCE_DYNAMIC_WEIGHTS_DISABLED",
        "BROKER_ORDER_TRADING_DISABLED",
        "PERFORMANCE_CLAIMS_DISABLED",
    ]
    risk_rows = [
        {
            "risk_id": f"RISK_{i:03d}",
            "risk_name": item,
            "severity": "HIGH",
            "blocks_backfill_execution": "TRUE",
            "blocks_recompute_execution": "TRUE",
            "recommended_resolution": "address in V20 cleanup/contract freeze planning",
        }
        for i, item in enumerate(risk_items, start=1)
    ]

    safe_plan_rows = [
        {
            "plan_id": "SAFE_NEXT_001",
            "recommended_stage": NEXT_STEP,
            "actual_recompute_allowed": "FALSE",
            "replay_execution_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_weighting_allowed": "FALSE",
            "simulated_buy_sell_allowed": "FALSE",
            "trading_allowed": "FALSE",
            "performance_backtest_outputs_allowed": "FALSE",
            "rationale": "V19 reached stable blocked-readiness boundary; move to cleanup and contract freeze planning",
        }
    ]

    next_rows = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "v19_17_not_ready": "TRUE",
            "v19_18_decision": final_decision,
            "continue_v19_patching": "TRUE",
            "transition_to_v20_cleanup": b(v20_cleanup),
            "next_recommended_stage": NEXT_STEP,
            "historical_backfill_executed": "FALSE",
            "historical_backfill_authorized": "FALSE",
            "recompute_dry_run_ready": "FALSE",
            "critical_lineage_inputs_ready": "FALSE",
            "execution_result_flags_false": "TRUE",
        }
    ]

    write_csv(root / OUT_DECISION, decision_rows, ["decision_id", "v19_17_status", "recompute_dry_run_ready", "critical_lineage_inputs_ready", "historical_backfill_executable_now", "should_execute_backfill_now", "should_prepare_backfill_plan", "should_enter_v20_cleanup_plan", "should_freeze_v19_contracts", "final_decision", "decision_reason", "next_recommended_step"])
    write_csv(root / OUT_FEAS, feasibility_rows, ["input_group", "current_status", "source_stage", "backfill_feasible_in_v19", "backfill_execution_allowed_now", "needs_manual_review", "needs_external_historical_source", "needs_schema_contract", "needs_effective_date_lineage", "priority", "recommended_treatment", "blocked_reason"])
    write_csv(root / OUT_SCOPE, scope_rows, ["scope_id", "scope_area", "description", "reason", "priority", "execution_allowed_in_v19_18", "recommended_stage"])
    write_csv(root / OUT_FREEZE, freeze_rows, ["requirement_id", "requirement_name", "required_for_v20_cleanup", "execution_allowed_in_v19_18", "notes"])
    write_csv(root / OUT_RISK, risk_rows, ["risk_id", "risk_name", "severity", "blocks_backfill_execution", "blocks_recompute_execution", "recommended_resolution"])
    write_csv(root / OUT_PLAN, safe_plan_rows, ["plan_id", "recommended_stage", "actual_recompute_allowed", "replay_execution_allowed", "factor_evidence_allowed", "dynamic_weighting_allowed", "simulated_buy_sell_allowed", "trading_allowed", "performance_backtest_outputs_allowed", "rationale"])
    write_csv(root / OUT_NEXT, next_rows, ["current_patch", "status", "v19_17_not_ready", "v19_18_decision", "continue_v19_patching", "transition_to_v20_cleanup", "next_recommended_stage", "historical_backfill_executed", "historical_backfill_authorized", "recompute_dry_run_ready", "critical_lineage_inputs_ready", "execution_result_flags_false"])

    report = "\n".join(
        [
            "# V19.18 Historical Input Backfill Decision or V20 Cleanup Plan Report",
            "",
            "## Scope",
            "- V19.18 is reporting/decision/planning/design only.",
            "- No historical backfill, recompute, replay, ranking, top20 selection, evidence, trading, or performance outputs are created.",
            "",
            "## Decision",
            f"- Final decision: `{final_decision}`.",
            "- Historical backfill executable now: `FALSE`.",
            "- Historical backfill authorized now: `FALSE`.",
            "- V20 cleanup recommended: `TRUE`.",
            "- Contract freeze recommended: `TRUE`.",
            "",
            "## Why Recompute Remains Blocked",
            "- V19.12-V19.16 critical historical lineage inputs remain blocked-only.",
            "- V19.17 concluded recompute dry run and point-in-time recompute are not ready.",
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
        "DECISION_ONLY: TRUE",
        "PLANNING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "HISTORICAL_BACKFILL_EXECUTED: FALSE",
        "HISTORICAL_BACKFILL_AUTHORIZED: FALSE",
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
        "RECOMPUTE_DRY_RUN_READY: FALSE",
        "CRITICAL_LINEAGE_INPUTS_READY: FALSE",
        f"V20_CLEANUP_RECOMMENDED: {b(v20_cleanup)}",
        f"CONTRACT_FREEZE_RECOMMENDED: {b(contract_freeze)}",
        f"PROTECTED_TOP20_HASH: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_RANKED_HASH: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_ACTION_PACKET_HASH: {protected_after[PROTECTED[2]]}",
        f"NEXT_RECOMMENDED_STEP: {NEXT_STEP}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print("STATUS: WARN")
    print("HISTORICAL_BACKFILL_EXECUTED: FALSE")
    print("HISTORICAL_BACKFILL_AUTHORIZED: FALSE")
    print(f"V20_CLEANUP_RECOMMENDED: {b(v20_cleanup)}")
    print(f"CONTRACT_FREEZE_RECOMMENDED: {b(contract_freeze)}")
    print(f"FINAL_DECISION: {final_decision}")
    print(f"NEXT_RECOMMENDED_STEP: {NEXT_STEP}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="V19.18 historical input backfill decision or V20 cleanup plan")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
