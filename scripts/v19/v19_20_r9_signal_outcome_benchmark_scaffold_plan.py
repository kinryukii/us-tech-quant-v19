from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R9_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_PLAN"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R9_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_PLAN"
NEXT_INTERNAL_STEP = "V19.20-R10_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW"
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
    "outputs/v19/ops/V19_20_R7_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R8_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_R8_INPUT_BACKLOG_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R8_R7_BLOCKER_TO_INPUT_REQUIREMENT_MAP.csv",
    "outputs/v19/consolidation/V19_20_R8_SAFE_OUTCOME_TABLE_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_FORWARD_PRICE_WINDOW_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_BENCHMARK_DATA_COLLECTION_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_MARKET_REGIME_DATA_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_SIGNAL_TABLE_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_PIT_RUN_HASH_VERSION_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_SAMPLE_METADATA_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_STALE_DATA_AND_LEAKAGE_CHECK_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_DATA_COLLECTION_PRIORITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R8_MINIMUM_EXPLORATORY_COMPUTATION_UNBLOCK_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R8_OFFICIAL_RESULT_REMAINING_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R8_DYNAMIC_ADJUSTMENT_REMAINING_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R6_DRY_RUN_OUTPUT_SCHEMA_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R6_LEAKAGE_AND_PIT_SAFETY_RULES.csv",
    "outputs/v19/consolidation/V19_20_R6_SAMPLE_QUALITY_AND_COVERAGE_DESIGN.csv",
    "outputs/v19/consolidation/V19_20_R7_MISSING_INPUTS_FOR_COMPUTATION.csv",
    "outputs/v19/consolidation/V19_20_R7_DRY_RUN_VALIDATION_SUMMARY.csv",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R9_SCAFFOLD_PLAN.csv",
    "signal": f"{CONSOLIDATION_DIR}/V19_20_R9_SIGNAL_TABLE_SCAFFOLD_SCHEMA.csv",
    "outcome": f"{CONSOLIDATION_DIR}/V19_20_R9_OUTCOME_TABLE_SCAFFOLD_SCHEMA.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R9_BENCHMARK_TABLE_SCAFFOLD_SCHEMA.csv",
    "regime": f"{CONSOLIDATION_DIR}/V19_20_R9_MARKET_REGIME_SCAFFOLD_SCHEMA.csv",
    "forward": f"{CONSOLIDATION_DIR}/V19_20_R9_FORWARD_WINDOW_SCAFFOLD_RULES.csv",
    "pit": f"{CONSOLIDATION_DIR}/V19_20_R9_PIT_RUN_HASH_BINDING_SCAFFOLD.csv",
    "version": f"{CONSOLIDATION_DIR}/V19_20_R9_VERSION_BINDING_SCAFFOLD.csv",
    "stale": f"{CONSOLIDATION_DIR}/V19_20_R9_STALE_DATA_CHECK_SCAFFOLD.csv",
    "leakage": f"{CONSOLIDATION_DIR}/V19_20_R9_LEAKAGE_CHECK_SCAFFOLD.csv",
    "sample": f"{CONSOLIDATION_DIR}/V19_20_R9_SAMPLE_METADATA_SCAFFOLD.csv",
    "scope": f"{CONSOLIDATION_DIR}/V19_20_R9_SCAFFOLD_GENERATION_DRY_RUN_SCOPE.csv",
    "blocked": f"{CONSOLIDATION_DIR}/V19_20_R9_BLOCKED_REAL_DATA_ACTIONS.csv",
    "criteria": f"{CONSOLIDATION_DIR}/V19_20_R9_MINIMUM_R10_UNBLOCK_CRITERIA.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R9_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R9_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_PLAN_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_PLAN.md",
    "read_first": f"{OPS_DIR}/V19_20_R9_READ_FIRST.txt",
}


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


def r8_selected_r9(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R8_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [
        ("V19_20_EXISTS", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists()),
        ("V19_20_R1_EXISTS", (root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt").exists()),
        ("V19_20_R2_EXISTS", (root / "outputs/v19/ops/V19_20_R2_READ_FIRST.txt").exists()),
        ("V19_20_R3_EXISTS", (root / "outputs/v19/ops/V19_20_R3_READ_FIRST.txt").exists()),
        ("V19_20_R4_EXISTS", (root / "outputs/v19/ops/V19_20_R4_READ_FIRST.txt").exists()),
        ("V19_20_R5_EXISTS", (root / "outputs/v19/ops/V19_20_R5_READ_FIRST.txt").exists()),
        ("V19_20_R6_EXISTS", (root / "outputs/v19/ops/V19_20_R6_READ_FIRST.txt").exists()),
        ("V19_20_R7_EXISTS", (root / "outputs/v19/ops/V19_20_R7_READ_FIRST.txt").exists()),
        ("V19_20_R8_EXISTS", (root / "outputs/v19/ops/V19_20_R8_READ_FIRST.txt").exists()),
        ("R8_SELECTED_R9", r8_selected_r9(root)),
        ("V20_NOT_STARTED", True),
        ("V19_CONTINUES", True),
        ("R9_SCAFFOLD_PLANNING_ONLY", True),
        ("NO_EXTERNAL_DATA_DOWNLOAD", True),
        ("NO_REAL_SIGNAL_OUTCOME_BENCHMARK_TABLE", True),
        ("NO_OFFICIAL_BACKTEST", True),
        ("NO_FACTOR_EVIDENCE", True),
        ("NO_DYNAMIC_WEIGHTING", True),
        ("NO_PERFORMANCE_CLAIM", True),
    ]
    rows = [{"check_id": c, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": "TRUE" if ok else "FALSE", "scaffold_planning_only": "TRUE", "external_data_downloaded": "FALSE", "real_data_rows_created_now": 0, "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "R9 defines scaffold schemas only"} for c, ok in checks]
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status']=='OK')};MISSING={sum(1 for r in inputs if r['input_status']=='MISSING')}", "scaffold_planning_only": "TRUE", "external_data_downloaded": "FALSE", "real_data_rows_created_now": 0, "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "missing inputs are recorded, not fatal"})
    return rows


def schema_rows(fields: list[str], table: str, official_false: set[str] | None = None) -> list[dict[str, object]]:
    official_false = official_false or set()
    rows = []
    for f in fields:
        field_type = "BOOLEAN" if f.startswith("valid_for_") or f.endswith("_used") or f.endswith("_validated") or f.endswith("_allowed") else "STRING"
        if "return" in f or "price" in f or "rate" in f or "ratio" in f or "value" in f:
            field_type = "DECIMAL_OR_NULL"
        if f.endswith("_date") or f == "as_of_date" or f == "signal_date":
            field_type = "DATE"
        default = "FALSE" if f in official_false or f.startswith("valid_for_official") or f in {"factor_evidence_allowed", "dynamic_adjustment_allowed"} else "NULL_REQUIREMENT_ONLY"
        rows.append({"field_name": f, "field_type": field_type, "required_for_exploratory": "TRUE", "required_for_official": "TRUE", "source_or_derivation": f"{table}_future_scaffold_source", "default_value": default, "validation_rule": "required before future real row generation; R9 creates schema only", "notes": "schema only; no real data rows created"})
    return rows


def signal_rows() -> list[dict[str, object]]:
    fields = ["signal_row_id", "entity_type", "entity_id", "entity_name", "factor_family", "strategy_family", "ticker", "as_of_date", "signal_date", "run_id", "source_artifact_id", "source_artifact_path", "source_artifact_hash", "input_hash", "signal_value", "signal_bucket", "score_value", "score_bucket", "rank_value", "rank_bucket", "factor_registry_version", "strategy_registry_version", "formula_version", "weight_version", "source_policy_version", "eligibility_rule_version", "risk_policy_version", "market_regime_version", "data_trustworthiness_policy_version", "current_snapshot_used", "historical_truth_certification_status", "point_in_time_certification_status", "stale_data_flag", "leakage_check_status", "valid_for_exploratory", "valid_for_official_backtest", "valid_for_factor_evidence", "valid_for_dynamic_adjustment", "blocker_reason"]
    return schema_rows(fields, "SIGNAL_TABLE", {"valid_for_official_backtest", "valid_for_factor_evidence", "valid_for_dynamic_adjustment"})


def outcome_rows() -> list[dict[str, object]]:
    fields = ["outcome_row_id", "ticker", "signal_as_of_date", "signal_run_id", "signal_artifact_id", "signal_artifact_hash", "outcome_calc_run_id", "outcome_calc_date", "forward_horizon", "forward_start_date", "forward_end_date", "entry_reference_price", "exit_reference_price", "forward_return", "max_drawdown_in_window", "max_runup_in_window", "benchmark_id", "benchmark_forward_return", "relative_forward_return", "price_source_artifact_id", "price_source_hash", "benchmark_source_artifact_id", "benchmark_source_hash", "as_of_validated", "pit_validated", "current_snapshot_used", "leakage_check_status", "data_quality_bucket", "sample_quality_bucket", "exploratory_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "blocker_reason"]
    return schema_rows(fields, "OUTCOME_TABLE", {"official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed"})


def benchmark_rows() -> list[dict[str, object]]:
    fields = ["benchmark_row_id", "benchmark_id", "benchmark_ticker", "as_of_date", "price_date", "close_price", "adjusted_close_price", "return_1d", "return_5d", "return_10d", "return_20d", "source_artifact_id", "source_artifact_hash", "run_id", "current_snapshot_used", "pit_validated", "stale_data_flag", "valid_for_exploratory", "valid_for_official_backtest", "valid_for_dynamic_adjustment", "blocker_reason"]
    rows = []
    for bench in ["QQQ", "SPY", "IWM", "SOXX", "VTI"]:
        for r in schema_rows(fields, "BENCHMARK_TABLE", {"valid_for_official_backtest", "valid_for_dynamic_adjustment"}):
            r["benchmark_scope"] = bench
            rows.append(r)
    return rows


def regime_rows() -> list[dict[str, object]]:
    fields = ["regime_row_id", "regime_id", "as_of_date", "event_date", "regime_value", "regime_bucket", "event_window_flag", "source_artifact_id", "source_artifact_hash", "run_id", "current_snapshot_used", "pit_validated", "valid_for_exploratory", "valid_for_official_backtest", "valid_for_dynamic_adjustment", "blocker_reason"]
    rows = []
    for regime in ["VIX", "RISK_ON_OFF", "QQQ_TREND_REGIME", "SPY_TREND_REGIME", "CPI_EVENT_WINDOW", "FOMC_EVENT_WINDOW", "NFP_EVENT_WINDOW", "EARNINGS_SEASON", "QUARTER_END_REBALANCE_WINDOW"]:
        for r in schema_rows(fields, "MARKET_REGIME_TABLE", {"valid_for_official_backtest", "valid_for_dynamic_adjustment"}):
            r["regime_scope"] = regime
            rows.append(r)
    return rows


def forward_rows() -> list[dict[str, object]]:
    return [{"forward_horizon": h, "forward_start_rule": "first trading session after signal_date", "forward_end_rule": f"{h} trading-window endpoint from start", "trading_day_alignment_rule": "use validated trading calendar; never infer missing sessions", "missing_price_policy": "block row and record blocker_reason", "stale_price_policy": "flag stale and block official use", "delisted_ticker_policy": "retain blocked row; do not synthesize exit price", "benchmark_alignment_rule": "benchmark window must share start/end dates", "leakage_prevention_rule": "signal formation cannot use forward window fields", "exploratory_allowed_future": "TRUE", "official_use_allowed_now": "FALSE", "reason": "forward window scaffold only; no returns calculated"} for h in ["1D", "5D", "10D", "20D", "60D"]]


def pit_rows() -> list[dict[str, object]]:
    reqs = ["as_of_date", "signal_date", "run_id", "source_artifact_path", "source_artifact_hash", "input_hash", "output_hash", "price_source_hash", "benchmark_source_hash", "signal_artifact_hash", "no_current_snapshot_leakage", "no_post_as_of_usage", "historical_truth_certification_status", "point_in_time_certification_status"]
    return [{"binding_requirement": r, "required_for_signal": "TRUE", "required_for_outcome": "TRUE", "required_for_benchmark": "TRUE", "required_for_regime": "TRUE", "blocks_exploratory_if_missing": "TRUE", "blocks_official_if_missing": "TRUE", "blocks_dynamic_if_missing": "TRUE", "validation_rule": "must be present or explicitly blocked before future real row generation"} for r in reqs]


def version_rows() -> list[dict[str, object]]:
    fields = ["factor_registry_version", "strategy_registry_version", "formula_version", "weight_version", "source_policy_version", "eligibility_rule_version", "risk_policy_version", "market_regime_version", "data_trustworthiness_policy_version"]
    return [{"version_field": f, "required_for_factor_signal": "TRUE" if "factor" in f or f in {"formula_version", "weight_version", "source_policy_version", "eligibility_rule_version", "data_trustworthiness_policy_version"} else "FALSE", "required_for_strategy_signal": "TRUE" if "strategy" in f or f in {"source_policy_version", "eligibility_rule_version"} else "FALSE", "required_for_ranking_score_signal": "TRUE" if f in {"formula_version", "weight_version", "factor_registry_version"} else "FALSE", "required_for_risk_signal": "TRUE" if "risk" in f or f == "source_policy_version" else "FALSE", "required_for_market_regime": "TRUE" if "market_regime" in f or f == "source_policy_version" else "FALSE", "blocks_exploratory_if_missing": "TRUE", "blocks_official_if_missing": "TRUE", "blocks_dynamic_if_missing": "TRUE", "notes": "version binding scaffold only"} for f in fields]


def stale_rows() -> list[dict[str, object]]:
    checks = ["latest price date alignment", "benchmark price date alignment", "stale ticker detection", "missing ticker handling", "delisted ticker handling", "mixed-date ranking detection", "missing forward window handling", "missing benchmark window handling", "stale source artifact handling"]
    return [{"check_id": f"STALE_CHECK_{i:03d}", "check_name": c, "required_inputs": "signal/outcome/benchmark scaffold fields;calendar;source hashes", "warning_threshold": "any uncertainty", "block_threshold": "missing required date/hash/price/ticker", "blocks_exploratory": "TRUE", "blocks_official": "TRUE", "blocks_dynamic_adjustment": "TRUE", "future_implementation_note": "implement in R10 dry-run only if local safe inputs exist"} for i, c in enumerate(checks, 1)]


def leakage_rows() -> list[dict[str, object]]:
    checks = ["current alias used as source", "current snapshot field used for historical signal", "signal date after outcome start", "signal date after benchmark start", "post-as-of price used in signal", "post-as-of benchmark data used in signal", "post-as-of event/regime data used in signal", "formula/weight version after as_of_date", "source artifact modified after as_of_date without timestamp certification", "manual override after as_of_date"]
    return [{"check_id": f"LEAKAGE_CHECK_{i:03d}", "check_name": c, "required_inputs": "as_of_date;signal_date;source timestamps;version effective dates;outcome/benchmark windows", "blocks_exploratory": "TRUE", "blocks_official": "TRUE", "blocks_dynamic_adjustment": "TRUE", "required_resolution_before_computation": "must pass or row remains blocked"} for i, c in enumerate(checks, 1)]


def sample_rows() -> list[dict[str, object]]:
    fields = ["sample_id", "entity_id", "entity_type", "horizon", "sample_count", "unique_ticker_count", "distinct_as_of_date_count", "benchmark_coverage_ratio", "outcome_coverage_ratio", "market_regime_coverage_ratio", "missing_data_rate", "stale_data_rate", "current_snapshot_leakage_count", "single_ticker_concentration", "single_period_concentration", "sample_quality_bucket", "overfitting_warning_flag", "valid_for_exploratory", "valid_for_official_backtest", "valid_for_shadow_review", "blocker_reason"]
    return [{"field_name": f, "field_type": "DECIMAL_OR_INTEGER" if any(x in f for x in ["count", "ratio", "rate", "concentration"]) else "STRING_OR_BOOLEAN", "required_for_exploratory": "TRUE", "required_for_official": "TRUE", "validation_rule": "must be computed from scaffold-only rows in future dry run", "notes": "sample metadata scaffold only; no real sample summary created"} for f in fields]


def scope_rows() -> list[dict[str, object]]:
    specs = [
        ("clean signal scaffold from V18 ranked candidates", "V18_RANKED_CANDIDATES", "SIGNAL_TABLE"),
        ("clean signal scaffold from V18 technical signals", "V18_TECHNICAL_SIGNALS", "SIGNAL_TABLE"),
        ("clean signal scaffold from V18 strategy research outputs", "V18_STRATEGY_RESEARCH", "SIGNAL_TABLE"),
        ("clean risk signal scaffold from V18 event risk", "V18_EVENT_RISK", "SIGNAL_TABLE"),
        ("clean risk signal scaffold from V18 options risk", "V18_OPTIONS_RISK", "SIGNAL_TABLE"),
        ("outcome scaffold from existing price history", "LOCAL_PRICE_HISTORY", "OUTCOME_TABLE"),
        ("benchmark scaffold from existing QQQ/SPY data if already present locally", "LOCAL_BENCHMARK_HISTORY", "BENCHMARK_TABLE"),
        ("market regime scaffold from local existing data if present", "LOCAL_MARKET_REGIME", "MARKET_REGIME_TABLE"),
        ("sample metadata scaffold", "SCAFFOLD_OUTPUTS", "SAMPLE_METADATA"),
        ("stale/leakage check scaffold", "SCAFFOLD_OUTPUTS", "VALIDATION_CHECKS"),
    ]
    return [{"dry_run_area": a, "source_family": s, "target_scaffold": t, "future_dry_run_allowed": "TRUE", "real_data_rows_created_now": "FALSE", "external_download_allowed_now": "FALSE", "official_use_allowed_now": "FALSE", "required_prerequisites": "local safe inputs;hash/run/as_of binding;scaffold-only labels;human review", "blocker_reason": "R9 creates plan only"} for a, s, t in specs]


def blocked_rows() -> list[dict[str, object]]:
    actions = ["download QQQ/SPY/VIX data", "create real benchmark history", "create real outcome rows", "create real signal history", "create real market regime history", "calculate forward returns", "calculate benchmark-relative returns", "calculate hit rate/performance metrics", "promote scaffold to canonical production table", "enable official backtest", "enable factor evidence", "enable dynamic weighting", "enable trading signal"]
    return [{"action_id": f"BLOCKED_REAL_DATA_{i:03d}", "blocked_action": a, "blocked_now": "TRUE", "reason": "R9 is scaffold planning only", "required_future_approval": "future formal gate and local safe input review", "earliest_possible_future_stage": "V19.20-R10_OR_LATER_DRY_RUN_ONLY"} for i, a in enumerate(actions, 1)]


def criteria_rows() -> list[dict[str, object]]:
    items = ["R9 scaffold schemas accepted", "candidate local signal sources identified", "local price history candidate identified", "local QQQ/SPY benchmark source identified or explicitly missing", "no external download required", "dry-run row generation scope frozen", "all generated rows labelled scaffold-only", "official-use flags default false", "hash/source/run/as_of fields available or marked missing", "no current alias used as fact source", "no performance metrics calculated", "no official output generated"]
    return [{"criterion_id": f"R10_UNBLOCK_{i:03d}", "criterion": item, "required_before_r10": "TRUE", "met_in_r9": "FALSE" if i > 1 else "TRUE", "reason": "required before scaffold dry-run generation attempt"} for i, item in enumerate(items, 1)]


def next_rows() -> list[dict[str, object]]:
    return [{"current_patch": PATCH_NAME, "status": STATUS, "next_internal_step": NEXT_INTERNAL_STEP, "r10_purpose": "Attempt to generate scaffold-only rows if local safe inputs exist; otherwise produce blocker review. R10 must not download data, must not create official backtest results, must not create performance claims, and must not enable dynamic weighting.", "v20_started": "FALSE", "v19_21_created": "FALSE", "real_data_rows_created_now": 0, "official_outputs_created": "FALSE", "reason": "scaffold schema plan is complete; R10 can attempt scaffold-only dry run or blocker review"}]


def build_report() -> str:
    return f"""# V19.20-R9 signal/outcome/benchmark scaffold 计划报告

## 结论

`{PATCH_NAME}` 只创建 scaffold schema 与 dry-run 规则，不启动 V20，不创建 V19.21，不下载外部数据，不创建真实 signal/outcome/benchmark/regime 行，不计算 forward returns、benchmark-relative returns 或 performance metrics。状态为 `{STATUS}`。

## 为什么 R9 跟在 R8 后面

R8 已把 R7 blocker 转成输入 backlog。R9 进一步把 backlog 变成三类核心输入层的脚手架：clean signal table、safe outcome table、benchmark/market-regime table，并补齐 PIT/run/hash/version、stale-data、leakage 和 sample metadata scaffolds。

## scaffold 的含义

scaffold 是未来数据行的字段合同、校验规则和 dry-run 范围，不是实际数据。它允许后续阶段判断本地安全输入是否足够生成 scaffold-only rows。

## signal/outcome/benchmark/regime 字段

Signal scaffold 需要 entity/ticker/as_of/run/source hash、signal/score/rank、registry/formula/weight/source/eligibility/risk/regime/trustworthiness version、PIT 与 leakage 状态。Outcome scaffold 需要 signal linkage、forward window、entry/exit reference price、returns/drawdown/runup、benchmark linkage 和 quality flags。Benchmark/regime scaffold 需要 QQQ/SPY/IWM/SOXX/VTI 与 VIX/event/regime 的 as_of、source hash、run_id 和 PIT 字段。

## 安全规则

PIT/run/hash binding、version binding、stale-data checks、leakage checks 和 sample metadata 都是未来计算前置条件。任何缺失都会阻塞探索性计算或官方用途。官方用途在 R9 全部为 FALSE。

## 官方结果仍阻塞

R9 不创建 official backtest、performance claim、factor evidence、dynamic weighting、official recommendation 或 trading signal。真实数据生成、forward return 计算和性能指标计算全部列入 blocked real data actions。

## 下一步

下一内部步骤应为 `{NEXT_INTERNAL_STEP}`。R10 只能在本地安全输入存在时尝试 scaffold-only dry run；否则应输出 blocker review。
"""


def build_read_first(root: Path) -> str:
    return "\n".join([
        f"STATUS: {STATUS}", f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R3_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R3_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R4_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R4_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R5_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R5_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R6_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R6_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R7_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R7_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R8_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R8_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R8_ACCEPTED_FOR_R9: {'TRUE' if r8_selected_r9(root) else 'FALSE'}",
        "V20_STARTED: FALSE", "V19_CONTINUES: TRUE", "SCAFFOLD_PLAN_CREATED: TRUE",
        "REAL_SIGNAL_HISTORY_CREATED: FALSE", "REAL_OUTCOME_TABLE_CREATED: FALSE", "REAL_BENCHMARK_HISTORY_CREATED: FALSE", "REAL_MARKET_REGIME_HISTORY_CREATED: FALSE",
        "EXTERNAL_DATA_DOWNLOADED: FALSE", "FORWARD_RETURNS_CALCULATED: FALSE", "BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE", "PERFORMANCE_METRICS_CALCULATED: FALSE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE", "PERFORMANCE_CLAIMS_CREATED: FALSE", "FACTOR_EVIDENCE_CREATED: FALSE", "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE", "OFFICIAL_RANKING_CHANGED: FALSE", "SIMULATED_BUY_SELL_CREATED: FALSE", "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE", "FILES_DELETED: FALSE", "FILES_MOVED: FALSE", "FILES_ARCHIVED: FALSE", "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "OFFICIAL_BACKTEST_ALLOWED_ROWS: 0", "FACTOR_EVIDENCE_ALLOWED_ROWS: 0", "OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0", "DOWNLOAD_ALLOWED_ROWS: 0", "REAL_DATA_ROWS_CREATED_NOW: 0",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}", f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "scaffold_planning_only", "external_data_downloaded", "real_data_rows_created_now", "official_backtest_allowed", "factor_evidence_created", "official_dynamic_weighting_enabled", "performance_claim_created", "reason"])
    write_csv(root / OUT["signal"], signal_rows(), ["field_name", "field_type", "required_for_exploratory", "required_for_official", "source_or_derivation", "default_value", "validation_rule", "notes"])
    write_csv(root / OUT["outcome"], outcome_rows(), ["field_name", "field_type", "required_for_exploratory", "required_for_official", "source_or_derivation", "default_value", "validation_rule", "notes"])
    write_csv(root / OUT["benchmark"], benchmark_rows(), ["benchmark_scope", "field_name", "field_type", "required_for_exploratory", "required_for_official", "source_or_derivation", "default_value", "validation_rule", "notes"])
    write_csv(root / OUT["regime"], regime_rows(), ["regime_scope", "field_name", "field_type", "required_for_exploratory", "required_for_official", "source_or_derivation", "default_value", "validation_rule", "notes"])
    write_csv(root / OUT["forward"], forward_rows(), ["forward_horizon", "forward_start_rule", "forward_end_rule", "trading_day_alignment_rule", "missing_price_policy", "stale_price_policy", "delisted_ticker_policy", "benchmark_alignment_rule", "leakage_prevention_rule", "exploratory_allowed_future", "official_use_allowed_now", "reason"])
    write_csv(root / OUT["pit"], pit_rows(), ["binding_requirement", "required_for_signal", "required_for_outcome", "required_for_benchmark", "required_for_regime", "blocks_exploratory_if_missing", "blocks_official_if_missing", "blocks_dynamic_if_missing", "validation_rule"])
    write_csv(root / OUT["version"], version_rows(), ["version_field", "required_for_factor_signal", "required_for_strategy_signal", "required_for_ranking_score_signal", "required_for_risk_signal", "required_for_market_regime", "blocks_exploratory_if_missing", "blocks_official_if_missing", "blocks_dynamic_if_missing", "notes"])
    write_csv(root / OUT["stale"], stale_rows(), ["check_id", "check_name", "required_inputs", "warning_threshold", "block_threshold", "blocks_exploratory", "blocks_official", "blocks_dynamic_adjustment", "future_implementation_note"])
    write_csv(root / OUT["leakage"], leakage_rows(), ["check_id", "check_name", "required_inputs", "blocks_exploratory", "blocks_official", "blocks_dynamic_adjustment", "required_resolution_before_computation"])
    write_csv(root / OUT["sample"], sample_rows(), ["field_name", "field_type", "required_for_exploratory", "required_for_official", "validation_rule", "notes"])
    write_csv(root / OUT["scope"], scope_rows(), ["dry_run_area", "source_family", "target_scaffold", "future_dry_run_allowed", "real_data_rows_created_now", "external_download_allowed_now", "official_use_allowed_now", "required_prerequisites", "blocker_reason"])
    write_csv(root / OUT["blocked"], blocked_rows(), ["action_id", "blocked_action", "blocked_now", "reason", "required_future_approval", "earliest_possible_future_stage"])
    write_csv(root / OUT["criteria"], criteria_rows(), ["criterion_id", "criterion", "required_before_r10", "met_in_r9", "reason"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r10_purpose", "v20_started", "v19_21_created", "real_data_rows_created_now", "official_outputs_created", "reason"])
    report = build_report()
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root))
    return {"inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"), "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"), "outputs": len(OUT), "r8_ok": r8_selected_r9(root)}


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R8_ACCEPTED_FOR_R9: {'TRUE' if result['r8_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("SCAFFOLD_PLAN_CREATED: TRUE")
    print("REAL_SIGNAL_HISTORY_CREATED: FALSE")
    print("REAL_OUTCOME_TABLE_CREATED: FALSE")
    print("REAL_BENCHMARK_HISTORY_CREATED: FALSE")
    print("REAL_MARKET_REGIME_HISTORY_CREATED: FALSE")
    print("EXTERNAL_DATA_DOWNLOADED: FALSE")
    print("FORWARD_RETURNS_CALCULATED: FALSE")
    print("BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE")
    print("PERFORMANCE_METRICS_CALCULATED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"OUTPUTS_CREATED: {result['outputs']}")
    print("OFFICIAL_BACKTEST_ALLOWED_ROWS: 0")
    print("FACTOR_EVIDENCE_ALLOWED_ROWS: 0")
    print("OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0")
    print("DOWNLOAD_ALLOWED_ROWS: 0")
    print("REAL_DATA_ROWS_CREATED_NOW: 0")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R9 signal/outcome/benchmark scaffold plan")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
