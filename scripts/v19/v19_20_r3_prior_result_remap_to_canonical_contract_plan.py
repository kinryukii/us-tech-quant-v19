from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R3_PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT_PLAN"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R3_PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT_PLAN"
NEXT_INTERNAL_STEP = "V19.20-R4_CLEANUP_EXECUTION_DRY_RUN_PLAN"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R1_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R2_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_GLOBAL_ARTIFACT_INVENTORY.csv",
    "outputs/v19/consolidation/V19_20_ARTIFACT_CLASSIFICATION.csv",
    "outputs/v19/consolidation/V19_20_PRIOR_RESULT_REINTEGRATION_INDEX.csv",
    "outputs/v19/consolidation/V19_20_LEGACY_RESULT_REMAP_PLAN.csv",
    "outputs/v19/consolidation/V19_20_V18_RESULT_USAGE_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_V19_RESULT_USAGE_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R1_NEXT_EXECUTION_SEQUENCE.csv",
    "outputs/v19/consolidation/V19_20_R2_CANONICAL_LAYER_FOLDER_TABLE_MAP.csv",
    "outputs/v19/consolidation/V19_20_R2_CANONICAL_ARTIFACT_ID_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R2_RUN_MANIFEST_REQUIRED_FIELDS.csv",
    "outputs/v19/consolidation/V19_20_R2_CURRENT_ALIAS_VIEW_RULES.csv",
    "outputs/v19/consolidation/V19_20_R2_HISTORICAL_TRUTH_CERTIFICATION_RULES.csv",
    "outputs/v19/consolidation/V19_20_R2_REGISTRY_VERSION_BINDING_RULES.csv",
    "outputs/v19/consolidation/V19_20_R2_CANONICAL_LAYER_MIGRATION_DRY_RUN_SCOPE.csv",
    "outputs/v19/consolidation/V19_20_R2_BLOCKED_PHYSICAL_MIGRATION_ACTIONS.csv",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R3_PRIOR_RESULT_REMAP_PLAN.csv",
    "family_map": f"{CONSOLIDATION_DIR}/V19_20_R3_PRIOR_RESULT_FAMILY_MAP.csv",
    "v18_contract": f"{CONSOLIDATION_DIR}/V19_20_R3_V18_RESULT_CANONICAL_USAGE_CONTRACT.csv",
    "v19_contract": f"{CONSOLIDATION_DIR}/V19_20_R3_V19_RESULT_CANONICAL_USAGE_CONTRACT.csv",
    "current_only": f"{CONSOLIDATION_DIR}/V19_20_R3_CURRENT_REFERENCE_ONLY_CONTRACT.csv",
    "governance": f"{CONSOLIDATION_DIR}/V19_20_R3_GOVERNANCE_EVIDENCE_CONTRACT.csv",
    "historical_block": f"{CONSOLIDATION_DIR}/V19_20_R3_HISTORICAL_TRUTH_BLOCKLIST.csv",
    "evidence_block": f"{CONSOLIDATION_DIR}/V19_20_R3_BACKTEST_FACTOR_EVIDENCE_BLOCKLIST.csv",
    "dynamic_block": f"{CONSOLIDATION_DIR}/V19_20_R3_DYNAMIC_ADJUSTMENT_INPUT_BLOCKLIST.csv",
    "dry_run_scope": f"{CONSOLIDATION_DIR}/V19_20_R3_CANONICAL_REMAP_DRY_RUN_SCOPE.csv",
    "future_fields": f"{CONSOLIDATION_DIR}/V19_20_R3_REQUIRED_FUTURE_REMAP_FIELDS.csv",
    "validation": f"{CONSOLIDATION_DIR}/V19_20_R3_REMAP_VALIDATION_REQUIREMENTS.csv",
    "blocked_actions": f"{CONSOLIDATION_DIR}/V19_20_R3_BLOCKED_RECOMPUTE_AND_PROMOTION_ACTIONS.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R3_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R3_PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT.md",
    "read_first": f"{OPS_DIR}/V19_20_R3_READ_FIRST.txt",
}


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv_rows(path: Path, limit: int | None = None) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            rows = [dict(r) for r in csv.DictReader(f)]
            return rows if limit is None else rows[:limit]
    except Exception:
        return []


def csv_status(path: Path) -> tuple[str, int]:
    if not path.exists():
        return "MISSING", 0
    rows = read_csv_rows(path)
    return ("OK", len(rows)) if rows or path.stat().st_size > 0 else ("OK", 0)


def r2_selected_r3(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R2_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        status, count = csv_status(path) if item.lower().endswith(".csv") else ("OK" if path.exists() else "MISSING", 0)
        rows.append({"input_path": item, "input_status": status, "row_count_if_csv": count, "missing_is_blocking": "FALSE", "usage": "reference_only"})
    return rows


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [
        ("V19_20_EXISTS", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists(), "V19.20 READ_FIRST exists"),
        ("V19_20_R1_EXISTS", (root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt").exists(), "V19.20-R1 READ_FIRST exists"),
        ("V19_20_R2_EXISTS", (root / "outputs/v19/ops/V19_20_R2_READ_FIRST.txt").exists(), "V19.20-R2 READ_FIRST exists"),
        ("R2_SELECTED_R3", r2_selected_r3(root), "R2 selected R3 prior result remap contract plan"),
        ("V20_NOT_STARTED", True, "R3 does not start V20"),
        ("V19_CONTINUES", True, "V19 internal checkpoints continue"),
        ("R3_CONTRACT_PLANNING_ONLY", True, "R3 maps usage contracts only"),
        ("NO_PHYSICAL_MIGRATION", True, "physical remap/migration is blocked"),
        ("NO_RECOMPUTE", True, "ranking and Top20 recompute are blocked"),
        ("NO_OFFICIAL_PERFORMANCE_CLAIM", True, "performance claims are blocked"),
    ]
    rows = [
        {
            "check_id": cid,
            "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED",
            "observed": "TRUE" if ok else "FALSE",
            "contract_planning_only": "TRUE",
            "physical_remap_allowed_now": "FALSE",
            "recompute_allowed_now": "FALSE",
            "official_performance_claim_allowed_now": "FALSE",
            "v20_started": "FALSE",
            "reason": reason,
        }
        for cid, ok, reason in checks
    ]
    rows.append({
        "check_id": "INPUT_REFERENCE_SUMMARY",
        "check_status": "PASS",
        "observed": f"OK={sum(1 for r in inputs if r['input_status'] == 'OK')};MISSING={sum(1 for r in inputs if r['input_status'] == 'MISSING')}",
        "contract_planning_only": "TRUE",
        "physical_remap_allowed_now": "FALSE",
        "recompute_allowed_now": "FALSE",
        "official_performance_claim_allowed_now": "FALSE",
        "v20_started": "FALSE",
        "reason": "missing inputs are recorded but not fatal",
    })
    return rows


def family_map_rows() -> list[dict[str, object]]:
    specs = [
        ("V18_RANKED_CANDIDATES", "V18", "*RANKED_CANDIDATES*", "CANONICAL_FACT_LAYER", "ranking_reference", "TRUE", "TRUE", "TRUE"),
        ("V18_TOP20", "V18", "*TOP20*;*TOP_RANKED*", "CURRENT_ALIAS_VIEW_LAYER", "current_top20_reference", "TRUE", "TRUE", "TRUE"),
        ("V18_ACTION_PACKET", "V18", "*ACTION_PACKET*", "REPORT_LAYER", "operator_action_report", "TRUE", "TRUE", "TRUE"),
        ("V18_TECHNICAL_SIGNALS", "V18", "*TECHNICAL*;*TIMING*", "FEATURE_FACTOR_LAYER", "technical_reference", "FALSE", "TRUE", "TRUE"),
        ("V18_KDJ_MACD_SHADOW", "V18", "*KDJ*;*MACD*", "FEATURE_FACTOR_LAYER", "shadow_signal_reference", "FALSE", "TRUE", "TRUE"),
        ("V18_MA_PULLBACK_STRATEGY", "V18", "*MA*PULLBACK*", "STRATEGY_SIGNAL_LAYER", "strategy_concept_reference", "FALSE", "TRUE", "TRUE"),
        ("V18_MOMENTUM_BREAKOUT_STRATEGY", "V18", "*MOMENTUM*BREAKOUT*", "STRATEGY_SIGNAL_LAYER", "strategy_concept_reference", "FALSE", "TRUE", "TRUE"),
        ("V18_EVENT_RISK", "V18", "*EVENT_RISK*;*EARNINGS*", "RISK_LAYER", "risk_reference", "TRUE", "TRUE", "TRUE"),
        ("V18_OPTIONS_RISK", "V18", "*OPTIONS*;*VOLATILITY*", "RISK_LAYER", "risk_reference", "TRUE", "TRUE", "TRUE"),
        ("V18_FORWARD_TRACKER", "V18", "*FORWARD*TRACKER*", "OUTCOME_LAYER", "outcome_candidate_reference", "FALSE", "TRUE", "TRUE"),
        ("V18_READ_CENTER_REPORTS", "V18", "outputs/v18/read_center/*", "REPORT_LAYER", "report_reference", "TRUE", "TRUE", "TRUE"),
        ("V18_OPS_READ_FIRST", "V18", "outputs/v18/ops/*READ_FIRST*", "GOVERNANCE_AUDIT_LAYER", "ops_governance_reference", "TRUE", "TRUE", "TRUE"),
        ("V18_STATE_CACHE", "V18", "state/v18/*", "GOVERNANCE_AUDIT_LAYER", "state_cache_reference", "FALSE", "FALSE", "FALSE"),
        ("V19_REPLAY_AUDIT", "V19", "*REPLAY*", "GOVERNANCE_AUDIT_LAYER", "replay_governance", "FALSE", "TRUE", "TRUE"),
        ("V19_POINT_IN_TIME_CONTRACT", "V19", "*POINT_IN_TIME*", "GOVERNANCE_AUDIT_LAYER", "pit_contract", "FALSE", "TRUE", "TRUE"),
        ("V19_LINEAGE_AUDIT", "V19", "*LINEAGE*;*HISTORY*", "GOVERNANCE_AUDIT_LAYER", "lineage_governance", "FALSE", "TRUE", "TRUE"),
        ("V19_BLOCKED_READINESS", "V19", "*READINESS*;*BLOCKER*", "GOVERNANCE_AUDIT_LAYER", "blocker_governance", "FALSE", "TRUE", "TRUE"),
        ("V19_FACTOR_STRATEGY_REGISTRY", "V19", "*FACTOR_STRATEGY_MASTER_REGISTRY*", "FEATURE_FACTOR_LAYER", "registry_reference", "TRUE", "TRUE", "TRUE"),
        ("V19_DATA_LAYER_CONTRACT", "V19", "*DATA_LAYER*;*SCHEMA*;*RUN_MANIFEST*", "GOVERNANCE_AUDIT_LAYER", "contract_design", "TRUE", "TRUE", "TRUE"),
        ("V19_CLEANUP_MANIFEST", "V19", "*CLEANUP_CANDIDATE_MANIFEST*", "GOVERNANCE_AUDIT_LAYER", "cleanup_planning", "FALSE", "TRUE", "TRUE"),
        ("V19_RUN_MANIFEST_PLAN", "V19", "*RUN_MANIFEST*", "GOVERNANCE_AUDIT_LAYER", "manifest_contract", "TRUE", "TRUE", "TRUE"),
        ("V19_CONSOLIDATION_REPORTS", "V19", "outputs/v19/consolidation/*;outputs/v19/read_center/*", "GOVERNANCE_AUDIT_LAYER", "consolidation_governance", "TRUE", "TRUE", "TRUE"),
        ("V19_OPS_READ_FIRST", "V19", "outputs/v19/ops/*READ_FIRST*", "GOVERNANCE_AUDIT_LAYER", "ops_governance_reference", "TRUE", "TRUE", "TRUE"),
    ]
    rows = []
    for fid, version, pattern, layer, role, current, gov, report in specs:
        rows.append({
            "prior_family_id": fid,
            "source_version_family": version,
            "source_artifact_pattern": pattern,
            "canonical_target_layer": layer,
            "canonical_role": role,
            "current_reference_allowed": current,
            "governance_evidence_allowed": gov,
            "report_reference_allowed": report,
            "historical_truth_allowed": "FALSE",
            "official_backtest_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_adjustment_allowed": "FALSE",
            "official_ranking_change_allowed": "FALSE",
            "physical_remap_allowed_now": "FALSE",
            "recompute_allowed_now": "FALSE",
            "reason": "R3 maps canonical usage contracts only; historical truth and official evidence are blocked without certification",
        })
    return rows


def classify_family(path: str, fallback: str = "UNKNOWN_REVIEW_REQUIRED") -> str:
    up = path.upper()
    if "TOP20" in up or "TOP_RANKED" in up:
        return "TOP20"
    if "RANKED_CANDIDATES" in up or "RANKING" in up:
        return "CANDIDATES_RANKING"
    if "ACTION_PACKET" in up:
        return "ACTION_PACKET"
    if any(x in up for x in ["TECHNICAL", "KDJ", "MACD", "BOLLINGER", "RSI", "EMA", "PULLBACK", "BREAKOUT"]):
        return "TECHNICAL_OR_STRATEGY"
    if any(x in up for x in ["EVENT_RISK", "EARNINGS"]):
        return "EVENT_RISK"
    if any(x in up for x in ["OPTIONS", "VOLATILITY", "VIX"]):
        return "OPTIONS_RISK"
    if "READ_FIRST" in up:
        return "OPS_READ_FIRST"
    if "READ_CENTER" in up or up.endswith(".MD"):
        return "READ_CENTER_REPORTS"
    if "STATE/" in up or "STATE\\" in up:
        return "STATE_CACHE"
    if any(x in up for x in ["REPLAY", "LINEAGE", "CONSOLIDATION", "CONTRACT", "SCHEMA"]):
        return "GOVERNANCE_AUDIT"
    return fallback


def target_for_family(fam: str) -> tuple[str, str]:
    if fam in {"CANDIDATES_RANKING"}:
        return "CANONICAL_FACT_LAYER", "ranking_reference"
    if fam in {"TOP20"}:
        return "CURRENT_ALIAS_VIEW_LAYER", "current_reference"
    if fam in {"ACTION_PACKET", "READ_CENTER_REPORTS"}:
        return "REPORT_LAYER", "report_reference"
    if fam in {"EVENT_RISK", "OPTIONS_RISK"}:
        return "RISK_LAYER", "risk_reference"
    if fam in {"TECHNICAL_OR_STRATEGY"}:
        return "FEATURE_FACTOR_LAYER", "future_signal_remap_candidate"
    if fam in {"OPS_READ_FIRST", "GOVERNANCE_AUDIT", "STATE_CACHE"}:
        return "GOVERNANCE_AUDIT_LAYER", "governance_reference"
    return "GOVERNANCE_AUDIT_LAYER", "review_required"


def artifact_contract_rows(root: Path, version: str, limit: int = 750) -> list[dict[str, object]]:
    inv = read_csv_rows(root / "outputs/v19/consolidation/V19_20_GLOBAL_ARTIFACT_INVENTORY.csv")
    rows: list[dict[str, object]] = []
    for item in inv:
        path = item.get("artifact_path", "")
        if not path.startswith(f"outputs/{version.lower()}") and not path.startswith(f"state/{version.lower()}"):
            continue
        fam = item.get("artifact_family") or classify_family(path)
        if fam == "UNKNOWN_REVIEW_REQUIRED":
            fam = classify_family(path, fam)
        layer, role = target_for_family(fam)
        protected = item.get("is_protected_candidate", "FALSE")
        current = item.get("is_current_alias", "FALSE") == "TRUE"
        base = {
            "result_path_or_family": path,
            "result_version": version.upper(),
            "result_family": fam,
            "target_canonical_layer": layer,
            "target_canonical_role": role,
            "current_reference_allowed": "TRUE" if current or fam in {"TOP20", "CANDIDATES_RANKING", "ACTION_PACKET", "READ_CENTER_REPORTS"} else "FALSE",
            "historical_truth_allowed": "FALSE",
            "official_backtest_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_adjustment_allowed": "FALSE",
            "needs_future_canonical_remap": "TRUE",
            "blocker_reason": "missing R3 future remap fields, point-in-time certification, and source hash/version lineage",
            "notes": "contract row only; no physical remap, recompute, or promotion executed",
        }
        if version.lower() == "v18":
            base.update({
                "daily_operator_reference_allowed": "TRUE" if fam in {"TOP20", "CANDIDATES_RANKING", "ACTION_PACKET", "READ_CENTER_REPORTS"} else "FALSE",
                "governance_evidence_allowed": "TRUE" if fam in {"OPS_READ_FIRST", "READ_CENTER_REPORTS", "ACTION_PACKET", "EVENT_RISK", "OPTIONS_RISK"} or protected == "TRUE" else "FALSE",
                "exploratory_analysis_allowed": "FALSE",
                "official_recommendation_allowed": "FALSE",
                "protected_baseline_related": protected,
            })
        else:
            base.update({
                "governance_evidence_allowed": "TRUE",
                "contract_evidence_allowed": "TRUE" if fam in {"GOVERNANCE_AUDIT", "OPS_READ_FIRST", "READ_CENTER_REPORTS"} else "FALSE",
                "official_weight_change_allowed": "FALSE",
                "physical_remap_allowed_now": "FALSE",
            })
        rows.append(base)
        if len(rows) >= limit:
            break
    if rows:
        return rows
    fallback_families = [r for r in family_map_rows() if r["source_version_family"] == version.upper()]
    for fam in fallback_families:
        layer, role = fam["canonical_target_layer"], fam["canonical_role"]
        base = {
            "result_path_or_family": fam["prior_family_id"],
            "result_version": version.upper(),
            "result_family": fam["prior_family_id"],
            "target_canonical_layer": layer,
            "target_canonical_role": role,
            "current_reference_allowed": fam["current_reference_allowed"],
            "historical_truth_allowed": "FALSE",
            "official_backtest_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_adjustment_allowed": "FALSE",
            "needs_future_canonical_remap": "TRUE",
            "blocker_reason": "source artifact inventory missing; family-level contract only",
            "notes": "fallback family row",
        }
        if version.lower() == "v18":
            base.update({"daily_operator_reference_allowed": fam["current_reference_allowed"], "governance_evidence_allowed": fam["governance_evidence_allowed"], "exploratory_analysis_allowed": "FALSE", "official_recommendation_allowed": "FALSE", "protected_baseline_related": "FALSE"})
        else:
            base.update({"governance_evidence_allowed": fam["governance_evidence_allowed"], "contract_evidence_allowed": "TRUE", "official_weight_change_allowed": "FALSE", "physical_remap_allowed_now": "FALSE"})
        rows.append(base)
    return rows


def current_only_rows() -> list[dict[str, object]]:
    families = [
        "current ranked candidates", "current Top20", "current action packet", "current operator report",
        "current technical report", "current risk report", "current options report", "current V19 consolidation/current reports",
    ]
    return [{
        "current_reference_family": fam,
        "allowed_daily_use": "TRUE",
        "allowed_report_use": "TRUE",
        "historical_truth_allowed": "FALSE",
        "official_backtest_allowed": "FALSE",
        "factor_evidence_allowed": "FALSE",
        "dynamic_adjustment_allowed": "FALSE",
        "must_link_to_source_artifact_future": "TRUE",
        "must_have_source_hash_future": "TRUE",
        "reason": "current aliases are views, not fact sources; current aliases cannot become historical truth",
    } for fam in families]


def governance_rows() -> list[dict[str, object]]:
    families = [
        "READ_FIRST files", "formal review reports", "protected baseline checks", "V19 point-in-time contracts",
        "V19 lineage audits", "V19 blocked-readiness outputs", "V19 current/historical separation rules",
        "V19 dynamic weighting guardrails", "V19 cleanup manifests",
    ]
    return [{
        "governance_family": fam,
        "governance_use_allowed": "TRUE",
        "supports_safety_boundary": "TRUE",
        "supports_v20_gate": "TRUE",
        "supports_cleanup_review": "TRUE" if "cleanup" in fam.lower() or "baseline" in fam.lower() else "FALSE",
        "supports_backtest_blocker": "TRUE",
        "supports_dynamic_weighting_blocker": "TRUE",
        "is_performance_evidence": "FALSE",
        "reason": "governance evidence documents controls and blockers; governance evidence is not performance evidence",
    } for fam in families]


def blocklist_rows(kind: str, items: list[str]) -> list[dict[str, object]]:
    return [{
        "blocked_family" if kind == "historical" else "blocked_input": item,
        "blocked_from_historical_truth" if kind == "historical" else "blocked_from_official_use": "TRUE",
        "reason": "insufficient point-in-time certification, source hash, run manifest, and no-leakage proof",
        "required_unblock_evidence": "canonical artifact ID;source hash;run_id;as_of_date;point-in-time lineage;version bindings;human gate approval",
        "earliest_possible_future_stage": "AFTER_V19_FINAL_ENGINEERING_GATE_REVIEW",
    } for item in items]


def dry_run_scope_rows() -> list[dict[str, object]]:
    specs = [
        ("V18 ranked candidates to canonical ranked candidates contract", "V18_RANKED_CANDIDATES", "CANONICAL_FACT_LAYER"),
        ("V18 Top20 to current-reference Top20 contract", "V18_TOP20", "CURRENT_ALIAS_VIEW_LAYER"),
        ("V18 action packet to action/report contract", "V18_ACTION_PACKET", "REPORT_LAYER"),
        ("V18 technical signals to feature/strategy signal contract", "V18_TECHNICAL_SIGNALS", "FEATURE_FACTOR_LAYER"),
        ("V18 event risk to risk layer contract", "V18_EVENT_RISK", "RISK_LAYER"),
        ("V18 options risk to risk layer contract", "V18_OPTIONS_RISK", "RISK_LAYER"),
        ("V18 forward tracker to outcome candidate contract", "V18_FORWARD_TRACKER", "OUTCOME_LAYER"),
        ("V19 replay audit to governance audit layer", "V19_REPLAY_AUDIT", "GOVERNANCE_AUDIT_LAYER"),
        ("V19 lineage audit to governance audit layer", "V19_LINEAGE_AUDIT", "GOVERNANCE_AUDIT_LAYER"),
        ("V19 factor registry to feature/factor registry layer", "V19_FACTOR_STRATEGY_REGISTRY", "FEATURE_FACTOR_LAYER"),
        ("V19 data layer contract to governance/contract layer", "V19_DATA_LAYER_CONTRACT", "GOVERNANCE_AUDIT_LAYER"),
        ("V19 cleanup manifest to cleanup governance layer", "V19_CLEANUP_MANIFEST", "GOVERNANCE_AUDIT_LAYER"),
    ]
    return [{
        "dry_run_area": area,
        "source_family": source,
        "target_layer": target,
        "future_dry_run_allowed": "TRUE",
        "physical_remap_allowed_now": "FALSE",
        "recompute_allowed_now": "FALSE",
        "historical_truth_promotion_allowed_now": "FALSE",
        "official_backtest_allowed_now": "FALSE",
        "dynamic_adjustment_allowed_now": "FALSE",
        "required_future_inputs": "source path;source hash;canonical artifact ID;run manifest;as_of_date;version bindings;certification status",
        "reason": "future dry-run scope only; R3 creates no migrated artifacts",
    } for area, source, target in specs]


def future_field_rows() -> list[dict[str, object]]:
    fields = [
        "canonical_artifact_id", "source_artifact_path", "source_artifact_hash", "source_version", "source_stage_id",
        "run_id", "as_of_date", "canonical_layer", "canonical_role", "schema_version", "factor_registry_version",
        "strategy_registry_version", "formula_version", "weight_version", "source_policy_version",
        "eligibility_rule_version", "current_snapshot_used", "historical_truth_certification_status",
        "point_in_time_certification_status", "valid_for_current_reference", "valid_for_historical_truth",
        "valid_for_exploratory_analysis", "valid_for_official_backtest", "valid_for_factor_evidence",
        "valid_for_dynamic_adjustment", "blocker_reason",
    ]
    return [{"field_name": f, "required_before_future_remap_output": "TRUE", "default_in_r3": "BLOCKED_OR_EMPTY", "reason": "required to make remap auditable before any future canonical output"} for f in fields]


def validation_rows() -> list[dict[str, object]]:
    checks = [
        "source file exists", "source hash computed", "protected baseline not mutated", "current alias not treated as fact source",
        "as_of_date present when historical role requested", "run_id present", "version lineage present when ranking/score role requested",
        "point-in-time certification present when historical/backtest role requested", "no post-as-of leakage", "output contract row created",
        "no physical migration in R3", "no recomputation in R3", "no official performance output in R3",
    ]
    return [{"validation_id": f"REMAP_VALIDATION_{i:03d}", "validation_check": c, "required": "TRUE", "r3_status": "CONTRACT_ONLY", "blocks_future_remap_if_failed": "TRUE"} for i, c in enumerate(checks, 1)]


def blocked_action_rows() -> list[dict[str, object]]:
    actions = [
        "recompute V18 rankings", "recompute V18 Top20", "create historical Top20 sequence",
        "create historical ranked candidate sequence", "promote current outputs to historical truth",
        "create official backtest dataset", "create factor evidence dataset", "create dynamic weighting input table",
        "change official factor weights", "change official ranking formula", "generate buy/sell recommendation",
        "create trading/order output",
    ]
    return [{"action_id": f"BLOCKED_RECOMPUTE_PROMOTION_{i:03d}", "blocked_action": a, "blocked_now": "TRUE", "reason": "R3 is contract mapping only and cannot recompute, promote, or create official outputs", "required_approval_before_unblock": "future formal gate with certified canonical inputs and human approval"} for i, a in enumerate(actions, 1)]


def next_rows() -> list[dict[str, object]]:
    return [{
        "current_patch": PATCH_NAME,
        "status": STATUS,
        "next_internal_step": NEXT_INTERNAL_STEP,
        "r4_purpose": "Prepare a dry-run-only cleanup execution plan using V19.20 cleanup candidate manifests and R3 canonical usage contracts; R4 must not delete/move files.",
        "v20_started": "FALSE",
        "v19_21_created": "FALSE",
        "physical_remap_executed": "FALSE",
        "recompute_executed": "FALSE",
        "historical_truth_created": "FALSE",
        "official_outputs_created": "FALSE",
        "reason": "prior result canonical usage contracts are defined; cleanup dry-run planning can now use them",
    }]


def build_report(v18_count: int, v19_count: int) -> str:
    return f"""# V19.20-R3 prior result remap to canonical contract 报告

## 结论

`{PATCH_NAME}` 是 V19.20 内部合同检查点。它不启动 V20，不创建 V19.21，不执行物理 remap，不重算排名，不创建历史 ranked/Top20 truth，不删除或移动文件，不生成官方回测、绩效声明、因子证据、官方动态调权、买卖建议或交易输出。当前状态为 `{STATUS}`。

## 为什么 R3 跟在 R2 后面

R2 已经定义 canonical data layer、artifact ID、run manifest、hash、current alias view 和 historical truth certification 规则。R3 的职责是把 V18/V19 既有结果映射到这些 canonical usage contracts，但只写合同，不迁移文件。

## prior-result remap 的含义

remap 在 R3 中只表示分类和使用边界：哪些结果可作为 current reference，哪些可作为 governance evidence，哪些只是 report reference，哪些可作为未来 remap candidate，哪些必须 blocked。它不是物理迁移，也不是 recompute。

## V18 结果分类

R3 写入了 `{v18_count}` 条 V18 合同/候选行。V18 protected Top20、ranked candidates 和 action packet 继续受保护且不可变。V18 current aliases 只能作为 current-reference/report 使用；ranking、Top20、action、technical、event/options risk 和 state cache 默认不能成为 historical truth 或官方证据。

## V19 结果分类

R3 写入了 `{v19_count}` 条 V19 合同/候选行。V19 replay、lineage、blocked-readiness、data layer、run manifest、cleanup manifest 和 consolidation 输出可支持 governance/contract/blocker 证据，但不能作为 performance evidence，也不能启用官方动态调权。

## current-reference only

current ranked、Top20、action packet、operator/technical/risk/options reports 和 V19 current reports 都是 views/reference only。current aliases 是 view，不是 fact source，不能升级为 historical truth。

## governance evidence 不是 performance evidence

READ_FIRST、formal review、protected baseline checks、point-in-time contracts、lineage audits、blocked readiness、separation rules、dynamic weighting guardrails 和 cleanup manifests 支持安全边界和 gate，但不证明收益率或策略有效性。

## 官方 backtest/factor evidence/dynamic adjustment 为什么仍阻塞

缺少 as_of_date、run_id、source hash、point-in-time lineage、formula/weight lineage、factor source history、score component history、source quality history、exclusion/eligibility lineage、样本和 outcome linkage 的结果，都不能进入官方 backtest、factor evidence 或 dynamic adjustment。

## 下一步

下一内部步骤应为 `{NEXT_INTERNAL_STEP}`。R4 应使用 V19.20 cleanup candidate manifests 和 R3 canonical usage contracts 准备 dry-run-only cleanup 计划，但仍不得删除或移动文件。
"""


def build_read_first(root: Path) -> str:
    lines = [
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R2_ACCEPTED_FOR_R3: {'TRUE' if r2_selected_r3(root) else 'FALSE'}",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        "PRIOR_RESULT_REMAP_PLAN_CREATED: TRUE",
        "PHYSICAL_REMAP_EXECUTED: FALSE",
        "RECOMPUTE_EXECUTED: FALSE",
        "HISTORICAL_TRUTH_CREATED: FALSE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE",
        "CURRENT_ALIASES_ARE_VIEWS_NOT_FACT_SOURCES: TRUE",
        "GOVERNANCE_EVIDENCE_IS_NOT_PERFORMANCE_EVIDENCE: TRUE",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}",
        f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]
    return "\n".join(lines) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    v18 = artifact_contract_rows(root, "v18")
    v19 = artifact_contract_rows(root, "v19")
    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "contract_planning_only", "physical_remap_allowed_now", "recompute_allowed_now", "official_performance_claim_allowed_now", "v20_started", "reason"])
    write_csv(root / OUT["family_map"], family_map_rows(), ["prior_family_id", "source_version_family", "source_artifact_pattern", "canonical_target_layer", "canonical_role", "current_reference_allowed", "governance_evidence_allowed", "report_reference_allowed", "historical_truth_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "official_ranking_change_allowed", "physical_remap_allowed_now", "recompute_allowed_now", "reason"])
    write_csv(root / OUT["v18_contract"], v18, ["result_path_or_family", "result_version", "result_family", "target_canonical_layer", "target_canonical_role", "current_reference_allowed", "daily_operator_reference_allowed", "governance_evidence_allowed", "historical_truth_allowed", "exploratory_analysis_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "official_recommendation_allowed", "protected_baseline_related", "needs_future_canonical_remap", "blocker_reason", "notes"])
    write_csv(root / OUT["v19_contract"], v19, ["result_path_or_family", "result_version", "result_family", "target_canonical_layer", "target_canonical_role", "governance_evidence_allowed", "contract_evidence_allowed", "current_reference_allowed", "historical_truth_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "official_weight_change_allowed", "physical_remap_allowed_now", "needs_future_canonical_remap", "blocker_reason", "notes"])
    write_csv(root / OUT["current_only"], current_only_rows(), ["current_reference_family", "allowed_daily_use", "allowed_report_use", "historical_truth_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "must_link_to_source_artifact_future", "must_have_source_hash_future", "reason"])
    write_csv(root / OUT["governance"], governance_rows(), ["governance_family", "governance_use_allowed", "supports_safety_boundary", "supports_v20_gate", "supports_cleanup_review", "supports_backtest_blocker", "supports_dynamic_weighting_blocker", "is_performance_evidence", "reason"])
    write_csv(root / OUT["historical_block"], blocklist_rows("historical", ["current aliases", "current ranked candidates", "current Top20", "current action packet", "current technical reports", "current event/options risk reports", "current source quality snapshots", "current eligibility snapshots", "state caches without point-in-time certification", "report-only summaries", "V19 planning/design outputs"]), ["blocked_family", "blocked_from_historical_truth", "reason", "required_unblock_evidence", "earliest_possible_future_stage"])
    write_csv(root / OUT["evidence_block"], blocklist_rows("evidence", ["artifacts without as_of_date", "artifacts without run_id", "artifacts without source hash", "artifacts without point-in-time lineage", "artifacts without formula/weight version lineage", "artifacts without factor source history", "artifacts without score component history", "artifacts without source quality history", "artifacts without exclusion/eligibility lineage", "current aliases", "planning/design/governance-only outputs", "current snapshot-only outputs"]), ["blocked_input", "blocked_from_official_use", "reason", "required_unblock_evidence", "earliest_possible_future_stage"])
    write_csv(root / OUT["dynamic_block"], blocklist_rows("dynamic", ["any factor without safe outcome linkage", "any strategy without forward outcome data", "any result lacking sample size metadata", "any result lacking benchmark metadata", "any result lacking current-snapshot leakage check", "any result lacking point-in-time certification", "any official weight change candidate without shadow review", "current aliases", "planning/design outputs", "governance-only outputs"]), ["blocked_input", "blocked_from_official_use", "reason", "required_unblock_evidence", "earliest_possible_future_stage"])
    write_csv(root / OUT["dry_run_scope"], dry_run_scope_rows(), ["dry_run_area", "source_family", "target_layer", "future_dry_run_allowed", "physical_remap_allowed_now", "recompute_allowed_now", "historical_truth_promotion_allowed_now", "official_backtest_allowed_now", "dynamic_adjustment_allowed_now", "required_future_inputs", "reason"])
    write_csv(root / OUT["future_fields"], future_field_rows(), ["field_name", "required_before_future_remap_output", "default_in_r3", "reason"])
    write_csv(root / OUT["validation"], validation_rows(), ["validation_id", "validation_check", "required", "r3_status", "blocks_future_remap_if_failed"])
    write_csv(root / OUT["blocked_actions"], blocked_action_rows(), ["action_id", "blocked_action", "blocked_now", "reason", "required_approval_before_unblock"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r4_purpose", "v20_started", "v19_21_created", "physical_remap_executed", "recompute_executed", "historical_truth_created", "official_outputs_created", "reason"])
    report = build_report(len(v18), len(v19))
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root))
    return {"outputs_created": len(OUT), "inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"), "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"), "v18_rows": len(v18), "v19_rows": len(v19), "r2_selected_r3": r2_selected_r3(root)}


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R2_ACCEPTED_FOR_R3: {'TRUE' if result['r2_selected_r3'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("PRIOR_RESULT_REMAP_PLAN_CREATED: TRUE")
    print("PHYSICAL_REMAP_EXECUTED: FALSE")
    print("RECOMPUTE_EXECUTED: FALSE")
    print("HISTORICAL_TRUTH_CREATED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"V18_CONTRACT_ROWS: {result['v18_rows']}")
    print(f"V19_CONTRACT_ROWS: {result['v19_rows']}")
    print(f"OUTPUTS_CREATED: {result['outputs_created']}")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R3 prior result remap to canonical contract plan")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
