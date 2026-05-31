from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18.53C"
PATCH_NAME = "EXIT_STRATEGY_MATRIX_V0"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ52B = "outputs/v18/ops/V18_52B_READ_FIRST.txt"
READ53A = "outputs/v18/ops/V18_53A_READ_FIRST.txt"
READ53B = "outputs/v18/ops/V18_53B_READ_FIRST.txt"
TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
RANKED = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
MATRIX53B = "outputs/v18/decision_research/V18_53B_TRADING_DECISION_MATRIX.csv"
BLUEPRINT53A = "outputs/v18/decision_research/V18_53A_EXIT_RULE_BLUEPRINT.csv"
D2_MATRIX = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
BT52B_LIMIT = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_LIMITATIONS.csv"

POS_PREVIEW = "outputs/v18/paper_trading/V18_36A_PAPER_POSITIONS_PREVIEW.csv"

OUT_MATRIX = "outputs/v18/decision_research/V18_53C_EXIT_STRATEGY_MATRIX.csv"
OUT_SUM = "outputs/v18/decision_research/V18_53C_EXIT_STRATEGY_SUMMARY.csv"
OUT_TRACE = "outputs/v18/decision_research/V18_53C_EXIT_RULE_TRACE.csv"
OUT_COV = "outputs/v18/decision_research/V18_53C_EXIT_INPUT_COVERAGE.csv"
OUT_REPORT = "outputs/v18/read_center/V18_53C_EXIT_STRATEGY_MATRIX_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_EXIT_STRATEGY_MATRIX.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_53C_READ_FIRST.txt"


def clean(v: object) -> str:
    return str(v or "").strip()


def to_int(v: object) -> int:
    try:
        return int(float(clean(v)))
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


def top20_consistent(top20_rows: list[dict[str, str]], ranked_rows: list[dict[str, str]]) -> bool:
    def rk(x: dict[str, str]) -> tuple[int, str]:
        return to_int(x.get("rank")) or 10**9, clean(x.get("ticker")).upper()

    if not top20_rows or not ranked_rows:
        return False
    a = [clean(x.get("ticker")).upper() for x in sorted(top20_rows, key=rk)]
    b = [clean(x.get("ticker")).upper() for x in sorted(ranked_rows, key=rk)[: len(top20_rows)]]
    return a == b


def run(root: Path) -> int:
    r50b = read_kv(root / READ50B)
    r52b = read_kv(root / READ52B)
    r53a = read_kv(root / READ53A)
    r53b = read_kv(root / READ53B)
    top20_rows, _ = read_csv(root / TOP20)
    ranked_rows, _ = read_csv(root / RANKED)
    m53b_rows, _ = read_csv(root / MATRIX53B)
    _blueprint_rows, _ = read_csv(root / BLUEPRINT53A)
    _d2_rows, _ = read_csv(root / D2_MATRIX)
    _lim_rows, _ = read_csv(root / BT52B_LIMIT)
    pos_rows, _ = read_csv(root / POS_PREVIEW)

    source_gate_ok = (
        r50b.get("STATUS") == "PASS"
        and r50b.get("PATCH_VERSION") == "V18.50B-R2"
        and r50b.get("SOLE_WRITER_AUDIT_OK") == "TRUE"
        and r50b.get("CURRENT_TOP20_WRITE_ALLOWED") == "TRUE"
    )
    top20_found = bool(top20_rows)
    ranked_found = bool(ranked_rows)
    chain_ok = top20_consistent(top20_rows, ranked_rows)
    v53a_ok = r53a.get("STATUS") == "PASS"
    v53b_ok = r53b.get("STATUS") == "PASS"
    trade_perm_zero = r53b.get("OFFICIAL_TRADE_PERMISSION_TRUE_COUNT") == "0"
    trading_allowed_zero = r53b.get("TRADING_ALLOWED_TRUE_COUNT") == "0"
    forward_pending = clean(r52b.get("FORWARD_20D_COMPLETE_COUNT")) == "0" or clean(r52b.get("V18_52B_FORWARD_RETURNS_PENDING")) == "TRUE"
    gate_ok = source_gate_ok and top20_found and ranked_found and chain_ok and v53a_ok and v53b_ok and trade_perm_zero and trading_allowed_zero

    m53b_by_ticker = {clean(r.get("ticker")).upper(): r for r in m53b_rows if clean(r.get("ticker"))}
    pos_by_ticker = {clean(r.get("ticker")).upper(): r for r in pos_rows if clean(r.get("ticker"))}

    run_date = str(date.today())
    matrix_rows: list[dict[str, object]] = []
    trace_rows: list[dict[str, object]] = []

    def add_trace(ticker: str, rule_name: str, applied: bool, evidence: str, effect: str, rank: int, notes: str) -> None:
        trace_rows.append(
            {
                "ticker": ticker,
                "rule_name": rule_name,
                "rule_applied": bool_text(applied),
                "input_evidence": evidence,
                "output_effect": effect,
                "precedence_rank": str(rank),
                "notes": notes,
            }
        )

    for top in sorted(top20_rows, key=lambda x: (to_int(x.get("rank")) or 10**9, clean(x.get("ticker")).upper())):
        t = clean(top.get("ticker")).upper()
        r53br = m53b_by_ticker.get(t, {})
        posr = pos_by_ticker.get(t, {})

        real_position_available = False
        # V18.36A preview files are tracking artifacts and are not executable position context for V18.53C exits.
        simulated_position_available = False
        cost_basis_available = False
        holding_quantity_available = False
        current_weight_available = False
        unrealized_return_available = False

        position_context_status = "NOT_BUILT_YET"
        if bool(posr):
            position_context_status = "PREVIEW_ONLY_NOT_EXECUTABLE"

        source_gate_status = "PASS" if gate_ok else "FAIL"
        price_cache_stale = clean(r53br.get("price_cache_status")).upper().startswith("STALE")
        data_risk = clean(r53br.get("data_risk_flag")).upper() == "TRUE"
        risk_override = clean(r53br.get("risk_override_flag")).upper() == "TRUE"

        ma20_exit_check_status = "NOT_AVAILABLE_YET"
        ma50_exit_check_status = "NOT_AVAILABLE_YET"
        rank_drop_exit_check_status = "PASS" if to_int(top.get("rank")) <= 20 else "RANK_DROP_WATCH"
        event_risk_exit_check_status = "UNKNOWN_OPTIONAL_SOURCE"
        data_source_exit_check_status = "PASS" if gate_ok else "FAIL_SOURCE_GATE"
        price_cache_stale_exit_check_status = "STALE_OR_PENDING" if price_cache_stale or forward_pending else "OK"

        state = "NO_EXIT_CONTEXT"
        category = "NO_ACTION"
        confidence = "LOW"
        reason = "No immediate exit context."
        blocking_reason = ""
        follow_up = "NONE"

        add_trace(t, "SOURCE_GATE_CHECK", gate_ok, f"source_gate_ok={source_gate_ok},chain_ok={chain_ok},v53a_ok={v53a_ok},v53b_ok={v53b_ok}", "pass" if gate_ok else "fail", 1, "Source gate precedence.")
        if not gate_ok:
            state = "SOURCE_RISK_EXIT_WATCH"
            category = "SKIP"
            confidence = "UNVALIDATED"
            reason = "Source gate failed."
            blocking_reason = "SOURCE_GATE_OR_CHAIN_FAILED"
            follow_up = "FIX_SOURCE_GATE_THEN_RERUN"
            add_trace(t, "SOURCE_INVALIDITY_OVERRIDE", True, source_gate_status, state, 1, "Applied.")
        else:
            add_trace(t, "SOURCE_INVALIDITY_OVERRIDE", False, source_gate_status, "none", 1, "Not applied.")
            no_position_context = not real_position_available and not simulated_position_available
            if no_position_context:
                state = "NO_POSITION_CONTEXT"
                category = "NO_ACTION"
                confidence = "UNVALIDATED" if forward_pending else "LOW"
                reason = "Real/simulated position context not available for executable exit research."
                follow_up = "BUILD_POSITION_CONTEXT_MODULE_V18_53D"
                add_trace(t, "NO_POSITION_CONTEXT_GUARD", True, "real=false,simulated=false", state, 2, "Applied.")
            else:
                add_trace(t, "NO_POSITION_CONTEXT_GUARD", False, "position rows found", "none", 2, "Not applied.")
                if not (cost_basis_available and holding_quantity_available and unrealized_return_available):
                    state = "INSUFFICIENT_POSITION_CONTEXT"
                    category = "NO_ACTION"
                    confidence = "UNVALIDATED"
                    reason = "Position context exists but key fields are missing."
                    blocking_reason = "MISSING_COST_BASIS_OR_QTY_OR_UNREALIZED"
                    follow_up = "COMPLETE_POSITION_FIELDS"
                    add_trace(t, "INSUFFICIENT_POSITION_FIELDS", True, "partial fields", state, 3, "Applied.")
                elif data_risk or risk_override:
                    state = "DATA_RISK_EXIT_WATCH"
                    category = "SKIP"
                    confidence = "UNVALIDATED"
                    reason = "Data risk/risk override from upstream decision matrix."
                    follow_up = "RESOLVE_DATA_RISK"
                    add_trace(t, "DATA_RISK_OVERRIDE", True, f"data_risk={data_risk},risk_override={risk_override}", state, 4, "Applied.")
                else:
                    state = "HOLD_WATCH_RESEARCH"
                    category = "HOLD"
                    confidence = "LOW"
                    reason = "Position context exists without severe risk override; hold-watch research state."
                    follow_up = "TRACK_RANK_AND_MA_RULES"
                    add_trace(t, "DEFAULT_HOLD_WATCH", True, "position-ready/no-risk-override", state, 6, "Applied.")

            if forward_pending:
                confidence = "UNVALIDATED"
                follow_up = "RERUN_V18_52B_AFTER_PRICE_CACHE_REFRESH; " + follow_up
                add_trace(t, "FORWARD_EVIDENCE_GUARD", True, "V18.52B forward pending", "confidence capped", 8, "Applied.")
            else:
                add_trace(t, "FORWARD_EVIDENCE_GUARD", False, "forward complete available", "none", 8, "Not applied.")

            if price_cache_stale and state not in {"SOURCE_RISK_EXIT_WATCH", "DATA_RISK_EXIT_WATCH", "NO_POSITION_CONTEXT", "INSUFFICIENT_POSITION_CONTEXT"}:
                state = "PRICE_CACHE_STALE_WATCH"
                category = "WAIT"
                confidence = "UNVALIDATED"
                reason = "Price cache freshness mismatch for signal-level evidence."
                follow_up = "REFRESH_PRICE_CACHE_AND_RERUN_V18_52B"
                add_trace(t, "PRICE_CACHE_STALE_WATCH_RULE", True, clean(r53br.get("price_cache_status")), state, 5, "Applied.")
            else:
                add_trace(t, "PRICE_CACHE_STALE_WATCH_RULE", False, clean(r53br.get("price_cache_status")), "none", 5, "Not applied.")

        matrix_rows.append(
            {
                "run_date": run_date,
                "patch_version": PATCH_VERSION,
                "ticker": t,
                "rank": clean(top.get("rank")),
                "composite_candidate_score": clean(top.get("composite_candidate_score")),
                "latest_price_date": clean(top.get("latest_price_date")),
                "latest_close": clean(top.get("latest_close")),
                "v18_53b_decision_state_research": clean(r53br.get("decision_state_research")),
                "v18_53b_decision_confidence": clean(r53br.get("decision_confidence")),
                "position_context_status": position_context_status,
                "real_position_available": bool_text(real_position_available),
                "simulated_position_available": bool_text(simulated_position_available),
                "cost_basis_available": bool_text(cost_basis_available),
                "holding_quantity_available": bool_text(holding_quantity_available),
                "current_weight_available": bool_text(current_weight_available),
                "unrealized_return_available": bool_text(unrealized_return_available),
                "ma20_exit_check_status": ma20_exit_check_status,
                "ma50_exit_check_status": ma50_exit_check_status,
                "rank_drop_exit_check_status": rank_drop_exit_check_status,
                "event_risk_exit_check_status": event_risk_exit_check_status,
                "data_source_exit_check_status": data_source_exit_check_status,
                "price_cache_stale_exit_check_status": price_cache_stale_exit_check_status,
                "exit_state_research": state,
                "exit_category": category,
                "exit_confidence": confidence,
                "exit_reason": reason,
                "blocking_reason": blocking_reason,
                "required_follow_up": follow_up,
                "official_sell_recommendation_created": "FALSE",
                "official_trim_recommendation_created": "FALSE",
                "official_trade_permission": "FALSE",
                "research_only": "TRUE",
                "trading_allowed": "FALSE",
            }
        )

    def cnt_state(name: str) -> int:
        return sum(1 for r in matrix_rows if clean(r.get("exit_state_research")) == name)

    def cnt_conf(names: set[str]) -> int:
        return sum(1 for r in matrix_rows if clean(r.get("exit_confidence")) in names)

    summary_row = {
        "total_top20_count": str(len(matrix_rows)),
        "NO_POSITION_CONTEXT_count": str(cnt_state("NO_POSITION_CONTEXT")),
        "NO_EXIT_CONTEXT_count": str(cnt_state("NO_EXIT_CONTEXT")),
        "HOLD_WATCH_RESEARCH_count": str(cnt_state("HOLD_WATCH_RESEARCH")),
        "TRIM_WATCH_RESEARCH_count": str(cnt_state("TRIM_WATCH_RESEARCH")),
        "EXIT_WATCH_RESEARCH_count": str(cnt_state("EXIT_WATCH_RESEARCH")),
        "DATA_RISK_EXIT_WATCH_count": str(cnt_state("DATA_RISK_EXIT_WATCH")),
        "SOURCE_RISK_EXIT_WATCH_count": str(cnt_state("SOURCE_RISK_EXIT_WATCH")),
        "EVENT_RISK_EXIT_WATCH_count": str(cnt_state("EVENT_RISK_EXIT_WATCH")),
        "PRICE_CACHE_STALE_WATCH_count": str(cnt_state("PRICE_CACHE_STALE_WATCH")),
        "INSUFFICIENT_POSITION_CONTEXT_count": str(cnt_state("INSUFFICIENT_POSITION_CONTEXT")),
        "INSUFFICIENT_EVIDENCE_count": str(cnt_state("INSUFFICIENT_EVIDENCE")),
        "UNVALIDATED_confidence_count": str(cnt_conf({"UNVALIDATED"})),
        "LOW_confidence_count": str(cnt_conf({"LOW"})),
        "MEDIUM_confidence_count": str(cnt_conf({"MEDIUM"})),
        "HIGH_confidence_count": str(cnt_conf({"HIGH"})),
        "official_sell_recommendation_true_count": "0",
        "official_trim_recommendation_true_count": "0",
        "official_trade_permission_true_count": "0",
        "trading_allowed_true_count": "0",
    }

    coverage_rows = [
        {"input_name": "v18_53b_decision_state_research", "required_or_optional": "REQUIRED", "available_count": sum(1 for r in matrix_rows if clean(r.get("v18_53b_decision_state_research"))), "missing_count": sum(1 for r in matrix_rows if not clean(r.get("v18_53b_decision_state_research"))), "coverage_pct": "", "impact_if_missing": "cannot inherit entry context", "status": "OK"},
        {"input_name": "latest_price_date", "required_or_optional": "REQUIRED", "available_count": sum(1 for r in matrix_rows if clean(r.get("latest_price_date"))), "missing_count": sum(1 for r in matrix_rows if not clean(r.get("latest_price_date"))), "coverage_pct": "", "impact_if_missing": "timing/watch context weak", "status": "OK"},
        {"input_name": "position_context", "required_or_optional": "REQUIRED", "available_count": sum(1 for r in matrix_rows if clean(r.get("position_context_status")) != "NOT_BUILT_YET"), "missing_count": sum(1 for r in matrix_rows if clean(r.get("position_context_status")) == "NOT_BUILT_YET"), "coverage_pct": "", "impact_if_missing": "trim/exit execution-like states blocked", "status": "NOT_BUILT_YET"},
        {"input_name": "cost_basis", "required_or_optional": "REQUIRED", "available_count": sum(1 for r in matrix_rows if clean(r.get("cost_basis_available")) == "TRUE"), "missing_count": sum(1 for r in matrix_rows if clean(r.get("cost_basis_available")) != "TRUE"), "coverage_pct": "", "impact_if_missing": "PnL-aware exit watch unavailable", "status": "NOT_BUILT_YET"},
        {"input_name": "holding_quantity", "required_or_optional": "REQUIRED", "available_count": sum(1 for r in matrix_rows if clean(r.get("holding_quantity_available")) == "TRUE"), "missing_count": sum(1 for r in matrix_rows if clean(r.get("holding_quantity_available")) != "TRUE"), "coverage_pct": "", "impact_if_missing": "position-aware exits unavailable", "status": "NOT_BUILT_YET"},
        {"input_name": "event_risk", "required_or_optional": "OPTIONAL", "available_count": 0, "missing_count": len(matrix_rows), "coverage_pct": "", "impact_if_missing": "event-risk exit watch less specific", "status": "OPTIONAL_MISSING"},
    ]
    for c in coverage_rows:
        total = int(c["available_count"]) + int(c["missing_count"])
        c["coverage_pct"] = f"{(int(c['available_count']) / total * 100.0):.2f}" if total else "0.00"

    matrix_fields = [
        "run_date", "patch_version", "ticker", "rank", "composite_candidate_score", "latest_price_date", "latest_close",
        "v18_53b_decision_state_research", "v18_53b_decision_confidence",
        "position_context_status", "real_position_available", "simulated_position_available", "cost_basis_available",
        "holding_quantity_available", "current_weight_available", "unrealized_return_available",
        "ma20_exit_check_status", "ma50_exit_check_status", "rank_drop_exit_check_status", "event_risk_exit_check_status",
        "data_source_exit_check_status", "price_cache_stale_exit_check_status",
        "exit_state_research", "exit_category", "exit_confidence", "exit_reason", "blocking_reason", "required_follow_up",
        "official_sell_recommendation_created", "official_trim_recommendation_created", "official_trade_permission",
        "research_only", "trading_allowed",
    ]
    sum_fields = list(summary_row.keys())
    trace_fields = ["ticker", "rule_name", "rule_applied", "input_evidence", "output_effect", "precedence_rank", "notes"]
    cov_fields = ["input_name", "required_or_optional", "available_count", "missing_count", "coverage_pct", "impact_if_missing", "status"]

    write_csv(root / OUT_MATRIX, matrix_rows, matrix_fields)
    write_csv(root / OUT_SUM, [summary_row], sum_fields)
    write_csv(root / OUT_TRACE, trace_rows, trace_fields)
    write_csv(root / OUT_COV, coverage_rows, cov_fields)

    report = "\n".join(
        [
            f"# {PATCH_VERSION} Exit Strategy Matrix v0 (Research-Only)",
            "",
            "- This output is research-only and not sell/trim advice.",
            "- No official sell/trim recommendations are created.",
            "- No position sizing module is created in V18.53C.",
            "- No ranking or factor-weight changes are made.",
            "- No portfolio backtest/equity curve/performance claims are made.",
            "",
            "## Context",
            f"- V18.52B forward returns pending: `{bool_text(forward_pending)}`",
            "- Position context is not fully built, so exit states are watch/context classifications only.",
            "",
            "## Interpretation",
            "- `NO_POSITION_CONTEXT` / `INSUFFICIENT_POSITION_CONTEXT` dominate until V18.53D position context exists.",
            "- Any watch state is research-only and requires future validation.",
            "",
            "## Next",
            "- `formal review V18.53C`",
            "- `V18.53D Position / Portfolio Matrix v0` only after V18.53C review.",
        ]
    ) + "\n"
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_CURRENT_REPORT, report)

    status = "PASS" if gate_ok else "FAIL"
    position_context_available_count = sum(
        1
        for r in matrix_rows
        if clean(r.get("real_position_available")) == "TRUE" or clean(r.get("simulated_position_available")) == "TRUE"
    )
    rf = [
        f"STATUS: {status}",
        f"PATCH_VERSION: {PATCH_VERSION}",
        f"PATCH_NAME: {PATCH_NAME}",
        "REPORTING_ONLY: TRUE",
        "RESEARCH_ONLY: TRUE",
        "EXIT_STRATEGY_MATRIX_CREATED: TRUE",
        "OFFICIAL_SELL_RECOMMENDATION_CREATED: FALSE",
        "OFFICIAL_TRIM_RECOMMENDATION_CREATED: FALSE",
        "POSITION_MATRIX_CREATED: FALSE",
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
        f"CURRENT_TOP20_FOUND: {bool_text(top20_found)}",
        f"CURRENT_TOP20_ROW_COUNT: {len(top20_rows)}",
        f"CURRENT_RANKED_FOUND: {bool_text(ranked_found)}",
        f"V18_53A_SOURCE_OK: {bool_text(v53a_ok)}",
        f"V18_53B_SOURCE_OK: {bool_text(v53b_ok)}",
        f"V18_52B_FORWARD_RETURNS_PENDING: {bool_text(forward_pending)}",
        f"POSITION_CONTEXT_AVAILABLE_COUNT: {position_context_available_count}",
        f"POSITION_CONTEXT_NOT_BUILT_COUNT: {len(matrix_rows) - position_context_available_count}",
        f"EXIT_MATRIX_ROWS: {len(matrix_rows)}",
        "OFFICIAL_SELL_RECOMMENDATION_TRUE_COUNT: 0",
        "OFFICIAL_TRIM_RECOMMENDATION_TRUE_COUNT: 0",
        "OFFICIAL_TRADE_PERMISSION_TRUE_COUNT: 0",
        "TRADING_ALLOWED_TRUE_COUNT: 0",
        f"NO_POSITION_CONTEXT_COUNT: {summary_row['NO_POSITION_CONTEXT_count']}",
        f"INSUFFICIENT_POSITION_CONTEXT_COUNT: {summary_row['INSUFFICIENT_POSITION_CONTEXT_count']}",
        f"EXIT_WATCH_RESEARCH_COUNT: {summary_row['EXIT_WATCH_RESEARCH_count']}",
        f"TRIM_WATCH_RESEARCH_COUNT: {summary_row['TRIM_WATCH_RESEARCH_count']}",
        f"HOLD_WATCH_RESEARCH_COUNT: {summary_row['HOLD_WATCH_RESEARCH_count']}",
        f"UNVALIDATED_OR_LOW_CONFIDENCE_COUNT: {cnt_conf({'UNVALIDATED', 'LOW'})}",
        "FINAL_NEXT_STEP: formal review V18.53C",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_GATE_OK: {bool_text(source_gate_ok)}")
    print(f"V18_53A_SOURCE_OK: {bool_text(v53a_ok)}")
    print(f"V18_53B_SOURCE_OK: {bool_text(v53b_ok)}")
    print(f"EXIT_MATRIX_ROWS: {len(matrix_rows)}")
    print(f"NO_POSITION_CONTEXT_COUNT: {summary_row['NO_POSITION_CONTEXT_count']}")
    return 0 if status == "PASS" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V18.53C exit strategy matrix v0 (research-only)")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
