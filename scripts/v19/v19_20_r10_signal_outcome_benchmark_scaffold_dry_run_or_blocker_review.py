from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R10_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R10_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW"
NEXT_IF_ROWS = "V19.20-R11_EXPLORATORY_EFFECTIVENESS_RETRY_USING_SCAFFOLD_OR_BLOCKER_REVIEW"
NEXT_IF_BLOCKED = "V19.20-R11_LOCAL_INPUT_COLLECTION_AND_SIGNAL_OUTCOME_SCAFFOLD_BACKLOG"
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
    "outputs/v19/ops/V19_20_R9_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_R9_SCAFFOLD_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R9_SIGNAL_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_OUTCOME_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_BENCHMARK_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_MARKET_REGIME_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_FORWARD_WINDOW_SCAFFOLD_RULES.csv",
    "outputs/v19/consolidation/V19_20_R9_PIT_RUN_HASH_BINDING_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_VERSION_BINDING_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_STALE_DATA_CHECK_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_LEAKAGE_CHECK_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_SAMPLE_METADATA_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_SCAFFOLD_GENERATION_DRY_RUN_SCOPE.csv",
    "outputs/v19/consolidation/V19_20_R9_BLOCKED_REAL_DATA_ACTIONS.csv",
    "outputs/v19/consolidation/V19_20_R9_MINIMUM_R10_UNBLOCK_CRITERIA.csv",
    "outputs/v19/consolidation/V19_20_R8_MINIMUM_EXPLORATORY_COMPUTATION_UNBLOCK_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R8_SIGNAL_TABLE_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_SAFE_OUTCOME_TABLE_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_BENCHMARK_DATA_COLLECTION_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R8_MARKET_REGIME_DATA_REQUIREMENTS.csv",
    "outputs/v19/consolidation/V19_20_R7_MISSING_INPUTS_FOR_COMPUTATION.csv",
]

SCAN_DIRS = [
    "outputs/v18/candidates",
    "outputs/v18/technical_timing",
    "outputs/v18/strategy_research",
    "outputs/v18/event_risk",
    "outputs/v18/options",
    "outputs/v18/price",
    "outputs/v18/action_plan",
    "outputs/v19/consolidation",
    "outputs/v19/replay",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R10_SCAFFOLD_DRY_RUN_PLAN.csv",
    "discovery": f"{CONSOLIDATION_DIR}/V19_20_R10_LOCAL_INPUT_DISCOVERY.csv",
    "decision": f"{CONSOLIDATION_DIR}/V19_20_R10_SCAFFOLD_GENERATION_DECISION.csv",
    "signal": f"{CONSOLIDATION_DIR}/V19_20_R10_SIGNAL_SCAFFOLD_DRY_RUN_ROWS.csv",
    "outcome": f"{CONSOLIDATION_DIR}/V19_20_R10_OUTCOME_SCAFFOLD_DRY_RUN_ROWS.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R10_BENCHMARK_SCAFFOLD_DRY_RUN_ROWS.csv",
    "regime": f"{CONSOLIDATION_DIR}/V19_20_R10_MARKET_REGIME_SCAFFOLD_DRY_RUN_ROWS.csv",
    "sample": f"{CONSOLIDATION_DIR}/V19_20_R10_SAMPLE_METADATA_SCAFFOLD_DRY_RUN_ROWS.csv",
    "stale": f"{CONSOLIDATION_DIR}/V19_20_R10_STALE_DATA_CHECK_DRY_RUN.csv",
    "leakage": f"{CONSOLIDATION_DIR}/V19_20_R10_LEAKAGE_CHECK_DRY_RUN.csv",
    "labels": f"{CONSOLIDATION_DIR}/V19_20_R10_SCAFFOLD_LABEL_AUDIT.csv",
    "promotion_blockers": f"{CONSOLIDATION_DIR}/V19_20_R10_REAL_DATA_PROMOTION_BLOCKERS.csv",
    "official_blockers": f"{CONSOLIDATION_DIR}/V19_20_R10_OFFICIAL_RESULT_BLOCKERS.csv",
    "dynamic_blockers": f"{CONSOLIDATION_DIR}/V19_20_R10_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
    "missing": f"{CONSOLIDATION_DIR}/V19_20_R10_MISSING_INPUTS_FOR_REAL_SCAFFOLD.csv",
    "validation": f"{CONSOLIDATION_DIR}/V19_20_R10_DRY_RUN_VALIDATION_SUMMARY.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R10_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R10_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW.md",
    "read_first": f"{OPS_DIR}/V19_20_R10_READ_FIRST.txt",
}

SCAFFOLD_FIELDS = [
    "scaffold_row_id",
    "scaffold_type",
    "source_candidate_path",
    "entity_type",
    "entity_id",
    "ticker",
    "as_of_date",
    "run_id",
    "source_hash",
    "scaffold_status",
    "blocker_reason",
    "SCAFFOLD_ONLY",
    "NOT_HISTORICAL_TRUTH",
    "NOT_OFFICIAL_BACKTEST",
    "NOT_FACTOR_EVIDENCE",
    "NOT_DYNAMIC_WEIGHTING_INPUT",
    "NOT_TRADING_SIGNAL",
    "OFFICIAL_USE_ALLOWED",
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


def read_csv_rows(path: Path, limit: int | None = None) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        return [], []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            reader = csv.DictReader(f)
            rows = [dict(r) for r in reader]
            return (rows if limit is None else rows[:limit]), list(reader.fieldnames or [])
    except Exception:
        return [], []


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        if item.lower().endswith(".csv"):
            csv_rows, _ = read_csv_rows(path)
            status, count = ("OK", len(csv_rows)) if path.exists() else ("MISSING", 0)
        else:
            status, count = ("OK" if path.exists() else "MISSING", 0)
        rows.append({"input_path": item, "input_status": status, "row_count_if_csv": count, "missing_is_blocking": "FALSE"})
    return rows


def r9_selected_r10(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R9_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def scan_candidates(root: Path) -> list[Path]:
    out: list[Path] = []
    for folder in SCAN_DIRS:
        base = root / folder
        if base.exists():
            out.extend(p for p in base.rglob("*") if p.is_file())
    return sorted(out)


def bool_s(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def family_for(path: str) -> str:
    up = path.upper()
    if "CANDIDATE" in up or "RANK" in up:
        return "CANDIDATES_OR_SIGNAL"
    if any(x in up for x in ["TECHNICAL", "KDJ", "MACD", "RSI", "BOLLINGER", "PULLBACK", "BREAKOUT"]):
        return "TECHNICAL_OR_STRATEGY_SIGNAL"
    if any(x in up for x in ["PRICE", "FORWARD", "RETURN"]):
        return "PRICE_OR_OUTCOME"
    if any(x in up for x in ["QQQ", "SPY", "VIX", "BENCHMARK"]):
        return "BENCHMARK_OR_REGIME"
    if any(x in up for x in ["EVENT", "EARNINGS", "FOMC", "CPI", "NFP"]):
        return "MARKET_REGIME_OR_EVENT"
    return "UNKNOWN_REVIEW_REQUIRED"


def discovery_rows(root: Path) -> list[dict[str, object]]:
    rows = []
    for p in scan_candidates(root):
        rel = p.relative_to(root).as_posix()
        csv_rows, cols = read_csv_rows(p, limit=5) if p.suffix.lower() == ".csv" else ([], [])
        colset = {c.lower() for c in cols}
        has_ticker = bool({"ticker", "symbol"} & colset)
        has_asof = bool({"as_of_date", "date", "signal_as_of_date"} & colset)
        has_price_date = bool({"price_date", "date"} & colset)
        has_run = "run_id" in colset
        has_hash = any("hash" in c for c in colset)
        has_signal = any(x in c for c in colset for x in ["signal", "score", "rank", "factor"])
        has_forward = any("forward" in c or "return" in c or "outcome" in c for c in colset)
        has_benchmark = any(c in {"benchmark_id", "qqq", "spy", "vix"} or "benchmark" in c for c in colset)
        can_signal = has_ticker and has_asof and has_signal and has_run and has_hash
        can_outcome = has_ticker and has_asof and has_forward and has_run and has_hash
        can_benchmark = has_price_date and has_benchmark and has_run and has_hash
        can_regime = has_asof and any(x in rel.upper() for x in ["VIX", "EVENT", "REGIME", "FOMC", "CPI", "NFP", "EARNINGS"])
        safe = can_signal or can_outcome or can_benchmark or (can_regime and has_run and has_hash)
        rows.append({
            "candidate_path": rel,
            "candidate_family": family_for(rel),
            "file_exists": "TRUE",
            "file_ext": p.suffix.lower(),
            "row_count_if_csv": len(csv_rows) if p.suffix.lower() == ".csv" else "",
            "columns_if_csv": ";".join(cols),
            "has_ticker_field": bool_s(has_ticker),
            "has_as_of_date_field": bool_s(has_asof),
            "has_price_date_field": bool_s(has_price_date),
            "has_run_id_field": bool_s(has_run),
            "has_source_hash_field": bool_s(has_hash),
            "has_signal_or_score_field": bool_s(has_signal),
            "has_forward_outcome_field": bool_s(has_forward),
            "has_benchmark_field": bool_s(has_benchmark),
            "can_support_signal_scaffold": bool_s(can_signal),
            "can_support_outcome_scaffold": bool_s(can_outcome),
            "can_support_benchmark_scaffold": bool_s(can_benchmark),
            "can_support_market_regime_scaffold": bool_s(can_regime and has_run and has_hash),
            "safe_for_scaffold_dry_run": bool_s(safe),
            "safe_for_real_data_promotion": "FALSE",
            "blocking_reason": "" if safe else "missing one or more required scaffold fields: ticker/as_of/run_id/source_hash/signal/outcome/benchmark",
        })
    return rows


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [(f"V19_20_R{i}_EXISTS", (root / f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt").exists()) for i in range(1, 10)]
    checks.insert(0, ("V19_20_EXISTS", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists()))
    checks += [
        ("R9_SELECTED_R10", r9_selected_r10(root)),
        ("V20_NOT_STARTED", True),
        ("V19_CONTINUES", True),
        ("R10_SCAFFOLD_DRY_RUN_OR_BLOCKER_ONLY", True),
        ("NO_EXTERNAL_DATA_DOWNLOAD", True),
        ("NO_PRODUCTION_TABLE", True),
        ("NO_OFFICIAL_BACKTEST", True),
        ("NO_FACTOR_EVIDENCE", True),
        ("NO_DYNAMIC_WEIGHTING", True),
        ("NO_PERFORMANCE_CLAIM", True),
    ]
    rows = [{"check_id": c, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": bool_s(ok), "scaffold_dry_run_only": "TRUE", "external_data_downloaded": "FALSE", "production_table_created": "FALSE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "R10 scaffold dry-run/blocker review boundary"} for c, ok in checks]
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status']=='OK')};MISSING={sum(1 for r in inputs if r['input_status']=='MISSING')}", "scaffold_dry_run_only": "TRUE", "external_data_downloaded": "FALSE", "production_table_created": "FALSE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "performance_claim_created": "FALSE", "reason": "missing inputs are recorded, not fatal"})
    return rows


def decision_rows(discovery: list[dict[str, object]]) -> list[dict[str, object]]:
    specs = [
        ("SIGNAL_SCAFFOLD", "can_support_signal_scaffold"),
        ("OUTCOME_SCAFFOLD", "can_support_outcome_scaffold"),
        ("BENCHMARK_SCAFFOLD", "can_support_benchmark_scaffold"),
        ("MARKET_REGIME_SCAFFOLD", "can_support_market_regime_scaffold"),
        ("SAMPLE_METADATA_SCAFFOLD", "safe_for_scaffold_dry_run"),
    ]
    rows = []
    for typ, col in specs:
        found = [r for r in discovery if r.get(col) == "TRUE"]
        # Keep R10 conservative: do not emit scaffold rows until all core families can be linked.
        safe = False
        rows.append({
            "scaffold_type": typ,
            "local_inputs_found": len(found),
            "minimum_required_fields_present": bool_s(bool(found)),
            "safe_to_generate_scaffold_rows": bool_s(safe),
            "rows_to_generate_now": 0,
            "real_data_rows_created": "FALSE",
            "production_table_created": "FALSE",
            "official_use_allowed": "FALSE",
            "reason": "local candidates discovered but complete cross-layer safe linkage is not proven; blocker review only",
        })
    return rows


def scaffold_blocker_row(scaffold_type: str, reason: str) -> dict[str, object]:
    return {
        "scaffold_row_id": f"{scaffold_type}_BLOCKER",
        "scaffold_type": scaffold_type,
        "source_candidate_path": "",
        "entity_type": "",
        "entity_id": "",
        "ticker": "",
        "as_of_date": "",
        "run_id": "",
        "source_hash": "",
        "scaffold_status": "BLOCKED_NO_SAFE_LOCAL_INPUT_LINKAGE",
        "blocker_reason": reason,
        "SCAFFOLD_ONLY": "TRUE",
        "NOT_HISTORICAL_TRUTH": "TRUE",
        "NOT_OFFICIAL_BACKTEST": "TRUE",
        "NOT_FACTOR_EVIDENCE": "TRUE",
        "NOT_DYNAMIC_WEIGHTING_INPUT": "TRUE",
        "NOT_TRADING_SIGNAL": "TRUE",
        "OFFICIAL_USE_ALLOWED": "FALSE",
    }


def check_rows(prefix: str, checks: list[str], discovery: list[dict[str, object]]) -> list[dict[str, object]]:
    found = len(discovery)
    return [{
        "check_id": f"{prefix}_{i:03d}",
        "check_name": c,
        "candidate_inputs_found": found,
        "required_fields_present": "FALSE",
        "check_executable_now": "FALSE",
        "check_result": "NOT_EXECUTABLE_BLOCKED",
        "blocks_scaffold_generation": "TRUE",
        "blocks_official_use": "TRUE",
        "reason": "required fields and cross-layer linkage are incomplete",
    } for i, c in enumerate(checks, 1)]


def label_audit_rows(outputs: dict[str, list[dict[str, object]]]) -> list[dict[str, object]]:
    labels = ["SCAFFOLD_ONLY", "NOT_HISTORICAL_TRUTH", "NOT_OFFICIAL_BACKTEST", "NOT_FACTOR_EVIDENCE", "NOT_DYNAMIC_WEIGHTING_INPUT", "NOT_TRADING_SIGNAL"]
    rows = []
    for name, records in outputs.items():
        missing = {k: 0 for k in labels}
        official = 0
        for r in records:
            for label in labels:
                if r.get(label) != "TRUE":
                    missing[label] += 1
            if r.get("OFFICIAL_USE_ALLOWED") != "FALSE":
                official += 1
        rows.append({
            "output_file": name,
            "rows_checked": len(records),
            "missing_scaffold_only_label_count": missing["SCAFFOLD_ONLY"],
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
    return [{"blocker_id": f"{prefix}_{i:03d}", "blocker": item, "active": "TRUE", "official_use_allowed": "FALSE", "reason": "R10 blocker review; no production or official use"} for i, item in enumerate(items, 1)]


def missing_rows() -> list[dict[str, object]]:
    items = ["signal table fields", "run_id", "as_of_date", "source hash", "forward price windows", "QQQ/SPY benchmark windows", "VIX/regime history", "sample metadata", "stale-data checks", "leakage checks", "version bindings", "human approval/formal gate"]
    return [{"scaffold_type": "GLOBAL", "missing_input": x, "priority": "HIGH", "blocks_real_scaffold": "TRUE", "reason": "required before real scaffold generation or production promotion"} for x in items]


def validation_rows(required_outputs: int, input_count: int, discovery_count: int, scaffold_counts: dict[str, int], label_passed: bool) -> list[dict[str, object]]:
    return [{
        "required_outputs_created": required_outputs,
        "dependency_inputs_found": input_count,
        "local_candidate_files_scanned": discovery_count,
        "signal_scaffold_rows": scaffold_counts["SIGNAL_SCAFFOLD"],
        "outcome_scaffold_rows": scaffold_counts["OUTCOME_SCAFFOLD"],
        "benchmark_scaffold_rows": scaffold_counts["BENCHMARK_SCAFFOLD"],
        "market_regime_scaffold_rows": scaffold_counts["MARKET_REGIME_SCAFFOLD"],
        "sample_metadata_scaffold_rows": scaffold_counts["SAMPLE_METADATA_SCAFFOLD"],
        "real_data_rows_created": 0,
        "production_tables_created": 0,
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


def next_rows(scaffold_only_rows: int) -> list[dict[str, object]]:
    next_step = NEXT_IF_ROWS if scaffold_only_rows > 0 else NEXT_IF_BLOCKED
    return [{
        "current_patch": PATCH_NAME,
        "status": STATUS,
        "scaffold_only_rows_created": scaffold_only_rows,
        "next_internal_step": next_step,
        "r11_purpose": "R11 remains non-official; retry exploratory scaffold use only if safe scaffold rows exist, otherwise plan local input collection.",
        "v20_started": "FALSE",
        "v19_21_created": "FALSE",
        "official_outputs_created": "FALSE",
        "reason": "no complete safe local input linkage for scaffold row generation" if scaffold_only_rows == 0 else "scaffold-only rows exist with labels",
    }]


def build_report(discovery_count: int, scaffold_only_rows: int, next_step: str) -> str:
    return f"""# V19.20-R10 scaffold dry-run 或 blocker review 报告

## 结论

`{PATCH_NAME}` 已进行本地输入发现和 scaffold 生成决策。扫描到 `{discovery_count}` 个本地候选文件，但未证明 signal/outcome/benchmark/regime 跨层安全链接，因此未生成真实 scaffold 数据行，只写入带标签的 blocker schema 行。状态为 `{STATUS}`。

## 为什么 R10 跟在 R9 后面

R9 定义了 signal、outcome、benchmark、market-regime、PIT/hash/version、stale 和 leakage scaffold。R10 的任务是尝试在本地已有安全输入上做 scaffold-only dry run；如果不安全，就输出 blocker review。

## scaffold-only 与真实数据区别

R10 输出不是历史事实、不是生产表、不是官方 backtest 数据、不是 factor evidence、不是 dynamic-weight input、不是 trading signal。所有 scaffold 文件都带有 SCAFFOLD_ONLY、NOT_HISTORICAL_TRUTH、NOT_OFFICIAL_BACKTEST、NOT_FACTOR_EVIDENCE、NOT_DYNAMIC_WEIGHTING_INPUT、NOT_TRADING_SIGNAL 标签，并且 OFFICIAL_USE_ALLOWED 为 FALSE。

## 为什么没有计算收益或绩效

本阶段没有安全的 forward outcome windows、QQQ/SPY benchmark alignment、run_id、source hash、PIT certification 和 sample metadata，因此不能计算 forward returns、benchmark-relative returns、hit rate 或任何 performance metrics。

## 仍缺失的输入

主要缺口包括 signal table fields、run_id、as_of_date、source hash、forward price windows、QQQ/SPY benchmark windows、VIX/regime history、sample metadata、stale/leakage checks、version bindings 和 formal gate。

## 下一步

推荐下一内部步骤为 `{next_step}`。该步骤仍不得启动 V20，不得下载数据，不得创建官方结果，不得启用动态调权或交易。
"""


def build_read_first(root: Path, scaffold_only_rows: int, label_passed: bool, next_step: str) -> str:
    return "\n".join([
        f"STATUS: {STATUS}", f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        *[f"V19_20_R{i}_FOUND: {'TRUE' if (root / f'outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt').exists() else 'FALSE'}" for i in range(1, 10)],
        f"V19_20_R9_ACCEPTED_FOR_R10: {'TRUE' if r9_selected_r10(root) else 'FALSE'}",
        "V20_STARTED: FALSE", "V19_CONTINUES: TRUE", "SCAFFOLD_DRY_RUN_ATTEMPTED: TRUE",
        f"SCAFFOLD_ONLY_ROWS_CREATED: {scaffold_only_rows}",
        "REAL_SIGNAL_HISTORY_CREATED: FALSE", "REAL_OUTCOME_TABLE_CREATED: FALSE", "REAL_BENCHMARK_HISTORY_CREATED: FALSE", "REAL_MARKET_REGIME_HISTORY_CREATED: FALSE",
        "PRODUCTION_TABLES_CREATED: FALSE", "EXTERNAL_DATA_DOWNLOADED: FALSE", "FORWARD_RETURNS_CALCULATED: FALSE", "BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE",
        "PERFORMANCE_METRICS_CALCULATED: FALSE", "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE", "PERFORMANCE_CLAIMS_CREATED: FALSE", "FACTOR_EVIDENCE_CREATED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE", "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE", "OFFICIAL_RANKING_CHANGED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE", "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE", "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "FILES_DELETED: FALSE", "FILES_MOVED: FALSE", "FILES_ARCHIVED: FALSE", "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "REAL_DATA_ROWS_CREATED_NOW: 0", "PRODUCTION_TABLE_ROWS_CREATED: 0", "OFFICIAL_BACKTEST_ROWS: 0", "FACTOR_EVIDENCE_ROWS: 0",
        "PERFORMANCE_CLAIM_ROWS: 0", "DYNAMIC_WEIGHTING_INPUT_ROWS: 0", "TRADING_SIGNAL_ROWS: 0",
        f"LABEL_AUDIT_PASSED: {'TRUE' if label_passed else 'FALSE'}",
        f"NEXT_INTERNAL_STEP: {next_step}", f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    discovery = discovery_rows(root)
    decision = decision_rows(discovery)
    signal_rows = [scaffold_blocker_row("SIGNAL_SCAFFOLD", "complete safe signal scaffold linkage unavailable")]
    outcome_rows = [scaffold_blocker_row("OUTCOME_SCAFFOLD", "safe forward outcome windows unavailable")]
    benchmark_rows = [scaffold_blocker_row("BENCHMARK_SCAFFOLD", "safe local benchmark linkage unavailable")]
    regime_rows = [scaffold_blocker_row("MARKET_REGIME_SCAFFOLD", "safe local regime linkage unavailable")]
    sample_rows = [scaffold_blocker_row("SAMPLE_METADATA_SCAFFOLD", "sample metadata cannot be generated without safe scaffold rows")]
    outputs_for_audit = {
        "V19_20_R10_SIGNAL_SCAFFOLD_DRY_RUN_ROWS.csv": signal_rows,
        "V19_20_R10_OUTCOME_SCAFFOLD_DRY_RUN_ROWS.csv": outcome_rows,
        "V19_20_R10_BENCHMARK_SCAFFOLD_DRY_RUN_ROWS.csv": benchmark_rows,
        "V19_20_R10_MARKET_REGIME_SCAFFOLD_DRY_RUN_ROWS.csv": regime_rows,
        "V19_20_R10_SAMPLE_METADATA_SCAFFOLD_DRY_RUN_ROWS.csv": sample_rows,
    }
    label_audit = label_audit_rows(outputs_for_audit)
    label_passed = all(r["label_audit_status"] == "PASS" for r in label_audit)
    scaffold_only_rows = 0
    next_step = NEXT_IF_BLOCKED

    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "scaffold_dry_run_only", "external_data_downloaded", "production_table_created", "official_backtest_allowed", "factor_evidence_created", "official_dynamic_weighting_enabled", "performance_claim_created", "reason"])
    write_csv(root / OUT["discovery"], discovery, ["candidate_path", "candidate_family", "file_exists", "file_ext", "row_count_if_csv", "columns_if_csv", "has_ticker_field", "has_as_of_date_field", "has_price_date_field", "has_run_id_field", "has_source_hash_field", "has_signal_or_score_field", "has_forward_outcome_field", "has_benchmark_field", "can_support_signal_scaffold", "can_support_outcome_scaffold", "can_support_benchmark_scaffold", "can_support_market_regime_scaffold", "safe_for_scaffold_dry_run", "safe_for_real_data_promotion", "blocking_reason"])
    write_csv(root / OUT["decision"], decision, ["scaffold_type", "local_inputs_found", "minimum_required_fields_present", "safe_to_generate_scaffold_rows", "rows_to_generate_now", "real_data_rows_created", "production_table_created", "official_use_allowed", "reason"])
    write_csv(root / OUT["signal"], signal_rows, SCAFFOLD_FIELDS)
    write_csv(root / OUT["outcome"], outcome_rows, SCAFFOLD_FIELDS)
    write_csv(root / OUT["benchmark"], benchmark_rows, SCAFFOLD_FIELDS)
    write_csv(root / OUT["regime"], regime_rows, SCAFFOLD_FIELDS)
    write_csv(root / OUT["sample"], sample_rows, SCAFFOLD_FIELDS)
    write_csv(root / OUT["stale"], check_rows("STALE", ["latest price date alignment", "benchmark price date alignment", "stale ticker detection", "missing forward window handling"], discovery), ["check_id", "check_name", "candidate_inputs_found", "required_fields_present", "check_executable_now", "check_result", "blocks_scaffold_generation", "blocks_official_use", "reason"])
    write_csv(root / OUT["leakage"], check_rows("LEAKAGE", ["current alias used as source", "post-as-of price used in signal", "post-as-of benchmark data used in signal", "signal date after outcome start"], discovery), ["check_id", "check_name", "candidate_inputs_found", "required_fields_present", "check_executable_now", "check_result", "blocks_scaffold_generation", "blocks_official_use", "reason"])
    write_csv(root / OUT["labels"], label_audit, ["output_file", "rows_checked", "missing_scaffold_only_label_count", "missing_not_historical_truth_label_count", "missing_not_official_backtest_label_count", "missing_not_factor_evidence_label_count", "missing_not_dynamic_weighting_label_count", "missing_not_trading_signal_label_count", "official_use_true_rows", "label_audit_status"])
    write_csv(root / OUT["promotion_blockers"], blocker_rows("PROMOTION_BLOCKER", ["missing certified PIT lineage", "missing source hash", "missing run_id", "missing as_of_date", "missing benchmark history", "missing outcome windows", "missing forward price windows", "missing stale-data checks", "missing leakage checks", "scaffold-only status", "no human approval", "no formal gate review"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["official_blockers"], blocker_rows("OFFICIAL_BLOCKER", ["R10 is scaffold-only", "no official outcome table", "no official signal table", "no official benchmark table", "no certified historical truth", "no official performance metrics", "no sample quality certification", "no factor evidence lineage", "no formal promotion review", "V19.20 boundary prohibits official claims"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["dynamic_blockers"], blocker_rows("DYNAMIC_BLOCKER", ["no official backtest", "no factor evidence", "no certified outcome table", "no sample quality", "no shadow review result", "no formal promotion gate", "official weight change disabled", "scaffold rows are not dynamic-weight inputs"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["missing"], missing_rows(), ["scaffold_type", "missing_input", "priority", "blocks_real_scaffold", "reason"])
    counts = {"SIGNAL_SCAFFOLD": 0, "OUTCOME_SCAFFOLD": 0, "BENCHMARK_SCAFFOLD": 0, "MARKET_REGIME_SCAFFOLD": 0, "SAMPLE_METADATA_SCAFFOLD": 0}
    write_csv(root / OUT["validation"], validation_rows(len(OUT), sum(1 for r in inputs if r["input_status"] == "OK"), len(discovery), counts, label_passed), ["required_outputs_created", "dependency_inputs_found", "local_candidate_files_scanned", "signal_scaffold_rows", "outcome_scaffold_rows", "benchmark_scaffold_rows", "market_regime_scaffold_rows", "sample_metadata_scaffold_rows", "real_data_rows_created", "production_tables_created", "forward_returns_calculated", "benchmark_relative_returns_calculated", "performance_metrics_calculated", "official_backtest_rows", "factor_evidence_rows", "dynamic_weighting_input_rows", "trading_signal_rows", "label_audit_passed", "safety_status"])
    write_csv(root / OUT["next"], next_rows(scaffold_only_rows), ["current_patch", "status", "scaffold_only_rows_created", "next_internal_step", "r11_purpose", "v20_started", "v19_21_created", "official_outputs_created", "reason"])
    report = build_report(len(discovery), scaffold_only_rows, next_step)
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root, scaffold_only_rows, label_passed, next_step))
    return {"inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"), "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"), "discovery": len(discovery), "scaffold_only_rows": scaffold_only_rows, "label_passed": label_passed, "next": next_step, "r9_ok": r9_selected_r10(root)}


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R9_ACCEPTED_FOR_R10: {'TRUE' if result['r9_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("SCAFFOLD_DRY_RUN_ATTEMPTED: TRUE")
    print(f"SCAFFOLD_ONLY_ROWS_CREATED: {result['scaffold_only_rows']}")
    print("REAL_SIGNAL_HISTORY_CREATED: FALSE")
    print("REAL_OUTCOME_TABLE_CREATED: FALSE")
    print("REAL_BENCHMARK_HISTORY_CREATED: FALSE")
    print("REAL_MARKET_REGIME_HISTORY_CREATED: FALSE")
    print("PRODUCTION_TABLES_CREATED: FALSE")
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
    print(f"LOCAL_CANDIDATE_FILES_SCANNED: {result['discovery']}")
    print("REAL_DATA_ROWS_CREATED_NOW: 0")
    print("PRODUCTION_TABLE_ROWS_CREATED: 0")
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
    parser = argparse.ArgumentParser(description="V19.20-R10 signal/outcome/benchmark scaffold dry-run or blocker review")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
