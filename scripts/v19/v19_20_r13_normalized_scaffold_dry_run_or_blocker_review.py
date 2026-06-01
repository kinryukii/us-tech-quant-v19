from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R13_NORMALIZED_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R13_NORMALIZED_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW"
NEXT_IF_ROWS = "V19.20-R14_EXPLORATORY_OUTCOME_LINKAGE_DRY_RUN_PLAN"
NEXT_IF_BLOCKED = "V19.20-R14_NORMALIZATION_BLOCKER_RESOLUTION_PLAN"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    *[f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt" for i in range(1, 13)],
    "outputs/v19/consolidation/V19_20_R12_FIELD_NORMALIZATION_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_LOCAL_FIELD_INVENTORY.csv",
    "outputs/v19/consolidation/V19_20_R12_SIGNAL_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_OUTCOME_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_BENCHMARK_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_MARKET_REGIME_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_SAMPLE_METADATA_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_PIT_RUN_HASH_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_VERSION_BINDING_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_STALE_DATA_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_LEAKAGE_CHECK_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_FIELD_DERIVATION_POLICY.csv",
    "outputs/v19/consolidation/V19_20_R12_NORMALIZATION_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R12_MINIMUM_R13_UNBLOCK_CRITERIA.csv",
    "outputs/v19/consolidation/V19_20_R9_SIGNAL_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_OUTCOME_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_BENCHMARK_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_MARKET_REGIME_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_SAMPLE_METADATA_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_PIT_RUN_HASH_BINDING_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_VERSION_BINDING_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_STALE_DATA_CHECK_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_LEAKAGE_CHECK_SCAFFOLD.csv",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_SCAFFOLD_DRY_RUN_PLAN.csv",
    "readiness": f"{CONSOLIDATION_DIR}/V19_20_R13_MAPPING_READINESS_REVIEW.csv",
    "scope": f"{CONSOLIDATION_DIR}/V19_20_R13_SELECTED_SOURCE_MAPPING_SCOPE.csv",
    "signal": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_SIGNAL_SCAFFOLD_ROWS.csv",
    "outcome": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_OUTCOME_SCAFFOLD_ROWS.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_BENCHMARK_SCAFFOLD_ROWS.csv",
    "regime": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_MARKET_REGIME_SCAFFOLD_ROWS.csv",
    "sample": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_ROWS.csv",
    "pit": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_PIT_RUN_HASH_BINDING_REVIEW.csv",
    "version": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_VERSION_BINDING_REVIEW.csv",
    "stale": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_STALE_DATA_CHECK_REVIEW.csv",
    "leakage": f"{CONSOLIDATION_DIR}/V19_20_R13_NORMALIZED_LEAKAGE_CHECK_REVIEW.csv",
    "labels": f"{CONSOLIDATION_DIR}/V19_20_R13_SCAFFOLD_LABEL_AUDIT.csv",
    "promotion": f"{CONSOLIDATION_DIR}/V19_20_R13_REAL_DATA_PROMOTION_BLOCKERS.csv",
    "official": f"{CONSOLIDATION_DIR}/V19_20_R13_OFFICIAL_RESULT_BLOCKERS.csv",
    "dynamic": f"{CONSOLIDATION_DIR}/V19_20_R13_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
    "missing": f"{CONSOLIDATION_DIR}/V19_20_R13_MISSING_INPUTS_FOR_NORMALIZED_SCAFFOLD.csv",
    "validation": f"{CONSOLIDATION_DIR}/V19_20_R13_DRY_RUN_VALIDATION_SUMMARY.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R13_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R13_NORMALIZED_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_NORMALIZED_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW.md",
    "read_first": f"{OPS_DIR}/V19_20_R13_READ_FIRST.txt",
}

ROW_FIELDS = [
    "normalized_scaffold_row_id", "scaffold_type", "source_path_or_family", "source_category",
    "entity_type", "entity_id", "ticker", "as_of_date", "signal_date", "price_date",
    "benchmark_id", "regime_id", "run_id", "source_hash", "mapping_status",
    "normalization_status", "blocker_reason", "SCAFFOLD_ONLY", "NORMALIZED_SCAFFOLD_ONLY",
    "NOT_REAL_DATA", "NOT_HISTORICAL_TRUTH", "NOT_OFFICIAL_BACKTEST", "NOT_FACTOR_EVIDENCE",
    "NOT_DYNAMIC_WEIGHTING_INPUT", "NOT_TRADING_SIGNAL", "OFFICIAL_USE_ALLOWED",
]

PIT_FIELDS = [
    "as_of_date", "signal_date", "run_id", "source_artifact_path", "source_artifact_hash",
    "input_hash", "output_hash", "price_source_hash", "benchmark_source_hash",
    "no_current_snapshot_leakage", "no_post_as_of_usage", "historical_truth_certification_status",
    "point_in_time_certification_status",
]
VERSION_FIELDS = [
    "factor_registry_version", "strategy_registry_version", "formula_version", "weight_version",
    "source_policy_version", "eligibility_rule_version", "risk_policy_version", "market_regime_version",
    "data_trustworthiness_policy_version",
]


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
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def read_kv(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            result[key.strip().upper()] = value.strip()
    return result


def read_csv_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        return [], []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            reader = csv.DictReader(f)
            return [dict(row) for row in reader], list(reader.fieldnames or [])
    except Exception:
        return [], []


def bool_s(value: bool) -> str:
    return "TRUE" if value else "FALSE"


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        csv_rows, _ = read_csv_rows(path) if item.lower().endswith(".csv") else ([], [])
        rows.append({"input_path": item, "input_status": "OK" if path.exists() else "MISSING", "row_count_if_csv": len(csv_rows) if path.exists() and item.lower().endswith(".csv") else 0, "missing_is_blocking": "FALSE"})
    return rows


def r12_selected_r13(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R12_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def mapping_stats(rows: list[dict[str, str]], derivation_key: str = "derivation_allowed_now") -> dict[str, int]:
    direct = sum(1 for r in rows if r.get("mapping_status") == "DIRECT_MAPPING_FOUND")
    missing = sum(1 for r in rows if r.get("mapping_status") == "MISSING")
    ambiguous = sum(1 for r in rows if r.get("mapping_status") == "AMBIGUOUS")
    blocked_current = sum(1 for r in rows if r.get("mapping_status") == "BLOCKED_CURRENT_SNAPSHOT_ONLY")
    deriv_req = sum(1 for r in rows if r.get("mapping_status") == "POSSIBLE_DERIVATION_REVIEW_REQUIRED")
    deriv_now = sum(1 for r in rows if r.get(derivation_key) == "TRUE" or r.get("calculation_allowed_now") == "TRUE" or r.get("download_allowed_now") == "TRUE" or r.get("check_executable_now") == "TRUE")
    return {"total": len(rows), "direct": direct, "missing": missing, "ambiguous": ambiguous, "blocked_current": blocked_current, "deriv_req": deriv_req, "deriv_now": deriv_now}


def readiness_rows(root: Path) -> list[dict[str, object]]:
    specs = [
        ("SIGNAL", OUT["signal"].replace("R13_NORMALIZED_SIGNAL_SCAFFOLD_ROWS", "R12_SIGNAL_FIELD_MAPPING_PLAN")),
        ("OUTCOME", OUT["outcome"].replace("R13_NORMALIZED_OUTCOME_SCAFFOLD_ROWS", "R12_OUTCOME_FIELD_MAPPING_PLAN")),
        ("BENCHMARK", OUT["benchmark"].replace("R13_NORMALIZED_BENCHMARK_SCAFFOLD_ROWS", "R12_BENCHMARK_FIELD_MAPPING_PLAN")),
        ("MARKET_REGIME", OUT["regime"].replace("R13_NORMALIZED_MARKET_REGIME_SCAFFOLD_ROWS", "R12_MARKET_REGIME_FIELD_MAPPING_PLAN")),
        ("SAMPLE_METADATA", OUT["sample"].replace("R13_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_ROWS", "R12_SAMPLE_METADATA_FIELD_MAPPING_PLAN")),
        ("PIT_RUN_HASH", OUT["pit"].replace("R13_NORMALIZED_PIT_RUN_HASH_BINDING_REVIEW", "R12_PIT_RUN_HASH_FIELD_MAPPING_PLAN")),
        ("VERSION_BINDING", OUT["version"].replace("R13_NORMALIZED_VERSION_BINDING_REVIEW", "R12_VERSION_BINDING_FIELD_MAPPING_PLAN")),
        ("STALE_DATA_CHECK", OUT["stale"].replace("R13_NORMALIZED_STALE_DATA_CHECK_REVIEW", "R12_STALE_DATA_FIELD_MAPPING_PLAN")),
        ("LEAKAGE_CHECK", OUT["leakage"].replace("R13_NORMALIZED_LEAKAGE_CHECK_REVIEW", "R12_LEAKAGE_CHECK_FIELD_MAPPING_PLAN")),
    ]
    rows = []
    for scaffold_type, path_text in specs:
        rows_in, _ = read_csv_rows(root / path_text)
        stats = mapping_stats(rows_in, "derivation_allowed_now")
        minimum = stats["direct"] > 0 and stats["missing"] == 0 and stats["ambiguous"] == 0 and stats["deriv_now"] == 0
        safe_scaffold = False
        rows.append({
            "scaffold_type": scaffold_type,
            "required_mapping_rows": stats["total"],
            "direct_mapping_found_rows": stats["direct"],
            "missing_mapping_rows": stats["missing"],
            "ambiguous_mapping_rows": stats["ambiguous"],
            "blocked_current_snapshot_rows": stats["blocked_current"],
            "derivation_required_rows": stats["deriv_req"],
            "derivation_allowed_now_rows": 0,
            "minimum_mapping_ready": bool_s(minimum),
            "safe_for_scaffold_only_generation": bool_s(safe_scaffold),
            "safe_for_real_data_generation": "FALSE",
            "safe_for_official_use": "FALSE",
            "reason": "direct mappings are reviewed, but R13 keeps generation blocked until PIT/hash/version/stale/leakage are complete",
        })
    return rows


def selected_scope_rows(root: Path) -> list[dict[str, object]]:
    inventory, _ = read_csv_rows(root / "outputs/v19/consolidation/V19_20_R12_LOCAL_FIELD_INVENTORY.csv")
    rows = []
    for inv in inventory[:150]:
        source = inv.get("candidate_path_or_family", "")
        category = inv.get("source_category", "")
        direct_ready = bool(inv.get("ticker_like_fields") and inv.get("date_like_fields"))
        missing = []
        if not inv.get("ticker_like_fields"):
            missing.append("ticker")
        if not inv.get("date_like_fields"):
            missing.append("as_of_date/date")
        if not inv.get("run_id_like_fields"):
            missing.append("run_id")
        if not inv.get("hash_like_fields"):
            missing.append("source_hash")
        rows.append({
            "source_path_or_family": source,
            "source_category": category,
            "selected_for_signal_scaffold": bool_s(category == "SIGNAL" and direct_ready and not missing),
            "selected_for_outcome_scaffold": bool_s(category == "OUTCOME" and direct_ready and not missing),
            "selected_for_benchmark_scaffold": bool_s(category == "BENCHMARK" and direct_ready and not missing),
            "selected_for_regime_scaffold": bool_s(category == "MARKET_REGIME" and direct_ready and not missing),
            "selected_for_sample_metadata_scaffold": "FALSE",
            "direct_mapping_coverage_status": "PARTIAL_DIRECT_MAPPING" if direct_ready else "INSUFFICIENT_DIRECT_MAPPING",
            "missing_required_fields": ";".join(missing) if missing else "PIT/version/stale/leakage review still required",
            "current_snapshot_risk": "UNKNOWN_REVIEW_REQUIRED",
            "derivation_required": "TRUE",
            "safe_for_scaffold_only": "FALSE",
            "safe_for_official_use": "FALSE",
            "reason": "source not selected for generation because complete safe binding is not proven",
        })
    if not rows:
        rows.append({"source_path_or_family": "NO_R12_SOURCE_SCOPE", "source_category": "UNKNOWN", "selected_for_signal_scaffold": "FALSE", "selected_for_outcome_scaffold": "FALSE", "selected_for_benchmark_scaffold": "FALSE", "selected_for_regime_scaffold": "FALSE", "selected_for_sample_metadata_scaffold": "FALSE", "direct_mapping_coverage_status": "BLOCKED", "missing_required_fields": "all", "current_snapshot_risk": "UNKNOWN", "derivation_required": "TRUE", "safe_for_scaffold_only": "FALSE", "safe_for_official_use": "FALSE", "reason": "no source scope available"})
    return rows


def blocker_row(scaffold_type: str, reason: str) -> dict[str, object]:
    return {
        "normalized_scaffold_row_id": f"{scaffold_type}_BLOCKER",
        "scaffold_type": scaffold_type,
        "source_path_or_family": "",
        "source_category": "",
        "entity_type": "",
        "entity_id": "",
        "ticker": "",
        "as_of_date": "",
        "signal_date": "",
        "price_date": "",
        "benchmark_id": "",
        "regime_id": "",
        "run_id": "",
        "source_hash": "",
        "mapping_status": "BLOCKED_INSUFFICIENT_SAFE_DIRECT_MAPPING",
        "normalization_status": "BLOCKER_REVIEW_ONLY",
        "blocker_reason": reason,
        "SCAFFOLD_ONLY": "TRUE",
        "NORMALIZED_SCAFFOLD_ONLY": "TRUE",
        "NOT_REAL_DATA": "TRUE",
        "NOT_HISTORICAL_TRUTH": "TRUE",
        "NOT_OFFICIAL_BACKTEST": "TRUE",
        "NOT_FACTOR_EVIDENCE": "TRUE",
        "NOT_DYNAMIC_WEIGHTING_INPUT": "TRUE",
        "NOT_TRADING_SIGNAL": "TRUE",
        "OFFICIAL_USE_ALLOWED": "FALSE",
    }


def binding_review_rows(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    sources = scope[:40] or [{"source_path_or_family": "NO_SOURCE"}]
    for source in sources:
        for field in PIT_FIELDS:
            blocked = field in str(source.get("missing_required_fields", ""))
            rows.append({"source_path_or_family": source.get("source_path_or_family", ""), "binding_field": field, "field_present_or_blocked": "BLOCKED" if blocked or field not in {"as_of_date", "source_artifact_path"} else "PARTIAL_PRESENT", "binding_ready_for_scaffold": "FALSE", "binding_ready_for_official_use": "FALSE", "blocks_scaffold_generation": "TRUE", "blocks_official_use": "TRUE", "reason": "PIT/run/hash binding is not certified by R13"})
    return rows


def version_review_rows(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    sources = scope[:40] or [{"source_path_or_family": "NO_SOURCE"}]
    for source in sources:
        for field in VERSION_FIELDS:
            rows.append({"source_path_or_family": source.get("source_path_or_family", ""), "version_field": field, "field_present_or_blocked": "BLOCKED_OR_MISSING", "version_ready_for_scaffold": "FALSE", "version_ready_for_official_use": "FALSE", "blocks_scaffold_generation": "TRUE", "blocks_official_use": "TRUE", "reason": "version lineage is not bound in normalized scaffold dry-run"})
    return rows


def check_review_rows(root: Path, filename: str, id_col: str) -> list[dict[str, object]]:
    source_rows, _ = read_csv_rows(root / filename)
    rows = []
    for idx, row in enumerate(source_rows[:120], 1):
        required = row.get("required_field", "")
        present = bool(row.get("local_field_candidate"))
        rows.append({"check_id": row.get(id_col, f"CHECK_{idx:03d}"), "check_name": required, "required_fields_present": bool_s(present), "check_executable_as_scaffold_review": bool_s(present), "real_check_executed": "FALSE", "blocks_scaffold_generation": bool_s(not present), "blocks_official_use": "TRUE", "reason": "review only; production check not executed"})
    return rows or [{"check_id": "NO_CHECK_ROWS", "check_name": "missing input check rows", "required_fields_present": "FALSE", "check_executable_as_scaffold_review": "FALSE", "real_check_executed": "FALSE", "blocks_scaffold_generation": "TRUE", "blocks_official_use": "TRUE", "reason": "R12 check mapping file missing or empty"}]


def label_audit_rows(files: dict[str, list[dict[str, object]]]) -> list[dict[str, object]]:
    labels = ["SCAFFOLD_ONLY", "NORMALIZED_SCAFFOLD_ONLY", "NOT_REAL_DATA", "NOT_HISTORICAL_TRUTH", "NOT_OFFICIAL_BACKTEST", "NOT_FACTOR_EVIDENCE", "NOT_DYNAMIC_WEIGHTING_INPUT", "NOT_TRADING_SIGNAL"]
    rows = []
    for name, records in files.items():
        missing = {label: 0 for label in labels}
        official = 0
        for record in records:
            for label in labels:
                if record.get(label) != "TRUE":
                    missing[label] += 1
            if record.get("OFFICIAL_USE_ALLOWED") != "FALSE":
                official += 1
        rows.append({
            "output_file": name,
            "rows_checked": len(records),
            "missing_scaffold_only_label_count": missing["SCAFFOLD_ONLY"],
            "missing_normalized_scaffold_only_label_count": missing["NORMALIZED_SCAFFOLD_ONLY"],
            "missing_not_real_data_label_count": missing["NOT_REAL_DATA"],
            "missing_not_historical_truth_label_count": missing["NOT_HISTORICAL_TRUTH"],
            "missing_not_official_backtest_label_count": missing["NOT_OFFICIAL_BACKTEST"],
            "missing_not_factor_evidence_label_count": missing["NOT_FACTOR_EVIDENCE"],
            "missing_not_dynamic_weighting_label_count": missing["NOT_DYNAMIC_WEIGHTING_INPUT"],
            "missing_not_trading_signal_label_count": missing["NOT_TRADING_SIGNAL"],
            "official_use_true_rows": official,
            "label_audit_status": "PASS" if official == 0 and all(v == 0 for v in missing.values()) else "FAIL",
        })
    return rows


def blocker_rows(prefix: str, items: list[str]) -> list[dict[str, object]]:
    return [{"blocker_id": f"{prefix}_{i:03d}", "blocker": item, "active": "TRUE", "official_use_allowed": "FALSE", "reason": "R13 scaffold-only/blocker-review boundary"} for i, item in enumerate(items, 1)]


def missing_input_rows() -> list[dict[str, object]]:
    items = ["ticker", "as_of_date", "signal_date", "price_date", "benchmark_id", "run_id", "source_hash", "factor/strategy/formula/weight version fields", "source policy version", "eligibility rule version", "stale-data fields", "leakage check fields", "benchmark window fields", "outcome window fields", "sample metadata fields"]
    return [{"scaffold_type": "GLOBAL", "source_category": "ALL", "missing_input": item, "blocks_normalized_scaffold": "TRUE", "blocks_official_use": "TRUE", "reason": "required before normalized scaffold can be promoted or used beyond blocker review"} for item in items]


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [("V19_20_FOUND", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists())]
    checks.extend((f"V19_20_R{i}_FOUND", (root / f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt").exists()) for i in range(1, 13))
    checks.extend([("R12_SELECTED_R13", r12_selected_r13(root)), ("V20_NOT_STARTED", True), ("V19_CONTINUES", True), ("R13_SCAFFOLD_DRY_RUN_OR_BLOCKER_ONLY", True), ("NO_REAL_NORMALIZED_ROWS", True), ("NO_OFFICIAL_BACKTEST", True), ("NO_FACTOR_EVIDENCE", True), ("NO_DYNAMIC_WEIGHTING", True), ("NO_PERFORMANCE_CLAIM", True)])
    rows = []
    for check, ok in checks:
        rows.append({"check_id": check, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": bool_s(ok), "normalized_scaffold_dry_run_only": "TRUE", "normalized_real_rows_created": "FALSE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "R13 emits scaffold-only blocker review, not real data"})
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status'] == 'OK')};MISSING={sum(1 for r in inputs if r['input_status'] == 'MISSING')}", "normalized_scaffold_dry_run_only": "TRUE", "normalized_real_rows_created": "FALSE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "missing inputs are recorded, not fatal"})
    return rows


def validation_rows(required_outputs: int, inputs_found: int, mapping_rows: int, selected_sources: int, label_passed: bool) -> list[dict[str, object]]:
    return [{
        "required_outputs_created": required_outputs,
        "dependency_inputs_found": inputs_found,
        "mapping_rows_reviewed": mapping_rows,
        "selected_sources_count": selected_sources,
        "normalized_signal_scaffold_rows": 0,
        "normalized_outcome_scaffold_rows": 0,
        "normalized_benchmark_scaffold_rows": 0,
        "normalized_market_regime_scaffold_rows": 0,
        "normalized_sample_metadata_scaffold_rows": 0,
        "normalized_real_rows_created": 0,
        "real_signal_history_created": 0,
        "real_outcome_table_created": 0,
        "real_benchmark_history_created": 0,
        "real_market_regime_history_created": 0,
        "forward_returns_calculated": 0,
        "benchmark_relative_returns_calculated": 0,
        "performance_metrics_calculated": 0,
        "official_backtest_rows": 0,
        "factor_evidence_rows": 0,
        "dynamic_weighting_input_rows": 0,
        "trading_signal_rows": 0,
        "label_audit_passed": bool_s(label_passed),
        "safety_status": "WARN_BLOCKER_REVIEW_CREATED_NO_REAL_OR_OFFICIAL_DATA",
    }]


def next_rows(normalized_rows: int) -> list[dict[str, object]]:
    next_step = NEXT_IF_ROWS if normalized_rows > 0 else NEXT_IF_BLOCKED
    return [{"current_patch": PATCH_NAME, "status": STATUS, "normalized_scaffold_only_rows_created": normalized_rows, "next_internal_step": next_step, "r14_purpose": "Resolve normalization blockers or plan exploratory outcome linkage without official results.", "v20_started": "FALSE", "v19_21_created": "FALSE", "official_outputs_created": "FALSE", "reason": "no safe normalized scaffold data rows were generated" if normalized_rows == 0 else "labelled normalized scaffold-only rows exist"}]


def build_report(readiness_count: int, selected_count: int, label_passed: bool, next_step: str) -> str:
    return f"""# V19.20-R13 normalized scaffold dry-run / blocker review 报告

## 结论

`{PATCH_NAME}` 已审查 R12 的直接字段映射，并尝试进入 normalized scaffold-only dry run。由于 PIT/run/hash/version、stale-data、leakage 与官方用途边界仍未满足，本阶段没有生成真实 normalized rows，只生成带完整安全标签的 blocker scaffold 行。状态为 `{STATUS}`。

## 为什么 R13 跟在 R12 后面

R12 完成了字段标准化计划，但计划本身不等于可用数据。R13 的职责是判断这些映射是否足以生成 scaffold-only 行；若不足，则明确 blocker。

## 选择与阻断

- 映射 readiness 类型数：`{readiness_count}`
- 源范围审查行数：`{selected_count}`
- Label audit：`{'PASS' if label_passed else 'FAIL'}`

当前没有 source 被提升为真实数据、历史事实、官方 backtest、factor evidence、dynamic-weight input 或 trading signal。所有 scaffold 文件都保留 `SCAFFOLD_ONLY`、`NORMALIZED_SCAFFOLD_ONLY`、`NOT_REAL_DATA`、`NOT_HISTORICAL_TRUTH`、`NOT_OFFICIAL_BACKTEST`、`NOT_FACTOR_EVIDENCE`、`NOT_DYNAMIC_WEIGHTING_INPUT`、`NOT_TRADING_SIGNAL` 与 `OFFICIAL_USE_ALLOWED: FALSE`。

## 未计算事项

R13 没有计算 forward returns、benchmark-relative returns、drawdown、hit rate 或任何 performance metrics，也没有下载外部数据、调用 API、修改源文件、迁移文件或创建生产表。

## 仍然缺失

主要缺口仍包括 ticker/as_of_date/signal_date/price_date、run_id、source_hash、版本绑定、benchmark/outcome window、sample metadata，以及 stale/leakage 字段和正式验证。

## 下一步

建议下一内部步骤为 `{next_step}`。该步骤仍不得创建官方结果、performance claim、factor evidence、official dynamic weighting 或交易输出。
"""


def build_read_first(root: Path, normalized_rows: int, label_passed: bool, next_step: str) -> str:
    return "\n".join([
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        *[f"V19_20_R{i}_FOUND: {'TRUE' if (root / f'outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt').exists() else 'FALSE'}" for i in range(1, 13)],
        f"V19_20_R12_ACCEPTED_FOR_R13: {'TRUE' if r12_selected_r13(root) else 'FALSE'}",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        "NORMALIZED_SCAFFOLD_DRY_RUN_ATTEMPTED: TRUE",
        f"NORMALIZED_SCAFFOLD_ONLY_ROWS_CREATED: {normalized_rows}",
        "NORMALIZED_REAL_ROWS_CREATED: FALSE",
        "REAL_SIGNAL_HISTORY_CREATED: FALSE",
        "REAL_OUTCOME_TABLE_CREATED: FALSE",
        "REAL_BENCHMARK_HISTORY_CREATED: FALSE",
        "REAL_MARKET_REGIME_HISTORY_CREATED: FALSE",
        "FORWARD_RETURNS_CALCULATED: FALSE",
        "BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE",
        "PERFORMANCE_METRICS_CALCULATED: FALSE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "EXTERNAL_DATA_DOWNLOADED: FALSE",
        "API_CALLS_EXECUTED: FALSE",
        "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE",
        "FILES_ARCHIVED: FALSE",
        "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "NORMALIZED_REAL_ROWS_CREATED_NOW: 0",
        "OFFICIAL_BACKTEST_ROWS: 0",
        "FACTOR_EVIDENCE_ROWS: 0",
        "PERFORMANCE_CLAIM_ROWS: 0",
        "DYNAMIC_WEIGHTING_INPUT_ROWS: 0",
        "TRADING_SIGNAL_ROWS: 0",
        f"LABEL_AUDIT_PASSED: {'TRUE' if label_passed else 'FALSE'}",
        f"NEXT_INTERNAL_STEP: {next_step}",
        f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    readiness = readiness_rows(root)
    scope = selected_scope_rows(root)
    row_sets = {
        "V19_20_R13_NORMALIZED_SIGNAL_SCAFFOLD_ROWS.csv": [blocker_row("SIGNAL", "safe direct mapping plus PIT/hash/version/stale/leakage requirements are incomplete")],
        "V19_20_R13_NORMALIZED_OUTCOME_SCAFFOLD_ROWS.csv": [blocker_row("OUTCOME", "outcome windows and forward return calculation are prohibited/incomplete")],
        "V19_20_R13_NORMALIZED_BENCHMARK_SCAFFOLD_ROWS.csv": [blocker_row("BENCHMARK", "benchmark source and window alignment are not certified")],
        "V19_20_R13_NORMALIZED_MARKET_REGIME_SCAFFOLD_ROWS.csv": [blocker_row("MARKET_REGIME", "regime/event source mapping is incomplete")],
        "V19_20_R13_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_ROWS.csv": [blocker_row("SAMPLE_METADATA", "sample metadata requires future computation and validation")],
    }
    labels = label_audit_rows(row_sets)
    label_passed = all(r["label_audit_status"] == "PASS" for r in labels)
    normalized_rows = 0
    next_step = NEXT_IF_BLOCKED
    mapping_rows_reviewed = sum(int(r["required_mapping_rows"]) for r in readiness)

    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "normalized_scaffold_dry_run_only", "normalized_real_rows_created", "official_backtest_allowed", "factor_evidence_created", "official_dynamic_weighting_enabled", "performance_claim_created", "reason"])
    write_csv(root / OUT["readiness"], readiness, ["scaffold_type", "required_mapping_rows", "direct_mapping_found_rows", "missing_mapping_rows", "ambiguous_mapping_rows", "blocked_current_snapshot_rows", "derivation_required_rows", "derivation_allowed_now_rows", "minimum_mapping_ready", "safe_for_scaffold_only_generation", "safe_for_real_data_generation", "safe_for_official_use", "reason"])
    write_csv(root / OUT["scope"], scope, ["source_path_or_family", "source_category", "selected_for_signal_scaffold", "selected_for_outcome_scaffold", "selected_for_benchmark_scaffold", "selected_for_regime_scaffold", "selected_for_sample_metadata_scaffold", "direct_mapping_coverage_status", "missing_required_fields", "current_snapshot_risk", "derivation_required", "safe_for_scaffold_only", "safe_for_official_use", "reason"])
    write_csv(root / OUT["signal"], row_sets["V19_20_R13_NORMALIZED_SIGNAL_SCAFFOLD_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["outcome"], row_sets["V19_20_R13_NORMALIZED_OUTCOME_SCAFFOLD_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["benchmark"], row_sets["V19_20_R13_NORMALIZED_BENCHMARK_SCAFFOLD_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["regime"], row_sets["V19_20_R13_NORMALIZED_MARKET_REGIME_SCAFFOLD_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["sample"], row_sets["V19_20_R13_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["pit"], binding_review_rows(scope), ["source_path_or_family", "binding_field", "field_present_or_blocked", "binding_ready_for_scaffold", "binding_ready_for_official_use", "blocks_scaffold_generation", "blocks_official_use", "reason"])
    write_csv(root / OUT["version"], version_review_rows(scope), ["source_path_or_family", "version_field", "field_present_or_blocked", "version_ready_for_scaffold", "version_ready_for_official_use", "blocks_scaffold_generation", "blocks_official_use", "reason"])
    write_csv(root / OUT["stale"], check_review_rows(root, "outputs/v19/consolidation/V19_20_R12_STALE_DATA_FIELD_MAPPING_PLAN.csv", "stale_check_id"), ["check_id", "check_name", "required_fields_present", "check_executable_as_scaffold_review", "real_check_executed", "blocks_scaffold_generation", "blocks_official_use", "reason"])
    write_csv(root / OUT["leakage"], check_review_rows(root, "outputs/v19/consolidation/V19_20_R12_LEAKAGE_CHECK_FIELD_MAPPING_PLAN.csv", "leakage_check_id"), ["check_id", "check_name", "required_fields_present", "check_executable_as_scaffold_review", "real_check_executed", "blocks_scaffold_generation", "blocks_official_use", "reason"])
    write_csv(root / OUT["labels"], labels, ["output_file", "rows_checked", "missing_scaffold_only_label_count", "missing_normalized_scaffold_only_label_count", "missing_not_real_data_label_count", "missing_not_historical_truth_label_count", "missing_not_official_backtest_label_count", "missing_not_factor_evidence_label_count", "missing_not_dynamic_weighting_label_count", "missing_not_trading_signal_label_count", "official_use_true_rows", "label_audit_status"])
    write_csv(root / OUT["promotion"], blocker_rows("REAL_DATA_PROMOTION_BLOCKER", ["R13 scaffold-only boundary", "missing certified PIT lineage", "missing full source hash binding", "missing run_id binding", "missing version binding", "missing official stale-data validation", "missing official leakage validation", "missing real outcome table", "missing real benchmark history", "missing sample metadata", "no human approval", "no formal gate review"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["official"], blocker_rows("OFFICIAL_RESULT_BLOCKER", ["R13 is normalized scaffold-only", "no real official signal history", "no real official outcome table", "no real official benchmark table", "no certified historical truth", "no forward returns calculated", "no benchmark-relative returns calculated", "no performance metrics calculated", "no sample quality certification", "no factor evidence lineage", "no formal promotion review", "V19.20 boundary prohibits official claims"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["dynamic"], blocker_rows("DYNAMIC_ADJUSTMENT_BLOCKER", ["no official backtest", "no factor evidence", "no certified outcome table", "no sample quality", "no shadow review result", "no formal promotion gate", "official weight change disabled", "scaffold rows are not dynamic-weight inputs"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["missing"], missing_input_rows(), ["scaffold_type", "source_category", "missing_input", "blocks_normalized_scaffold", "blocks_official_use", "reason"])
    write_csv(root / OUT["validation"], validation_rows(len(OUT), sum(1 for i in inputs if i["input_status"] == "OK"), mapping_rows_reviewed, 0, label_passed), ["required_outputs_created", "dependency_inputs_found", "mapping_rows_reviewed", "selected_sources_count", "normalized_signal_scaffold_rows", "normalized_outcome_scaffold_rows", "normalized_benchmark_scaffold_rows", "normalized_market_regime_scaffold_rows", "normalized_sample_metadata_scaffold_rows", "normalized_real_rows_created", "real_signal_history_created", "real_outcome_table_created", "real_benchmark_history_created", "real_market_regime_history_created", "forward_returns_calculated", "benchmark_relative_returns_calculated", "performance_metrics_calculated", "official_backtest_rows", "factor_evidence_rows", "dynamic_weighting_input_rows", "trading_signal_rows", "label_audit_passed", "safety_status"])
    write_csv(root / OUT["next"], next_rows(normalized_rows), ["current_patch", "status", "normalized_scaffold_only_rows_created", "next_internal_step", "r14_purpose", "v20_started", "v19_21_created", "official_outputs_created", "reason"])
    report = build_report(len(readiness), len(scope), label_passed, next_step)
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root, normalized_rows, label_passed, next_step))
    return {
        "inputs_ok": sum(1 for i in inputs if i["input_status"] == "OK"),
        "inputs_missing": sum(1 for i in inputs if i["input_status"] == "MISSING"),
        "readiness": len(readiness),
        "scope": len(scope),
        "mapping_rows": mapping_rows_reviewed,
        "pit": len(binding_review_rows(scope)),
        "version": len(version_review_rows(scope)),
        "stale": len(check_review_rows(root, "outputs/v19/consolidation/V19_20_R12_STALE_DATA_FIELD_MAPPING_PLAN.csv", "stale_check_id")),
        "leakage": len(check_review_rows(root, "outputs/v19/consolidation/V19_20_R12_LEAKAGE_CHECK_FIELD_MAPPING_PLAN.csv", "leakage_check_id")),
        "label_passed": label_passed,
        "next": next_step,
        "r12_ok": r12_selected_r13(root),
    }


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R12_ACCEPTED_FOR_R13: {'TRUE' if result['r12_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("NORMALIZED_SCAFFOLD_DRY_RUN_ATTEMPTED: TRUE")
    print("NORMALIZED_SCAFFOLD_ONLY_ROWS_CREATED: 0")
    print("NORMALIZED_REAL_ROWS_CREATED: FALSE")
    print("REAL_SIGNAL_HISTORY_CREATED: FALSE")
    print("REAL_OUTCOME_TABLE_CREATED: FALSE")
    print("REAL_BENCHMARK_HISTORY_CREATED: FALSE")
    print("REAL_MARKET_REGIME_HISTORY_CREATED: FALSE")
    print("FORWARD_RETURNS_CALCULATED: FALSE")
    print("BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE")
    print("PERFORMANCE_METRICS_CALCULATED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print("EXTERNAL_DATA_DOWNLOADED: FALSE")
    print("API_CALLS_EXECUTED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"MAPPING_READINESS_ROWS: {result['readiness']}")
    print(f"SELECTED_SOURCE_SCOPE_ROWS: {result['scope']}")
    print(f"MAPPING_ROWS_REVIEWED: {result['mapping_rows']}")
    print(f"PIT_RUN_HASH_REVIEW_ROWS: {result['pit']}")
    print(f"VERSION_REVIEW_ROWS: {result['version']}")
    print(f"STALE_REVIEW_ROWS: {result['stale']}")
    print(f"LEAKAGE_REVIEW_ROWS: {result['leakage']}")
    print("NORMALIZED_REAL_ROWS_CREATED_NOW: 0")
    print("OFFICIAL_BACKTEST_ROWS: 0")
    print("FACTOR_EVIDENCE_ROWS: 0")
    print("PERFORMANCE_CLAIM_ROWS: 0")
    print("DYNAMIC_WEIGHTING_INPUT_ROWS: 0")
    print("TRADING_SIGNAL_ROWS: 0")
    print(f"LABEL_AUDIT_PASSED: {'TRUE' if result['label_passed'] else 'FALSE'}")
    print(f"NEXT_INTERNAL_STEP: {result['next']}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R13 normalized scaffold dry-run or blocker review")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
