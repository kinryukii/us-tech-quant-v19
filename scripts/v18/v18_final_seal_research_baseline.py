from __future__ import annotations

import argparse
import csv
import hashlib
from datetime import date
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V18_FINAL_SEAL"
PATCH_NAME = "FINAL_RESEARCH_BASELINE_SEAL"

OUT_DIR = "outputs/v18/final_seal"
OUT_SUMMARY = f"{OUT_DIR}/V18_FINAL_SEAL_BASELINE_SUMMARY.csv"
OUT_MODULES = f"{OUT_DIR}/V18_FINAL_SEAL_MODULE_INVENTORY.csv"
OUT_PROTECTED = f"{OUT_DIR}/V18_FINAL_SEAL_PROTECTED_FILES.csv"
OUT_LIMITS = f"{OUT_DIR}/V18_FINAL_SEAL_KNOWN_LIMITATIONS.csv"
OUT_VALID = f"{OUT_DIR}/V18_FINAL_SEAL_VALIDATION_SUMMARY.csv"
OUT_REPORT = "outputs/v18/read_center/V18_FINAL_SEAL_RESEARCH_BASELINE_REPORT.md"
OUT_CURRENT_REPORT = "outputs/v18/read_center/V18_CURRENT_FINAL_SEAL_RESEARCH_BASELINE.md"
OUT_READ_FIRST = "outputs/v18/ops/V18_FINAL_SEAL_READ_FIRST.txt"


REQUIRED_INPUTS = [
    "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt",
    "outputs/v18/ops/V18_50A_READ_FIRST.txt",
    "outputs/v18/ops/V18_50C_READ_FIRST.txt",
    "outputs/v18/ops/V18_50D1_READ_FIRST.txt",
    "outputs/v18/ops/V18_50D2_READ_FIRST.txt",
    "outputs/v18/ops/V18_51A_READ_FIRST.txt",
    "outputs/v18/ops/V18_51B_READ_FIRST.txt",
    "outputs/v18/ops/V18_52A_READ_FIRST.txt",
    "outputs/v18/ops/V18_52B_READ_FIRST.txt",
    "outputs/v18/ops/V18_53A_READ_FIRST.txt",
    "outputs/v18/ops/V18_53B_READ_FIRST.txt",
    "outputs/v18/ops/V18_53C_READ_FIRST.txt",
    "outputs/v18/ops/V18_53D_READ_FIRST.txt",
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
    "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv",
    "outputs/v18/decision_research/V18_53B_TRADING_DECISION_MATRIX.csv",
    "outputs/v18/decision_research/V18_53C_EXIT_STRATEGY_MATRIX.csv",
    "outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv",
]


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


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest().upper()


def resolve_path(root: Path, rel: str) -> tuple[Path, bool, str]:
    p = root / rel
    if p.exists():
        return p, True, rel
    name = Path(rel).name
    cands = list((root / "outputs" / "v18").rglob(name))
    if cands:
        return cands[0], True, str(cands[0].relative_to(root))
    return p, False, rel


def count_by_strategy(rows: list[dict[str, str]], key: str = "strategy_id") -> dict[str, int]:
    out: dict[str, int] = {}
    for r in rows:
        s = clean(r.get(key)).upper()
        out[s] = out.get(s, 0) + 1
    return out


def run(root: Path) -> int:
    resolved_inputs: list[dict[str, object]] = []
    input_map: dict[str, Path] = {}
    missing_required = False
    for rel in REQUIRED_INPUTS:
        p, ok, used = resolve_path(root, rel)
        resolved_inputs.append({"expected_path": rel, "resolved_path": used, "exists": bool_text(ok)})
        if ok:
            input_map[rel] = p
        else:
            missing_required = True

    rf50b = read_kv(input_map.get("outputs/v18/ops/V18_50B_R2_READ_FIRST.txt", root / "_missing_"))
    rf50a = read_kv(input_map.get("outputs/v18/ops/V18_50A_READ_FIRST.txt", root / "_missing_"))
    rf50c = read_kv(input_map.get("outputs/v18/ops/V18_50C_READ_FIRST.txt", root / "_missing_"))
    rf50d1 = read_kv(input_map.get("outputs/v18/ops/V18_50D1_READ_FIRST.txt", root / "_missing_"))
    rf50d2 = read_kv(input_map.get("outputs/v18/ops/V18_50D2_READ_FIRST.txt", root / "_missing_"))
    rf51a = read_kv(input_map.get("outputs/v18/ops/V18_51A_READ_FIRST.txt", root / "_missing_"))
    rf51b = read_kv(input_map.get("outputs/v18/ops/V18_51B_READ_FIRST.txt", root / "_missing_"))
    rf52a = read_kv(input_map.get("outputs/v18/ops/V18_52A_READ_FIRST.txt", root / "_missing_"))
    rf52b = read_kv(input_map.get("outputs/v18/ops/V18_52B_READ_FIRST.txt", root / "_missing_"))
    rf53a = read_kv(input_map.get("outputs/v18/ops/V18_53A_READ_FIRST.txt", root / "_missing_"))
    rf53b = read_kv(input_map.get("outputs/v18/ops/V18_53B_READ_FIRST.txt", root / "_missing_"))
    rf53c = read_kv(input_map.get("outputs/v18/ops/V18_53C_READ_FIRST.txt", root / "_missing_"))
    rf53d = read_kv(input_map.get("outputs/v18/ops/V18_53D_READ_FIRST.txt", root / "_missing_"))

    top20_rows, _ = read_csv(input_map.get("outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv", root / "_missing_"))
    ranked_rows, _ = read_csv(input_map.get("outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv", root / "_missing_"))
    d2_rows, _ = read_csv(input_map.get("outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv", root / "_missing_"))
    d53b_rows, _ = read_csv(input_map.get("outputs/v18/decision_research/V18_53B_TRADING_DECISION_MATRIX.csv", root / "_missing_"))
    d53c_rows, _ = read_csv(input_map.get("outputs/v18/decision_research/V18_53C_EXIT_STRATEGY_MATRIX.csv", root / "_missing_"))
    d53d_rows, _ = read_csv(input_map.get("outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv", root / "_missing_"))

    source_checks = [
        ("V18_50B_R2_SOURCE_OK", rf50b.get("STATUS") == "PASS" and rf50b.get("PATCH_VERSION") == "V18.50B-R2"),
        ("V18_50A_SOURCE_OK", clean(rf50a.get("STATUS")).startswith("PASS")),
        ("V18_50C_SOURCE_OK", clean(rf50c.get("STATUS")).startswith("PASS")),
        ("V18_50D1_SOURCE_OK", rf50d1.get("STATUS") == "PASS"),
        ("V18_50D2_SOURCE_OK", rf50d2.get("STATUS") == "PASS"),
        ("V18_51A_SOURCE_OK", rf51a.get("STATUS") == "PASS"),
        ("V18_51B_SOURCE_OK", rf51b.get("STATUS") == "PASS"),
        ("V18_52A_SOURCE_OK", clean(rf52a.get("STATUS")) in {"PASS", "WARN"}),
        ("V18_52B_SOURCE_OK", clean(rf52b.get("STATUS")) in {"PASS", "WARN"}),
        ("V18_53A_SOURCE_OK", rf53a.get("STATUS") == "PASS"),
        ("V18_53B_SOURCE_OK", rf53b.get("STATUS") == "PASS"),
        ("V18_53C_SOURCE_OK", rf53c.get("STATUS") == "PASS"),
        ("V18_53D_SOURCE_OK", rf53d.get("STATUS") == "PASS"),
    ]
    source_gate_ok = all(v for _, v in source_checks)

    d2_counts = count_by_strategy(d2_rows, "strategy_id")
    d2_60_ok = (
        len(d2_rows) == 60
        and d2_counts.get("BASELINE_TOP20", 0) == 20
        and d2_counts.get("PULLBACK_10D_20D", 0) == 20
        and d2_counts.get("MOMENTUM_BREAKOUT", 0) == 20
    )

    row_checks = [
        ("TOP20_ROW_COUNT_IS_20", len(top20_rows) == 20),
        ("RANKED_NONZERO", len(ranked_rows) > 0),
        ("D2_MATRIX_60_ROWS_SPLIT_VALID", d2_60_ok),
        ("V18_53B_MATRIX_20_ROWS", len(d53b_rows) == 20),
        ("V18_53C_MATRIX_20_ROWS", len(d53c_rows) == 20),
        ("V18_53D_MATRIX_20_ROWS", len(d53d_rows) == 20),
    ]

    protected_defs = [
        ("outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv", "PROTECTED_TOP20_ALIAS"),
        ("outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv", "PROTECTED_RANKED_ALIAS"),
        ("outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv", "PROTECTED_ACTION_PACKET"),
        ("outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv", "RESEARCH_D2_MATRIX"),
        ("outputs/v18/decision_research/V18_53B_TRADING_DECISION_MATRIX.csv", "RESEARCH_DECISION_MATRIX"),
        ("outputs/v18/decision_research/V18_53C_EXIT_STRATEGY_MATRIX.csv", "RESEARCH_EXIT_MATRIX"),
        ("outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv", "RESEARCH_POSITION_MATRIX"),
    ]
    protected_rows: list[dict[str, object]] = []
    for rel, role in protected_defs:
        p, ok, used = resolve_path(root, rel)
        rows, _ = read_csv(p) if ok and p.suffix.lower() == ".csv" else ([], [])
        protected_rows.append(
            {
                "role": role,
                "expected_path": rel,
                "resolved_path": used,
                "exists": bool_text(ok),
                "row_count": str(len(rows)) if ok else "",
                "sha256": sha256(p) if ok else "",
            }
        )

    # Safety boundary checks (read-only assertions from READ_FIRST + matrixes)
    def all_false(rows: list[dict[str, str]], key: str) -> bool:
        return all(clean(r.get(key)).upper() == "FALSE" for r in rows) if rows else False

    safety_checks = [
        ("OFFICIAL_RANKING_UNCHANGED", rf53d.get("OFFICIAL_RANKING_CHANGED") == "FALSE"),
        ("FACTOR_WEIGHTS_UNCHANGED", rf53d.get("FACTOR_WEIGHTS_CHANGED") == "FALSE"),
        ("BUY_SELL_POLICY_UNCHANGED", rf50a.get("BUY_SELL_POLICY_CHANGED", "FALSE") == "FALSE"),
        ("REAL_TRADING_DISABLED", rf53d.get("TRADING_EXECUTION_ALLOWED") == "FALSE"),
        ("BROKER_API_DISABLED", rf53d.get("BROKER_API_USED") == "FALSE"),
        ("ORDER_EXECUTION_DISABLED", rf53d.get("ORDER_EXECUTION_USED") == "FALSE"),
        ("V18_53B_OFFICIAL_TRADE_PERMISSION_ZERO", to_int(rf53b.get("OFFICIAL_TRADE_PERMISSION_TRUE_COUNT")) == 0),
        ("V18_53B_TRADING_ALLOWED_ZERO", to_int(rf53b.get("TRADING_ALLOWED_TRUE_COUNT")) == 0),
        ("V18_53C_OFFICIAL_TRADE_PERMISSION_ZERO", to_int(rf53c.get("OFFICIAL_TRADE_PERMISSION_TRUE_COUNT")) == 0),
        ("V18_53C_TRADING_ALLOWED_ZERO", to_int(rf53c.get("TRADING_ALLOWED_TRUE_COUNT")) == 0),
        ("V18_53D_OFFICIAL_TRADE_PERMISSION_ZERO", to_int(rf53d.get("OFFICIAL_TRADE_PERMISSION_TRUE_COUNT")) == 0),
        ("V18_53D_TRADING_ALLOWED_ZERO", to_int(rf53d.get("TRADING_ALLOWED_TRUE_COUNT")) == 0),
        ("NO_REAL_BUY_SELL_RECOMMENDATION", rf53d.get("OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED") == "FALSE"),
        ("NO_PORTFOLIO_BACKTEST_CREATED", rf53d.get("PORTFOLIO_BACKTEST_CREATED") == "FALSE"),
        ("NO_EQUITY_CURVE_CREATED", rf53d.get("EQUITY_CURVE_CREATED") == "FALSE"),
        ("NO_PERFORMANCE_CLAIMS_CREATED", rf53d.get("PERFORMANCE_CLAIMS_CREATED") == "FALSE"),
    ]

    known_limitations = [
        "V18 is a research framework baseline, not a live trading system.",
        "V18.52B forward returns are pending due signal-date and local price-cache freshness mismatch.",
        "No real/simulated position ledger is currently built into active decision pipeline.",
        "Exit matrix is blocked by no position context.",
        "Position/portfolio matrix is blocked by missing position context and portfolio backtest readiness.",
        "Portfolio-level backtest is not implemented.",
        "Official ranking formula evidence is insufficient for full exact ablation or official dynamic weight rewrite.",
        "V18 should not be expanded further unless a blocking defect is found.",
        "Next recommended phase is V19 cleanup/consolidation.",
    ]

    modules = [
        ("V18.50B-R2", "V18.50B-R2", "SOURCE_CHAIN_TOP20_PROTECTION", "ACTIVE", "SOURCE_GATE", "Top20 sole-writer protection", "ACTIVE", "outputs/v18/ops/V18_50B_R2_READ_FIRST.txt", "outputs/v18/ops/V18_50B_R2_CURRENT_ALIAS_SOURCE_AUDIT.csv", "TRUE", "FALSE", ""),
        ("V18.50A", "V18.50A", "DAILY_OPERATOR_ACTION_ENTRY", "ACTIVE", "OPERATOR_ENTRY", "Daily operator action entry", "ACTIVE", "outputs/v18/ops/V18_50A_READ_FIRST.txt", "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv", "TRUE", "FALSE", ""),
        ("V18.50C-R1", "V18.50C", "DAILY_OPERATOR_READABILITY", "ACTIVE", "READABILITY", "Readability lock", "ACTIVE", "outputs/v18/ops/V18_50C_READ_FIRST.txt", "outputs/v18/read_center/V18_CURRENT_DAILY_OPERATOR_HOMEPAGE_CN.md", "FALSE", "FALSE", ""),
        ("V18.50D-1-R1", "V18.50D-1-R1", "PULLBACK_10D_20D_RESEARCH", "ACTIVE", "RESEARCH_ENTRY", "Pullback entry research", "ACTIVE_RESEARCH", "outputs/v18/ops/V18_50D1_READ_FIRST.txt", "outputs/v18/strategy_research/V18_50D1_SIMULATION_ENTRY_STRATEGY_MATRIX.csv", "FALSE", "FALSE", ""),
        ("V18.50D-2-R1", "V18.50D-2-R1", "MOMENTUM_BREAKOUT_RESEARCH", "ACTIVE", "RESEARCH_ENTRY", "Momentum breakout research", "ACTIVE_RESEARCH", "outputs/v18/ops/V18_50D2_READ_FIRST.txt", "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv", "FALSE", "FALSE", ""),
        ("V18.51A", "V18.51A", "FACTOR_IMPACT_ABLATION_AUDIT", "ACTIVE", "AUDIT", "Factor impact/ablation audit", "ACTIVE_AUDIT", "outputs/v18/ops/V18_51A_READ_FIRST.txt", "outputs/v18/factor_audit/V18_51A_FACTOR_IMPACT_AUDIT.csv", "FALSE", "FALSE", ""),
        ("V18.51B", "V18.51B", "SHADOW_WEIGHT_SIMULATION", "ACTIVE", "RESEARCH_SIM", "Shadow weight simulation", "ACTIVE_RESEARCH", "outputs/v18/ops/V18_51B_READ_FIRST.txt", "outputs/v18/factor_audit/V18_51B_SHADOW_WEIGHT_SUMMARY.csv", "FALSE", "FALSE", ""),
        ("V18.36A-R1", "V18.36A-R1", "SIGNAL_TRACKING_REFRESH_INTEGRATION", "ACTIVE", "SIGNAL_TRACKING", "Paper tracking refresh integration", "OPTIONAL_ACTIVE", "outputs/v18/ops/V18_36A_READ_FIRST.txt", "outputs/v18/paper_trading/V18_36A_PAPER_FORWARD_RETURNS.csv", "FALSE", "FALSE", ""),
        ("V18.52A-R1", "V18.52A-R1", "BACKTEST_READINESS_AUDIT", "ACTIVE", "AUDIT", "Backtest readiness audit", "ACTIVE_AUDIT", "outputs/v18/ops/V18_52A_READ_FIRST.txt", "outputs/v18/backtest/V18_52A_BACKTEST_READINESS_SUMMARY.csv", "FALSE", "FALSE", ""),
        ("V18.52B", "V18.52B", "SIGNAL_LEVEL_BACKTEST_HARNESS", "ACTIVE", "FRAMEWORK", "Signal-level harness", "ACTIVE_FRAMEWORK", "outputs/v18/ops/V18_52B_READ_FIRST.txt", "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_STRATEGY_SUMMARY.csv", "FALSE", "FALSE", "forward returns pending"),
        ("V18.53A", "V18.53A", "TRADING_DECISION_EXIT_POSITION_BLUEPRINT", "ACTIVE", "BLUEPRINT", "Decision/exit/position blueprint", "ACTIVE_BLUEPRINT", "outputs/v18/ops/V18_53A_READ_FIRST.txt", "outputs/v18/decision_research/V18_53A_IMPLEMENTATION_SEQUENCE.csv", "FALSE", "FALSE", ""),
        ("V18.53B", "V18.53B", "TRADING_DECISION_MATRIX_V0", "ACTIVE", "RESEARCH_DECISION", "Trading decision matrix v0", "ACTIVE_RESEARCH", "outputs/v18/ops/V18_53B_READ_FIRST.txt", "outputs/v18/decision_research/V18_53B_TRADING_DECISION_MATRIX.csv", "FALSE", "FALSE", ""),
        ("V18.53C", "V18.53C", "EXIT_STRATEGY_MATRIX_V0", "ACTIVE", "RESEARCH_EXIT", "Exit matrix v0", "ACTIVE_RESEARCH", "outputs/v18/ops/V18_53C_READ_FIRST.txt", "outputs/v18/decision_research/V18_53C_EXIT_STRATEGY_MATRIX.csv", "FALSE", "FALSE", ""),
        ("V18.53D", "V18.53D", "POSITION_PORTFOLIO_MATRIX_V0", "ACTIVE", "RESEARCH_POSITION", "Position/portfolio matrix v0", "ACTIVE_RESEARCH", "outputs/v18/ops/V18_53D_READ_FIRST.txt", "outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv", "FALSE", "FALSE", ""),
    ]
    module_rows = [
        {
            "module_id": a,
            "patch_version": b,
            "module_name": c,
            "status": d,
            "category": e,
            "role": f,
            "active_or_legacy": g,
            "read_first_path": h,
            "primary_outputs": i,
            "modifies_protected_files": j,
            "trading_enabled": k,
            "notes": l,
        }
        for a, b, c, d, e, f, g, h, i, j, k, l in modules
    ]

    all_source_ok = all(v for _, v in source_checks)
    all_rows_ok = all(v for _, v in row_checks)
    all_safety_ok = all(v for _, v in safety_checks)
    final_seal_usable = all_source_ok and all_rows_ok and all_safety_ok and not missing_required
    v52b_pending = clean(rf52b.get("V18_52B_FORWARD_RETURNS_PENDING")) == "TRUE" or clean(rf52b.get("FORWARD_20D_COMPLETE_COUNT")) == "0"
    position_context_built = to_int(rf53d.get("POSITION_CONTEXT_AVAILABLE_COUNT")) > 0

    if not final_seal_usable:
        verdict = "FAIL_REQUIRES_PATCH"
    elif v52b_pending or (not position_context_built):
        verdict = "WARN_ACCEPTED_WITH_LIMITATIONS"
    else:
        verdict = "PASS_NO_CHANGES_NEEDED"

    baseline_summary = [
        {"key": "run_date", "value": str(date.today())},
        {"key": "patch_version", "value": PATCH_VERSION},
        {"key": "patch_name", "value": PATCH_NAME},
        {"key": "final_seal_verdict", "value": verdict},
        {"key": "source_gate_ok", "value": bool_text(all_source_ok)},
        {"key": "required_inputs_missing", "value": bool_text(missing_required)},
        {"key": "row_count_validation_ok", "value": bool_text(all_rows_ok)},
        {"key": "safety_boundary_ok", "value": bool_text(all_safety_ok)},
        {"key": "current_top20_row_count", "value": str(len(top20_rows))},
        {"key": "current_ranked_row_count", "value": str(len(ranked_rows))},
        {"key": "d2_matrix_row_count", "value": str(len(d2_rows))},
        {"key": "v18_53b_row_count", "value": str(len(d53b_rows))},
        {"key": "v18_53c_row_count", "value": str(len(d53c_rows))},
        {"key": "v18_53d_row_count", "value": str(len(d53d_rows))},
        {"key": "v18_52b_forward_returns_pending", "value": bool_text(v52b_pending)},
        {"key": "position_context_built", "value": bool_text(position_context_built)},
        {"key": "next_phase_recommended", "value": "V19_CLEANUP_CONSOLIDATION"},
    ]

    validation_rows = []
    validation_rows.extend({"check_group": "SOURCE_GATE", "check_name": k, "status": "PASS" if v else "FAIL"} for k, v in source_checks)
    validation_rows.extend({"check_group": "ROW_COUNT", "check_name": k, "status": "PASS" if v else "FAIL"} for k, v in row_checks)
    validation_rows.extend({"check_group": "SAFETY", "check_name": k, "status": "PASS" if v else "FAIL"} for k, v in safety_checks)
    validation_rows.extend({"check_group": "INPUT_DISCOVERY", "check_name": f"exists::{x['expected_path']}", "status": "PASS" if x["exists"] == "TRUE" else "FAIL"} for x in resolved_inputs)

    limitations_rows = [{"limitation": s, "severity": "KNOWN_LIMITATION"} for s in known_limitations]

    write_csv(root / OUT_SUMMARY, baseline_summary, ["key", "value"])
    write_csv(root / OUT_MODULES, module_rows, ["module_id", "patch_version", "module_name", "status", "category", "role", "active_or_legacy", "read_first_path", "primary_outputs", "modifies_protected_files", "trading_enabled", "notes"])
    write_csv(root / OUT_PROTECTED, protected_rows, ["role", "expected_path", "resolved_path", "exists", "row_count", "sha256"])
    write_csv(root / OUT_LIMITS, limitations_rows, ["limitation", "severity"])
    write_csv(root / OUT_VALID, validation_rows, ["check_group", "check_name", "status"])

    protected_md = []
    for r in protected_rows:
        protected_md.append(f"| {r['role']} | {r['resolved_path']} | {r['exists']} | {r['row_count']} | {r['sha256']} |")

    report = "\n".join(
        [
            "# V18 Final Seal Research Baseline Report",
            "",
            "## 1. Executive summary",
            f"- Final seal verdict: **{verdict}**",
            f"- V18.52B forward returns pending: `{bool_text(v52b_pending)}`",
            f"- Position context built: `{bool_text(position_context_built)}`",
            "",
            "## 2. Final seal verdict",
            f"- `{verdict}`",
            "",
            "## 3. What V18 is",
            "- A verifiable research baseline framework with guarded source chain and research outputs.",
            "",
            "## 4. What V18 is not",
            "- Not a live trading execution system.",
            "- Not a portfolio backtest engine with equity/performance claims.",
            "",
            "## 5. Active module map",
            f"- Inventory written: `{OUT_MODULES}`",
            "",
            "## 6. Protected file hash table",
            "| Role | Path | Exists | Row Count | SHA256 |",
            "|---|---|---:|---:|---|",
            *protected_md,
            "",
            "## 7. Source gate status",
            f"- All source gates pass: `{bool_text(all_source_ok)}`",
            "",
            "## 8. Strategy research status",
            f"- D2 matrix rows: `{len(d2_rows)}` (expected 60 split: 20/20/20, valid={bool_text(d2_60_ok)})",
            "",
            "## 9. Factor/weight audit status",
            f"- V18.51A status: `{clean(rf51a.get('STATUS'))}`",
            f"- V18.51B status: `{clean(rf51b.get('STATUS'))}`",
            "",
            "## 10. Backtest readiness status",
            f"- V18.52A status: `{clean(rf52a.get('STATUS'))}`",
            f"- V18.52B status: `{clean(rf52b.get('STATUS'))}`",
            "",
            "## 11. Decision/exit/position/portfolio status",
            f"- V18.53B rows: `{len(d53b_rows)}`",
            f"- V18.53C rows: `{len(d53c_rows)}`",
            f"- V18.53D rows: `{len(d53d_rows)}`",
            "",
            "## 12. Safety boundary status",
            f"- Safety checks all pass: `{bool_text(all_safety_ok)}`",
            "",
            "## 13. Known limitations",
            *[f"- {x}" for x in known_limitations],
            "",
            "## 14. Recommended next phase",
            "- `V19 cleanup/consolidation`",
            "",
            "## 15. Explicit statement",
            "- No new strategy, ranking, trading, broker, order, or portfolio-backtest behavior was introduced by V18_FINAL_SEAL.",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_CURRENT_REPORT, report)

    rf_lines = [
        f"STATUS: {verdict}",
        f"PATCH_VERSION: {PATCH_VERSION}",
        f"PATCH_NAME: {PATCH_NAME}",
        "REPORTING_ONLY: TRUE",
        "V18_FEATURE_EXPANSION_STOP_RECOMMENDED: TRUE",
        "NEXT_PHASE_RECOMMENDED: V19_CLEANUP_CONSOLIDATION",
        f"CURRENT_TOP20_FOUND: {bool_text(len(top20_rows) > 0)}",
        f"CURRENT_TOP20_ROW_COUNT: {len(top20_rows)}",
        f"CURRENT_RANKED_FOUND: {bool_text(len(ranked_rows) > 0)}",
        f"CURRENT_RANKED_ROW_COUNT: {len(ranked_rows)}",
        f"D2_MATRIX_FOUND: {bool_text(len(d2_rows) > 0)}",
        f"D2_MATRIX_ROW_COUNT: {len(d2_rows)}",
        f"TRADING_DECISION_MATRIX_FOUND: {bool_text(len(d53b_rows) > 0)}",
        f"EXIT_STRATEGY_MATRIX_FOUND: {bool_text(len(d53c_rows) > 0)}",
        f"POSITION_PORTFOLIO_MATRIX_FOUND: {bool_text(len(d53d_rows) > 0)}",
        f"V18_52B_FORWARD_RETURNS_PENDING: {bool_text(v52b_pending)}",
        f"POSITION_CONTEXT_BUILT: {bool_text(position_context_built)}",
        "PORTFOLIO_BACKTEST_READY: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "FACTOR_WEIGHTS_CHANGED: FALSE",
        "CURRENT_TOP20_CHANGED_BY_THIS_SCRIPT: FALSE",
        "CURRENT_RANKED_CHANGED_BY_THIS_SCRIPT: FALSE",
        "ACTION_PACKET_CHANGED_BY_THIS_SCRIPT: FALSE",
        "BUY_SELL_POLICY_CHANGED: FALSE",
        "REAL_TRADING_ENABLED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "PORTFOLIO_BACKTEST_CREATED: FALSE",
        "EQUITY_CURVE_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        f"FINAL_SEAL_USABLE: {bool_text(final_seal_usable)}",
        "KNOWN_LIMITATIONS_RECORDED: TRUE",
        f"V19_CLEANUP_READY: {bool_text(verdict in {'PASS_NO_CHANGES_NEEDED','WARN_ACCEPTED_WITH_LIMITATIONS'})}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {verdict}")
    print(f"SOURCE_GATE_OK: {bool_text(all_source_ok)}")
    print(f"ROW_COUNT_VALIDATION_OK: {bool_text(all_rows_ok)}")
    print(f"SAFETY_BOUNDARY_OK: {bool_text(all_safety_ok)}")
    print(f"V18_52B_FORWARD_RETURNS_PENDING: {bool_text(v52b_pending)}")
    return 0 if verdict != "FAIL_REQUIRES_PATCH" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V18 final seal research baseline (reporting-only)")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
