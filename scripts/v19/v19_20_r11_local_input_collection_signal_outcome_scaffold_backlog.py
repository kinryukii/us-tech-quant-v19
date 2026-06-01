from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R11_LOCAL_INPUT_COLLECTION_AND_SIGNAL_OUTCOME_SCAFFOLD_BACKLOG"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R11_LOCAL_INPUT_COLLECTION_AND_SIGNAL_OUTCOME_SCAFFOLD_BACKLOG"
NEXT_INTERNAL_STEP = "V19.20-R12_LOCAL_INPUT_FIELD_NORMALIZATION_PLAN"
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
    "outputs/v19/ops/V19_20_R10_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_R10_LOCAL_INPUT_DISCOVERY.csv",
    "outputs/v19/consolidation/V19_20_R10_SCAFFOLD_GENERATION_DECISION.csv",
    "outputs/v19/consolidation/V19_20_R10_SIGNAL_SCAFFOLD_DRY_RUN_ROWS.csv",
    "outputs/v19/consolidation/V19_20_R10_OUTCOME_SCAFFOLD_DRY_RUN_ROWS.csv",
    "outputs/v19/consolidation/V19_20_R10_BENCHMARK_SCAFFOLD_DRY_RUN_ROWS.csv",
    "outputs/v19/consolidation/V19_20_R10_MARKET_REGIME_SCAFFOLD_DRY_RUN_ROWS.csv",
    "outputs/v19/consolidation/V19_20_R10_SAMPLE_METADATA_SCAFFOLD_DRY_RUN_ROWS.csv",
    "outputs/v19/consolidation/V19_20_R10_REAL_DATA_PROMOTION_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R10_OFFICIAL_RESULT_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R10_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R10_MISSING_INPUTS_FOR_REAL_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R10_DRY_RUN_VALIDATION_SUMMARY.csv",
    "outputs/v19/consolidation/V19_20_R9_SIGNAL_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_OUTCOME_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_BENCHMARK_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_MARKET_REGIME_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_PIT_RUN_HASH_BINDING_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_VERSION_BINDING_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_MINIMUM_R10_UNBLOCK_CRITERIA.csv",
]

SCAN_DIRS = [
    "outputs/v18/candidates",
    "outputs/v18/technical_timing",
    "outputs/v18/strategy_research",
    "outputs/v18/event_risk",
    "outputs/v18/options",
    "outputs/v18/price",
    "outputs/v18/action_plan",
    "outputs/v18/read_center",
    "outputs/v19/consolidation",
    "outputs/v19/replay",
    "state/v18",
    "state/v19",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R11_LOCAL_INPUT_BACKLOG_PLAN.csv",
    "blocker_map": f"{CONSOLIDATION_DIR}/V19_20_R11_R10_BLOCKER_TO_LOCAL_INPUT_MAP.csv",
    "signal": f"{CONSOLIDATION_DIR}/V19_20_R11_LOCAL_SIGNAL_SOURCE_CANDIDATES.csv",
    "price": f"{CONSOLIDATION_DIR}/V19_20_R11_LOCAL_PRICE_OUTCOME_SOURCE_CANDIDATES.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R11_LOCAL_BENCHMARK_SOURCE_CANDIDATES.csv",
    "regime": f"{CONSOLIDATION_DIR}/V19_20_R11_LOCAL_MARKET_REGIME_SOURCE_CANDIDATES.csv",
    "field_gap": f"{CONSOLIDATION_DIR}/V19_20_R11_REQUIRED_FIELD_GAP_MATRIX.csv",
    "run_hash_gap": f"{CONSOLIDATION_DIR}/V19_20_R11_RUN_ID_HASH_BINDING_GAP_MATRIX.csv",
    "version_gap": f"{CONSOLIDATION_DIR}/V19_20_R11_VERSION_BINDING_GAP_MATRIX.csv",
    "priority": f"{CONSOLIDATION_DIR}/V19_20_R11_LOCAL_INPUT_PRIORITY_MATRIX.csv",
    "r12": f"{CONSOLIDATION_DIR}/V19_20_R11_MINIMUM_R12_UNBLOCK_CRITERIA.csv",
    "blocked": f"{CONSOLIDATION_DIR}/V19_20_R11_BLOCKED_COLLECTION_ACTIONS.csv",
    "official": f"{CONSOLIDATION_DIR}/V19_20_R11_OFFICIAL_RESULT_BLOCKERS.csv",
    "dynamic": f"{CONSOLIDATION_DIR}/V19_20_R11_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R11_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R11_LOCAL_INPUT_COLLECTION_AND_SIGNAL_OUTCOME_SCAFFOLD_BACKLOG_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_LOCAL_INPUT_COLLECTION_AND_SIGNAL_OUTCOME_SCAFFOLD_BACKLOG.md",
    "read_first": f"{OPS_DIR}/V19_20_R11_READ_FIRST.txt",
}

SIGNAL_REQUIRED = ["ticker", "as_of_date", "run_id", "source_hash", "signal_value", "score_value", "rank_value"]
PRICE_REQUIRED = ["ticker", "price_date", "close_price", "as_of_date", "run_id", "source_hash"]
BENCHMARK_REQUIRED = ["price_date", "close_price", "as_of_date", "run_id", "source_hash"]
REGIME_REQUIRED = ["event_date", "as_of_date", "regime_value", "run_id", "source_hash"]
VERSION_FIELDS = [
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


def bool_s(value: bool) -> str:
    return "TRUE" if value else "FALSE"


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        csv_rows, _ = read_csv_rows(path) if item.lower().endswith(".csv") else ([], [])
        rows.append(
            {
                "input_path": item,
                "input_status": "OK" if path.exists() else "MISSING",
                "row_count_if_csv": len(csv_rows) if path.exists() and item.lower().endswith(".csv") else 0,
                "missing_is_blocking": "FALSE",
            }
        )
    return rows


def r10_selected_r11(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R10_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def scan_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for folder in SCAN_DIRS:
        base = root / folder
        if base.exists():
            files.extend(p for p in base.rglob("*") if p.is_file())
    return sorted(files)


def family_for(path: str) -> str:
    up = path.upper()
    if any(x in up for x in ["RANK", "TOP20", "CANDIDATE"]):
        return "RANKED_OR_CANDIDATE_SIGNAL"
    if any(x in up for x in ["TECHNICAL", "KDJ", "MACD", "RSI", "BOLLINGER", "PULLBACK", "BREAKOUT"]):
        return "TECHNICAL_OR_STRATEGY_SIGNAL"
    if any(x in up for x in ["EVENT", "EARNINGS", "FOMC", "CPI", "NFP"]):
        return "EVENT_OR_REGIME"
    if "OPTION" in up or "VOLATILITY" in up:
        return "OPTIONS_OR_VOLATILITY_RISK"
    if any(x in up for x in ["ACTION", "PACKET"]):
        return "ACTION_PACKET"
    if any(x in up for x in ["PRICE", "FORWARD", "RETURN", "TRACKER"]):
        return "PRICE_OR_OUTCOME"
    if any(x in up for x in ["QQQ", "SPY", "VIX", "IWM", "SOXX", "VTI", "BENCHMARK"]):
        return "BENCHMARK_OR_REGIME"
    if "REGISTRY" in up:
        return "REGISTRY"
    if "STATE" in up or "CACHE" in up:
        return "STATE_CACHE"
    return "UNKNOWN_REVIEW_REQUIRED"


def file_meta(root: Path) -> list[dict[str, object]]:
    rows = []
    for path in scan_files(root):
        rel = path.relative_to(root).as_posix()
        csv_rows, cols = read_csv_rows(path, limit=5) if path.suffix.lower() == ".csv" else ([], [])
        lower_cols = {c.lower() for c in cols}
        has = lambda names: bool(set(names) & lower_cols)
        rows.append(
            {
                "path": rel,
                "name": path.name,
                "ext": path.suffix.lower(),
                "family": family_for(rel),
                "row_count": len(csv_rows) if path.suffix.lower() == ".csv" else "",
                "columns": ";".join(cols),
                "colset": lower_cols,
                "has_ticker": has(["ticker", "symbol"]),
                "has_as_of_date": has(["as_of_date", "signal_as_of_date", "date"]),
                "has_signal_date": has(["signal_date", "as_of_date", "date"]),
                "has_run_id": has(["run_id"]),
                "has_source_hash": any("hash" in c for c in lower_cols),
                "has_signal_value": any("signal" in c or "factor" in c for c in lower_cols),
                "has_score_value": any("score" in c for c in lower_cols),
                "has_rank_value": any("rank" in c for c in lower_cols),
                "has_factor_or_strategy_id": any("factor" in c or "strategy" in c for c in lower_cols),
                "has_price_date": has(["price_date", "date"]),
                "has_close_price": has(["close", "close_price", "adjusted_close_price", "adj_close"]),
                "has_adjusted_close": has(["adjusted_close", "adjusted_close_price", "adj_close"]),
                "has_forward_window": any("forward" in c or "horizon" in c for c in lower_cols),
                "has_forward_return": any("forward_return" in c or "return" in c for c in lower_cols),
                "has_event_date": has(["event_date", "date"]),
                "has_regime_value": any("regime" in c or "vix" in c or "risk" in c for c in lower_cols),
                "version_present": {v: v in lower_cols for v in VERSION_FIELDS},
            }
        )
    return rows


def priority_from_gaps(gaps: list[str], candidate: dict[str, object]) -> str:
    if candidate["has_ticker"] and candidate["has_as_of_date"] and (candidate["has_score_value"] or candidate["has_rank_value"] or candidate["has_close_price"]):
        return "P0"
    if candidate["family"] in {"TECHNICAL_OR_STRATEGY_SIGNAL", "EVENT_OR_REGIME", "OPTIONS_OR_VOLATILITY_RISK"}:
        return "P1"
    if candidate["family"] == "BENCHMARK_OR_REGIME":
        return "P2"
    return "P3" if len(gaps) > 5 else "P2"


def signal_candidate_rows(meta: list[dict[str, object]]) -> list[dict[str, object]]:
    families = {"RANKED_OR_CANDIDATE_SIGNAL", "TECHNICAL_OR_STRATEGY_SIGNAL", "EVENT_OR_REGIME", "OPTIONS_OR_VOLATILITY_RISK", "ACTION_PACKET", "REGISTRY"}
    rows = []
    for m in meta:
        if m["family"] not in families:
            continue
        gaps = []
        for field, key in [("ticker", "has_ticker"), ("as_of_date", "has_as_of_date"), ("run_id", "has_run_id"), ("source_hash", "has_source_hash"), ("signal_or_score_or_rank", "has_signal_value")]:
            if not m[key] and not (field == "signal_or_score_or_rank" and (m["has_score_value"] or m["has_rank_value"])):
                gaps.append(field)
        can_future = m["has_ticker"] and m["has_as_of_date"] and (m["has_signal_value"] or m["has_score_value"] or m["has_rank_value"])
        rows.append(
            {
                "candidate_path_or_family": m["path"],
                "source_family": m["family"],
                "file_found": "TRUE",
                "row_count_if_csv": m["row_count"],
                "columns_if_csv": m["columns"],
                "has_ticker": bool_s(m["has_ticker"]),
                "has_as_of_date": bool_s(m["has_as_of_date"]),
                "has_signal_date": bool_s(m["has_signal_date"]),
                "has_run_id": bool_s(m["has_run_id"]),
                "has_source_hash": bool_s(m["has_source_hash"]),
                "has_signal_value": bool_s(m["has_signal_value"]),
                "has_score_value": bool_s(m["has_score_value"]),
                "has_rank_value": bool_s(m["has_rank_value"]),
                "has_factor_or_strategy_id": bool_s(m["has_factor_or_strategy_id"]),
                "can_support_future_signal_scaffold": bool_s(can_future),
                "can_support_official_signal_history_now": "FALSE",
                "required_field_gaps": ";".join(gaps) if gaps else "run_id/source_hash/version binding still requires review",
                "priority": priority_from_gaps(gaps, m),
                "reason": "future signal candidate only; official signal history remains blocked",
            }
        )
    return rows or placeholder_candidate("NO_LOCAL_SIGNAL_CANDIDATE_FOUND", "LOCAL_SIGNAL")


def price_candidate_rows(meta: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for m in meta:
        if m["family"] != "PRICE_OR_OUTCOME" and not any(x in str(m["path"]).upper() for x in ["PRICE", "FORWARD", "RETURN", "TRACKER"]):
            continue
        gaps = [name for name, key in [("ticker", "has_ticker"), ("price_date", "has_price_date"), ("close_price", "has_close_price"), ("run_id", "has_run_id"), ("source_hash", "has_source_hash")] if not m[key]]
        can_future = m["has_ticker"] and m["has_price_date"] and m["has_close_price"]
        rows.append(
            {
                "candidate_path_or_family": m["path"],
                "source_family": m["family"],
                "file_found": "TRUE",
                "row_count_if_csv": m["row_count"],
                "columns_if_csv": m["columns"],
                "has_ticker": bool_s(m["has_ticker"]),
                "has_price_date": bool_s(m["has_price_date"]),
                "has_close_price": bool_s(m["has_close_price"]),
                "has_adjusted_close": bool_s(m["has_adjusted_close"]),
                "has_as_of_date": bool_s(m["has_as_of_date"]),
                "has_run_id": bool_s(m["has_run_id"]),
                "has_source_hash": bool_s(m["has_source_hash"]),
                "has_forward_window": bool_s(m["has_forward_window"]),
                "has_forward_return": bool_s(m["has_forward_return"]),
                "can_support_future_outcome_scaffold": bool_s(can_future),
                "can_support_official_outcome_table_now": "FALSE",
                "required_field_gaps": ";".join(gaps) if gaps else "forward outcome derivation still blocked in R11",
                "priority": priority_from_gaps(gaps, m),
                "reason": "local price/outcome candidate only; no forward returns calculated",
            }
        )
    return rows or placeholder_candidate("NO_LOCAL_PRICE_OUTCOME_CANDIDATE_FOUND", "LOCAL_PRICE_OUTCOME")


def benchmark_candidate_rows(meta: list[dict[str, object]]) -> list[dict[str, object]]:
    ids = ["QQQ", "SPY", "VIX", "IWM", "SOXX", "VTI"]
    rows = []
    for bid in ids:
        matches = [m for m in meta if bid in str(m["path"]).upper() or bid in str(m["columns"]).upper()]
        if not matches:
            rows.append(benchmark_placeholder(bid))
            continue
        for m in matches:
            gaps = [name for name, key in [("price_date", "has_price_date"), ("close_price", "has_close_price"), ("as_of_date", "has_as_of_date"), ("run_id", "has_run_id"), ("source_hash", "has_source_hash")] if not m[key]]
            rows.append(
                {
                    "benchmark_id": bid,
                    "candidate_path_or_family": m["path"],
                    "file_found": "TRUE",
                    "row_count_if_csv": m["row_count"],
                    "columns_if_csv": m["columns"],
                    "has_price_date": bool_s(m["has_price_date"]),
                    "has_close_price": bool_s(m["has_close_price"]),
                    "has_as_of_date": bool_s(m["has_as_of_date"]),
                    "has_run_id": bool_s(m["has_run_id"]),
                    "has_source_hash": bool_s(m["has_source_hash"]),
                    "can_support_future_benchmark_scaffold": bool_s(m["has_price_date"] and m["has_close_price"]),
                    "can_support_official_benchmark_history_now": "FALSE",
                    "download_required": bool_s(not (m["has_price_date"] and m["has_close_price"])),
                    "download_allowed_now": "FALSE",
                    "required_field_gaps": ";".join(gaps) if gaps else "PIT/hash/version review still required",
                    "priority": "P0" if bid in {"QQQ", "SPY"} else "P2",
                    "reason": "local benchmark candidate only; official benchmark history remains blocked",
                }
            )
    return rows


def regime_candidate_rows(meta: list[dict[str, object]]) -> list[dict[str, object]]:
    ids = ["VIX", "RISK_ON_OFF", "QQQ_TREND_REGIME", "SPY_TREND_REGIME", "CPI_EVENT_WINDOW", "FOMC_EVENT_WINDOW", "NFP_EVENT_WINDOW", "EARNINGS_SEASON", "QUARTER_END_REBALANCE"]
    rows = []
    for rid in ids:
        tokens = [t for t in rid.split("_") if t not in {"EVENT", "WINDOW", "REGIME", "TREND", "SEASON"}]
        matches = [m for m in meta if any(t in str(m["path"]).upper() or t in str(m["columns"]).upper() for t in tokens)]
        if not matches:
            rows.append(regime_placeholder(rid))
            continue
        for m in matches[:10]:
            gaps = [name for name, key in [("event_date", "has_event_date"), ("as_of_date", "has_as_of_date"), ("regime_value", "has_regime_value"), ("run_id", "has_run_id"), ("source_hash", "has_source_hash")] if not m[key]]
            rows.append(
                {
                    "regime_id": rid,
                    "candidate_path_or_family": m["path"],
                    "file_found": "TRUE",
                    "row_count_if_csv": m["row_count"],
                    "columns_if_csv": m["columns"],
                    "has_event_date": bool_s(m["has_event_date"]),
                    "has_as_of_date": bool_s(m["has_as_of_date"]),
                    "has_regime_value": bool_s(m["has_regime_value"]),
                    "has_run_id": bool_s(m["has_run_id"]),
                    "has_source_hash": bool_s(m["has_source_hash"]),
                    "can_support_future_regime_scaffold": bool_s(m["has_as_of_date"] and m["has_regime_value"]),
                    "can_support_official_regime_history_now": "FALSE",
                    "download_required": bool_s(not (m["has_as_of_date"] and m["has_regime_value"])),
                    "download_allowed_now": "FALSE",
                    "required_field_gaps": ";".join(gaps) if gaps else "PIT/hash/version review still required",
                    "priority": "P2",
                    "reason": "local regime candidate only; official regime history remains blocked",
                }
            )
    return rows


def placeholder_candidate(name: str, family: str) -> list[dict[str, object]]:
    return [{"candidate_path_or_family": name, "source_family": family, "file_found": "FALSE", "row_count_if_csv": 0, "columns_if_csv": "", "required_field_gaps": "candidate source missing", "priority": "P0", "reason": "no local candidate found; planning only"}]


def benchmark_placeholder(benchmark_id: str) -> dict[str, object]:
    return {
        "benchmark_id": benchmark_id,
        "candidate_path_or_family": f"{benchmark_id}_LOCAL_SOURCE_MISSING_OR_UNCONFIRMED",
        "file_found": "FALSE",
        "row_count_if_csv": 0,
        "columns_if_csv": "",
        "has_price_date": "FALSE",
        "has_close_price": "FALSE",
        "has_as_of_date": "FALSE",
        "has_run_id": "FALSE",
        "has_source_hash": "FALSE",
        "can_support_future_benchmark_scaffold": "FALSE",
        "can_support_official_benchmark_history_now": "FALSE",
        "download_required": "TRUE",
        "download_allowed_now": "FALSE",
        "required_field_gaps": "local benchmark source not confirmed",
        "priority": "P0" if benchmark_id in {"QQQ", "SPY"} else "P2",
        "reason": "external download remains prohibited in R11",
    }


def regime_placeholder(regime_id: str) -> dict[str, object]:
    return {
        "regime_id": regime_id,
        "candidate_path_or_family": f"{regime_id}_LOCAL_SOURCE_MISSING_OR_UNCONFIRMED",
        "file_found": "FALSE",
        "row_count_if_csv": 0,
        "columns_if_csv": "",
        "has_event_date": "FALSE",
        "has_as_of_date": "FALSE",
        "has_regime_value": "FALSE",
        "has_run_id": "FALSE",
        "has_source_hash": "FALSE",
        "can_support_future_regime_scaffold": "FALSE",
        "can_support_official_regime_history_now": "FALSE",
        "download_required": "TRUE",
        "download_allowed_now": "FALSE",
        "required_field_gaps": "local regime/event source not confirmed",
        "priority": "P2",
        "reason": "external download/API calls remain prohibited in R11",
    }


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [("V19_20_FOUND", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists())]
    checks.extend((f"V19_20_R{i}_FOUND", (root / f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt").exists()) for i in range(1, 11))
    checks.extend(
        [
            ("R10_SELECTED_R11", r10_selected_r11(root)),
            ("V20_NOT_STARTED", True),
            ("V19_CONTINUES", True),
            ("R11_BACKLOG_PLANNING_ONLY", True),
            ("NO_EXTERNAL_DATA_DOWNLOAD", True),
            ("NO_REAL_DATA_ROWS", True),
            ("NO_OFFICIAL_RESULTS", True),
            ("NO_DYNAMIC_WEIGHTING", True),
        ]
    )
    rows = []
    for check, ok in checks:
        rows.append(
            {
                "check_id": check,
                "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED",
                "observed": bool_s(ok),
                "local_input_backlog_only": "TRUE",
                "external_data_downloaded": "FALSE",
                "api_calls_executed": "FALSE",
                "real_data_rows_created": "FALSE",
                "official_results_created": "FALSE",
                "official_dynamic_weighting_enabled": "FALSE",
                "reason": "R11 converts R10 blockers into local input backlog only",
            }
        )
    rows.append(
        {
            "check_id": "INPUT_REFERENCE_SUMMARY",
            "check_status": "PASS",
            "observed": f"OK={sum(1 for r in inputs if r['input_status'] == 'OK')};MISSING={sum(1 for r in inputs if r['input_status'] == 'MISSING')}",
            "local_input_backlog_only": "TRUE",
            "external_data_downloaded": "FALSE",
            "api_calls_executed": "FALSE",
            "real_data_rows_created": "FALSE",
            "official_results_created": "FALSE",
            "official_dynamic_weighting_enabled": "FALSE",
            "reason": "missing inputs are recorded, not fatal",
        }
    )
    return rows


def blocker_map_rows() -> list[dict[str, object]]:
    items = [
        ("MISSING_SAFE_SIGNAL_SOURCE", "missing safe signal source", "ranked/technical/strategy/risk output with ticker/as_of/score/rank/run/hash", "SIGNAL", "P0"),
        ("MISSING_SAFE_OUTCOME_SOURCE", "missing safe outcome source", "local price/history artifact with ticker/price_date/close/run/hash", "OUTCOME", "P0"),
        ("MISSING_SAFE_BENCHMARK_SOURCE", "missing QQQ/SPY benchmark source", "local benchmark history or explicitly missing status", "BENCHMARK", "P0"),
        ("MISSING_SAFE_REGIME_SOURCE", "missing safe market regime source", "local VIX/event/regime artifact", "REGIME", "P2"),
        ("MISSING_SAMPLE_METADATA_SOURCE", "missing sample metadata source", "future sample metadata scaffold", "SAMPLE", "P1"),
        ("MISSING_TICKER_FIELD", "missing ticker field", "ticker/symbol field mapping", "ALL", "P0"),
        ("MISSING_AS_OF_DATE_FIELD", "missing as_of_date field", "as_of_date/date/signal_as_of_date mapping", "ALL", "P0"),
        ("MISSING_RUN_ID_FIELD", "missing run_id field", "run manifest or stage run identifier", "ALL", "P0"),
        ("MISSING_SOURCE_HASH_FIELD", "missing source_hash field", "source hash binding plan", "ALL", "P0"),
        ("MISSING_FORWARD_WINDOW_FIELDS", "missing forward window fields", "future outcome window schema", "OUTCOME", "P0"),
        ("MISSING_BENCHMARK_WINDOW_FIELDS", "missing benchmark window fields", "future benchmark window schema", "BENCHMARK", "P0"),
        ("MISSING_PIT_CERTIFICATION", "missing PIT certification", "R9 PIT/run/hash scaffold", "ALL", "P0"),
        ("MISSING_VERSION_BINDING", "missing version binding", "factor/strategy/formula/weight/source/eligibility versions", "ALL", "P1"),
        ("MISSING_STALE_CHECK_INPUTS", "missing stale-data check inputs", "price date/source date fields", "ALL", "P0"),
        ("MISSING_LEAKAGE_CHECK_INPUTS", "missing leakage check inputs", "signal date/outcome window/current snapshot flags", "ALL", "P0"),
        ("SCAFFOLD_ONLY_STATUS", "scaffold-only status", "future formal promotion gate", "ALL", "P3"),
        ("NO_HUMAN_APPROVAL_FORMAL_GATE", "no human approval/formal gate", "future gate approval artifact", "ALL", "P3"),
    ]
    rows = []
    for blocker_id, desc, req, target, priority in items:
        rows.append(
            {
                "blocker_id": blocker_id,
                "blocker_description": desc,
                "local_input_requirement": req,
                "candidate_local_source_family": target,
                "needed_for_signal_scaffold": bool_s(target in {"SIGNAL", "ALL"}),
                "needed_for_outcome_scaffold": bool_s(target in {"OUTCOME", "ALL"}),
                "needed_for_benchmark_scaffold": bool_s(target in {"BENCHMARK", "ALL"}),
                "needed_for_regime_scaffold": bool_s(target in {"REGIME", "ALL"}),
                "needed_for_sample_metadata": bool_s(target in {"SAMPLE", "ALL"}),
                "priority": priority,
                "suggested_future_stage": NEXT_INTERNAL_STEP,
                "reason": "R11 maps R10 blockers to local-input backlog; no collection execution",
            }
        )
    return rows


def field_gap_rows(candidates: list[dict[str, object]], scaffold_type: str, required: list[str], path_key: str = "candidate_path_or_family") -> list[dict[str, object]]:
    rows = []
    for candidate in candidates[:120]:
        path = str(candidate.get(path_key, "UNKNOWN"))
        for field in required:
            present = "FALSE"
            found = ""
            for key, value in candidate.items():
                if key.startswith("has_") and key.replace("has_", "") in field and value == "TRUE":
                    present = "TRUE"
                    found = key.replace("has_", "")
            rows.append(
                {
                    "scaffold_type": scaffold_type,
                    "candidate_path_or_family": path,
                    "required_field": field,
                    "field_present": present,
                    "field_name_found": found,
                    "can_be_derived_without_external_data": "FALSE",
                    "derivation_allowed_now": "FALSE",
                    "blocks_scaffold_dry_run": bool_s(present != "TRUE"),
                    "blocks_official_use": "TRUE",
                    "reason": "R11 records field gap only; derivation would require a later approved normalization plan",
                }
            )
    return rows


def run_hash_gap_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for c in candidates[:200]:
        has_run = c.get("has_run_id", "FALSE") == "TRUE"
        has_hash = c.get("has_source_hash", "FALSE") == "TRUE"
        rows.append(
            {
                "candidate_path_or_family": c.get("candidate_path_or_family", c.get("benchmark_id", c.get("regime_id", "UNKNOWN"))),
                "source_family": c.get("source_family", c.get("benchmark_id", c.get("regime_id", "UNKNOWN"))),
                "has_run_id": bool_s(has_run),
                "has_source_artifact_path": "TRUE",
                "has_source_artifact_hash": bool_s(has_hash),
                "has_input_hash": "FALSE",
                "has_output_hash": "FALSE",
                "hash_can_be_computed_read_only_future": "TRUE",
                "hash_computed_now": "FALSE",
                "run_id_binding_ready": bool_s(has_run),
                "source_hash_binding_ready": bool_s(has_hash),
                "blocks_scaffold_generation": bool_s(not (has_run and has_hash)),
                "blocks_official_use": "TRUE",
                "reason": "candidate files were not mutated; source hashes are not backfilled in R11",
            }
        )
    return rows


def version_gap_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for c in candidates[:200]:
        cols = str(c.get("columns_if_csv", "")).lower()
        row = {
            "candidate_path_or_family": c.get("candidate_path_or_family", c.get("benchmark_id", c.get("regime_id", "UNKNOWN"))),
            "source_family": c.get("source_family", c.get("benchmark_id", c.get("regime_id", "UNKNOWN"))),
            "blocks_exploratory_scaffold": "TRUE",
            "blocks_official_use": "TRUE",
            "reason": "version bindings are mostly absent or unverified; official use remains blocked",
        }
        missing_any = False
        for field in VERSION_FIELDS:
            present = field in cols
            row[f"{field}_present"] = bool_s(present)
            missing_any = missing_any or not present
        row["blocks_exploratory_scaffold"] = bool_s(missing_any)
        rows.append(row)
    return rows


def priority_rows(signal: list[dict[str, object]], price: list[dict[str, object]], benchmark: list[dict[str, object]], regime: list[dict[str, object]]) -> list[dict[str, object]]:
    base = [
        ("P0", "signal source candidates with ticker/as_of_date/score/rank fields", "SIGNAL", "needed to generate clean signal scaffold", True, "FIELD_NORMALIZATION_DESIGN"),
        ("P0", "local price source candidates with ticker/price_date/close fields", "PRICE_OUTCOME", "needed before outcome scaffold and forward windows", True, "FIELD_NORMALIZATION_DESIGN"),
        ("P0", "run_id/source_hash binding gaps", "ALL", "required to bind local inputs safely", True, "FIELD_NORMALIZATION_DESIGN"),
        ("P0", "QQQ/SPY benchmark availability gaps", "BENCHMARK", "required for benchmark normalization", True, "LOCAL_BENCHMARK_SOURCE_REVIEW"),
        ("P0", "stale/leakage field gaps", "ALL", "required before any scaffold computation retry", True, "CHECK_MAPPING_DESIGN"),
        ("P1", "technical/strategy signal source candidates", "SIGNAL", "likely signal sources but need normalization", True, "FIELD_NORMALIZATION_DESIGN"),
        ("P1", "event/options risk source candidates", "RISK_REGIME", "possible risk/regime signal sources", False, "FIELD_NORMALIZATION_DESIGN"),
        ("P1", "sample metadata design", "SAMPLE", "required for quality review", True, "SAMPLE_METADATA_DESIGN"),
        ("P1", "version binding gaps", "ALL", "required for reliable lineage", True, "VERSION_BINDING_DESIGN"),
        ("P2", "VIX/market-regime local source candidates", "REGIME", "useful for normalization buckets", False, "REGIME_SOURCE_REVIEW"),
        ("P2", "CPI/FOMC/NFP/earnings/quarter-end event sources", "REGIME", "future event windows", False, "REGIME_SOURCE_REVIEW"),
        ("P2", "advanced benchmark families", "BENCHMARK", "IWM/SOXX/VTI are optional broader benchmarks", False, "BENCHMARK_SOURCE_REVIEW"),
        ("P3", "official promotion requirements", "GOVERNANCE", "formal gate only after safe data exists", False, "FUTURE_GATE_REVIEW"),
        ("P3", "advanced dynamic adjustment metadata", "DYNAMIC", "not needed until shadow review exists", False, "FUTURE_SHADOW_REVIEW"),
    ]
    counts = {"SIGNAL": len(signal), "PRICE_OUTCOME": len(price), "BENCHMARK": len(benchmark), "REGIME": len(regime)}
    rows = []
    for priority, req, family, why, blocks, stage in base:
        rows.append(
            {
                "priority": priority,
                "candidate_or_requirement": req,
                "source_family": family,
                "why_needed": f"{why}; current candidate count={counts.get(family, 'n/a')}",
                "blocks_scaffold_dry_run": bool_s(blocks),
                "blocks_exploratory_computation": bool_s(blocks or priority == "P0"),
                "blocks_official_use": "TRUE",
                "suggested_future_stage": stage,
                "action_type": "DOCUMENTATION_OR_MAPPING_PLAN_ONLY",
                "execution_allowed_now": "FALSE",
            }
        )
    return rows


def r12_criteria_rows() -> list[dict[str, object]]:
    items = [
        "R11 candidate source lists accepted",
        "P0 candidate source families identified",
        "required field gap matrix complete",
        "run_id/hash binding gaps identified",
        "version binding gaps identified",
        "benchmark availability status recorded",
        "no external download required",
        "no real data row generation required",
        "normalization plan remains design-only",
        "official-use flags remain false",
    ]
    return [{"criterion_id": f"R12_CRITERION_{i:03d}", "criterion": item, "required_before_r12": "TRUE", "current_status": "RECORDED_FOR_REVIEW", "execution_allowed_now": "FALSE", "reason": "R12 should design normalization only"} for i, item in enumerate(items, 1)]


def blocked_action_rows() -> list[dict[str, object]]:
    actions = ["external downloads", "API calls", "creating benchmark history", "creating outcome tables", "calculating forward returns", "deriving missing historical fields as truth", "mutating source files", "moving/deleting files", "production migration", "official backtest", "factor evidence", "dynamic weighting", "trading"]
    return [{"action_id": f"BLOCKED_COLLECTION_{i:03d}", "blocked_action": action, "blocked_now": "TRUE", "reason": "R11 is backlog/planning-only", "required_future_approval": "formal V19 gate and explicit execution approval", "earliest_possible_future_stage": "AFTER_R12_AND_FORMAL_GATE"} for i, action in enumerate(actions, 1)]


def blocker_rows(prefix: str, items: list[str]) -> list[dict[str, object]]:
    return [{"blocker_id": f"{prefix}_{i:03d}", "blocker": item, "active": "TRUE", "official_use_allowed": "FALSE", "reason": "carried forward in R11 planning-only stage"} for i, item in enumerate(items, 1)]


def next_rows() -> list[dict[str, object]]:
    return [
        {
            "current_patch": PATCH_NAME,
            "status": STATUS,
            "next_internal_step": NEXT_INTERNAL_STEP,
            "r12_purpose": "Design local input field normalization and mapping without creating real rows, calculating returns, or enabling official use.",
            "v20_started": "FALSE",
            "v19_21_created": "FALSE",
            "official_outputs_created": "FALSE",
            "reason": "R11 identified candidate source categories and field/binding gaps; R12 should plan normalization.",
        }
    ]


def build_report(signal_count: int, price_count: int, benchmark_count: int, regime_count: int, field_gap_count: int) -> str:
    return f"""# V19.20-R11 本地输入收集与 scaffold backlog 报告

## 结论

`{PATCH_NAME}` 已把 R10 的 blocker review 转成了本地输入候选清单、字段缺口、run_id/hash 缺口、version binding 缺口和下一步优先级矩阵。状态为 `{STATUS}`。本阶段没有下载外部数据，没有执行 API 调用，没有创建真实 signal/outcome/benchmark/regime 数据行，也没有创建任何官方结果。

## 为什么 R11 跟在 R10 后面

R10 只能生成带标签的 blocker 行，因为本地候选文件尚未证明具备完整的 ticker、as_of_date、run_id、source_hash、价格窗口、benchmark 对齐、PIT 认证和版本绑定。R11 的任务是把这些 blocker 拆成可执行前的 backlog，而不是直接生成数据。

## 本地候选来源

- Signal 候选行数：`{signal_count}`。重点关注 ranked candidates、Top20、technical timing、strategy research、event/options risk、action packet 和 registry 类输出。
- Price/outcome 候选行数：`{price_count}`。重点关注 price、forward tracker、replay price-history index 等本地文件。
- Benchmark 候选行数：`{benchmark_count}`。QQQ/SPY 是 P0 缺口；VIX/IWM/SOXX/VTI 属于后续扩展。
- Market regime 候选行数：`{regime_count}`。VIX、risk-on/off、CPI/FOMC/NFP、earnings season 和 quarter-end window 仍需本地来源确认。

## 主要缺口

R11 记录了 `{field_gap_count}` 条 scaffold 字段级缺口/存在性检查。最关键的缺口仍是 as_of_date、ticker、run_id、source_hash、forward window、QQQ/SPY benchmark window、PIT certification、version binding、stale-data check 和 leakage check。

## 安全边界

R11 只做本地输入 backlog 和规划。它没有下载数据，没有调用外部 API，没有计算 forward returns、benchmark-relative returns 或 performance metrics。所有 official backtest、performance claim、factor evidence、official dynamic weighting、official weight/ranking change、buy/sell recommendation 和 broker/order/trading 行为仍然阻断。

## 下一步

建议下一内部步骤为 `{NEXT_INTERNAL_STEP}`。R12 应设计字段标准化和映射计划，仍然不得创建真实数据行、不得计算收益、不得启用官方用途。
"""


def build_read_first(root: Path, signal_count: int) -> str:
    return "\n".join(
        [
            f"STATUS: {STATUS}",
            f"PATCH_NAME: {PATCH_NAME}",
            f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
            *[f"V19_20_R{i}_FOUND: {'TRUE' if (root / f'outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt').exists() else 'FALSE'}" for i in range(1, 11)],
            f"V19_20_R10_ACCEPTED_FOR_R11: {'TRUE' if r10_selected_r11(root) else 'FALSE'}",
            "V20_STARTED: FALSE",
            "V19_CONTINUES: TRUE",
            "LOCAL_INPUT_BACKLOG_CREATED: TRUE",
            f"LOCAL_SOURCE_CANDIDATES_IDENTIFIED: {'TRUE' if signal_count > 0 else 'FALSE'}",
            "EXTERNAL_DATA_DOWNLOADED: FALSE",
            "API_CALLS_EXECUTED: FALSE",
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
            "FILES_DELETED: FALSE",
            "FILES_MOVED: FALSE",
            "FILES_ARCHIVED: FALSE",
            "PHYSICAL_MIGRATION_EXECUTED: FALSE",
            "OFFICIAL_BACKTEST_ALLOWED_ROWS: 0",
            "FACTOR_EVIDENCE_ALLOWED_ROWS: 0",
            "OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0",
            "DOWNLOAD_ALLOWED_ROWS: 0",
            "REAL_DATA_ROWS_CREATED_NOW: 0",
            f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}",
            f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
        ]
    ) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    meta = file_meta(root)
    signal = signal_candidate_rows(meta)
    price = price_candidate_rows(meta)
    benchmark = benchmark_candidate_rows(meta)
    regime = regime_candidate_rows(meta)
    field_gap = (
        field_gap_rows(signal, "SIGNAL_SCAFFOLD", SIGNAL_REQUIRED)
        + field_gap_rows(price, "OUTCOME_SCAFFOLD", PRICE_REQUIRED)
        + field_gap_rows(benchmark, "BENCHMARK_SCAFFOLD", BENCHMARK_REQUIRED)
        + field_gap_rows(regime, "MARKET_REGIME_SCAFFOLD", REGIME_REQUIRED)
    )
    combined_candidates = signal + price + benchmark + regime

    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "local_input_backlog_only", "external_data_downloaded", "api_calls_executed", "real_data_rows_created", "official_results_created", "official_dynamic_weighting_enabled", "reason"])
    write_csv(root / OUT["blocker_map"], blocker_map_rows(), ["blocker_id", "blocker_description", "local_input_requirement", "candidate_local_source_family", "needed_for_signal_scaffold", "needed_for_outcome_scaffold", "needed_for_benchmark_scaffold", "needed_for_regime_scaffold", "needed_for_sample_metadata", "priority", "suggested_future_stage", "reason"])
    write_csv(root / OUT["signal"], signal, ["candidate_path_or_family", "source_family", "file_found", "row_count_if_csv", "columns_if_csv", "has_ticker", "has_as_of_date", "has_signal_date", "has_run_id", "has_source_hash", "has_signal_value", "has_score_value", "has_rank_value", "has_factor_or_strategy_id", "can_support_future_signal_scaffold", "can_support_official_signal_history_now", "required_field_gaps", "priority", "reason"])
    write_csv(root / OUT["price"], price, ["candidate_path_or_family", "source_family", "file_found", "row_count_if_csv", "columns_if_csv", "has_ticker", "has_price_date", "has_close_price", "has_adjusted_close", "has_as_of_date", "has_run_id", "has_source_hash", "has_forward_window", "has_forward_return", "can_support_future_outcome_scaffold", "can_support_official_outcome_table_now", "required_field_gaps", "priority", "reason"])
    write_csv(root / OUT["benchmark"], benchmark, ["benchmark_id", "candidate_path_or_family", "file_found", "row_count_if_csv", "columns_if_csv", "has_price_date", "has_close_price", "has_as_of_date", "has_run_id", "has_source_hash", "can_support_future_benchmark_scaffold", "can_support_official_benchmark_history_now", "download_required", "download_allowed_now", "required_field_gaps", "priority", "reason"])
    write_csv(root / OUT["regime"], regime, ["regime_id", "candidate_path_or_family", "file_found", "row_count_if_csv", "columns_if_csv", "has_event_date", "has_as_of_date", "has_regime_value", "has_run_id", "has_source_hash", "can_support_future_regime_scaffold", "can_support_official_regime_history_now", "download_required", "download_allowed_now", "required_field_gaps", "priority", "reason"])
    write_csv(root / OUT["field_gap"], field_gap, ["scaffold_type", "candidate_path_or_family", "required_field", "field_present", "field_name_found", "can_be_derived_without_external_data", "derivation_allowed_now", "blocks_scaffold_dry_run", "blocks_official_use", "reason"])
    write_csv(root / OUT["run_hash_gap"], run_hash_gap_rows(combined_candidates), ["candidate_path_or_family", "source_family", "has_run_id", "has_source_artifact_path", "has_source_artifact_hash", "has_input_hash", "has_output_hash", "hash_can_be_computed_read_only_future", "hash_computed_now", "run_id_binding_ready", "source_hash_binding_ready", "blocks_scaffold_generation", "blocks_official_use", "reason"])
    write_csv(root / OUT["version_gap"], version_gap_rows(combined_candidates), ["candidate_path_or_family", "source_family", *[f"{v}_present" for v in VERSION_FIELDS], "blocks_exploratory_scaffold", "blocks_official_use", "reason"])
    write_csv(root / OUT["priority"], priority_rows(signal, price, benchmark, regime), ["priority", "candidate_or_requirement", "source_family", "why_needed", "blocks_scaffold_dry_run", "blocks_exploratory_computation", "blocks_official_use", "suggested_future_stage", "action_type", "execution_allowed_now"])
    write_csv(root / OUT["r12"], r12_criteria_rows(), ["criterion_id", "criterion", "required_before_r12", "current_status", "execution_allowed_now", "reason"])
    write_csv(root / OUT["blocked"], blocked_action_rows(), ["action_id", "blocked_action", "blocked_now", "reason", "required_future_approval", "earliest_possible_future_stage"])
    write_csv(root / OUT["official"], blocker_rows("OFFICIAL_RESULT_BLOCKER", ["no certified signal table", "no certified outcome table", "no official benchmark table", "no PIT certification", "no sample metadata", "no leakage validation", "no official gate review", "R11 planning-only boundary"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["dynamic"], blocker_rows("DYNAMIC_ADJUSTMENT_BLOCKER", ["no official backtest", "no factor evidence", "no certified outcome linkage", "no sample quality", "no shadow review result", "no promotion criteria applied", "official weight changes disabled", "no formal gate approval"]), ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r12_purpose", "v20_started", "v19_21_created", "official_outputs_created", "reason"])
    report = build_report(len(signal), len(price), len(benchmark), len(regime), len(field_gap))
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root, len(signal)))

    return {
        "inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"),
        "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"),
        "files_scanned": len(meta),
        "signal": len(signal),
        "price": len(price),
        "benchmark": len(benchmark),
        "regime": len(regime),
        "field_gap": len(field_gap),
        "run_hash_gap": len(run_hash_gap_rows(combined_candidates)),
        "version_gap": len(version_gap_rows(combined_candidates)),
        "r10_ok": r10_selected_r11(root),
    }


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R10_ACCEPTED_FOR_R11: {'TRUE' if result['r10_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("LOCAL_INPUT_BACKLOG_CREATED: TRUE")
    print("LOCAL_SOURCE_CANDIDATES_IDENTIFIED: TRUE")
    print("EXTERNAL_DATA_DOWNLOADED: FALSE")
    print("API_CALLS_EXECUTED: FALSE")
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
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"LOCAL_FILES_SCANNED: {result['files_scanned']}")
    print(f"SIGNAL_CANDIDATES: {result['signal']}")
    print(f"PRICE_OUTCOME_CANDIDATES: {result['price']}")
    print(f"BENCHMARK_CANDIDATES: {result['benchmark']}")
    print(f"REGIME_CANDIDATES: {result['regime']}")
    print(f"FIELD_GAP_ROWS: {result['field_gap']}")
    print(f"RUN_HASH_GAP_ROWS: {result['run_hash_gap']}")
    print(f"VERSION_GAP_ROWS: {result['version_gap']}")
    print("REAL_DATA_ROWS_CREATED_NOW: 0")
    print("OFFICIAL_BACKTEST_ALLOWED_ROWS: 0")
    print("FACTOR_EVIDENCE_ALLOWED_ROWS: 0")
    print("OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0")
    print("DOWNLOAD_ALLOWED_ROWS: 0")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R11 local input collection and signal/outcome scaffold backlog")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
