from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R15_NORMALIZED_SCAFFOLD_DRY_RUN_RETRY_OR_BLOCKER_REVIEW"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R15_NORMALIZED_SCAFFOLD_DRY_RUN_RETRY_OR_BLOCKER_REVIEW"
NEXT_IF_ROWS = "V19.20-R16_SCAFFOLD_TO_EXPLORATORY_INPUT_GATE_PLAN"
NEXT_IF_BLOCKED = "V19.20-R16_SOURCE_HASH_RUN_ID_BINDING_DRY_RUN_PLAN"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"
CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    *[f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt" for i in range(1, 15)],
    "outputs/v19/consolidation/V19_20_R14_BLOCKER_RESOLUTION_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R14_R13_BLOCKER_INVENTORY.csv",
    "outputs/v19/consolidation/V19_20_R14_MISSING_INPUT_RESOLUTION_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R14_FIELD_ALIAS_RESOLUTION_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R14_SOURCE_PATH_BINDING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R14_READ_ONLY_HASH_BINDING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R14_RUN_ID_DESIGN_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R14_VERSION_BINDING_RESOLUTION_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R14_STALE_DATA_RULE_RESOLUTION_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R14_LEAKAGE_RULE_RESOLUTION_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R14_UNRESOLVED_BLOCKERS_REGISTER.csv",
    "outputs/v19/consolidation/V19_20_R14_MINIMUM_R15_UNBLOCK_CRITERIA.csv",
    "outputs/v19/consolidation/V19_20_R13_MAPPING_READINESS_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R13_SELECTED_SOURCE_MAPPING_SCOPE.csv",
    "outputs/v19/consolidation/V19_20_R13_MISSING_INPUTS_FOR_NORMALIZED_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R12_LOCAL_FIELD_INVENTORY.csv",
    "outputs/v19/consolidation/V19_20_R12_SIGNAL_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_OUTCOME_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_BENCHMARK_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_MARKET_REGIME_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_SAMPLE_METADATA_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_PIT_RUN_HASH_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_VERSION_BINDING_FIELD_MAPPING_PLAN.csv",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R15_RETRY_DRY_RUN_PLAN.csv",
    "readiness": f"{CONSOLIDATION_DIR}/V19_20_R15_R14_RESOLUTION_READINESS_REVIEW.csv",
    "scope": f"{CONSOLIDATION_DIR}/V19_20_R15_RETRY_SOURCE_SCOPE.csv",
    "signal": f"{CONSOLIDATION_DIR}/V19_20_R15_NORMALIZED_SIGNAL_SCAFFOLD_RETRY_ROWS.csv",
    "outcome": f"{CONSOLIDATION_DIR}/V19_20_R15_NORMALIZED_OUTCOME_SCAFFOLD_RETRY_ROWS.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R15_NORMALIZED_BENCHMARK_SCAFFOLD_RETRY_ROWS.csv",
    "regime": f"{CONSOLIDATION_DIR}/V19_20_R15_NORMALIZED_MARKET_REGIME_SCAFFOLD_RETRY_ROWS.csv",
    "sample": f"{CONSOLIDATION_DIR}/V19_20_R15_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_RETRY_ROWS.csv",
    "alias": f"{CONSOLIDATION_DIR}/V19_20_R15_ALIAS_APPLICATION_REVIEW.csv",
    "source": f"{CONSOLIDATION_DIR}/V19_20_R15_SOURCE_PATH_BINDING_REVIEW.csv",
    "hash": f"{CONSOLIDATION_DIR}/V19_20_R15_HASH_BINDING_REVIEW.csv",
    "runid": f"{CONSOLIDATION_DIR}/V19_20_R15_RUN_ID_BINDING_REVIEW.csv",
    "version": f"{CONSOLIDATION_DIR}/V19_20_R15_VERSION_BINDING_REVIEW.csv",
    "stale_leakage": f"{CONSOLIDATION_DIR}/V19_20_R15_STALE_LEAKAGE_RULE_REVIEW.csv",
    "labels": f"{CONSOLIDATION_DIR}/V19_20_R15_SCAFFOLD_LABEL_AUDIT.csv",
    "promotion": f"{CONSOLIDATION_DIR}/V19_20_R15_REAL_DATA_PROMOTION_BLOCKERS.csv",
    "official": f"{CONSOLIDATION_DIR}/V19_20_R15_OFFICIAL_RESULT_BLOCKERS.csv",
    "dynamic": f"{CONSOLIDATION_DIR}/V19_20_R15_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
    "missing": f"{CONSOLIDATION_DIR}/V19_20_R15_REMAINING_MISSING_INPUTS.csv",
    "validation": f"{CONSOLIDATION_DIR}/V19_20_R15_DRY_RUN_VALIDATION_SUMMARY.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R15_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R15_NORMALIZED_SCAFFOLD_DRY_RUN_RETRY_OR_BLOCKER_REVIEW_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_NORMALIZED_SCAFFOLD_DRY_RUN_RETRY_OR_BLOCKER_REVIEW.md",
    "read_first": f"{OPS_DIR}/V19_20_R15_READ_FIRST.txt",
}

ROW_FIELDS = [
    "retry_scaffold_row_id", "scaffold_type", "source_path_or_family", "source_category",
    "entity_type", "entity_id", "ticker", "as_of_date", "signal_date", "price_date", "benchmark_id",
    "regime_id", "run_id", "source_hash", "alias_resolution_status", "source_path_binding_status",
    "hash_binding_status", "run_id_binding_status", "version_binding_status", "stale_rule_status",
    "leakage_rule_status", "retry_generation_status", "blocker_reason", "SCAFFOLD_ONLY",
    "NORMALIZED_SCAFFOLD_ONLY", "RETRY_DRY_RUN_ONLY", "NOT_REAL_DATA", "NOT_HISTORICAL_TRUTH",
    "NOT_OFFICIAL_BACKTEST", "NOT_FACTOR_EVIDENCE", "NOT_DYNAMIC_WEIGHTING_INPUT",
    "NOT_TRADING_SIGNAL", "OFFICIAL_USE_ALLOWED",
]


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({field: row.get(field, "") for field in fields})


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def read_kv(path: Path) -> dict[str, str]:
    out = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        return [], []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            r = csv.DictReader(f)
            return [dict(x) for x in r], list(r.fieldnames or [])
    except Exception:
        return [], []


def bool_s(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        p = root / item
        csv_rows, _ = read_csv_rows(p) if item.lower().endswith(".csv") else ([], [])
        rows.append({"input_path": item, "input_status": "OK" if p.exists() else "MISSING", "row_count_if_csv": len(csv_rows) if p.exists() and item.lower().endswith(".csv") else 0, "missing_is_blocking": "FALSE"})
    return rows


def r14_selected_r15(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R14_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [("V19_20_FOUND", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists())]
    checks.extend((f"V19_20_R{i}_FOUND", (root / f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt").exists()) for i in range(1, 15))
    checks.extend([("R14_SELECTED_R15", r14_selected_r15(root)), ("V20_NOT_STARTED", True), ("V19_CONTINUES", True), ("R15_RETRY_OR_BLOCKER_ONLY", True), ("NO_REAL_NORMALIZED_ROWS", True), ("NO_SOURCE_MUTATION", True), ("NO_OFFICIAL_RESULTS", True), ("NO_DYNAMIC_WEIGHTING", True)])
    rows = []
    for c, ok in checks:
        rows.append({"check_id": c, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": bool_s(ok), "retry_dry_run_only": "TRUE", "normalized_real_rows_created": "FALSE", "source_files_mutated": "FALSE", "official_results_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "reason": "R15 retry uses documentation-level plans only"})
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status']=='OK')};MISSING={sum(1 for r in inputs if r['input_status']=='MISSING')}", "retry_dry_run_only": "TRUE", "normalized_real_rows_created": "FALSE", "source_files_mutated": "FALSE", "official_results_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "reason": "missing inputs are recorded, not fatal"})
    return rows


def readiness_rows(root: Path) -> list[dict[str, object]]:
    specs = [
        ("FIELD_ALIAS", "V19_20_R14_FIELD_ALIAS_RESOLUTION_PLAN.csv"),
        ("SOURCE_PATH_BINDING", "V19_20_R14_SOURCE_PATH_BINDING_PLAN.csv"),
        ("READ_ONLY_HASH_BINDING", "V19_20_R14_READ_ONLY_HASH_BINDING_PLAN.csv"),
        ("RUN_ID_DESIGN", "V19_20_R14_RUN_ID_DESIGN_PLAN.csv"),
        ("VERSION_BINDING", "V19_20_R14_VERSION_BINDING_RESOLUTION_PLAN.csv"),
        ("STALE_DATA_RULE", "V19_20_R14_STALE_DATA_RULE_RESOLUTION_PLAN.csv"),
        ("LEAKAGE_RULE", "V19_20_R14_LEAKAGE_RULE_RESOLUTION_PLAN.csv"),
        ("UNRESOLVED_BLOCKERS", "V19_20_R14_UNRESOLVED_BLOCKERS_REGISTER.csv"),
    ]
    rows = []
    for cat, filename in specs:
        in_rows, _ = read_csv_rows(root / CONSOLIDATION_DIR / filename)
        unresolved = cat == "UNRESOLVED_BLOCKERS" and len(in_rows) > 0
        rows.append({"resolution_category": cat, "r14_rows": len(in_rows), "documentation_ready": bool_s(len(in_rows) > 0), "execution_required": "TRUE", "execution_allowed_now": "FALSE", "can_support_scaffold_only_retry": bool_s(len(in_rows) > 0 and not unresolved), "can_support_real_data_generation": "FALSE", "can_support_official_use": "FALSE", "blocking_reason": "unresolved blockers remain" if unresolved else "documentation exists but execution remains prohibited in R15"})
    return rows


def retry_scope_rows(root: Path) -> list[dict[str, object]]:
    scope, _ = read_csv_rows(root / "outputs/v19/consolidation/V19_20_R13_SELECTED_SOURCE_MAPPING_SCOPE.csv")
    rows = []
    for row in scope[:150]:
        missing = row.get("missing_required_fields", "")
        safe_retry = False
        rows.append({"source_path_or_family": row.get("source_path_or_family", ""), "source_category": row.get("source_category", ""), "r13_selected": "FALSE", "r14_alias_resolution_available": "TRUE", "r14_source_path_binding_available": "TRUE", "r14_hash_plan_available": "TRUE", "r14_run_id_design_available": "TRUE", "r14_version_plan_available": "TRUE", "r14_stale_leakage_plan_available": "TRUE", "safe_for_scaffold_only_retry": bool_s(safe_retry), "safe_for_real_data": "FALSE", "safe_for_official_use": "FALSE", "reason": f"R14 plans are documentation-only; missing or blocked fields remain: {missing}"})
    return rows or [{"source_path_or_family": "NO_RETRY_SCOPE", "source_category": "UNKNOWN", "r13_selected": "FALSE", "r14_alias_resolution_available": "FALSE", "r14_source_path_binding_available": "FALSE", "r14_hash_plan_available": "FALSE", "r14_run_id_design_available": "FALSE", "r14_version_plan_available": "FALSE", "r14_stale_leakage_plan_available": "FALSE", "safe_for_scaffold_only_retry": "FALSE", "safe_for_real_data": "FALSE", "safe_for_official_use": "FALSE", "reason": "no source scope available"}]


def blocker_row(scaffold_type: str, reason: str) -> dict[str, object]:
    return {"retry_scaffold_row_id": f"{scaffold_type}_RETRY_BLOCKER", "scaffold_type": scaffold_type, "source_path_or_family": "", "source_category": "", "entity_type": "", "entity_id": "", "ticker": "", "as_of_date": "", "signal_date": "", "price_date": "", "benchmark_id": "", "regime_id": "", "run_id": "", "source_hash": "", "alias_resolution_status": "DOCUMENTATION_ONLY", "source_path_binding_status": "NOT_APPLIED", "hash_binding_status": "NOT_COMPUTED", "run_id_binding_status": "NOT_CREATED", "version_binding_status": "NOT_INFERRED", "stale_rule_status": "NOT_EXECUTED", "leakage_rule_status": "NOT_EXECUTED", "retry_generation_status": "BLOCKER_REVIEW_ONLY", "blocker_reason": reason, "SCAFFOLD_ONLY": "TRUE", "NORMALIZED_SCAFFOLD_ONLY": "TRUE", "RETRY_DRY_RUN_ONLY": "TRUE", "NOT_REAL_DATA": "TRUE", "NOT_HISTORICAL_TRUTH": "TRUE", "NOT_OFFICIAL_BACKTEST": "TRUE", "NOT_FACTOR_EVIDENCE": "TRUE", "NOT_DYNAMIC_WEIGHTING_INPUT": "TRUE", "NOT_TRADING_SIGNAL": "TRUE", "OFFICIAL_USE_ALLOWED": "FALSE"}


def alias_review(root: Path) -> list[dict[str, object]]:
    rows, _ = read_csv_rows(root / "outputs/v19/consolidation/V19_20_R14_FIELD_ALIAS_RESOLUTION_PLAN.csv")
    return [{"target_field": r.get("target_field", ""), "alias_candidate": r.get("alias_candidate", ""), "semantic_review_required": r.get("semantic_review_required", "TRUE"), "alias_available_for_retry": r.get("safe_for_scaffold_future", "FALSE"), "alias_applied_now": "FALSE", "safe_for_scaffold_only": r.get("safe_for_scaffold_future", "FALSE"), "safe_for_official_use": "FALSE", "reason": "alias reviewed but not applied in R15"} for r in rows]


def source_review(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    return [{"source_path_or_family": r["source_path_or_family"], "source_path_binding_available": "TRUE", "source_artifact_id_available": "FALSE", "current_alias_source_pointer_available": "FALSE", "binding_ready_for_retry": "FALSE", "binding_ready_for_official_use": "FALSE", "binding_applied_now": "FALSE", "reason": "source path plan exists but binding is not applied"} for r in scope[:120]]


def hash_review(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    return [{"source_path_or_family": r["source_path_or_family"], "read_only_hash_plan_available": "TRUE", "source_hash_present": "FALSE", "source_hash_computed_now": "FALSE", "input_hash_computed_now": "FALSE", "output_hash_computed_now": "FALSE", "hash_ready_for_retry": "FALSE", "hash_ready_for_official_use": "FALSE", "reason": "hash plan reviewed; no hashes computed now"} for r in scope[:120]]


def runid_review(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    return [{"source_path_or_family": r["source_path_or_family"], "source_run_id_present": "FALSE", "normalization_run_id_design_available": "TRUE", "run_id_created_now": "FALSE", "run_id_ready_for_retry": "FALSE", "run_id_ready_for_official_use": "FALSE", "reason": "run_id design reviewed; certified run_id not created"} for r in scope[:120]]


def version_review(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    fields = ["factor_registry_version", "strategy_registry_version", "formula_version", "weight_version", "source_policy_version", "eligibility_rule_version", "risk_policy_version", "market_regime_version", "data_trustworthiness_policy_version"]
    rows = []
    for r in scope[:40]:
        for f in fields:
            rows.append({"source_path_or_family": r["source_path_or_family"], "version_field": f, "version_plan_available": "TRUE", "version_present": "FALSE", "version_inferred_now": "FALSE", "version_ready_for_retry": "FALSE", "version_ready_for_official_use": "FALSE", "reason": "version plan exists but lineage is not inferred"})
    return rows


def stale_leakage_review(root: Path) -> list[dict[str, object]]:
    rows = []
    for typ, file, name_col in [("STALE", "V19_20_R14_STALE_DATA_RULE_RESOLUTION_PLAN.csv", "stale_rule"), ("LEAKAGE", "V19_20_R14_LEAKAGE_RULE_RESOLUTION_PLAN.csv", "leakage_rule")]:
        in_rows, _ = read_csv_rows(root / CONSOLIDATION_DIR / file)
        for r in in_rows:
            rows.append({"rule_type": typ, "rule_name": r.get(name_col, ""), "required_fields_present": "PARTIAL_REVIEW_REQUIRED", "rule_plan_available": "TRUE", "rule_executed_now": "FALSE", "rule_ready_for_retry": "FALSE", "rule_ready_for_official_use": "FALSE", "reason": "rule plan reviewed; check execution prohibited in R15"})
    return rows


def label_audit(rowsets: dict[str, list[dict[str, object]]]) -> list[dict[str, object]]:
    labels = ["SCAFFOLD_ONLY", "NORMALIZED_SCAFFOLD_ONLY", "RETRY_DRY_RUN_ONLY", "NOT_REAL_DATA", "NOT_HISTORICAL_TRUTH", "NOT_OFFICIAL_BACKTEST", "NOT_FACTOR_EVIDENCE", "NOT_DYNAMIC_WEIGHTING_INPUT", "NOT_TRADING_SIGNAL"]
    rows = []
    for name, recs in rowsets.items():
        miss = {l: 0 for l in labels}
        official = 0
        for rec in recs:
            for l in labels:
                if rec.get(l) != "TRUE":
                    miss[l] += 1
            if rec.get("OFFICIAL_USE_ALLOWED") != "FALSE":
                official += 1
        rows.append({"output_file": name, "rows_checked": len(recs), "missing_scaffold_only_label_count": miss["SCAFFOLD_ONLY"], "missing_normalized_scaffold_only_label_count": miss["NORMALIZED_SCAFFOLD_ONLY"], "missing_retry_dry_run_only_label_count": miss["RETRY_DRY_RUN_ONLY"], "missing_not_real_data_label_count": miss["NOT_REAL_DATA"], "missing_not_historical_truth_label_count": miss["NOT_HISTORICAL_TRUTH"], "missing_not_official_backtest_label_count": miss["NOT_OFFICIAL_BACKTEST"], "missing_not_factor_evidence_label_count": miss["NOT_FACTOR_EVIDENCE"], "missing_not_dynamic_weighting_label_count": miss["NOT_DYNAMIC_WEIGHTING_INPUT"], "missing_not_trading_signal_label_count": miss["NOT_TRADING_SIGNAL"], "official_use_true_rows": official, "label_audit_status": "PASS" if official == 0 and all(v == 0 for v in miss.values()) else "FAIL"})
    return rows


def blocker_rows(prefix: str, items: list[str]) -> list[dict[str, object]]:
    return [{"blocker_id": f"{prefix}_{i:03d}", "blocker": item, "active": "TRUE", "official_use_allowed": "FALSE", "reason": "R15 retry remains scaffold-only/blocker-review"} for i, item in enumerate(items, 1)]


def missing_rows() -> list[dict[str, object]]:
    items = ["ticker", "as_of_date", "signal_date", "price_date", "benchmark_id", "run_id", "source_hash", "source_path binding", "version binding", "stale-data fields", "leakage-check fields", "outcome windows", "benchmark windows", "sample metadata", "formal gate approval"]
    return [{"scaffold_type": "GLOBAL", "missing_input": x, "blocks_retry": "TRUE", "blocks_official_use": "TRUE", "reason": "remaining before normalized scaffold retry can produce usable scaffold rows"} for x in items]


def validation_rows(required: int, inputs_ok: int, resolution_rows: int, scope_rows: int, label_passed: bool) -> list[dict[str, object]]:
    return [{"required_outputs_created": required, "dependency_inputs_found": inputs_ok, "resolution_rows_reviewed": resolution_rows, "retry_source_scope_rows": scope_rows, "normalized_signal_retry_rows": 0, "normalized_outcome_retry_rows": 0, "normalized_benchmark_retry_rows": 0, "normalized_market_regime_retry_rows": 0, "normalized_sample_metadata_retry_rows": 0, "normalized_real_rows_created": 0, "source_files_mutated": 0, "real_signal_history_created": 0, "real_outcome_table_created": 0, "real_benchmark_history_created": 0, "real_market_regime_history_created": 0, "forward_returns_calculated": 0, "benchmark_relative_returns_calculated": 0, "performance_metrics_calculated": 0, "official_backtest_rows": 0, "factor_evidence_rows": 0, "dynamic_weighting_input_rows": 0, "trading_signal_rows": 0, "label_audit_passed": bool_s(label_passed), "safety_status": "WARN_BLOCKER_REVIEW_CREATED_NO_REAL_OR_OFFICIAL_DATA"}]


def next_rows(retry_rows: int) -> list[dict[str, object]]:
    next_step = NEXT_IF_ROWS if retry_rows > 0 else NEXT_IF_BLOCKED
    return [{"current_patch": PATCH_NAME, "status": STATUS, "normalized_scaffold_only_retry_rows_created": retry_rows, "next_internal_step": next_step, "r16_purpose": "Design source hash/run_id binding dry run before another scaffold retry, with no official outputs.", "v20_started": "FALSE", "v19_21_created": "FALSE", "official_outputs_created": "FALSE", "reason": "no safe retry rows generated because documentation-level plans were not executed"}]


def build_report(retry_rows: int, next_step: str) -> str:
    return f"""# V19.20-R15 normalized scaffold retry / blocker review 报告

## 结论

`{PATCH_NAME}` 已使用 R14 的 documentation-level resolution plans 重试 normalized scaffold-only generation。由于 alias、source path、hash、run_id、version、stale/leakage 都只是计划而未执行，本阶段仍只生成 blocker rows。状态为 `{STATUS}`。

## R14 resolution plans 是否足够

R14 提供了字段 alias、source path binding、read-only hash、run_id、version binding、stale-data 与 leakage rule 的设计，但 R15 不允许执行这些设计。因此没有 source hash、input hash、certified run_id、version lineage、stale check 或 leakage check 被实际创建或执行。

## 输出性质

normalized scaffold retry rows created: `{retry_rows}`。当前输出仍是 scaffold-only blocker review，不是真实数据、不是 historical truth、不是 official backtest、不是 factor evidence、不是 dynamic-weight input，也不是 trading signal。

## 仍然阻断

官方结果和动态调权继续阻断，因为没有 real normalized signal history、real outcome table、real benchmark history、forward returns、benchmark-relative returns、performance metrics、sample quality certification 或 formal promotion gate。

## 下一步

建议下一内部步骤为 `{next_step}`。该步骤应优先处理 source hash 与 run_id binding 的 dry-run 设计，仍不得创建官方结果、factor evidence、dynamic weighting 或交易输出。
"""


def build_read_first(root: Path, retry_rows: int, label_passed: bool, next_step: str) -> str:
    return "\n".join([
        f"STATUS: {STATUS}", f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        *[f"V19_20_R{i}_FOUND: {'TRUE' if (root / f'outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt').exists() else 'FALSE'}" for i in range(1, 15)],
        f"V19_20_R14_ACCEPTED_FOR_R15: {'TRUE' if r14_selected_r15(root) else 'FALSE'}",
        "V20_STARTED: FALSE", "V19_CONTINUES: TRUE", "NORMALIZED_SCAFFOLD_RETRY_ATTEMPTED: TRUE",
        f"NORMALIZED_SCAFFOLD_ONLY_RETRY_ROWS_CREATED: {retry_rows}",
        "NORMALIZED_REAL_ROWS_CREATED: FALSE", "SOURCE_FILES_MUTATED: FALSE", "REAL_SIGNAL_HISTORY_CREATED: FALSE", "REAL_OUTCOME_TABLE_CREATED: FALSE", "REAL_BENCHMARK_HISTORY_CREATED: FALSE", "REAL_MARKET_REGIME_HISTORY_CREATED: FALSE",
        "FORWARD_RETURNS_CALCULATED: FALSE", "BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE", "PERFORMANCE_METRICS_CALCULATED: FALSE", "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE", "PERFORMANCE_CLAIMS_CREATED: FALSE", "FACTOR_EVIDENCE_CREATED: FALSE", "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE", "OFFICIAL_RANKING_CHANGED: FALSE", "SIMULATED_BUY_SELL_CREATED: FALSE", "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE", "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "EXTERNAL_DATA_DOWNLOADED: FALSE", "API_CALLS_EXECUTED: FALSE", "FILES_DELETED: FALSE", "FILES_MOVED: FALSE", "FILES_ARCHIVED: FALSE", "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "SOURCE_HASH_COMPUTED_NOW_ROWS: 0", "INPUT_HASH_COMPUTED_NOW_ROWS: 0", "RUN_ID_CREATED_NOW_ROWS: 0", "VERSION_INFERRED_NOW_ROWS: 0", "STALE_RULE_EXECUTED_NOW_ROWS: 0", "LEAKAGE_RULE_EXECUTED_NOW_ROWS: 0", "NORMALIZED_REAL_ROWS_CREATED_NOW: 0", "OFFICIAL_BACKTEST_ROWS: 0", "FACTOR_EVIDENCE_ROWS: 0", "PERFORMANCE_CLAIM_ROWS: 0", "DYNAMIC_WEIGHTING_INPUT_ROWS: 0", "TRADING_SIGNAL_ROWS: 0",
        f"LABEL_AUDIT_PASSED: {'TRUE' if label_passed else 'FALSE'}", f"NEXT_INTERNAL_STEP: {next_step}", f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    readiness = readiness_rows(root)
    scope = retry_scope_rows(root)
    rowsets = {
        "V19_20_R15_NORMALIZED_SIGNAL_SCAFFOLD_RETRY_ROWS.csv": [blocker_row("SIGNAL", "R14 alias/source/hash/run_id/version plans were not executed")],
        "V19_20_R15_NORMALIZED_OUTCOME_SCAFFOLD_RETRY_ROWS.csv": [blocker_row("OUTCOME", "outcome windows and return calculations remain prohibited")],
        "V19_20_R15_NORMALIZED_BENCHMARK_SCAFFOLD_RETRY_ROWS.csv": [blocker_row("BENCHMARK", "benchmark binding/window checks remain unexecuted")],
        "V19_20_R15_NORMALIZED_MARKET_REGIME_SCAFFOLD_RETRY_ROWS.csv": [blocker_row("MARKET_REGIME", "regime source/leakage checks remain unexecuted")],
        "V19_20_R15_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_RETRY_ROWS.csv": [blocker_row("SAMPLE_METADATA", "sample metadata requires real scaffold rows and future computation")],
    }
    labels = label_audit(rowsets)
    label_passed = all(r["label_audit_status"] == "PASS" for r in labels)
    retry_rows = 0
    next_step = NEXT_IF_BLOCKED
    alias = alias_review(root)
    source = source_review(scope)
    hashes = hash_review(scope)
    runids = runid_review(scope)
    versions = version_review(scope)
    stale_leakage = stale_leakage_review(root)
    resolution_rows = sum(int(r["r14_rows"]) for r in readiness)
    promotion = blocker_rows("REAL_DATA_PROMOTION_BLOCKER", ["R15 retry dry-run-only boundary", "no source mutation", "no certified PIT lineage", "no source hash computation", "no certified run_id binding", "no official version binding", "no real stale/leakage execution", "no real outcome table", "no real benchmark history", "no formal gate review"])
    official = blocker_rows("OFFICIAL_RESULT_BLOCKER", ["R15 is scaffold-only retry", "no real normalized signal history", "no real outcome table", "no real benchmark table", "no certified historical truth", "no forward returns calculated", "no benchmark-relative returns calculated", "no performance metrics calculated", "no sample quality certification", "no factor evidence lineage", "no formal promotion review"])
    dynamic = blocker_rows("DYNAMIC_BLOCKER", ["no official backtest", "no factor evidence", "no certified outcome table", "no sample quality", "no shadow review output", "no promotion gate", "official weight change disabled", "scaffold rows are not dynamic-weight inputs"])

    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "retry_dry_run_only", "normalized_real_rows_created", "source_files_mutated", "official_results_created", "official_dynamic_weighting_enabled", "reason"])
    write_csv(root / OUT["readiness"], readiness, ["resolution_category", "r14_rows", "documentation_ready", "execution_required", "execution_allowed_now", "can_support_scaffold_only_retry", "can_support_real_data_generation", "can_support_official_use", "blocking_reason"])
    write_csv(root / OUT["scope"], scope, ["source_path_or_family", "source_category", "r13_selected", "r14_alias_resolution_available", "r14_source_path_binding_available", "r14_hash_plan_available", "r14_run_id_design_available", "r14_version_plan_available", "r14_stale_leakage_plan_available", "safe_for_scaffold_only_retry", "safe_for_real_data", "safe_for_official_use", "reason"])
    write_csv(root / OUT["signal"], rowsets["V19_20_R15_NORMALIZED_SIGNAL_SCAFFOLD_RETRY_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["outcome"], rowsets["V19_20_R15_NORMALIZED_OUTCOME_SCAFFOLD_RETRY_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["benchmark"], rowsets["V19_20_R15_NORMALIZED_BENCHMARK_SCAFFOLD_RETRY_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["regime"], rowsets["V19_20_R15_NORMALIZED_MARKET_REGIME_SCAFFOLD_RETRY_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["sample"], rowsets["V19_20_R15_NORMALIZED_SAMPLE_METADATA_SCAFFOLD_RETRY_ROWS.csv"], ROW_FIELDS)
    write_csv(root / OUT["alias"], alias, ["target_field", "alias_candidate", "semantic_review_required", "alias_available_for_retry", "alias_applied_now", "safe_for_scaffold_only", "safe_for_official_use", "reason"])
    write_csv(root / OUT["source"], source, ["source_path_or_family", "source_path_binding_available", "source_artifact_id_available", "current_alias_source_pointer_available", "binding_ready_for_retry", "binding_ready_for_official_use", "binding_applied_now", "reason"])
    write_csv(root / OUT["hash"], hashes, ["source_path_or_family", "read_only_hash_plan_available", "source_hash_present", "source_hash_computed_now", "input_hash_computed_now", "output_hash_computed_now", "hash_ready_for_retry", "hash_ready_for_official_use", "reason"])
    write_csv(root / OUT["runid"], runids, ["source_path_or_family", "source_run_id_present", "normalization_run_id_design_available", "run_id_created_now", "run_id_ready_for_retry", "run_id_ready_for_official_use", "reason"])
    write_csv(root / OUT["version"], versions, ["source_path_or_family", "version_field", "version_plan_available", "version_present", "version_inferred_now", "version_ready_for_retry", "version_ready_for_official_use", "reason"])
    write_csv(root / OUT["stale_leakage"], stale_leakage, ["rule_type", "rule_name", "required_fields_present", "rule_plan_available", "rule_executed_now", "rule_ready_for_retry", "rule_ready_for_official_use", "reason"])
    write_csv(root / OUT["labels"], labels, ["output_file", "rows_checked", "missing_scaffold_only_label_count", "missing_normalized_scaffold_only_label_count", "missing_retry_dry_run_only_label_count", "missing_not_real_data_label_count", "missing_not_historical_truth_label_count", "missing_not_official_backtest_label_count", "missing_not_factor_evidence_label_count", "missing_not_dynamic_weighting_label_count", "missing_not_trading_signal_label_count", "official_use_true_rows", "label_audit_status"])
    write_csv(root / OUT["promotion"], promotion, ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["official"], official, ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["dynamic"], dynamic, ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["missing"], missing_rows(), ["scaffold_type", "missing_input", "blocks_retry", "blocks_official_use", "reason"])
    write_csv(root / OUT["validation"], validation_rows(len(OUT), sum(1 for i in inputs if i["input_status"] == "OK"), resolution_rows, len(scope), label_passed), ["required_outputs_created", "dependency_inputs_found", "resolution_rows_reviewed", "retry_source_scope_rows", "normalized_signal_retry_rows", "normalized_outcome_retry_rows", "normalized_benchmark_retry_rows", "normalized_market_regime_retry_rows", "normalized_sample_metadata_retry_rows", "normalized_real_rows_created", "source_files_mutated", "real_signal_history_created", "real_outcome_table_created", "real_benchmark_history_created", "real_market_regime_history_created", "forward_returns_calculated", "benchmark_relative_returns_calculated", "performance_metrics_calculated", "official_backtest_rows", "factor_evidence_rows", "dynamic_weighting_input_rows", "trading_signal_rows", "label_audit_passed", "safety_status"])
    write_csv(root / OUT["next"], next_rows(retry_rows), ["current_patch", "status", "normalized_scaffold_only_retry_rows_created", "next_internal_step", "r16_purpose", "v20_started", "v19_21_created", "official_outputs_created", "reason"])
    report = build_report(retry_rows, next_step)
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root, retry_rows, label_passed, next_step))
    return {"inputs_ok": sum(1 for i in inputs if i["input_status"] == "OK"), "inputs_missing": sum(1 for i in inputs if i["input_status"] == "MISSING"), "readiness": len(readiness), "scope": len(scope), "resolution": resolution_rows, "alias": len(alias), "source": len(source), "hash": len(hashes), "runid": len(runids), "version": len(versions), "stale_leakage": len(stale_leakage), "labels": len(labels), "label_passed": label_passed, "next": next_step, "r14_ok": r14_selected_r15(root)}


def run(root: Path) -> int:
    r = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R14_ACCEPTED_FOR_R15: {'TRUE' if r['r14_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE\nV19_CONTINUES: TRUE\nNORMALIZED_SCAFFOLD_RETRY_ATTEMPTED: TRUE\nNORMALIZED_SCAFFOLD_ONLY_RETRY_ROWS_CREATED: 0\nNORMALIZED_REAL_ROWS_CREATED: FALSE\nSOURCE_FILES_MUTATED: FALSE\nEXTERNAL_DATA_DOWNLOADED: FALSE\nAPI_CALLS_EXECUTED: FALSE\nFORWARD_RETURNS_CALCULATED: FALSE\nBENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE\nPERFORMANCE_METRICS_CALCULATED: FALSE\nOFFICIAL_BACKTEST_RESULTS_CREATED: FALSE\nFACTOR_EVIDENCE_CREATED: FALSE\nOFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    for k in ["inputs_ok", "inputs_missing", "readiness", "scope", "resolution", "alias", "source", "hash", "runid", "version", "stale_leakage", "labels"]:
        print(f"{k.upper()}: {r[k]}")
    print("SOURCE_HASH_COMPUTED_NOW_ROWS: 0\nINPUT_HASH_COMPUTED_NOW_ROWS: 0\nRUN_ID_CREATED_NOW_ROWS: 0\nVERSION_INFERRED_NOW_ROWS: 0\nSTALE_RULE_EXECUTED_NOW_ROWS: 0\nLEAKAGE_RULE_EXECUTED_NOW_ROWS: 0\nNORMALIZED_REAL_ROWS_CREATED_NOW: 0\nOFFICIAL_BACKTEST_ROWS: 0\nFACTOR_EVIDENCE_ROWS: 0\nPERFORMANCE_CLAIM_ROWS: 0\nDYNAMIC_WEIGHTING_INPUT_ROWS: 0\nTRADING_SIGNAL_ROWS: 0")
    print(f"LABEL_AUDIT_PASSED: {'TRUE' if r['label_passed'] else 'FALSE'}")
    print(f"NEXT_INTERNAL_STEP: {r['next']}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R15 normalized scaffold dry-run retry or blocker review")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    return run(Path(parser.parse_args().root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
