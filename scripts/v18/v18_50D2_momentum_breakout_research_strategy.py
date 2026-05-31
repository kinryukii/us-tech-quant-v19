from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18.50D-2-R1"
PATCH_NAME = "INPUT_LINEAGE_FIX"
PULLBACK_RULE_VERSION = "V18_50D1_PULLBACK_10D_20D_RULE"
BREAKOUT_RULE_VERSION = "V18_50D2_MOMENTUM_BREAKOUT_RULE"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ50C = "outputs/v18/ops/V18_50C_READ_FIRST.txt"
READ50A = "outputs/v18/ops/V18_50A_READ_FIRST.txt"
READ50D1 = "outputs/v18/ops/V18_50D1_READ_FIRST.txt"
CURRENT_TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
ACTION_PACKET = "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv"
D1_MATRIX = "outputs/v18/strategy_research/V18_50D1_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
STATUS35D = "outputs/v18/candidates/V18_35D_FULL_UNIVERSE_COMPUTATION_STATUS.csv"

OUT_MATRIX = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
OUT_SUMMARY = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_SUMMARY.csv"
OUT_REPORT = "outputs/v18/read_center/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_SIMULATION_ENTRY_STRATEGY_MATRIX.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_50D2_READ_FIRST.txt"

SAFETY_FIELDS = {
    "RESEARCH_ONLY": "TRUE",
    "OFFICIAL_RANKING_CHANGED": "FALSE",
    "FACTOR_WEIGHTS_CHANGED": "FALSE",
    "OFFICIAL_BUY_PERMISSION_CHANGED": "FALSE",
    "OFFICIAL_SELL_PERMISSION_CHANGED": "FALSE",
    "TRADING_EXECUTION_ALLOWED": "FALSE",
    "AUTO_TRADE": "DISABLED",
    "AUTO_SELL": "DISABLED",
    "BROKER_API_USED": "FALSE",
    "ORDER_EXECUTION_USED": "FALSE",
}

MATRIX_FIELDS = [
    "signal_date", "strategy_id", "strategy_name", "strategy_family", "strategy_status",
    "ticker", "rank", "composite_candidate_score", "factor_score", "technical_score",
    "latest_price_date", "source_authoritative_ok", "current_top20_rank_match_ok",
    "simulation_action_from_v18_50A", "real_position_action_from_v18_50A",
    "event_risk_level_if_available", "options_risk_level_if_available",
    "latest_close", "ma10", "ma20", "distance_to_ma10_pct", "distance_to_ma20_pct",
    "pullback_reference_ma", "pullback_near_ma_flag", "pullback_rule_version",
    "high_20d", "high_50d", "distance_to_20d_high_pct", "distance_to_50d_high_pct",
    "return_5d_pct", "return_10d_pct", "latest_volume", "volume_20d_avg", "volume_confirm_flag",
    "breakout_near_high_flag", "breakout_rule_version",
    "entry_candidate_flag", "entry_block_reason", "research_only", "trading_allowed", "notes",
]

READ_FIRST_ORDER = [
    "STATUS", "PATCH_VERSION", "PATCH_NAME", "SOURCE_GATE_V18_50B_R2_OK",
    "READABILITY_GATE_V18_50C_R1_OK", "CURRENT_TOP20_FOUND", "CURRENT_TOP20_ROW_COUNT",
    "PRIOR_D1_MATRIX_FOUND", "PRIOR_D1_MATRIX_SOURCE_OK", "PRIOR_D1_MATRIX_USED",
    "D2_INTERNAL_PULLBACK_RECOMPUTE_DISABLED", "INPUT_LINEAGE_OK",
    "ACTION_PACKET_FOUND", "ACTION_PACKET_ROW_COUNT", "STRATEGY_COUNT", "STRATEGY_IDS",
    "BASELINE_TOP20_ROW_COUNT", "PULLBACK_10D_20D_ROW_COUNT", "MOMENTUM_BREAKOUT_ROW_COUNT",
    "MOMENTUM_BREAKOUT_CANDIDATE_COUNT", "MOMENTUM_BREAKOUT_BLOCKED_COUNT",
    "MOMENTUM_BREAKOUT_PRICE_HISTORY_AVAILABLE_COUNT", "MATRIX_WRITTEN", "SUMMARY_WRITTEN",
    "REPORT_WRITTEN", "CURRENT_REPORT_WRITTEN", "RESEARCH_ONLY", "OFFICIAL_RANKING_CHANGED",
    "FACTOR_WEIGHTS_CHANGED", "OFFICIAL_BUY_PERMISSION_CHANGED", "OFFICIAL_SELL_PERMISSION_CHANGED",
    "TRADING_EXECUTION_ALLOWED", "AUTO_TRADE", "AUTO_SELL", "BROKER_API_USED", "ORDER_EXECUTION_USED",
]


def clean(value: object) -> str:
    return str(value or "").strip()


def bool_text(value: bool) -> str:
    return "TRUE" if value else "FALSE"


def to_int(value: object) -> int:
    try:
        return int(float(clean(value)))
    except Exception:
        return 0


def to_float(value: object) -> float | None:
    text = clean(value)
    if not text:
        return None
    try:
        return float(text)
    except Exception:
        return None


def fmt_num(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value:.6f}"


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            out[key.strip().upper()] = value.strip()
    return out


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        return [], []
    for enc in ("utf-8-sig", "utf-8", "cp932", "latin-1"):
        try:
            with path.open("r", encoding=enc, newline="", errors="replace") as f:
                reader = csv.DictReader(f)
                return [dict(row) for row in reader], list(reader.fieldnames or [])
        except Exception:
            continue
    return [], []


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


def sorted_top20(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return sorted(rows, key=lambda r: (to_int(r.get("rank")) or 10**9, clean(r.get("ticker")).upper()))[:20]


def index_by_ticker(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for row in rows:
        ticker = clean(row.get("ticker")).upper()
        if ticker and ticker not in out:
            out[ticker] = row
    return out


def gate50b_ok(read50b: dict[str, str]) -> bool:
    return (
        read50b.get("PATCH_VERSION") == "V18.50B-R2"
        and read50b.get("STATUS") == "PASS"
        and read50b.get("SOLE_WRITER_AUDIT_OK") == "TRUE"
        and read50b.get("CURRENT_TOP20_WRITE_ALLOWED") == "TRUE"
        and read50b.get("V18_35D_TOP20_MATCH_CURRENT_TOP20") == "TRUE"
    )


def gate50c_ok(read50c: dict[str, str]) -> bool:
    return (
        read50c.get("PATCH_VERSION") == "V18.50C-R1"
        and read50c.get("STATUS") == "PASS"
        and read50c.get("DAILY_OPERATOR_REPORT_USABLE") == "TRUE"
        and read50c.get("COMMAND_CENTER_SEQUENCE_OK") == "TRUE"
    )


def gate50a_ok(read50a: dict[str, str]) -> bool:
    return (
        read50a.get("PATCH_VERSION") == "V18.50A"
        and read50a.get("STATUS") == "PASS"
        and read50a.get("DAILY_OPERATOR_ACTION_ENTRY_SOURCE_OK") == "TRUE"
    )


def resolve_price_source(root: Path, source_text: str, ticker: str) -> Path | None:
    source = clean(source_text)
    if source:
        p = Path(source)
        if p.exists():
            return p
        rp = root / source
        if rp.exists():
            return rp
    fallback = root / "state" / "v18" / "price_cache" / f"{ticker.upper()}.csv"
    if fallback.exists():
        return fallback
    return None


def load_price_series(root: Path, source_text: str, ticker: str, latest_price_date: str) -> tuple[list[float], list[float]]:
    source_path = resolve_price_source(root, source_text, ticker)
    if source_path is None:
        return [], []
    rows, _ = read_csv(source_path)
    closes: list[float] = []
    volumes: list[float] = []
    for row in rows:
        d = clean(row.get("date") or row.get("price_date"))
        if not d or (latest_price_date and d > latest_price_date):
            continue
        c = to_float(row.get("close") or row.get("adj_close") or row.get("manual_latest_close"))
        v = to_float(row.get("volume"))
        if c is not None:
            closes.append(c)
            volumes.append(v if v is not None else float("nan"))
    return closes, volumes


def pct_distance(value: float | None, ref: float | None) -> float | None:
    if value is None or ref is None or ref == 0:
        return None
    return ((value - ref) / ref) * 100.0


def in_breakout_band(distance: float | None) -> bool:
    return distance is not None and -1.0 <= distance <= 3.0


def last_valid(values: list[float]) -> float | None:
    if not values:
        return None
    return values[-1]


def avg_last_valid(values: list[float], n: int) -> float | None:
    if len(values) < n:
        return None
    vals = [x for x in values[-n:] if x == x]
    if len(vals) < n:
        return None
    return sum(vals) / n


def validate_d1_matrix(rows: list[dict[str, str]], expected_count: int) -> tuple[bool, list[dict[str, str]], list[dict[str, str]]]:
    base = [r for r in rows if clean(r.get("strategy_id")) == "BASELINE_TOP20"]
    pull = [r for r in rows if clean(r.get("strategy_id")) == "PULLBACK_10D_20D"]
    if not base or not pull:
        return False, [], []
    if expected_count > 0 and (len(base) != expected_count or len(pull) != expected_count):
        return False, [], []
    if any(clean(r.get("research_only")).upper() != "TRUE" for r in base + pull):
        return False, [], []
    if any(clean(r.get("trading_allowed")).upper() != "FALSE" for r in base + pull):
        return False, [], []
    return True, base, pull


def build_rows(
    root: Path,
    d1_base_rows: list[dict[str, str]],
    d1_pull_rows: list[dict[str, str]],
    status_rows: list[dict[str, str]],
    actions_rows: list[dict[str, str]],
    gates_ok: bool,
) -> list[dict[str, str]]:
    status = index_by_ticker(status_rows)
    actions = index_by_ticker(actions_rows)
    pull_by_ticker = index_by_ticker(d1_pull_rows)
    signal_date = max([clean(r.get("latest_price_date")) for r in d1_base_rows if clean(r.get("latest_price_date"))] or [""])
    out: list[dict[str, str]] = []

    for base_row in sorted(d1_base_rows, key=lambda r: (to_int(r.get("rank")) or 10**9, clean(r.get("ticker")).upper())):
        ticker = clean(base_row.get("ticker")).upper()
        pull_row = dict(pull_by_ticker.get(ticker, {}))
        srow = status.get(ticker, {})
        arow = actions.get(ticker, {})

        latest_date = clean(base_row.get("latest_price_date"))
        latest_close = to_float(base_row.get("latest_close") or pull_row.get("latest_close"))
        closes, volumes = load_price_series(root, srow.get("price_data_source", ""), ticker, latest_date)
        history_ok_20 = len(closes) >= 20

        high20 = max(closes[-20:]) if len(closes) >= 20 else None
        high50 = max(closes[-50:]) if len(closes) >= 50 else None
        d20h = pct_distance(latest_close, high20)
        d50h = pct_distance(latest_close, high50)
        ret5 = ((latest_close / closes[-6]) - 1.0) * 100.0 if latest_close is not None and len(closes) >= 6 and closes[-6] != 0 else None
        ret10 = ((latest_close / closes[-11]) - 1.0) * 100.0 if latest_close is not None and len(closes) >= 11 and closes[-11] != 0 else None
        latest_vol = last_valid(volumes)
        vol20 = avg_last_valid(volumes, 20)
        if latest_vol is None or vol20 is None:
            vol_confirm = "UNKNOWN"
        else:
            vol_confirm = "TRUE" if latest_vol >= 1.1 * vol20 else "FALSE"
        near_high = in_breakout_band(d20h)

        authoritative = clean(base_row.get("source_authoritative_ok")).upper() == "TRUE"
        rank_match = clean(base_row.get("current_top20_rank_match_ok")).upper() == "TRUE"
        base_ok = gates_ok and authoritative and rank_match

        inherited_base = dict(base_row)
        inherited_pull = dict(pull_row)
        inherited_base["signal_date"] = clean(inherited_base.get("signal_date")) or signal_date
        inherited_pull["signal_date"] = clean(inherited_pull.get("signal_date")) or signal_date
        inherited_base["research_only"] = "TRUE"
        inherited_pull["research_only"] = "TRUE"
        inherited_base["trading_allowed"] = "FALSE"
        inherited_pull["trading_allowed"] = "FALSE"
        out.append(inherited_base)
        out.append(inherited_pull)

        mom_ok = False
        mom_block = "NONE"
        if not base_ok:
            mom_block = "SOURCE_GATE_FAILED"
        elif latest_close is None or not history_ok_20 or high20 is None:
            mom_block = "PRICE_HISTORY_UNAVAILABLE"
        elif not near_high:
            mom_block = "NOT_NEAR_20D_HIGH"
        elif ret5 is None or ret5 <= 0 or (ret10 is not None and ret10 <= 0):
            mom_block = "MOMENTUM_NOT_POSITIVE"
        else:
            mom_ok = True

        out.append({
            "signal_date": signal_date,
            "strategy_id": "MOMENTUM_BREAKOUT",
            "strategy_name": "Momentum breakout near recent highs cohort",
            "strategy_family": "MOMENTUM",
            "strategy_status": "RESEARCH_ONLY",
            "ticker": ticker,
            "rank": clean(base_row.get("rank")),
            "composite_candidate_score": clean(base_row.get("composite_candidate_score")),
            "factor_score": clean(base_row.get("factor_score")),
            "technical_score": clean(base_row.get("technical_score")),
            "latest_price_date": latest_date,
            "source_authoritative_ok": bool_text(authoritative),
            "current_top20_rank_match_ok": bool_text(rank_match),
            "simulation_action_from_v18_50A": clean(arow.get("simulation_action") or base_row.get("simulation_action_from_v18_50A")),
            "real_position_action_from_v18_50A": clean(arow.get("real_position_action") or base_row.get("real_position_action_from_v18_50A")),
            "event_risk_level_if_available": clean(base_row.get("event_risk_level_if_available")),
            "options_risk_level_if_available": clean(base_row.get("options_risk_level_if_available")),
            "latest_close": fmt_num(latest_close),
            "ma10": clean(pull_row.get("ma10")),
            "ma20": clean(pull_row.get("ma20")),
            "distance_to_ma10_pct": clean(pull_row.get("distance_to_ma10_pct")),
            "distance_to_ma20_pct": clean(pull_row.get("distance_to_ma20_pct")),
            "pullback_reference_ma": clean(pull_row.get("pullback_reference_ma")),
            "pullback_near_ma_flag": clean(pull_row.get("pullback_near_ma_flag")),
            "pullback_rule_version": clean(pull_row.get("pullback_rule_version")) or PULLBACK_RULE_VERSION,
            "high_20d": fmt_num(high20),
            "high_50d": fmt_num(high50),
            "distance_to_20d_high_pct": fmt_num(d20h),
            "distance_to_50d_high_pct": fmt_num(d50h),
            "return_5d_pct": fmt_num(ret5),
            "return_10d_pct": fmt_num(ret10),
            "latest_volume": fmt_num(latest_vol),
            "volume_20d_avg": fmt_num(vol20),
            "volume_confirm_flag": vol_confirm,
            "breakout_near_high_flag": bool_text(near_high),
            "breakout_rule_version": BREAKOUT_RULE_VERSION,
            "entry_candidate_flag": bool_text(mom_ok),
            "entry_block_reason": "NONE" if mom_ok else mom_block,
            "research_only": "TRUE",
            "trading_allowed": "FALSE",
            "notes": "Research-only breakout screen; not a buy signal and does not override V18.50A actions.",
        })
    return out


def render_report(values: dict[str, str], rows: list[dict[str, str]]) -> str:
    base = [r for r in rows if r.get("strategy_id") == "BASELINE_TOP20"]
    pull = [r for r in rows if r.get("strategy_id") == "PULLBACK_10D_20D"]
    mom = [r for r in rows if r.get("strategy_id") == "MOMENTUM_BREAKOUT"]
    lines = [
        "# V18.50D-2 simulation entry strategy matrix (research-only)",
        "",
        f"- STATUS: `{values['STATUS']}`",
        f"- PATCH_VERSION: `{PATCH_VERSION}`",
        f"- SOURCE_GATE_V18_50B_R2_OK: `{values['SOURCE_GATE_V18_50B_R2_OK']}`",
        f"- READABILITY_GATE_V18_50C_R1_OK: `{values['READABILITY_GATE_V18_50C_R1_OK']}`",
        f"- PRIOR_D1_MATRIX_USED: `{values['PRIOR_D1_MATRIX_USED']}`",
        f"- D2_INTERNAL_PULLBACK_RECOMPUTE_DISABLED: `{values['D2_INTERNAL_PULLBACK_RECOMPUTE_DISABLED']}`",
        "",
        "- BASELINE_TOP20 and PULLBACK_10D_20D rows are inherited from V18.50D-1-R1 matrix.",
        "- MOMENTUM_BREAKOUT rows are computed by V18.50D-2-R1 only.",
        "",
        f"- BASELINE_TOP20 rows: `{len(base)}`",
        f"- PULLBACK_10D_20D rows: `{len(pull)}`",
        f"- MOMENTUM_BREAKOUT rows: `{len(mom)}`",
    ]
    return "\n".join(lines) + "\n"


def run(root: Path) -> int:
    read50b = read_kv(root / READ50B)
    read50c = read_kv(root / READ50C)
    read50a = read_kv(root / READ50A)
    read50d1 = read_kv(root / READ50D1)
    top20, _ = read_csv(root / CURRENT_TOP20)
    actions, _ = read_csv(root / ACTION_PACKET)
    d1_rows, _ = read_csv(root / D1_MATRIX)

    gate_b = gate50b_ok(read50b)
    gate_c = gate50c_ok(read50c)
    gate_a = gate50a_ok(read50a)
    expected_count = len(sorted_top20(top20))
    d1_found = (root / D1_MATRIX).exists() and bool(d1_rows)
    d1_read_first_ok = read50d1.get("STATUS") == "PASS" and read50d1.get("PATCH_VERSION") == "V18.50D-1-R1"
    d1_ok, d1_base_rows, d1_pull_rows = validate_d1_matrix(d1_rows, expected_count)
    lineage_ok = d1_found and d1_ok and d1_read_first_ok
    gates_ok = gate_b and gate_c and gate_a and bool(top20) and bool(actions) and lineage_ok

    matrix_written = report_written = current_report_written = "FALSE"
    rows: list[dict[str, str]] = []
    status = "PASS" if gates_ok else "WARN_V18_50D2_SOURCE_GATES_NOT_READY"

    if gates_ok:
        status_rows, _ = read_csv(root / STATUS35D)
        rows = build_rows(root, d1_base_rows, d1_pull_rows, status_rows, actions, gates_ok)
        write_csv(root / OUT_MATRIX, rows, MATRIX_FIELDS)
        matrix_written = "TRUE"
        preview = {
            "STATUS": status,
            "SOURCE_GATE_V18_50B_R2_OK": bool_text(gate_b),
            "READABILITY_GATE_V18_50C_R1_OK": bool_text(gate_c),
            "PRIOR_D1_MATRIX_USED": bool_text(lineage_ok),
            "D2_INTERNAL_PULLBACK_RECOMPUTE_DISABLED": "TRUE",
        }
        report = render_report(preview, rows)
        write_text(root / OUT_REPORT, report)
        write_text(root / OUT_CURRENT_REPORT, report)
        report_written = current_report_written = "TRUE"

    base = [r for r in rows if r.get("strategy_id") == "BASELINE_TOP20"]
    pull = [r for r in rows if r.get("strategy_id") == "PULLBACK_10D_20D"]
    mom = [r for r in rows if r.get("strategy_id") == "MOMENTUM_BREAKOUT"]
    mom_candidates = [r for r in mom if clean(r.get("entry_candidate_flag")).upper() == "TRUE"]
    mom_hist_ok = [r for r in mom if clean(r.get("high_20d")) != ""]

    values = {
        "STATUS": status,
        "PATCH_VERSION": PATCH_VERSION,
        "PATCH_NAME": PATCH_NAME,
        "SOURCE_GATE_V18_50B_R2_OK": bool_text(gate_b),
        "READABILITY_GATE_V18_50C_R1_OK": bool_text(gate_c),
        "CURRENT_TOP20_FOUND": bool_text(bool(top20)),
        "CURRENT_TOP20_ROW_COUNT": str(expected_count),
        "PRIOR_D1_MATRIX_FOUND": bool_text(d1_found),
        "PRIOR_D1_MATRIX_SOURCE_OK": bool_text(d1_ok and d1_read_first_ok),
        "PRIOR_D1_MATRIX_USED": bool_text(lineage_ok),
        "D2_INTERNAL_PULLBACK_RECOMPUTE_DISABLED": "TRUE",
        "INPUT_LINEAGE_OK": bool_text(lineage_ok),
        "ACTION_PACKET_FOUND": bool_text(bool(actions)),
        "ACTION_PACKET_ROW_COUNT": str(len(actions)),
        "STRATEGY_COUNT": "3" if rows else "0",
        "STRATEGY_IDS": "BASELINE_TOP20;PULLBACK_10D_20D;MOMENTUM_BREAKOUT" if rows else "NONE",
        "BASELINE_TOP20_ROW_COUNT": str(len(base)),
        "PULLBACK_10D_20D_ROW_COUNT": str(len(pull)),
        "MOMENTUM_BREAKOUT_ROW_COUNT": str(len(mom)),
        "MOMENTUM_BREAKOUT_CANDIDATE_COUNT": str(len(mom_candidates)),
        "MOMENTUM_BREAKOUT_BLOCKED_COUNT": str(max(0, len(mom) - len(mom_candidates))),
        "MOMENTUM_BREAKOUT_PRICE_HISTORY_AVAILABLE_COUNT": str(len(mom_hist_ok)),
        "MATRIX_WRITTEN": matrix_written,
        "SUMMARY_WRITTEN": "TRUE",
        "REPORT_WRITTEN": report_written,
        "CURRENT_REPORT_WRITTEN": current_report_written,
        **SAFETY_FIELDS,
    }
    write_csv(root / OUT_SUMMARY, [values], READ_FIRST_ORDER)
    write_text(root / OUT_READ_FIRST, "\n".join(f"{k}: {values.get(k, '')}" for k in READ_FIRST_ORDER) + "\n")

    print(f"STATUS: {values['STATUS']}")
    print(f"BASELINE_TOP20_ROW_COUNT: {values['BASELINE_TOP20_ROW_COUNT']}")
    print(f"PULLBACK_10D_20D_ROW_COUNT: {values['PULLBACK_10D_20D_ROW_COUNT']}")
    print(f"MOMENTUM_BREAKOUT_ROW_COUNT: {values['MOMENTUM_BREAKOUT_ROW_COUNT']}")
    print(f"MATRIX_WRITTEN: {values['MATRIX_WRITTEN']}")
    return 0 if values["STATUS"] == "PASS" else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="V18.50D-2 momentum breakout research strategy matrix.")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
