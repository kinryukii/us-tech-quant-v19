from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R6_EXPLORATORY_FACTOR_STRATEGY_EFFECTIVENESS_DRY_RUN_DESIGN"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R6_EXPLORATORY_FACTOR_STRATEGY_EFFECTIVENESS_DRY_RUN_DESIGN"
NEXT_INTERNAL_STEP = "V19.20-R7_EXPLORATORY_EFFECTIVENESS_COMPUTATION_DRY_RUN_OR_BLOCKER_REVIEW"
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
    "outputs/v19/consolidation/V19_20_FACTOR_STRATEGY_MASTER_REGISTRY.csv",
    "outputs/v19/consolidation/V19_20_R5_FACTOR_INPUT_AVAILABILITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R5_STRATEGY_INPUT_AVAILABILITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R5_OUTCOME_DATA_AVAILABILITY_AUDIT.csv",
    "outputs/v19/consolidation/V19_20_R5_BENCHMARK_MARKET_REGIME_AVAILABILITY_AUDIT.csv",
    "outputs/v19/consolidation/V19_20_R5_POINT_IN_TIME_ELIGIBILITY_AUDIT.csv",
    "outputs/v19/consolidation/V19_20_R5_EXPLORATORY_ANALYSIS_ELIGIBILITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R5_OFFICIAL_BACKTEST_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R5_FACTOR_EVIDENCE_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R5_DYNAMIC_ADJUSTMENT_INPUT_READINESS.csv",
    "outputs/v19/consolidation/V19_20_R5_REQUIRED_INPUT_BACKLOG.csv",
    "outputs/v19/consolidation/V19_20_R5_SAMPLE_SIZE_AND_COVERAGE_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R5_EFFECTIVENESS_AUDIT_GUARDRAILS.csv",
    "outputs/v19/consolidation/V19_20_R3_DYNAMIC_ADJUSTMENT_INPUT_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_R3_BACKTEST_FACTOR_EVIDENCE_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_R2_HISTORICAL_TRUTH_CERTIFICATION_RULES.csv",
]

OUT = {
    "design": f"{CONSOLIDATION_DIR}/V19_20_R6_EXPLORATORY_EFFECTIVENESS_DRY_RUN_DESIGN.csv",
    "scope": f"{CONSOLIDATION_DIR}/V19_20_R6_ELIGIBLE_EXPLORATORY_ENTITY_SCOPE.csv",
    "factor_contract": f"{CONSOLIDATION_DIR}/V19_20_R6_FACTOR_EFFECTIVENESS_DRY_RUN_CONTRACT.csv",
    "strategy_contract": f"{CONSOLIDATION_DIR}/V19_20_R6_STRATEGY_EFFECTIVENESS_DRY_RUN_CONTRACT.csv",
    "metrics": f"{CONSOLIDATION_DIR}/V19_20_R6_OUTCOME_METRIC_DEFINITION_CONTRACT.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R6_BENCHMARK_NORMALIZATION_DESIGN.csv",
    "sample": f"{CONSOLIDATION_DIR}/V19_20_R6_SAMPLE_QUALITY_AND_COVERAGE_DESIGN.csv",
    "pit": f"{CONSOLIDATION_DIR}/V19_20_R6_LEAKAGE_AND_PIT_SAFETY_RULES.csv",
    "labels": f"{CONSOLIDATION_DIR}/V19_20_R6_EXPLORATORY_RESULT_LABELING_RULES.csv",
    "shadow": f"{CONSOLIDATION_DIR}/V19_20_R6_SHADOW_INTERPRETATION_RULES.csv",
    "claims": f"{CONSOLIDATION_DIR}/V19_20_R6_BLOCKED_OFFICIAL_CLAIM_RULES.csv",
    "future_inputs": f"{CONSOLIDATION_DIR}/V19_20_R6_REQUIRED_FUTURE_COMPUTATION_INPUTS.csv",
    "schema": f"{CONSOLIDATION_DIR}/V19_20_R6_DRY_RUN_OUTPUT_SCHEMA_PLAN.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R6_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R6_EXPLORATORY_FACTOR_STRATEGY_EFFECTIVENESS_DRY_RUN_DESIGN_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_EXPLORATORY_FACTOR_STRATEGY_EFFECTIVENESS_DRY_RUN_DESIGN.md",
    "read_first": f"{OPS_DIR}/V19_20_R6_READ_FIRST.txt",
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


def csv_status(path: Path) -> tuple[str, int]:
    if not path.exists():
        return "MISSING", 0
    return "OK", len(read_csv_rows(path))


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        status, count = csv_status(path) if item.lower().endswith(".csv") else ("OK" if path.exists() else "MISSING", 0)
        rows.append({"input_path": item, "input_status": status, "row_count_if_csv": count, "missing_is_blocking": "FALSE", "usage": "r6_design_reference"})
    return rows


def r5_selected_r6(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R5_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def design_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [
        ("V19_20_EXISTS", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists(), "V19.20 exists"),
        ("V19_20_R1_EXISTS", (root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt").exists(), "V19.20-R1 exists"),
        ("V19_20_R2_EXISTS", (root / "outputs/v19/ops/V19_20_R2_READ_FIRST.txt").exists(), "V19.20-R2 exists"),
        ("V19_20_R3_EXISTS", (root / "outputs/v19/ops/V19_20_R3_READ_FIRST.txt").exists(), "V19.20-R3 exists"),
        ("V19_20_R4_EXISTS", (root / "outputs/v19/ops/V19_20_R4_READ_FIRST.txt").exists(), "V19.20-R4 exists"),
        ("V19_20_R5_EXISTS", (root / "outputs/v19/ops/V19_20_R5_READ_FIRST.txt").exists(), "V19.20-R5 exists"),
        ("R5_SELECTED_R6", r5_selected_r6(root), "R5 selected R6 exploratory dry-run design"),
        ("V20_NOT_STARTED", True, "R6 does not start V20"),
        ("V19_CONTINUES", True, "V19 internal checkpoints continue"),
        ("R6_DESIGN_DRY_RUN_CONTRACT_ONLY", True, "R6 creates design contracts only"),
        ("NO_OFFICIAL_BACKTEST", True, "official backtest remains blocked"),
        ("NO_FACTOR_EVIDENCE", True, "factor evidence is not created"),
        ("NO_DYNAMIC_WEIGHTING", True, "official dynamic weighting is disabled"),
        ("NO_PERFORMANCE_CLAIM", True, "performance claims are blocked"),
    ]
    rows = [{"check_id": c, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": "TRUE" if ok else "FALSE", "design_only": "TRUE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": reason} for c, ok, reason in checks]
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status']=='OK')};MISSING={sum(1 for r in inputs if r['input_status']=='MISSING')}", "design_only": "TRUE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "missing inputs are recorded but not fatal"})
    return rows


def scope_rows(root: Path) -> list[dict[str, object]]:
    r5 = read_csv_rows(root / "outputs/v19/consolidation/V19_20_R5_EXPLORATORY_ANALYSIS_ELIGIBILITY_MATRIX.csv")
    factors = {r.get("factor_id", ""): r for r in read_csv_rows(root / "outputs/v19/consolidation/V19_20_R5_FACTOR_INPUT_AVAILABILITY_MATRIX.csv")}
    strategies = {r.get("strategy_id", ""): r for r in read_csv_rows(root / "outputs/v19/consolidation/V19_20_R5_STRATEGY_INPUT_AVAILABILITY_MATRIX.csv")}
    rows = []
    for r in r5:
        typ = r.get("entity_type", "")
        eid = r.get("entity_id", "")
        src = factors.get(eid, {}) if typ == "FACTOR" else strategies.get(eid, {})
        status = r.get("exploratory_status", "BLOCKED")
        if status == "EXPLORATORY_PARTIAL":
            scope = "EXPLORATORY_SCOPE_PARTIAL"
        elif status == "CURRENT_SNAPSHOT_ONLY":
            scope = "CURRENT_SNAPSHOT_ONLY"
        elif status == "MISSING_OUTCOME_DATA":
            scope = "MISSING_OUTCOME_DATA"
        elif "PIT" in status:
            scope = "MISSING_PIT_CERTIFICATION"
        else:
            scope = "EXPLORATORY_SCOPE_BLOCKED"
        rows.append({
            "entity_type": typ,
            "entity_id": eid,
            "entity_family": src.get("factor_family", "STRATEGY" if typ == "STRATEGY" else ""),
            "entity_name": r.get("entity_name", ""),
            "r5_exploratory_status": status,
            "r6_scope_status": scope,
            "candidate_input_files_found": src.get("candidate_input_files_found", src.get("candidate_signal_files_found", "")),
            "outcome_linkage_available": src.get("outcome_linkage_available", src.get("outcome_data_available", "FALSE")),
            "benchmark_linkage_available": src.get("benchmark_linkage_available", src.get("benchmark_data_available", "FALSE")),
            "point_in_time_status": src.get("point_in_time_input_available", src.get("point_in_time_eligible", "FALSE")),
            "current_snapshot_only": src.get("current_snapshot_only", "FALSE"),
            "official_backtest_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "official_dynamic_adjustment_allowed": "FALSE",
            "shadow_interpretation_allowed_future": r.get("shadow_dynamic_adjustment_future_candidate", "FALSE"),
            "reason": r.get("reason", "R6 design only"),
            "minimum_required_before_computation": r.get("minimum_next_inputs", "PIT certification;outcomes;benchmarks;samples;labels"),
        })
    return rows


def factor_contract_rows(root: Path) -> list[dict[str, object]]:
    factors = read_csv_rows(root / "outputs/v19/consolidation/V19_20_R5_FACTOR_INPUT_AVAILABILITY_MATRIX.csv")
    rows = []
    for r in factors:
        rows.append({
            "factor_id": r.get("factor_id", ""),
            "factor_family": r.get("factor_family", ""),
            "factor_name": r.get("factor_name", ""),
            "dry_run_eval_unit": "factor_id;ticker;as_of_date;horizon",
            "required_signal_or_score_field": "factor_score_or_signal_value",
            "required_as_of_date_field": "as_of_date",
            "required_ticker_field": "ticker",
            "required_outcome_fields": "forward_return_1d;forward_return_5d;forward_return_10d;forward_return_20d;max_drawdown",
            "required_benchmark_fields": "qqq_return;spy_return;vix_or_regime_bucket",
            "required_quality_flags": "pit_status;source_hash_present;current_snapshot_leakage_flag;data_quality_bucket",
            "minimum_sample_count_future": 100,
            "minimum_distinct_as_of_dates_future": 20,
            "valid_for_exploratory_only": "TRUE",
            "valid_for_official_backtest": "FALSE",
            "valid_for_factor_evidence": "FALSE",
            "valid_for_dynamic_weighting": "FALSE",
            "blocking_reason": r.get("blocking_reason", "missing certified inputs"),
            "future_computation_allowed_after_inputs": "ONLY_DRY_RUN_EXPLORATORY_AFTER_R7_GATE",
        })
    return rows


def strategy_contract_rows(root: Path) -> list[dict[str, object]]:
    strategies = read_csv_rows(root / "outputs/v19/consolidation/V19_20_R5_STRATEGY_INPUT_AVAILABILITY_MATRIX.csv")
    rows = []
    for r in strategies:
        rows.append({
            "strategy_id": r.get("strategy_id", ""),
            "strategy_name": r.get("strategy_name", ""),
            "entry_signal_required": "TRUE",
            "exit_signal_required": "TRUE",
            "stop_loss_rule_required": "TRUE",
            "position_sizing_required": "TRUE",
            "required_as_of_date_field": "as_of_date",
            "required_ticker_field": "ticker",
            "required_outcome_fields": "forward_return_1d;forward_return_5d;forward_return_10d;forward_return_20d;max_drawdown",
            "required_benchmark_fields": "qqq_return;spy_return",
            "required_market_regime_fields": "vix_regime;risk_on_off;event_window",
            "minimum_sample_count_future": 50,
            "minimum_distinct_as_of_dates_future": 20,
            "valid_for_exploratory_only": "TRUE",
            "valid_for_official_backtest": "FALSE",
            "valid_for_dynamic_weighting": "FALSE",
            "official_trading_allowed": "FALSE",
            "blocking_reason": r.get("blocking_reason", "missing certified strategy inputs"),
            "future_computation_allowed_after_inputs": "ONLY_DRY_RUN_EXPLORATORY_AFTER_R7_GATE",
        })
    return rows


def metric_rows() -> list[dict[str, object]]:
    metrics = [
        ("forward_return_1d", "future close / as_of close - 1", "price_as_of;price_t1", "TRUE", "FALSE"),
        ("forward_return_5d", "5 trading day forward return", "price_as_of;price_t5", "TRUE", "FALSE"),
        ("forward_return_10d", "10 trading day forward return", "price_as_of;price_t10", "TRUE", "FALSE"),
        ("forward_return_20d", "20 trading day forward return", "price_as_of;price_t20", "TRUE", "FALSE"),
        ("relative_return_vs_qqq_5d", "5d return minus QQQ 5d return", "forward_return_5d;qqq_return_5d", "TRUE", "TRUE"),
        ("relative_return_vs_qqq_10d", "10d return minus QQQ 10d return", "forward_return_10d;qqq_return_10d", "TRUE", "TRUE"),
        ("relative_return_vs_qqq_20d", "20d return minus QQQ 20d return", "forward_return_20d;qqq_return_20d", "TRUE", "TRUE"),
        ("relative_return_vs_spy_5d", "5d return minus SPY 5d return", "forward_return_5d;spy_return_5d", "TRUE", "TRUE"),
        ("relative_return_vs_spy_10d", "10d return minus SPY 10d return", "forward_return_10d;spy_return_10d", "TRUE", "TRUE"),
        ("relative_return_vs_spy_20d", "20d return minus SPY 20d return", "forward_return_20d;spy_return_20d", "TRUE", "TRUE"),
        ("max_drawdown_5d", "maximum drawdown inside 5d outcome window", "price_path_5d", "TRUE", "FALSE"),
        ("max_drawdown_10d", "maximum drawdown inside 10d outcome window", "price_path_10d", "TRUE", "FALSE"),
        ("max_drawdown_20d", "maximum drawdown inside 20d outcome window", "price_path_20d", "TRUE", "FALSE"),
        ("hit_rate", "share of positive outcome rows", "outcome_rows", "FALSE", "FALSE"),
        ("avg_return", "mean forward return", "outcome_rows", "FALSE", "FALSE"),
        ("median_return", "median forward return", "outcome_rows", "FALSE", "FALSE"),
        ("win_loss_ratio", "average win divided by average loss", "outcome_rows", "FALSE", "FALSE"),
        ("sample_count", "count of clean rows", "clean_row_flags", "FALSE", "FALSE"),
        ("coverage_ratio", "clean rows divided by candidate rows", "clean_row_flags;candidate_count", "FALSE", "FALSE"),
        ("market_regime_bucket", "bucket assigned from regime fields", "regime_history", "FALSE", "TRUE"),
        ("data_quality_bucket", "bucket assigned from quality flags", "quality_flags", "FALSE", "FALSE"),
    ]
    return [{"metric_id": f"METRIC_{i:03d}", "metric_name": name, "definition": definition, "required_inputs": inputs, "requires_future_price": future, "requires_benchmark": benchmark, "requires_pit_as_of_date": "TRUE", "exploratory_allowed_future": "TRUE", "official_claim_allowed": "FALSE", "reason": "metric is design-only and cannot support official claims in R6"} for i, (name, definition, inputs, future, benchmark) in enumerate(metrics, 1)]


def benchmark_rows() -> list[dict[str, object]]:
    specs = [
        ("QQQ", "normalize growth/tech exposure against Nasdaq proxy"),
        ("SPY", "normalize broad market exposure"),
        ("VIX_REGIME", "bucket volatility regime"),
        ("RISK_ON_OFF", "separate risk-on and risk-off conditions"),
        ("MARKET_REGIME_BUCKET", "compare across market regimes"),
        ("EARNINGS_SEASON", "flag earnings season effects"),
        ("FOMC_CPI_NFP_WINDOW", "flag macro event windows"),
    ]
    return [{"benchmark_or_regime_id": bid, "normalization_purpose": purpose, "required_input_history": "PIT-certified benchmark/regime history", "required_as_of_alignment": "benchmark/regime window must align with entity outcome window", "required_hash_binding": "source_hash;run_id;as_of_date", "usable_for_exploratory_future": "TRUE", "usable_for_official_backtest": "FALSE", "usable_for_dynamic_adjustment": "FALSE", "blocking_reason": "R6 defines normalization only; official usage requires certification and later gate"} for bid, purpose in specs]


def sample_rows() -> list[dict[str, object]]:
    specs = [
        ("minimum total observations", ">=100 factor rows or >=50 strategy rows", "< threshold"),
        ("minimum unique tickers", ">=20", "<10"),
        ("minimum distinct as_of_dates", ">=20", "<10"),
        ("minimum forward horizon coverage", "1d/5d/10d/20d present", "missing any required horizon"),
        ("minimum benchmark coverage", ">=95% benchmark-aligned rows", "<90%"),
        ("minimum market regime diversity", ">=2 regime buckets", "single regime only"),
        ("maximum single-ticker concentration", "<20%", ">30%"),
        ("maximum single-period concentration", "<25%", ">40%"),
        ("missing data thresholds", "<5% key fields missing", ">10%"),
        ("stale price thresholds", "0 stale rows for official promotion", "any stale row warning"),
        ("current snapshot leakage zero tolerance", "0 leakage rows", "any leakage"),
        ("post-as-of leakage zero tolerance", "0 leakage rows", "any leakage"),
    ]
    return [{"quality_rule_id": f"QUALITY_{i:03d}", "quality_rule_name": name, "required_threshold_future": req, "warning_threshold_future": warn, "blocks_official_claim": "TRUE", "blocks_shadow_promotion": "TRUE", "reason": "quality rule is required before any future promotion beyond exploratory labels"} for i, (name, req, warn) in enumerate(specs, 1)]


def rule_rows(prefix: str, rules: list[str], extra: dict[str, str] | None = None) -> list[dict[str, object]]:
    rows = []
    for i, rule in enumerate(rules, 1):
        row = {"rule_id": f"{prefix}_{i:03d}", "rule_text": rule, "mandatory": "TRUE", "reason": "R6 design guardrail"}
        if extra:
            row.update(extra)
        rows.append(row)
    return rows


def pit_rule_rows() -> list[dict[str, object]]:
    return rule_rows("PIT_SAFETY", [
        "no post-as-of price usage in signal formation",
        "no current alias as historical fact source",
        "no current snapshot field for past signal calculation",
        "signal date must precede outcome window",
        "benchmark window must align with outcome window",
        "factor/strategy signal version must be bound",
        "formula/weight version must be bound for ranking/score-derived signals",
        "source hash must be bound",
        "run_id must be present",
        "as_of_date must be present",
        "PIT status must be at least partial for exploratory, certified for official future use",
        "any leakage risk blocks official use",
    ], {"blocks_official_use": "TRUE"})


def label_rows() -> list[dict[str, object]]:
    labels = {
        "EXPLORATORY_ONLY": "any dry-run analytical row",
        "NOT_OFFICIAL_BACKTEST": "any output with outcome metrics",
        "NOT_FACTOR_EVIDENCE": "any factor-level summary",
        "NOT_PERFORMANCE_CLAIM": "any return/hit-rate/drawdown metric",
        "NOT_TRADING_SIGNAL": "any strategy signal summary",
        "SHADOW_ONLY": "any shadow interpretation row",
        "INSUFFICIENT_SAMPLE_WARNING": "sample thresholds not met",
        "PIT_PARTIAL_WARNING": "PIT status is partial",
        "BENCHMARK_MISSING_WARNING": "benchmark normalization missing",
        "MARKET_REGIME_MISSING_WARNING": "regime field missing",
        "CURRENT_SNAPSHOT_BLOCKED": "current snapshot involved",
    }
    return [{"label_id": label, "required_when": when, "meaning": label.replace("_", " ").lower(), "must_appear_in_reports": "TRUE", "blocks_official_promotion": "TRUE", "reason": "labels prevent exploratory results being mistaken for official evidence"} for label, when in labels.items()]


def shadow_rows() -> list[dict[str, object]]:
    allowed = ["identify candidate factors for more data collection", "identify strategy signals needing more samples", "identify possible shadow test candidates", "identify blocked factors", "identify missing data priorities", "compare exploratory directional patterns only when labels are clear"]
    blocked = ["official ranking change", "official weight change", "official dynamic weighting", "official buy/sell recommendation", "trading", "performance claim", "production backtest"]
    rows = [{"interpretation_type": "ALLOWED_SHADOW_INTERPRETATION", "interpretation_rule": x, "allowed": "TRUE", "official_use_allowed": "FALSE", "reason": "shadow-only planning interpretation"} for x in allowed]
    rows += [{"interpretation_type": "BLOCKED_OFFICIAL_INTERPRETATION", "interpretation_rule": x, "allowed": "FALSE", "official_use_allowed": "FALSE", "reason": "official usage is blocked in R6"} for x in blocked]
    return rows


def claim_rows() -> list[dict[str, object]]:
    items = ["PIT not certified", "sample size insufficient", "benchmark missing", "market regime missing", "source hash missing", "run_id missing", "as_of_date missing", "formula/weight version missing", "factor registry version missing", "current snapshot leakage possible", "exploratory label required", "V19.20-R6 boundary prohibits official claims"]
    return [{"claim_blocker_id": f"CLAIM_BLOCKER_{i:03d}", "claim_blocker": item, "official_claim_allowed": "FALSE", "blocks_performance_claim": "TRUE", "blocks_official_backtest": "TRUE", "reason": "official claim blocked"} for i, item in enumerate(items, 1)]


def future_input_rows() -> list[dict[str, object]]:
    items = ["R5-eligible entity scope", "clean ticker/as_of signal table", "forward price windows", "benchmark price windows QQQ/SPY", "VIX or regime data if available", "event calendar if available", "source artifact hashes", "run IDs", "formula/weight/factor/strategy version bindings", "data freshness flags", "stale data flags", "sample quality metadata", "leakage check fields", "exploratory label fields"]
    return [{"input_id": f"FUTURE_INPUT_{i:03d}", "required_future_input": item, "required_before_r7_computation": "TRUE", "available_in_r6": "FALSE", "reason": "R6 designs requirements and does not compute outputs"} for i, item in enumerate(items, 1)]


def schema_rows() -> list[dict[str, object]]:
    schemas = [
        ("factor-level exploratory effectiveness rows", "factor_id;horizon;regime_bucket"),
        ("strategy-level exploratory effectiveness rows", "strategy_id;horizon;regime_bucket"),
        ("entity-horizon outcome rows", "entity_id;ticker;as_of_date;horizon"),
        ("benchmark-normalized outcome rows", "entity_id;benchmark_id;horizon"),
        ("sample-quality summary rows", "entity_id;quality_rule_id"),
        ("blocker rows", "entity_id;blocker_id"),
        ("shadow-candidate rows", "entity_id;shadow_label"),
    ]
    return [{"schema_id": f"DRY_RUN_SCHEMA_{i:03d}", "future_output_name": name, "row_grain": grain, "required_fields": "run_id;as_of_date;source_hash;pit_status;exploratory_labels;quality_flags;blocker_reason", "forbidden_fields": "official_recommendation;official_weight_change;official_backtest_claim;broker_order", "must_include_labels": "EXPLORATORY_ONLY;NOT_OFFICIAL_BACKTEST;NOT_PERFORMANCE_CLAIM", "official_use_allowed": "FALSE", "reason": "future schema is exploratory dry-run only"} for i, (name, grain) in enumerate(schemas, 1)]


def next_rows() -> list[dict[str, object]]:
    return [{"current_patch": PATCH_NAME, "status": STATUS, "next_internal_step": NEXT_INTERNAL_STEP, "r7_purpose": "Attempt a dry-run-only exploratory computation only for R6-eligible rows if safe enough; otherwise produce a blocker review. R7 must not create official backtest results, performance claims, factor evidence, official dynamic weighting, or trading outputs.", "v20_started": "FALSE", "v19_21_created": "FALSE", "future_computation_outputs_created": "FALSE", "official_outputs_created": "FALSE", "reason": "dry-run design is complete; R7 can decide computation dry-run versus blocker review"}]


def build_report(scope_counts: Counter[str]) -> str:
    return f"""# V19.20-R6 探索性因子/策略有效性 dry-run 设计报告

## 结论

`{PATCH_NAME}` 只创建探索性 dry-run 设计合同，不计算未来收益、不生成官方回测、不生成绩效声明、不生成官方因子证据、不启用官方动态调权、不改变权重、不生成推荐或交易输出。当前状态为 `{STATUS}`。

## 为什么 R6 跟在 R5 后面

R5 已经审计输入可用性，并发现只有有限的 exploratory partial 资格，官方 backtest、factor evidence 和 dynamic adjustment ready 行数均为 0。R6 因此只设计未来 dry-run 如何计算、如何标注、如何防泄漏，以及哪些输入仍缺失。

## exploratory dry-run design 的含义

R6 定义 future contract：评估粒度、必需信号字段、outcome metric、benchmark normalization、样本质量、PIT/leakage 规则、报告标签和 shadow-only 解释边界。它不是 backtest，也不是 evidence。

## 实体范围

R6 scope 分类统计：`{dict(scope_counts)}`。included/partial 只表示未来 R7 可以考虑 dry-run；blocked、current snapshot only、missing outcome/benchmark/PIT 的实体不能计算。

## 指标与归一化

未来指标包括 forward_return_1d/5d/10d/20d、相对 QQQ/SPY 收益、max drawdown、hit rate、avg/median return、sample_count、coverage_ratio、market regime bucket 和 data quality bucket。QQQ/SPY/VIX/risk_on_off/event window 只用于探索性归一化设计，官方用途仍为 FALSE。

## 样本质量与 PIT 安全

未来 dry-run 必须满足最小样本、ticker 多样性、as_of_date 覆盖、benchmark 覆盖、regime 多样性，并对 current snapshot leakage 和 post-as-of leakage 采取零容忍。PIT 至少 partial 才能探索，未来官方用途必须 certified。

## 标签要求

任何未来输出必须标注 EXPLORATORY_ONLY、NOT_OFFICIAL_BACKTEST、NOT_FACTOR_EVIDENCE、NOT_PERFORMANCE_CLAIM、NOT_TRADING_SIGNAL 或 SHADOW_ONLY 等标签，防止被误读为官方结果。

## 为什么官方能力仍阻塞

PIT 未认证、样本不足、benchmark/regime/source hash/run_id/as_of_date/version 缺失、current snapshot leakage 风险，以及 R6 边界本身，都阻止官方 claim、官方 backtest、factor evidence、dynamic weighting 和 trading。

## 下一步

下一内部步骤应为 `{NEXT_INTERNAL_STEP}`。R7 只能在安全时尝试 dry-run-only exploratory computation；否则应生成 blocker review。
"""


def build_read_first(root: Path) -> str:
    return "\n".join([
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R3_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R3_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R4_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R4_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R5_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R5_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R5_ACCEPTED_FOR_R6: {'TRUE' if r5_selected_r6(root) else 'FALSE'}",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        "EXPLORATORY_DRY_RUN_DESIGN_CREATED: TRUE",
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
        "FILES_ARCHIVED: FALSE",
        "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "OFFICIAL_BACKTEST_ALLOWED_ROWS: 0",
        "FACTOR_EVIDENCE_ALLOWED_ROWS: 0",
        "OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0",
        "OFFICIAL_CLAIM_ALLOWED_ROWS: 0",
        "FUTURE_COMPUTATION_OUTPUTS_CREATED: FALSE",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}",
        f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    scope = scope_rows(root)
    scope_counts = Counter(r["r6_scope_status"] for r in scope)
    factor_contract = factor_contract_rows(root)
    strategy_contract = strategy_contract_rows(root)
    write_csv(root / OUT["design"], design_rows(root, inputs), ["check_id", "check_status", "observed", "design_only", "official_backtest_allowed", "factor_evidence_created", "official_dynamic_weighting_enabled", "performance_claim_created", "reason"])
    write_csv(root / OUT["scope"], scope, ["entity_type", "entity_id", "entity_family", "entity_name", "r5_exploratory_status", "r6_scope_status", "candidate_input_files_found", "outcome_linkage_available", "benchmark_linkage_available", "point_in_time_status", "current_snapshot_only", "official_backtest_allowed", "factor_evidence_allowed", "official_dynamic_adjustment_allowed", "shadow_interpretation_allowed_future", "reason", "minimum_required_before_computation"])
    write_csv(root / OUT["factor_contract"], factor_contract, ["factor_id", "factor_family", "factor_name", "dry_run_eval_unit", "required_signal_or_score_field", "required_as_of_date_field", "required_ticker_field", "required_outcome_fields", "required_benchmark_fields", "required_quality_flags", "minimum_sample_count_future", "minimum_distinct_as_of_dates_future", "valid_for_exploratory_only", "valid_for_official_backtest", "valid_for_factor_evidence", "valid_for_dynamic_weighting", "blocking_reason", "future_computation_allowed_after_inputs"])
    write_csv(root / OUT["strategy_contract"], strategy_contract, ["strategy_id", "strategy_name", "entry_signal_required", "exit_signal_required", "stop_loss_rule_required", "position_sizing_required", "required_as_of_date_field", "required_ticker_field", "required_outcome_fields", "required_benchmark_fields", "required_market_regime_fields", "minimum_sample_count_future", "minimum_distinct_as_of_dates_future", "valid_for_exploratory_only", "valid_for_official_backtest", "valid_for_dynamic_weighting", "official_trading_allowed", "blocking_reason", "future_computation_allowed_after_inputs"])
    write_csv(root / OUT["metrics"], metric_rows(), ["metric_id", "metric_name", "definition", "required_inputs", "requires_future_price", "requires_benchmark", "requires_pit_as_of_date", "exploratory_allowed_future", "official_claim_allowed", "reason"])
    write_csv(root / OUT["benchmark"], benchmark_rows(), ["benchmark_or_regime_id", "normalization_purpose", "required_input_history", "required_as_of_alignment", "required_hash_binding", "usable_for_exploratory_future", "usable_for_official_backtest", "usable_for_dynamic_adjustment", "blocking_reason"])
    write_csv(root / OUT["sample"], sample_rows(), ["quality_rule_id", "quality_rule_name", "required_threshold_future", "warning_threshold_future", "blocks_official_claim", "blocks_shadow_promotion", "reason"])
    write_csv(root / OUT["pit"], pit_rule_rows(), ["rule_id", "rule_text", "mandatory", "reason", "blocks_official_use"])
    write_csv(root / OUT["labels"], label_rows(), ["label_id", "required_when", "meaning", "must_appear_in_reports", "blocks_official_promotion", "reason"])
    write_csv(root / OUT["shadow"], shadow_rows(), ["interpretation_type", "interpretation_rule", "allowed", "official_use_allowed", "reason"])
    write_csv(root / OUT["claims"], claim_rows(), ["claim_blocker_id", "claim_blocker", "official_claim_allowed", "blocks_performance_claim", "blocks_official_backtest", "reason"])
    write_csv(root / OUT["future_inputs"], future_input_rows(), ["input_id", "required_future_input", "required_before_r7_computation", "available_in_r6", "reason"])
    write_csv(root / OUT["schema"], schema_rows(), ["schema_id", "future_output_name", "row_grain", "required_fields", "forbidden_fields", "must_include_labels", "official_use_allowed", "reason"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r7_purpose", "v20_started", "v19_21_created", "future_computation_outputs_created", "official_outputs_created", "reason"])
    report = build_report(scope_counts)
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root))
    return {"outputs_created": len(OUT), "inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"), "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"), "scope_rows": len(scope), "scope_counts": dict(scope_counts), "factor_contract_rows": len(factor_contract), "strategy_contract_rows": len(strategy_contract), "r5_selected_r6": r5_selected_r6(root)}


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R3_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R3_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R4_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R4_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R5_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R5_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R5_ACCEPTED_FOR_R6: {'TRUE' if result['r5_selected_r6'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("EXPLORATORY_DRY_RUN_DESIGN_CREATED: TRUE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print("FUTURE_COMPUTATION_OUTPUTS_CREATED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"SCOPE_ROWS: {result['scope_rows']}")
    print(f"SCOPE_COUNTS: {result['scope_counts']}")
    print(f"FACTOR_CONTRACT_ROWS: {result['factor_contract_rows']}")
    print(f"STRATEGY_CONTRACT_ROWS: {result['strategy_contract_rows']}")
    print("OFFICIAL_BACKTEST_ALLOWED_ROWS: 0")
    print("FACTOR_EVIDENCE_ALLOWED_ROWS: 0")
    print("OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0")
    print("OFFICIAL_CLAIM_ALLOWED_ROWS: 0")
    print(f"OUTPUTS_CREATED: {result['outputs_created']}")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R6 exploratory factor/strategy effectiveness dry-run design")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
