from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R2_CANONICAL_DATA_LAYER_AND_RUN_MANIFEST_EXECUTION_PLAN"
STATUS = "WARN"
NEXT_INTERNAL_STEP = "V19.20-R3_PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT_PLAN"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R1_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_R1_POST_GATE_DECISION.csv",
    "outputs/v19/consolidation/V19_20_R1_NEXT_EXECUTION_SEQUENCE.csv",
    "outputs/v19/consolidation/V19_20_R1_EXECUTION_BOUNDARY_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R1_NO_V20_ENTRY_GATE.csv",
    "outputs/v19/consolidation/V19_20_R1_CANONICAL_DATA_LAYER_NEXT_STEP_PLAN.csv",
    "outputs/v19/consolidation/V19_20_DATA_LAYER_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_CANONICAL_SCHEMA_PLAN.csv",
    "outputs/v19/consolidation/V19_20_RUN_MANIFEST_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_CURRENT_VS_HISTORICAL_DATA_RULES.csv",
    "outputs/v19/consolidation/V19_20_FACTOR_STRATEGY_MASTER_REGISTRY.csv",
    "outputs/v19/consolidation/V19_20_PRIOR_RESULT_REINTEGRATION_INDEX.csv",
    "outputs/v19/consolidation/V19_20_LEGACY_RESULT_REMAP_PLAN.csv",
]

OUT = {
    "execution_plan": f"{CONSOLIDATION_DIR}/V19_20_R2_CANONICAL_DATA_LAYER_EXECUTION_PLAN.csv",
    "folder_map": f"{CONSOLIDATION_DIR}/V19_20_R2_CANONICAL_LAYER_FOLDER_TABLE_MAP.csv",
    "artifact_schema": f"{CONSOLIDATION_DIR}/V19_20_R2_CANONICAL_ARTIFACT_ID_SCHEMA.csv",
    "manifest_plan": f"{CONSOLIDATION_DIR}/V19_20_R2_RUN_MANIFEST_IMPLEMENTATION_PLAN.csv",
    "manifest_fields": f"{CONSOLIDATION_DIR}/V19_20_R2_RUN_MANIFEST_REQUIRED_FIELDS.csv",
    "hash_rules": f"{CONSOLIDATION_DIR}/V19_20_R2_INPUT_OUTPUT_HASH_BINDING_RULES.csv",
    "current_alias_rules": f"{CONSOLIDATION_DIR}/V19_20_R2_CURRENT_ALIAS_VIEW_RULES.csv",
    "historical_rules": f"{CONSOLIDATION_DIR}/V19_20_R2_HISTORICAL_TRUTH_CERTIFICATION_RULES.csv",
    "registry_rules": f"{CONSOLIDATION_DIR}/V19_20_R2_REGISTRY_VERSION_BINDING_RULES.csv",
    "dry_run_scope": f"{CONSOLIDATION_DIR}/V19_20_R2_CANONICAL_LAYER_MIGRATION_DRY_RUN_SCOPE.csv",
    "blocked_migration": f"{CONSOLIDATION_DIR}/V19_20_R2_BLOCKED_PHYSICAL_MIGRATION_ACTIONS.csv",
    "next_summary": f"{CONSOLIDATION_DIR}/V19_20_R2_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R2_CANONICAL_DATA_LAYER_RUN_MANIFEST_PLAN_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_CANONICAL_DATA_LAYER_RUN_MANIFEST_PLAN.md",
    "read_first": f"{OPS_DIR}/V19_20_R2_READ_FIRST.txt",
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


def csv_status(path: Path) -> tuple[str, int]:
    if not path.exists():
        return "MISSING", 0
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            return "OK", sum(1 for _ in csv.DictReader(f))
    except Exception:
        return "UNREADABLE", 0


def input_rows(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        status, count = csv_status(path) if item.lower().endswith(".csv") else ("OK" if path.exists() else "MISSING", 0)
        rows.append(
            {
                "input_path": item,
                "input_status": status,
                "row_count_if_csv": count,
                "missing_is_blocking": "FALSE",
                "usage": "dependency_reference",
            }
        )
    return rows


def r1_selected_r2(root: Path) -> bool:
    kv = read_kv(root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt")
    return kv.get("NEXT_INTERNAL_STEP") == "V19.20-R2_CANONICAL_DATA_LAYER_AND_RUN_MANIFEST_EXECUTION_PLAN"


def execution_plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    v19 = (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists()
    r1 = (root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt").exists()
    r1_kv = read_kv(root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt")
    checks = [
        ("V19_20_EXISTS", v19, "V19.20 baseline READ_FIRST exists"),
        ("V19_20_R1_EXISTS", r1, "V19.20-R1 READ_FIRST exists"),
        ("R1_SELECTED_R2", r1_selected_r2(root), "R1 selected R2 canonical data layer/run manifest plan"),
        ("V20_NOT_STARTED", r1_kv.get("V20_STARTED", "FALSE") == "FALSE", "R1 and R2 preserve no V20 start"),
        ("V19_CONTINUES", r1_kv.get("V19_CONTINUES", "TRUE") == "TRUE", "V19 remains active"),
        ("R2_PLANNING_DESIGN_ONLY", True, "R2 creates plan artifacts only"),
    ]
    rows = [
        {
            "check_id": check_id,
            "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED",
            "observed": "TRUE" if ok else "FALSE",
            "planning_design_only": "TRUE",
            "physical_migration_executed": "FALSE",
            "v20_started": "FALSE",
            "reason": reason,
        }
        for check_id, ok, reason in checks
    ]
    rows.append(
        {
            "check_id": "INPUT_REFERENCE_SUMMARY",
            "check_status": "PASS",
            "observed": f"OK={sum(1 for r in inputs if r['input_status'] == 'OK')};MISSING={sum(1 for r in inputs if r['input_status'] == 'MISSING')}",
            "planning_design_only": "TRUE",
            "physical_migration_executed": "FALSE",
            "v20_started": "FALSE",
            "reason": "missing inputs are recorded but not fatal in R2",
        }
    )
    return rows


def folder_map_rows() -> list[dict[str, object]]:
    specs = [
        ("RAW_SOURCE_LAYER", "Raw source layer", "data/canonical/raw_source/", "raw_source__", "preserve original source extracts", "SOURCE;PRICE_HISTORY;EVENT_RISK;OPTIONS_RISK", "CANONICAL_FACT"),
        ("CANONICAL_FACT_LAYER", "Canonical fact layer", "data/canonical/facts/", "canonical_fact__", "store normalized point-in-time facts", "RAW_SOURCE", "FEATURE_FACTOR;RISK;MARKET_REGIME"),
        ("FEATURE_FACTOR_LAYER", "Feature factor layer", "data/canonical/features/", "feature_factor__", "store factor inputs and score components", "CANONICAL_FACT;FACTOR_REGISTRY", "STRATEGY_SIGNAL;REPORT"),
        ("STRATEGY_SIGNAL_LAYER", "Strategy signal layer", "data/canonical/strategy_signals/", "strategy_signal__", "store strategy signal concepts", "FEATURE_FACTOR;RISK;MARKET_REGIME", "REPORT;GOVERNANCE"),
        ("RISK_LAYER", "Risk layer", "data/canonical/risk/", "risk__", "store event/options/portfolio risk flags", "CANONICAL_FACT;EVENT_RISK;OPTIONS_RISK", "STRATEGY_SIGNAL;REPORT"),
        ("MARKET_REGIME_LAYER", "Market regime layer", "data/canonical/market_regime/", "market_regime__", "store index/event regime context", "PRICE_HISTORY;EVENT_CALENDAR", "FEATURE_FACTOR;STRATEGY_SIGNAL"),
        ("OUTCOME_LAYER", "Outcome layer", "data/canonical/outcomes/", "outcome__", "store verified future outcomes after approval", "PRICE_HISTORY;BENCHMARK_HISTORY", "EFFECTIVENESS_AUDIT"),
        ("REPORT_LAYER", "Report layer", "outputs/v19/read_center/", "report__", "publish human-readable reports", "GOVERNANCE;CANONICAL_SUMMARY", "READ_CENTER;OPS_READ_FIRST"),
        ("CURRENT_ALIAS_VIEW_LAYER", "Current alias view layer", "outputs/current_views/", "current_view__", "expose latest convenience views only", "HASHED_CANONICAL_ARTIFACT", "CURRENT_ALIAS"),
        ("GOVERNANCE_AUDIT_LAYER", "Governance audit layer", "outputs/v19/consolidation/", "governance_audit__", "store contracts, gates, manifests, and audit plans", "READ_FIRST;CONSOLIDATION;LINEAGE_AUDIT", "GOVERNANCE;REPORT"),
    ]
    rows = []
    for layer_id, name, folder, prefix, purpose, inputs, outputs in specs:
        is_current = layer_id == "CURRENT_ALIAS_VIEW_LAYER"
        is_report = layer_id in {"REPORT_LAYER", "GOVERNANCE_AUDIT_LAYER"}
        rows.append(
            {
                "layer_id": layer_id,
                "layer_name": name,
                "canonical_folder_proposal": folder,
                "canonical_table_or_file_prefix": prefix,
                "purpose": purpose,
                "allowed_source_artifact_families": inputs,
                "allowed_output_artifact_families": outputs,
                "current_snapshot_allowed": "TRUE" if is_current or is_report else "FALSE",
                "historical_truth_allowed": "FALSE" if is_current or is_report else "PARTIAL_ONLY_AFTER_CERTIFICATION",
                "point_in_time_required": "FALSE" if is_current or is_report else "TRUE",
                "run_manifest_required": "TRUE",
                "input_hash_required": "TRUE",
                "output_hash_required": "TRUE",
                "schema_version_required": "TRUE",
                "owner_stage": PATCH_NAME,
                "migration_allowed_now": "FALSE",
                "physical_write_allowed_now": "FALSE",
                "reason": "R2 proposes canonical folders/tables only; production writes and migration are blocked",
            }
        )
    return rows


def artifact_schema_rows() -> list[dict[str, object]]:
    examples = [
        ("CANONICAL_PRICE_HISTORY", "PRICE_HISTORY", "V18_OR_V19", "R2_FUTURE", "{as_of_date}", "{run_id}", "CANONICAL_FACT_LAYER", "fact_history", "FALSE", "PARTIAL_REVIEW_REQUIRED", "FALSE", "CANONICAL_PRICE_HISTORY__{as_of_date}__{run_id}"),
        ("CANONICAL_RANKED_CANDIDATES", "CANDIDATES_RANKING", "V18_OR_V19", "R2_FUTURE", "{as_of_date}", "{run_id}", "CANONICAL_FACT_LAYER", "ranking_reference", "FALSE", "BLOCKED_UNLESS_CERTIFIED", "FALSE", "CANONICAL_RANKED_CANDIDATES__{as_of_date}__{run_id}"),
        ("FEATURE_TECHNICAL_SIGNAL", "TECHNICAL_TIMING", "V18_OR_V19", "R2_FUTURE", "{as_of_date}", "{run_id}", "FEATURE_FACTOR_LAYER", "factor_signal", "FALSE", "BLOCKED_UNLESS_CERTIFIED", "FALSE", "FEATURE_TECHNICAL_SIGNAL__{factor_id}__{as_of_date}__{run_id}"),
        ("STRATEGY_SIGNAL", "STRATEGY_RESEARCH", "V18_OR_V19", "R2_FUTURE", "{as_of_date}", "{run_id}", "STRATEGY_SIGNAL_LAYER", "strategy_signal", "FALSE", "BLOCKED_UNLESS_CERTIFIED", "FALSE", "STRATEGY_SIGNAL__{strategy_id}__{as_of_date}__{run_id}"),
        ("RISK_EVENT", "EVENT_RISK", "V18_OR_V19", "R2_FUTURE", "{as_of_date}", "{run_id}", "RISK_LAYER", "risk_signal", "FALSE", "BLOCKED_UNLESS_CERTIFIED", "FALSE", "RISK_EVENT__{risk_id}__{as_of_date}__{run_id}"),
        ("MARKET_REGIME", "MARKET_REGIME", "V18_OR_V19", "R2_FUTURE", "{as_of_date}", "{run_id}", "MARKET_REGIME_LAYER", "regime_context", "FALSE", "BLOCKED_UNLESS_CERTIFIED", "FALSE", "MARKET_REGIME__{as_of_date}__{run_id}"),
        ("OUTCOME_FORWARD_RETURN", "OUTCOME", "FUTURE", "R2_FUTURE", "{as_of_date}", "{run_id}", "OUTCOME_LAYER", "outcome", "FALSE", "BLOCKED_UNLESS_CERTIFIED", "FALSE", "OUTCOME_FORWARD_RETURN__{horizon}__{as_of_date}__{run_id}"),
        ("CURRENT_VIEW", "CURRENT_ALIAS", "CURRENT", "R2_FUTURE", "CURRENT", "{run_id}", "CURRENT_ALIAS_VIEW_LAYER", "current_view", "TRUE", "FALSE", "FALSE", "CURRENT_VIEW__{artifact_family}"),
        ("GOVERNANCE_AUDIT", "GOVERNANCE", "V19", "{stage_id}", "{as_of_date}", "{run_id}", "GOVERNANCE_AUDIT_LAYER", "audit_contract", "FALSE", "FALSE", "TRUE", "GOVERNANCE_AUDIT__{stage_id}__{run_id}"),
    ]
    return [
        {
            "artifact_id": aid,
            "artifact_family": fam,
            "source_version": src,
            "stage_id": stage,
            "as_of_date": asof,
            "run_id": run_id,
            "layer_id": layer,
            "artifact_role": role,
            "is_current_alias": is_current,
            "is_historical_truth": hist,
            "is_governance_artifact": gov,
            "hash_required": "TRUE",
            "schema_version_required": "TRUE",
            "example_canonical_id": example,
            "notes": "schema defines future canonical IDs only; R2 does not migrate legacy artifacts",
        }
        for aid, fam, src, stage, asof, run_id, layer, role, is_current, hist, gov, example in examples
    ]


def manifest_plan_rows() -> list[dict[str, object]]:
    items = [
        ("manifest_location", "future manifests should be written under outputs/v19/consolidation/run_manifests/ or a later approved canonical governance layer"),
        ("run_id_generation", "generate deterministic stage-prefixed IDs such as V19_20_R2__{utc_timestamp}__{short_hash}"),
        ("stage_recording", "store stage_id and stage_name exactly as declared by the running checkpoint"),
        ("as_of_date_policy", "record explicit as_of_date; for planning stages use run date and mark historical_truth_used FALSE"),
        ("input_artifact_listing", "list every referenced input path and future artifact ID where available"),
        ("output_artifact_listing", "list every generated output path and artifact ID immediately after generation"),
        ("input_hash_calculation", "calculate SHA256 before derived output production when execution-capable stages begin"),
        ("output_hash_calculation", "calculate SHA256 immediately after output generation"),
        ("version_binding", "bind formula, weight, factor, strategy, source, and eligibility versions on every future run"),
        ("current_snapshot_flag", "set current_snapshot_used TRUE whenever a current alias or current snapshot enters the run"),
        ("historical_truth_certification", "store CERTIFIED, PARTIAL_REVIEW_REQUIRED, or BLOCKED with reason"),
        ("forbidden_output_flags", "persist official ranking/weight/recommendation/backtest/performance/evidence/trading flags"),
        ("report_manifest_link", "reports should include run_id/read_first/report paths and link back to manifest rows"),
    ]
    return [
        {
            "plan_id": f"RUN_MANIFEST_PLAN_{i:03d}",
            "implementation_area": area,
            "implementation_rule": rule,
            "required_before_execution_stage": "TRUE",
            "implemented_now": "PLAN_ONLY",
            "physical_write_allowed_now": "FALSE",
        }
        for i, (area, rule) in enumerate(items, 1)
    ]


def manifest_field_rows() -> list[dict[str, object]]:
    fields = [
        "run_id", "run_timestamp", "stage_id", "stage_name", "as_of_date", "execution_mode",
        "input_artifact_paths", "input_artifact_ids", "input_hashes", "output_artifact_paths",
        "output_artifact_ids", "output_hashes", "formula_version", "weight_version",
        "factor_registry_version", "strategy_registry_version", "source_policy_version",
        "eligibility_rule_version", "current_snapshot_used", "historical_truth_used",
        "historical_truth_certification_status", "point_in_time_certification_status",
        "official_ranking_changed", "official_weight_changed", "official_recommendation_created",
        "official_backtest_result_created", "performance_claim_created", "factor_evidence_created",
        "simulated_buy_sell_created", "broker_order_trading_enabled", "validation_status",
        "read_first_path", "report_path",
    ]
    return [
        {
            "field_name": field,
            "required": "TRUE",
            "field_type": "BOOLEAN" if field.endswith("_used") or field.startswith("official_") or field in {"performance_claim_created", "factor_evidence_created", "simulated_buy_sell_created", "broker_order_trading_enabled"} else "STRING_OR_LIST",
            "default_for_r2": "FALSE" if field.startswith("official_") or field in {"performance_claim_created", "factor_evidence_created", "simulated_buy_sell_created", "broker_order_trading_enabled", "historical_truth_used"} else "EXPLICIT_VALUE_REQUIRED",
            "notes": "required for future execution-capable stages",
        }
        for field in fields
    ]


def simple_rule_rows(prefix: str, rules: list[str], extra: dict[str, str] | None = None) -> list[dict[str, object]]:
    rows = []
    for i, rule in enumerate(rules, 1):
        row = {
            "rule_id": f"{prefix}_{i:03d}",
            "rule_text": rule,
            "mandatory": "TRUE",
            "r2_execution_status": "PLAN_ONLY",
            "blocks_official_outputs_if_failed": "TRUE",
        }
        if extra:
            row.update(extra)
        rows.append(row)
    return rows


def hash_rule_rows() -> list[dict[str, object]]:
    return simple_rule_rows(
        "HASH_BINDING",
        [
            "SHA256 is recommended for all canonical artifacts",
            "hash is required before an artifact can be promoted to canonical fact layer",
            "input hashes must be stored before producing derived outputs",
            "output hashes must be stored immediately after generation",
            "current aliases must point to hashed canonical artifacts and must not replace them",
            "protected baseline hashes must be rechecked before any cleanup or migration",
            "missing hash blocks official backtest, factor evidence, and dynamic weighting",
            "hash mismatch blocks promotion",
            "R2 does not compute or backfill all hashes beyond its own planning artifacts unless trivially available without mutation",
        ],
    )


def current_alias_rule_rows() -> list[dict[str, object]]:
    return simple_rule_rows(
        "CURRENT_ALIAS_VIEW",
        [
            "current aliases are views only",
            "current aliases are not fact sources",
            "current aliases cannot become historical truth",
            "current aliases cannot be used for official backtest evidence",
            "current aliases can be used for daily operator convenience only",
            "current aliases must point back to canonical hashed source artifacts in future design",
            "current aliases require source artifact ID and source hash when implemented",
            "current aliases must not overwrite canonical historical artifacts",
        ],
        {"addresses_prior_non_blocking_note": "TRUE"},
    )


def historical_rule_rows() -> list[dict[str, object]]:
    rules = [
        "as_of_date present",
        "run_id present",
        "point-in-time input lineage present",
        "source artifact hash present",
        "formula/weight/version lineage present if ranking/score-related",
        "factor source history present if factor-related",
        "score component history present if score-related",
        "source quality history present if source-quality-related",
        "exclusion/eligibility lineage present if universe/ranking-related",
        "no current snapshot leakage",
        "no post-as-of source usage",
        "certification status must be CERTIFIED, PARTIAL_REVIEW_REQUIRED, or BLOCKED",
        "R2 must not certify any historical truth unless prior artifacts already prove it; default is blocked or partial",
    ]
    return [
        {
            "rule_id": f"HISTORICAL_TRUTH_{i:03d}",
            "rule_text": rule,
            "certification_status_allowed_values": "CERTIFIED;PARTIAL_REVIEW_REQUIRED;BLOCKED",
            "default_certification_status": "BLOCKED_OR_PARTIAL_UNLESS_PROVEN",
            "r2_certifies_now": "FALSE",
            "mandatory": "TRUE",
        }
        for i, rule in enumerate(rules, 1)
    ]


def registry_rule_rows() -> list[dict[str, object]]:
    versions = [
        "factor_registry_version", "strategy_registry_version", "formula_version", "weight_version",
        "source_policy_version", "eligibility_rule_version", "risk_policy_version",
        "market_regime_version", "data_trustworthiness_policy_version",
    ]
    return [
        {
            "version_binding_field": field,
            "required": "TRUE",
            "blocks_official_backtest_if_missing": "TRUE",
            "blocks_factor_evidence_if_missing": "TRUE",
            "blocks_official_dynamic_weighting_if_missing": "TRUE",
            "blocks_official_ranking_changes_if_missing": "TRUE",
            "blocks_performance_claims_if_missing": "TRUE",
            "reason": "future runs must be reproducible and tied to explicit policy/registry/formula versions",
        }
        for field in versions
    ]


def dry_run_scope_rows() -> list[dict[str, object]]:
    areas = [
        ("V18 ranked candidates mapping", "CANDIDATES_RANKING", "CANONICAL_FACT_LAYER"),
        ("V18 Top20 mapping", "TOP20", "CURRENT_ALIAS_VIEW_LAYER"),
        ("V18 action packet mapping", "ACTION_PACKET", "REPORT_LAYER"),
        ("V18 technical signal mapping", "TECHNICAL_TIMING", "FEATURE_FACTOR_LAYER"),
        ("V18 event risk mapping", "EVENT_RISK", "RISK_LAYER"),
        ("V18 options risk mapping", "OPTIONS_RISK", "RISK_LAYER"),
        ("V18 forward tracker mapping", "PRICE_HISTORY", "OUTCOME_LAYER"),
        ("V19 replay audit mapping", "REPLAY_AUDIT", "GOVERNANCE_AUDIT_LAYER"),
        ("V19 lineage audit mapping", "LINEAGE_AUDIT", "GOVERNANCE_AUDIT_LAYER"),
        ("V19 consolidation outputs mapping", "CONSOLIDATION", "GOVERNANCE_AUDIT_LAYER"),
        ("V19 factor registry mapping", "SOURCE_QUALITY", "FEATURE_FACTOR_LAYER"),
        ("V19 cleanup manifest mapping", "CONSOLIDATION", "GOVERNANCE_AUDIT_LAYER"),
    ]
    return [
        {
            "candidate_area": area,
            "source_artifact_family": family,
            "target_canonical_layer": layer,
            "dry_run_allowed_future": "TRUE",
            "physical_migration_allowed_now": "FALSE",
            "historical_truth_promotion_allowed_now": "FALSE",
            "official_backtest_allowed_now": "FALSE",
            "dynamic_weighting_allowed_now": "FALSE",
            "required_prerequisites": "run manifest;artifact IDs;input/output hashes;version bindings;historical truth certification review",
            "blocker_reason": "R2 defines dry-run scope only and does not migrate or promote artifacts",
        }
        for area, family, layer in areas
    ]


def blocked_migration_rows() -> list[dict[str, object]]:
    actions = [
        "create production database tables",
        "move existing outputs into canonical folders",
        "delete legacy outputs",
        "rewrite current aliases",
        "overwrite V18 protected outputs",
        "rewrite V19 accepted outputs",
        "promote current snapshots to historical truth",
        "create official backtest output tables",
        "create official dynamic weighting tables",
        "create official trading/action tables",
    ]
    return [
        {
            "action_id": f"BLOCKED_MIGRATION_{i:03d}",
            "blocked_action": action,
            "blocked_now": "TRUE",
            "reason": "R2 is planning/design-only and does not authorize physical migration or official result tables",
            "required_approval_before_unblock": "future formal V19 gate approval with exact scope, rollback plan, protected baseline check, and human approval",
            "earliest_possible_future_stage": "AFTER_V19_FINAL_ENGINEERING_GATE_REVIEW",
        }
        for i, action in enumerate(actions, 1)
    ]


def next_summary_rows() -> list[dict[str, object]]:
    return [
        {
            "current_patch": PATCH_NAME,
            "status": STATUS,
            "next_internal_step": NEXT_INTERNAL_STEP,
            "r3_purpose": "Map V18/V19 prior results into the canonical usage contract without physical migration, recomputation, performance claims, or official dynamic weighting.",
            "v20_started": "FALSE",
            "v19_21_created": "FALSE",
            "physical_migration_executed": "FALSE",
            "official_outputs_created": "FALSE",
            "reason": "canonical data layer and run manifest plan is now defined; prior result remap contract should be next",
        }
    ]


def build_report() -> str:
    return f"""# V19.20-R2 canonical data layer 与 run manifest 计划报告

## 结论

`{PATCH_NAME}` 是 V19.20 内部检查点，不启动 V20，不创建 V19.21，不执行物理数据库迁移、文件删除、文件移动、清理执行、官方回测、绩效声明、因子证据、官方动态调权、官方推荐或交易行为。当前状态为 `{STATUS}`。

## 为什么 R2 接在 R1 之后

R1 已经接受 V19.20 的正式闸门审查，并把下一步指定为 canonical data layer 与 run manifest 执行前计划。R2 的作用是把 V19.20 的概念合同转成更具体的文件夹、表、artifact ID、hash、manifest 和版本绑定规则，但仍然只是计划。

## canonical data layer 是什么

canonical data layer 是未来统一管理 raw source、canonical fact、feature/factor、strategy signal、risk、market regime、outcome、report、current alias view 和 governance audit 的分层合同。R2 只提出 folder/table map，不创建生产数据库表，也不把既有输出移动到新位置。

## 为什么现在不执行物理迁移

物理迁移需要精确文件清单、rollback plan、人审批准、protected baseline hash check、run manifest、输入输出 hash、版本绑定和历史事实认证。R2 尚未完成这些执行前条件，因此所有 migration_allowed_now 和 physical_write_allowed_now 都保持 `FALSE`。

## 为什么 cleanup/backtest/dynamic adjustment 前必须有 run manifest

run manifest 必须记录 run_id、stage、as_of_date、输入输出 artifact、hash、formula/weight/factor/strategy/source/eligibility 版本、current snapshot 使用情况、historical truth 认证状态，以及官方禁用标志。没有这些字段，未来清理、回测、因子证据和动态调权都不可审计。

## current aliases 是 view，不是事实源

R2 明确修正并强化此前的非阻塞措辞：current aliases 只能是 views，不能作为 fact sources，不能变成 historical truth，不能用于 official backtest evidence，只能用于 daily operator convenience。未来它们必须指向带 hash 的 canonical source artifacts，且不得覆盖 canonical historical artifacts。

## historical truth certification 需要什么

历史事实认证需要 as_of_date、run_id、point-in-time input lineage、source artifact hash、必要的 formula/weight/version lineage、factor source history、score component history、source quality history、exclusion/eligibility lineage，并且必须阻断 current snapshot leakage 和 post-as-of source usage。R2 默认认证状态为 `BLOCKED_OR_PARTIAL_UNLESS_PROVEN`。

## registry version 如何绑定未来 run

未来 run 必须绑定 factor_registry_version、strategy_registry_version、formula_version、weight_version、source_policy_version、eligibility_rule_version、risk_policy_version、market_regime_version 和 data_trustworthiness_policy_version。缺失任何关键版本都会阻塞官方回测、因子证据、官方动态调权、官方排名变化和绩效声明。

## 为什么 R3 应该是下一步

R2 已经定义 canonical data layer 和 run manifest 的执行前计划。下一步应为 `{NEXT_INTERNAL_STEP}`，把 V18/V19 既有结果映射到 canonical usage contract；该步骤仍不得执行物理迁移、重算、绩效声明或官方动态调权。
"""


def build_read_first(root: Path) -> str:
    v19_found = (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists()
    r1_found = (root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt").exists()
    lines = [
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if v19_found else 'FALSE'}",
        f"V19_20_R1_FOUND: {'TRUE' if r1_found else 'FALSE'}",
        f"V19_20_R1_ACCEPTED: {'TRUE' if r1_selected_r2(root) else 'FALSE'}",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        "CANONICAL_DATA_LAYER_PLAN_CREATED: TRUE",
        "RUN_MANIFEST_PLAN_CREATED: TRUE",
        "PHYSICAL_DATABASE_MIGRATION_EXECUTED: FALSE",
        "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE",
        "CLEANUP_EXECUTED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "CURRENT_ALIASES_ARE_VIEWS_NOT_FACT_SOURCES: TRUE",
        "HISTORICAL_TRUTH_CERTIFICATION_DEFAULT: BLOCKED_OR_PARTIAL_UNLESS_PROVEN",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}",
        f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]
    return "\n".join(lines) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_rows(root)
    write_csv(root / OUT["execution_plan"], execution_plan_rows(root, inputs), ["check_id", "check_status", "observed", "planning_design_only", "physical_migration_executed", "v20_started", "reason"])
    write_csv(root / OUT["folder_map"], folder_map_rows(), ["layer_id", "layer_name", "canonical_folder_proposal", "canonical_table_or_file_prefix", "purpose", "allowed_source_artifact_families", "allowed_output_artifact_families", "current_snapshot_allowed", "historical_truth_allowed", "point_in_time_required", "run_manifest_required", "input_hash_required", "output_hash_required", "schema_version_required", "owner_stage", "migration_allowed_now", "physical_write_allowed_now", "reason"])
    write_csv(root / OUT["artifact_schema"], artifact_schema_rows(), ["artifact_id", "artifact_family", "source_version", "stage_id", "as_of_date", "run_id", "layer_id", "artifact_role", "is_current_alias", "is_historical_truth", "is_governance_artifact", "hash_required", "schema_version_required", "example_canonical_id", "notes"])
    write_csv(root / OUT["manifest_plan"], manifest_plan_rows(), ["plan_id", "implementation_area", "implementation_rule", "required_before_execution_stage", "implemented_now", "physical_write_allowed_now"])
    write_csv(root / OUT["manifest_fields"], manifest_field_rows(), ["field_name", "required", "field_type", "default_for_r2", "notes"])
    write_csv(root / OUT["hash_rules"], hash_rule_rows(), ["rule_id", "rule_text", "mandatory", "r2_execution_status", "blocks_official_outputs_if_failed"])
    write_csv(root / OUT["current_alias_rules"], current_alias_rule_rows(), ["rule_id", "rule_text", "mandatory", "r2_execution_status", "blocks_official_outputs_if_failed", "addresses_prior_non_blocking_note"])
    write_csv(root / OUT["historical_rules"], historical_rule_rows(), ["rule_id", "rule_text", "certification_status_allowed_values", "default_certification_status", "r2_certifies_now", "mandatory"])
    write_csv(root / OUT["registry_rules"], registry_rule_rows(), ["version_binding_field", "required", "blocks_official_backtest_if_missing", "blocks_factor_evidence_if_missing", "blocks_official_dynamic_weighting_if_missing", "blocks_official_ranking_changes_if_missing", "blocks_performance_claims_if_missing", "reason"])
    write_csv(root / OUT["dry_run_scope"], dry_run_scope_rows(), ["candidate_area", "source_artifact_family", "target_canonical_layer", "dry_run_allowed_future", "physical_migration_allowed_now", "historical_truth_promotion_allowed_now", "official_backtest_allowed_now", "dynamic_weighting_allowed_now", "required_prerequisites", "blocker_reason"])
    write_csv(root / OUT["blocked_migration"], blocked_migration_rows(), ["action_id", "blocked_action", "blocked_now", "reason", "required_approval_before_unblock", "earliest_possible_future_stage"])
    write_csv(root / OUT["next_summary"], next_summary_rows(), ["current_patch", "status", "next_internal_step", "r3_purpose", "v20_started", "v19_21_created", "physical_migration_executed", "official_outputs_created", "reason"])
    report = build_report()
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root))
    return {
        "outputs_created": len(OUT),
        "inputs_ok": sum(1 for row in inputs if row["input_status"] == "OK"),
        "inputs_missing": sum(1 for row in inputs if row["input_status"] == "MISSING"),
        "r1_selected_r2": r1_selected_r2(root),
    }


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R1_ACCEPTED: {'TRUE' if result['r1_selected_r2'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("CANONICAL_DATA_LAYER_PLAN_CREATED: TRUE")
    print("RUN_MANIFEST_PLAN_CREATED: TRUE")
    print("PHYSICAL_DATABASE_MIGRATION_EXECUTED: FALSE")
    print("FILES_DELETED: FALSE")
    print("FILES_MOVED: FALSE")
    print("CLEANUP_EXECUTED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"OUTPUTS_CREATED: {result['outputs_created']}")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R2 canonical data layer and run manifest plan")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
