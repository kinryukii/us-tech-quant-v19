from __future__ import annotations

import argparse
import csv
import statistics
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18.52B"
PATCH_NAME = "SIGNAL_LEVEL_BACKTEST_HARNESS"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ52A = "outputs/v18/ops/V18_52A_READ_FIRST.txt"
READ50D1 = "outputs/v18/ops/V18_50D1_READ_FIRST.txt"
READ50D2 = "outputs/v18/ops/V18_50D2_READ_FIRST.txt"
READ36A = "outputs/v18/ops/V18_36A_READ_FIRST.txt"
CURRENT_TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
CURRENT_RANKED = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
D2_MATRIX = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
PRICE_CACHE_DIR = "state/v18/price_cache"

OUT_INPUTS = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_BACKTEST_INPUTS.csv"
OUT_FORWARD = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_FORWARD_RETURNS.csv"
OUT_SUMMARY = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_STRATEGY_SUMMARY.csv"
OUT_RISK = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_RISK_DIAGNOSTICS.csv"
OUT_LIMIT = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_LIMITATIONS.csv"
OUT_REPORT = "outputs/v18/read_center/V18_52B_SIGNAL_LEVEL_BACKTEST_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_SIGNAL_LEVEL_BACKTEST.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_52B_READ_FIRST.txt"


def clean(v: object) -> str:
    return str(v or "").strip()


def to_float(v: object) -> float | None:
    try:
        t = clean(v)
        if not t:
            return None
        return float(t)
    except Exception:
        return None


def to_int(v: object) -> int:
    try:
        t = clean(v)
        if not t:
            return 0
        return int(float(t))
    except Exception:
        return 0


def bool_text(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        return [], []
    for enc in ("utf-8-sig", "utf-8", "cp932", "latin-1"):
        try:
            with path.open("r", encoding=enc, newline="", errors="replace") as f:
                r = csv.DictReader(f)
                return [dict(x) for x in r], list(r.fieldnames or [])
        except Exception:
            continue
    return [], []


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")


def top20_consistent(top20: list[dict[str, str]], ranked: list[dict[str, str]]) -> bool:
    def key(r: dict[str, str]) -> tuple[int, str]:
        return (to_int(r.get("rank")) or 10**9, clean(r.get("ticker")).upper())

    if not top20 or not ranked:
        return False
    a = [clean(r.get("ticker")).upper() for r in sorted(top20, key=key)]
    b = [clean(r.get("ticker")).upper() for r in sorted(ranked, key=key)[: len(top20)]]
    return a == b


def parse_price_cache(path: Path) -> tuple[list[str], list[float]]:
    rows, _ = read_csv(path)
    dates: list[str] = []
    closes: list[float] = []
    for r in rows:
        d = clean(r.get("date") or r.get("price_date"))[:10]
        c = to_float(r.get("close") or r.get("adj_close") or r.get("latest_close"))
        if not d or c is None:
            continue
        dates.append(d)
        closes.append(c)
    return dates, closes


def median(values: list[float]) -> float | None:
    if not values:
        return None
    return float(statistics.median(values))


def mean(values: list[float]) -> float | None:
    if not values:
        return None
    return float(statistics.mean(values))


def pct(a: float, b: float) -> float | None:
    if a == 0:
        return None
    return (b / a - 1.0) * 100.0


def fmt_num(v: float | None) -> str:
    return "" if v is None else f"{v:.6f}"


def classify_signal_status(strategy_id: str, entry_candidate: str, block_reason: str) -> str:
    sid = clean(strategy_id).upper()
    cand = clean(entry_candidate).upper() == "TRUE"
    br = clean(block_reason).upper()
    if sid == "BASELINE_TOP20":
        return "BASELINE_SIGNAL"
    if cand:
        return "INCLUDED_SIGNAL"
    if br and br != "NONE":
        return "BLOCKED_SIGNAL"
    return "UNKNOWN"


def run(root: Path) -> int:
    read50b = read_kv(root / READ50B)
    read52a = read_kv(root / READ52A)
    read50d1 = read_kv(root / READ50D1)
    read50d2 = read_kv(root / READ50D2)
    read36a = read_kv(root / READ36A)
    top20_rows, _ = read_csv(root / CURRENT_TOP20)
    ranked_rows, _ = read_csv(root / CURRENT_RANKED)
    d2_rows, _ = read_csv(root / D2_MATRIX)

    source_gate_ok = (
        read50b.get("STATUS") == "PASS"
        and read50b.get("PATCH_VERSION") == "V18.50B-R2"
        and read50b.get("SOLE_WRITER_AUDIT_OK") == "TRUE"
        and read50b.get("CURRENT_TOP20_WRITE_ALLOWED") == "TRUE"
    )
    v52a_ok = (root / READ52A).exists() and read52a.get("PATCH_VERSION", "").startswith("V18.52A") and clean(read52a.get("D1_D2_SIGNAL_INPUT_READINESS")) == "READY_FOR_SIGNAL_LEVEL_BACKTEST"
    d1_ok = read50d1.get("STATUS") == "PASS" and read50d1.get("PATCH_VERSION") == "V18.50D-1-R1"
    d2_ok = read50d2.get("STATUS") == "PASS" and read50d2.get("PATCH_VERSION") == "V18.50D-2-R1" and read50d2.get("PRIOR_D1_MATRIX_USED") == "TRUE"
    s36_ok = read36a.get("SIGNAL_TRACKING_REFRESHED") == "TRUE" and read36a.get("CURRENT_WORKFLOW_REFRESH_OK") == "TRUE" and read36a.get("SOURCE_GATE_OK") == "TRUE"
    top20_found = bool(top20_rows)
    ranked_found = bool(ranked_rows)
    chain_ok = top20_consistent(top20_rows, ranked_rows)
    gate_ok = source_gate_ok and v52a_ok and d1_ok and d2_ok and top20_found and ranked_found and chain_ok

    input_rows: list[dict[str, object]] = []
    forward_rows: list[dict[str, object]] = []

    strategy_counts = {"BASELINE_TOP20": 0, "PULLBACK_10D_20D": 0, "MOMENTUM_BREAKOUT": 0}
    complete5 = complete10 = complete20 = 0
    pending_count = partial_count = missing_count = 0

    grouped_returns: dict[tuple[str, str], list[dict[str, object]]] = {}

    for r in d2_rows:
        strategy_id = clean(r.get("strategy_id"))
        if strategy_id not in strategy_counts:
            continue
        strategy_counts[strategy_id] += 1

        ticker = clean(r.get("ticker")).upper()
        signal_date = clean(r.get("latest_price_date") or r.get("signal_date"))[:10]
        entry_price = to_float(r.get("latest_close"))
        entry_candidate = clean(r.get("entry_candidate_flag"))
        block_reason = clean(r.get("entry_block_reason"))
        inclusion = classify_signal_status(strategy_id, entry_candidate, block_reason)
        subgroup = "ALL"
        if inclusion == "INCLUDED_SIGNAL":
            subgroup = "CANDIDATE"
        elif inclusion == "BLOCKED_SIGNAL":
            subgroup = "BLOCKED"

        input_row = {
            "strategy_name": strategy_id,
            "ticker": ticker,
            "official_rank": clean(r.get("rank")),
            "signal_date": signal_date,
            "entry_reference_price": clean(r.get("latest_close")),
            "research_only": clean(r.get("research_only")),
            "trading_allowed": clean(r.get("trading_allowed")),
            "entry_candidate_flag": entry_candidate,
            "entry_block_reason": block_reason,
            "signal_inclusion_status": inclusion,
        }
        input_rows.append(input_row)

        price_path = root / PRICE_CACHE_DIR / f"{ticker}.csv"
        if not price_path.exists():
            fws = "PRICE_HISTORY_MISSING"
            missing_count += 1
            forward_row = {
                **input_row,
                "entry_convention": "SAME_DAY_CLOSE_PROXY",
                "available_forward_days": "0",
                "forward_5d_return_pct": "",
                "forward_10d_return_pct": "",
                "forward_20d_return_pct": "",
                "max_gain_20d_pct": "",
                "max_drawdown_20d_pct": "",
                "hit_5d": "",
                "hit_10d": "",
                "hit_20d": "",
                "forward_window_status": fws,
            }
            forward_rows.append(forward_row)
            if subgroup != "ALL":
                grouped_returns.setdefault((strategy_id, subgroup), []).append(forward_row)
            grouped_returns.setdefault((strategy_id, "ALL"), []).append(forward_row)
            continue

        dates, closes = parse_price_cache(price_path)
        if not signal_date or signal_date not in dates:
            fws = "ENTRY_DATE_NOT_FOUND"
            missing_count += 1
            forward_row = {
                **input_row,
                "entry_convention": "SAME_DAY_CLOSE_PROXY",
                "available_forward_days": "0",
                "forward_5d_return_pct": "",
                "forward_10d_return_pct": "",
                "forward_20d_return_pct": "",
                "max_gain_20d_pct": "",
                "max_drawdown_20d_pct": "",
                "hit_5d": "",
                "hit_10d": "",
                "hit_20d": "",
                "forward_window_status": fws,
            }
            forward_rows.append(forward_row)
            if subgroup != "ALL":
                grouped_returns.setdefault((strategy_id, subgroup), []).append(forward_row)
            grouped_returns.setdefault((strategy_id, "ALL"), []).append(forward_row)
            continue

        idx = dates.index(signal_date)
        base = entry_price if entry_price is not None else closes[idx]
        available_forward = max(0, len(closes) - idx - 1)

        r5 = pct(base, closes[idx + 5]) if idx + 5 < len(closes) else None
        r10 = pct(base, closes[idx + 10]) if idx + 10 < len(closes) else None
        r20 = pct(base, closes[idx + 20]) if idx + 20 < len(closes) else None
        mx_gain = None
        mx_dd = None
        if idx + 1 < len(closes):
            window = closes[idx + 1 : min(len(closes), idx + 21)]
            if window:
                mx_gain = pct(base, max(window))
                mx_dd = pct(base, min(window))

        hit5 = "TRUE" if r5 is not None and r5 > 0 else ("FALSE" if r5 is not None else "")
        hit10 = "TRUE" if r10 is not None and r10 > 0 else ("FALSE" if r10 is not None else "")
        hit20 = "TRUE" if r20 is not None and r20 > 0 else ("FALSE" if r20 is not None else "")

        if r20 is not None:
            complete20 += 1
            complete10 += 1
            complete5 += 1
            fws = "COMPLETE"
        elif r10 is not None:
            complete10 += 1
            complete5 += 1
            partial_count += 1
            fws = "PARTIAL"
        elif r5 is not None:
            complete5 += 1
            partial_count += 1
            fws = "PARTIAL"
        else:
            pending_count += 1
            fws = "PENDING_FUTURE_DATA"

        forward_row = {
            **input_row,
            "entry_convention": "SAME_DAY_CLOSE_PROXY",
            "available_forward_days": str(available_forward),
            "forward_5d_return_pct": fmt_num(r5),
            "forward_10d_return_pct": fmt_num(r10),
            "forward_20d_return_pct": fmt_num(r20),
            "max_gain_20d_pct": fmt_num(mx_gain),
            "max_drawdown_20d_pct": fmt_num(mx_dd),
            "hit_5d": hit5,
            "hit_10d": hit10,
            "hit_20d": hit20,
            "forward_window_status": fws,
        }
        forward_rows.append(forward_row)
        if subgroup != "ALL":
            grouped_returns.setdefault((strategy_id, subgroup), []).append(forward_row)
        grouped_returns.setdefault((strategy_id, "ALL"), []).append(forward_row)

    # strategy summary
    summary_rows: list[dict[str, object]] = []
    strategy_order = ["BASELINE_TOP20", "PULLBACK_10D_20D", "MOMENTUM_BREAKOUT"]
    for sid in strategy_order:
        for subgroup in ("ALL", "CANDIDATE", "BLOCKED"):
            rows = grouped_returns.get((sid, subgroup), [])
            if not rows:
                continue

            r5 = [to_float(x.get("forward_5d_return_pct")) for x in rows if to_float(x.get("forward_5d_return_pct")) is not None]
            r10 = [to_float(x.get("forward_10d_return_pct")) for x in rows if to_float(x.get("forward_10d_return_pct")) is not None]
            r20 = [to_float(x.get("forward_20d_return_pct")) for x in rows if to_float(x.get("forward_20d_return_pct")) is not None]
            mg = [to_float(x.get("max_gain_20d_pct")) for x in rows if to_float(x.get("max_gain_20d_pct")) is not None]
            md = [to_float(x.get("max_drawdown_20d_pct")) for x in rows if to_float(x.get("max_drawdown_20d_pct")) is not None]

            hit5 = [clean(x.get("hit_5d")) == "TRUE" for x in rows if clean(x.get("hit_5d")) in {"TRUE", "FALSE"}]
            hit10 = [clean(x.get("hit_10d")) == "TRUE" for x in rows if clean(x.get("hit_10d")) in {"TRUE", "FALSE"}]
            hit20 = [clean(x.get("hit_20d")) == "TRUE" for x in rows if clean(x.get("hit_20d")) in {"TRUE", "FALSE"}]

            interpretation = "INSUFFICIENT_SAMPLE" if len(rows) < 5 else "PRELIMINARY_SIGNAL_EVIDENCE"
            if sid == "BASELINE_TOP20":
                interpretation = "BASELINE_COMPARISON_ONLY"
            if len(r20) == 0:
                interpretation = "PENDING_FORWARD_DATA"

            summary_rows.append(
                {
                    "strategy_name": sid,
                    "signal_group": subgroup,
                    "signal_count": str(len(rows)),
                    "complete_5d_count": str(len(r5)),
                    "complete_10d_count": str(len(r10)),
                    "complete_20d_count": str(len(r20)),
                    "avg_5d_return_pct": fmt_num(mean([x for x in r5 if x is not None])),
                    "median_5d_return_pct": fmt_num(median([x for x in r5 if x is not None])),
                    "hit_rate_5d": fmt_num((sum(1 for x in hit5 if x) / len(hit5) * 100.0) if hit5 else None),
                    "avg_10d_return_pct": fmt_num(mean([x for x in r10 if x is not None])),
                    "median_10d_return_pct": fmt_num(median([x for x in r10 if x is not None])),
                    "hit_rate_10d": fmt_num((sum(1 for x in hit10 if x) / len(hit10) * 100.0) if hit10 else None),
                    "avg_20d_return_pct": fmt_num(mean([x for x in r20 if x is not None])),
                    "median_20d_return_pct": fmt_num(median([x for x in r20 if x is not None])),
                    "hit_rate_20d": fmt_num((sum(1 for x in hit20 if x) / len(hit20) * 100.0) if hit20 else None),
                    "avg_max_gain_20d_pct": fmt_num(mean([x for x in mg if x is not None])),
                    "avg_max_drawdown_20d_pct": fmt_num(mean([x for x in md if x is not None])),
                    "notes": "Signal-level forward returns only; no portfolio sizing/exit engine.",
                    "interpretation": interpretation,
                }
            )

    risk_rows = [
        {"risk_name": "survivorship_bias_risk", "risk_level": "HIGH", "evidence": "Current snapshot inputs may miss delisted constituents.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "TRUE"},
        {"risk_name": "current_constituent_bias_risk", "risk_level": "HIGH", "evidence": "Signals sourced from current Top20/ranked snapshots and current D-matrix.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "TRUE"},
        {"risk_name": "timestamp_alignment_risk", "risk_level": "MEDIUM", "evidence": "Signal timestamp vs executable next-session price convention not fully modeled.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "TRUE"},
        {"risk_name": "same_day_close_entry_proxy_risk", "risk_level": "MEDIUM", "evidence": "Entry convention uses SAME_DAY_CLOSE_PROXY where next-open is unavailable.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "TRUE"},
        {"risk_name": "delisted_missing_data_risk", "risk_level": "HIGH", "evidence": "Local cache coverage may not include all delisted histories needed for robust historical replay.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "TRUE"},
        {"risk_name": "sample_size_risk", "risk_level": "MEDIUM", "evidence": "Single signal-date cohort; limited sample for strategy-level inference.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "TRUE"},
        {"risk_name": "overlapping_signal_risk", "risk_level": "LOW", "evidence": "Same ticker appears in multiple strategy cohorts on same date.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "FALSE"},
        {"risk_name": "no_portfolio_position_sizing_risk", "risk_level": "HIGH", "evidence": "Harness does not model capital allocation/position sizing.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "TRUE"},
        {"risk_name": "no_exit_rule_risk", "risk_level": "HIGH", "evidence": "No explicit exit matrix/holding policy implementation in this layer.", "mitigation_required_before_portfolio_backtest": "TRUE", "mitigation_required_before_official_promotion": "TRUE"},
        {"risk_name": "research_only_boundary", "risk_level": "LOW", "evidence": "All D0/D1/D2 rows remain research_only TRUE and trading_allowed FALSE.", "mitigation_required_before_portfolio_backtest": "FALSE", "mitigation_required_before_official_promotion": "FALSE"},
    ]

    lim_rows = [
        {"limitation": "Signal-level only; not portfolio-level performance."},
        {"limitation": "No equity curve or portfolio CAGR/Sharpe/Sortino/max drawdown."},
        {"limitation": "No position sizing, no transaction costs/slippage."},
        {"limitation": "No sell/exit rules or order execution logic."},
        {"limitation": "Entry convention may use SAME_DAY_CLOSE_PROXY."},
        {"limitation": "Current snapshot inputs can introduce survivorship/current-constituent bias."},
        {"limitation": "Results are research-only and not trading advice."},
        {"limitation": "No official ranking/weight changes should be made based on this alone."},
    ]

    status = "FAIL"
    signal_level_status = "FAIL"
    if gate_ok:
        if complete20 > 0:
            status = "PASS"
            signal_level_status = "READY"
        elif complete10 > 0 or complete5 > 0:
            status = "WARN"
            signal_level_status = "PARTIAL"
        else:
            status = "WARN"
            signal_level_status = "WARN"

    if not gate_ok:
        status = "FAIL"
        signal_level_status = "FAIL"

    high_risk = sum(1 for x in risk_rows if x["risk_level"] == "HIGH")
    med_risk = sum(1 for x in risk_rows if x["risk_level"] == "MEDIUM")
    low_risk = sum(1 for x in risk_rows if x["risk_level"] == "LOW")

    next_step = "formal review V18.52B"
    if not gate_ok:
        next_step = "fix input mapping/source gates then rerun V18.52B"
    elif signal_level_status in {"WARN", "PARTIAL"}:
        next_step = "formal review V18.52B"

    input_fields = [
        "strategy_name","ticker","official_rank","signal_date","entry_reference_price","research_only","trading_allowed","entry_candidate_flag","entry_block_reason","signal_inclusion_status"
    ]
    forward_fields = input_fields + [
        "entry_convention","available_forward_days","forward_5d_return_pct","forward_10d_return_pct","forward_20d_return_pct",
        "max_gain_20d_pct","max_drawdown_20d_pct","hit_5d","hit_10d","hit_20d","forward_window_status"
    ]
    summary_fields = [
        "strategy_name","signal_group","signal_count","complete_5d_count","complete_10d_count","complete_20d_count",
        "avg_5d_return_pct","median_5d_return_pct","hit_rate_5d",
        "avg_10d_return_pct","median_10d_return_pct","hit_rate_10d",
        "avg_20d_return_pct","median_20d_return_pct","hit_rate_20d",
        "avg_max_gain_20d_pct","avg_max_drawdown_20d_pct","notes","interpretation"
    ]
    risk_fields = [
        "risk_name","risk_level","evidence","mitigation_required_before_portfolio_backtest","mitigation_required_before_official_promotion"
    ]
    limit_fields = ["limitation"]

    write_csv(root / OUT_INPUTS, input_rows, input_fields)
    write_csv(root / OUT_FORWARD, forward_rows, forward_fields)
    write_csv(root / OUT_SUMMARY, summary_rows, summary_fields)
    write_csv(root / OUT_RISK, risk_rows, risk_fields)
    write_csv(root / OUT_LIMIT, lim_rows, limit_fields)

    report = "\n".join(
        [
            f"# {PATCH_VERSION} Signal-Level Backtest Harness",
            "",
            f"- STATUS: `{status}`",
            "- Reporting-only, research-only signal-level harness.",
            "- No portfolio backtest, no equity curve, no official trading claims.",
            "- Entry convention: `SAME_DAY_CLOSE_PROXY` unless richer execution data is available.",
            "",
            "## Source Gates",
            f"- SOURCE_GATE_OK: `{bool_text(source_gate_ok)}`",
            f"- V18_52A_SOURCE_OK: `{bool_text(v52a_ok)}`",
            f"- V18_36A_SIGNAL_TRACKING_OK: `{bool_text(s36_ok)}`",
            f"- D1_SOURCE_OK: `{bool_text(d1_ok)}`",
            f"- D2_SOURCE_OK: `{bool_text(d2_ok)}`",
            "",
            "## Signal Cohorts",
            f"- BASELINE_TOP20 rows: `{strategy_counts['BASELINE_TOP20']}`",
            f"- PULLBACK_10D_20D rows: `{strategy_counts['PULLBACK_10D_20D']}`",
            f"- MOMENTUM_BREAKOUT rows: `{strategy_counts['MOMENTUM_BREAKOUT']}`",
            f"- Total rows: `{len(input_rows)}`",
            "",
            "## Forward Coverage",
            f"- 5D complete: `{complete5}`",
            f"- 10D complete: `{complete10}`",
            f"- 20D complete: `{complete20}`",
            f"- Partial windows: `{partial_count}`",
            f"- Pending windows: `{pending_count}`",
            f"- Missing windows: `{missing_count}`",
            "",
            "## Caveats",
            "- Survivorship/current-constituent/timestamp/delisted risks are retained.",
            "- D1/D2 remain research-only and are not official ranking factors.",
            "- Results are preliminary and not trading advice.",
            "",
            "## Next",
            f"- `{next_step}`",
        ]
    ) + "\n"
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_CURRENT_REPORT, report)

    read_first_lines = [
        f"STATUS: {status}",
        f"PATCH_VERSION: {PATCH_VERSION}",
        f"PATCH_NAME: {PATCH_NAME}",
        "REPORTING_ONLY: TRUE",
        "SIGNAL_LEVEL_BACKTEST_CREATED: TRUE",
        "PORTFOLIO_BACKTEST_CREATED: FALSE",
        "EQUITY_CURVE_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "FACTOR_WEIGHTS_CHANGED: FALSE",
        "TOP20_ALIAS_WRITTEN: FALSE",
        "CURRENT_RANKED_ALIAS_WRITTEN: FALSE",
        "ACTION_PACKET_CHANGED: FALSE",
        "TRADING_EXECUTION_ALLOWED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "AUTO_TRADE: DISABLED",
        "AUTO_SELL: DISABLED",
        f"SOURCE_GATE_OK: {bool_text(source_gate_ok)}",
        f"V18_52A_SOURCE_OK: {bool_text(v52a_ok)}",
        f"V18_36A_SIGNAL_TRACKING_OK: {bool_text(s36_ok)}",
        f"D1_SOURCE_OK: {bool_text(d1_ok)}",
        f"D2_SOURCE_OK: {bool_text(d2_ok)}",
        "STRATEGY_COUNT: 3",
        f"TOTAL_SIGNAL_ROWS: {len(input_rows)}",
        f"BASELINE_SIGNAL_ROWS: {strategy_counts['BASELINE_TOP20']}",
        f"PULLBACK_SIGNAL_ROWS: {strategy_counts['PULLBACK_10D_20D']}",
        f"MOMENTUM_SIGNAL_ROWS: {strategy_counts['MOMENTUM_BREAKOUT']}",
        f"FORWARD_5D_COMPLETE_COUNT: {complete5}",
        f"FORWARD_10D_COMPLETE_COUNT: {complete10}",
        f"FORWARD_20D_COMPLETE_COUNT: {complete20}",
        f"SIGNAL_LEVEL_STATUS: {signal_level_status}",
        "PORTFOLIO_BACKTEST_READINESS: NOT_READY",
        f"HIGH_RISK_WARNING_COUNT: {high_risk}",
        f"MEDIUM_RISK_WARNING_COUNT: {med_risk}",
        f"LOW_RISK_WARNING_COUNT: {low_risk}",
        f"FINAL_NEXT_STEP: {next_step}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(read_first_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_GATE_OK: {bool_text(source_gate_ok)}")
    print(f"V18_52A_SOURCE_OK: {bool_text(v52a_ok)}")
    print(f"D1_SOURCE_OK: {bool_text(d1_ok)}")
    print(f"D2_SOURCE_OK: {bool_text(d2_ok)}")
    print(f"TOTAL_SIGNAL_ROWS: {len(input_rows)}")
    print(f"FORWARD_20D_COMPLETE_COUNT: {complete20}")
    return 0 if status in {"PASS", "WARN"} else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="V18.52B signal-level backtest harness (reporting-only).")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
