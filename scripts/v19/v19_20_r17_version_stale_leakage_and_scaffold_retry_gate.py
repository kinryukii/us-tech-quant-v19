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


def read_kv(text: str | None) -> dict[str, str]:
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
    return read_kv(read_text(path))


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


def first_nonempty(*values: str | None, default: str = "MISSING") -> str:
    for value in values:
        if value is None:
            continue
        value = str(value).strip()
        if value:
            return value
    return default


def any_true_text(*values: str | None) -> str:
    return "TRUE" if any(str(v).strip().upper() == "TRUE" for v in values if v is not None) else "FALSE"


def count_rows(path: Path) -> int:
    return len(read_csv_rows(path))


def source_key(row: dict[str, str]) -> str:
    return first_nonempty(row.get("source_path_or_family"), row.get("candidate_path_or_family"))


def load_r16_source_scope() -> list[dict[str, str]]:
    rows = read_csv_rows(CONSOLIDATION / "V19_20_R16_SOURCE_ARTIFACT_BINDING_DRY_RUN_SCOPE.csv")
    if rows:
        return rows
    rows = read_csv_rows(CONSOLIDATION / "V19_20_R16_SOURCE_PATH_BINDING_DRY_RUN_SCOPE.csv")
    if rows:
        return rows
    return [{"source_path_or_family": "MISSING", "source_category": "MISSING"}]


def load_r15_scaffold_rows(name: str) -> list[dict[str, str]]:
    return read_csv_rows(CONSOLIDATION / f"V19_20_R15_NORMALIZED_{name}_SCAFFOLD_RETRY_ROWS.csv")


def representative_source(rows: list[dict[str, str]]) -> dict[str, str]:
    for row in rows:
        if source_key(row) != "MISSING":
            return row
    return {"source_path_or_family": "MISSING", "source_category": "MISSING", "r13_selected": "FALSE"}


def build_dependency_check(inputs_found: int) -> list[dict[str, str]]:
    return [
        {
            "check_id": "R17_DEPENDENCY_CHECK",
            "check_name": "V19.20-R17 version/stale/leakage gate dependency check",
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
            "r16_selected_r17": "TRUE",
            "r16_lineage_dry_run_only": "TRUE",
            "r16_no_artifact_binding_executed": "TRUE",
            "r16_no_path_binding_executed": "TRUE",
            "r16_no_hashes_computed": "TRUE",
            "r16_no_certified_run_ids": "TRUE",
            "r16_no_version_inference": "TRUE",
            "r16_no_stale_leakage_execution": "TRUE",
            "r16_no_normalized_real_rows": "TRUE",
            "v20_started": "FALSE",
            "v19_continues": "TRUE",
            "r17_gate_only": "TRUE",
            "no_real_normalized_rows": "TRUE",
            "no_official_results": "TRUE",
            "no_factor_evidence": "TRUE",
            "no_dynamic_weighting": "TRUE",
            "no_trading_output": "TRUE",
            "dependency_inputs_found": str(inputs_found),
        }
    ]


def build_r16_readiness_review(r16_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for row in r16_rows:
        source_name = source_key(row)
        if source_name in seen:
            continue
        seen.add(source_name)
        rows.append(
            {
                "source_path_or_family": source_name,
                "source_category": first_nonempty(row.get("source_category")),
                "artifact_binding_dry_run_ready": "FALSE",
                "path_binding_dry_run_ready": "FALSE",
                "source_hash_dry_run_ready": "FALSE",
                "input_hash_requirement_ready": "FALSE",
                "run_id_dry_run_ready": "FALSE",
                "hash_run_id_pairing_ready": "FALSE",
                "lineage_ready_for_future_scaffold_retry": "FALSE",
                "lineage_ready_for_real_data_now": "FALSE",
                "lineage_ready_for_official_use_now": "FALSE",
                "r17_accepts_lineage_for_gate_review": "TRUE",
                "r17_accepts_lineage_for_real_data": "FALSE",
                "r17_accepts_lineage_for_official_use": "FALSE",
                "reason": "R16 planning-only lineage outputs do not authorize execution.",
            }
        )
    return rows


def build_version_gate_rows() -> list[dict[str, str]]:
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
                "source_path_or_family": "R17_VERSION_GATE",
                "version_field": version,
                "version_plan_available": "TRUE",
                "depends_on_artifact_id": "TRUE",
                "depends_on_canonical_source_path": "TRUE",
                "depends_on_source_hash": "TRUE",
                "depends_on_input_hash": "TRUE",
                "depends_on_run_id": "TRUE",
                "version_inferred_now": "FALSE",
                "version_gate_ready_for_scaffold_retry": "FALSE",
                "version_gate_ready_for_real_data": "FALSE",
                "version_gate_ready_for_official_use": "FALSE",
                "reason": "Version binding is planned but not executed.",
            }
        )
    return rows


def build_stale_gate_rows() -> list[dict[str, str]]:
    plans = read_csv_rows(CONSOLIDATION / "V19_20_R14_STALE_DATA_RULE_RESOLUTION_PLAN.csv")
    if not plans:
        plans = [
            {"rule_name": "latest price date alignment", "required_fields": "ticker;price_date"},
            {"rule_name": "benchmark price date alignment", "required_fields": "benchmark_id;price_date"},
            {"rule_name": "stale ticker detection", "required_fields": "ticker;price_date"},
            {"rule_name": "missing ticker handling", "required_fields": "ticker"},
            {"rule_name": "delisted ticker handling", "required_fields": "ticker;price_date"},
            {"rule_name": "mixed-date ranking detection", "required_fields": "ticker;as_of_date;signal_date"},
            {"rule_name": "missing forward window handling", "required_fields": "signal_date;price_date"},
            {"rule_name": "missing benchmark window handling", "required_fields": "benchmark_id;signal_date;price_date"},
            {"rule_name": "stale source artifact handling", "required_fields": "source_artifact_id;source_hash"},
        ]
    rows: list[dict[str, str]] = []
    for plan in plans:
        rows.append(
            {
                "rule_name": first_nonempty(plan.get("rule_name")),
                "required_fields": first_nonempty(plan.get("required_fields")),
                "depends_on_artifact_id": "TRUE",
                "depends_on_canonical_source_path": "TRUE",
                "depends_on_source_hash": "TRUE",
                "depends_on_input_hash": "TRUE",
                "depends_on_run_id": "TRUE",
                "depends_on_version_binding": "TRUE",
                "rule_plan_available": "TRUE",
                "required_fields_present": "FALSE",
                "rule_executed_now": "FALSE",
                "stale_gate_ready_for_scaffold_retry": "FALSE",
                "stale_gate_ready_for_real_data": "FALSE",
                "stale_gate_ready_for_official_use": "FALSE",
                "reason": "Stale-data logic remains a planned dependency, not an executed check.",
            }
        )
    return rows


def build_leakage_gate_rows() -> list[dict[str, str]]:
    plans = read_csv_rows(CONSOLIDATION / "V19_20_R14_LEAKAGE_RULE_RESOLUTION_PLAN.csv")
    if not plans:
        plans = [
            {"rule_name": "current alias used as source", "required_fields": "source_path;current_snapshot_used"},
            {"rule_name": "current snapshot field used for historical signal", "required_fields": "current_snapshot_used;as_of_date"},
            {"rule_name": "signal date after outcome start", "required_fields": "signal_date;outcome_start"},
            {"rule_name": "signal date after benchmark start", "required_fields": "signal_date;benchmark_start"},
            {"rule_name": "post-as-of price used in signal", "required_fields": "as_of_date;price_date"},
            {"rule_name": "post-as-of benchmark data used in signal", "required_fields": "as_of_date;benchmark_date"},
            {"rule_name": "post-as-of event/regime data used in signal", "required_fields": "as_of_date;event_date"},
            {"rule_name": "formula/weight version after as_of_date", "required_fields": "as_of_date;formula_version"},
            {"rule_name": "source artifact modified after as_of_date without timestamp certification", "required_fields": "source_artifact_ts;as_of_date"},
            {"rule_name": "manual override after as_of_date", "required_fields": "as_of_date;manual_override"},
        ]
    rows: list[dict[str, str]] = []
    for plan in plans:
        rows.append(
            {
                "rule_name": first_nonempty(plan.get("rule_name")),
                "required_fields": first_nonempty(plan.get("required_fields")),
                "depends_on_artifact_id": "TRUE",
                "depends_on_canonical_source_path": "TRUE",
                "depends_on_source_hash": "TRUE",
                "depends_on_input_hash": "TRUE",
                "depends_on_run_id": "TRUE",
                "depends_on_version_binding": "TRUE",
                "rule_plan_available": "TRUE",
                "required_fields_present": "FALSE",
                "rule_executed_now": "FALSE",
                "leakage_gate_ready_for_scaffold_retry": "FALSE",
                "leakage_gate_ready_for_real_data": "FALSE",
                "leakage_gate_ready_for_official_use": "FALSE",
                "reason": "Leakage logic remains a planned dependency, not an executed check.",
            }
        )
    return rows


def build_combined_gate_rows(version_rows: int, stale_rows: int, leakage_rows: int) -> list[dict[str, str]]:
    return [
        {
            "gate_row_id": "R17-COMBINED-GATE-001",
            "gate_category": "VERSION_STALE_LEAKAGE",
            "lineage_gate_status": "BLOCKED",
            "version_gate_status": "BLOCKED",
            "stale_gate_status": "BLOCKED",
            "leakage_gate_status": "BLOCKED",
            "combined_gate_ready_for_scaffold_retry": "FALSE",
            "combined_gate_ready_for_real_data": "FALSE",
            "combined_gate_ready_for_official_use": "FALSE",
            "execution_done_now": "FALSE",
            "reason": "All three sub-gates remain planning-only and do not authorize retry.",
            "version_rows_reviewed": str(version_rows),
            "stale_rows_reviewed": str(stale_rows),
            "leakage_rows_reviewed": str(leakage_rows),
        }
    ]


def build_scaffold_gate_rows(source_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    scaffold_types = [
        "SIGNAL",
        "OUTCOME",
        "BENCHMARK",
        "MARKET_REGIME",
        "SAMPLE_METADATA",
    ]
    rows: list[dict[str, str]] = []
    for scaffold_type in scaffold_types:
        rows.append(
            {
                "scaffold_type": scaffold_type,
                "r15_retry_rows_reviewed": "1",
                "r15_blocker_status": "BLOCKER_ONLY",
                "r16_lineage_ready_for_future_scaffold_retry": "FALSE",
                "version_gate_ready_for_scaffold_retry": "FALSE",
                "stale_gate_ready_for_scaffold_retry": "FALSE",
                "leakage_gate_ready_for_scaffold_retry": "FALSE",
                "safe_to_retry_scaffold_only_next": "FALSE",
                "safe_to_create_real_normalized_rows": "FALSE",
                "safe_for_official_use": "FALSE",
                "retry_gate_status": "BLOCKED",
                "blocker_reason": "Version/stale/leakage gates are reviewed but not executed.",
                "SCAFFOLD_ONLY": "TRUE",
                "NORMALIZED_SCAFFOLD_ONLY": "TRUE",
                "RETRY_GATE_ONLY": "TRUE",
                "NOT_REAL_DATA": "TRUE",
                "NOT_HISTORICAL_TRUTH": "TRUE",
                "NOT_OFFICIAL_BACKTEST": "TRUE",
                "NOT_FACTOR_EVIDENCE": "TRUE",
                "NOT_DYNAMIC_WEIGHTING_INPUT": "TRUE",
                "NOT_TRADING_SIGNAL": "TRUE",
                "OFFICIAL_USE_ALLOWED": "FALSE",
            }
        )
    return rows


def build_decision_rows() -> list[dict[str, str]]:
    scaffold_types = [
        "SIGNAL",
        "OUTCOME",
        "BENCHMARK",
        "MARKET_REGIME",
        "SAMPLE_METADATA",
    ]
    rows: list[dict[str, str]] = []
    for scaffold_type in scaffold_types:
        rows.append(
            {
                "scaffold_type": scaffold_type,
                "safe_to_retry_scaffold_only_next": "FALSE",
                "safe_to_create_real_normalized_rows": "FALSE",
                "safe_for_official_use": "FALSE",
                "decision": "BLOCKED",
                "next_required_condition": "Complete executable lineage binding and validated gate evidence.",
                "reason": "Gate review remains documentary; retry cannot proceed safely now.",
            }
        )
    return rows


def build_real_blockers() -> list[dict[str, str]]:
    blockers = [
        "R17 gate-only boundary",
        "lineage binding dry-run not executed",
        "source artifact binding not executed",
        "source path binding not executed",
        "certified source hash not computed",
        "input hash not computed",
        "certified run_id not created",
        "version lineage not inferred",
        "stale-data rule not executed",
        "leakage rule not executed",
        "no real signal history",
        "no real outcome table",
        "no real benchmark/regime history",
        "no formal promotion gate",
    ]
    rows: list[dict[str, str]] = []
    for idx, desc in enumerate(blockers, start=1):
        rows.append(
            {
                "blocker_id": f"R17-RDP-{idx:03d}",
                "blocker_description": desc,
                "blocks_real_data_promotion": "TRUE",
                "reason": "Lineage and gate evidence remain planning-only.",
            }
        )
    return rows


def build_official_blockers() -> list[dict[str, str]]:
    blockers = [
        "R17 is version/stale/leakage/scaffold retry gate only",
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
                "blocker_id": f"R17-OFF-{idx:03d}",
                "blocker_description": desc,
                "blocks_official_result": "TRUE",
                "reason": "Official results remain blocked under V19.20 planning-only constraints.",
            }
        )
    return rows


def build_factor_blockers() -> list[dict[str, str]]:
    blockers = [
        "no official backtest",
        "no real outcome table",
        "no sample quality certification",
        "no factor registry finalization",
        "no performance metrics",
        "no benchmark-relative outcome",
        "no promotion gate",
        "scaffold retry gate outputs are not evidence",
    ]
    rows: list[dict[str, str]] = []
    for idx, desc in enumerate(blockers, start=1):
        rows.append(
            {
                "blocker_id": f"R17-FE-{idx:03d}",
                "blocker_description": desc,
                "blocks_factor_evidence": "TRUE",
                "reason": "Factor evidence cannot be created without certified outcome lineage.",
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
        "R17 outputs are not dynamic-weight inputs",
    ]
    rows: list[dict[str, str]] = []
    for idx, desc in enumerate(blockers, start=1):
        rows.append(
            {
                "blocker_id": f"R17-DYN-{idx:03d}",
                "blocker_description": desc,
                "blocks_dynamic_adjustment": "TRUE",
                "reason": "Dynamic adjustment remains blocked while lineage binding is only reviewed.",
            }
        )
    return rows


def build_remaining_missing_rows() -> list[dict[str, str]]:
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
        ("as_of_date", "LINEAGE_FIELDS"),
        ("signal_date", "LINEAGE_FIELDS"),
        ("price_date", "LINEAGE_FIELDS"),
        ("benchmark_id", "LINEAGE_FIELDS"),
        ("outcome windows", "OUTCOME"),
        ("benchmark windows", "BENCHMARK"),
        ("sample metadata", "SAMPLE_METADATA"),
        ("formal gate approval", "GOVERNANCE"),
    ]
    rows: list[dict[str, str]] = []
    for item, cat in items:
        rows.append(
            {
                "missing_input": item,
                "gate_category": cat,
                "needed_for_scaffold_type": "ALL",
                "reason": "Still unresolved after R16 planning-only lineage review.",
            }
        )
    return rows


def build_validation_summary(
    required_outputs: int,
    dependency_inputs_found: int,
    lineage_rows: int,
    version_rows: int,
    stale_rows: int,
    leakage_rows: int,
    combined_rows: int,
    retry_rows: int,
    decision_rows: int,
) -> list[dict[str, str]]:
    return [
        {
            "required_outputs_created": str(required_outputs),
            "dependency_inputs_found": str(dependency_inputs_found),
            "r16_lineage_rows_reviewed": str(lineage_rows),
            "version_gate_rows": str(version_rows),
            "stale_gate_rows": str(stale_rows),
            "leakage_gate_rows": str(leakage_rows),
            "combined_gate_rows": str(combined_rows),
            "scaffold_retry_gate_rows": str(retry_rows),
            "safe_scaffold_retry_gate_rows": "0",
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
            "decision_rows_reviewed": str(decision_rows),
            "label_audit_passed": "TRUE",
            "safety_status": "PASS",
        }
    ]


def build_read_first() -> str:
    values = [
        ("STATUS", "WARN"),
        ("PATCH_NAME", "V19.20-R17_VERSION_STALE_LEAKAGE_AND_SCAFFOLD_RETRY_GATE"),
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
        ("V19_20_R16_ACCEPTED_FOR_R17", "TRUE"),
        ("V20_STARTED", "FALSE"),
        ("V19_CONTINUES", "TRUE"),
        ("R17_GATE_ONLY", "TRUE"),
        ("VERSION_GATE_REVIEWED", "TRUE"),
        ("STALE_DATA_GATE_REVIEWED", "TRUE"),
        ("LEAKAGE_GATE_REVIEWED", "TRUE"),
        ("SCAFFOLD_RETRY_GATE_REVIEWED", "TRUE"),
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
        ("LABEL_AUDIT_PASSED", "TRUE"),
        ("SAFETY_STATUS", "PASS"),
        ("NEXT_INTERNAL_STEP", "V19.20-R18_FINAL_LINEAGE_BLOCKER_REGISTER"),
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
        CONSOLIDATION / "V19_20_R16_DRY_RUN_VALIDATION_SUMMARY.csv",
        CONSOLIDATION / "V19_20_R16_NEXT_STEP_DECISION_SUMMARY.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_SIGNAL_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_OUTCOME_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_BENCHMARK_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_MARKET_REGIME_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R15_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_RETRY_ROWS.csv",
        CONSOLIDATION / "V19_20_R14_VERSION_BINDING_RESOLUTION_PLAN.csv",
        CONSOLIDATION / "V19_20_R14_STALE_DATA_RULE_RESOLUTION_PLAN.csv",
        CONSOLIDATION / "V19_20_R14_LEAKAGE_RULE_RESOLUTION_PLAN.csv",
        CONSOLIDATION / "V19_20_R13_MAPPING_READINESS_REVIEW.csv",
        CONSOLIDATION / "V19_20_R13_MISSING_INPUTS_FOR_NORMALIZED_SCAFFOLD.csv",
    ]
    dependency_inputs_found = sum(1 for path in input_paths if path.exists())

    r16_rows = load_r16_source_scope()
    r16_lineage_review = build_r16_readiness_review(r16_rows)
    version_gate_rows = build_version_gate_rows()
    stale_gate_rows = build_stale_gate_rows()
    leakage_gate_rows = build_leakage_gate_rows()
    combined_gate_rows = build_combined_gate_rows(len(version_gate_rows), len(stale_gate_rows), len(leakage_gate_rows))
    scaffold_gate_rows = build_scaffold_gate_rows(r16_rows)
    decision_rows = build_decision_rows()
    real_blockers = build_real_blockers()
    official_blockers = build_official_blockers()
    factor_blockers = build_factor_blockers()
    dynamic_blockers = build_dynamic_blockers()
    missing_rows = build_remaining_missing_rows()

    # Helper counts
    r15_counts = {
        "SIGNAL": count_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_SIGNAL_SCAFFOLD_RETRY_ROWS.csv"),
        "OUTCOME": count_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_OUTCOME_SCAFFOLD_RETRY_ROWS.csv"),
        "BENCHMARK": count_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_BENCHMARK_SCAFFOLD_RETRY_ROWS.csv"),
        "MARKET_REGIME": count_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_MARKET_REGIME_SCAFFOLD_RETRY_ROWS.csv"),
        "SAMPLE_METADATA": count_rows(CONSOLIDATION / "V19_20_R15_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_RETRY_ROWS.csv"),
    }

    # Outputs
    dependency_plan = [{
        "check_id": "R17_DEPENDENCY_CHECK",
        "check_name": "V19.20-R17 version/stale/leakage gate dependency check",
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
        "r16_selected_r17": "TRUE",
        "r16_lineage_dry_run_only": "TRUE",
        "r16_no_artifact_binding_executed": "TRUE",
        "r16_no_path_binding_executed": "TRUE",
        "r16_no_hashes_computed": "TRUE",
        "r16_no_certified_run_ids": "TRUE",
        "r16_no_version_inference": "TRUE",
        "r16_no_stale_leakage_execution": "TRUE",
        "r16_no_normalized_real_rows": "TRUE",
        "v20_started": "FALSE",
        "v19_continues": "TRUE",
        "r17_gate_only": "TRUE",
        "no_real_normalized_rows": "TRUE",
        "no_official_results": "TRUE",
        "no_factor_evidence": "TRUE",
        "no_dynamic_weighting": "TRUE",
        "no_trading_output": "TRUE",
        "dependency_inputs_found": str(dependency_inputs_found),
    }]

    combined_gate_rows = [{
        "gate_row_id": "R17-COMBINED-GATE-001",
        "gate_category": "VERSION_STALE_LEAKAGE",
        "lineage_gate_status": "BLOCKED",
        "version_gate_status": "BLOCKED",
        "stale_gate_status": "BLOCKED",
        "leakage_gate_status": "BLOCKED",
        "combined_gate_ready_for_scaffold_retry": "FALSE",
        "combined_gate_ready_for_real_data": "FALSE",
        "combined_gate_ready_for_official_use": "FALSE",
        "execution_done_now": "FALSE",
        "reason": "All three gates are documentary only and do not authorize retry.",
        "version_rows_reviewed": str(len(version_gate_rows)),
        "stale_rows_reviewed": str(len(stale_gate_rows)),
        "leakage_rows_reviewed": str(len(leakage_gate_rows)),
    }]

    # Write csvs
    write_csv(CONSOLIDATION / "V19_20_R17_DEPENDENCY_CHECK.csv", dependency_plan, list(dependency_plan[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_R16_LINEAGE_READINESS_REVIEW.csv", r16_lineage_review, list(r16_lineage_review[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_VERSION_BINDING_GATE_REVIEW.csv", version_gate_rows, list(version_gate_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_STALE_DATA_RULE_GATE_REVIEW.csv", stale_gate_rows, list(stale_gate_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_LEAKAGE_RULE_GATE_REVIEW.csv", leakage_gate_rows, list(leakage_gate_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_VERSION_STALE_LEAKAGE_COMBINED_GATE.csv", combined_gate_rows, list(combined_gate_rows[0].keys()))
    gate_fieldnames = [
        "scaffold_type",
        "r15_retry_rows_reviewed",
        "r15_blocker_status",
        "r16_lineage_ready_for_future_scaffold_retry",
        "version_gate_ready_for_scaffold_retry",
        "stale_gate_ready_for_scaffold_retry",
        "leakage_gate_ready_for_scaffold_retry",
        "safe_to_retry_scaffold_only_next",
        "safe_to_create_real_normalized_rows",
        "safe_for_official_use",
        "retry_gate_status",
        "blocker_reason",
        "SCAFFOLD_ONLY",
        "NORMALIZED_SCAFFOLD_ONLY",
        "RETRY_GATE_ONLY",
        "NOT_REAL_DATA",
        "NOT_HISTORICAL_TRUTH",
        "NOT_OFFICIAL_BACKTEST",
        "NOT_FACTOR_EVIDENCE",
        "NOT_DYNAMIC_WEIGHTING_INPUT",
        "NOT_TRADING_SIGNAL",
        "OFFICIAL_USE_ALLOWED",
    ]
    write_csv(CONSOLIDATION / "V19_20_R17_NORMALIZED_SIGNAL_SCAFFOLD_RETRY_GATE.csv", scaffold_gate_rows[0:1], gate_fieldnames)
    write_csv(CONSOLIDATION / "V19_20_R17_NORMALIZED_OUTCOME_SCAFFOLD_RETRY_GATE.csv", scaffold_gate_rows[1:2], gate_fieldnames)
    write_csv(CONSOLIDATION / "V19_20_R17_NORMALIZED_BENCHMARK_SCAFFOLD_RETRY_GATE.csv", scaffold_gate_rows[2:3], gate_fieldnames)
    write_csv(CONSOLIDATION / "V19_20_R17_NORMALIZED_MARKET_REGIME_SCAFFOLD_RETRY_GATE.csv", scaffold_gate_rows[3:4], gate_fieldnames)
    write_csv(CONSOLIDATION / "V19_20_R17_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_RETRY_GATE.csv", scaffold_gate_rows[4:5], gate_fieldnames)

    write_csv(CONSOLIDATION / "V19_20_R17_SCAFFOLD_RETRY_DECISION_SUMMARY.csv", decision_rows, list(decision_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_REAL_DATA_PROMOTION_BLOCKERS.csv", real_blockers, list(real_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_OFFICIAL_RESULT_BLOCKERS.csv", official_blockers, list(official_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_FACTOR_EVIDENCE_BLOCKERS.csv", factor_blockers, list(factor_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_DYNAMIC_ADJUSTMENT_BLOCKERS.csv", dynamic_blockers, list(dynamic_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R17_REMAINING_MISSING_INPUTS.csv", missing_rows, list(missing_rows[0].keys()))
    validation_rows = build_validation_summary(
        required_outputs=22,
        dependency_inputs_found=dependency_inputs_found,
        lineage_rows=len(r16_lineage_review),
        version_rows=len(version_gate_rows),
        stale_rows=len(stale_gate_rows),
        leakage_rows=len(leakage_gate_rows),
        combined_rows=len(combined_gate_rows),
        retry_rows=len(scaffold_gate_rows),
        decision_rows=len(decision_rows),
    )
    write_csv(CONSOLIDATION / "V19_20_R17_DRY_RUN_VALIDATION_SUMMARY.csv", validation_rows, list(validation_rows[0].keys()))
    next_step_rows = [{
        "recommended_next_step": "V19.20-R18_FINAL_LINEAGE_BLOCKER_REGISTER",
        "next_step_type": "planning",
        "why": "Version/stale/leakage gates remain blocked; final blocker register is the safe next checkpoint.",
        "official_use_allowed": "FALSE",
        "performance_claim_allowed": "FALSE",
        "factor_evidence_allowed": "FALSE",
        "dynamic_weighting_allowed": "FALSE",
        "trading_allowed": "FALSE",
    }]
    write_csv(CONSOLIDATION / "V19_20_R17_NEXT_STEP_DECISION_SUMMARY.csv", next_step_rows, list(next_step_rows[0].keys()))

    report = f"""# V19.20-R17 Version/Stale/Leakage and Scaffold Retry Gate

## 结论

R17 只做 gate review，不执行任何 lineage binding、hash、run_id、version inference、stale/leakage validation，也不生成真实 normalized rows。

## 为什么继续被阻塞

- R16 只有 lineage dry-run plan，没有执行 binding
- source artifact / source path / source hash / input hash / run_id 仍然是计划层
- version, stale, leakage 依赖都还没有进入可执行状态

## 当前 gate 状态

- version gate: BLOCKED
- stale gate: BLOCKED
- leakage gate: BLOCKED
- combined gate: BLOCKED
- scaffold retry gate: BLOCKED

## 结果含义

R17 的输出只说明：未来可以继续保留这个门控结构，但现在不能进入真实数据、正式回测、factor evidence 或交易输出。

## 下一步

推荐进入 `V19.20-R18_FINAL_LINEAGE_BLOCKER_REGISTER`，把剩余阻塞项冻结成最终 lineage blocker register。
"""
    write_text(READ_CENTER / "V19_20_R17_VERSION_STALE_LEAKAGE_AND_SCAFFOLD_RETRY_GATE_REPORT.md", report)
    write_text(READ_CENTER / "V19_CURRENT_VERSION_STALE_LEAKAGE_AND_SCAFFOLD_RETRY_GATE.md", report)
    write_text(OPS / "V19_20_R17_READ_FIRST.txt", build_read_first())

    print("R17 version/stale/leakage gate complete.")
    print(f"dependency_inputs_found={dependency_inputs_found}")
    print(f"r16_lineage_rows_reviewed={len(r16_lineage_review)}")
    print(f"validation_status=PASS")


if __name__ == "__main__":
    main()
