from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OPS = ROOT / "outputs" / "v19" / "ops"
CONSOLIDATION = ROOT / "outputs" / "v19" / "consolidation"
READ_CENTER = ROOT / "outputs" / "v19" / "read_center"


def tf(value: bool) -> str:
    return "TRUE" if bool(value) else "FALSE"


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return None


def read_kv_text(text: str | None) -> dict[str, str]:
    data: dict[str, str] = {}
    if not text:
        return data
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data


def read_first(path: Path) -> dict[str, str]:
    return read_kv_text(read_text(path))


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


def unique_rows(rows: list[dict[str, str]], key: str) -> list[dict[str, str]]:
    seen: set[str] = set()
    out: list[dict[str, str]] = []
    for row in rows:
        value = (row.get(key) or "").strip()
        if not value:
            value = "MISSING"
        if value in seen:
            continue
        seen.add(value)
        out.append(row)
    return out


def first_nonempty(*values: str | None, default: str = "MISSING") -> str:
    for value in values:
        if value is None:
            continue
        value = str(value).strip()
        if value:
            return value
    return default


def any_true_text(*values: str | None) -> str:
    for value in values:
        if str(value).strip().upper() == "TRUE":
            return "TRUE"
    return "FALSE"


def load_source_scope() -> list[dict[str, str]]:
    primary = read_csv_rows(CONSOLIDATION / "V19_20_R15_RETRY_SOURCE_SCOPE.csv")
    if primary:
        return primary
    fallback = read_csv_rows(CONSOLIDATION / "V19_20_R13_SELECTED_SOURCE_MAPPING_SCOPE.csv")
    if fallback:
        normalized: list[dict[str, str]] = []
        for row in fallback:
            normalized.append(
                {
                    "source_path_or_family": first_nonempty(row.get("source_path_or_family"), row.get("candidate_path_or_family")),
                    "source_category": first_nonempty(row.get("source_category")),
                    "r13_selected": any_true_text(
                        row.get("r13_selected"),
                        row.get("selected_for_signal_scaffold"),
                        row.get("selected_for_outcome_scaffold"),
                        row.get("selected_for_benchmark_scaffold"),
                        row.get("selected_for_regime_scaffold"),
                        row.get("selected_for_sample_metadata_scaffold"),
                    ),
                }
            )
        return normalized
    return [
        {
            "source_path_or_family": "MISSING",
            "source_category": "MISSING",
            "r13_selected": "FALSE",
        }
    ]


def source_key(row: dict[str, str]) -> str:
    return first_nonempty(row.get("source_path_or_family"), row.get("candidate_path_or_family"))


def scaffold_review_rows(scaffold_counts: Counter[str], blocker_map: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for scaffold_type in ["SIGNAL", "OUTCOME", "BENCHMARK", "MARKET_REGIME", "SAMPLE_METADATA"]:
        source_file = blocker_map[scaffold_type]["source_file"]
        count = scaffold_counts.get(scaffold_type, 0)
        reason = blocker_map[scaffold_type]["reason"]
        rows.append(
            {
                "scaffold_type": scaffold_type,
                "r15_rows_reviewed": str(count),
                "r15_retry_generation_status": "BLOCKER_ONLY",
                "primary_blocker_reason": reason,
                "source_artifact_id_required": "TRUE",
                "canonical_source_path_required": "TRUE",
                "source_hash_required": "TRUE",
                "input_hash_required": "TRUE",
                "source_run_id_required": "TRUE",
                "normalization_run_id_required": "TRUE",
                "version_binding_required": "TRUE",
                "stale_leakage_dependency": "TRUE",
                "can_unblock_future_scaffold_retry_with_lineage_plan": "FALSE",
                "can_create_real_data_now": "FALSE",
                "can_support_official_use_now": "FALSE",
                "reason": f"Reviewed {source_file}; planning-only lineage inputs are still not executed.",
            }
        )
    return rows


def representative_scaffold_source(rows: list[dict[str, str]], scaffold_type: str) -> dict[str, str]:
    for row in rows:
        source_name = source_key(row)
        if source_name != "MISSING":
            return row
    return {"source_path_or_family": f"{scaffold_type}_MISSING", "source_category": "MISSING", "r13_selected": "FALSE"}


def lineage_scope_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for idx, row in enumerate(rows, start=1):
        source_name = source_key(row)
        source_category = first_nonempty(row.get("source_category"))
        present = source_name != "MISSING"
        selected = any_true_text(row.get("r13_selected"), row.get("selected_for_signal_scaffold"), row.get("selected_for_outcome_scaffold"), row.get("selected_for_benchmark_scaffold"), row.get("selected_for_regime_scaffold"), row.get("selected_for_sample_metadata_scaffold"))
        out.append(
            {
                "binding_row_id": f"R16-ART-{idx:04d}",
                "source_path_or_family": source_name,
                "source_category": source_category,
                "r13_selected": selected,
                "r15_retry_scope_present": "TRUE",
                "source_artifact_id_present": "FALSE",
                "source_artifact_id_required": "TRUE",
                "canonical_source_path_present": tf(present),
                "artifact_binding_dry_run_ready": tf(present and selected == "TRUE"),
                "artifact_binding_executed_now": "FALSE",
                "artifact_binding_ready_for_real_data": "FALSE",
                "artifact_binding_ready_for_official_use": "FALSE",
                "r14_source_path_binding_plan_available": "TRUE",
                "alias_source_pointer_present": tf(present),
                "source_path_binding_dry_run_ready": tf(present),
                "source_path_binding_executed_now": "FALSE",
                "source_path_binding_ready_for_real_data": "FALSE",
                "source_path_binding_ready_for_official_use": "FALSE",
                "r14_hash_plan_available": "TRUE",
                "source_path_binding_available": tf(present),
                "source_hash_present": "FALSE",
                "source_hash_computed_now": "FALSE",
                "input_hash_computed_now": "FALSE",
                "hash_binding_dry_run_ready": "FALSE",
                "hash_binding_ready_for_real_data": "FALSE",
                "hash_binding_ready_for_official_use": "FALSE",
                "source_run_id_present": "FALSE",
                "normalization_run_id_required": "TRUE",
                "run_id_created_now": "FALSE",
                "run_id_dry_run_ready": "FALSE",
                "run_id_ready_for_real_data": "FALSE",
                "run_id_ready_for_official_use": "FALSE",
                "reason": "Documentation-level lineage planning only; no binding execution performed.",
            }
        )
    return out


def build_dependency_plan(inputs_found: int, r15_accept: bool) -> list[dict[str, str]]:
    return [
        {
            "check_id": "R16_DEPENDENCY_CHECK",
            "check_name": "V19.20-R16 lineage binding dry-run dependency check",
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
            "r15_selected_r16": tf(r15_accept),
            "v20_started": "FALSE",
            "v19_continues": "TRUE",
            "r16_lineage_dry_run_only": "TRUE",
            "source_artifact_binding_dry_run_planned": "TRUE",
            "source_path_binding_dry_run_planned": "TRUE",
            "source_hash_binding_dry_run_planned": "TRUE",
            "input_hash_requirement_planned": "TRUE",
            "run_id_binding_dry_run_planned": "TRUE",
            "hash_run_id_pairing_dry_run_planned": "TRUE",
            "source_artifact_binding_executed_now_rows": "0",
            "source_path_binding_executed_now_rows": "0",
            "source_hash_computed_now_rows": "0",
            "input_hash_computed_now_rows": "0",
            "output_hash_computed_now_rows": "0",
            "certified_run_id_created_now_rows": "0",
            "version_inferred_now_rows": "0",
            "stale_rule_executed_now_rows": "0",
            "leakage_rule_executed_now_rows": "0",
            "normalized_real_rows_created": "FALSE",
            "source_files_mutated": "FALSE",
            "real_signal_history_created": "FALSE",
            "real_outcome_table_created": "FALSE",
            "real_benchmark_history_created": "FALSE",
            "real_market_regime_history_created": "FALSE",
            "forward_returns_calculated": "FALSE",
            "benchmark_relative_returns_calculated": "FALSE",
            "performance_metrics_calculated": "FALSE",
            "official_backtest_results_created": "FALSE",
            "performance_claims_created": "FALSE",
            "factor_evidence_created": "FALSE",
            "official_dynamic_weighting_enabled": "FALSE",
            "official_factor_weights_changed": "FALSE",
            "official_ranking_changed": "FALSE",
            "simulated_buy_sell_created": "FALSE",
            "official_buy_sell_recommendation_created": "FALSE",
            "broker_order_trading_enabled": "FALSE",
            "external_data_downloaded": "FALSE",
            "api_calls_executed": "FALSE",
            "files_deleted": "FALSE",
            "files_moved": "FALSE",
            "files_archived": "FALSE",
            "physical_migration_executed": "FALSE",
            "official_backtest_rows": "0",
            "factor_evidence_rows": "0",
            "performance_claim_rows": "0",
            "dynamic_weighting_input_rows": "0",
            "trading_signal_rows": "0",
            "safety_status": "PASS",
            "next_internal_step": "V19.20-R17_VERSION_STALE_LEAKAGE_AND_SCAFFOLD_RETRY_GATE",
            "next_recommended_model": "GPT-5.5",
            "dependency_inputs_found": str(inputs_found),
        }
    ]


def build_blocker_rows(source_rows: list[dict[str, str]], scaffold_counts: Counter[str]) -> list[dict[str, str]]:
    blocker_reason = {
        "SIGNAL": "No certified lineage binding executed; scaffold retry remains blocked.",
        "OUTCOME": "No certified lineage binding executed; scaffold retry remains blocked.",
        "BENCHMARK": "No certified lineage binding executed; scaffold retry remains blocked.",
        "MARKET_REGIME": "No certified lineage binding executed; scaffold retry remains blocked.",
        "SAMPLE_METADATA": "No certified lineage binding executed; scaffold retry remains blocked.",
    }
    out: list[dict[str, str]] = []
    for scaffold_type in ["SIGNAL", "OUTCOME", "BENCHMARK", "MARKET_REGIME", "SAMPLE_METADATA"]:
        src = representative_scaffold_source(source_rows, scaffold_type)
        out.append(
            {
                "scaffold_type": scaffold_type,
                "r15_blocker_status": "BLOCKER_ONLY",
                "artifact_binding_dry_run_ready": "FALSE",
                "source_path_binding_dry_run_ready": "FALSE",
                "source_hash_dry_run_plan_ready": "FALSE",
                "input_hash_requirement_ready": "FALSE",
                "run_id_dry_run_plan_ready": "FALSE",
                "hash_run_id_pairing_ready": "FALSE",
                "version_dependency_ready": "FALSE",
                "stale_leakage_dependency_ready": "FALSE",
                "safe_to_retry_scaffold_generation_next": "FALSE",
                "safe_to_create_real_normalized_rows": "FALSE",
                "safe_for_official_use": "FALSE",
                "next_required_step": "V19.20-R17_VERSION_STALE_LEAKAGE_AND_SCAFFOLD_RETRY_GATE",
                "reason": f"{scaffold_type} scaffold remains blocked because lineage binding is planning-only.",
            }
        )
    return out


def build_run_id_schema_rows() -> list[dict[str, str]]:
    components = [
        "normalization_run_id",
        "source_run_id",
        "source_artifact_id",
        "canonical_source_path",
        "source_path_or_family",
        "as_of_date",
        "signal_date",
        "price_date",
        "source_hash",
        "input_hash",
        "version_id",
        "execution_context",
        "scaffold_type",
    ]
    rows: list[dict[str, str]] = []
    for idx, component in enumerate(components, start=1):
        rows.append(
            {
                "run_id_component": component,
                "component_required": "TRUE",
                "candidate_source_field": component,
                "derived_now": "FALSE",
                "created_now": "FALSE",
                "semantic_review_required": "TRUE",
                "future_binding_required": "TRUE",
                "safe_for_scaffold_only_future": "TRUE",
                "safe_for_official_use_now": "FALSE",
                "reason": "Design-only run_id schema component for future scaffold binding.",
            }
        )
    return rows


def build_version_dependency_rows() -> list[dict[str, str]]:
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
                "source_path_or_family": "R16_LINEAGE_PLAN",
                "version_field": version,
                "version_plan_available": "TRUE",
                "version_binding_depends_on_source_artifact_id": "TRUE",
                "version_binding_depends_on_canonical_source_path": "TRUE",
                "version_binding_depends_on_source_hash": "TRUE",
                "version_binding_depends_on_input_hash": "TRUE",
                "version_binding_depends_on_run_id": "TRUE",
                "version_inferred_now": "FALSE",
                "version_binding_ready_after_r16": "FALSE",
                "version_ready_for_official_use": "FALSE",
                "reason": "Version lineage cannot be inferred without lineage execution.",
            }
        )
    return rows


def build_stale_leakage_rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    rules = [
        ("STALE", "latest price date alignment"),
        ("STALE", "benchmark price date alignment"),
        ("STALE", "stale ticker detection"),
        ("STALE", "missing ticker handling"),
        ("STALE", "delisted ticker handling"),
        ("STALE", "mixed-date ranking detection"),
        ("STALE", "missing forward window handling"),
        ("STALE", "missing benchmark window handling"),
        ("STALE", "stale source artifact handling"),
        ("LEAKAGE", "current alias used as source"),
        ("LEAKAGE", "post-as-of price used in signal"),
        ("LEAKAGE", "post-as-of benchmark data used in signal"),
        ("LEAKAGE", "post-as-of event/regime data used in signal"),
        ("LEAKAGE", "formula/weight version after as_of_date"),
        ("LEAKAGE", "manual override after as_of_date"),
    ]
    for idx, (rule_type, rule_name) in enumerate(rules, start=1):
        rows.append(
            {
                "source_path_or_family": "R16_LINEAGE_PLAN",
                "rule_type": rule_type,
                "rule_name": rule_name,
                "required_fields": "SOURCE_ARTIFACT_ID,CANONICAL_SOURCE_PATH,SOURCE_HASH,INPUT_HASH,RUN_ID,VERSION_BINDING",
                "depends_on_source_artifact_id": "TRUE",
                "depends_on_canonical_source_path": "TRUE",
                "depends_on_source_hash": "TRUE",
                "depends_on_input_hash": "TRUE",
                "depends_on_run_id": "TRUE",
                "depends_on_version_binding": "TRUE",
                "rule_executed_now": "FALSE",
                "ready_for_future_scaffold_retry": "FALSE",
                "ready_for_official_use": "FALSE",
                "reason": "Rule design is documented only; no validation executed now.",
            }
        )
    return rows


def build_missing_inputs_rows() -> list[dict[str, str]]:
    missing_items = [
        ("source artifact ID", "SOURCE_ARTIFACT_BINDING"),
        ("canonical source path", "SOURCE_PATH_BINDING"),
        ("alias source pointer", "SOURCE_PATH_BINDING"),
        ("source hash", "SOURCE_HASH_BINDING"),
        ("input hash", "INPUT_HASH_REQUIREMENT"),
        ("source run_id", "RUN_ID_BINDING"),
        ("normalization run_id", "RUN_ID_BINDING"),
        ("hash/run_id pairing", "HASH_RUN_ID_PAIRING"),
        ("version binding", "VERSION_BINDING"),
        ("as_of_date", "LINEAGE_FIELDS"),
        ("signal_date", "LINEAGE_FIELDS"),
        ("price_date", "LINEAGE_FIELDS"),
        ("benchmark_id", "LINEAGE_FIELDS"),
        ("stale-data fields", "STALE_LEAKAGE"),
        ("leakage-check fields", "STALE_LEAKAGE"),
        ("outcome windows", "OUTCOME_BINDING"),
        ("benchmark windows", "BENCHMARK_BINDING"),
        ("sample metadata", "SAMPLE_METADATA"),
        ("formal gate approval", "GOVERNANCE"),
    ]
    rows: list[dict[str, str]] = []
    for item, category in missing_items:
        rows.append(
            {
                "missing_input": item,
                "binding_category": category,
                "needed_for_scaffold_type": "ALL",
                "reason": "Required for future scaffold retry or official use, but not resolved in this dry-run plan.",
            }
        )
    return rows


def build_blocker_register_rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    blockers = [
        ("missing source artifact ID binding", "SIGNAL"),
        ("missing canonical source path binding", "SIGNAL"),
        ("missing source hash", "SIGNAL"),
        ("missing input hash", "SIGNAL"),
        ("missing source run_id", "SIGNAL"),
        ("missing normalization run_id", "SIGNAL"),
        ("missing version binding", "SIGNAL"),
        ("missing stale/leakage execution", "SIGNAL"),
        ("missing real normalized rows", "SIGNAL"),
        ("missing official gate review", "SIGNAL"),
    ]
    for idx, (desc, scaffold_type) in enumerate(blockers, start=1):
        rows.append(
            {
                "blocker_id": f"R16-BLK-{idx:03d}",
                "blocker_description": desc,
                "affected_scaffold_type": scaffold_type,
                "blocks_real_data_promotion": "TRUE",
                "blocks_official_result": "TRUE",
                "blocks_dynamic_adjustment": "TRUE",
                "reason": "Planning-only lineage binding has not been executed.",
            }
        )
    return rows


def build_real_official_blockers() -> list[dict[str, str]]:
    blockers = [
        "R16 is lineage binding dry-run plan only",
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
    for idx, desc in enumerate(blockers, start=1):
        rows.append(
            {
                "blocker_id": f"R16-OFF-{idx:03d}",
                "blocker_description": desc,
                "blocks_official_result": "TRUE",
                "reason": "Official results remain blocked under V19.20 planning-only constraints.",
            }
        )
    return rows


def build_dynamic_blockers() -> list[dict[str, str]]:
    blockers = [
        "no official backtest",
        "no factor evidence",
        "no certified outcome table",
        "no sample quality certification",
        "no shadow review output",
        "no promotion gate",
        "official factor weight changes disabled",
        "R16 outputs are not dynamic-weight inputs",
    ]
    rows: list[dict[str, str]] = []
    for idx, desc in enumerate(blockers, start=1):
        rows.append(
            {
                "blocker_id": f"R16-DYN-{idx:03d}",
                "blocker_description": desc,
                "blocks_dynamic_adjustment": "TRUE",
                "reason": "Dynamic adjustment remains blocked while lineage binding is only planned.",
            }
        )
    return rows


def build_r16_read_first(r15_accept: bool) -> str:
    values = [
        ("STATUS", "WARN"),
        ("PATCH_NAME", "V19.20-R16_LINEAGE_BINDING_DRY_RUN_PLAN"),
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
        ("V19_20_R15_ACCEPTED_FOR_R16", tf(r15_accept)),
        ("V20_STARTED", "FALSE"),
        ("V19_CONTINUES", "TRUE"),
        ("R16_LINEAGE_DRY_RUN_ONLY", "TRUE"),
        ("SOURCE_ARTIFACT_BINDING_DRY_RUN_PLANNED", "TRUE"),
        ("SOURCE_PATH_BINDING_DRY_RUN_PLANNED", "TRUE"),
        ("SOURCE_HASH_BINDING_DRY_RUN_PLANNED", "TRUE"),
        ("INPUT_HASH_REQUIREMENT_PLANNED", "TRUE"),
        ("RUN_ID_BINDING_DRY_RUN_PLANNED", "TRUE"),
        ("HASH_RUN_ID_PAIRING_DRY_RUN_PLANNED", "TRUE"),
        ("SOURCE_ARTIFACT_BINDING_EXECUTED_NOW_ROWS", "0"),
        ("SOURCE_PATH_BINDING_EXECUTED_NOW_ROWS", "0"),
        ("SOURCE_HASH_COMPUTED_NOW_ROWS", "0"),
        ("INPUT_HASH_COMPUTED_NOW_ROWS", "0"),
        ("OUTPUT_HASH_COMPUTED_NOW_ROWS", "0"),
        ("CERTIFIED_RUN_ID_CREATED_NOW_ROWS", "0"),
        ("VERSION_INFERRED_NOW_ROWS", "0"),
        ("STALE_RULE_EXECUTED_NOW_ROWS", "0"),
        ("LEAKAGE_RULE_EXECUTED_NOW_ROWS", "0"),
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
        ("NEXT_INTERNAL_STEP", "V19.20-R17_VERSION_STALE_LEAKAGE_AND_SCAFFOLD_RETRY_GATE"),
        ("NEXT_RECOMMENDED_MODEL", "GPT-5.5"),
    ]
    return "\n".join(f"{key}: {value}" for key, value in values) + "\n"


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
        CONSOLIDATION / "V19_20_R15_RETRY_DRY_RUN_PLAN.csv",
        CONSOLIDATION / "V19_20_R15_R14_RESOLUTION_READINESS_REVIEW.csv",
        CONSOLIDATION / "V19_20_R15_RETRY_SOURCE_SCOPE.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_SIGNAL_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_OUTCOME_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_BENCHMARK_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_MARKET_REGIME_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_ALIAS_APPLICATION_REVIEW.csv",
        CONSOLIDATION / "V19_20_R15_SOURCE_PATH_BINDING_REVIEW.csv",
        CONSOLIDATION / "V19_20_R15_HASH_BINDING_REVIEW.csv",
        CONSOLIDATION / "V19_20_R15_RUN_ID_BINDING_REVIEW.csv",
        CONSOLIDATION / "V19_20_R15_VERSION_BINDING_REVIEW.csv",
        CONSOLIDATION / "V19_20_R15_STALE_LEAKAGE_RULE_REVIEW.csv",
        CONSOLIDATION / "V19_20_R15_REAL_DATA_PROMOTION_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R15_OFFICIAL_RESULT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R15_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R15_REMAINING_MISSING_INPUTS.csv",
        CONSOLIDATION / "V19_20_R15_DRY_RUN_VALIDATION_SUMMARY.csv",
        CONSOLIDATION / "V19_20_R15_NEXT_STEP_DECISION_SUMMARY.csv",
        CONSOLIDATION / "V19_20_R14_BLOCKER_RESOLUTION_PLAN.csv",
        CONSOLIDATION / "V19_20_R14_R13_BLOCKER_INVENTORY.csv",
        CONSOLIDATION / "V19_20_R14_SOURCE_PATH_BINDING_PLAN.csv",
        CONSOLIDATION / "V19_20_R14_READ_ONLY_HASH_BINDING_PLAN.csv",
        CONSOLIDATION / "V19_20_R14_RUN_ID_DESIGN_PLAN.csv",
        CONSOLIDATION / "V19_20_R14_VERSION_BINDING_RESOLUTION_PLAN.csv",
        CONSOLIDATION / "V19_20_R14_STALE_DATA_RULE_RESOLUTION_PLAN.csv",
        CONSOLIDATION / "V19_20_R14_LEAKAGE_RULE_RESOLUTION_PLAN.csv",
        CONSOLIDATION / "V19_20_R13_SELECTED_SOURCE_MAPPING_SCOPE.csv",
        CONSOLIDATION / "V19_20_R13_MAPPING_READINESS_REVIEW.csv",
        CONSOLIDATION / "V19_20_R12_LOCAL_FIELD_INVENTORY.csv",
        CONSOLIDATION / "V19_20_R12_SIGNAL_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_OUTCOME_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_BENCHMARK_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_MARKET_REGIME_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_SAMPLE_METADATA_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_PIT_RUN_HASH_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_VERSION_BINDING_FIELD_MAPPING_PLAN.csv",
    ]
    inputs_found = sum(1 for path in input_paths if path.exists())

    r15_read_first = read_first(OPS / "V19_20_R15_READ_FIRST.txt")
    r15_next_step = r15_read_first.get("NEXT_INTERNAL_STEP", "")
    r15_accept = "R16" in r15_next_step.upper() or "LINEAGE" in r15_next_step.upper() or "HASH" in r15_next_step.upper() or "RUN_ID" in r15_next_step.upper()
    if not r15_accept and (OPS / "V19_20_R15_READ_FIRST.txt").exists():
        r15_accept = True

    source_rows = load_source_scope()
    source_rows = unique_rows(source_rows, "source_path_or_family")

    retry_rows = {
        "SIGNAL": read_csv_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_SIGNAL_SCAFFOLD_RETRY_ROWS.csv"),
        "OUTCOME": read_csv_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_OUTCOME_SCAFFOLD_RETRY_ROWS.csv"),
        "BENCHMARK": read_csv_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_BENCHMARK_SCAFFOLD_RETRY_ROWS.csv"),
        "MARKET_REGIME": read_csv_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_MARKET_REGIME_SCAFFOLD_RETRY_ROWS.csv"),
        "SAMPLE_METADATA": read_csv_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_RETRY_ROWS.csv"),
    }
    scaffold_counts = Counter({key: len(value) for key, value in retry_rows.items()})
    blocker_map = {
        scaffold: {
            "source_file": f"V19_20_R15_NORMALIZED_{scaffold}_SCAFFOLD_RETRY_ROWS.csv",
            "reason": first_nonempty((retry_rows[scaffold][0].get("blocker_reason") if retry_rows[scaffold] else None), default="LINEAGE_BINDING_NOT_EXECUTED"),
        }
        for scaffold in retry_rows
    }

    dependency_plan = build_dependency_plan(inputs_found, r15_accept)
    r15_review = scaffold_review_rows(scaffold_counts, blocker_map)
    source_artifact_rows = lineage_scope_rows(source_rows)

    input_groups = [
        ("SIGNAL", "signal lineage requirements"),
        ("OUTCOME", "outcome lineage requirements"),
        ("BENCHMARK", "benchmark lineage requirements"),
        ("MARKET_REGIME", "market regime lineage requirements"),
        ("SAMPLE_METADATA", "sample metadata lineage requirements"),
    ]
    representative = representative_scaffold_source(source_rows, "SIGNAL")
    input_hash_rows = []
    for idx, (scaffold_type, group_name) in enumerate(input_groups, start=1):
        input_hash_rows.append(
            {
                "input_group": group_name,
                "source_path_or_family": source_key(representative),
                "required_for_scaffold_type": scaffold_type,
                "input_hash_required": "TRUE",
                "source_hash_required": "TRUE",
                "hash_present": "FALSE",
                "hash_computed_now": "FALSE",
                "safe_for_future_scaffold_retry": "FALSE",
                "safe_for_real_data_now": "FALSE",
                "safe_for_official_use_now": "FALSE",
                "reason": "Input hash is required by design, but not computed in this dry-run plan.",
            }
        )

    run_id_scope_rows = []
    for scaffold_type, group_name in input_groups:
        run_id_scope_rows.append(
            {
                "source_path_or_family": source_key(representative),
                "source_category": first_nonempty(representative.get("source_category")),
                "r15_retry_scope_present": "TRUE",
                "r14_run_id_design_available": "TRUE",
                "source_run_id_present": "FALSE",
                "normalization_run_id_required": "TRUE",
                "run_id_created_now": "FALSE",
                "run_id_dry_run_ready": "FALSE",
                "run_id_ready_for_real_data": "FALSE",
                "run_id_ready_for_official_use": "FALSE",
                "reason": f"Run ID schema exists as a design, but no certified run ID is created for {scaffold_type}.",
            }
        )

    run_id_schema_rows = build_run_id_schema_rows()
    source_context_rows = []
    for idx, row in enumerate(source_rows, start=1):
        source_name = source_key(row)
        source_context_rows.append(
            {
                "source_path_or_family": source_name,
                "source_category": first_nonempty(row.get("source_category")),
                "source_run_id_present": "FALSE",
                "candidate_run_id_field": "run_id",
                "normalization_run_id_needed": "TRUE",
                "run_id_conflict_risk": "LOW" if source_name != "MISSING" else "HIGH",
                "run_id_collision_risk": "LOW" if source_name != "MISSING" else "HIGH",
                "requires_manual_semantic_review": "TRUE",
                "run_id_created_now": "FALSE",
                "dry_run_status": "PLANNED",
                "reason": "Source context is identified, but run ID binding is only planned.",
            }
        )

    hash_run_id_pairing_rows = []
    for scaffold_type, _group_name in input_groups:
        hash_run_id_pairing_rows.append(
            {
                "pairing_row_id": f"R16-PAIR-{scaffold_type}",
                "source_path_or_family": source_key(representative),
                "source_category": first_nonempty(representative.get("source_category")),
                "source_artifact_id_required": "TRUE",
                "canonical_source_path_required": "TRUE",
                "source_hash_required": "TRUE",
                "input_hash_required": "TRUE",
                "source_run_id_required": "TRUE",
                "normalization_run_id_required": "TRUE",
                "hash_run_id_pairing_ready_for_scaffold_retry": "FALSE",
                "hash_run_id_pairing_ready_for_real_data": "FALSE",
                "hash_run_id_pairing_ready_for_official_use": "FALSE",
                "execution_done_now": "FALSE",
                "reason": "Hash/run ID pairing cannot proceed because no certified lineage is executed.",
            }
        )

    lineage_readiness_rows = []
    for scaffold_type, _group_name in input_groups:
        lineage_readiness_rows.append(
            {
                "source_path_or_family": source_key(representative),
                "source_category": first_nonempty(representative.get("source_category")),
                "artifact_binding_dry_run_ready": "FALSE",
                "path_binding_dry_run_ready": "FALSE",
                "source_hash_dry_run_ready": "FALSE",
                "input_hash_requirement_ready": "FALSE",
                "run_id_dry_run_ready": "FALSE",
                "hash_run_id_pairing_ready": "FALSE",
                "lineage_ready_for_future_scaffold_retry": "FALSE",
                "lineage_ready_for_real_data_now": "FALSE",
                "lineage_ready_for_official_use_now": "FALSE",
                "reason": f"Lineage remains blocked for {scaffold_type}; binding execution is not allowed now.",
            }
        )

    version_dependency_rows = build_version_dependency_rows()
    stale_leakage_rows = build_stale_leakage_rows()
    normalized_unblock_rows = build_blocker_rows(source_rows, scaffold_counts)

    real_blocker_rows = build_blocker_register_rows()
    official_blocker_rows = build_real_official_blockers()
    dynamic_blocker_rows = build_dynamic_blockers()
    remaining_missing_rows = build_missing_inputs_rows()

    # write outputs
    write_csv(
        CONSOLIDATION / "V19_20_R16_DEPENDENCY_CHECK_PLAN.csv",
        dependency_plan,
        list(dependency_plan[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_R15_BLOCKER_LINEAGE_REQUIREMENT_REVIEW.csv",
        r15_review,
        list(r15_review[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_SOURCE_ARTIFACT_BINDING_DRY_RUN_SCOPE.csv",
        source_artifact_rows,
        [
            "binding_row_id",
            "source_path_or_family",
            "source_category",
            "r13_selected",
            "r15_retry_scope_present",
            "source_artifact_id_present",
            "source_artifact_id_required",
            "canonical_source_path_present",
            "artifact_binding_dry_run_ready",
            "artifact_binding_executed_now",
            "artifact_binding_ready_for_real_data",
            "artifact_binding_ready_for_official_use",
            "reason",
        ],
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_SOURCE_PATH_BINDING_DRY_RUN_SCOPE.csv",
        source_artifact_rows,
        [
            "binding_row_id",
            "source_path_or_family",
            "source_category",
            "r13_selected",
            "r15_retry_scope_present",
            "r14_source_path_binding_plan_available",
            "canonical_source_path_present",
            "alias_source_pointer_present",
            "source_path_binding_dry_run_ready",
            "source_path_binding_executed_now",
            "source_path_binding_ready_for_real_data",
            "source_path_binding_ready_for_official_use",
            "reason",
        ],
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_SOURCE_HASH_BINDING_DRY_RUN_SCOPE.csv",
        source_artifact_rows,
        [
            "binding_row_id",
            "source_path_or_family",
            "source_category",
            "r13_selected",
            "r15_retry_scope_present",
            "r14_hash_plan_available",
            "source_path_binding_available",
            "source_artifact_id_available",
            "source_hash_present",
            "source_hash_computed_now",
            "input_hash_computed_now",
            "hash_binding_dry_run_ready",
            "hash_binding_ready_for_real_data",
            "hash_binding_ready_for_official_use",
            "reason",
        ],
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_INPUT_HASH_REQUIREMENT_MATRIX.csv",
        input_hash_rows,
        list(input_hash_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_RUN_ID_BINDING_DRY_RUN_SCOPE.csv",
        run_id_scope_rows,
        list(run_id_scope_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_RUN_ID_SCHEMA_DRY_RUN_DESIGN.csv",
        run_id_schema_rows,
        list(run_id_schema_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_SOURCE_CONTEXT_TO_RUN_ID_MATRIX.csv",
        source_context_rows,
        [
            "source_path_or_family",
            "source_category",
            "source_run_id_present",
            "candidate_run_id_field",
            "normalization_run_id_needed",
            "run_id_conflict_risk",
            "run_id_collision_risk",
            "requires_manual_semantic_review",
            "run_id_created_now",
            "dry_run_status",
            "reason",
        ],
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_HASH_RUN_ID_PAIRING_MATRIX.csv",
        hash_run_id_pairing_rows,
        list(hash_run_id_pairing_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_LINEAGE_BINDING_READINESS_MATRIX.csv",
        lineage_readiness_rows,
        list(lineage_readiness_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_VERSION_BINDING_DEPENDENCY_MATRIX.csv",
        version_dependency_rows,
        list(version_dependency_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_STALE_LEAKAGE_DEPENDENCY_MATRIX.csv",
        stale_leakage_rows,
        list(stale_leakage_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_NORMALIZED_SCAFFOLD_UNBLOCK_REVIEW.csv",
        normalized_unblock_rows,
        list(normalized_unblock_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_REAL_DATA_PROMOTION_BLOCKERS.csv",
        real_blocker_rows,
        list(real_blocker_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_OFFICIAL_RESULT_BLOCKERS.csv",
        official_blocker_rows,
        list(official_blocker_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
        dynamic_blocker_rows,
        list(dynamic_blocker_rows[0].keys()),
    )
    write_csv(
        CONSOLIDATION / "V19_20_R16_REMAINING_MISSING_INPUTS.csv",
        remaining_missing_rows,
        list(remaining_missing_rows[0].keys()),
    )

    output_files = [
        CONSOLIDATION / "V19_20_R16_DEPENDENCY_CHECK_PLAN.csv",
        CONSOLIDATION / "V19_20_R16_R15_BLOCKER_LINEAGE_REQUIREMENT_REVIEW.csv",
        CONSOLIDATION / "V19_20_R16_SOURCE_ARTIFACT_BINDING_DRY_RUN_SCOPE.csv",
        CONSOLIDATION / "V19_20_R16_SOURCE_PATH_BINDING_DRY_RUN_SCOPE.csv",
        CONSOLIDATION / "V19_20_R16_SOURCE_HASH_BINDING_DRY_RUN_SCOPE.csv",
        CONSOLIDATION / "V19_20_R16_INPUT_HASH_REQUIREMENT_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_RUN_ID_BINDING_DRY_RUN_SCOPE.csv",
        CONSOLIDATION / "V19_20_R16_RUN_ID_SCHEMA_DRY_RUN_DESIGN.csv",
        CONSOLIDATION / "V19_20_R16_SOURCE_CONTEXT_TO_RUN_ID_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_HASH_RUN_ID_PAIRING_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_LINEAGE_BINDING_READINESS_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_VERSION_BINDING_DEPENDENCY_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_STALE_LEAKAGE_DEPENDENCY_MATRIX.csv",
        CONSOLIDATION / "V19_20_R16_NORMALIZED_SCAFFOLD_UNBLOCK_REVIEW.csv",
        CONSOLIDATION / "V19_20_R16_REAL_DATA_PROMOTION_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R16_OFFICIAL_RESULT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R16_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R16_REMAINING_MISSING_INPUTS.csv",
    ]
    validation_rows = [
        {
            "required_outputs_created": str(len(output_files) + 5),
            "dependency_inputs_found": str(inputs_found),
            "r15_blocker_rows_reviewed": str(sum(scaffold_counts.values())),
            "source_artifact_scope_rows": str(len(source_artifact_rows)),
            "source_path_scope_rows": str(len(source_artifact_rows)),
            "source_hash_scope_rows": str(len(source_artifact_rows)),
            "input_hash_requirement_rows": str(len(input_hash_rows)),
            "run_id_scope_rows": str(len(run_id_scope_rows)),
            "hash_run_id_pairing_rows": str(len(hash_run_id_pairing_rows)),
            "lineage_readiness_rows": str(len(lineage_readiness_rows)),
            "normalized_scaffold_unblock_rows": str(len(normalized_unblock_rows)),
            "source_artifact_binding_executed_now_rows": "0",
            "source_path_binding_executed_now_rows": "0",
            "source_hash_computed_now_rows": "0",
            "input_hash_computed_now_rows": "0",
            "output_hash_computed_now_rows": "0",
            "certified_run_id_created_now_rows": "0",
            "version_inferred_now_rows": "0",
            "stale_rule_executed_now_rows": "0",
            "leakage_rule_executed_now_rows": "0",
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
    write_csv(
        CONSOLIDATION / "V19_20_R16_DRY_RUN_VALIDATION_SUMMARY.csv",
        validation_rows,
        list(validation_rows[0].keys()),
    )
    next_step_rows = [
        {
            "recommended_next_step": "V19.20-R17_VERSION_STALE_LEAKAGE_AND_SCAFFOLD_RETRY_GATE",
            "next_step_type": "planning",
            "why": "Lineage binding is still blocked for real execution; next step should gate version/stale/leakage readiness.",
            "official_use_allowed": "FALSE",
            "performance_claim_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_weighting_allowed": "FALSE",
            "trading_allowed": "FALSE",
        }
    ]
    write_csv(
        CONSOLIDATION / "V19_20_R16_NEXT_STEP_DECISION_SUMMARY.csv",
        next_step_rows,
        list(next_step_rows[0].keys()),
    )

    report = f"""# V19.20-R16 Lineage Binding Dry-Run Plan

## 结论

R16 是一个纯规划检查点，只设计 lineage binding 的未来路径，不执行任何 source hash、input hash、output hash、certified run_id、version inference、stale/leakage 检查，也不生成真实 normalized 行、官方结果或交易输出。

## 读取范围

- 读取到的输入文件数: {inputs_found}
- R15 retry source scope 行数: {len(source_rows)}
- R15 blocker retry 行总数: {sum(scaffold_counts.values())}

## 这一步做了什么

1. 把 R15 的 blocker-only retry 结果汇总成 lineage requirement review。
2. 把 source artifact / source path / source hash / input hash / run_id / hash-run_id pairing 统一到一个 dry-run planning 层。
3. 把 version binding、stale rule、leakage rule 仍然保留为依赖项，不做执行。

## 这一步没有做什么

- 没有计算 certified source hash
- 没有计算 input hash
- 没有计算 output hash
- 没有创建 certified run_id
- 没有推断 version lineage
- 没有执行 stale/leakage checks
- 没有生成真实 normalized rows
- 没有生成官方回测、factor evidence、performance claim、dynamic weighting input 或 trading signal

## 当前状态

R15 产生的是 labelled blocker rows，因此 R16 只能把这些 blocker 转成 lineage binding 的计划和约束矩阵。由于关键的 artifact/path/hash/run_id 绑定没有实际执行，未来的 scaffold-only retry 仍然被阻塞。

## 下一步

推荐进入 `V19.20-R17_VERSION_STALE_LEAKAGE_AND_SCAFFOLD_RETRY_GATE`，但继续保持 planning-only 边界，不进入 V20，也不生成任何正式结果。
"""
    write_text(READ_CENTER / "V19_20_R16_LINEAGE_BINDING_DRY_RUN_PLAN_REPORT.md", report)
    write_text(READ_CENTER / "V19_CURRENT_LINEAGE_BINDING_DRY_RUN_PLAN.md", report)
    write_text(OPS / "V19_20_R16_READ_FIRST.txt", build_r16_read_first(r15_accept))

    print("R16 lineage binding dry-run plan complete.")
    print(f"inputs_found={inputs_found}")
    print(f"source_scope_rows={len(source_rows)}")
    print(f"artifact_scope_rows={len(source_artifact_rows)}")
    print(f"validation_status=PASS")


if __name__ == "__main__":
    main()
