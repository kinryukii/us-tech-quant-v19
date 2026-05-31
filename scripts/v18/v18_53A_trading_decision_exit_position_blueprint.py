from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18.53A"
PATCH_NAME = "TRADING_DECISION_EXIT_POSITION_BLUEPRINT"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ50D1 = "outputs/v18/ops/V18_50D1_READ_FIRST.txt"
READ50D2 = "outputs/v18/ops/V18_50D2_READ_FIRST.txt"
READ51A = "outputs/v18/ops/V18_51A_READ_FIRST.txt"
READ51B = "outputs/v18/ops/V18_51B_READ_FIRST.txt"
READ36A = "outputs/v18/ops/V18_36A_READ_FIRST.txt"
READ52A = "outputs/v18/ops/V18_52A_READ_FIRST.txt"
READ52B = "outputs/v18/ops/V18_52B_READ_FIRST.txt"

TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
RANKED = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
D2_MATRIX = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
BT52B_SUMMARY = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_STRATEGY_SUMMARY.csv"
BT52B_RISK = "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_RISK_DIAGNOSTICS.csv"

OUT_DIR = "outputs/v18/decision_research"
OUT_TAX = f"{OUT_DIR}/V18_53A_DECISION_STATE_TAXONOMY.csv"
OUT_CONTRACT = f"{OUT_DIR}/V18_53A_INPUT_FIELD_CONTRACT.csv"
OUT_PRECEDENCE = f"{OUT_DIR}/V18_53A_RULE_PRECEDENCE_MATRIX.csv"
OUT_EXIT = f"{OUT_DIR}/V18_53A_EXIT_RULE_BLUEPRINT.csv"
OUT_POSITION = f"{OUT_DIR}/V18_53A_POSITION_RULE_BLUEPRINT.csv"
OUT_SEQUENCE = f"{OUT_DIR}/V18_53A_IMPLEMENTATION_SEQUENCE.csv"
OUT_REPORT = "outputs/v18/read_center/V18_53A_TRADING_DECISION_BLUEPRINT_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_TRADING_DECISION_BLUEPRINT.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_53A_READ_FIRST.txt"


def clean(v: object) -> str:
    return str(v or "").strip()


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
        try:
            r = int(float(clean(x.get("rank"))))
        except Exception:
            r = 10**9
        return r, clean(x.get("ticker")).upper()

    if not top20_rows or not ranked_rows:
        return False
    a = [clean(x.get("ticker")).upper() for x in sorted(top20_rows, key=rk)]
    b = [clean(x.get("ticker")).upper() for x in sorted(ranked_rows, key=rk)[: len(top20_rows)]]
    return a == b


def run(root: Path) -> int:
    read50b = read_kv(root / READ50B)
    read50d1 = read_kv(root / READ50D1)
    read50d2 = read_kv(root / READ50D2)
    read51a = read_kv(root / READ51A)
    read51b = read_kv(root / READ51B)
    read36a = read_kv(root / READ36A)
    read52a = read_kv(root / READ52A)
    read52b = read_kv(root / READ52B)

    top20_rows, top20_fields = read_csv(root / TOP20)
    ranked_rows, ranked_fields = read_csv(root / RANKED)
    d2_rows, d2_fields = read_csv(root / D2_MATRIX)
    bt52b_summary_rows, _ = read_csv(root / BT52B_SUMMARY)
    bt52b_risk_rows, _ = read_csv(root / BT52B_RISK)

    source_gate_ok = (
        read50b.get("STATUS") == "PASS"
        and read50b.get("PATCH_VERSION") == "V18.50B-R2"
        and read50b.get("SOLE_WRITER_AUDIT_OK") == "TRUE"
        and read50b.get("CURRENT_TOP20_WRITE_ALLOWED") == "TRUE"
    )
    top20_found = bool(top20_rows)
    ranked_found = bool(ranked_rows)
    chain_ok = top20_consistent(top20_rows, ranked_rows)
    d1_ok = read50d1.get("STATUS") == "PASS"
    d2_ok = read50d2.get("STATUS") == "PASS" and read50d2.get("PRIOR_D1_MATRIX_USED") == "TRUE"
    v51a_ok = read51a.get("STATUS") == "PASS"
    v51b_ok = read51b.get("STATUS") == "PASS"
    v52a_ok = clean(read52a.get("STATUS")) in {"PASS", "WARN"}
    v52b_ok = clean(read52b.get("STATUS")) in {"PASS", "WARN"}
    v52b_pending = clean(read52b.get("FORWARD_20D_COMPLETE_COUNT")) == "0"
    gate_ok = source_gate_ok and top20_found and ranked_found and chain_ok and d1_ok and d2_ok and v51a_ok and v51b_ok and v52a_ok and v52b_ok

    taxonomy = [
        ("BUY_CANDIDATE_RESEARCH", "ENTRY"),
        ("WAIT_PULLBACK", "WAIT"),
        ("WAIT_BREAKOUT", "WAIT"),
        ("WAIT_CONFIRMATION", "WAIT"),
        ("OVEREXTENDED_WATCH", "WAIT"),
        ("SKIP_DATA_RISK", "SKIP"),
        ("SKIP_EVENT_RISK", "SKIP"),
        ("SKIP_SOURCE_RISK", "SKIP"),
        ("SKIP_PRICE_CACHE_STALE", "SKIP"),
        ("HOLD_CANDIDATE_RESEARCH", "HOLD"),
        ("TRIM_CANDIDATE_RESEARCH", "TRIM"),
        ("EXIT_CANDIDATE_RESEARCH", "EXIT"),
        ("NO_ACTION", "NO_ACTION"),
        ("INSUFFICIENT_EVIDENCE", "UNKNOWN"),
    ]
    tax_rows = []
    for name, cat in taxonomy:
        tax_rows.append(
            {
                "state_name": name,
                "state_category": cat,
                "intended_use": "Future research-state classification only.",
                "required_inputs": "ranking + D1/D2 + risk + source/data validity + position context",
                "blocking_conditions": "source/data invalid OR risk override OR missing position context",
                "research_only": "TRUE",
                "official_trade_permission": "FALSE",
                "notes": "Design-only in V18.53A; no official trading instruction.",
            }
        )

    contract_rows = [
        {"input_name":"rank","source_file":TOP20,"source_column":"rank","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"ENTRY_DECISION","caveat":"Current snapshot only."},
        {"input_name":"ticker","source_file":TOP20,"source_column":"ticker","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"ENTRY_DECISION","caveat":"Current snapshot only."},
        {"input_name":"composite_candidate_score","source_file":TOP20,"source_column":"composite_candidate_score","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"ENTRY_DECISION","caveat":"Ranking mechanic; not standalone alpha."},
        {"input_name":"factor_score","source_file":TOP20,"source_column":"factor_score","required_or_optional":"OPTIONAL","current_availability":"PARTIAL","intended_future_use":"ENTRY_DECISION","caveat":"Column may vary by source."},
        {"input_name":"technical_score","source_file":TOP20,"source_column":"technical_score","required_or_optional":"OPTIONAL","current_availability":"PARTIAL","intended_future_use":"ENTRY_DECISION","caveat":"Column may vary by source."},
        {"input_name":"d1_pullback_candidate_blocked","source_file":D2_MATRIX,"source_column":"entry_candidate_flag,entry_block_reason(strategy=PULLBACK_10D_20D)","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"ENTRY_DECISION","caveat":"Research-only entry layer."},
        {"input_name":"d2_momentum_candidate_blocked","source_file":D2_MATRIX,"source_column":"entry_candidate_flag,entry_block_reason(strategy=MOMENTUM_BREAKOUT)","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"ENTRY_DECISION","caveat":"Research-only entry layer."},
        {"input_name":"v18_52b_forward_status","source_file":BT52B_SUMMARY,"source_column":"complete_*_count,interpretation","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"REPORTING_ONLY","caveat":"Current forward returns pending."},
        {"input_name":"latest_price_date","source_file":TOP20,"source_column":"latest_price_date","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"ENTRY_DECISION","caveat":"Date-cache lag risk."},
        {"input_name":"price_cache_freshness","source_file":"outputs/v18/backtest/V18_52A_PRICE_HISTORY_COVERAGE_AUDIT.csv","source_column":"latest_price_date/readiness_status","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"RISK_OVERRIDE","caveat":"Readiness != exact entry-date match."},
        {"input_name":"source_gate_flags","source_file":READ50B,"source_column":"STATUS/SOLE_WRITER_AUDIT_OK/CURRENT_TOP20_WRITE_ALLOWED","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"RISK_OVERRIDE","caveat":"Must pass before any decision state."},
        {"input_name":"event_risk","source_file":D2_MATRIX,"source_column":"event_risk_level_if_available","required_or_optional":"OPTIONAL","current_availability":"PARTIAL","intended_future_use":"RISK_OVERRIDE","caveat":"May be blank/unknown."},
        {"input_name":"options_risk","source_file":D2_MATRIX,"source_column":"options_risk_level_if_available","required_or_optional":"OPTIONAL","current_availability":"PARTIAL","intended_future_use":"RISK_OVERRIDE","caveat":"May be blank/unknown."},
        {"input_name":"signal_level_risk_diagnostics","source_file":BT52B_RISK,"source_column":"risk_name,risk_level","required_or_optional":"REQUIRED","current_availability":"AVAILABLE","intended_future_use":"RISK_OVERRIDE","caveat":"Caveats are global, not ticker-specific."},
        {"input_name":"real_position_availability","source_file":"outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv","source_column":"real_position_action/real_position_data_missing","required_or_optional":"REQUIRED","current_availability":"PARTIAL","intended_future_use":"EXIT_DECISION","caveat":"Often REAL_POSITION_DATA_MISSING."},
        {"input_name":"cost_basis","source_file":"NOT_BUILT_YET","source_column":"N/A","required_or_optional":"REQUIRED","current_availability":"NOT_BUILT_YET","intended_future_use":"POSITION_SIZING","caveat":"Position module prerequisite."},
        {"input_name":"current_holding_quantity","source_file":"NOT_BUILT_YET","source_column":"N/A","required_or_optional":"REQUIRED","current_availability":"NOT_BUILT_YET","intended_future_use":"POSITION_SIZING","caveat":"Position module prerequisite."},
        {"input_name":"current_weight","source_file":"NOT_BUILT_YET","source_column":"N/A","required_or_optional":"REQUIRED","current_availability":"NOT_BUILT_YET","intended_future_use":"POSITION_SIZING","caveat":"Position module prerequisite."},
        {"input_name":"unrealized_return","source_file":"NOT_BUILT_YET","source_column":"N/A","required_or_optional":"REQUIRED","current_availability":"NOT_BUILT_YET","intended_future_use":"EXIT_DECISION","caveat":"Exit matrix prerequisite."},
    ]

    precedence_rows = [
        (1,"SOURCE_DATA_INVALID_OVERRIDE","ALL","source gate flags","SKIP_SOURCE_RISK","TRUE","Source invalidity overrides all states.","V18.53B_TRADING_DECISION_MATRIX"),
        (2,"DELISTED_OR_DATA_QUALITY_FAIL_OVERRIDE","ALL","data quality/delisted flags","SKIP_DATA_RISK","TRUE","Unavailable/delisted blocks decision.","V18.53B_TRADING_DECISION_MATRIX"),
        (3,"EXISTING_POSITION_EXIT_PRIORITY","HOLD/TRIM/EXIT","real position availability + risk","EXIT_CANDIDATE_RESEARCH","TRUE","Existing risk exits outrank new entries.","V18.53C_EXIT_STRATEGY_MATRIX"),
        (4,"SEVERE_EVENT_OR_OPTIONS_RISK","ENTRY/HOLD","event/options/risk diagnostics","SKIP_EVENT_RISK","TRUE","Severe risk can force skip/trim/exit research state.","V18.53C_EXIT_STRATEGY_MATRIX"),
        (5,"OVEREXTENSION_WAIT_RULE","ENTRY","technical extension fields","OVEREXTENDED_WATCH","FALSE","Overextension pushes wait state.","V18.53B_TRADING_DECISION_MATRIX"),
        (6,"ENTRY_SIGNAL_PASS_RULE","ENTRY","D1/D2 candidate + source/risk pass","BUY_CANDIDATE_RESEARCH","FALSE","D1/D2 can nominate research-only buy candidate.","V18.53B_TRADING_DECISION_MATRIX"),
        (7,"POSITION_DATA_MISSING_RULE","HOLD/TRIM/EXIT","real position availability","INSUFFICIENT_EVIDENCE","TRUE","Without position context, exit/trim remains blueprint-only.","V18.53D_POSITION_MATRIX"),
        (8,"FORWARD_EVIDENCE_GUARD","ALL","V18.52B strategy summary","WAIT_CONFIRMATION","FALSE","Pending forward evidence keeps confidence unvalidated.","V18.52C_PORTFOLIO_BACKTEST_LATER"),
    ]
    prec_rows = []
    for p in precedence_rows:
        prec_rows.append(
            {
                "precedence_rank": str(p[0]),
                "rule_name": p[1],
                "applies_to": p[2],
                "required_inputs": p[3],
                "output_state": p[4],
                "risk_override": p[5],
                "reason": p[6],
                "implemented_now": "FALSE",
                "future_module": p[7],
            }
        )

    exit_rows = [
        ("DROP_BELOW_MA20_TRIM_WATCH","price < MA20 with risk confirmation","latest_close,ma20,risk flags","TRIM_CANDIDATE_RESEARCH","PARTIAL","real position/cost basis"),
        ("DROP_BELOW_MA50_EXIT_WATCH","price < MA50 with confirmation","latest_close,ma50,risk flags","EXIT_CANDIDATE_RESEARCH","NOT_READY","ma50 + position context"),
        ("RANK_DROPS_OUT_OF_TOP20_HOLD_WATCH","rank > 20 sustained","rank history","HOLD_CANDIDATE_RESEARCH","PARTIAL","rank history persistence"),
        ("RANK_DROPS_OUT_OF_TOP50_EXIT_CANDIDATE","rank > 50 sustained","rank history","EXIT_CANDIDATE_RESEARCH","PARTIAL","rank history persistence"),
        ("EVENT_RISK_TRIM_OR_SKIP","high risk event window","event risk/status","SKIP_EVENT_RISK","PARTIAL","ticker-level event certainty"),
        ("EXTREME_EXTENSION_TAKE_PROFIT_WATCH","extension threshold breached","distance/high fields","TRIM_CANDIDATE_RESEARCH","PARTIAL","position + threshold tuning"),
        ("DATA_SOURCE_RISK_EXIT_WATCH","source quality degrades","source gate + data quality","SKIP_SOURCE_RISK","READY","none"),
        ("DELISTED_OR_UNAVAILABLE_EXIT_BLOCK","delisted/unavailable signal","data availability flags","SKIP_DATA_RISK","READY","none"),
    ]
    exit_blueprint = [
        {
            "rule_name": x[0],
            "trigger": x[1],
            "required_inputs": x[2],
            "output_state": x[3],
            "current_implementability": x[4],
            "missing_inputs": x[5],
            "research_only": "TRUE",
        }
        for x in exit_rows
    ]

    position_rows = [
        ("NO_POSITION_DATA_AVAILABLE","real position feed","NOT_READY","position feed + broker snapshot","No sizing until position data exists.","Block live sizing."),
        ("EQUAL_WEIGHT_RESEARCH","top20 + risk gates","PARTIAL","position caps","Equal-weight sandbox only.","Single-name cap required."),
        ("RANK_WEIGHT_RESEARCH","rank history + risk gates","PARTIAL","rank persistence model","Weight by rank bucket in research.","Concentration limits required."),
        ("SIGNAL_CONFIDENCE_WEIGHT_RESEARCH","D1/D2 + forward evidence","NOT_READY","completed forward evidence","Weight by validated signal confidence.","Needs evidence maturity."),
        ("VOLATILITY_ADJUSTED_WEIGHT_RESEARCH","volatility measures","NOT_READY","volatility data contract","Inverse-vol proxy weights in research.","Vol cap required."),
        ("SECTOR_CAP_RESEARCH","sector mapping + weights","NOT_READY","sector classification","Apply sector concentration caps.","Sector override needed."),
        ("SINGLE_NAME_CAP_RESEARCH","target weights","PARTIAL","position feed","Max single-name cap blueprint.","Hard cap rule needed."),
        ("CASH_RESERVE_RESEARCH","risk regime indicators","NOT_READY","risk regime module","Dynamic cash reserve in stress.","Needs regime model."),
        ("REAL_POSITION_SYNC_REQUIRED","broker/ledger sync","NOT_READY","broker position sync","Reconcile planned vs actual positions.","No real sync currently."),
    ]
    pos_blueprint = [
        {
            "rule_name": r[0],
            "required_inputs": r[1],
            "current_implementability": r[2],
            "missing_inputs": r[3],
            "suggested_weight_logic_text": r[4],
            "risk_limit_text": r[5],
            "research_only": "TRUE",
            "official_trade_permission": "FALSE",
        }
        for r in position_rows
    ]

    seq_rows = [
        ("V18.53B","Trading Decision Matrix v0","daily research decision-state engine","V18.53A blueprint + source gates pass","research decision state panel","MEDIUM","GPT-5.3-Codex medium","Converts blueprint to deterministic research states."),
        ("V18.53C","Exit Strategy Matrix v0","exit/trim research-state engine","V18.53B + position inputs partial","research exit state panel","HIGH","GPT-5.3-Codex medium","Exit precedence requires stricter risk controls."),
        ("V18.53D","Position/Portfolio Matrix v0","research-only sizing policy matrix","V18.53C + position data contracts","research position sizing panel","HIGH","GPT-5.3-Codex medium","Sizing requires complete position data."),
        ("V18.52B-RERUN","Rerun signal-level harness after cache refresh","refresh forward evidence availability","price cache freshness update","updated forward-return coverage","MEDIUM","GPT-5.3-Codex medium","Current V18.52B forward windows are pending."),
        ("V18.52C-LATER","Portfolio-level backtest later","portfolio harness once rules exist","V18.53B/C/D available","portfolio backtest research outputs","HIGH","GPT-5.3-Codex medium","Must follow rule-module completion."),
        ("V18.60-LATER","Candidate promotion/dynamic weight research","promotion/weight research stage","portfolio evidence + governance","promotion/weight research report","HIGH","GPT-5.3-Codex medium","Not allowed until prior modules mature."),
    ]
    seq_blueprint = [
        {
            "module_id": x[0],
            "module_name": x[1],
            "purpose": x[2],
            "prerequisites": x[3],
            "expected_outputs": x[4],
            "risk_level": x[5],
            "recommended_model": x[6],
            "reason": x[7],
        }
        for x in seq_rows
    ]

    write_csv(root / OUT_TAX, tax_rows, ["state_name","state_category","intended_use","required_inputs","blocking_conditions","research_only","official_trade_permission","notes"])
    write_csv(root / OUT_CONTRACT, contract_rows, ["input_name","source_file","source_column","required_or_optional","current_availability","intended_future_use","caveat"])
    write_csv(root / OUT_PRECEDENCE, prec_rows, ["precedence_rank","rule_name","applies_to","required_inputs","output_state","risk_override","reason","implemented_now","future_module"])
    write_csv(root / OUT_EXIT, exit_blueprint, ["rule_name","trigger","required_inputs","output_state","current_implementability","missing_inputs","research_only"])
    write_csv(root / OUT_POSITION, pos_blueprint, ["rule_name","required_inputs","current_implementability","missing_inputs","suggested_weight_logic_text","risk_limit_text","research_only","official_trade_permission"])
    write_csv(root / OUT_SEQUENCE, seq_blueprint, ["module_id","module_name","purpose","prerequisites","expected_outputs","risk_level","recommended_model","reason"])

    report = "\n".join(
        [
            f"# {PATCH_VERSION} Trading Decision / Exit / Position Blueprint",
            "",
            "- V18.53A is design-only and reporting-only.",
            "- No actual buy/sell recommendations are created.",
            "- No official ranking or factor weight changes are made.",
            "- No portfolio backtest/equity curve/performance claims are created.",
            "",
            "## Module Relationship",
            "- D1/D2 provide entry-signal research layers.",
            "- V18.52B provides signal-level evidence when cache/date coverage is available.",
            "- V18.53B will define daily research decision states.",
            "- V18.53C will define exit research states.",
            "- V18.53D will define position sizing research states.",
            "",
            "## Current Caveat",
            f"- V18.52B forward returns pending: `{bool_text(v52b_pending)}`",
            "- This blueprint does not treat pending forward returns as performance proof.",
            "",
            "## Source Gates",
            f"- SOURCE_GATE_OK: `{bool_text(source_gate_ok)}`",
            f"- TOP20_CHAIN_OK: `{bool_text(chain_ok)}`",
            f"- D1_SOURCE_OK: `{bool_text(d1_ok)}`",
            f"- D2_SOURCE_OK: `{bool_text(d2_ok)}`",
            f"- V18_52B_SOURCE_OK: `{bool_text(v52b_ok)}`",
            "",
            "## Next",
            "- `formal review V18.53A`",
        ]
    ) + "\n"
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_CURRENT_REPORT, report)

    status = "PASS" if gate_ok else "FAIL"
    read_first = [
        f"STATUS: {status}",
        f"PATCH_VERSION: {PATCH_VERSION}",
        f"PATCH_NAME: {PATCH_NAME}",
        "REPORTING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "TRADING_DECISION_MATRIX_CREATED: FALSE",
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
        f"CURRENT_RANKED_FOUND: {bool_text(ranked_found)}",
        f"D1_SOURCE_OK: {bool_text(d1_ok)}",
        f"D2_SOURCE_OK: {bool_text(d2_ok)}",
        f"V18_52B_SOURCE_OK: {bool_text(v52b_ok)}",
        f"V18_52B_FORWARD_RETURNS_PENDING: {bool_text(v52b_pending)}",
        f"DECISION_STATE_COUNT: {len(tax_rows)}",
        f"INPUT_CONTRACT_ROWS: {len(contract_rows)}",
        f"RULE_PRECEDENCE_ROWS: {len(prec_rows)}",
        f"EXIT_RULE_BLUEPRINT_ROWS: {len(exit_blueprint)}",
        f"POSITION_RULE_BLUEPRINT_ROWS: {len(pos_blueprint)}",
        "FINAL_NEXT_STEP: formal review V18.53A",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(read_first) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_GATE_OK: {bool_text(source_gate_ok)}")
    print(f"D1_SOURCE_OK: {bool_text(d1_ok)}")
    print(f"D2_SOURCE_OK: {bool_text(d2_ok)}")
    print(f"V18_52B_SOURCE_OK: {bool_text(v52b_ok)}")
    print(f"V18_52B_FORWARD_RETURNS_PENDING: {bool_text(v52b_pending)}")
    return 0 if status == "PASS" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V18.53A design-only decision/exit/position blueprint")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())

