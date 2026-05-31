from __future__ import annotations

import argparse
import csv
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18.52A-R1"
PATCH_NAME = "SIGNAL_TRACKING_DETECTION_FIX"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ51A = "outputs/v18/ops/V18_51A_READ_FIRST.txt"
READ51B = "outputs/v18/ops/V18_51B_READ_FIRST.txt"
READ50D1 = "outputs/v18/ops/V18_50D1_READ_FIRST.txt"
READ50D2 = "outputs/v18/ops/V18_50D2_READ_FIRST.txt"
READ36A = "outputs/v18/ops/V18_36A_READ_FIRST.txt"
CURRENT_TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
CURRENT_RANKED = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
D1_MATRIX = "outputs/v18/strategy_research/V18_50D1_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
D2_MATRIX = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
PAPER_TRADING_DIR = "outputs/v18/paper_trading"
PRICE_CACHE_DIR = "state/v18/price_cache"

OUT_SUMMARY = "outputs/v18/backtest/V18_52A_BACKTEST_READINESS_SUMMARY.csv"
OUT_PRICE = "outputs/v18/backtest/V18_52A_PRICE_HISTORY_COVERAGE_AUDIT.csv"
OUT_SIGNAL_CONT = "outputs/v18/backtest/V18_52A_SIGNAL_LEDGER_CONTINUITY_AUDIT.csv"
OUT_STRATEGY_INPUT = "outputs/v18/backtest/V18_52A_STRATEGY_SIGNAL_BACKTEST_INPUT_AUDIT.csv"
OUT_BIAS = "outputs/v18/backtest/V18_52A_BIAS_RISK_AUDIT.csv"
OUT_REPORT = "outputs/v18/read_center/V18_52A_BACKTEST_READINESS_AUDIT_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_BACKTEST_READINESS_AUDIT.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_52A_READ_FIRST.txt"

PRICE_FIELDS = [
    "ticker",
    "price_cache_found",
    "row_count",
    "earliest_price_date",
    "latest_price_date",
    "has_required_5d_forward_window",
    "has_required_10d_forward_window",
    "has_required_20d_forward_window",
    "has_min_history_for_ma10",
    "has_min_history_for_ma20",
    "has_min_history_for_momentum",
    "missing_or_stale_reason",
    "readiness_status",
]

SIGNAL_CONT_FIELDS = [
    "V18_36A_READ_FIRST_FOUND",
    "PAPER_TRADING_DIR_FOUND",
    "latest_file_mtime",
    "latest_signal_date",
    "freeze_count",
    "forward_return_rows",
    "ledger_rows",
    "currently_refreshed_by_default",
    "continuity_status",
]

STRATEGY_INPUT_FIELDS = [
    "d1_matrix_exists",
    "d2_matrix_exists",
    "d1_read_first_pass",
    "d2_read_first_pass",
    "d2_lineage_uses_d1_matrix",
    "baseline_top20_rows",
    "pullback_10d_20d_rows",
    "momentum_breakout_rows",
    "research_only_flags_ok",
    "trading_allowed_flags_ok",
    "entry_date_field_usable",
    "entry_reference_price_available",
    "ticker_to_price_cache_mappable",
    "forward_window_calculation_readiness",
    "strategy_input_readiness",
]

BIAS_FIELDS = [
    "risk_name",
    "risk_level",
    "evidence",
    "mitigation_required_before_backtest",
    "suggested_mitigation",
]

SUMMARY_FIELDS = [
    "overall_status",
    "portfolio_backtest_status",
    "reason",
    "blockers",
    "non_blocking_warnings",
    "recommended_next_step",
]

READ_FIRST_ORDER = [
    "STATUS",
    "PATCH_VERSION",
    "PATCH_NAME",
    "REPORTING_ONLY",
    "BACKTEST_ENGINE_CREATED",
    "PORTFOLIO_BACKTEST_CREATED",
    "OFFICIAL_RANKING_CHANGED",
    "FACTOR_WEIGHTS_CHANGED",
    "TOP20_ALIAS_WRITTEN",
    "CURRENT_RANKED_ALIAS_WRITTEN",
    "ACTION_PACKET_CHANGED",
    "TRADING_EXECUTION_ALLOWED",
    "BROKER_API_USED",
    "ORDER_EXECUTION_USED",
    "AUTO_TRADE",
    "AUTO_SELL",
    "SOURCE_GATE_OK",
    "V18_51A_SOURCE_OK",
    "V18_51B_SOURCE_OK",
    "CURRENT_TOP20_FOUND",
    "CURRENT_RANKED_FOUND",
    "CURRENT_TOP20_ROW_COUNT",
    "CURRENT_RANKED_ROW_COUNT",
    "D1_SOURCE_OK",
    "D2_SOURCE_OK",
    "V18_36A_SIGNAL_TRACKING_STATUS",
    "PRICE_HISTORY_TOP20_READY_COUNT",
    "PRICE_HISTORY_TOP20_PARTIAL_COUNT",
    "PRICE_HISTORY_TOP20_NOT_READY_COUNT",
    "D1_D2_SIGNAL_INPUT_READINESS",
    "SIGNAL_LEVEL_BACKTEST_READINESS",
    "PORTFOLIO_BACKTEST_READINESS",
    "HIGH_BIAS_RISK_COUNT",
    "MEDIUM_BIAS_RISK_COUNT",
    "LOW_BIAS_RISK_COUNT",
    "FINAL_NEXT_STEP",
]


def clean(v: object) -> str:
    return str(v or "").strip()


def to_int(v: object) -> int:
    try:
        return int(float(clean(v)))
    except Exception:
        return 0


def to_date_str(v: object) -> str:
    t = clean(v)
    if not t:
        return ""
    return t[:10]


def bool_text(v: bool) -> str:
    return "TRUE" if v else "FALSE"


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


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def sorted_ranked(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return sorted(rows, key=lambda r: (to_int(r.get("rank")) or 10**9, clean(r.get("ticker")).upper()))


def top20_consistent(top20: list[dict[str, str]], ranked: list[dict[str, str]]) -> bool:
    if not top20 or not ranked:
        return False
    a = [clean(r.get("ticker")).upper() for r in sorted_ranked(top20)]
    b = [clean(r.get("ticker")).upper() for r in sorted_ranked(ranked)[: len(top20)]]
    return a == b


def parse_price_cache(path: Path) -> tuple[int, str, str]:
    rows, _ = read_csv(path)
    if not rows:
        return 0, "", ""
    dates = sorted(
        {
            to_date_str(r.get("date") or r.get("price_date"))
            for r in rows
            if clean(r.get("date") or r.get("price_date"))
        }
    )
    dates = [d for d in dates if d]
    if not dates:
        return len(rows), "", ""
    return len(rows), dates[0], dates[-1]


def continuity_status_from_36a(found_read: bool, found_dir: bool, latest_mtime: str, read36a: dict[str, str], forward_rows: int, ledger_rows: int) -> str:
    if not found_read and not found_dir:
        return "SIGNAL_TRACKING_MISSING"

    refreshed = clean(read36a.get("SIGNAL_TRACKING_REFRESHED")).upper() == "TRUE"
    workflow_ok = clean(read36a.get("CURRENT_WORKFLOW_REFRESH_OK")).upper() == "TRUE"
    source_ok = clean(read36a.get("SOURCE_GATE_OK")).upper() == "TRUE"
    has_refresh_time = bool(clean(read36a.get("LATEST_REFRESH_TIME")))
    if (
        found_read
        and found_dir
        and latest_mtime
        and refreshed
        and workflow_ok
        and source_ok
        and has_refresh_time
        and forward_rows > 0
        and ledger_rows > 0
    ):
        return "SIGNAL_TRACKING_REFRESHED_BY_OPTIONAL_WORKFLOW"

    if found_read and found_dir and latest_mtime:
        return "SIGNAL_TRACKING_PRESENT_BUT_NOT_CURRENTLY_REFRESHED"
    return "SIGNAL_TRACKING_INCONCLUSIVE"


def run(root: Path) -> int:
    read50b = read_kv(root / READ50B)
    read51a = read_kv(root / READ51A)
    read51b = read_kv(root / READ51B)
    read50d1 = read_kv(root / READ50D1)
    read50d2 = read_kv(root / READ50D2)
    read36a = read_kv(root / READ36A)
    top20_rows, _ = read_csv(root / CURRENT_TOP20)
    ranked_rows, _ = read_csv(root / CURRENT_RANKED)
    d1_rows, _ = read_csv(root / D1_MATRIX)
    d2_rows, _ = read_csv(root / D2_MATRIX)

    source_gate_ok = (
        read50b.get("STATUS") == "PASS"
        and read50b.get("PATCH_VERSION") == "V18.50B-R2"
        and read50b.get("SOLE_WRITER_AUDIT_OK") == "TRUE"
        and read50b.get("CURRENT_TOP20_WRITE_ALLOWED") == "TRUE"
    )
    v51a_ok = read51a.get("STATUS") == "PASS" and read51a.get("PATCH_VERSION") == "V18.51A"
    v51b_ok = read51b.get("STATUS") == "PASS" and read51b.get("PATCH_VERSION") == "V18.51B"
    d1_ok = read50d1.get("STATUS") == "PASS" and read50d1.get("PATCH_VERSION") == "V18.50D-1-R1"
    d2_ok = read50d2.get("STATUS") == "PASS" and read50d2.get("PATCH_VERSION", "").startswith("V18.50D-2")
    top20_found = bool(top20_rows)
    ranked_found = bool(ranked_rows)
    top20_count_ok = len(top20_rows) == 20
    chain_ok = top20_consistent(top20_rows, ranked_rows)
    gate_ok = source_gate_ok and v51a_ok and v51b_ok and top20_found and ranked_found and top20_count_ok and chain_ok and d1_ok and d2_ok

    # A) price coverage audit for Top20
    price_rows: list[dict[str, str]] = []
    ready = partial = not_ready = 0
    for r in sorted_ranked(top20_rows):
        t = clean(r.get("ticker")).upper()
        lp = to_date_str(r.get("latest_price_date"))
        p = root / PRICE_CACHE_DIR / f"{t}.csv"
        found = p.exists()
        row_count = 0
        earliest = latest = ""
        if found:
            row_count, earliest, latest = parse_price_cache(p)
        has5 = has10 = has20 = "UNKNOWN"
        if found and row_count > 0 and lp and latest:
            has5 = bool_text(latest >= lp)
            has10 = bool_text(latest >= lp)
            has20 = bool_text(latest >= lp)
        ma10 = bool_text(row_count >= 10)
        ma20 = bool_text(row_count >= 20)
        mom = bool_text(row_count >= 50)
        reason = ""
        status = "UNKNOWN"
        if not found:
            reason = "PRICE_CACHE_MISSING"
            status = "NOT_READY"
        elif row_count < 20:
            reason = "INSUFFICIENT_HISTORY_LT20"
            status = "NOT_READY"
        elif row_count < 50:
            reason = "MOMENTUM_HISTORY_PARTIAL_LT50"
            status = "PARTIAL"
        else:
            status = "READY"
        if status == "READY":
            ready += 1
        elif status == "PARTIAL":
            partial += 1
        elif status == "NOT_READY":
            not_ready += 1
        price_rows.append(
            {
                "ticker": t,
                "price_cache_found": bool_text(found),
                "row_count": str(row_count),
                "earliest_price_date": earliest,
                "latest_price_date": latest,
                "has_required_5d_forward_window": has5,
                "has_required_10d_forward_window": has10,
                "has_required_20d_forward_window": has20,
                "has_min_history_for_ma10": ma10,
                "has_min_history_for_ma20": ma20,
                "has_min_history_for_momentum": mom,
                "missing_or_stale_reason": reason,
                "readiness_status": status,
            }
        )

    # B) V18.36A continuity
    read36a_found = (root / READ36A).exists()
    paper_dir = root / PAPER_TRADING_DIR
    paper_dir_found = paper_dir.exists()
    latest_mtime = ""
    forward_rows = 0
    ledger_rows = 0
    if paper_dir_found:
        files = [x for x in paper_dir.glob("*.csv") if x.is_file()]
        if files:
            newest = max(files, key=lambda x: x.stat().st_mtime)
            latest_mtime = datetime.fromtimestamp(newest.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    fwd_path = paper_dir / "V18_36A_PAPER_FORWARD_RETURNS.csv"
    led_path = paper_dir / "V18_36A_PAPER_TRADING_LEDGER_PREVIEW.csv"
    if fwd_path.exists():
        fwd, _ = read_csv(fwd_path)
        forward_rows = len(fwd)
    if led_path.exists():
        led, _ = read_csv(led_path)
        ledger_rows = len(led)
    continuity = continuity_status_from_36a(read36a_found, paper_dir_found, latest_mtime, read36a, forward_rows, ledger_rows)
    signal_cont_row = {
        "V18_36A_READ_FIRST_FOUND": bool_text(read36a_found),
        "PAPER_TRADING_DIR_FOUND": bool_text(paper_dir_found),
        "latest_file_mtime": latest_mtime,
        "latest_signal_date": clean(read36a.get("LATEST_SIGNAL_DATE")),
        "freeze_count": clean(read36a.get("LATEST_FREEZE_COUNT")),
        "forward_return_rows": str(forward_rows),
        "ledger_rows": str(ledger_rows),
        "currently_refreshed_by_default": "FALSE",
        "continuity_status": continuity,
    }

    # C) D1/D2 signal input readiness
    d1_exist = bool(d1_rows)
    d2_exist = bool(d2_rows)
    d2_lineage = read50d2.get("PRIOR_D1_MATRIX_USED") == "TRUE"
    base_cnt = len([x for x in d2_rows if clean(x.get("strategy_id")) == "BASELINE_TOP20"])
    pull_cnt = len([x for x in d2_rows if clean(x.get("strategy_id")) == "PULLBACK_10D_20D"])
    mom_cnt = len([x for x in d2_rows if clean(x.get("strategy_id")) == "MOMENTUM_BREAKOUT"])
    ro_ok = all(clean(x.get("research_only")).upper() == "TRUE" for x in d2_rows) if d2_rows else False
    ta_ok = all(clean(x.get("trading_allowed")).upper() == "FALSE" for x in d2_rows) if d2_rows else False
    entry_date_usable = bool(any(clean(x.get("latest_price_date")) for x in d2_rows))
    entry_price_usable = bool(any(clean(x.get("latest_close")) for x in d2_rows))
    ticker_mappable = bool(all((root / PRICE_CACHE_DIR / f"{clean(x.get('ticker')).upper()}.csv").exists() for x in d2_rows[:20])) if d2_rows else False
    if ready == 20:
        fw_ready = "YES"
    elif ready + partial >= 10:
        fw_ready = "PARTIAL"
    elif not_ready >= 10:
        fw_ready = "NO"
    else:
        fw_ready = "PENDING_FUTURE_DATA"
    strategy_ready = "READY_FOR_SIGNAL_LEVEL_BACKTEST" if (d1_exist and d2_exist and d1_ok and d2_ok and ro_ok and ta_ok and entry_date_usable and entry_price_usable and fw_ready in {"YES", "PARTIAL"}) else "PARTIAL_READY"
    strategy_row = {
        "d1_matrix_exists": bool_text(d1_exist),
        "d2_matrix_exists": bool_text(d2_exist),
        "d1_read_first_pass": bool_text(d1_ok),
        "d2_read_first_pass": bool_text(d2_ok),
        "d2_lineage_uses_d1_matrix": bool_text(d2_lineage),
        "baseline_top20_rows": str(base_cnt),
        "pullback_10d_20d_rows": str(pull_cnt),
        "momentum_breakout_rows": str(mom_cnt),
        "research_only_flags_ok": bool_text(ro_ok),
        "trading_allowed_flags_ok": bool_text(ta_ok),
        "entry_date_field_usable": bool_text(entry_date_usable),
        "entry_reference_price_available": bool_text(entry_price_usable),
        "ticker_to_price_cache_mappable": bool_text(ticker_mappable),
        "forward_window_calculation_readiness": fw_ready,
        "strategy_input_readiness": strategy_ready,
    }

    # D) bias risks
    bias_rows = [
        {
            "risk_name": "look_ahead_bias_risk",
            "risk_level": "MEDIUM",
            "evidence": "Signal matrices use current snapshots; future windows not executed in audit.",
            "mitigation_required_before_backtest": "TRUE",
            "suggested_mitigation": "Freeze signal date and enforce post-signal price slicing.",
        },
        {
            "risk_name": "survivorship_bias_risk",
            "risk_level": "HIGH",
            "evidence": "Current ranked/top20 snapshots may omit delisted historical constituents.",
            "mitigation_required_before_backtest": "TRUE",
            "suggested_mitigation": "Use historical signal freeze ledger / point-in-time universe snapshots.",
        },
        {
            "risk_name": "current_constituent_bias_risk",
            "risk_level": "HIGH",
            "evidence": "Audit input is current constituent set (Top20/current ranked).",
            "mitigation_required_before_backtest": "TRUE",
            "suggested_mitigation": "Backtest on dated signal ledger, not current-only constituents.",
        },
        {
            "risk_name": "stale_price_risk",
            "risk_level": "LOW" if ready >= 15 else "MEDIUM",
            "evidence": f"Top20 price cache readiness READY={ready}, PARTIAL={partial}, NOT_READY={not_ready}.",
            "mitigation_required_before_backtest": "TRUE" if not_ready > 0 else "FALSE",
            "suggested_mitigation": "Fill missing/stale local cache before backtest harness.",
        },
        {
            "risk_name": "delisted_missing_data_risk",
            "risk_level": "HIGH",
            "evidence": "No explicit delisted replay in current-only audit layer.",
            "mitigation_required_before_backtest": "TRUE",
            "suggested_mitigation": "Integrate delisted symbol coverage in historical dataset.",
        },
        {
            "risk_name": "timestamp_alignment_risk",
            "risk_level": "MEDIUM",
            "evidence": "Signal date vs executable entry timestamp not yet standardized.",
            "mitigation_required_before_backtest": "TRUE",
            "suggested_mitigation": "Define signal-after-close and next-bar entry convention.",
        },
        {
            "risk_name": "signal_after_close_vs_entry_price_risk",
            "risk_level": "MEDIUM",
            "evidence": "Entry execution price convention not fixed in this audit.",
            "mitigation_required_before_backtest": "TRUE",
            "suggested_mitigation": "Lock entry price rule (next-open/next-close).",
        },
        {
            "risk_name": "formula_reconstruction_risk",
            "risk_level": "MEDIUM",
            "evidence": "V18.51A/51B report insufficient exact formula evidence.",
            "mitigation_required_before_backtest": "FALSE",
            "suggested_mitigation": "Signal-level backtest can proceed without formula reconstruction.",
        },
        {
            "risk_name": "action_packet_metadata_noise_risk",
            "risk_level": "LOW",
            "evidence": "Known run_date metadata regeneration noise only.",
            "mitigation_required_before_backtest": "FALSE",
            "suggested_mitigation": "Use semantic field comparison where action packet involved.",
        },
        {
            "risk_name": "strategy_research_only_boundary_risk",
            "risk_level": "LOW",
            "evidence": "D1/D2 remain research_only TRUE and trading_allowed FALSE.",
            "mitigation_required_before_backtest": "FALSE",
            "suggested_mitigation": "Keep read-only boundary in all backtest harness stages.",
        },
    ]

    # E) readiness summary
    high_count = len([x for x in bias_rows if x["risk_level"] == "HIGH"])
    med_count = len([x for x in bias_rows if x["risk_level"] == "MEDIUM"])
    low_count = len([x for x in bias_rows if x["risk_level"] == "LOW"])

    if not gate_ok:
        overall = "NOT_READY"
        sig_level = "NOT_READY"
        portfolio = "NOT_READY"
        reason = "SOURCE_GATES_NOT_READY"
        blockers = "V18_50B_OR_51A_OR_51B_OR_D1_D2_OR_TOP20_CHAIN_NOT_READY"
        warnings = continuity
        next_step = "FIX_SOURCE_GATES_THEN_RERUN_V18_52A"
        status = "FAIL"
    else:
        portfolio = "NOT_READY"
        if strategy_ready == "READY_FOR_SIGNAL_LEVEL_BACKTEST" and high_count <= 2:
            overall = "READY_FOR_SIGNAL_LEVEL_BACKTEST"
            sig_level = "READY_FOR_SIGNAL_LEVEL_BACKTEST"
            status = "PASS"
            reason = "SIGNAL_INPUTS_AND_PRICE_COVERAGE_SUFFICIENT_FOR_SIGNAL_LEVEL"
            blockers = "PORTFOLIO_RULES_NOT_IMPLEMENTED"
            warnings = continuity
            next_step = "V18.52B Signal-Level Backtest Harness"
        else:
            overall = "PARTIAL_READY"
            sig_level = "PARTIAL_READY"
            status = "WARN"
            reason = "SIGNAL_INPUTS_PRESENT_BUT_BIAS_OR_COVERAGE_LIMITATIONS_REMAIN"
            blockers = "CURRENT_CONSTITUENT_BIAS_OR_PRICE_COVERAGE_OR_TIMESTAMP_ALIGNMENT"
            warnings = continuity
            if continuity == "SIGNAL_TRACKING_PRESENT_BUT_NOT_CURRENTLY_REFRESHED":
                next_step = "REFRESH_V18_36A_SIGNAL_TRACKING"
            elif not_ready > 0:
                next_step = "FIX_PRICE_HISTORY_COVERAGE"
            else:
                next_step = "V18.52B Signal-Level Backtest Harness"

    summary_row = {
        "overall_status": overall,
        "portfolio_backtest_status": portfolio,
        "reason": reason,
        "blockers": blockers,
        "non_blocking_warnings": warnings,
        "recommended_next_step": next_step,
    }

    # write outputs
    write_csv(root / OUT_PRICE, price_rows, PRICE_FIELDS)
    write_csv(root / OUT_SIGNAL_CONT, [signal_cont_row], SIGNAL_CONT_FIELDS)
    write_csv(root / OUT_STRATEGY_INPUT, [strategy_row], STRATEGY_INPUT_FIELDS)
    write_csv(root / OUT_BIAS, bias_rows, BIAS_FIELDS)
    write_csv(root / OUT_SUMMARY, [summary_row], SUMMARY_FIELDS)

    report = "\n".join(
        [
            f"# {PATCH_VERSION} Backtest Readiness Audit",
            "",
            f"- STATUS: `{status}`",
            "- Reporting-only readiness audit. No backtest engine is created.",
            "- No performance claims are made.",
            "- Signal-level readiness and portfolio-level readiness are separated.",
            "",
            "## Source Gates",
            f"- SOURCE_GATE_OK: `{bool_text(source_gate_ok)}`",
            f"- V18_51A_SOURCE_OK: `{bool_text(v51a_ok)}`",
            f"- V18_51B_SOURCE_OK: `{bool_text(v51b_ok)}`",
            f"- CURRENT_TOP20_FOUND: `{bool_text(top20_found)}` (rows `{len(top20_rows)}`)",
            f"- CURRENT_RANKED_FOUND: `{bool_text(ranked_found)}` (rows `{len(ranked_rows)}`)",
            "",
            "## Price Coverage (Top20)",
            f"- READY: `{ready}`",
            f"- PARTIAL: `{partial}`",
            f"- NOT_READY: `{not_ready}`",
            "",
            "## V18.36A Continuity",
            f"- STATUS: `{continuity}`",
            f"- latest_file_mtime: `{latest_mtime}`",
            "",
            "## Strategy Input Readiness",
            f"- D1_D2_SIGNAL_INPUT_READINESS: `{strategy_ready}`",
            f"- forward_window_calculation_readiness: `{fw_ready}`",
            "",
            "## Bias Risks",
            f"- HIGH: `{high_count}`",
            f"- MEDIUM: `{med_count}`",
            f"- LOW: `{low_count}`",
            "- Explicitly flagged: look-ahead, survivorship/current-constituent, stale-price, timestamp alignment, formula reconstruction.",
            "",
            "## Next",
            f"- `{next_step}`",
        ]
    ) + "\n"
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_CURRENT_REPORT, report)

    values = {
        "STATUS": status,
        "PATCH_VERSION": PATCH_VERSION,
        "PATCH_NAME": PATCH_NAME,
        "REPORTING_ONLY": "TRUE",
        "BACKTEST_ENGINE_CREATED": "FALSE",
        "PORTFOLIO_BACKTEST_CREATED": "FALSE",
        "OFFICIAL_RANKING_CHANGED": "FALSE",
        "FACTOR_WEIGHTS_CHANGED": "FALSE",
        "TOP20_ALIAS_WRITTEN": "FALSE",
        "CURRENT_RANKED_ALIAS_WRITTEN": "FALSE",
        "ACTION_PACKET_CHANGED": "FALSE",
        "TRADING_EXECUTION_ALLOWED": "FALSE",
        "BROKER_API_USED": "FALSE",
        "ORDER_EXECUTION_USED": "FALSE",
        "AUTO_TRADE": "DISABLED",
        "AUTO_SELL": "DISABLED",
        "SOURCE_GATE_OK": bool_text(source_gate_ok),
        "V18_51A_SOURCE_OK": bool_text(v51a_ok),
        "V18_51B_SOURCE_OK": bool_text(v51b_ok),
        "CURRENT_TOP20_FOUND": bool_text(top20_found),
        "CURRENT_RANKED_FOUND": bool_text(ranked_found),
        "CURRENT_TOP20_ROW_COUNT": str(len(top20_rows)),
        "CURRENT_RANKED_ROW_COUNT": str(len(ranked_rows)),
        "D1_SOURCE_OK": bool_text(d1_ok),
        "D2_SOURCE_OK": bool_text(d2_ok),
        "V18_36A_SIGNAL_TRACKING_STATUS": continuity,
        "PRICE_HISTORY_TOP20_READY_COUNT": str(ready),
        "PRICE_HISTORY_TOP20_PARTIAL_COUNT": str(partial),
        "PRICE_HISTORY_TOP20_NOT_READY_COUNT": str(not_ready),
        "D1_D2_SIGNAL_INPUT_READINESS": strategy_ready,
        "SIGNAL_LEVEL_BACKTEST_READINESS": sig_level,
        "PORTFOLIO_BACKTEST_READINESS": portfolio,
        "HIGH_BIAS_RISK_COUNT": str(high_count),
        "MEDIUM_BIAS_RISK_COUNT": str(med_count),
        "LOW_BIAS_RISK_COUNT": str(low_count),
        "FINAL_NEXT_STEP": next_step,
    }
    write_text(root / OUT_READ_FIRST, "\n".join(f"{k}: {values.get(k, '')}" for k in READ_FIRST_ORDER) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_GATE_OK: {values['SOURCE_GATE_OK']}")
    print(f"V18_51A_SOURCE_OK: {values['V18_51A_SOURCE_OK']}")
    print(f"V18_51B_SOURCE_OK: {values['V18_51B_SOURCE_OK']}")
    print(f"SIGNAL_LEVEL_BACKTEST_READINESS: {values['SIGNAL_LEVEL_BACKTEST_READINESS']}")
    print(f"PORTFOLIO_BACKTEST_READINESS: {values['PORTFOLIO_BACKTEST_READINESS']}")
    return 0 if status in {"PASS", "WARN"} else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="V18.52A backtest readiness audit (reporting-only).")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
