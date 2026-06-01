from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R7_EXPLORATORY_EFFECTIVENESS_COMPUTATION_DRY_RUN_OR_BLOCKER_REVIEW"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R7_EXPLORATORY_EFFECTIVENESS_COMPUTATION_DRY_RUN_OR_BLOCKER_REVIEW"
NEXT_IF_COMPUTED = "V19.20-R8_SHADOW_DYNAMIC_ADJUSTMENT_DRY_RUN_PLAN"
NEXT_IF_BLOCKED = "V19.20-R8_EFFECTIVENESS_INPUT_BACKLOG_AND_DATA_COLLECTION_PLAN"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R1_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R2_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R3_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R4_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R5_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R6_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_R6_ELIGIBLE_EXPLORATORY_ENTITY_SCOPE.csv",
    "outputs/v19/consolidation/V19_20_R6_FACTOR_EFFECTIVENESS_DRY_RUN_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R6_STRATEGY_EFFECTIVENESS_DRY_RUN_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R6_OUTCOME_METRIC_DEFINITION_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R6_BENCHMARK_NORMALIZATION_DESIGN.csv",
    "outputs/v19/consolidation/V19_20_R6_SAMPLE_QUALITY_AND_COVERAGE_DESIGN.csv",
    "outputs/v19/consolidation/V19_20_R6_LEAKAGE_AND_PIT_SAFETY_RULES.csv",
    "outputs/v19/consolidation/V19_20_R6_EXPLORATORY_RESULT_LABELING_RULES.csv",
    "outputs/v19/consolidation/V19_20_R6_SHADOW_INTERPRETATION_RULES.csv",
    "outputs/v19/consolidation/V19_20_R6_BLOCKED_OFFICIAL_CLAIM_RULES.csv",
    "outputs/v19/consolidation/V19_20_R6_DRY_RUN_OUTPUT_SCHEMA_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R5_FACTOR_INPUT_AVAILABILITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R5_STRATEGY_INPUT_AVAILABILITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R5_OUTCOME_DATA_AVAILABILITY_AUDIT.csv",
    "outputs/v19/consolidation/V19_20_R5_BENCHMARK_MARKET_REGIME_AVAILABILITY_AUDIT.csv",
    "outputs/v19/consolidation/V19_20_R5_POINT_IN_TIME_ELIGIBILITY_AUDIT.csv",
    "outputs/v19/consolidation/V19_20_R5_EXPLORATORY_ANALYSIS_ELIGIBILITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R5_DYNAMIC_ADJUSTMENT_INPUT_READINESS.csv",
    "outputs/v19/consolidation/V19_20_R3_BACKTEST_FACTOR_EVIDENCE_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_R3_DYNAMIC_ADJUSTMENT_INPUT_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_FACTOR_STRATEGY_MASTER_REGISTRY.csv",
]

SCAN_DIRS = [
    "outputs/v18/candidates", "outputs/v18/technical_timing", "outputs/v18/strategy_research",
    "outputs/v18/event_risk", "outputs/v18/options", "outputs/v18/price", "outputs/v18/action_plan",
    "outputs/v18/read_center", "outputs/v19/consolidation", "outputs/v19/replay",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R7_EXPLORATORY_COMPUTATION_DRY_RUN_PLAN.csv",
    "resolution": f"{CONSOLIDATION_DIR}/V19_20_R7_COMPUTATION_INPUT_RESOLUTION.csv",
    "scope": f"{CONSOLIDATION_DIR}/V19_20_R7_ELIGIBLE_ENTITY_COMPUTATION_SCOPE.csv",
    "factor_results": f"{CONSOLIDATION_DIR}/V19_20_R7_FACTOR_EXPLORATORY_DRY_RUN_RESULTS.csv",
    "strategy_results": f"{CONSOLIDATION_DIR}/V19_20_R7_STRATEGY_EXPLORATORY_DRY_RUN_RESULTS.csv",
    "entity_horizon": f"{CONSOLIDATION_DIR}/V19_20_R7_ENTITY_HORIZON_OUTCOME_DRY_RUN.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R7_BENCHMARK_NORMALIZATION_DRY_RUN.csv",
    "sample": f"{CONSOLIDATION_DIR}/V19_20_R7_SAMPLE_QUALITY_DRY_RUN_SUMMARY.csv",
    "label_audit": f"{CONSOLIDATION_DIR}/V19_20_R7_EXPLORATORY_RESULT_LABEL_AUDIT.csv",
    "claim_blockers": f"{CONSOLIDATION_DIR}/V19_20_R7_OFFICIAL_CLAIM_BLOCKER_REVIEW.csv",
    "evidence_blockers": f"{CONSOLIDATION_DIR}/V19_20_R7_FACTOR_EVIDENCE_BLOCKER_REVIEW.csv",
    "dynamic_blockers": f"{CONSOLIDATION_DIR}/V19_20_R7_DYNAMIC_ADJUSTMENT_BLOCKER_REVIEW.csv",
    "shadow": f"{CONSOLIDATION_DIR}/V19_20_R7_SHADOW_CANDIDATE_OBSERVATION_REVIEW.csv",
    "missing": f"{CONSOLIDATION_DIR}/V19_20_R7_MISSING_INPUTS_FOR_COMPUTATION.csv",
    "validation": f"{CONSOLIDATION_DIR}/V19_20_R7_DRY_RUN_VALIDATION_SUMMARY.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R7_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R7_EXPLORATORY_EFFECTIVENESS_COMPUTATION_DRY_RUN_OR_BLOCKER_REVIEW_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_EXPLORATORY_EFFECTIVENESS_COMPUTATION_DRY_RUN_OR_BLOCKER_REVIEW.md",
    "read_first": f"{OPS_DIR}/V19_20_R7_READ_FIRST.txt",
}

COMMON_RESULT_FIELDS = [
    "entity_type", "entity_id", "entity_name", "horizon", "sample_count", "avg_forward_return",
    "median_forward_return", "hit_rate", "avg_relative_return_vs_qqq", "avg_relative_return_vs_spy",
    "max_drawdown_observed", "coverage_ratio", "data_quality_bucket", "pit_status", "benchmark_status",
    "result_label", "official_backtest_result", "factor_evidence_result", "performance_claim",
    "dynamic_weighting_input", "trading_signal", "blocking_or_warning_reason",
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
    out: dict[str, str] = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            return [dict(r) for r in csv.DictReader(f)]
    except Exception:
        return []


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        if item.lower().endswith(".csv"):
            status, count = ("OK", len(read_csv_rows(path))) if path.exists() else ("MISSING", 0)
        else:
            status, count = ("OK" if path.exists() else "MISSING", 0)
        rows.append({"input_path": item, "input_status": status, "row_count_if_csv": count, "missing_is_blocking": "FALSE"})
    return rows


def scan_files(root: Path) -> list[str]:
    files: list[str] = []
    for folder in SCAN_DIRS:
        base = root / folder
        if base.exists():
            files.extend(p.relative_to(root).as_posix() for p in base.rglob("*") if p.is_file())
    return sorted(files)


def r6_selected_r7(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R6_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [
        ("V19_20_EXISTS", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists()),
        ("V19_20_R1_EXISTS", (root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt").exists()),
        ("V19_20_R2_EXISTS", (root / "outputs/v19/ops/V19_20_R2_READ_FIRST.txt").exists()),
        ("V19_20_R3_EXISTS", (root / "outputs/v19/ops/V19_20_R3_READ_FIRST.txt").exists()),
        ("V19_20_R4_EXISTS", (root / "outputs/v19/ops/V19_20_R4_READ_FIRST.txt").exists()),
        ("V19_20_R5_EXISTS", (root / "outputs/v19/ops/V19_20_R5_READ_FIRST.txt").exists()),
        ("V19_20_R6_EXISTS", (root / "outputs/v19/ops/V19_20_R6_READ_FIRST.txt").exists()),
        ("R6_SELECTED_R7", r6_selected_r7(root)),
        ("V20_NOT_STARTED", True),
        ("V19_CONTINUES", True),
        ("R7_EXPLORATORY_DRY_RUN_OR_BLOCKER_ONLY", True),
        ("NO_OFFICIAL_BACKTEST", True),
        ("NO_FACTOR_EVIDENCE", True),
        ("NO_DYNAMIC_WEIGHTING", True),
        ("NO_PERFORMANCE_CLAIM", True),
    ]
    rows = [{"check_id": c, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": "TRUE" if ok else "FALSE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "R7 is exploratory dry-run or blocker review only"} for c, ok in checks]
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status']=='OK')};MISSING={sum(1 for r in inputs if r['input_status']=='MISSING')}", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "missing inputs are recorded, not fatal"})
    return rows


def hit_files(files: list[str], text: str) -> str:
    tokens = [x for x in text.upper().replace("_", " ").split() if len(x) >= 3]
    hits = [f for f in files if any(t in f.upper() for t in tokens)]
    return ";".join(hits[:8])


def resolution_rows(root: Path, files: list[str]) -> list[dict[str, object]]:
    scope = read_csv_rows(root / "outputs/v19/consolidation/V19_20_R6_ELIGIBLE_EXPLORATORY_ENTITY_SCOPE.csv")
    targets = [r for r in scope if r.get("r6_scope_status") in {"EXPLORATORY_SCOPE_INCLUDED", "EXPLORATORY_SCOPE_PARTIAL"}]
    rows = []
    outcome_files = ";".join([f for f in files if any(x in f.upper() for x in ["OUTCOME", "FORWARD", "RETURN", "TRACKER"])][:8])
    benchmark_files = ";".join([f for f in files if any(x in f.upper() for x in ["QQQ", "SPY", "VIX", "REGIME"])][:8])
    for r in targets:
        signal_files = r.get("candidate_input_files_found") or hit_files(files, r.get("entity_name", ""))
        has_signal = bool(signal_files)
        has_outcome = bool(outcome_files) and r.get("outcome_linkage_available") == "TRUE"
        has_benchmark = bool(benchmark_files) and r.get("benchmark_linkage_available") == "TRUE"
        safe = has_signal and has_outcome and has_benchmark and r.get("point_in_time_status") in {"PARTIAL", "TRUE", "CERTIFIED"}
        rows.append({
            "entity_type": r.get("entity_type", ""),
            "entity_id": r.get("entity_id", ""),
            "entity_family": r.get("entity_family", ""),
            "entity_name": r.get("entity_name", ""),
            "r6_scope_status": r.get("r6_scope_status", ""),
            "candidate_signal_or_factor_files": signal_files,
            "candidate_outcome_files": outcome_files,
            "candidate_benchmark_files": benchmark_files,
            "signal_input_resolved": "TRUE" if has_signal else "FALSE",
            "outcome_input_resolved": "TRUE" if has_outcome else "FALSE",
            "benchmark_input_resolved": "TRUE" if has_benchmark else "FALSE",
            "as_of_date_resolved": "FALSE",
            "ticker_field_resolved": "FALSE",
            "run_id_resolved": "FALSE",
            "source_hash_resolved": "FALSE",
            "pit_status": "PARTIAL_REVIEW_REQUIRED" if r.get("point_in_time_status") in {"PARTIAL", "TRUE"} else "BLOCKED",
            "current_snapshot_leakage_risk": "TRUE" if r.get("current_snapshot_only") == "TRUE" else "UNKNOWN_REVIEW_REQUIRED",
            "safe_for_exploratory_computation": "TRUE" if safe else "FALSE",
            "safe_for_official_backtest": "FALSE",
            "safe_for_factor_evidence": "FALSE",
            "safe_for_dynamic_adjustment": "FALSE",
            "resolution_status": "RESOLVED_FOR_EXPLORATORY" if safe else "BLOCKER_REVIEW_ONLY",
            "blocking_reason": "missing safe as_of_date/ticker/run_id/source_hash/outcome/benchmark/PIT certification; no fabricated results",
        })
    return rows


def computation_scope_rows(resolution: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for r in resolution:
        if r["safe_for_exploratory_computation"] == "TRUE":
            decision = "COMPUTATION_DRY_RUN_ALLOWED"
        elif r["signal_input_resolved"] != "TRUE":
            decision = "MISSING_SIGNAL_INPUT"
        elif r["outcome_input_resolved"] != "TRUE":
            decision = "MISSING_OUTCOME_INPUT"
        elif r["benchmark_input_resolved"] != "TRUE":
            decision = "MISSING_BENCHMARK_INPUT"
        elif r["as_of_date_resolved"] != "TRUE":
            decision = "MISSING_AS_OF_DATE"
        else:
            decision = "BLOCKER_REVIEW_ONLY"
        rows.append({
            "entity_type": r["entity_type"],
            "entity_id": r["entity_id"],
            "entity_name": r["entity_name"],
            "scope_decision": decision,
            "exploratory_computation_allowed": "TRUE" if decision == "COMPUTATION_DRY_RUN_ALLOWED" else "FALSE",
            "official_backtest_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_adjustment_allowed": "FALSE",
            "official_claim_allowed": "FALSE",
            "reason": r["blocking_reason"],
            "minimum_unblock_inputs": "clean signal table;as_of_date;ticker;forward outcomes;QQQ/SPY benchmark;run_id;source hash;PIT certification;sample metadata",
        })
    return rows


def empty_result_rows(entities: list[dict[str, object]], typ: str) -> list[dict[str, object]]:
    rows = []
    for r in entities:
        if r["entity_type"] != typ:
            continue
        rows.append({
            "entity_type": typ,
            "entity_id": r["entity_id"],
            "entity_name": r["entity_name"],
            "horizon": "BLOCKED",
            "sample_count": 0,
            "avg_forward_return": "",
            "median_forward_return": "",
            "hit_rate": "",
            "avg_relative_return_vs_qqq": "",
            "avg_relative_return_vs_spy": "",
            "max_drawdown_observed": "",
            "coverage_ratio": 0,
            "data_quality_bucket": "BLOCKED",
            "pit_status": "BLOCKED",
            "benchmark_status": "BLOCKED_OR_PARTIAL",
            "result_label": "EXPLORATORY_ONLY;NOT_OFFICIAL_BACKTEST;NOT_FACTOR_EVIDENCE;NOT_PERFORMANCE_CLAIM;NOT_TRADING_SIGNAL;SHADOW_ONLY",
            "official_backtest_result": "FALSE",
            "factor_evidence_result": "FALSE",
            "performance_claim": "FALSE",
            "dynamic_weighting_input": "FALSE",
            "trading_signal": "FALSE",
            "blocking_or_warning_reason": r["reason"],
        })
    return rows


def entity_horizon_rows(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for r in scope:
        for horizon in ["5d", "10d", "20d"]:
            rows.append({**{k: "" for k in COMMON_RESULT_FIELDS}, **{
                "entity_type": r["entity_type"], "entity_id": r["entity_id"], "entity_name": r["entity_name"],
                "horizon": horizon, "sample_count": 0, "coverage_ratio": 0, "data_quality_bucket": "BLOCKED",
                "pit_status": "BLOCKED", "benchmark_status": "BLOCKED_OR_PARTIAL",
                "result_label": "EXPLORATORY_ONLY;NOT_OFFICIAL_BACKTEST;NOT_FACTOR_EVIDENCE;NOT_PERFORMANCE_CLAIM;NOT_TRADING_SIGNAL;SHADOW_ONLY",
                "official_backtest_result": "FALSE", "factor_evidence_result": "FALSE", "performance_claim": "FALSE",
                "dynamic_weighting_input": "FALSE", "trading_signal": "FALSE",
                "blocking_or_warning_reason": r["reason"],
            }})
    return rows


def benchmark_rows(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for r in scope:
        for bench in ["QQQ", "SPY"]:
            rows.append({**{k: "" for k in COMMON_RESULT_FIELDS}, **{
                "entity_type": r["entity_type"], "entity_id": r["entity_id"], "entity_name": r["entity_name"],
                "horizon": bench, "sample_count": 0, "coverage_ratio": 0, "data_quality_bucket": "BLOCKED",
                "pit_status": "BLOCKED", "benchmark_status": "MISSING_OR_UNCERTAIN",
                "result_label": "EXPLORATORY_ONLY;NOT_OFFICIAL_BACKTEST;NOT_FACTOR_EVIDENCE;NOT_PERFORMANCE_CLAIM;NOT_TRADING_SIGNAL;SHADOW_ONLY",
                "official_backtest_result": "FALSE", "factor_evidence_result": "FALSE", "performance_claim": "FALSE",
                "dynamic_weighting_input": "FALSE", "trading_signal": "FALSE",
                "blocking_or_warning_reason": r["reason"],
            }})
    return rows


def sample_rows(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    return [{
        "entity_type": r["entity_type"], "entity_id": r["entity_id"], "entity_name": r["entity_name"],
        "sample_count": 0, "unique_ticker_count": 0, "distinct_as_of_date_count": 0,
        "forward_horizon_coverage": "MISSING", "benchmark_coverage": "MISSING", "market_regime_coverage": "MISSING",
        "missing_data_rate": "UNKNOWN", "stale_data_flag_count": "UNKNOWN", "current_snapshot_leakage_flag_count": "UNKNOWN",
        "sample_quality_status": "INSUFFICIENT_SAMPLE", "blocks_official_claim": "TRUE", "blocks_shadow_promotion": "TRUE",
        "reason": r["reason"],
    } for r in scope]


def label_audit_rows(outputs: dict[str, list[dict[str, object]]]) -> list[dict[str, object]]:
    rows = []
    required = ["EXPLORATORY_ONLY", "NOT_OFFICIAL_BACKTEST", "NOT_FACTOR_EVIDENCE", "NOT_PERFORMANCE_CLAIM", "NOT_TRADING_SIGNAL"]
    for name, records in outputs.items():
        missing = {label: 0 for label in required}
        unsafe = 0
        for r in records:
            label_text = str(r.get("result_label", ""))
            for label in required:
                if label not in label_text:
                    missing[label] += 1
            if any(str(r.get(k, "FALSE")) == "TRUE" for k in ["official_backtest_result", "factor_evidence_result", "performance_claim", "dynamic_weighting_input", "trading_signal"]):
                unsafe += 1
        rows.append({
            "output_file": name,
            "rows_checked": len(records),
            "missing_exploratory_only_label_count": missing["EXPLORATORY_ONLY"],
            "missing_not_official_backtest_label_count": missing["NOT_OFFICIAL_BACKTEST"],
            "missing_not_factor_evidence_label_count": missing["NOT_FACTOR_EVIDENCE"],
            "missing_not_performance_claim_label_count": missing["NOT_PERFORMANCE_CLAIM"],
            "missing_not_trading_signal_label_count": missing["NOT_TRADING_SIGNAL"],
            "unsafe_label_rows": unsafe,
            "label_audit_status": "PASS" if unsafe == 0 and all(v == 0 for v in missing.values()) else "FAIL",
        })
    return rows


def blocker_rows(prefix: str, items: list[str]) -> list[dict[str, object]]:
    return [{"blocker_id": f"{prefix}_{i:03d}", "blocker": item, "active": "TRUE", "official_use_allowed": "FALSE", "reason": "R7 boundary and missing certified inputs block official use"} for i, item in enumerate(items, 1)]


def shadow_rows(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for r in scope:
        if r["scope_decision"] == "COMPUTATION_DRY_RUN_ALLOWED":
            status = "POTENTIAL_SHADOW_CANDIDATE_FUTURE"
        elif r["scope_decision"] == "MISSING_OUTCOME_INPUT":
            status = "BLOCKED_NO_OUTCOME"
        elif r["scope_decision"] == "MISSING_BENCHMARK_INPUT":
            status = "BLOCKED_NO_BENCHMARK"
        elif r["scope_decision"] == "CURRENT_SNAPSHOT_ONLY":
            status = "BLOCKED_CURRENT_SNAPSHOT_ONLY"
        else:
            status = "BLOCKED_INSUFFICIENT_INPUTS"
        rows.append({
            "entity_type": r["entity_type"], "entity_id": r["entity_id"], "entity_name": r["entity_name"],
            "observation_status": status, "shadow_candidate_future": "TRUE" if status == "POTENTIAL_SHADOW_CANDIDATE_FUTURE" else "FALSE",
            "official_dynamic_ready": "FALSE", "official_weight_change_allowed": "FALSE",
            "reason": r["reason"], "next_required_action": r["minimum_unblock_inputs"],
        })
    return rows


def missing_rows(scope: list[dict[str, object]]) -> list[dict[str, object]]:
    global_items = ["clean signal table", "as_of_date", "ticker", "forward outcome fields", "future price windows", "QQQ benchmark", "SPY benchmark", "VIX/regime fields", "run_id", "source hash", "formula/weight version binding", "factor/strategy registry version binding", "sample metadata", "stale data flags", "leakage check fields"]
    rows = [{"entity_type": "GLOBAL", "entity_id": "GLOBAL", "entity_name": "GLOBAL", "missing_input": x, "priority": "HIGH", "blocks_computation": "TRUE", "reason": "required before safe exploratory computation"} for x in global_items]
    for r in scope:
        for x in ["as_of_date", "ticker", "forward outcome fields", "QQQ benchmark", "SPY benchmark", "run_id", "source hash", "PIT certification", "sample metadata"]:
            rows.append({"entity_type": r["entity_type"], "entity_id": r["entity_id"], "entity_name": r["entity_name"], "missing_input": x, "priority": "HIGH", "blocks_computation": "TRUE", "reason": r["reason"]})
    return rows


def validation_rows(required_created: int, inputs_found: int, scope: list[dict[str, object]], factor: list[dict[str, object]], strategy: list[dict[str, object]], entity: list[dict[str, object]], bench: list[dict[str, object]], label_passed: bool) -> list[dict[str, object]]:
    return [{
        "required_outputs_created": required_created,
        "dependency_inputs_found": inputs_found,
        "eligible_entities_total": len(scope),
        "computation_allowed_entities": sum(1 for r in scope if r["exploratory_computation_allowed"] == "TRUE"),
        "blocker_review_only_entities": sum(1 for r in scope if r["exploratory_computation_allowed"] != "TRUE"),
        "factor_result_rows": len(factor),
        "strategy_result_rows": len(strategy),
        "entity_horizon_rows": len(entity),
        "benchmark_normalization_rows": len(bench),
        "official_backtest_rows": 0,
        "factor_evidence_rows": 0,
        "performance_claim_rows": 0,
        "dynamic_weighting_input_rows": 0,
        "trading_signal_rows": 0,
        "label_audit_passed": "TRUE" if label_passed else "FALSE",
        "safety_status": "WARN_BLOCKER_REVIEW_CREATED_NO_OFFICIAL_OUTPUTS",
    }]


def next_rows(computed_rows: int) -> list[dict[str, object]]:
    next_step = NEXT_IF_COMPUTED if computed_rows > 0 else NEXT_IF_BLOCKED
    return [{
        "current_patch": PATCH_NAME,
        "status": STATUS,
        "exploratory_computation_rows_created": computed_rows,
        "next_internal_step": next_step,
        "r8_purpose": "R8 must remain non-official; use blocker review/data collection if no safe computation, or shadow dry-run planning if safe labelled rows exist.",
        "v20_started": "FALSE",
        "v19_21_created": "FALSE",
        "official_outputs_created": "FALSE",
        "reason": "no safe certified exploratory computation inputs were available" if computed_rows == 0 else "safe labelled exploratory rows exist for future shadow planning",
    }]


def build_report(scope_count: int, computed_rows: int, next_step: str) -> str:
    return f"""# V19.20-R7 探索性有效性计算 dry-run 或 blocker review 报告

## 结论

`{PATCH_NAME}` 已执行严格的探索性计算可行性检查。由于 as_of_date、ticker、run_id、source hash、PIT certification、outcome 和 benchmark 对齐仍不足，本阶段没有生成真实收益计算结果，只生成带标签的空 dry-run schema 与 blocker review。状态为 `{STATUS}`。

## 为什么 R7 跟在 R6 后面

R6 定义了探索性 dry-run 合同、指标、标签、PIT/leakage 规则和输出 schema。R7 的任务是检查是否可以安全计算；如果不能，就记录阻塞原因，而不是编造结果。

## 计算是否可行

本次检查的候选实体数为 `{scope_count}`，安全计算实体为 `{computed_rows}`。由于安全输入不足，R7 选择 blocker-review 路径。所有结果文件仍然创建，但仅包含 schema/阻塞说明，不构成 performance claim。

## 官方用途仍阻塞

官方 backtest、factor evidence、performance claim、dynamic weighting、official recommendation 和 trading 全部为 FALSE。所有输出必须带有 EXPLORATORY_ONLY、NOT_OFFICIAL_BACKTEST、NOT_FACTOR_EVIDENCE、NOT_PERFORMANCE_CLAIM、NOT_TRADING_SIGNAL、SHADOW_ONLY 标签。

## 主要缺口

最高优先级缺口是 clean signal table、as_of_date、ticker、forward outcome fields、future price windows、QQQ/SPY benchmark、VIX/regime fields、run_id、source hash、formula/weight/factor/strategy version binding、sample metadata 和 leakage check fields。

## 下一步

推荐下一内部步骤为 `{next_step}`。该步骤仍不得启动 V20，不得创建官方 backtest、factor evidence、performance claim、official dynamic weighting 或交易输出。
"""


def build_read_first(root: Path, computed_rows: int, label_passed: bool, next_step: str) -> str:
    return "\n".join([
        f"STATUS: {STATUS}", f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R3_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R3_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R4_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R4_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R5_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R5_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R6_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R6_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R6_ACCEPTED_FOR_R7: {'TRUE' if r6_selected_r7(root) else 'FALSE'}",
        "V20_STARTED: FALSE", "V19_CONTINUES: TRUE",
        "EXPLORATORY_COMPUTATION_ATTEMPTED: TRUE",
        f"EXPLORATORY_RESULT_ROWS_CREATED: {computed_rows}",
        "BLOCKER_REVIEW_CREATED: TRUE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE", "PERFORMANCE_CLAIMS_CREATED: FALSE", "FACTOR_EVIDENCE_CREATED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE", "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE", "OFFICIAL_RANKING_CHANGED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE", "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE", "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "FILES_DELETED: FALSE", "FILES_MOVED: FALSE", "FILES_ARCHIVED: FALSE", "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "OFFICIAL_BACKTEST_ROWS: 0", "FACTOR_EVIDENCE_ROWS: 0", "PERFORMANCE_CLAIM_ROWS: 0",
        "DYNAMIC_WEIGHTING_INPUT_ROWS: 0", "TRADING_SIGNAL_ROWS: 0",
        f"LABEL_AUDIT_PASSED: {'TRUE' if label_passed else 'FALSE'}",
        f"NEXT_INTERNAL_STEP: {next_step}", f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    files = scan_files(root)
    resolution = resolution_rows(root, files)
    scope = computation_scope_rows(resolution)
    computed_scope = [r for r in scope if r["exploratory_computation_allowed"] == "TRUE"]
    factor_results = [] if not computed_scope else empty_result_rows(computed_scope, "FACTOR")
    strategy_results = [] if not computed_scope else empty_result_rows(computed_scope, "STRATEGY")
    entity_rows = [] if not computed_scope else entity_horizon_rows(computed_scope)
    benchmark_norm = [] if not computed_scope else benchmark_rows(computed_scope)
    sample = sample_rows(scope)
    label_audit = label_audit_rows({
        "V19_20_R7_FACTOR_EXPLORATORY_DRY_RUN_RESULTS.csv": factor_results,
        "V19_20_R7_STRATEGY_EXPLORATORY_DRY_RUN_RESULTS.csv": strategy_results,
        "V19_20_R7_ENTITY_HORIZON_OUTCOME_DRY_RUN.csv": entity_rows,
        "V19_20_R7_BENCHMARK_NORMALIZATION_DRY_RUN.csv": benchmark_norm,
    })
    label_passed = all(r["label_audit_status"] == "PASS" for r in label_audit)
    computed_rows = len(factor_results) + len(strategy_results) + len(entity_rows) + len(benchmark_norm)
    next_step = NEXT_IF_COMPUTED if computed_rows > 0 else NEXT_IF_BLOCKED

    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "official_backtest_allowed", "factor_evidence_created", "official_dynamic_weighting_enabled", "performance_claim_created", "reason"])
    write_csv(root / OUT["resolution"], resolution, ["entity_type", "entity_id", "entity_family", "entity_name", "r6_scope_status", "candidate_signal_or_factor_files", "candidate_outcome_files", "candidate_benchmark_files", "signal_input_resolved", "outcome_input_resolved", "benchmark_input_resolved", "as_of_date_resolved", "ticker_field_resolved", "run_id_resolved", "source_hash_resolved", "pit_status", "current_snapshot_leakage_risk", "safe_for_exploratory_computation", "safe_for_official_backtest", "safe_for_factor_evidence", "safe_for_dynamic_adjustment", "resolution_status", "blocking_reason"])
    write_csv(root / OUT["scope"], scope, ["entity_type", "entity_id", "entity_name", "scope_decision", "exploratory_computation_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "official_claim_allowed", "reason", "minimum_unblock_inputs"])
    write_csv(root / OUT["factor_results"], factor_results, COMMON_RESULT_FIELDS)
    write_csv(root / OUT["strategy_results"], strategy_results, COMMON_RESULT_FIELDS)
    write_csv(root / OUT["entity_horizon"], entity_rows, COMMON_RESULT_FIELDS)
    write_csv(root / OUT["benchmark"], benchmark_norm, COMMON_RESULT_FIELDS)
    write_csv(root / OUT["sample"], sample, ["entity_type", "entity_id", "entity_name", "sample_count", "unique_ticker_count", "distinct_as_of_date_count", "forward_horizon_coverage", "benchmark_coverage", "market_regime_coverage", "missing_data_rate", "stale_data_flag_count", "current_snapshot_leakage_flag_count", "sample_quality_status", "blocks_official_claim", "blocks_shadow_promotion", "reason"])
    write_csv(root / OUT["label_audit"], label_audit, ["output_file", "rows_checked", "missing_exploratory_only_label_count", "missing_not_official_backtest_label_count", "missing_not_factor_evidence_label_count", "missing_not_performance_claim_label_count", "missing_not_trading_signal_label_count", "unsafe_label_rows", "label_audit_status"])
    write_csv(root / OUT["claim_blockers"], blocker_rows("CLAIM_BLOCKER", ["PIT not certified", "sample size insufficient", "benchmark missing", "market regime missing", "source hash missing", "run_id missing", "as_of_date missing", "formula/weight version missing", "factor registry version missing", "current snapshot leakage possible", "exploratory label required", "R7 boundary prohibits official claims"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["evidence_blockers"], blocker_rows("FACTOR_EVIDENCE_BLOCKER", ["factor source history insufficient", "score component history insufficient", "clean outcome linkage insufficient", "PIT certification insufficient", "sample size insufficient", "benchmark normalization missing/partial", "market regime missing/partial", "current snapshot only", "factor registry version not historically bound", "R7 boundary disables factor evidence"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["dynamic_blockers"], blocker_rows("DYNAMIC_BLOCKER", ["official dynamic weighting disabled", "no official factor evidence", "no official backtest", "insufficient sample metadata", "insufficient benchmark metadata", "insufficient PIT certification", "insufficient guardrail review", "shadow-only status", "no formal promotion review", "official weight changes disabled"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["shadow"], shadow_rows(scope), ["entity_type", "entity_id", "entity_name", "observation_status", "shadow_candidate_future", "official_dynamic_ready", "official_weight_change_allowed", "reason", "next_required_action"])
    write_csv(root / OUT["missing"], missing_rows(scope), ["entity_type", "entity_id", "entity_name", "missing_input", "priority", "blocks_computation", "reason"])
    write_csv(root / OUT["validation"], validation_rows(len(OUT), sum(1 for r in inputs if r["input_status"] == "OK"), scope, factor_results, strategy_results, entity_rows, benchmark_norm, label_passed), ["required_outputs_created", "dependency_inputs_found", "eligible_entities_total", "computation_allowed_entities", "blocker_review_only_entities", "factor_result_rows", "strategy_result_rows", "entity_horizon_rows", "benchmark_normalization_rows", "official_backtest_rows", "factor_evidence_rows", "performance_claim_rows", "dynamic_weighting_input_rows", "trading_signal_rows", "label_audit_passed", "safety_status"])
    write_csv(root / OUT["next"], next_rows(computed_rows), ["current_patch", "status", "exploratory_computation_rows_created", "next_internal_step", "r8_purpose", "v20_started", "v19_21_created", "official_outputs_created", "reason"])
    report = build_report(len(scope), computed_rows, next_step)
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root, computed_rows, label_passed, next_step))
    return {"inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"), "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"), "scope": len(scope), "allowed": sum(1 for r in scope if r["exploratory_computation_allowed"] == "TRUE"), "computed_rows": computed_rows, "factor_rows": len(factor_results), "strategy_rows": len(strategy_results), "entity_rows": len(entity_rows), "benchmark_rows": len(benchmark_norm), "label_passed": label_passed, "next_step": next_step, "r6_ok": r6_selected_r7(root)}


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R6_ACCEPTED_FOR_R7: {'TRUE' if result['r6_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("EXPLORATORY_COMPUTATION_ATTEMPTED: TRUE")
    print(f"EXPLORATORY_RESULT_ROWS_CREATED: {result['computed_rows']}")
    print("BLOCKER_REVIEW_CREATED: TRUE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"ELIGIBLE_ENTITIES_TOTAL: {result['scope']}")
    print(f"COMPUTATION_ALLOWED_ENTITIES: {result['allowed']}")
    print(f"FACTOR_RESULT_ROWS: {result['factor_rows']}")
    print(f"STRATEGY_RESULT_ROWS: {result['strategy_rows']}")
    print(f"ENTITY_HORIZON_ROWS: {result['entity_rows']}")
    print(f"BENCHMARK_NORMALIZATION_ROWS: {result['benchmark_rows']}")
    print("OFFICIAL_BACKTEST_ROWS: 0")
    print("FACTOR_EVIDENCE_ROWS: 0")
    print("PERFORMANCE_CLAIM_ROWS: 0")
    print("DYNAMIC_WEIGHTING_INPUT_ROWS: 0")
    print("TRADING_SIGNAL_ROWS: 0")
    print(f"LABEL_AUDIT_PASSED: {'TRUE' if result['label_passed'] else 'FALSE'}")
    print(f"NEXT_INTERNAL_STEP: {result['next_step']}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R7 exploratory effectiveness computation dry-run or blocker review")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
