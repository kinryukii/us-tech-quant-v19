from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18.53D"
PATCH_NAME = "POSITION_PORTFOLIO_MATRIX_V0"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ52B = "outputs/v18/ops/V18_52B_READ_FIRST.txt"
READ53A = "outputs/v18/ops/V18_53A_READ_FIRST.txt"
READ53B = "outputs/v18/ops/V18_53B_READ_FIRST.txt"
READ53C = "outputs/v18/ops/V18_53C_READ_FIRST.txt"
TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
RANKED = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
MATRIX53B = "outputs/v18/decision_research/V18_53B_TRADING_DECISION_MATRIX.csv"
MATRIX53C = "outputs/v18/decision_research/V18_53C_EXIT_STRATEGY_MATRIX.csv"
BLUEPRINT53A = "outputs/v18/decision_research/V18_53A_POSITION_RULE_BLUEPRINT.csv"
BT52B_LIMIT = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_LIMITATIONS.csv"

OUT_MATRIX = "outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv"
OUT_SUM = "outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_SUMMARY.csv"
OUT_TRACE = "outputs/v18/decision_research/V18_53D_POSITION_RULE_TRACE.csv"
OUT_COV = "outputs/v18/decision_research/V18_53D_POSITION_INPUT_COVERAGE.csv"
OUT_CONSTRAINT = "outputs/v18/decision_research/V18_53D_PORTFOLIO_CONSTRAINT_BLUEPRINT_STATUS.csv"
OUT_REPORT = "outputs/v18/read_center/V18_53D_POSITION_PORTFOLIO_MATRIX_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_POSITION_PORTFOLIO_MATRIX.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_53D_READ_FIRST.txt"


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
    r53c = read_kv(root / READ53C)
    top20_rows, _ = read_csv(root / TOP20)
    ranked_rows, _ = read_csv(root / RANKED)
    m53b_rows, _ = read_csv(root / MATRIX53B)
    m53c_rows, _ = read_csv(root / MATRIX53C)
    blueprint_rows, _ = read_csv(root / BLUEPRINT53A)
    _lim_rows, _ = read_csv(root / BT52B_LIMIT)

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
    v53c_ok = r53c.get("STATUS") == "PASS"
    v53b_trade_perm_zero = r53b.get("OFFICIAL_TRADE_PERMISSION_TRUE_COUNT") == "0"
    v53b_trading_allowed_zero = r53b.get("TRADING_ALLOWED_TRUE_COUNT") == "0"
    v53c_sell_zero = r53c.get("OFFICIAL_SELL_RECOMMENDATION_TRUE_COUNT") == "0"
    v53c_trim_zero = r53c.get("OFFICIAL_TRIM_RECOMMENDATION_TRUE_COUNT") == "0"
    v53c_trade_perm_zero = r53c.get("OFFICIAL_TRADE_PERMISSION_TRUE_COUNT") == "0"
    forward_pending = clean(r52b.get("FORWARD_20D_COMPLETE_COUNT")) == "0" or clean(r52b.get("V18_52B_FORWARD_RETURNS_PENDING")) == "TRUE"

    gate_ok = (
        source_gate_ok
        and top20_found
        and ranked_found
        and chain_ok
        and v53a_ok
        and v53b_ok
        and v53c_ok
        and v53b_trade_perm_zero
        and v53b_trading_allowed_zero
        and v53c_sell_zero
        and v53c_trim_zero
        and v53c_trade_perm_zero
    )

    m53b_by_ticker = {clean(r.get("ticker")).upper(): r for r in m53b_rows if clean(r.get("ticker"))}
    m53c_by_ticker = {clean(r.get("ticker")).upper(): r for r in m53c_rows if clean(r.get("ticker"))}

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
        d53b = m53b_by_ticker.get(t, {})
        d53c = m53c_by_ticker.get(t, {})

        real_position_available = False
        simulated_position_available = False
        cost_basis_available = False
        holding_quantity_available = False
        current_weight_available = False
        unrealized_return_available = False
        portfolio_cash_available = False
        sector_exposure_available = False
        volatility_input_available = False

        position_context_status = "NOT_BUILT_YET"
        state = "POSITION_CONTEXT_NOT_BUILT"
        confidence = "UNVALIDATED"
        reason = "Position/portfolio executable context is not built in v0."
        blocking_reason = ""
        follow_up = "BUILD_POSITION_LEDGER_INPUTS_V18_53D_PLUS"
        suggested_weight_research = "NOT_APPLICABLE"
        suggested_weight_basis = "NO_POSITION_CONTEXT"
        max_weight_cap_research = "BLUEPRINT_ONLY"
        sector_cap_status = "BLUEPRINT_ONLY"
        cash_reserve_status = "BLUEPRINT_ONLY"
        portfolio_constraint_status = "PORTFOLIO_BACKTEST_NOT_READY"

        add_trace(t, "SOURCE_GATE_CHECK", gate_ok, f"source_gate_ok={source_gate_ok},chain_ok={chain_ok},v53a_ok={v53a_ok},v53b_ok={v53b_ok},v53c_ok={v53c_ok}", "pass" if gate_ok else "fail", 1, "Source gate precedence.")

        if not gate_ok:
            state = "POSITION_SIZING_NOT_READY"
            reason = "Source chain/safety gate failed."
            blocking_reason = "SOURCE_GATE_OR_SAFETY_CHAIN_FAILED"
            add_trace(t, "SOURCE_INVALIDITY_OVERRIDE", True, "gate fail", state, 1, "Applied.")
        else:
            add_trace(t, "SOURCE_INVALIDITY_OVERRIDE", False, "gate pass", "none", 1, "Not applied.")
            if clean(d53c.get("exit_state_research")) == "NO_POSITION_CONTEXT":
                state = "POSITION_CONTEXT_NOT_BUILT"
                add_trace(t, "EXIT_NO_POSITION_GUARD", True, "v18_53c_exit_state_research=NO_POSITION_CONTEXT", state, 2, "Applied.")
            else:
                add_trace(t, "EXIT_NO_POSITION_GUARD", False, clean(d53c.get("exit_state_research")), "none", 2, "Not applied.")
                state = "POSITION_SIZING_NOT_READY"
                reason = "Unexpected exit context without complete position inputs."

            if forward_pending:
                confidence = "UNVALIDATED"
                follow_up = "RERUN_V18_52B_AFTER_PRICE_CACHE_REFRESH; " + follow_up
                add_trace(t, "FORWARD_EVIDENCE_GUARD", True, "V18.52B forward pending", "confidence capped", 8, "Applied.")
            else:
                add_trace(t, "FORWARD_EVIDENCE_GUARD", False, "forward evidence available", "none", 8, "Not applied.")

            if clean(d53b.get("decision_state_research")) == "BUY_CANDIDATE_RESEARCH":
                add_trace(t, "BUY_CANDIDATE_CONTEXT", True, "v18_53b=BUY_CANDIDATE_RESEARCH", "requires portfolio context before sizing", 6, "Applied.")
            else:
                add_trace(t, "BUY_CANDIDATE_CONTEXT", False, clean(d53b.get("decision_state_research")), "none", 6, "Not applied.")

        matrix_rows.append(
            {
                "run_date": run_date,
                "patch_version": PATCH_VERSION,
                "ticker": t,
                "rank": clean(top.get("rank")),
                "composite_candidate_score": clean(top.get("composite_candidate_score")),
                "latest_price_date": clean(top.get("latest_price_date")),
                "latest_close": clean(top.get("latest_close")),
                "v18_53b_decision_state_research": clean(d53b.get("decision_state_research")),
                "v18_53b_decision_confidence": clean(d53b.get("decision_confidence")),
                "v18_53c_exit_state_research": clean(d53c.get("exit_state_research")),
                "v18_53c_exit_confidence": clean(d53c.get("exit_confidence")),
                "real_position_available": bool_text(real_position_available),
                "simulated_position_available": bool_text(simulated_position_available),
                "cost_basis_available": bool_text(cost_basis_available),
                "holding_quantity_available": bool_text(holding_quantity_available),
                "current_weight_available": bool_text(current_weight_available),
                "unrealized_return_available": bool_text(unrealized_return_available),
                "portfolio_cash_available": bool_text(portfolio_cash_available),
                "sector_exposure_available": bool_text(sector_exposure_available),
                "volatility_input_available": bool_text(volatility_input_available),
                "position_context_status": position_context_status,
                "position_sizing_state_research": state,
                "suggested_weight_research": suggested_weight_research,
                "suggested_weight_basis": suggested_weight_basis,
                "max_weight_cap_research": max_weight_cap_research,
                "sector_cap_status": sector_cap_status,
                "cash_reserve_status": cash_reserve_status,
                "portfolio_constraint_status": portfolio_constraint_status,
                "position_confidence": confidence,
                "position_reason": reason,
                "blocking_reason": blocking_reason,
                "required_follow_up": follow_up,
                "official_position_size_created": "FALSE",
                "official_portfolio_weight_created": "FALSE",
                "official_trade_permission": "FALSE",
                "research_only": "TRUE",
                "trading_allowed": "FALSE",
            }
        )

    def cnt_state(name: str) -> int:
        return sum(1 for r in matrix_rows if clean(r.get("position_sizing_state_research")) == name)

    def cnt_conf(names: set[str]) -> int:
        return sum(1 for r in matrix_rows if clean(r.get("position_confidence")) in names)

    summary_row = {
        "total_top20_count": str(len(matrix_rows)),
        "POSITION_CONTEXT_NOT_BUILT_count": str(cnt_state("POSITION_CONTEXT_NOT_BUILT")),
        "POSITION_SIZING_NOT_READY_count": str(cnt_state("POSITION_SIZING_NOT_READY")),
        "WAIT_POSITION_CONTEXT_count": str(cnt_state("WAIT_POSITION_CONTEXT")),
        "INSUFFICIENT_POSITION_EVIDENCE_count": str(cnt_state("INSUFFICIENT_POSITION_EVIDENCE")),
        "PORTFOLIO_BACKTEST_NOT_READY_count": str(len(matrix_rows)),
        "UNVALIDATED_confidence_count": str(cnt_conf({"UNVALIDATED"})),
        "LOW_confidence_count": str(cnt_conf({"LOW"})),
        "MEDIUM_confidence_count": str(cnt_conf({"MEDIUM"})),
        "HIGH_confidence_count": str(cnt_conf({"HIGH"})),
        "official_position_size_true_count": "0",
        "official_portfolio_weight_true_count": "0",
        "official_trade_permission_true_count": "0",
        "trading_allowed_true_count": "0",
    }

    coverage_rows = [
        {"input_name": "v18_53b_decision_state_research", "required_or_optional": "REQUIRED", "available_count": sum(1 for r in matrix_rows if clean(r.get("v18_53b_decision_state_research"))), "missing_count": sum(1 for r in matrix_rows if not clean(r.get("v18_53b_decision_state_research"))), "coverage_pct": "", "impact_if_missing": "entry context missing", "status": "OK"},
        {"input_name": "v18_53c_exit_state_research", "required_or_optional": "REQUIRED", "available_count": sum(1 for r in matrix_rows if clean(r.get("v18_53c_exit_state_research"))), "missing_count": sum(1 for r in matrix_rows if not clean(r.get("v18_53c_exit_state_research"))), "coverage_pct": "", "impact_if_missing": "exit context missing", "status": "OK"},
        {"input_name": "position_context", "required_or_optional": "REQUIRED", "available_count": 0, "missing_count": len(matrix_rows), "coverage_pct": "", "impact_if_missing": "position sizing blocked", "status": "NOT_BUILT_YET"},
        {"input_name": "cost_basis", "required_or_optional": "REQUIRED", "available_count": 0, "missing_count": len(matrix_rows), "coverage_pct": "", "impact_if_missing": "weight/risk sizing blocked", "status": "NOT_BUILT_YET"},
        {"input_name": "holding_quantity", "required_or_optional": "REQUIRED", "available_count": 0, "missing_count": len(matrix_rows), "coverage_pct": "", "impact_if_missing": "current portfolio sync blocked", "status": "NOT_BUILT_YET"},
        {"input_name": "volatility_input", "required_or_optional": "OPTIONAL", "available_count": 0, "missing_count": len(matrix_rows), "coverage_pct": "", "impact_if_missing": "vol-adjusted research not runnable", "status": "OPTIONAL_MISSING"},
    ]
    for c in coverage_rows:
        total = int(c["available_count"]) + int(c["missing_count"])
        c["coverage_pct"] = f"{(int(c['available_count']) / total * 100.0):.2f}" if total else "0.00"

    blueprint_map = {clean(r.get("rule_name")).lower(): r for r in blueprint_rows}
    constraint_defs = [
        ("equal_weight_research", "EQUAL_WEIGHT_RESEARCH"),
        ("rank_weight_research", "RANK_WEIGHT_RESEARCH"),
        ("signal_confidence_weight_research", "SIGNAL_CONFIDENCE_WEIGHT_RESEARCH"),
        ("volatility_adjusted_weight_research", "VOLATILITY_ADJUSTED_WEIGHT_RESEARCH"),
        ("sector_cap_research", "SECTOR_CAP_RESEARCH"),
        ("single_name_cap_research", "SINGLE_NAME_CAP_RESEARCH"),
        ("cash_reserve_research", "CASH_RESERVE_RESEARCH"),
        ("real_position_sync", "REAL_POSITION_SYNC_REQUIRED"),
        ("simulated_position_ledger", "NO_POSITION_DATA_AVAILABLE"),
        ("portfolio_backtest_later", "PORTFOLIO_BACKTEST_LATER"),
    ]
    constraint_rows: list[dict[str, object]] = []
    for out_name, match_key in constraint_defs:
        row = blueprint_map.get(match_key.lower(), {})
        constraint_rows.append(
            {
                "constraint_name": out_name,
                "current_status": "BLUEPRINT_ONLY" if row else "NOT_READY",
                "required_inputs": clean(row.get("required_inputs")) or "position ledger, sizing inputs, constraints",
                "missing_inputs": clean(row.get("missing_inputs")) or "real/simulated position context, cost basis, qty, weights",
                "official_execution_allowed": "FALSE",
                "notes": "Research blueprint only; no official execution in V18.53D v0.",
            }
        )

    matrix_fields = [
        "run_date", "patch_version", "ticker", "rank", "composite_candidate_score", "latest_price_date", "latest_close",
        "v18_53b_decision_state_research", "v18_53b_decision_confidence",
        "v18_53c_exit_state_research", "v18_53c_exit_confidence",
        "real_position_available", "simulated_position_available", "cost_basis_available", "holding_quantity_available",
        "current_weight_available", "unrealized_return_available", "portfolio_cash_available", "sector_exposure_available",
        "volatility_input_available", "position_context_status", "position_sizing_state_research", "suggested_weight_research",
        "suggested_weight_basis", "max_weight_cap_research", "sector_cap_status", "cash_reserve_status", "portfolio_constraint_status",
        "position_confidence", "position_reason", "blocking_reason", "required_follow_up", "official_position_size_created",
        "official_portfolio_weight_created", "official_trade_permission", "research_only", "trading_allowed",
    ]
    sum_fields = list(summary_row.keys())
    trace_fields = ["ticker", "rule_name", "rule_applied", "input_evidence", "output_effect", "precedence_rank", "notes"]
    cov_fields = ["input_name", "required_or_optional", "available_count", "missing_count", "coverage_pct", "impact_if_missing", "status"]
    constraint_fields = ["constraint_name", "current_status", "required_inputs", "missing_inputs", "official_execution_allowed", "notes"]

    write_csv(root / OUT_MATRIX, matrix_rows, matrix_fields)
    write_csv(root / OUT_SUM, [summary_row], sum_fields)
    write_csv(root / OUT_TRACE, trace_rows, trace_fields)
    write_csv(root / OUT_COV, coverage_rows, cov_fields)
    write_csv(root / OUT_CONSTRAINT, constraint_rows, constraint_fields)

    report = "\n".join(
        [
            f"# {PATCH_VERSION} Position / Portfolio Matrix v0 (Research-Only)",
            "",
            "- This output is research-only and not position sizing advice.",
            "- No actual portfolio weights or orders are created.",
            "- No portfolio backtest/equity curve/performance claims are created.",
            "- No ranking or factor-weight changes are made.",
            "",
            "## Context",
            f"- V18.52B forward returns pending: `{bool_text(forward_pending)}`",
            "- Real/simulated executable position context is not built in v0.",
            "",
            "## Interpretation",
            "- Position outputs remain `POSITION_CONTEXT_NOT_BUILT` / `POSITION_SIZING_NOT_READY` until position inputs exist.",
            "- Weight methods are blueprint-only and non-executable.",
            "",
            "## Next",
            "- `formal review V18.53D`",
            "- Then prioritize: refresh price cache + rerun V18.52B, and build position ledger inputs before any portfolio backtest work.",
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
        "POSITION_MATRIX_CREATED: TRUE",
        "OFFICIAL_POSITION_SIZE_CREATED: FALSE",
        "OFFICIAL_PORTFOLIO_WEIGHT_CREATED: FALSE",
        "PORTFOLIO_BACKTEST_CREATED: FALSE",
        "EQUITY_CURVE_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "OFFICIAL_SELL_RECOMMENDATION_CREATED: FALSE",
        "OFFICIAL_TRIM_RECOMMENDATION_CREATED: FALSE",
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
        f"V18_53C_SOURCE_OK: {bool_text(v53c_ok)}",
        f"V18_52B_FORWARD_RETURNS_PENDING: {bool_text(forward_pending)}",
        f"POSITION_CONTEXT_AVAILABLE_COUNT: {position_context_available_count}",
        f"POSITION_CONTEXT_NOT_BUILT_COUNT: {len(matrix_rows) - position_context_available_count}",
        f"POSITION_MATRIX_ROWS: {len(matrix_rows)}",
        "OFFICIAL_POSITION_SIZE_TRUE_COUNT: 0",
        "OFFICIAL_PORTFOLIO_WEIGHT_TRUE_COUNT: 0",
        "OFFICIAL_TRADE_PERMISSION_TRUE_COUNT: 0",
        "TRADING_ALLOWED_TRUE_COUNT: 0",
        f"POSITION_CONTEXT_NOT_BUILT_COUNT: {summary_row['POSITION_CONTEXT_NOT_BUILT_count']}",
        f"POSITION_SIZING_NOT_READY_COUNT: {summary_row['POSITION_SIZING_NOT_READY_count']}",
        f"PORTFOLIO_BACKTEST_NOT_READY_COUNT: {summary_row['PORTFOLIO_BACKTEST_NOT_READY_count']}",
        f"UNVALIDATED_OR_LOW_CONFIDENCE_COUNT: {cnt_conf({'UNVALIDATED', 'LOW'})}",
        "FINAL_NEXT_STEP: formal review V18.53D",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_GATE_OK: {bool_text(source_gate_ok)}")
    print(f"V18_53A_SOURCE_OK: {bool_text(v53a_ok)}")
    print(f"V18_53B_SOURCE_OK: {bool_text(v53b_ok)}")
    print(f"V18_53C_SOURCE_OK: {bool_text(v53c_ok)}")
    print(f"POSITION_MATRIX_ROWS: {len(matrix_rows)}")
    print(f"POSITION_CONTEXT_NOT_BUILT_COUNT: {summary_row['POSITION_CONTEXT_NOT_BUILT_count']}")
    return 0 if status == "PASS" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V18.53D position/portfolio matrix v0 (research-only)")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
