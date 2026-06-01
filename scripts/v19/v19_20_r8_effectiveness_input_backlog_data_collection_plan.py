from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R8_EFFECTIVENESS_INPUT_BACKLOG_AND_DATA_COLLECTION_PLAN"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R8_EFFECTIVENESS_INPUT_BACKLOG_AND_DATA_COLLECTION_PLAN"
NEXT_INTERNAL_STEP = "V19.20-R9_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_PLAN"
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
    "outputs/v19/consolidation/V19_20_R7_COMPUTATION_INPUT_RESOLUTION.csv",
    "outputs/v19/consolidation/V19_20_R7_ELIGIBLE_ENTITY_COMPUTATION_SCOPE.csv",
    "outputs/v19/consolidation/V19_20_R7_MISSING_INPUTS_FOR_COMPUTATION.csv",
    "outputs/v19/consolidation/V19_20_R7_OFFICIAL_CLAIM_BLOCKER_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R7_FACTOR_EVIDENCE_BLOCKER_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R7_DYNAMIC_ADJUSTMENT_BLOCKER_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R7_SHADOW_CANDIDATE_OBSERVATION_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R7_SAMPLE_QUALITY_DRY_RUN_SUMMARY.csv",
    "outputs/v19/consolidation/V19_20_R7_DRY_RUN_VALIDATION_SUMMARY.csv",
    "outputs/v19/consolidation/V19_20_R6_REQUIRED_FUTURE_COMPUTATION_INPUTS.csv",
    "outputs/v19/consolidation/V19_20_R6_SAMPLE_QUALITY_AND_COVERAGE_DESIGN.csv",
    "outputs/v19/consolidation/V19_20_R6_LEAKAGE_AND_PIT_SAFETY_RULES.csv",
    "outputs/v19/consolidation/V19_20_R6_DRY_RUN_OUTPUT_SCHEMA_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R5_REQUIRED_INPUT_BACKLOG.csv",
    "outputs/v19/consolidation/V19_20_R5_SAMPLE_SIZE_AND_COVERAGE_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R5_EFFECTIVENESS_AUDIT_GUARDRAILS.csv",
    "outputs/v19/consolidation/V19_20_R2_RUN_MANIFEST_REQUIRED_FIELDS.csv",
    "outputs/v19/consolidation/V19_20_R2_INPUT_OUTPUT_HASH_BINDING_RULES.csv",
    "outputs/v19/consolidation/V19_20_R2_REGISTRY_VERSION_BINDING_RULES.csv",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R8_INPUT_BACKLOG_PLAN.csv",
    "blocker_map": f"{CONSOLIDATION_DIR}/V19_20_R8_R7_BLOCKER_TO_INPUT_REQUIREMENT_MAP.csv",
    "outcome_req": f"{CONSOLIDATION_DIR}/V19_20_R8_SAFE_OUTCOME_TABLE_REQUIREMENTS.csv",
    "price_req": f"{CONSOLIDATION_DIR}/V19_20_R8_FORWARD_PRICE_WINDOW_REQUIREMENTS.csv",
    "benchmark_req": f"{CONSOLIDATION_DIR}/V19_20_R8_BENCHMARK_DATA_COLLECTION_REQUIREMENTS.csv",
    "regime_req": f"{CONSOLIDATION_DIR}/V19_20_R8_MARKET_REGIME_DATA_REQUIREMENTS.csv",
    "signal_req": f"{CONSOLIDATION_DIR}/V19_20_R8_SIGNAL_TABLE_REQUIREMENTS.csv",
    "pit_req": f"{CONSOLIDATION_DIR}/V19_20_R8_PIT_RUN_HASH_VERSION_REQUIREMENTS.csv",
    "sample_req": f"{CONSOLIDATION_DIR}/V19_20_R8_SAMPLE_METADATA_REQUIREMENTS.csv",
    "leakage_req": f"{CONSOLIDATION_DIR}/V19_20_R8_STALE_DATA_AND_LEAKAGE_CHECK_REQUIREMENTS.csv",
    "priority": f"{CONSOLIDATION_DIR}/V19_20_R8_DATA_COLLECTION_PRIORITY_MATRIX.csv",
    "unblock": f"{CONSOLIDATION_DIR}/V19_20_R8_MINIMUM_EXPLORATORY_COMPUTATION_UNBLOCK_PLAN.csv",
    "official_blockers": f"{CONSOLIDATION_DIR}/V19_20_R8_OFFICIAL_RESULT_REMAINING_BLOCKERS.csv",
    "dynamic_blockers": f"{CONSOLIDATION_DIR}/V19_20_R8_DYNAMIC_ADJUSTMENT_REMAINING_BLOCKERS.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R8_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R8_EFFECTIVENESS_INPUT_BACKLOG_AND_DATA_COLLECTION_PLAN_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_EFFECTIVENESS_INPUT_BACKLOG_AND_DATA_COLLECTION_PLAN.md",
    "read_first": f"{OPS_DIR}/V19_20_R8_READ_FIRST.txt",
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


def r7_selected_r8(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R7_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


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
        ("R7_SELECTED_R8", r7_selected_r8(root)),
        ("V20_NOT_STARTED", True),
        ("V19_CONTINUES", True),
        ("R8_PLANNING_ONLY", True),
        ("NO_EXTERNAL_DATA_DOWNLOAD", True),
        ("NO_OFFICIAL_BACKTEST", True),
        ("NO_FACTOR_EVIDENCE", True),
        ("NO_DYNAMIC_WEIGHTING", True),
        ("NO_PERFORMANCE_CLAIM", True),
    ]
    rows = [{"check_id": c, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": "TRUE" if ok else "FALSE", "planning_only": "TRUE", "external_data_downloaded": "FALSE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "R8 is input-backlog/data-collection planning only"} for c, ok in checks]
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status']=='OK')};MISSING={sum(1 for r in inputs if r['input_status']=='MISSING')}", "planning_only": "TRUE", "external_data_downloaded": "FALSE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "missing inputs are recorded, not fatal"})
    return rows


def blocker_map_rows() -> list[dict[str, object]]:
    items = [
        ("missing safe outcome inputs", "safe outcome table", "FACTOR_AND_STRATEGY", "P0"),
        ("missing signal table fields", "clean signal table", "FACTOR_AND_STRATEGY", "P0"),
        ("missing as_of_date", "as_of_date", "ALL", "P0"),
        ("missing ticker", "ticker", "ALL", "P0"),
        ("missing forward outcome fields", "forward outcome fields", "ALL", "P0"),
        ("missing future price windows", "future price windows", "OUTCOME", "P0"),
        ("missing QQQ benchmark", "QQQ benchmark history", "BENCHMARK", "P0"),
        ("missing SPY benchmark", "SPY benchmark history", "BENCHMARK", "P0"),
        ("missing VIX/regime fields", "VIX/regime fields", "MARKET_REGIME", "P1"),
        ("missing run_id", "run_id", "ALL", "P0"),
        ("missing source hash", "source artifact hash", "ALL", "P0"),
        ("missing formula version binding", "formula_version", "SCORE_OR_RANKING", "P1"),
        ("missing weight version binding", "weight_version", "SCORE_OR_RANKING", "P1"),
        ("missing factor registry version binding", "factor_registry_version", "FACTOR", "P1"),
        ("missing strategy registry version binding", "strategy_registry_version", "STRATEGY", "P1"),
        ("missing sample metadata", "sample metadata", "ALL", "P1"),
        ("missing stale-data flags", "stale data flags", "ALL", "P0"),
        ("missing leakage check fields", "leakage check fields", "ALL", "P0"),
    ]
    return [{"blocker_id": f"R8_BLOCKER_MAP_{i:03d}", "blocker_description": desc, "required_input": req, "required_for_entity_type": entity, "needed_for_exploratory": "TRUE", "needed_for_official_backtest": "TRUE", "needed_for_factor_evidence": "TRUE", "needed_for_dynamic_adjustment": "TRUE", "current_status": "MISSING_OR_PARTIAL", "priority": pri, "suggested_future_stage": NEXT_INTERNAL_STEP, "reason": "R7 blocker mapped to future input requirement"} for i, (desc, req, entity, pri) in enumerate(items, 1)]


def field_requirement_rows(fields: list[str], table: str) -> list[dict[str, object]]:
    return [{"field_name": f, "required_for": table, "required_for_exploratory": "TRUE", "required_for_official_future": "TRUE", "created_in_r8": "FALSE", "blocker_reason": "R8 defines requirements only"} for f in fields]


def outcome_rows() -> list[dict[str, object]]:
    fields = ["outcome_row_id", "ticker", "signal_as_of_date", "signal_run_id", "signal_artifact_id", "signal_artifact_hash", "outcome_calc_run_id", "outcome_calc_date", "forward_horizon", "forward_start_date", "forward_end_date", "entry_reference_price", "exit_reference_price", "forward_return", "max_drawdown_in_window", "max_runup_in_window", "benchmark_id", "benchmark_forward_return", "relative_forward_return", "price_source_artifact_id", "price_source_hash", "benchmark_source_artifact_id", "benchmark_source_hash", "as_of_validated", "pit_validated", "current_snapshot_used", "leakage_check_status", "data_quality_bucket", "sample_quality_bucket", "exploratory_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "blocker_reason"]
    rows = field_requirement_rows(fields, "SAFE_OUTCOME_TABLE")
    for r in rows:
        if r["field_name"] in {"official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed"}:
            r["required_default_now"] = "FALSE"
        else:
            r["required_default_now"] = "EMPTY_REQUIREMENT_ONLY"
    return rows


def price_window_rows() -> list[dict[str, object]]:
    return [{"horizon": h, "required_price_fields": "ticker;date;open;high;low;close;adjusted_close;volume;source_hash", "required_calendar_alignment": "trading-day calendar aligned to signal_as_of_date", "required_trading_day_handling": "skip holidays;record actual forward_start/end dates", "missing_price_policy": "block row and record missing reason", "stale_price_policy": "flag stale and block official use", "delisted_or_missing_ticker_policy": "retain row as blocked, do not infer price", "current_snapshot_block_rule": "current price snapshot cannot backfill historical window", "official_use_allowed_now": "FALSE", "reason": "future requirement only; R8 creates no price windows"} for h in ["1D", "5D", "10D", "20D", "60D"]]


def benchmark_rows() -> list[dict[str, object]]:
    specs = [("QQQ", "primary growth/tech benchmark"), ("SPY", "broad market benchmark"), ("IWM", "optional small-cap benchmark"), ("SOXX", "optional semiconductor benchmark"), ("VTI", "optional total-market benchmark")]
    return [{"benchmark_id": bid, "purpose": purpose, "required_history_fields": "date;open;high;low;close;adjusted_close;volume;source_hash", "required_as_of_alignment": "benchmark window must align to outcome window", "required_source_hash": "TRUE", "required_run_id": "TRUE", "required_forward_window_alignment": "TRUE", "usable_for_exploratory_future": "TRUE", "usable_for_official_backtest_now": "FALSE", "usable_for_dynamic_adjustment_now": "FALSE", "collection_allowed_now": "DESIGN_ONLY", "download_allowed_now": "FALSE", "reason": "R8 does not download external data"} for bid, purpose in specs]


def regime_rows() -> list[dict[str, object]]:
    specs = ["VIX", "RISK_ON_OFF", "QQQ_TREND_REGIME", "SPY_TREND_REGIME", "CPI_EVENT_WINDOW", "FOMC_EVENT_WINDOW", "NFP_EVENT_WINDOW", "EARNINGS_SEASON", "QUARTER_END_REBALANCE_WINDOW"]
    return [{"regime_id": r, "purpose": "stratify exploratory outcomes by market/event context", "required_source": "PIT-certified market/event calendar or index history", "required_fields": "as_of_date;regime_value;source_artifact_id;source_hash;run_id", "required_as_of_alignment": "regime must be known at or before signal_as_of_date", "required_event_calendar": "TRUE" if "EVENT" in r or "EARNINGS" in r or "FOMC" in r or "CPI" in r or "NFP" in r else "FALSE", "usable_for_exploratory_future": "TRUE", "usable_for_official_backtest_now": "FALSE", "usable_for_dynamic_adjustment_now": "FALSE", "collection_allowed_now": "DESIGN_ONLY", "download_allowed_now": "FALSE", "blocker_reason": "missing certified regime/event history"} for r in specs]


def signal_rows() -> list[dict[str, object]]:
    fields = ["signal_row_id", "entity_type", "entity_id", "entity_name", "factor_family", "strategy_family", "ticker", "as_of_date", "run_id", "source_artifact_id", "source_artifact_hash", "signal_value", "signal_bucket", "score_value", "score_bucket", "rank_value", "factor_registry_version", "strategy_registry_version", "formula_version", "weight_version", "source_policy_version", "eligibility_rule_version", "current_snapshot_used", "historical_truth_certification_status", "point_in_time_certification_status", "stale_data_flag", "leakage_check_status", "valid_for_exploratory", "valid_for_official_backtest", "valid_for_factor_evidence", "valid_for_dynamic_adjustment", "blocker_reason"]
    rows = field_requirement_rows(fields, "SIGNAL_TABLE")
    for r in rows:
        if r["field_name"] in {"valid_for_official_backtest", "valid_for_factor_evidence", "valid_for_dynamic_adjustment"}:
            r["required_default_now"] = "FALSE"
        else:
            r["required_default_now"] = "EMPTY_REQUIREMENT_ONLY"
    return rows


def pit_rows() -> list[dict[str, object]]:
    reqs = ["as_of_date", "run_id", "source_artifact_path", "source_artifact_hash", "input_hash", "output_hash", "factor_registry_version", "strategy_registry_version", "formula_version", "weight_version", "source_policy_version", "eligibility_rule_version", "risk_policy_version", "market_regime_version", "data_trustworthiness_policy_version", "no_current_snapshot_leakage", "no_post_as_of_usage", "historical_truth_certification_status"]
    return [{"requirement_id": f"PIT_REQ_{i:03d}", "requirement_name": r, "needed_for_exploratory": "TRUE", "needed_for_official_backtest": "TRUE", "needed_for_factor_evidence": "TRUE", "needed_for_dynamic_adjustment": "TRUE", "current_gap": "MISSING_OR_PARTIAL", "minimum_future_status": "PRESENT_FOR_EXPLORATORY_CERTIFIED_FOR_OFFICIAL"} for i, r in enumerate(reqs, 1)]


def sample_rows() -> list[dict[str, object]]:
    fields = ["sample_id", "entity_id", "horizon", "sample_count", "unique_ticker_count", "distinct_as_of_date_count", "benchmark_coverage_ratio", "outcome_coverage_ratio", "market_regime_coverage_ratio", "missing_data_rate", "stale_data_rate", "current_snapshot_leakage_count", "single_ticker_concentration", "single_period_concentration", "sample_quality_bucket", "overfitting_warning_flag", "valid_for_exploratory", "valid_for_official_backtest", "valid_for_shadow_review", "blocker_reason"]
    rows = field_requirement_rows(fields, "SAMPLE_METADATA")
    for r in rows:
        if r["field_name"] == "valid_for_official_backtest":
            r["required_default_now"] = "FALSE"
        else:
            r["required_default_now"] = "EMPTY_REQUIREMENT_ONLY"
    return rows


def leakage_rows() -> list[dict[str, object]]:
    checks = ["latest price date alignment", "stale ticker detection", "missing ticker handling", "delisted ticker handling", "mixed-date ranking detection", "current alias used as source detection", "post-as-of price leakage detection", "post-as-of benchmark leakage detection", "post-as-of event/regime leakage detection", "current snapshot field in historical row detection", "future outcome window starts after signal date", "benchmark window aligns with outcome window"]
    return [{"check_id": f"LEAKAGE_CHECK_{i:03d}", "check_name": c, "required_inputs": "signal table;outcome table;benchmark/regime table;run manifest;source hashes", "blocks_exploratory_if_failed": "TRUE", "blocks_official_if_failed": "TRUE", "blocks_dynamic_adjustment_if_failed": "TRUE", "current_status": "NOT_IMPLEMENTED_IN_R8", "future_stage_to_implement": NEXT_INTERNAL_STEP} for i, c in enumerate(checks, 1)]


def priority_rows() -> list[dict[str, object]]:
    items = [
        ("P0", "safe signal table base fields", "minimum entity signal rows"),
        ("P0", "as_of_date/ticker/run_id/source hash", "PIT and traceability"),
        ("P0", "forward outcome table schema", "outcome linkage"),
        ("P0", "QQQ/SPY benchmark requirements", "relative normalization"),
        ("P0", "leakage/stale checks", "safety gate"),
        ("P1", "VIX and market regime requirements", "regime stratification"),
        ("P1", "sample metadata", "quality gates"),
        ("P1", "formula/weight/factor/strategy version binding", "reproducibility"),
        ("P2", "event calendar", "event windows"),
        ("P2", "earnings season", "earnings context"),
        ("P2", "macro windows", "CPI/FOMC/NFP context"),
        ("P2", "broader benchmarks IWM/SOXX/VTI", "optional normalization"),
        ("P3", "official promotion requirements", "future official review only"),
        ("P3", "advanced shadow dynamic adjustment metadata", "future shadow review only"),
    ]
    return [{"priority": p, "input_requirement": req, "why_needed": why, "blocks_exploratory": "TRUE" if p == "P0" else "PARTIAL", "blocks_official": "TRUE", "blocks_dynamic_adjustment": "TRUE", "suggested_future_stage": NEXT_INTERNAL_STEP, "collection_or_design_only_now": "DESIGN_ONLY"} for p, req, why in items]


def unblock_rows() -> list[dict[str, object]]:
    steps = [
        "define clean signal table schema", "identify candidate signal source files", "bind ticker/as_of_date/run_id/source_hash",
        "build or identify forward outcome price windows", "build or identify QQQ/SPY benchmark windows", "add stale-data and leakage checks",
        "add sample metadata", "label exploratory-only outputs", "rerun blocker review", "attempt R7-style computation only if inputs pass",
    ]
    return [{"step_order": i, "unblock_step": step, "purpose": "minimum path to safe exploratory computation", "execution_allowed_now": "FALSE", "requires_future_approval": "TRUE", "blocks_if_missing": "TRUE", "reason": "R8 is design-only"} for i, step in enumerate(steps, 1)]


def official_blocker_rows() -> list[dict[str, object]]:
    blockers = ["no certified PIT signal table", "no certified outcome table", "no official benchmark history", "no sample thresholds met", "no factor evidence lineage", "no score component history", "no source quality history", "no eligibility/exclusion lineage", "current snapshot leakage risk unresolved", "no formal promotion review", "V19.20-R8 boundary prohibits official claims"]
    return [{"blocker_id": f"OFFICIAL_BLOCKER_{i:03d}", "blocker": b, "blocks_official_backtest": "TRUE", "blocks_performance_claim": "TRUE", "blocks_factor_evidence": "TRUE", "active_in_r8": "TRUE"} for i, b in enumerate(blockers, 1)]


def dynamic_blocker_rows() -> list[dict[str, object]]:
    blockers = ["no official backtest", "no official factor evidence", "no certified outcome linkage", "no sample metadata", "no benchmark normalization", "no PIT certification", "no shadow review results", "no promotion criteria applied", "official weight changes disabled", "no formal gate approval"]
    return [{"blocker_id": f"DYNAMIC_BLOCKER_{i:03d}", "blocker": b, "blocks_dynamic_adjustment": "TRUE", "official_dynamic_ready": "FALSE", "active_in_r8": "TRUE"} for i, b in enumerate(blockers, 1)]


def next_rows() -> list[dict[str, object]]:
    return [{"current_patch": PATCH_NAME, "status": STATUS, "next_internal_step": NEXT_INTERNAL_STEP, "r9_purpose": "Design the future signal/outcome/benchmark scaffold needed to unblock exploratory computation, without downloading data, creating official results, or enabling dynamic weighting.", "v20_started": "FALSE", "v19_21_created": "FALSE", "external_data_downloaded": "FALSE", "outcome_table_created": "FALSE", "official_outputs_created": "FALSE", "reason": "R8 backlog is defined; scaffold planning should be next"}]


def build_report() -> str:
    return f"""# V19.20-R8 有效性输入 backlog 与数据收集计划报告

## 结论

`{PATCH_NAME}` 将 R7 的 blocker review 转换为具体输入 backlog 和数据收集/脚手架设计要求。R8 不启动 V20，不创建 V19.21，不下载外部数据，不创建 outcome table，不删除/移动/归档/迁移文件，也不创建官方回测、绩效声明、因子证据、官方动态调权、推荐或交易输出。状态为 `{STATUS}`。

## 为什么 R8 跟在 R7 后面

R7 尝试严格探索性计算，但由于缺少安全 outcome、benchmark、run_id、source hash、PIT certification 和 sample metadata，只能生成 blocker review。R8 的任务是把这些 blocker 拆成可执行前的输入需求。

## 缺失输入

关键缺口包括 clean signal table、ticker、as_of_date、run_id、source hash、forward outcome fields、future price windows、QQQ/SPY benchmark、VIX/regime fields、formula/weight/factor/strategy version binding、sample metadata、stale-data flags 和 leakage check fields。

## 安全 outcome table

未来 outcome table 必须包含 signal_as_of_date、signal_run_id、signal_artifact_hash、forward horizon、entry/exit reference price、forward_return、drawdown/runup、benchmark return、relative return、price/benchmark source hash、PIT/leakage/data-quality/sample-quality 字段。R8 只定义字段，不创建实际 outcome rows。

## benchmark 与 market regime

P0 benchmark 是 QQQ/SPY；VIX、risk_on_off、QQQ/SPY trend regime、CPI/FOMC/NFP/event windows、earnings season 和 quarter-end rebalance 是后续 regime 分层输入。R8 不下载任何外部数据。

## signal table 与 PIT/run/hash/version

未来 signal table 必须绑定 entity、ticker、as_of_date、run_id、source artifact/hash、signal/score/rank、factor/strategy registry version、formula/weight/source/eligibility version、stale flag、leakage status 和 valid-for-* flags。

## stale-data 与 leakage

未来必须实现价格日期对齐、stale ticker、missing/delisted ticker、mixed-date ranking、current alias as source、post-as-of price/benchmark/event leakage、current snapshot field in historical row、outcome window 和 benchmark window 对齐检查。

## 最小 unblock plan

最小路径是先定义 clean signal schema，识别候选信号源，绑定 ticker/as_of/run/hash，建立或识别 forward price windows 和 QQQ/SPY windows，加入 stale/leakage checks 和 sample metadata，再以 exploratory-only 标签重新运行 blocker review，最后才尝试 R7-style computation。

## 官方能力仍阻塞

官方 backtest、performance claim、factor evidence 和 dynamic adjustment 仍被 PIT/outcome/benchmark/sample/lineage/source-quality/eligibility/formal-promotion 阻塞，且 R8 边界本身禁止官方结果。

## 下一步

下一内部步骤应为 `{NEXT_INTERNAL_STEP}`，即设计 signal/outcome/benchmark scaffold。该步骤仍不能下载数据、创建官方结果或启用动态调权。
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
        f"V19_20_R7_ACCEPTED_FOR_R8: {'TRUE' if r7_selected_r8(root) else 'FALSE'}",
        "V20_STARTED: FALSE", "V19_CONTINUES: TRUE", "INPUT_BACKLOG_PLAN_CREATED: TRUE", "DATA_COLLECTION_PLAN_CREATED: TRUE",
        "EXTERNAL_DATA_DOWNLOADED: FALSE", "OUTCOME_TABLE_CREATED: FALSE", "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE", "FACTOR_EVIDENCE_CREATED: FALSE", "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE", "OFFICIAL_RANKING_CHANGED: FALSE", "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE", "BROKER_ORDER_TRADING_ENABLED: FALSE", "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE", "FILES_ARCHIVED: FALSE", "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "OFFICIAL_BACKTEST_ALLOWED_ROWS: 0", "FACTOR_EVIDENCE_ALLOWED_ROWS: 0", "OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0",
        "DOWNLOAD_ALLOWED_ROWS: 0", f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}", f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "planning_only", "external_data_downloaded", "official_backtest_allowed", "factor_evidence_created", "official_dynamic_weighting_enabled", "performance_claim_created", "reason"])
    write_csv(root / OUT["blocker_map"], blocker_map_rows(), ["blocker_id", "blocker_description", "required_input", "required_for_entity_type", "needed_for_exploratory", "needed_for_official_backtest", "needed_for_factor_evidence", "needed_for_dynamic_adjustment", "current_status", "priority", "suggested_future_stage", "reason"])
    write_csv(root / OUT["outcome_req"], outcome_rows(), ["field_name", "required_for", "required_for_exploratory", "required_for_official_future", "created_in_r8", "blocker_reason", "required_default_now"])
    write_csv(root / OUT["price_req"], price_window_rows(), ["horizon", "required_price_fields", "required_calendar_alignment", "required_trading_day_handling", "missing_price_policy", "stale_price_policy", "delisted_or_missing_ticker_policy", "current_snapshot_block_rule", "official_use_allowed_now", "reason"])
    write_csv(root / OUT["benchmark_req"], benchmark_rows(), ["benchmark_id", "purpose", "required_history_fields", "required_as_of_alignment", "required_source_hash", "required_run_id", "required_forward_window_alignment", "usable_for_exploratory_future", "usable_for_official_backtest_now", "usable_for_dynamic_adjustment_now", "collection_allowed_now", "download_allowed_now", "reason"])
    write_csv(root / OUT["regime_req"], regime_rows(), ["regime_id", "purpose", "required_source", "required_fields", "required_as_of_alignment", "required_event_calendar", "usable_for_exploratory_future", "usable_for_official_backtest_now", "usable_for_dynamic_adjustment_now", "collection_allowed_now", "download_allowed_now", "blocker_reason"])
    write_csv(root / OUT["signal_req"], signal_rows(), ["field_name", "required_for", "required_for_exploratory", "required_for_official_future", "created_in_r8", "blocker_reason", "required_default_now"])
    write_csv(root / OUT["pit_req"], pit_rows(), ["requirement_id", "requirement_name", "needed_for_exploratory", "needed_for_official_backtest", "needed_for_factor_evidence", "needed_for_dynamic_adjustment", "current_gap", "minimum_future_status"])
    write_csv(root / OUT["sample_req"], sample_rows(), ["field_name", "required_for", "required_for_exploratory", "required_for_official_future", "created_in_r8", "blocker_reason", "required_default_now"])
    write_csv(root / OUT["leakage_req"], leakage_rows(), ["check_id", "check_name", "required_inputs", "blocks_exploratory_if_failed", "blocks_official_if_failed", "blocks_dynamic_adjustment_if_failed", "current_status", "future_stage_to_implement"])
    write_csv(root / OUT["priority"], priority_rows(), ["priority", "input_requirement", "why_needed", "blocks_exploratory", "blocks_official", "blocks_dynamic_adjustment", "suggested_future_stage", "collection_or_design_only_now"])
    write_csv(root / OUT["unblock"], unblock_rows(), ["step_order", "unblock_step", "purpose", "execution_allowed_now", "requires_future_approval", "blocks_if_missing", "reason"])
    write_csv(root / OUT["official_blockers"], official_blocker_rows(), ["blocker_id", "blocker", "blocks_official_backtest", "blocks_performance_claim", "blocks_factor_evidence", "active_in_r8"])
    write_csv(root / OUT["dynamic_blockers"], dynamic_blocker_rows(), ["blocker_id", "blocker", "blocks_dynamic_adjustment", "official_dynamic_ready", "active_in_r8"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r9_purpose", "v20_started", "v19_21_created", "external_data_downloaded", "outcome_table_created", "official_outputs_created", "reason"])
    report = build_report()
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root))
    return {"inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"), "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"), "outputs": len(OUT), "r7_ok": r7_selected_r8(root)}


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R7_ACCEPTED_FOR_R8: {'TRUE' if result['r7_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("INPUT_BACKLOG_PLAN_CREATED: TRUE")
    print("DATA_COLLECTION_PLAN_CREATED: TRUE")
    print("EXTERNAL_DATA_DOWNLOADED: FALSE")
    print("OUTCOME_TABLE_CREATED: FALSE")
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
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R8 effectiveness input backlog and data collection plan")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
