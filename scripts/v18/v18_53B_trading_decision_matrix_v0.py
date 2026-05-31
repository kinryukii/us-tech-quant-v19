from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18.53B"
PATCH_NAME = "TRADING_DECISION_MATRIX_V0"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ50D1 = "outputs/v18/ops/V18_50D1_READ_FIRST.txt"
READ50D2 = "outputs/v18/ops/V18_50D2_READ_FIRST.txt"
READ52B = "outputs/v18/ops/V18_52B_READ_FIRST.txt"
READ53A = "outputs/v18/ops/V18_53A_READ_FIRST.txt"
TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
RANKED = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
D2_MATRIX = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
S53A_TAX = "outputs/v18/decision_research/V18_53A_DECISION_STATE_TAXONOMY.csv"
S53A_PREC = "outputs/v18/decision_research/V18_53A_RULE_PRECEDENCE_MATRIX.csv"
BT52B_SUM = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_STRATEGY_SUMMARY.csv"
BT52B_LIMIT = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_LIMITATIONS.csv"

OUT_MATRIX = "outputs/v18/decision_research/V18_53B_TRADING_DECISION_MATRIX.csv"
OUT_SUM = "outputs/v18/decision_research/V18_53B_TRADING_DECISION_SUMMARY.csv"
OUT_TRACE = "outputs/v18/decision_research/V18_53B_DECISION_RULE_TRACE.csv"
OUT_COV = "outputs/v18/decision_research/V18_53B_DECISION_INPUT_COVERAGE.csv"
OUT_REPORT = "outputs/v18/read_center/V18_53B_TRADING_DECISION_MATRIX_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_TRADING_DECISION_MATRIX.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_53B_READ_FIRST.txt"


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
    r50d1 = read_kv(root / READ50D1)
    r50d2 = read_kv(root / READ50D2)
    r52b = read_kv(root / READ52B)
    r53a = read_kv(root / READ53A)
    top20_rows, top20_fields = read_csv(root / TOP20)
    ranked_rows, _ = read_csv(root / RANKED)
    d2_rows, d2_fields = read_csv(root / D2_MATRIX)
    _tax_rows, _ = read_csv(root / S53A_TAX)
    _prec_rows, _ = read_csv(root / S53A_PREC)
    _bt52bs, _ = read_csv(root / BT52B_SUM)
    _bt52bl, _ = read_csv(root / BT52B_LIMIT)

    source_gate_ok = (
        r50b.get("STATUS") == "PASS"
        and r50b.get("PATCH_VERSION") == "V18.50B-R2"
        and r50b.get("SOLE_WRITER_AUDIT_OK") == "TRUE"
        and r50b.get("CURRENT_TOP20_WRITE_ALLOWED") == "TRUE"
    )
    top20_found = bool(top20_rows)
    ranked_found = bool(ranked_rows)
    chain_ok = top20_consistent(top20_rows, ranked_rows)
    d1_ok = r50d1.get("STATUS") == "PASS"
    d2_ok = r50d2.get("STATUS") == "PASS"
    v52b_ok = clean(r52b.get("STATUS")) in {"PASS", "WARN"}
    v53a_ok = r53a.get("STATUS") == "PASS"
    forward_pending = clean(r52b.get("FORWARD_20D_COMPLETE_COUNT")) == "0"

    gate_ok = source_gate_ok and top20_found and ranked_found and chain_ok and d1_ok and d2_ok and v52b_ok and v53a_ok

    # consolidate D2 rows by strategy/ticker
    by_ticker: dict[str, dict[str, dict[str, str]]] = {}
    for r in d2_rows:
        sid = clean(r.get("strategy_id")).upper()
        t = clean(r.get("ticker")).upper()
        if not t:
            continue
        by_ticker.setdefault(t, {})[sid] = r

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

    run_date = str(date.today())
    for top in sorted(top20_rows, key=lambda x: (to_int(x.get("rank")) or 10**9, clean(x.get("ticker")).upper())):
        t = clean(top.get("ticker")).upper()
        rank = clean(top.get("rank"))
        dbase = by_ticker.get(t, {}).get("BASELINE_TOP20", {})
        dpull = by_ticker.get(t, {}).get("PULLBACK_10D_20D", {})
        dmom = by_ticker.get(t, {}).get("MOMENTUM_BREAKOUT", {})

        d1_cand = clean(dpull.get("entry_candidate_flag")).upper() == "TRUE"
        d2_cand = clean(dmom.get("entry_candidate_flag")).upper() == "TRUE"
        d1_state = "CANDIDATE" if d1_cand else "BLOCKED_OR_WAIT"
        d2_state = "CANDIDATE" if d2_cand else "BLOCKED_OR_WAIT"

        data_risk_flag = "FALSE"
        risk_override_flag = "FALSE"
        source_gate_status = "PASS" if gate_ok else "FAIL"
        blocking_reason = ""
        decision_state = "NO_ACTION"
        decision_category = "NO_ACTION"
        confidence = "LOW"
        decision_reason = "Baseline Top20 row without qualifying D1/D2 candidate."
        required_follow_up = "RERUN_V18_52B_AFTER_PRICE_CACHE_REFRESH" if forward_pending else "NONE"

        add_trace(t, "SOURCE_GATE_CHECK", gate_ok, f"source_gate_ok={source_gate_ok},chain_ok={chain_ok},d1_ok={d1_ok},d2_ok={d2_ok},v52b_ok={v52b_ok},v53a_ok={v53a_ok}", "gate pass" if gate_ok else "gate fail", 1, "Source gate overrides all.")

        if not gate_ok:
            decision_state = "SKIP_SOURCE_RISK"
            decision_category = "SKIP"
            confidence = "UNVALIDATED"
            decision_reason = "Source/data gate failure."
            blocking_reason = "SOURCE_GATE_OR_CHAIN_FAILED"
            risk_override_flag = "TRUE"
            add_trace(t, "SOURCE_INVALIDITY_OVERRIDE", True, source_gate_status, decision_state, 1, "Applied.")
        else:
            add_trace(t, "SOURCE_INVALIDITY_OVERRIDE", False, source_gate_status, "none", 1, "Not applied.")

            if forward_pending:
                add_trace(t, "FORWARD_EVIDENCE_GUARD", True, "FORWARD_20D_COMPLETE_COUNT=0", "confidence capped to UNVALIDATED/LOW", 8, "Applied.")
            else:
                add_trace(t, "FORWARD_EVIDENCE_GUARD", False, "forward complete > 0", "none", 8, "Not applied.")

            if d1_cand and d2_cand:
                decision_state = "BUY_CANDIDATE_RESEARCH"
                decision_category = "ENTRY"
                decision_reason = "Both D1 pullback and D2 momentum candidate flags are TRUE."
                confidence = "UNVALIDATED" if forward_pending else "MEDIUM"
                add_trace(t, "ENTRY_D1_D2_BOTH", True, "d1=true,d2=true", decision_state, 6, "Applied.")
            elif d1_cand:
                decision_state = "BUY_CANDIDATE_RESEARCH"
                decision_category = "ENTRY"
                decision_reason = "D1 pullback candidate TRUE with source/risk gates passing."
                confidence = "UNVALIDATED" if forward_pending else "LOW"
                add_trace(t, "ENTRY_D1_ONLY", True, "d1=true,d2=false", decision_state, 6, "Applied.")
            elif d2_cand:
                decision_state = "WAIT_BREAKOUT"
                decision_category = "WAIT"
                decision_reason = "D2 momentum candidate TRUE; wait-confirmation bias in v0."
                confidence = "UNVALIDATED" if forward_pending else "LOW"
                add_trace(t, "ENTRY_D2_ONLY", True, "d1=false,d2=true", decision_state, 6, "Applied.")
            else:
                decision_state = "WAIT_CONFIRMATION" if forward_pending else "NO_ACTION"
                decision_category = "WAIT" if forward_pending else "NO_ACTION"
                decision_reason = "No active D1/D2 candidate; maintain baseline observation state."
                confidence = "UNVALIDATED" if forward_pending else "LOW"
                add_trace(t, "NO_ENTRY_SIGNAL", True, "d1=false,d2=false", decision_state, 6, "Applied.")

        matrix_rows.append(
            {
                "run_date": run_date,
                "patch_version": PATCH_VERSION,
                "ticker": t,
                "rank": rank,
                "composite_candidate_score": clean(top.get("composite_candidate_score") or dbase.get("composite_candidate_score")),
                "factor_score": clean(top.get("factor_score") or dbase.get("factor_score")),
                "technical_score": clean(top.get("technical_score") or dbase.get("technical_score")),
                "latest_price_date": clean(top.get("latest_price_date") or dbase.get("latest_price_date")),
                "latest_close": clean(top.get("latest_close") or dbase.get("latest_close")),
                "d1_pullback_state": d1_state,
                "d1_pullback_candidate_flag": bool_text(d1_cand),
                "d1_pullback_reference_ma": clean(dpull.get("pullback_reference_ma")),
                "d2_momentum_state": d2_state,
                "d2_momentum_candidate_flag": bool_text(d2_cand),
                "v18_52b_forward_status": "PENDING_FORWARD_DATA" if forward_pending else "FORWARD_EVIDENCE_AVAILABLE",
                "price_cache_status": "STALE_OR_PENDING_FOR_SIGNAL_DATE" if forward_pending else "OK_OR_UNKNOWN",
                "source_gate_status": source_gate_status,
                "data_risk_flag": data_risk_flag,
                "risk_override_flag": risk_override_flag,
                "decision_state_research": decision_state,
                "decision_category": decision_category,
                "decision_confidence": confidence,
                "decision_reason": decision_reason,
                "blocking_reason": blocking_reason,
                "required_follow_up": required_follow_up,
                "official_trade_permission": "FALSE",
                "official_buy_sell_recommendation_created": "FALSE",
                "research_only": "TRUE",
                "trading_allowed": "FALSE",
            }
        )

    # summary counts
    def cnt_state(name: str) -> int:
        return sum(1 for r in matrix_rows if clean(r.get("decision_state_research")) == name)

    def cnt_conf(names: set[str]) -> int:
        return sum(1 for r in matrix_rows if clean(r.get("decision_confidence")) in names)

    summary_row = {
        "total_top20_count": str(len(matrix_rows)),
        "BUY_CANDIDATE_RESEARCH_count": str(cnt_state("BUY_CANDIDATE_RESEARCH")),
        "WAIT_PULLBACK_count": str(cnt_state("WAIT_PULLBACK")),
        "WAIT_BREAKOUT_count": str(cnt_state("WAIT_BREAKOUT")),
        "WAIT_CONFIRMATION_count": str(cnt_state("WAIT_CONFIRMATION")),
        "SKIP_DATA_RISK_count": str(cnt_state("SKIP_DATA_RISK")),
        "SKIP_SOURCE_RISK_count": str(cnt_state("SKIP_SOURCE_RISK")),
        "SKIP_PRICE_CACHE_STALE_count": str(cnt_state("SKIP_PRICE_CACHE_STALE")),
        "NO_ACTION_count": str(cnt_state("NO_ACTION")),
        "INSUFFICIENT_EVIDENCE_count": str(cnt_state("INSUFFICIENT_EVIDENCE")),
        "LOW_confidence_count": str(cnt_conf({"LOW"})),
        "UNVALIDATED_confidence_count": str(cnt_conf({"UNVALIDATED"})),
        "MEDIUM_confidence_count": str(cnt_conf({"MEDIUM"})),
        "HIGH_confidence_count": str(cnt_conf({"HIGH"})),
        "official_trade_permission_true_count": str(sum(1 for r in matrix_rows if clean(r.get("official_trade_permission")) == "TRUE")),
        "trading_allowed_true_count": str(sum(1 for r in matrix_rows if clean(r.get("trading_allowed")) == "TRUE")),
    }

    # input coverage
    coverage_rows = [
        {"input_name":"rank","required_or_optional":"REQUIRED","available_count":sum(1 for r in matrix_rows if clean(r.get("rank"))),"missing_count":sum(1 for r in matrix_rows if not clean(r.get("rank"))),"coverage_pct":"","impact_if_missing":"cannot order decisions","status":"OK"},
        {"input_name":"composite_candidate_score","required_or_optional":"REQUIRED","available_count":sum(1 for r in matrix_rows if clean(r.get("composite_candidate_score"))),"missing_count":sum(1 for r in matrix_rows if not clean(r.get("composite_candidate_score"))),"coverage_pct":"","impact_if_missing":"reduced ranking context","status":"OK"},
        {"input_name":"d1_pullback_candidate_flag","required_or_optional":"REQUIRED","available_count":sum(1 for r in matrix_rows if clean(r.get("d1_pullback_candidate_flag"))),"missing_count":sum(1 for r in matrix_rows if not clean(r.get("d1_pullback_candidate_flag"))),"coverage_pct":"","impact_if_missing":"entry-state ambiguity","status":"OK"},
        {"input_name":"d2_momentum_candidate_flag","required_or_optional":"REQUIRED","available_count":sum(1 for r in matrix_rows if clean(r.get("d2_momentum_candidate_flag"))),"missing_count":sum(1 for r in matrix_rows if not clean(r.get("d2_momentum_candidate_flag"))),"coverage_pct":"","impact_if_missing":"entry-state ambiguity","status":"OK"},
        {"input_name":"v18_52b_forward_status","required_or_optional":"REQUIRED","available_count":len(matrix_rows),"missing_count":0,"coverage_pct":"","impact_if_missing":"confidence gating unavailable","status":"OK"},
        {"input_name":"factor_score","required_or_optional":"OPTIONAL","available_count":sum(1 for r in matrix_rows if clean(r.get("factor_score"))),"missing_count":sum(1 for r in matrix_rows if not clean(r.get("factor_score"))),"coverage_pct":"","impact_if_missing":"weaker ranking interpretation","status":"PARTIAL"},
        {"input_name":"technical_score","required_or_optional":"OPTIONAL","available_count":sum(1 for r in matrix_rows if clean(r.get("technical_score"))),"missing_count":sum(1 for r in matrix_rows if not clean(r.get("technical_score"))),"coverage_pct":"","impact_if_missing":"weaker timing interpretation","status":"PARTIAL"},
        {"input_name":"position_context","required_or_optional":"REQUIRED","available_count":0,"missing_count":len(matrix_rows),"coverage_pct":"","impact_if_missing":"hold/trim/exit not executable","status":"NOT_BUILT_YET"},
    ]
    for c in coverage_rows:
        total = int(c["available_count"]) + int(c["missing_count"])
        c["coverage_pct"] = f"{(int(c['available_count'])/total*100.0):.2f}" if total else "0.00"

    matrix_fields = [
        "run_date","patch_version","ticker","rank","composite_candidate_score","factor_score","technical_score","latest_price_date","latest_close",
        "d1_pullback_state","d1_pullback_candidate_flag","d1_pullback_reference_ma","d2_momentum_state","d2_momentum_candidate_flag",
        "v18_52b_forward_status","price_cache_status","source_gate_status","data_risk_flag","risk_override_flag","decision_state_research","decision_category",
        "decision_confidence","decision_reason","blocking_reason","required_follow_up","official_trade_permission","official_buy_sell_recommendation_created",
        "research_only","trading_allowed"
    ]
    sum_fields = list(summary_row.keys())
    trace_fields = ["ticker","rule_name","rule_applied","input_evidence","output_effect","precedence_rank","notes"]
    cov_fields = ["input_name","required_or_optional","available_count","missing_count","coverage_pct","impact_if_missing","status"]

    write_csv(root / OUT_MATRIX, matrix_rows, matrix_fields)
    write_csv(root / OUT_SUM, [summary_row], sum_fields)
    write_csv(root / OUT_TRACE, trace_rows, trace_fields)
    write_csv(root / OUT_COV, coverage_rows, cov_fields)

    report = "\n".join(
        [
            f"# {PATCH_VERSION} Trading Decision Matrix v0 (Research-Only)",
            "",
            "- This output is research-only and not official trading advice.",
            "- No real buy/sell recommendations are created.",
            "- No exit matrix or position sizing matrix is created in V18.53B.",
            "- No ranking or factor-weight changes are made.",
            "- No portfolio backtest/equity curve/performance claims are made.",
            "",
            "## Caveat",
            f"- V18.52B forward returns pending: `{bool_text(forward_pending)}`",
            "- Decision confidence is constrained to LOW/UNVALIDATED while forward evidence is pending.",
            "",
            "## Inputs",
            "- D1/D2 are treated as entry-signal research inputs only.",
            "- BUY_CANDIDATE_RESEARCH is research-state only and requires future validation.",
            "",
            "## Next",
            "- `formal review V18.53B`",
            "- `V18.53C Exit Strategy Matrix v0` only after V18.53B review.",
        ]
    ) + "\n"
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_CURRENT_REPORT, report)

    status = "PASS" if gate_ok else "FAIL"
    rf = [
        f"STATUS: {status}",
        f"PATCH_VERSION: {PATCH_VERSION}",
        f"PATCH_NAME: {PATCH_NAME}",
        "REPORTING_ONLY: TRUE",
        "RESEARCH_ONLY: TRUE",
        "TRADING_DECISION_MATRIX_CREATED: TRUE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "EXIT_STRATEGY_MATRIX_CREATED: FALSE",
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
        f"D1_SOURCE_OK: {bool_text(d1_ok)}",
        f"D2_SOURCE_OK: {bool_text(d2_ok)}",
        f"V18_52B_SOURCE_OK: {bool_text(v52b_ok)}",
        f"V18_53A_SOURCE_OK: {bool_text(v53a_ok)}",
        f"V18_52B_FORWARD_RETURNS_PENDING: {bool_text(forward_pending)}",
        f"DECISION_MATRIX_ROWS: {len(matrix_rows)}",
        f"OFFICIAL_TRADE_PERMISSION_TRUE_COUNT: {summary_row['official_trade_permission_true_count']}",
        f"TRADING_ALLOWED_TRUE_COUNT: {summary_row['trading_allowed_true_count']}",
        f"BUY_CANDIDATE_RESEARCH_COUNT: {summary_row['BUY_CANDIDATE_RESEARCH_count']}",
        f"WAIT_CONFIRMATION_COUNT: {summary_row['WAIT_CONFIRMATION_count']}",
        f"NO_ACTION_COUNT: {summary_row['NO_ACTION_count']}",
        f"INSUFFICIENT_EVIDENCE_COUNT: {summary_row['INSUFFICIENT_EVIDENCE_count']}",
        f"UNVALIDATED_OR_LOW_CONFIDENCE_COUNT: {cnt_conf({'UNVALIDATED','LOW'})}",
        "FINAL_NEXT_STEP: formal review V18.53B",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_GATE_OK: {bool_text(source_gate_ok)}")
    print(f"D1_SOURCE_OK: {bool_text(d1_ok)}")
    print(f"D2_SOURCE_OK: {bool_text(d2_ok)}")
    print(f"DECISION_MATRIX_ROWS: {len(matrix_rows)}")
    print(f"BUY_CANDIDATE_RESEARCH_COUNT: {summary_row['BUY_CANDIDATE_RESEARCH_count']}")
    return 0 if status == "PASS" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V18.53B trading decision matrix v0 (research-only)")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())

