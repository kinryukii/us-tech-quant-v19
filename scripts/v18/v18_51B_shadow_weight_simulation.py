from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18.51B"
PATCH_NAME = "SHADOW_WEIGHT_SIMULATION"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ51A = "outputs/v18/ops/V18_51A_READ_FIRST.txt"
CURRENT_RANKED = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
CURRENT_TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
ACTION_PACKET = "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv"
INVENTORY_51A = "outputs/v18/factor_audit/V18_51A_FACTOR_INVENTORY.csv"
IMPACT_51A = "outputs/v18/factor_audit/V18_51A_FACTOR_IMPACT_AUDIT.csv"
ABL_51A = "outputs/v18/factor_audit/V18_51A_FACTOR_ABLATION_SUMMARY.csv"
D1_MATRIX = "outputs/v18/strategy_research/V18_50D1_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
D2_MATRIX = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"

OUT_SCENARIOS = "outputs/v18/factor_audit/V18_51B_SHADOW_WEIGHT_SCENARIOS.csv"
OUT_RANKINGS = "outputs/v18/factor_audit/V18_51B_SHADOW_WEIGHT_RANKINGS.csv"
OUT_TOP20_COMP = "outputs/v18/factor_audit/V18_51B_SHADOW_WEIGHT_TOP20_COMPARISON.csv"
OUT_SUMMARY = "outputs/v18/factor_audit/V18_51B_SHADOW_WEIGHT_SUMMARY.csv"
OUT_REPORT = "outputs/v18/read_center/V18_51B_SHADOW_WEIGHT_SIMULATION_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_SHADOW_WEIGHT_SIMULATION.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_51B_READ_FIRST.txt"

SCENARIO_FIELDS = [
    "scenario_name",
    "scenario_type",
    "formula_confidence",
    "columns_used",
    "skipped_columns",
    "notes",
    "official_ranking_changed",
    "official_weight_changed",
]

RANKING_FIELDS = [
    "scenario_name",
    "ticker",
    "official_rank",
    "official_composite_candidate_score",
    "shadow_score",
    "shadow_rank",
    "rank_delta",
    "in_official_top20",
    "in_shadow_top20",
    "top20_membership_change",
    "scenario_type",
    "formula_confidence",
]

TOP20_COMP_FIELDS = [
    "scenario_name",
    "scenario_type",
    "formula_confidence",
    "official_top20_count",
    "shadow_top20_count",
    "top20_overlap_count",
    "top20_changed_count",
    "new_entries",
    "dropped_entries",
    "avg_abs_rank_delta_top20",
    "max_abs_rank_delta_top20",
    "avg_shadow_score_top20",
    "notes",
]

SUMMARY_FIELDS = [
    "total_scenarios",
    "baseline_scenarios",
    "proxy_scenarios",
    "skipped_scenarios",
    "scenarios_with_top20_change",
    "max_top20_changed_count",
    "most_stable_scenario",
    "most_disruptive_scenario",
    "formula_evidence_warning",
    "final_recommendation",
]

READ_FIRST_ORDER = [
    "STATUS",
    "PATCH_VERSION",
    "PATCH_NAME",
    "REPORTING_ONLY",
    "SHADOW_SIMULATION_ONLY",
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
    "CURRENT_TOP20_FOUND",
    "CURRENT_RANKED_FOUND",
    "CURRENT_TOP20_ROW_COUNT",
    "CURRENT_RANKED_ROW_COUNT",
    "EXACT_FORMULA_RECONSTRUCTED",
    "OFFICIAL_WEIGHT_REWRITE_ATTEMPTED",
    "PROXY_SCENARIO_COUNT",
    "SKIPPED_SCENARIO_COUNT",
    "SCENARIOS_WITH_TOP20_CHANGE",
    "MAX_TOP20_CHANGED_COUNT",
    "FORMULA_EVIDENCE_WARNING",
    "FINAL_NEXT_STEP",
]


def clean(v: object) -> str:
    return str(v or "").strip()


def to_float(v: object) -> float | None:
    t = clean(v)
    if not t:
        return None
    try:
        return float(t)
    except Exception:
        return None


def to_int(v: object) -> int:
    try:
        return int(float(clean(v)))
    except Exception:
        return 0


def bool_text(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def fmt(v: float | None) -> str:
    if v is None:
        return ""
    return f"{v:.6f}"


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fields})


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
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def sorted_ranked(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return sorted(rows, key=lambda r: (to_int(r.get("rank")) or 10**9, clean(r.get("ticker")).upper()))


def top20_consistent(top20: list[dict[str, str]], ranked: list[dict[str, str]]) -> bool:
    if not top20 or not ranked:
        return False
    ranked20 = sorted_ranked(ranked)[: len(top20)]
    a = [clean(r.get("ticker")).upper() for r in sorted_ranked(top20)]
    b = [clean(r.get("ticker")).upper() for r in ranked20]
    return a == b


def zscore_map(rows: list[dict[str, str]], col: str) -> tuple[dict[str, float], str]:
    vals: list[float] = []
    for r in rows:
        v = to_float(r.get(col))
        if v is not None:
            vals.append(v)
    if len(vals) < max(30, int(0.6 * len(rows))):
        return {}, "LOW_COVERAGE"
    m = sum(vals) / len(vals)
    var = sum((x - m) ** 2 for x in vals) / len(vals) if vals else 0.0
    sd = math.sqrt(var)
    if sd == 0:
        return {}, "NO_VARIANCE"
    out: dict[str, float] = {}
    for r in rows:
        t = clean(r.get("ticker")).upper()
        v = to_float(r.get(col))
        if t and v is not None:
            out[t] = (v - m) / sd
    return out, "OK"


def make_risk_penalty(rows: list[dict[str, str]], cols: list[str]) -> tuple[dict[str, float], list[str], list[str]]:
    used: list[str] = []
    skipped: list[str] = []
    penalties: dict[str, float] = {}
    for c in cols:
        if c not in rows[0]:
            skipped.append(f"{c}:MISSING")
            continue
        used.append(c)
    if not used:
        return {}, used, skipped
    for r in rows:
        t = clean(r.get("ticker")).upper()
        if not t:
            continue
        p = 0.0
        for c in used:
            v = clean(r.get(c)).upper()
            if v in {"FALSE", "0", "N", "NO", "WARN", "HIGH", "BLOCKED", "FAIL"}:
                p += 0.6
            elif v in {"UNKNOWN", ""}:
                p += 0.2
        penalties[t] = p
    return penalties, used, skipped


def run(root: Path) -> int:
    read50b = read_kv(root / READ50B)
    read51a = read_kv(root / READ51A)
    ranked_rows, ranked_cols = read_csv(root / CURRENT_RANKED)
    top20_rows, _ = read_csv(root / CURRENT_TOP20)
    inv_rows, _ = read_csv(root / INVENTORY_51A)
    _, _ = read_csv(root / IMPACT_51A)
    abl51a = read_kv(root / ABL_51A)
    d1_rows, _ = read_csv(root / D1_MATRIX)
    d2_rows, _ = read_csv(root / D2_MATRIX)

    source_gate_ok = (
        read50b.get("STATUS") == "PASS"
        and read50b.get("PATCH_VERSION") == "V18.50B-R2"
        and read50b.get("SOLE_WRITER_AUDIT_OK") == "TRUE"
        and read50b.get("CURRENT_TOP20_WRITE_ALLOWED") == "TRUE"
    )
    read51a_ok = read51a.get("STATUS") == "PASS" and read51a.get("PATCH_VERSION") == "V18.51A"
    top20_found = bool(top20_rows)
    ranked_found = bool(ranked_rows)
    top20_count_ok = len(top20_rows) == 20
    consistent_ok = top20_consistent(top20_rows, ranked_rows)
    gate_ok = source_gate_ok and read51a_ok and top20_found and ranked_found and top20_count_ok and consistent_ok

    formula_warning = "INSUFFICIENT_FORMULA_EVIDENCE_FROM_V18_51A" if to_int(read51a.get("INSUFFICIENT_FORMULA_EVIDENCE_COUNT")) > 0 else "NO_FORMULA_WARNING"
    exact_formula_reconstructed = "FALSE"
    official_weight_rewrite_attempted = "FALSE"

    sorted_rows = sorted_ranked(ranked_rows)
    official_top = [clean(r.get("ticker")).upper() for r in sorted_rows[:20]]
    official_rank = {clean(r.get("ticker")).upper(): i + 1 for i, r in enumerate(sorted_rows)}
    official_comp = {clean(r.get("ticker")).upper(): clean(r.get("composite_candidate_score")) for r in sorted_rows}

    scenarios: list[dict[str, str]] = []
    rankings: list[dict[str, str]] = []
    top20_comp: list[dict[str, str]] = []

    # Scenario helpers
    def emit_scenario(name: str, stype: str, confidence: str, cols_used: list[str], skipped: list[str], notes: str, score_map: dict[str, float] | None) -> None:
        scenarios.append(
            {
                "scenario_name": name,
                "scenario_type": stype,
                "formula_confidence": confidence,
                "columns_used": ";".join(cols_used),
                "skipped_columns": ";".join(skipped),
                "notes": notes,
                "official_ranking_changed": "FALSE",
                "official_weight_changed": "FALSE",
            }
        )
        if stype == "SKIPPED_INSUFFICIENT_COLUMNS" or score_map is None:
            return
        ranked_shadow = sorted(
            [r for r in sorted_rows if clean(r.get("ticker")).upper() in score_map],
            key=lambda r: (
                -score_map.get(clean(r.get("ticker")).upper(), -10**9),
                to_int(r.get("rank")) or 10**9,
                clean(r.get("ticker")).upper(),
            ),
        )
        shadow_rank = {clean(r.get("ticker")).upper(): i + 1 for i, r in enumerate(ranked_shadow)}
        shadow_top = [clean(r.get("ticker")).upper() for r in ranked_shadow[:20]]
        for r in ranked_shadow:
            t = clean(r.get("ticker")).upper()
            in_o = t in official_top
            in_s = t in shadow_top
            rankings.append(
                {
                    "scenario_name": name,
                    "ticker": t,
                    "official_rank": str(official_rank.get(t, "")),
                    "official_composite_candidate_score": official_comp.get(t, ""),
                    "shadow_score": fmt(score_map.get(t)),
                    "shadow_rank": str(shadow_rank.get(t, "")),
                    "rank_delta": str((shadow_rank.get(t, 0) - official_rank.get(t, 0)) if t in official_rank else ""),
                    "in_official_top20": bool_text(in_o),
                    "in_shadow_top20": bool_text(in_s),
                    "top20_membership_change": "UNCHANGED" if in_o == in_s else ("NEW_IN_SHADOW_TOP20" if in_s else "DROPPED_FROM_SHADOW_TOP20"),
                    "scenario_type": stype,
                    "formula_confidence": confidence,
                }
            )
        overlap = len(set(official_top) & set(shadow_top))
        changed = 20 - overlap
        new_entries = sorted(set(shadow_top) - set(official_top))
        dropped = sorted(set(official_top) - set(shadow_top))
        deltas = [abs((shadow_rank.get(t, 0) - official_rank.get(t, 0))) for t in set(official_top) & set(shadow_top)]
        avg_delta = sum(deltas) / len(deltas) if deltas else 0.0
        max_delta = max(deltas) if deltas else 0.0
        avg_shadow_top = sum(score_map.get(t, 0.0) for t in shadow_top) / len(shadow_top) if shadow_top else 0.0
        top20_comp.append(
            {
                "scenario_name": name,
                "scenario_type": stype,
                "formula_confidence": confidence,
                "official_top20_count": "20",
                "shadow_top20_count": str(len(shadow_top)),
                "top20_overlap_count": str(overlap),
                "top20_changed_count": str(changed),
                "new_entries": ";".join(new_entries),
                "dropped_entries": ";".join(dropped),
                "avg_abs_rank_delta_top20": fmt(avg_delta),
                "max_abs_rank_delta_top20": fmt(max_delta),
                "avg_shadow_score_top20": fmt(avg_shadow_top),
                "notes": notes,
            }
        )

    # Baselines
    baseline_score = {}
    for r in sorted_rows:
        t = clean(r.get("ticker")).upper()
        rk = official_rank.get(t, 10**9)
        baseline_score[t] = -float(rk)
    emit_scenario(
        "CURRENT_BASELINE",
        "BASELINE",
        "OFFICIAL_BASELINE",
        ["rank"],
        [],
        "Uses existing official rank as baseline mirror; no formula rewrite.",
        baseline_score,
    )

    comp_vals, comp_status = zscore_map(sorted_rows, "composite_candidate_score")
    if comp_status == "OK":
        emit_scenario(
            "COMPOSITE_ONLY_BASELINE",
            "BASELINE",
            "OFFICIAL_BASELINE",
            ["composite_candidate_score"],
            [],
            "Sort proxy by existing composite score only.",
            comp_vals,
        )
    else:
        emit_scenario(
            "COMPOSITE_ONLY_BASELINE",
            "SKIPPED_INSUFFICIENT_COLUMNS",
            "INSUFFICIENT",
            [],
            [f"composite_candidate_score:{comp_status}"],
            "Composite column insufficient.",
            None,
        )

    fac_vals, fac_status = zscore_map(sorted_rows, "factor_score")
    if fac_status == "OK":
        emit_scenario(
            "FACTOR_SCORE_HEAVY_PROXY",
            "PROXY_SHADOW_SCENARIO",
            "LOW_PROXY",
            ["factor_score"],
            [],
            "Proxy only; factor_score emphasis.",
            fac_vals,
        )
    else:
        emit_scenario(
            "FACTOR_SCORE_HEAVY_PROXY",
            "SKIPPED_INSUFFICIENT_COLUMNS",
            "INSUFFICIENT",
            [],
            [f"factor_score:{fac_status}"],
            "factor_score insufficient.",
            None,
        )

    tech_vals, tech_status = zscore_map(sorted_rows, "technical_score")
    if tech_status == "OK":
        emit_scenario(
            "TECHNICAL_SCORE_HEAVY_PROXY",
            "PROXY_SHADOW_SCENARIO",
            "LOW_PROXY",
            ["technical_score"],
            [],
            "Proxy only; technical_score emphasis.",
            tech_vals,
        )
    else:
        emit_scenario(
            "TECHNICAL_SCORE_HEAVY_PROXY",
            "SKIPPED_INSUFFICIENT_COLUMNS",
            "INSUFFICIENT",
            [],
            [f"technical_score:{tech_status}"],
            "technical_score insufficient.",
            None,
        )

    if fac_status == "OK" and tech_status == "OK":
        bal = {t: 0.5 * fac_vals.get(t, 0.0) + 0.5 * tech_vals.get(t, 0.0) for t in set(fac_vals) & set(tech_vals)}
        emit_scenario(
            "BALANCED_FACTOR_TECHNICAL_PROXY",
            "PROXY_SHADOW_SCENARIO",
            "MEDIUM_PROXY",
            ["factor_score", "technical_score"],
            [],
            "Proxy blend of factor and technical scores.",
            bal,
        )
    else:
        emit_scenario(
            "BALANCED_FACTOR_TECHNICAL_PROXY",
            "SKIPPED_INSUFFICIENT_COLUMNS",
            "INSUFFICIENT",
            [],
            [f"factor_score:{fac_status}", f"technical_score:{tech_status}"],
            "Requires both factor_score and technical_score with coverage/variance.",
            None,
        )

    risk_candidates = [c for c in ranked_cols if any(k in c.lower() for k in ["fresh", "source", "authoritative", "risk", "warning", "stale"])]
    penalties, used_risk, skipped_risk = make_risk_penalty(sorted_rows, risk_candidates[:8])
    if penalties and comp_status == "OK":
        risk_score = {}
        for t in comp_vals:
            risk_score[t] = comp_vals.get(t, 0.0) - 0.35 * penalties.get(t, 0.0)
        emit_scenario(
            "RISK_CONTROL_PROXY",
            "PROXY_SHADOW_SCENARIO",
            "LOW_PROXY",
            ["composite_candidate_score"] + used_risk,
            skipped_risk,
            "Proxy composite score with risk/source/freshness penalties.",
            risk_score,
        )
    else:
        emit_scenario(
            "RISK_CONTROL_PROXY",
            "SKIPPED_INSUFFICIENT_COLUMNS",
            "INSUFFICIENT",
            used_risk,
            skipped_risk + ([] if comp_status == "OK" else [f"composite_candidate_score:{comp_status}"]),
            "Risk proxy skipped due insufficient columns.",
            None,
        )

    # Entry signal overlay (annotation-aware; not official)
    d1_map = {clean(r.get("ticker")).upper(): clean(r.get("entry_candidate_flag")).upper() == "TRUE" for r in d1_rows if clean(r.get("strategy_id")) == "PULLBACK_10D_20D"}
    d2_map = {clean(r.get("ticker")).upper(): clean(r.get("entry_candidate_flag")).upper() == "TRUE" for r in d2_rows if clean(r.get("strategy_id")) == "MOMENTUM_BREAKOUT"}
    if comp_status == "OK":
        entry_score = {}
        for t, base in comp_vals.items():
            bonus = 0.0
            if d1_map.get(t):
                bonus += 0.10
            if d2_map.get(t):
                bonus += 0.10
            entry_score[t] = base + bonus
        emit_scenario(
            "ENTRY_SIGNAL_AWARE_PROXY",
            "ENTRY_SIGNAL_OVERLAY_PROXY",
            "LOW_PROXY",
            ["composite_candidate_score", "D1_PULLBACK_FLAG", "D2_MOMENTUM_FLAG"],
            [],
            "Research-only overlay bonus from D1/D2 entry signals; not official ranking factor.",
            entry_score,
        )
    else:
        emit_scenario(
            "ENTRY_SIGNAL_AWARE_PROXY",
            "SKIPPED_INSUFFICIENT_COLUMNS",
            "INSUFFICIENT",
            [],
            [f"composite_candidate_score:{comp_status}"],
            "Entry overlay requires composite baseline.",
            None,
        )

    # summary
    total_scenarios = len(scenarios)
    baseline_scenarios = len([s for s in scenarios if s["scenario_type"] == "BASELINE"])
    proxy_scenarios = len([s for s in scenarios if s["scenario_type"] in {"PROXY_SHADOW_SCENARIO", "ENTRY_SIGNAL_OVERLAY_PROXY"}])
    skipped_scenarios = len([s for s in scenarios if s["scenario_type"] == "SKIPPED_INSUFFICIENT_COLUMNS"])
    with_change = [r for r in top20_comp if to_int(r.get("top20_changed_count")) > 0]
    scenarios_with_change = len(with_change)
    max_changed = max([to_int(r.get("top20_changed_count")) for r in top20_comp] or [0])
    stable_row = min(top20_comp, key=lambda r: (to_int(r.get("top20_changed_count")), to_float(r.get("avg_abs_rank_delta_top20")) or 0.0), default=None)
    disruptive_row = max(top20_comp, key=lambda r: (to_int(r.get("top20_changed_count")), to_float(r.get("avg_abs_rank_delta_top20")) or 0.0), default=None)
    most_stable = clean(stable_row.get("scenario_name")) if stable_row else ""
    most_disruptive = clean(disruptive_row.get("scenario_name")) if disruptive_row else ""
    final_reco = "V18.52A Backtest Readiness Audit" if proxy_scenarios > 0 else "NEED_MORE_FACTOR_COLUMNS_BEFORE_WEIGHT_RESEARCH"

    status = "PASS" if gate_ok else "WARN_V18_51B_SOURCE_GATE_NOT_READY"
    scenario_written = ranking_written = top20_written = summary_written = report_written = current_report_written = "FALSE"
    if gate_ok:
        write_csv(root / OUT_SCENARIOS, scenarios, SCENARIO_FIELDS)
        scenario_written = "TRUE"
        write_csv(root / OUT_RANKINGS, rankings, RANKING_FIELDS)
        ranking_written = "TRUE"
        write_csv(root / OUT_TOP20_COMP, top20_comp, TOP20_COMP_FIELDS)
        top20_written = "TRUE"
        write_csv(
            root / OUT_SUMMARY,
            [
                {
                    "total_scenarios": str(total_scenarios),
                    "baseline_scenarios": str(baseline_scenarios),
                    "proxy_scenarios": str(proxy_scenarios),
                    "skipped_scenarios": str(skipped_scenarios),
                    "scenarios_with_top20_change": str(scenarios_with_change),
                    "max_top20_changed_count": str(max_changed),
                    "most_stable_scenario": most_stable,
                    "most_disruptive_scenario": most_disruptive,
                    "formula_evidence_warning": formula_warning,
                    "final_recommendation": final_reco,
                }
            ],
            SUMMARY_FIELDS,
        )
        summary_written = "TRUE"
        report = "\n".join(
            [
                f"# {PATCH_VERSION} Shadow Weight Simulation",
                "",
                f"- STATUS: `{status}`",
                "- Reporting-only and shadow-only simulation layer.",
                "- Does not change official ranking logic or official weights.",
                "- Does not reconstruct official ranking formula.",
                "- Scenarios are conservative proxy simulations due insufficient formula evidence from V18.51A.",
                "- Rank-like fields are ranking mechanics, not independent alpha factors.",
                "- D1/D2 entry signals are research-only overlays, not official ranking factors.",
                "- Top20 changes are hypothetical only.",
                "",
                "## Scenario Summary",
                f"- total_scenarios: `{total_scenarios}`",
                f"- proxy_scenarios: `{proxy_scenarios}`",
                f"- skipped_scenarios: `{skipped_scenarios}`",
                f"- scenarios_with_top20_change: `{scenarios_with_change}`",
                f"- max_top20_changed_count: `{max_changed}`",
                f"- most_stable_scenario: `{most_stable}`",
                f"- most_disruptive_scenario: `{most_disruptive}`",
                "",
                "## Recommendation",
                f"- `{final_reco}`",
            ]
        ) + "\n"
        write_text(root / OUT_REPORT, report)
        write_text(root / OUT_CURRENT_REPORT, report)
        report_written = current_report_written = "TRUE"

    values = {
        "STATUS": status,
        "PATCH_VERSION": PATCH_VERSION,
        "PATCH_NAME": PATCH_NAME,
        "REPORTING_ONLY": "TRUE",
        "SHADOW_SIMULATION_ONLY": "TRUE",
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
        "SOURCE_GATE_OK": bool_text(source_gate_ok and top20_found and ranked_found and consistent_ok and top20_count_ok),
        "V18_51A_SOURCE_OK": bool_text(read51a_ok),
        "CURRENT_TOP20_FOUND": bool_text(top20_found),
        "CURRENT_RANKED_FOUND": bool_text(ranked_found),
        "CURRENT_TOP20_ROW_COUNT": str(len(top20_rows)),
        "CURRENT_RANKED_ROW_COUNT": str(len(ranked_rows)),
        "EXACT_FORMULA_RECONSTRUCTED": exact_formula_reconstructed,
        "OFFICIAL_WEIGHT_REWRITE_ATTEMPTED": official_weight_rewrite_attempted,
        "PROXY_SCENARIO_COUNT": str(proxy_scenarios),
        "SKIPPED_SCENARIO_COUNT": str(skipped_scenarios),
        "SCENARIOS_WITH_TOP20_CHANGE": str(scenarios_with_change),
        "MAX_TOP20_CHANGED_COUNT": str(max_changed),
        "FORMULA_EVIDENCE_WARNING": formula_warning,
        "FINAL_NEXT_STEP": final_reco,
    }
    write_text(root / OUT_READ_FIRST, "\n".join(f"{k}: {values.get(k, '')}" for k in READ_FIRST_ORDER) + "\n")

    print(f"STATUS: {values['STATUS']}")
    print(f"SOURCE_GATE_OK: {values['SOURCE_GATE_OK']}")
    print(f"V18_51A_SOURCE_OK: {values['V18_51A_SOURCE_OK']}")
    print(f"PROXY_SCENARIO_COUNT: {values['PROXY_SCENARIO_COUNT']}")
    print(f"SKIPPED_SCENARIO_COUNT: {values['SKIPPED_SCENARIO_COUNT']}")
    return 0 if status == "PASS" else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="V18.51B shadow weight simulation (reporting-only).")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
