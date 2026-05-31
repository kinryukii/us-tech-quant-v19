from __future__ import annotations

import argparse
import csv
import math
from collections import Counter
from pathlib import Path
from statistics import mean, pstdev
from typing import Iterable, Sequence


PATCH_VERSION = "V18.51A"
PATCH_NAME = "FACTOR_IMPACT_ABLATION_AUDIT"

READ50B = "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt"
READ50D1 = "outputs/v18/ops/V18_50D1_READ_FIRST.txt"
READ50D2 = "outputs/v18/ops/V18_50D2_READ_FIRST.txt"
CURRENT_RANKED = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
CURRENT_TOP20 = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
ACTION_PACKET = "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv"
D1_MATRIX = "outputs/v18/strategy_research/V18_50D1_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
D2_MATRIX = "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"

OUT_FACTOR_INVENTORY = "outputs/v18/factor_audit/V18_51A_FACTOR_INVENTORY.csv"
OUT_FACTOR_IMPACT = "outputs/v18/factor_audit/V18_51A_FACTOR_IMPACT_AUDIT.csv"
OUT_ABLATION = "outputs/v18/factor_audit/V18_51A_FACTOR_ABLATION_SUMMARY.csv"
OUT_TOP20_EXPLAIN = "outputs/v18/factor_audit/V18_51A_TOP20_FACTOR_EXPLANATION.csv"
OUT_REPORT = "outputs/v18/read_center/V18_51A_FACTOR_IMPACT_ABLATION_AUDIT_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_FACTOR_IMPACT_ABLATION_AUDIT.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_51A_READ_FIRST.txt"


INVENTORY_FIELDS = [
    "factor_or_module",
    "source_column_or_module",
    "factor_category",
    "officially_used_in_ranking",
    "classification_basis",
    "source_status",
]

IMPACT_FIELDS = [
    "factor_name",
    "factor_category",
    "officially_used_in_ranking",
    "source_column",
    "non_null_count",
    "coverage_pct",
    "mean",
    "stddev",
    "min",
    "max",
    "top20_mean",
    "non_top20_mean",
    "top20_minus_non_top20",
    "rank_correlation",
    "composite_score_correlation",
    "interpretation",
]

ABLATION_FIELDS = [
    "scenario_name",
    "scenario_type",
    "top20_overlap_count",
    "top20_changed_count",
    "rank_shift_avg",
    "rank_shift_max",
    "new_entries",
    "dropped_entries",
    "notes_on_formula_confidence",
]

TOP20_EXPLAIN_FIELDS = [
    "rank",
    "ticker",
    "composite_candidate_score",
    "factor_score",
    "technical_score",
    "main_positive_driver",
    "main_negative_driver",
    "official_ranking_dependency_summary",
    "likely_entry_signal_notes",
    "risk_or_shadow_notes",
    "factor_audit_warning",
]

READ_FIRST_ORDER = [
    "STATUS",
    "PATCH_VERSION",
    "PATCH_NAME",
    "REPORTING_ONLY",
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
    "CURRENT_TOP20_FOUND",
    "CURRENT_RANKED_FOUND",
    "CURRENT_TOP20_ROW_COUNT",
    "CURRENT_RANKED_ROW_COUNT",
    "FACTOR_INVENTORY_WRITTEN",
    "FACTOR_IMPACT_AUDIT_WRITTEN",
    "FACTOR_ABLATION_SUMMARY_WRITTEN",
    "TOP20_FACTOR_EXPLANATION_WRITTEN",
    "OFFICIAL_FACTOR_COUNT",
    "REPORT_ONLY_MODULE_COUNT",
    "SHADOW_ONLY_MODULE_COUNT",
    "UNKNOWN_OR_UNMAPPED_COUNT",
    "EXACT_ABLATION_COUNT",
    "PROXY_SENSITIVITY_COUNT",
    "INSUFFICIENT_FORMULA_EVIDENCE_COUNT",
    "FINAL_NEXT_STEP",
]

SAFETY_FIELDS = {
    "REPORTING_ONLY": "TRUE",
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
}


def clean(value: object) -> str:
    return str(value or "").strip()


def bool_text(v: bool) -> str:
    return "TRUE" if v else "FALSE"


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


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 3 or len(xs) != len(ys):
        return None
    mx = mean(xs)
    my = mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    denx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    deny = math.sqrt(sum((y - my) ** 2 for y in ys))
    if denx == 0 or deny == 0:
        return None
    return num / (denx * deny)


def classify_column(col: str) -> tuple[str, str, str]:
    c = col.lower()
    if c in {"composite_candidate_score"}:
        return "OFFICIAL_SCORE_COMPONENT", "TRUE", "explicit_official_composite"
    if c in {"factor_score", "technical_score"}:
        return "OFFICIAL_SCORE_COMPONENT", "TRUE", "explicit_component_score"
    if c in {"rank"}:
        return "OFFICIAL_RANKING_FACTOR", "TRUE", "explicit_rank_output"
    if "latest_price_date" in c or "fresh" in c or "source" in c or "authoritative" in c:
        return "DATA_QUALITY_FILTER", "FALSE", "freshness_or_source_validity"
    if "risk" in c or "warning" in c or "event" in c or "options" in c:
        return "RISK_WARNING", "FALSE", "risk_layer_signal"
    if "pullback" in c or "breakout" in c or "entry" in c:
        return "ENTRY_SIGNAL", "FALSE", "entry_timing_or_research_signal"
    if "exit" in c or "reduce" in c or "trim" in c:
        return "EXIT_SIGNAL_CANDIDATE", "FALSE", "exit_or_reduce_candidate"
    if "position" in c:
        return "POSITION_SIGNAL_CANDIDATE", "FALSE", "position_management_candidate"
    if "kdj" in c or "macd" in c or "shadow" in c:
        return "SHADOW_ONLY", "FALSE", "shadow_only_field"
    if any(k in c for k in ["growth", "revenue", "earnings", "margin", "quality", "momentum", "liquidity", "relative"]):
        return "OFFICIAL_RANKING_FACTOR", "UNKNOWN", "domain_factor_like_field"
    return "UNKNOWN_OR_UNMAPPED", "UNKNOWN", "no_rule_match"


def sorted_ranked(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return sorted(rows, key=lambda r: (to_int(r.get("rank")) or 10**9, clean(r.get("ticker")).upper()))


def top20_consistent(top20: list[dict[str, str]], ranked: list[dict[str, str]]) -> bool:
    if not top20 or not ranked:
        return False
    ranked20 = sorted_ranked(ranked)[: len(top20)]
    top_tickers = [clean(r.get("ticker")).upper() for r in sorted_ranked(top20)]
    ranked_tickers = [clean(r.get("ticker")).upper() for r in ranked20]
    return top_tickers == ranked_tickers


def discrimination_label(coverage: float, std: float | None, delta: float | None) -> str:
    if coverage < 0.5:
        return "LOW_COVERAGE"
    if std is None or std == 0:
        return "CONSTANT_OR_NEAR_CONSTANT"
    if delta is None:
        return "UNKNOWN"
    ad = abs(delta)
    if ad >= 0.75 * std:
        return "HIGH_DISCRIMINATION"
    if ad >= 0.35 * std:
        return "MEDIUM_DISCRIMINATION"
    return "LOW_DISCRIMINATION"


def collect_numeric_columns(rows: list[dict[str, str]], cols: list[str]) -> list[str]:
    numeric: list[str] = []
    for col in cols:
        vals = [to_float(r.get(col)) for r in rows]
        nn = [v for v in vals if v is not None]
        if len(nn) >= 3:
            numeric.append(col)
    return numeric


def run(root: Path) -> int:
    read50b = read_kv(root / READ50B)
    read50d1 = read_kv(root / READ50D1)
    read50d2 = read_kv(root / READ50D2)
    ranked_rows, ranked_cols = read_csv(root / CURRENT_RANKED)
    top20_rows, _ = read_csv(root / CURRENT_TOP20)
    d1_rows, _ = read_csv(root / D1_MATRIX)
    d2_rows, _ = read_csv(root / D2_MATRIX)

    source_gate_ok = (
        read50b.get("STATUS") == "PASS"
        and read50b.get("PATCH_VERSION") == "V18.50B-R2"
        and read50b.get("SOLE_WRITER_AUDIT_OK") == "TRUE"
        and read50b.get("CURRENT_TOP20_WRITE_ALLOWED") == "TRUE"
    )
    current_top20_found = bool(top20_rows)
    current_ranked_found = bool(ranked_rows)
    top20_count_ok = len(top20_rows) == 20
    chain_ok = top20_consistent(top20_rows, ranked_rows)
    gate_ok = source_gate_ok and current_top20_found and current_ranked_found and top20_count_ok and chain_ok

    inventory_rows: list[dict[str, str]] = []
    col_counter = Counter(ranked_cols + [k for r in top20_rows for k in r.keys()])
    for col in sorted(col_counter.keys()):
        cat, used, basis = classify_column(col)
        inventory_rows.append(
            {
                "factor_or_module": col,
                "source_column_or_module": col,
                "factor_category": cat,
                "officially_used_in_ranking": used,
                "classification_basis": basis,
                "source_status": "FOUND",
            }
        )

    # Explicit modules / layers
    d1_status = "FOUND" if d1_rows else "MISSING_OPTIONAL_REPORT_SOURCE"
    d2_status = "FOUND" if d2_rows else "MISSING_OPTIONAL_REPORT_SOURCE"
    inventory_rows.extend(
        [
            {
                "factor_or_module": "V18_50D1_PULLBACK_10D_20D",
                "source_column_or_module": D1_MATRIX,
                "factor_category": "ENTRY_SIGNAL",
                "officially_used_in_ranking": "FALSE",
                "classification_basis": "research_strategy_matrix_layer",
                "source_status": d1_status,
            },
            {
                "factor_or_module": "V18_50D2_MOMENTUM_BREAKOUT",
                "source_column_or_module": D2_MATRIX,
                "factor_category": "ENTRY_SIGNAL",
                "officially_used_in_ranking": "FALSE",
                "classification_basis": "research_strategy_matrix_layer",
                "source_status": d2_status,
            },
            {
                "factor_or_module": "V18_READ_CENTER_EXPLAINABILITY",
                "source_column_or_module": "outputs/v18/read_center",
                "factor_category": "REPORT_ONLY",
                "officially_used_in_ranking": "FALSE",
                "classification_basis": "report_generation_layer",
                "source_status": "FOUND",
            },
            {
                "factor_or_module": "V18_40A_KDJ_MACD_SHADOW_LAYER",
                "source_column_or_module": "outputs/v18/read_center/V18_CURRENT_KDJ_MACD_SHADOW_REPORT.md",
                "factor_category": "SHADOW_ONLY",
                "officially_used_in_ranking": "FALSE",
                "classification_basis": "shadow_signal_report_layer",
                "source_status": "FOUND" if (root / "outputs/v18/read_center/V18_CURRENT_KDJ_MACD_SHADOW_REPORT.md").exists() else "MISSING_OPTIONAL_REPORT_SOURCE",
            },
        ]
    )

    top20_tickers = {clean(r.get("ticker")).upper() for r in top20_rows}
    non_top_rows = [r for r in ranked_rows if clean(r.get("ticker")).upper() not in top20_tickers]
    numeric_cols = collect_numeric_columns(ranked_rows, ranked_cols)
    impact_rows: list[dict[str, str]] = []
    for col in sorted(numeric_cols):
        cat, used, _ = classify_column(col)
        vals_all = [to_float(r.get(col)) for r in ranked_rows]
        vals_top = [to_float(r.get(col)) for r in ranked_rows if clean(r.get("ticker")).upper() in top20_tickers]
        vals_non = [to_float(r.get(col)) for r in non_top_rows]
        nn_all = [v for v in vals_all if v is not None]
        nn_top = [v for v in vals_top if v is not None]
        nn_non = [v for v in vals_non if v is not None]
        m_all = mean(nn_all) if nn_all else None
        sd = pstdev(nn_all) if len(nn_all) >= 2 else None
        m_top = mean(nn_top) if nn_top else None
        m_non = mean(nn_non) if nn_non else None
        delta = (m_top - m_non) if (m_top is not None and m_non is not None) else None
        cov = (len(nn_all) / len(ranked_rows)) if ranked_rows else 0.0
        rank_pairs_x: list[float] = []
        rank_pairs_y: list[float] = []
        comp_pairs_x: list[float] = []
        comp_pairs_y: list[float] = []
        for r in ranked_rows:
            xv = to_float(r.get(col))
            rv = to_float(r.get("rank"))
            cv = to_float(r.get("composite_candidate_score"))
            if xv is not None and rv is not None:
                rank_pairs_x.append(xv)
                rank_pairs_y.append(rv)
            if xv is not None and cv is not None:
                comp_pairs_x.append(xv)
                comp_pairs_y.append(cv)
        r_rank = pearson(rank_pairs_x, rank_pairs_y)
        r_comp = pearson(comp_pairs_x, comp_pairs_y)
        impact_rows.append(
            {
                "factor_name": col,
                "factor_category": cat,
                "officially_used_in_ranking": used,
                "source_column": col,
                "non_null_count": str(len(nn_all)),
                "coverage_pct": fmt(cov * 100.0),
                "mean": fmt(m_all),
                "stddev": fmt(sd),
                "min": fmt(min(nn_all) if nn_all else None),
                "max": fmt(max(nn_all) if nn_all else None),
                "top20_mean": fmt(m_top),
                "non_top20_mean": fmt(m_non),
                "top20_minus_non_top20": fmt(delta),
                "rank_correlation": fmt(r_rank),
                "composite_score_correlation": fmt(r_comp),
                "interpretation": discrimination_label(cov, sd, delta),
            }
        )

    # Shadow ablation / sensitivity only
    sorted_official = sorted_ranked(ranked_rows)
    official_top = [clean(r.get("ticker")).upper() for r in sorted_official[:20]]
    official_rank_map = {clean(r.get("ticker")).upper(): i + 1 for i, r in enumerate(sorted_official)}
    ablation_rows: list[dict[str, str]] = []
    exact_count = 0
    proxy_count = 0
    insuff_count = 0

    ablation_rows.append(
        {
            "scenario_name": "REMOVE_COMPONENT_EXACT_FORMULA",
            "scenario_type": "EXACT_COMPONENT_ABLATION",
            "top20_overlap_count": "",
            "top20_changed_count": "",
            "rank_shift_avg": "",
            "rank_shift_max": "",
            "new_entries": "",
            "dropped_entries": "",
            "notes_on_formula_confidence": "INSUFFICIENT_FORMULA_EVIDENCE",
        }
    )
    insuff_count += 1

    for col in ("factor_score", "technical_score"):
        if col not in ranked_cols:
            continue
        scenario_rows = [r for r in ranked_rows if to_float(r.get(col)) is not None]
        scenario_rows = sorted(
            scenario_rows,
            key=lambda r: (-(to_float(r.get(col)) or -10**9), to_int(r.get("rank")) or 10**9, clean(r.get("ticker")).upper()),
        )
        scen_top = [clean(r.get("ticker")).upper() for r in scenario_rows[:20]]
        overlap = len(set(official_top) & set(scen_top))
        changed = 20 - overlap
        new_entries = sorted(set(scen_top) - set(official_top))
        dropped = sorted(set(official_top) - set(scen_top))
        scenario_rank_map = {clean(r.get("ticker")).upper(): i + 1 for i, r in enumerate(scenario_rows)}
        shifts = []
        for t in set(official_top) & set(scen_top):
            shifts.append(abs((official_rank_map.get(t) or 0) - (scenario_rank_map.get(t) or 0)))
        shift_avg = mean(shifts) if shifts else 0.0
        shift_max = max(shifts) if shifts else 0.0
        ablation_rows.append(
            {
                "scenario_name": f"PROXY_RERANK_BY_{col.upper()}",
                "scenario_type": "PROXY_SENSITIVITY",
                "top20_overlap_count": str(overlap),
                "top20_changed_count": str(changed),
                "rank_shift_avg": fmt(shift_avg),
                "rank_shift_max": fmt(shift_max),
                "new_entries": ";".join(new_entries[:10]),
                "dropped_entries": ";".join(dropped[:10]),
                "notes_on_formula_confidence": "CORRELATION_OR_SENSITIVITY_PROXY",
            }
        )
        proxy_count += 1

    # Top20 explanation
    impact_by_name = {r["factor_name"]: r for r in impact_rows}
    ranked_means = {c: to_float(impact_by_name.get(c, {}).get("mean")) for c in numeric_cols}
    ranked_sds = {c: to_float(impact_by_name.get(c, {}).get("stddev")) for c in numeric_cols}
    candidate_driver_cols = [c for c in numeric_cols if c in {"factor_score", "technical_score"} or any(k in c.lower() for k in ["growth", "revenue", "earnings", "margin", "quality", "momentum", "liquidity"])]
    d1_counts = (read50d1.get("PULLBACK_10D_20D_CANDIDATE_COUNT", ""), read50d1.get("PULLBACK_10D_20D_BLOCKED_COUNT", ""))
    d2_counts = (read50d2.get("MOMENTUM_BREAKOUT_CANDIDATE_COUNT", ""), read50d2.get("MOMENTUM_BREAKOUT_BLOCKED_COUNT", ""))
    top20_explain_rows: list[dict[str, str]] = []
    for r in sorted_ranked(top20_rows):
        zscores: list[tuple[str, float]] = []
        for c in candidate_driver_cols:
            v = to_float(r.get(c))
            m = ranked_means.get(c)
            s = ranked_sds.get(c)
            if v is None or m is None or s is None or s == 0:
                continue
            zscores.append((c, (v - m) / s))
        zscores.sort(key=lambda x: x[1], reverse=True)
        pos = zscores[0][0] if zscores else "INSUFFICIENT_DRIVER_DATA"
        neg = zscores[-1][0] if zscores else "INSUFFICIENT_DRIVER_DATA"
        top20_explain_rows.append(
            {
                "rank": clean(r.get("rank")),
                "ticker": clean(r.get("ticker")).upper(),
                "composite_candidate_score": clean(r.get("composite_candidate_score")),
                "factor_score": clean(r.get("factor_score")),
                "technical_score": clean(r.get("technical_score")),
                "main_positive_driver": pos,
                "main_negative_driver": neg,
                "official_ranking_dependency_summary": "Official ordering follows existing current ranked outputs; V18.51A does not alter formula/weights.",
                "likely_entry_signal_notes": f"D1 pullback c/b={d1_counts[0]}/{d1_counts[1]}; D2 momentum c/b={d2_counts[0]}/{d2_counts[1]} (research-only).",
                "risk_or_shadow_notes": "Event/options/shadow modules treated as risk/report layers unless explicitly in official score fields.",
                "factor_audit_warning": "" if zscores else "INSUFFICIENT_FACTOR_COLUMN_COVERAGE",
            }
        )

    counts_by_cat = Counter(row["factor_category"] for row in inventory_rows)
    discr_counts = Counter(row["interpretation"] for row in impact_rows)

    status = "PASS" if gate_ok else "WARN_V18_51A_SOURCE_GATE_NOT_READY"
    factor_inventory_written = factor_impact_written = ablation_written = top20_explain_written = report_written = current_report_written = "FALSE"

    if gate_ok:
        write_csv(root / OUT_FACTOR_INVENTORY, inventory_rows, INVENTORY_FIELDS)
        factor_inventory_written = "TRUE"
        write_csv(root / OUT_FACTOR_IMPACT, impact_rows, IMPACT_FIELDS)
        factor_impact_written = "TRUE"
        write_csv(root / OUT_ABLATION, ablation_rows, ABLATION_FIELDS)
        ablation_written = "TRUE"
        write_csv(root / OUT_TOP20_EXPLAIN, top20_explain_rows, TOP20_EXPLAIN_FIELDS)
        top20_explain_written = "TRUE"
        report = "\n".join(
            [
                f"# {PATCH_VERSION} Factor Impact / Ablation Audit",
                "",
                f"- STATUS: `{status}`",
                "- Reporting-only audit. No official ranking logic/weight/trading changes.",
                "- Separates official score components, gates/data-quality filters, risk warnings, report-only and shadow layers.",
                "- D1/D2 are entry-signal research layers and not official ranking factors.",
                "",
                "## Source Gates",
                f"- SOURCE_GATE_OK: `{bool_text(source_gate_ok)}`",
                f"- CURRENT_TOP20_FOUND: `{bool_text(current_top20_found)}`",
                f"- CURRENT_RANKED_FOUND: `{bool_text(current_ranked_found)}`",
                f"- TOP20_CHAIN_CONSISTENT_WITH_RANKED: `{bool_text(chain_ok)}`",
                "",
                "## Classification Counts",
                f"- OFFICIAL_RANKING_FACTOR: `{counts_by_cat.get('OFFICIAL_RANKING_FACTOR', 0)}`",
                f"- OFFICIAL_SCORE_COMPONENT: `{counts_by_cat.get('OFFICIAL_SCORE_COMPONENT', 0)}`",
                f"- GATE_FILTER: `{counts_by_cat.get('GATE_FILTER', 0)}`",
                f"- DATA_QUALITY_FILTER: `{counts_by_cat.get('DATA_QUALITY_FILTER', 0)}`",
                f"- RISK_WARNING: `{counts_by_cat.get('RISK_WARNING', 0)}`",
                f"- ENTRY_SIGNAL: `{counts_by_cat.get('ENTRY_SIGNAL', 0)}`",
                f"- REPORT_ONLY: `{counts_by_cat.get('REPORT_ONLY', 0)}`",
                f"- SHADOW_ONLY: `{counts_by_cat.get('SHADOW_ONLY', 0)}`",
                f"- UNKNOWN_OR_UNMAPPED: `{counts_by_cat.get('UNKNOWN_OR_UNMAPPED', 0)}`",
                "",
                "## Impact Discrimination",
                f"- HIGH_DISCRIMINATION: `{discr_counts.get('HIGH_DISCRIMINATION', 0)}`",
                f"- MEDIUM_DISCRIMINATION: `{discr_counts.get('MEDIUM_DISCRIMINATION', 0)}`",
                f"- LOW_DISCRIMINATION: `{discr_counts.get('LOW_DISCRIMINATION', 0)}`",
                f"- LOW_COVERAGE: `{discr_counts.get('LOW_COVERAGE', 0)}`",
                f"- CONSTANT_OR_NEAR_CONSTANT: `{discr_counts.get('CONSTANT_OR_NEAR_CONSTANT', 0)}`",
                "",
                "## Ablation Limitations",
                "- Exact component ablation is only marked when formula evidence is explicit.",
                "- Where formula evidence is insufficient, proxy sensitivity scenarios are reported without overclaim.",
                "",
                "## Next",
                "- Recommend V18.51B Shadow Weight Simulation only after this report is PASS.",
            ]
        ) + "\n"
        write_text(root / OUT_REPORT, report)
        write_text(root / OUT_CURRENT_REPORT, report)
        report_written = current_report_written = "TRUE"

    values = {
        "STATUS": status,
        "PATCH_VERSION": PATCH_VERSION,
        "PATCH_NAME": PATCH_NAME,
        "SOURCE_GATE_OK": bool_text(gate_ok),
        "CURRENT_TOP20_FOUND": bool_text(current_top20_found),
        "CURRENT_RANKED_FOUND": bool_text(current_ranked_found),
        "CURRENT_TOP20_ROW_COUNT": str(len(top20_rows)),
        "CURRENT_RANKED_ROW_COUNT": str(len(ranked_rows)),
        "FACTOR_INVENTORY_WRITTEN": factor_inventory_written,
        "FACTOR_IMPACT_AUDIT_WRITTEN": factor_impact_written,
        "FACTOR_ABLATION_SUMMARY_WRITTEN": ablation_written,
        "TOP20_FACTOR_EXPLANATION_WRITTEN": top20_explain_written,
        "OFFICIAL_FACTOR_COUNT": str(counts_by_cat.get("OFFICIAL_RANKING_FACTOR", 0) + counts_by_cat.get("OFFICIAL_SCORE_COMPONENT", 0)),
        "REPORT_ONLY_MODULE_COUNT": str(counts_by_cat.get("REPORT_ONLY", 0)),
        "SHADOW_ONLY_MODULE_COUNT": str(counts_by_cat.get("SHADOW_ONLY", 0)),
        "UNKNOWN_OR_UNMAPPED_COUNT": str(counts_by_cat.get("UNKNOWN_OR_UNMAPPED", 0)),
        "EXACT_ABLATION_COUNT": str(exact_count),
        "PROXY_SENSITIVITY_COUNT": str(proxy_count),
        "INSUFFICIENT_FORMULA_EVIDENCE_COUNT": str(insuff_count),
        "FINAL_NEXT_STEP": "V18.51B Shadow Weight Simulation" if status == "PASS" else "FIX_SOURCE_GATES_THEN_RERUN_V18_51A",
        **SAFETY_FIELDS,
    }
    write_text(root / OUT_READ_FIRST, "\n".join(f"{k}: {values.get(k, '')}" for k in READ_FIRST_ORDER) + "\n")

    print(f"STATUS: {values['STATUS']}")
    print(f"SOURCE_GATE_OK: {values['SOURCE_GATE_OK']}")
    print(f"FACTOR_INVENTORY_WRITTEN: {values['FACTOR_INVENTORY_WRITTEN']}")
    print(f"FACTOR_IMPACT_AUDIT_WRITTEN: {values['FACTOR_IMPACT_AUDIT_WRITTEN']}")
    print(f"FACTOR_ABLATION_SUMMARY_WRITTEN: {values['FACTOR_ABLATION_SUMMARY_WRITTEN']}")
    print(f"TOP20_FACTOR_EXPLANATION_WRITTEN: {values['TOP20_FACTOR_EXPLANATION_WRITTEN']}")
    return 0 if values["STATUS"] == "PASS" else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="V18.51A factor impact / ablation audit (reporting-only).")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
