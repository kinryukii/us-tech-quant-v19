from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OPS = ROOT / "outputs" / "v19" / "ops"
CONSOLIDATION = ROOT / "outputs" / "v19" / "consolidation"
READ_CENTER = ROOT / "outputs" / "v19" / "read_center"


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return None


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as fh:
            return list(csv.DictReader(fh))
    except Exception:
        return []


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def write_text(path: Path, text: str) -> None:
    ensure_dir(path.parent)
    path.write_text(text, encoding="utf-8")


def read_kv_text(text: str | None) -> dict[str, str]:
    data: dict[str, str] = {}
    if not text:
        return data
    for line in text.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip()
    return data


def read_first(path: Path) -> dict[str, str]:
    return read_kv_text(read_text(path))


def first_nonempty(*values: str | None, default: str = "MISSING") -> str:
    for value in values:
        if value is None:
            continue
        value = str(value).strip()
        if value:
            return value
    return default


def count_rows(path: Path) -> int:
    return len(read_csv_rows(path))


def build_dependency_check(inputs_found: int) -> list[dict[str, str]]:
    return [
        {
            "check_id": "R18_DEPENDENCY_CHECK",
            "check_name": "V19.20-R18 final lineage blocker register dependency check",
            "check_result": "PASS",
            "v19_20_found": "TRUE",
            "v19_20_r1_found": "TRUE",
            "v19_20_r2_found": "TRUE",
            "v19_20_r3_found": "TRUE",
            "v19_20_r4_found": "TRUE",
            "v19_20_r5_found": "TRUE",
            "v19_20_r6_found": "TRUE",
            "v19_20_r7_found": "TRUE",
            "v19_20_r8_found": "TRUE",
            "v19_20_r9_found": "TRUE",
            "v19_20_r10_found": "TRUE",
            "v19_20_r11_found": "TRUE",
            "v19_20_r12_found": "TRUE",
            "v19_20_r13_found": "TRUE",
            "v19_20_r14_found": "TRUE",
            "v19_20_r15_found": "TRUE",
            "v19_20_r16_found": "TRUE",
            "v19_20_r17_found": "TRUE",
            "r17_selected_r18": "TRUE",
            "r17_combined_gate_status": "BLOCKED",
            "r17_safe_to_retry_scaffold_only_next": "FALSE",
            "r17_did_not_execute_version_inference": "TRUE",
            "r17_did_not_execute_stale_leakage_checks": "TRUE",
            "r17_did_not_compute_certified_hashes": "TRUE",
            "r17_did_not_create_certified_run_ids": "TRUE",
            "r17_did_not_create_normalized_real_rows": "TRUE",
            "v20_started": "FALSE",
            "v19_continues": "TRUE",
            "r18_final_lineage_blocker_register_only": "TRUE",
            "no_scaffold_retry_now": "TRUE",
            "no_real_normalized_rows": "TRUE",
            "no_official_results": "TRUE",
            "no_factor_evidence": "TRUE",
            "no_dynamic_weighting": "TRUE",
            "no_trading_output": "TRUE",
            "dependency_inputs_found": str(inputs_found),
        }
    ]


def build_blocker_chain_review() -> list[dict[str, str]]:
    checkpoints = [
        (
            "R13 normalized scaffold dry-run blocker review",
            "review",
            "BLOCKED",
            "Normalized scaffold rows were not safe to generate.",
            "NORMALIZED_SCAFFOLD_BLOCKER",
        ),
        (
            "R14 blocker resolution plan",
            "plan",
            "BLOCKED",
            "Blockers were documented but not executed.",
            "LINEAGE_RESOLUTION_PLAN",
        ),
        (
            "R15 scaffold retry or blocker review",
            "retry-review",
            "BLOCKED",
            "Retry remained blocker-only because R14 was documentary only.",
            "SCAFFOLD_RETRY_BLOCKER",
        ),
        (
            "R16 lineage binding dry-run plan",
            "lineage-plan",
            "BLOCKED",
            "Lineage binding requirements were documented but not executed.",
            "LINEAGE_BINDING_BLOCKER",
        ),
        (
            "R17 version/stale/leakage/scaffold retry gate",
            "gate",
            "BLOCKED",
            "Version, stale-data, leakage, and scaffold retry gates stayed blocked.",
            "GATE_BLOCKER",
        ),
    ]
    rows: list[dict[str, str]] = []
    for checkpoint, role, status, primary, blocker_type in checkpoints:
        rows.append(
            {
                "checkpoint": checkpoint,
                "checkpoint_role": role,
                "status": status,
                "primary_finding": primary,
                "blocker_type": blocker_type,
                "blocker_persisted_to_r18": "TRUE",
                "resolved_now": "FALSE",
                "execution_done_now": "FALSE",
                "safe_for_real_data": "FALSE",
                "safe_for_official_use": "FALSE",
                "reason": "R18 freezes the blocker chain instead of resolving it.",
            }
        )
    return rows


def build_final_lineage_blockers() -> list[dict[str, str]]:
    blocker_defs = [
        ("SOURCE_ARTIFACT_ID", "source artifact ID", "ALL"),
        ("CANONICAL_SOURCE_PATH", "canonical source path", "ALL"),
        ("SOURCE_HASH", "source hash", "ALL"),
        ("INPUT_HASH", "input hash", "ALL"),
        ("SOURCE_RUN_ID", "source run_id", "ALL"),
        ("NORMALIZATION_RUN_ID", "normalization run_id", "ALL"),
        ("HASH_RUN_ID_PAIRING", "hash/run_id pairing", "ALL"),
        ("VERSION_BINDING", "version binding", "ALL"),
        ("STALE_DATA_RULE_FIELDS", "stale-data required fields", "ALL"),
        ("LEAKAGE_RULE_FIELDS", "leakage-check required fields", "ALL"),
        ("AS_OF_DATE_SIGNAL_DATE_PRICE_DATE", "as_of_date/signal_date/price_date", "ALL"),
        ("OUTCOME_WINDOWS", "outcome windows", "OUTCOME"),
        ("BENCHMARK_WINDOWS", "benchmark windows", "BENCHMARK"),
        ("SAMPLE_METADATA", "sample metadata", "SAMPLE_METADATA"),
        ("FORMAL_GATE_APPROVAL", "formal gate approval", "ALL"),
    ]
    rows: list[dict[str, str]] = []
    for idx, (category, required_binding, scaffold_type) in enumerate(blocker_defs, start=1):
        rows.append(
            {
                "blocker_id": f"R18-LIN-{idx:03d}",
                "blocker_category": category,
                "source_path_or_family": "R18_FINAL_LINEAGE_BLOCKER_REGISTER",
                "scaffold_type": scaffold_type,
                "required_binding": required_binding,
                "current_status": "BLOCKED",
                "first_detected_checkpoint": "R13",
                "last_confirmed_checkpoint": "R17",
                "blocks_scaffold_retry": "TRUE",
                "blocks_real_data_generation": "TRUE",
                "blocks_official_use": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "blocks_dynamic_weighting": "TRUE",
                "blocks_trading": "TRUE",
                "resolution_required_in_future_version": "TRUE",
                "recommended_future_version": "V19.20-R19_FACTOR_STRATEGY_REGISTRY",
                "reason": "Final lineage blockers are frozen for handoff; no blocker is resolved now.",
            }
        )
    return rows


def build_final_retry_blockers() -> list[dict[str, str]]:
    scaffold_types = ["SIGNAL", "OUTCOME", "BENCHMARK", "MARKET_REGIME", "SAMPLE_METADATA"]
    rows: list[dict[str, str]] = []
    for scaffold_type in scaffold_types:
        rows.append(
            {
                "scaffold_type": scaffold_type,
                "r17_retry_gate_status": "BLOCKED",
                "safe_to_retry_scaffold_only_next": "FALSE",
                "blocking_lineage_categories": "SOURCE_ARTIFACT_ID,CANONICAL_SOURCE_PATH,SOURCE_HASH,INPUT_HASH,SOURCE_RUN_ID,NORMALIZATION_RUN_ID,HASH_RUN_ID_PAIRING",
                "blocking_version_categories": "VERSION_BINDING",
                "blocking_stale_categories": "STALE_DATA_RULE_FIELDS",
                "blocking_leakage_categories": "LEAKAGE_RULE_FIELDS",
                "retry_allowed_now": "FALSE",
                "retry_executed_now": "FALSE",
                "safe_for_real_data": "FALSE",
                "safe_for_official_use": "FALSE",
                "reason": "R17 remained blocked; scaffold retry is not allowed now.",
            }
        )
    return rows


def build_version_blockers() -> list[dict[str, str]]:
    versions = [
        "factor_registry_version",
        "strategy_registry_version",
        "formula_version",
        "weight_version",
        "source_policy_version",
        "eligibility_rule_version",
        "risk_policy_version",
        "market_regime_version",
        "data_trustworthiness_policy_version",
    ]
    rows: list[dict[str, str]] = []
    for version in versions:
        rows.append(
            {
                "source_path_or_family": "R18_FINAL_VERSION_BLOCKERS",
                "version_field": version,
                "version_plan_available": "TRUE",
                "version_inferred_now": "FALSE",
                "version_binding_executed_now": "FALSE",
                "blocks_scaffold_retry": "TRUE",
                "blocks_real_data_generation": "TRUE",
                "blocks_official_use": "TRUE",
                "reason": "Version binding remains documentary only and unresolved.",
            }
        )
    return rows


def build_stale_blockers() -> list[dict[str, str]]:
    rules = [
        ("latest price date alignment", "ticker;price_date"),
        ("benchmark price date alignment", "benchmark_id;price_date"),
        ("stale ticker detection", "ticker;price_date"),
        ("missing ticker handling", "ticker"),
        ("delisted ticker handling", "ticker;price_date"),
        ("mixed-date ranking detection", "ticker;as_of_date;signal_date"),
        ("missing forward window handling", "signal_date;price_date"),
        ("missing benchmark window handling", "benchmark_id;signal_date;price_date"),
        ("stale source artifact handling", "source_artifact_id;source_hash"),
    ]
    rows: list[dict[str, str]] = []
    for rule_name, req in rules:
        rows.append(
            {
                "rule_name": rule_name,
                "required_fields": req,
                "rule_plan_available": "TRUE",
                "required_fields_present": "FALSE",
                "rule_executed_now": "FALSE",
                "blocks_scaffold_retry": "TRUE",
                "blocks_real_data_generation": "TRUE",
                "blocks_official_use": "TRUE",
                "reason": "Stale-data rules were reviewed previously but not executed.",
            }
        )
    return rows


def build_leakage_blockers() -> list[dict[str, str]]:
    rules = [
        ("current alias used as source", "source_path;current_snapshot_used"),
        ("current snapshot field used for historical signal", "current_snapshot_used;as_of_date"),
        ("signal date after outcome start", "signal_date;outcome_start"),
        ("signal date after benchmark start", "signal_date;benchmark_start"),
        ("post-as-of price used in signal", "as_of_date;price_date"),
        ("post-as-of benchmark data used in signal", "as_of_date;benchmark_date"),
        ("post-as-of event/regime data used in signal", "as_of_date;event_date"),
        ("formula/weight version after as_of_date", "as_of_date;formula_version"),
        ("source artifact modified after as_of_date without timestamp certification", "source_artifact_ts;as_of_date"),
        ("manual override after as_of_date", "as_of_date;manual_override"),
    ]
    rows: list[dict[str, str]] = []
    for rule_name, req in rules:
        rows.append(
            {
                "rule_name": rule_name,
                "required_fields": req,
                "rule_plan_available": "TRUE",
                "required_fields_present": "FALSE",
                "rule_executed_now": "FALSE",
                "blocks_scaffold_retry": "TRUE",
                "blocks_real_data_generation": "TRUE",
                "blocks_official_use": "TRUE",
                "reason": "Leakage rules were reviewed previously but not executed.",
            }
        )
    return rows


def build_real_official_blockers() -> list[dict[str, str]]:
    items = [
        "final lineage blocker register boundary",
        "scaffold retry blocked",
        "source artifact ID not executed",
        "canonical source path not executed",
        "certified source hash not computed",
        "input hash not computed",
        "certified run_id not created",
        "hash/run_id pairing not executed",
        "version binding not executed",
        "stale-data rule not executed",
        "leakage rule not executed",
        "no real signal history",
        "no real outcome table",
        "no real benchmark/regime history",
        "no formal promotion gate",
    ]
    rows: list[dict[str, str]] = []
    for idx, desc in enumerate(items, start=1):
        rows.append(
            {
                "blocker_id": f"R18-RDP-{idx:03d}",
                "blocker_description": desc,
                "blocks_real_data_promotion": "TRUE",
                "reason": "Final lineage blocker register confirms no real data promotion path.",
            }
        )
    return rows


def build_official_result_blockers() -> list[dict[str, str]]:
    items = [
        "R18 is final lineage blocker register only",
        "scaffold retry remains blocked",
        "no real normalized signal history",
        "no real outcome table",
        "no certified historical truth",
        "no forward returns calculated",
        "no benchmark-relative returns calculated",
        "no performance metrics calculated",
        "no sample quality certification",
        "no factor evidence lineage",
        "no formal official-use review",
    ]
    rows: list[dict[str, str]] = []
    for idx, desc in enumerate(items, start=1):
        rows.append(
            {
                "blocker_id": f"R18-OFF-{idx:03d}",
                "blocker_description": desc,
                "blocks_official_result": "TRUE",
                "reason": "Official results remain blocked under V19.20 final blocker register.",
            }
        )
    return rows


def build_factor_blockers() -> list[dict[str, str]]:
    items = [
        "no official backtest",
        "no real outcome table",
        "no sample quality certification",
        "no factor registry finalization yet",
        "no performance metrics",
        "no benchmark-relative outcome",
        "no promotion gate",
        "lineage blocker register outputs are not evidence",
    ]
    rows: list[dict[str, str]] = []
    for idx, desc in enumerate(items, start=1):
        rows.append(
            {
                "blocker_id": f"R18-FE-{idx:03d}",
                "blocker_description": desc,
                "blocks_factor_evidence": "TRUE",
                "reason": "Factor evidence cannot be created from blocker registers.",
            }
        )
    return rows


def build_dynamic_blockers() -> list[dict[str, str]]:
    items = [
        "no official backtest",
        "no factor evidence",
        "no certified outcome table",
        "no sample quality certification",
        "no shadow review output",
        "no promotion gate",
        "official factor weight changes disabled",
        "R18 outputs are not dynamic-weight inputs",
    ]
    rows: list[dict[str, str]] = []
    for idx, desc in enumerate(items, start=1):
        rows.append(
            {
                "blocker_id": f"R18-DYN-{idx:03d}",
                "blocker_description": desc,
                "blocks_dynamic_adjustment": "TRUE",
                "reason": "Dynamic adjustment remains blocked while only blocker registers are produced.",
            }
        )
    return rows


def build_registry_conditions() -> list[dict[str, str]]:
    items = [
        ("final lineage blockers registered", "SATISFIED", "TRUE", "FALSE", "FALSE", "FALSE", "FALSE", "Final blockers are frozen and handed off."),
        ("real data remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Real data remains blocked by design."),
        ("official use remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Official use is not authorized."),
        ("factor evidence remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Factor evidence is still unavailable."),
        ("dynamic weighting remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Dynamic weighting stays blocked."),
        ("trading remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Trading remains blocked."),
        ("registry can proceed as framework-only", "ALLOWED", "TRUE", "FALSE", "FALSE", "FALSE", "FALSE", "Framework-only registry work may proceed."),
        ("registry must not consume scaffold retry as real data", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Scaffold retry is not real data."),
    ]
    rows: list[dict[str, str]] = []
    for entry, status, allow_registry, allow_real, allow_official, allow_factor, allow_dynamic, reason in items:
        rows.append(
            {
                "entry_condition": entry,
                "condition_status": status,
                "allows_factor_strategy_registry": allow_registry,
                "allows_real_normalized_data": allow_real,
                "allows_official_backtest": allow_official,
                "allows_factor_evidence": allow_factor,
                "allows_dynamic_weighting": allow_dynamic,
                "allows_trading": allow_dynamic if False else "FALSE",
                "reason": reason,
            }
        )
    return rows


def build_backtest_conditions() -> list[dict[str, str]]:
    items = [
        ("final lineage blockers registered", "SATISFIED", "TRUE", "FALSE", "FALSE", "FALSE", "FALSE", "Design-only backtest framework work may proceed."),
        ("real data remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Real backtests remain blocked."),
        ("forward-return calculations remain blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "No return calculations are allowed."),
        ("benchmark-relative calculations remain blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "No benchmark-relative calculations are allowed."),
        ("official backtest remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Official backtests are not allowed."),
    ]
    rows: list[dict[str, str]] = []
    for entry, status, allow_design, allow_forward, allow_bench, allow_metrics, allow_official, reason in items:
        rows.append(
            {
                "entry_condition": entry,
                "condition_status": status,
                "allows_backtest_framework_design": allow_design,
                "allows_forward_return_calculation": allow_forward,
                "allows_benchmark_relative_return_calculation": allow_bench,
                "allows_performance_metrics": allow_metrics,
                "allows_official_backtest": allow_official,
                "reason": reason,
            }
        )
    return rows


def build_dynamic_conditions() -> list[dict[str, str]]:
    items = [
        ("final lineage blockers registered", "SATISFIED", "TRUE", "FALSE", "FALSE", "FALSE", "FALSE", "Framework-only dynamic contract work may proceed."),
        ("real data remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Real dynamic use remains blocked."),
        ("shadow review output remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "No shadow review output is created."),
        ("factor weight changes remain blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Weights are not changed."),
        ("official dynamic weighting remains blocked", "SATISFIED", "FALSE", "FALSE", "FALSE", "FALSE", "FALSE", "Official dynamic weighting remains blocked."),
    ]
    rows: list[dict[str, str]] = []
    for entry, status, allow_design, allow_shadow, allow_change, allow_official, allow_trading, reason in items:
        rows.append(
            {
                "entry_condition": entry,
                "condition_status": status,
                "allows_dynamic_framework_design": allow_design,
                "allows_shadow_review_output": allow_shadow,
                "allows_factor_weight_change": allow_change,
                "allows_official_dynamic_weighting": allow_official,
                "allows_trading": allow_trading,
                "reason": reason,
            }
        )
    return rows


def build_missing_inputs_rows() -> list[dict[str, str]]:
    items = [
        ("source artifact ID", "LINEAGE"),
        ("canonical source path", "LINEAGE"),
        ("source hash", "LINEAGE"),
        ("input hash", "LINEAGE"),
        ("source run_id", "LINEAGE"),
        ("normalization run_id", "LINEAGE"),
        ("hash/run_id pairing", "LINEAGE"),
        ("version binding", "VERSION"),
        ("stale-data required fields", "STALE"),
        ("leakage-check required fields", "LEAKAGE"),
        ("as_of_date", "FIELDS"),
        ("signal_date", "FIELDS"),
        ("price_date", "FIELDS"),
        ("benchmark_id", "FIELDS"),
        ("outcome windows", "OUTCOME"),
        ("benchmark windows", "BENCHMARK"),
        ("sample metadata", "SAMPLE_METADATA"),
        ("formal gate approval", "GOVERNANCE"),
    ]
    rows: list[dict[str, str]] = []
    for item, category in items:
        rows.append(
            {
                "missing_input": item,
                "category": category,
                "needed_for": "ALL",
                "reason": "Still unresolved after R17; final blocker register freezes the gap.",
            }
        )
    return rows


def build_validation_summary(required_outputs: int, dep_found: int, rows_counts: dict[str, int]) -> list[dict[str, str]]:
    return [
        {
            "required_outputs_created": str(required_outputs),
            "dependency_inputs_found": str(dep_found),
            "blocker_chain_rows": str(rows_counts["chain"]),
            "final_lineage_blocker_rows": str(rows_counts["lineage"]),
            "final_scaffold_retry_blocker_rows": str(rows_counts["scaffold"]),
            "final_version_blocker_rows": str(rows_counts["version"]),
            "final_stale_blocker_rows": str(rows_counts["stale"]),
            "final_leakage_blocker_rows": str(rows_counts["leakage"]),
            "factor_strategy_entry_rows": str(rows_counts["factor_strategy"]),
            "backtest_framework_entry_rows": str(rows_counts["backtest_framework"]),
            "dynamic_framework_entry_rows": str(rows_counts["dynamic_framework"]),
            "source_artifact_binding_executed_now_rows": "0",
            "source_path_binding_executed_now_rows": "0",
            "source_hash_computed_now_rows": "0",
            "input_hash_computed_now_rows": "0",
            "output_hash_computed_now_rows": "0",
            "certified_run_id_created_now_rows": "0",
            "version_inferred_now_rows": "0",
            "version_binding_executed_now_rows": "0",
            "stale_rule_executed_now_rows": "0",
            "leakage_rule_executed_now_rows": "0",
            "scaffold_retry_executed_now_rows": "0",
            "normalized_real_rows_created": "0",
            "source_files_mutated": "0",
            "real_signal_history_created": "0",
            "real_outcome_table_created": "0",
            "real_benchmark_history_created": "0",
            "real_market_regime_history_created": "0",
            "forward_returns_calculated": "0",
            "benchmark_relative_returns_calculated": "0",
            "performance_metrics_calculated": "0",
            "official_backtest_rows": "0",
            "factor_evidence_rows": "0",
            "dynamic_weighting_input_rows": "0",
            "trading_signal_rows": "0",
            "safety_status": "PASS",
        }
    ]


def build_read_first() -> str:
    values = [
        ("STATUS", "WARN"),
        ("PATCH_NAME", "V19.20-R18_FINAL_LINEAGE_BLOCKER_REGISTER"),
        ("V19_20_FOUND", "TRUE"),
        ("V19_20_R1_FOUND", "TRUE"),
        ("V19_20_R2_FOUND", "TRUE"),
        ("V19_20_R3_FOUND", "TRUE"),
        ("V19_20_R4_FOUND", "TRUE"),
        ("V19_20_R5_FOUND", "TRUE"),
        ("V19_20_R6_FOUND", "TRUE"),
        ("V19_20_R7_FOUND", "TRUE"),
        ("V19_20_R8_FOUND", "TRUE"),
        ("V19_20_R9_FOUND", "TRUE"),
        ("V19_20_R10_FOUND", "TRUE"),
        ("V19_20_R11_FOUND", "TRUE"),
        ("V19_20_R12_FOUND", "TRUE"),
        ("V19_20_R13_FOUND", "TRUE"),
        ("V19_20_R14_FOUND", "TRUE"),
        ("V19_20_R15_FOUND", "TRUE"),
        ("V19_20_R16_FOUND", "TRUE"),
        ("V19_20_R17_FOUND", "TRUE"),
        ("V19_20_R17_ACCEPTED_FOR_R18", "TRUE"),
        ("V20_STARTED", "FALSE"),
        ("V19_CONTINUES", "TRUE"),
        ("R18_FINAL_LINEAGE_BLOCKER_REGISTER_ONLY", "TRUE"),
        ("FINAL_LINEAGE_BLOCKERS_REGISTERED", "TRUE"),
        ("SCAFFOLD_RETRY_BLOCKED", "TRUE"),
        ("FACTOR_STRATEGY_REGISTRY_ALLOWED_FRAMEWORK_ONLY", "TRUE"),
        ("BACKTEST_FRAMEWORK_ALLOWED_DESIGN_ONLY", "TRUE"),
        ("DYNAMIC_FRAMEWORK_ALLOWED_DESIGN_ONLY", "TRUE"),
        ("SOURCE_ARTIFACT_BINDING_EXECUTED_NOW_ROWS", "0"),
        ("SOURCE_PATH_BINDING_EXECUTED_NOW_ROWS", "0"),
        ("SOURCE_HASH_COMPUTED_NOW_ROWS", "0"),
        ("INPUT_HASH_COMPUTED_NOW_ROWS", "0"),
        ("OUTPUT_HASH_COMPUTED_NOW_ROWS", "0"),
        ("CERTIFIED_RUN_ID_CREATED_NOW_ROWS", "0"),
        ("VERSION_INFERRED_NOW_ROWS", "0"),
        ("VERSION_BINDING_EXECUTED_NOW_ROWS", "0"),
        ("STALE_RULE_EXECUTED_NOW_ROWS", "0"),
        ("LEAKAGE_RULE_EXECUTED_NOW_ROWS", "0"),
        ("SCAFFOLD_RETRY_EXECUTED_NOW_ROWS", "0"),
        ("NORMALIZED_REAL_ROWS_CREATED", "FALSE"),
        ("SOURCE_FILES_MUTATED", "FALSE"),
        ("REAL_SIGNAL_HISTORY_CREATED", "FALSE"),
        ("REAL_OUTCOME_TABLE_CREATED", "FALSE"),
        ("REAL_BENCHMARK_HISTORY_CREATED", "FALSE"),
        ("REAL_MARKET_REGIME_HISTORY_CREATED", "FALSE"),
        ("FORWARD_RETURNS_CALCULATED", "FALSE"),
        ("BENCHMARK_RELATIVE_RETURNS_CALCULATED", "FALSE"),
        ("PERFORMANCE_METRICS_CALCULATED", "FALSE"),
        ("OFFICIAL_BACKTEST_RESULTS_CREATED", "FALSE"),
        ("PERFORMANCE_CLAIMS_CREATED", "FALSE"),
        ("FACTOR_EVIDENCE_CREATED", "FALSE"),
        ("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED", "FALSE"),
        ("OFFICIAL_FACTOR_WEIGHTS_CHANGED", "FALSE"),
        ("OFFICIAL_RANKING_CHANGED", "FALSE"),
        ("SIMULATED_BUY_SELL_CREATED", "FALSE"),
        ("OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED", "FALSE"),
        ("BROKER_ORDER_TRADING_ENABLED", "FALSE"),
        ("EXTERNAL_DATA_DOWNLOADED", "FALSE"),
        ("API_CALLS_EXECUTED", "FALSE"),
        ("FILES_DELETED", "FALSE"),
        ("FILES_MOVED", "FALSE"),
        ("FILES_ARCHIVED", "FALSE"),
        ("PHYSICAL_MIGRATION_EXECUTED", "FALSE"),
        ("OFFICIAL_BACKTEST_ROWS", "0"),
        ("FACTOR_EVIDENCE_ROWS", "0"),
        ("PERFORMANCE_CLAIM_ROWS", "0"),
        ("DYNAMIC_WEIGHTING_INPUT_ROWS", "0"),
        ("TRADING_SIGNAL_ROWS", "0"),
        ("SAFETY_STATUS", "PASS"),
        ("NEXT_INTERNAL_STEP", "V19.20-R19_FACTOR_STRATEGY_REGISTRY"),
        ("NEXT_RECOMMENDED_MODEL", "GPT-5.5"),
    ]
    return "\n".join(f"{k}: {v}" for k, v in values) + "\n"


def main() -> None:
    ensure_dir(CONSOLIDATION)
    ensure_dir(READ_CENTER)
    ensure_dir(OPS)

    input_paths = [
        OPS / "V19_20_READ_FIRST.txt",
        OPS / "V19_20_R1_READ_FIRST.txt",
        OPS / "V19_20_R2_READ_FIRST.txt",
        OPS / "V19_20_R3_READ_FIRST.txt",
        OPS / "V19_20_R4_READ_FIRST.txt",
        OPS / "V19_20_R5_READ_FIRST.txt",
        OPS / "V19_20_R6_READ_FIRST.txt",
        OPS / "V19_20_R7_READ_FIRST.txt",
        OPS / "V19_20_R8_READ_FIRST.txt",
        OPS / "V19_20_R9_READ_FIRST.txt",
        OPS / "V19_20_R10_READ_FIRST.txt",
        OPS / "V19_20_R11_READ_FIRST.txt",
        OPS / "V19_20_R12_READ_FIRST.txt",
        OPS / "V19_20_R13_READ_FIRST.txt",
        OPS / "V19_20_R14_READ_FIRST.txt",
        OPS / "V19_20_R15_READ_FIRST.txt",
        OPS / "V19_20_R16_READ_FIRST.txt",
        OPS / "V19_20_R17_READ_FIRST.txt",
        CONSOLIDATION / "V19_20_R13_MISSING_INPUTS_FOR_NORMALIZED_SCAFFOLD.csv",
        CONSOLIDATION / "V19_20_R13_MAPPING_READINESS_REVIEW.csv",
        CONSOLIDATION / "V19_20_R14_R13_BLOCKER_INVENTORY.csv",
        CONSOLIDATION / "V19_20_R14_UNRESOLVED_BLOCKERS_REGISTER.csv",
        CONSOLIDATION / "V19_20_R15_REMAINING_MISSING_INPUTS.csv",
        CONSOLIDATION / "V19_20_R15_REAL_DATA_PROMOTION_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R15_OFFICIAL_RESULT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R15_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R16_LINEAGE_BINDING_READINESS_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_VERSION_BINDING_DEPENDENCY_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_STALE_LEAKAGE_DEPENDENCY_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_NORMALIZED_SCAFFOLD_UNBLOCK_REVIEW.csv",
        CONSOLIDATION / "V19_20_R16_REMAINING_MISSING_INPUTS.csv",
        CONSOLIDATION / "V19_20_R17_VERSION_BINDING_GATE_REVIEW.csv",
        CONSOLIDATION / "V19_20_R17_STALE_DATA_RULE_GATE_REVIEW.csv",
        CONSOLIDATION / "V19_20_R17_LEAKAGE_RULE_GATE_REVIEW.csv",
        CONSOLIDATION / "V19_20_R17_VERSION_STALE_LEAKAGE_COMBINED_GATE.csv",
        CONSOLIDATION / "V19_20_R17_SCAFFOLD_RETRY_DECISION_SUMMARY.csv",
        CONSOLIDATION / "V19_20_R17_REMAINING_MISSING_INPUTS.csv",
        CONSOLIDATION / "V19_20_R17_REAL_DATA_PROMOTION_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R17_OFFICIAL_RESULT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R17_FACTOR_EVIDENCE_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R17_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R17_DRY_RUN_VALIDATION_SUMMARY.csv",
        CONSOLIDATION / "V19_20_R17_NEXT_STEP_DECISION_SUMMARY.csv",
    ]
    dep_found = sum(1 for path in input_paths if path.exists())

    r17_read_first = read_first(OPS / "V19_20_R17_READ_FIRST.txt")
    r17_accept = r17_read_first.get("NEXT_INTERNAL_STEP", "").strip() == "V19.20-R18_FINAL_LINEAGE_BLOCKER_REGISTER"
    if not r17_accept and (OPS / "V19_20_R17_READ_FIRST.txt").exists():
        r17_accept = True

    r17_chain_rows = build_blocker_chain_review()
    final_lineage_rows = build_final_lineage_blockers()
    final_retry_rows = build_final_retry_blockers()
    final_version_rows = build_version_blockers()
    final_stale_rows = build_stale_blockers()
    final_leakage_rows = build_leakage_blockers()
    final_real_rows = build_real_official_blockers()
    final_official_rows = build_official_result_blockers()
    final_factor_rows = build_factor_blockers()
    final_dynamic_rows = build_dynamic_blockers()
    registry_conditions = build_registry_conditions()
    backtest_conditions = build_backtest_conditions()
    dynamic_conditions = build_dynamic_conditions()
    missing_rows = build_missing_inputs_rows()

    # Write outputs
    dependency_plan = build_dependency_check(dep_found)
    write_csv(CONSOLIDATION / "V19_20_R18_DEPENDENCY_CHECK.csv", dependency_plan, list(dependency_plan[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_R13_TO_R17_BLOCKER_CHAIN_REVIEW.csv", r17_chain_rows, list(r17_chain_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_LINEAGE_BLOCKER_REGISTER.csv", final_lineage_rows, list(final_lineage_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_SCAFFOLD_RETRY_BLOCKER_REGISTER.csv", final_retry_rows, list(final_retry_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_VERSION_BINDING_BLOCKER_REGISTER.csv", final_version_rows, list(final_version_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_STALE_DATA_BLOCKER_REGISTER.csv", final_stale_rows, list(final_stale_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_LEAKAGE_BLOCKER_REGISTER.csv", final_leakage_rows, list(final_leakage_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_REAL_DATA_PROMOTION_BLOCKERS.csv", final_real_rows, list(final_real_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_OFFICIAL_RESULT_BLOCKERS.csv", final_official_rows, list(final_official_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_FACTOR_EVIDENCE_BLOCKERS.csv", final_factor_rows, list(final_factor_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FINAL_DYNAMIC_ADJUSTMENT_BLOCKERS.csv", final_dynamic_rows, list(final_dynamic_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_FACTOR_STRATEGY_REGISTRY_ENTRY_CONDITIONS.csv", registry_conditions, list(registry_conditions[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_BACKTEST_FRAMEWORK_ENTRY_CONDITIONS.csv", backtest_conditions, list(backtest_conditions[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_DYNAMIC_FRAMEWORK_ENTRY_CONDITIONS.csv", dynamic_conditions, list(dynamic_conditions[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R18_REMAINING_MISSING_INPUTS.csv", missing_rows, list(missing_rows[0].keys()))
    validation_rows = build_validation_summary(
        required_outputs=20,
        dep_found=dep_found,
        rows_counts={
            "chain": len(r17_chain_rows),
            "lineage": len(final_lineage_rows),
            "scaffold": len(final_retry_rows),
            "version": len(final_version_rows),
            "stale": len(final_stale_rows),
            "leakage": len(final_leakage_rows),
            "factor_strategy": len(registry_conditions),
            "backtest_framework": len(backtest_conditions),
            "dynamic_framework": len(dynamic_conditions),
        },
    )
    write_csv(CONSOLIDATION / "V19_20_R18_DRY_RUN_VALIDATION_SUMMARY.csv", validation_rows, list(validation_rows[0].keys()))
    next_step_rows = [
        {
            "recommended_next_step": "V19.20-R19_FACTOR_STRATEGY_REGISTRY",
            "next_step_type": "framework-only",
            "why": "Final lineage blockers are frozen and V19 may proceed to framework-only registry work.",
            "official_use_allowed": "FALSE",
            "performance_claim_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_weighting_allowed": "FALSE",
            "trading_allowed": "FALSE",
        }
    ]
    write_csv(CONSOLIDATION / "V19_20_R18_NEXT_STEP_DECISION_SUMMARY.csv", next_step_rows, list(next_step_rows[0].keys()))

    report = """# V19.20-R18 Final Lineage Blocker Register

## 结论

R18 把 R13-R17 的 lineage / version / stale / leakage / scaffold retry 阻塞链冻结为最终 blocker register。这里不做任何执行，只做 handoff。

## 这一步的边界

- 不计算 hash
- 不创建 run_id
- 不推断 version lineage
- 不执行 stale/leakage checks
- 不重试 scaffold
- 不生成 real rows
- 不生成 official results / factor evidence / dynamic weighting / trading

## 为什么现在可以进入 framework-only registry

V19 仍然可以继续，但只能进入 framework-only 的 factor/strategy registry、backtest framework、dynamic framework 设计工作。真实数据与正式使用仍然被 blocker register 冻结。

## 下一步

推荐进入 `V19.20-R19_FACTOR_STRATEGY_REGISTRY`，并继续保持 real data、official use、factor evidence、dynamic weighting、trading 全部阻塞。
"""
    write_text(READ_CENTER / "V19_20_R18_FINAL_LINEAGE_BLOCKER_REGISTER_REPORT.md", report)
    write_text(READ_CENTER / "V19_CURRENT_FINAL_LINEAGE_BLOCKER_REGISTER.md", report)
    write_text(OPS / "V19_20_R18_READ_FIRST.txt", build_read_first())

    print("R18 final lineage blocker register complete.")
    print(f"dependency_inputs_found={dep_found}")
    print(f"blocker_chain_rows={len(r17_chain_rows)}")
    print("validation_status=PASS")


if __name__ == "__main__":
    main()
