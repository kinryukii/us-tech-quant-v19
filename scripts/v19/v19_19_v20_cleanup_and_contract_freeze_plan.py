from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.19"
PATCH_NAME = "V20_CLEANUP_AND_CONTRACT_FREEZE_PLAN"

OUT_DIR = "outputs/v19/replay"
OUT_DECISION = f"{OUT_DIR}/V19_19_V20_CLEANUP_AND_CONTRACT_FREEZE_DECISION.csv"
OUT_FREEZE_MANIFEST = f"{OUT_DIR}/V19_19_V19_CONTRACT_FREEZE_MANIFEST.csv"
OUT_PROTECTED = f"{OUT_DIR}/V19_19_PROTECTED_BASELINE_FREEZE_MANIFEST.csv"
OUT_SCOPE = f"{OUT_DIR}/V19_19_V20_CLEANUP_SCOPE_PLAN.csv"
OUT_SEPARATION = f"{OUT_DIR}/V19_19_CURRENT_VS_HISTORICAL_SEPARATION_PLAN.csv"
OUT_SCHEMA = f"{OUT_DIR}/V19_19_FUTURE_V20_SCHEMA_CONTRACT_PLAN.csv"
OUT_FORBIDDEN = f"{OUT_DIR}/V19_19_FORBIDDEN_EXECUTION_BOUNDARY.csv"
OUT_NEXT = f"{OUT_DIR}/V19_19_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_19_V20_CLEANUP_AND_CONTRACT_FREEZE_PLAN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_V20_CLEANUP_AND_CONTRACT_FREEZE_PLAN.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_19_READ_FIRST.txt"

NEXT_STEP = "V20_0_CLEANUP_AND_HISTORICAL_CONTRACT_REDESIGN"
FINAL_DECISION = "V19_CONTRACT_FREEZE_PLAN_COMPLETE"

REQ = {
    "read_first": "outputs/v19/ops/V19_18_READ_FIRST.txt",
    "decision": "outputs/v19/replay/V19_18_HISTORICAL_INPUT_BACKFILL_DECISION.csv",
    "feasibility": "outputs/v19/replay/V19_18_BACKFILL_FEASIBILITY_MATRIX.csv",
    "scope": "outputs/v19/replay/V19_18_V20_CLEANUP_CANDIDATE_SCOPE.csv",
    "freeze": "outputs/v19/replay/V19_18_CONTRACT_FREEZE_REQUIREMENTS.csv",
    "risks": "outputs/v19/replay/V19_18_REMAINING_BLOCKERS_AND_RISKS.csv",
    "safe_plan": "outputs/v19/replay/V19_18_SAFE_NEXT_STAGE_PLAN.csv",
    "next": "outputs/v19/replay/V19_18_NEXT_STEP_DECISION_SUMMARY.csv",
}

PROTECTED = [
    ("V18_TOP20", "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv", "3DF88113F5392F4B8934E7A031265572BE52F4686C33DD48BD79F4258BA3E756"),
    ("V18_RANKED", "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv", "3BDDAB2AECC28A463700F30F2C0EFC59B5378AEF827AAF2C68CE1BE8B02D579A"),
    ("V18_ACTION_PACKET", "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv", "10B8E78313AB76E2190AC22B9F5C7901C6857B286A9A6487EFD68A24B29B8282"),
]

FALSE_FLAGS = [
    "HISTORICAL_BACKFILL_EXECUTED",
    "HISTORICAL_BACKFILL_AUTHORIZED",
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


def validate_v19_18(root: Path) -> tuple[bool, dict[str, str], dict[str, str], list[str]]:
    missing = [rel for rel in REQ.values() if not (root / rel).exists()]
    rf18 = read_kv(root / REQ["read_first"])
    decision_rows, _, decision_status = read_csv(root / REQ["decision"])
    csv_statuses = [read_csv(root / rel)[2] for key, rel in REQ.items() if key not in {"read_first", "decision"}]
    decision = decision_rows[0] if decision_rows else {}

    status_ok = clean(rf18.get("STATUS")).upper() in {"WARN", "WARN_ACCEPTED_NO_PATCH_NEEDED", "PASS_WITH_WARNINGS"}
    false_flags_ok = all(clean(rf18.get(k)).upper() == "FALSE" for k in FALSE_FLAGS)
    readiness_ok = (
        clean(rf18.get("RECOMPUTE_DRY_RUN_READY")).upper() == "FALSE"
        and clean(rf18.get("CRITICAL_LINEAGE_INPUTS_READY")).upper() == "FALSE"
        and clean(rf18.get("V20_CLEANUP_RECOMMENDED")).upper() == "TRUE"
        and clean(rf18.get("CONTRACT_FREEZE_RECOMMENDED")).upper() == "TRUE"
    )
    decision_ok = (
        clean(decision.get("final_decision")) == "V20_CLEANUP_AND_CONTRACT_FREEZE_RECOMMENDED"
        and clean(decision.get("historical_backfill_executable_now")).upper() == "FALSE"
        and clean(decision.get("should_execute_backfill_now")).upper() == "FALSE"
        and clean(decision.get("should_enter_v20_cleanup_plan")).upper() == "TRUE"
        and clean(decision.get("should_freeze_v19_contracts")).upper() == "TRUE"
    )
    csvs_ok = decision_status == "OK" and all(s == "OK" for s in csv_statuses)
    return not missing and status_ok and false_flags_ok and readiness_ok and decision_ok and csvs_ok, rf18, decision, missing


def build_outputs(root: Path) -> dict[str, str]:
    inputs_ok, rf18, decision18, missing = validate_v19_18(root)
    protected_hashes = {name: sha256(root / rel) for name, rel, _ in PROTECTED}

    decision_rows = [
        {
            "decision_id": "V19_19_DECISION_001",
            "v19_18_status": clean(rf18.get("STATUS")) or "MISSING",
            "v19_18_final_decision": clean(decision18.get("final_decision")) or "MISSING",
            "v20_cleanup_plan_created": "TRUE",
            "contract_freeze_plan_created": "TRUE",
            "v20_cleanup_executed": "FALSE",
            "v19_contracts_frozen_as_plan": "TRUE",
            "execution_allowed_now": "FALSE",
            "historical_backfill_authorized": "FALSE",
            "recompute_authorized": "FALSE",
            "replay_authorized": "FALSE",
            "factor_evidence_authorized": "FALSE",
            "dynamic_weights_authorized": "FALSE",
            "trading_authorized": "FALSE",
            "performance_claims_authorized": "FALSE",
            "final_decision": FINAL_DECISION if inputs_ok else "V19_19_BLOCKED_BY_PRIOR_INPUT_VALIDATION",
            "decision_reason": "V19.18 accepted V20 cleanup and contract freeze; V19.19 creates plans only and authorizes no execution" if inputs_ok else "V19.18 input validation failed; no execution plan authorized",
            "next_recommended_step": NEXT_STEP,
        }
    ]

    contract_entries = [
        ("V19_FREEZE_001", "factor source history blocked contract", "V19.12", "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_MINIMAL_SCAFFOLD.csv", "V19.12 found no safe usable factor source history"),
        ("V19_FREEZE_002", "score component history blocked contract", "V19.13", "outputs/v19/replay/V19_13_SCORE_COMPONENT_HISTORY_MINIMAL_SCAFFOLD.csv", "V19.13 found no safe usable score component history"),
        ("V19_FREEZE_003", "formula weight version lineage blocked contract", "V19.14", "outputs/v19/replay/V19_14_FORMULA_WEIGHT_VERSION_MINIMAL_SCAFFOLD.csv", "V19.14 found no safe usable formula/weight/version lineage"),
        ("V19_FREEZE_004", "source quality history blocked contract", "V19.15", "outputs/v19/replay/V19_15_SOURCE_QUALITY_HISTORY_MINIMAL_SCAFFOLD.csv", "V19.15 found no safe usable source quality history"),
        ("V19_FREEZE_005", "exclusion eligibility lineage blocked contract", "V19.16", "outputs/v19/replay/V19_16_EXCLUSION_ELIGIBILITY_MINIMAL_SCAFFOLD.csv", "V19.16 found no safe usable exclusion/eligibility lineage"),
        ("V19_FREEZE_006", "recompute dry-run readiness decision", "V19.17", "outputs/v19/replay/V19_17_RECOMPUTE_DRY_RUN_DECISION.csv", "V19.17 concluded recompute dry run is not ready"),
        ("V19_FREEZE_007", "historical input backfill and V20 cleanup decision", "V19.18", "outputs/v19/replay/V19_18_HISTORICAL_INPUT_BACKFILL_DECISION.csv", "V19.18 recommended V20 cleanup and contract freeze"),
        ("V19_FREEZE_008", "READ_FIRST safety flag vocabulary", "V19.12-V19.19", "outputs/v19/ops", "freeze planning-only and false execution flag vocabulary"),
        ("V19_FREEZE_009", "output path and name conventions", "V19.12-V19.19", "outputs/v19/replay", "freeze exact artifact contract paths"),
        ("V19_FREEZE_010", "read_center CURRENT aliases", "V19.12-V19.19", "outputs/v19/read_center", "current aliases remain reports/reference only"),
        ("V19_FREEZE_011", "forbidden output scan requirements", "V19.12-V19.19", "outputs/v19/replay", "forbidden scans required before acceptance"),
        ("V19_FREEZE_012", "protected hash verification requirements", "V18 protected baselines", "outputs/v18", "protected V18 hashes must remain unchanged"),
    ]
    freeze_manifest_rows = [
        {
            "freeze_id": fid,
            "contract_area": area,
            "source_stage": stage,
            "artifact_path": path,
            "freeze_status": "FROZEN_AS_V19_PLANNING_CONTRACT",
            "execution_allowed": "FALSE",
            "mutation_allowed": "FALSE",
            "reason": reason,
        }
        for fid, area, stage, path, reason in contract_entries
    ]

    protected_rows = [
        {
            "baseline_id": name,
            "protected_alias_path": rel,
            "expected_sha256": expected,
            "observed_sha256": protected_hashes[name],
            "hash_matches_expected": b(protected_hashes[name] == expected),
            "freeze_purpose": "preserve V18 protected current baseline during V19/V20 planning",
            "mutation_policy": "NO_MUTATION_WITHOUT_FUTURE_FORMAL_APPROVAL",
            "verification_requirement": "verify hash before and after any future migration or execution-stage review",
        }
        for name, rel, expected in PROTECTED
    ]

    scope_items = [
        ("V20_SCOPE_001", "artifact_consolidation", "V20_0", "consolidate V19 replay/readiness artifacts", "contract drift and duplicate artifacts", "V19.19 freeze manifest"),
        ("V20_SCOPE_002", "path_name_conventions", "V20_0", "normalize output path/name conventions", "contract mismatch risk", "V19.19 freeze manifest"),
        ("V20_SCOPE_003", "read_first_flags", "V20_0", "normalize READ_FIRST safety flags", "review ambiguity", "V19.12-V19.19 READ_FIRST files"),
        ("V20_SCOPE_004", "current_historical_separation", "V20_0", "separate current snapshot artifacts from historical-as-of artifacts", "as-of leakage", "V19.19 separation plan"),
        ("V20_SCOPE_005", "historical_ingestion_contract", "V20_0", "design historical source ingestion contract", "unsafe backfill inputs", "V19.18 blockers"),
        ("V20_SCOPE_006", "factor_source_history_schema", "V20_0", "design factor source history schema", "V19.12 blocker remains", "V19.12 blocked contract"),
        ("V20_SCOPE_007", "score_component_history_schema", "V20_0", "design score component history schema", "V19.13 blocker remains", "V19.13 blocked contract"),
        ("V20_SCOPE_008", "formula_weight_version_schema", "V20_0", "design formula/weight/version effective-date schema", "V19.14 blocker remains", "V19.14 blocked contract"),
        ("V20_SCOPE_009", "source_quality_history_schema", "V20_0", "design source quality history schema", "V19.15 blocker remains", "V19.15 blocked contract"),
        ("V20_SCOPE_010", "exclusion_eligibility_schema", "V20_0", "design exclusion/eligibility lineage schema", "V19.16 blocker remains", "V19.16 blocked contract"),
        ("V20_SCOPE_011", "no_future_data_validation", "V20_0", "design no-future-data validation harness", "future leakage risk", "all V19 blockers"),
        ("V20_SCOPE_012", "promotion_gates", "V20_0", "define formal promotion gates from planning to execution", "execution boundary ambiguity", "forbidden boundary"),
        ("V20_SCOPE_013", "execution_disabled", "V20_0", "keep recompute/replay/evidence/dynamic weights/trading disabled until V20 formal contract review", "unsafe premature execution", "forbidden boundary"),
    ]
    scope_rows = [
        {
            "scope_id": sid,
            "scope_area": area,
            "planned_stage": stage,
            "purpose": purpose,
            "v19_19_execution_allowed": "FALSE",
            "risk_if_skipped": risk,
            "dependency": dep,
        }
        for sid, area, stage, purpose, risk, dep in scope_items
    ]

    separation_rules = [
        ("SEP_001", "current aliases are baseline/reference only", "current_snapshot", "historical_as_of", "current aliases cannot be promoted to history"),
        ("SEP_002", "current ranked/top20 are not historical truth", "current_snapshot", "ranked_history", "ranked/top20 history requires as-of proof"),
        ("SEP_003", "current source registry is not source quality history", "current_registry", "source_quality_history", "registry lacks historical effective dates"),
        ("SEP_004", "current formula/code references are not historical formula lineage", "current_code", "formula_weight_version_lineage", "code-only references lack effective-date proof"),
        ("SEP_005", "price history alone cannot reconstruct ranked/top20/eligibility", "price_history", "ranked_top20_eligibility", "price-only reconstruction is blocked"),
        ("SEP_006", "report-only references require manual review", "report_only", "validated_source", "reports are not promoted without lineage proof"),
        ("SEP_007", "future historical artifacts must include as_of/effective-date proof", "future_historical", "validated_history", "as-of/effective-date proof is mandatory"),
        ("SEP_008", "future V20 ingestion must label current_snapshot vs historical_as_of", "future_ingestion", "historical_contract", "explicit labels prevent leakage"),
    ]
    separation_rows = [
        {
            "rule_id": rid,
            "separation_rule": rule,
            "current_artifact_treatment": current,
            "historical_artifact_requirement": hist,
            "reason": reason,
            "execution_allowed_in_v19_19": "FALSE",
        }
        for rid, rule, current, hist, reason in separation_rules
    ]

    schema_items = [
        ("HISTORICAL_SOURCE_INGESTION_CONTRACT", "source_id,ticker,as_of_date", "as_of_date,ingested_at", "source_path,source_type,lineage_id", "current_alias_as_history", "formal ingestion contract review"),
        ("FACTOR_SOURCE_HISTORY_SCHEMA", "ticker,factor_name,as_of_date", "as_of_date,source_effective_date", "source_id,field_name,raw_value,normalized_value", "modified_timestamp_as_as_of", "factor source history validation"),
        ("SCORE_COMPONENT_HISTORY_SCHEMA", "ticker,component_name,as_of_date", "as_of_date,component_effective_date", "score_value,component_formula_id,input_lineage_id", "current_score_snapshot_as_history", "score component history validation"),
        ("FORMULA_WEIGHT_VERSION_LINEAGE_SCHEMA", "formula_id,version_id,effective_date", "effective_date,retired_date", "formula_terms,weights,normalization_rule", "dynamic_weights_without_review", "formula/weight/version lineage validation"),
        ("SOURCE_QUALITY_HISTORY_SCHEMA", "source_id,quality_metric,as_of_date", "as_of_date,effective_date", "freshness,availability,policy_status,lineage_id", "source_quality_for_factor_evidence", "source quality history validation"),
        ("EXCLUSION_ELIGIBILITY_LINEAGE_SCHEMA", "ticker,rule_id,as_of_date", "as_of_date,effective_date", "eligibility_status,exclusion_reason,universe_id", "price_only_eligibility_reconstruction", "exclusion/eligibility validation"),
        ("AS_OF_CALENDAR_SCHEMA", "as_of_date,calendar_id", "as_of_date", "market_session,holiday_flag,cutoff_time", "calendar_as_recompute_authorization", "calendar validation"),
        ("NO_FUTURE_DATA_VALIDATION_SCHEMA", "artifact_id,as_of_date", "as_of_date,validation_run_date", "source_cutoff,max_source_date,violation_count", "post_as_of_source_usage", "no-future-data gate"),
        ("RECOMPUTE_DRY_RUN_GATE_SCHEMA", "gate_id,as_of_date", "as_of_date,review_date", "all_lineage_ready,protected_hashes_ok,forbidden_scan_ok", "execution_before_formal_review", "formal dry-run gate review"),
    ]
    schema_rows = [
        {
            "schema_group": group,
            "required_primary_keys": keys,
            "required_dates": dates,
            "required_lineage_fields": lineage,
            "prohibited_fields_or_usage": prohibited,
            "validation_gate": gate,
            "execution_allowed_before_formal_review": "FALSE",
        }
        for group, keys, dates, lineage, prohibited, gate in schema_items
    ]

    forbidden_items = [
        ("historical input backfill execution", "V20 formal execution-stage approval", "formal backfill contract and review", "V19.19 is plan-only"),
        ("point-in-time recompute execution", "all lineage inputs safe and V20 gate approved", "formal recompute dry-run review", "critical lineage inputs remain blocked"),
        ("historical ranked/top20 creation", "point-in-time recompute approved", "ranked/top20 contract review", "would create result-bearing artifacts"),
        ("replay feature matrix creation", "safe historical input contract", "replay contract review", "replay is disabled"),
        ("forward return calculation", "future evidence stage approval", "returns/evidence review", "performance-related output is forbidden"),
        ("factor evidence generation", "future evidence stage approval", "factor evidence review", "evidence is disabled"),
        ("dynamic weighting", "future dynamic weight approval", "dynamic weighting review", "dynamic weights are disabled"),
        ("simulated buy/sell", "future simulation approval", "simulation review", "simulated decisions are disabled"),
        ("official recommendation", "future recommendation approval", "recommendation review", "official recommendations are disabled"),
        ("broker/order/trading", "explicit future trading authorization", "broker/order/trading review", "trading is disabled"),
        ("portfolio backtest", "future backtest approval", "backtest review", "backtest outputs are disabled"),
        ("performance claims", "future performance review", "performance claim review", "performance claims are disabled"),
    ]
    forbidden_rows = [
        {
            "forbidden_area": area,
            "forbidden_in_v19_19": "TRUE",
            "allowed_only_after": allowed_after,
            "required_review_before_enablement": review,
            "reason": reason,
        }
        for area, allowed_after, review, reason in forbidden_items
    ]

    next_rows = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "v19_18_accepted_decision": clean(decision18.get("final_decision")) or "MISSING",
            "v19_19_freeze_cleanup_plan_completed": b(inputs_ok),
            "v19_contracts_frozen_as_planning_contracts": "TRUE",
            "v20_cleanup_recommended": "TRUE",
            "next_recommended_stage": NEXT_STEP,
            "v20_cleanup_executed": "FALSE",
            "historical_backfill_executed": "FALSE",
            "recompute_authorized": "FALSE",
            "execution_result_flags_false": "TRUE",
        }
    ]

    write_csv(root / OUT_DECISION, decision_rows, ["decision_id", "v19_18_status", "v19_18_final_decision", "v20_cleanup_plan_created", "contract_freeze_plan_created", "v20_cleanup_executed", "v19_contracts_frozen_as_plan", "execution_allowed_now", "historical_backfill_authorized", "recompute_authorized", "replay_authorized", "factor_evidence_authorized", "dynamic_weights_authorized", "trading_authorized", "performance_claims_authorized", "final_decision", "decision_reason", "next_recommended_step"])
    write_csv(root / OUT_FREEZE_MANIFEST, freeze_manifest_rows, ["freeze_id", "contract_area", "source_stage", "artifact_path", "freeze_status", "execution_allowed", "mutation_allowed", "reason"])
    write_csv(root / OUT_PROTECTED, protected_rows, ["baseline_id", "protected_alias_path", "expected_sha256", "observed_sha256", "hash_matches_expected", "freeze_purpose", "mutation_policy", "verification_requirement"])
    write_csv(root / OUT_SCOPE, scope_rows, ["scope_id", "scope_area", "planned_stage", "purpose", "v19_19_execution_allowed", "risk_if_skipped", "dependency"])
    write_csv(root / OUT_SEPARATION, separation_rows, ["rule_id", "separation_rule", "current_artifact_treatment", "historical_artifact_requirement", "reason", "execution_allowed_in_v19_19"])
    write_csv(root / OUT_SCHEMA, schema_rows, ["schema_group", "required_primary_keys", "required_dates", "required_lineage_fields", "prohibited_fields_or_usage", "validation_gate", "execution_allowed_before_formal_review"])
    write_csv(root / OUT_FORBIDDEN, forbidden_rows, ["forbidden_area", "forbidden_in_v19_19", "allowed_only_after", "required_review_before_enablement", "reason"])
    write_csv(root / OUT_NEXT, next_rows, ["current_patch", "status", "v19_18_accepted_decision", "v19_19_freeze_cleanup_plan_completed", "v19_contracts_frozen_as_planning_contracts", "v20_cleanup_recommended", "next_recommended_stage", "v20_cleanup_executed", "historical_backfill_executed", "recompute_authorized", "execution_result_flags_false"])

    report = "\n".join(
        [
            "# V19.19 V20 Cleanup and Contract Freeze Plan Report",
            "",
            "## Scope",
            "- V19.19 is reporting/planning/design only.",
            "- V20 cleanup was planned but not executed.",
            "- V19 contracts are frozen as planning contracts only.",
            "- No historical backfill, recompute, replay, ranking, top20, evidence, trading, or performance output was created.",
            "",
            "## Decision",
            f"- Final decision: `{FINAL_DECISION if inputs_ok else 'V19_19_BLOCKED_BY_PRIOR_INPUT_VALIDATION'}`.",
            "- V20 cleanup plan created: `TRUE`.",
            "- Contract freeze plan created: `TRUE`.",
            "- V20 cleanup executed: `FALSE`.",
            "- Execution allowed now: `FALSE`.",
            "",
            "## Protected Baselines",
            f"- V18 Top20 hash: `{protected_hashes['V18_TOP20']}`.",
            f"- V18 ranked hash: `{protected_hashes['V18_RANKED']}`.",
            f"- V18 action packet hash: `{protected_hashes['V18_ACTION_PACKET']}`.",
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
        "PLANNING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "CONTRACT_FREEZE_PLAN_ONLY: TRUE",
        "V20_CLEANUP_PLAN_ONLY: TRUE",
        "V20_CLEANUP_EXECUTED: FALSE",
        "V19_CONTRACTS_FROZEN_AS_PLAN: TRUE",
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
        "V20_CLEANUP_RECOMMENDED: TRUE",
        "CONTRACT_FREEZE_RECOMMENDED: TRUE",
        f"PROTECTED_TOP20_HASH: {protected_hashes['V18_TOP20']}",
        f"PROTECTED_RANKED_HASH: {protected_hashes['V18_RANKED']}",
        f"PROTECTED_ACTION_PACKET_HASH: {protected_hashes['V18_ACTION_PACKET']}",
        f"NEXT_RECOMMENDED_STEP: {NEXT_STEP}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    return {
        "status": "WARN",
        "inputs_ok": b(inputs_ok),
        "missing": ";".join(missing),
        "final_decision": FINAL_DECISION if inputs_ok else "V19_19_BLOCKED_BY_PRIOR_INPUT_VALIDATION",
        "next_step": NEXT_STEP,
        "top20_hash": protected_hashes["V18_TOP20"],
        "ranked_hash": protected_hashes["V18_RANKED"],
        "action_hash": protected_hashes["V18_ACTION_PACKET"],
    }


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {result['status']}")
    print(f"V19_18_INPUTS_OK: {result['inputs_ok']}")
    print("V20_CLEANUP_EXECUTED: FALSE")
    print("V19_CONTRACTS_FROZEN_AS_PLAN: TRUE")
    print("HISTORICAL_BACKFILL_AUTHORIZED: FALSE")
    print("RECOMPUTE_AUTHORIZED: FALSE")
    print(f"FINAL_DECISION: {result['final_decision']}")
    print(f"NEXT_RECOMMENDED_STEP: {result['next_step']}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="V19.19 V20 cleanup and contract freeze plan")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
