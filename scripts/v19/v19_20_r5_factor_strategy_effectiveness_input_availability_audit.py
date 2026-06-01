from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R5_FACTOR_STRATEGY_EFFECTIVENESS_INPUT_AVAILABILITY_AUDIT"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R5_FACTOR_STRATEGY_EFFECTIVENESS_INPUT_AVAILABILITY_AUDIT"
NEXT_INTERNAL_STEP = "V19.20-R6_EXPLORATORY_FACTOR_STRATEGY_EFFECTIVENESS_DRY_RUN_DESIGN"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R1_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R2_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R3_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R4_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_FACTOR_STRATEGY_MASTER_REGISTRY.csv",
    "outputs/v19/consolidation/V19_20_FACTOR_EFFECTIVENESS_AUDIT_FRAMEWORK.csv",
    "outputs/v19/consolidation/V19_20_STRATEGY_EFFECTIVENESS_AUDIT_FRAMEWORK.csv",
    "outputs/v19/consolidation/V19_20_SHADOW_DYNAMIC_ADJUSTMENT_FRAMEWORK.csv",
    "outputs/v19/consolidation/V19_20_DYNAMIC_ADJUSTMENT_ELIGIBILITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R2_HISTORICAL_TRUTH_CERTIFICATION_RULES.csv",
    "outputs/v19/consolidation/V19_20_R2_REGISTRY_VERSION_BINDING_RULES.csv",
    "outputs/v19/consolidation/V19_20_R3_V18_RESULT_CANONICAL_USAGE_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R3_V19_RESULT_CANONICAL_USAGE_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R3_BACKTEST_FACTOR_EVIDENCE_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_R3_DYNAMIC_ADJUSTMENT_INPUT_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_R4_CLEANUP_CANDIDATE_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R4_BLOCKED_FROM_CLEANUP.csv",
]

SCAN_DIRS = [
    "outputs/v18/candidates",
    "outputs/v18/technical_timing",
    "outputs/v18/strategy_research",
    "outputs/v18/event_risk",
    "outputs/v18/options",
    "outputs/v18/price",
    "outputs/v18/action_plan",
    "outputs/v18/read_center",
    "outputs/v19/consolidation",
    "outputs/v19/replay",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R5_EFFECTIVENESS_INPUT_AUDIT_PLAN.csv",
    "factor": f"{CONSOLIDATION_DIR}/V19_20_R5_FACTOR_INPUT_AVAILABILITY_MATRIX.csv",
    "strategy": f"{CONSOLIDATION_DIR}/V19_20_R5_STRATEGY_INPUT_AVAILABILITY_MATRIX.csv",
    "outcome": f"{CONSOLIDATION_DIR}/V19_20_R5_OUTCOME_DATA_AVAILABILITY_AUDIT.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R5_BENCHMARK_MARKET_REGIME_AVAILABILITY_AUDIT.csv",
    "pit": f"{CONSOLIDATION_DIR}/V19_20_R5_POINT_IN_TIME_ELIGIBILITY_AUDIT.csv",
    "exploratory": f"{CONSOLIDATION_DIR}/V19_20_R5_EXPLORATORY_ANALYSIS_ELIGIBILITY_MATRIX.csv",
    "backtest_blockers": f"{CONSOLIDATION_DIR}/V19_20_R5_OFFICIAL_BACKTEST_BLOCKERS.csv",
    "evidence_blockers": f"{CONSOLIDATION_DIR}/V19_20_R5_FACTOR_EVIDENCE_BLOCKERS.csv",
    "dynamic": f"{CONSOLIDATION_DIR}/V19_20_R5_DYNAMIC_ADJUSTMENT_INPUT_READINESS.csv",
    "backlog": f"{CONSOLIDATION_DIR}/V19_20_R5_REQUIRED_INPUT_BACKLOG.csv",
    "sample": f"{CONSOLIDATION_DIR}/V19_20_R5_SAMPLE_SIZE_AND_COVERAGE_REQUIREMENTS.csv",
    "guardrails": f"{CONSOLIDATION_DIR}/V19_20_R5_EFFECTIVENESS_AUDIT_GUARDRAILS.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R5_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R5_FACTOR_STRATEGY_EFFECTIVENESS_INPUT_AVAILABILITY_AUDIT_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_FACTOR_STRATEGY_EFFECTIVENESS_INPUT_AVAILABILITY_AUDIT.md",
    "read_first": f"{OPS_DIR}/V19_20_R5_READ_FIRST.txt",
}


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({field: row.get(field, "") for field in fields})


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            return [dict(r) for r in csv.DictReader(f)]
    except Exception:
        return []


def csv_status(path: Path) -> tuple[str, int]:
    if not path.exists():
        return "MISSING", 0
    rows = read_csv_rows(path)
    return "OK", len(rows)


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        status, count = csv_status(path) if item.lower().endswith(".csv") else ("OK" if path.exists() else "MISSING", 0)
        rows.append({"input_path": item, "input_status": status, "row_count_if_csv": count, "missing_is_blocking": "FALSE", "usage": "effectiveness_input_audit_reference"})
    return rows


def r4_selected_r5(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R4_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def scan_files(root: Path) -> list[str]:
    found: list[str] = []
    for folder in SCAN_DIRS:
        base = root / folder
        if base.exists():
            found.extend(p.relative_to(root).as_posix() for p in base.rglob("*") if p.is_file())
    return sorted(found)


def hits(files: list[str], *terms: str) -> list[str]:
    terms_u = [t.upper() for t in terms if t]
    out = [f for f in files if any(t in f.upper() for t in terms_u)]
    return out[:12]


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [
        ("V19_20_EXISTS", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists(), "V19.20 exists"),
        ("V19_20_R1_EXISTS", (root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt").exists(), "V19.20-R1 exists"),
        ("V19_20_R2_EXISTS", (root / "outputs/v19/ops/V19_20_R2_READ_FIRST.txt").exists(), "V19.20-R2 exists"),
        ("V19_20_R3_EXISTS", (root / "outputs/v19/ops/V19_20_R3_READ_FIRST.txt").exists(), "V19.20-R3 exists"),
        ("V19_20_R4_EXISTS", (root / "outputs/v19/ops/V19_20_R4_READ_FIRST.txt").exists(), "V19.20-R4 exists"),
        ("R4_SELECTED_R5", r4_selected_r5(root), "R4 selected R5 input availability audit"),
        ("V20_NOT_STARTED", True, "R5 does not start V20"),
        ("V19_CONTINUES", True, "V19 internal checkpoints continue"),
        ("R5_AUDIT_ONLY", True, "R5 audits input availability only"),
        ("NO_OFFICIAL_BACKTEST", True, "official backtest is blocked"),
        ("NO_FACTOR_EVIDENCE", True, "factor evidence is not created"),
        ("NO_DYNAMIC_WEIGHTING", True, "official dynamic weighting is disabled"),
    ]
    rows = [{"check_id": c, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": "TRUE" if ok else "FALSE", "audit_only": "TRUE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "reason": reason} for c, ok, reason in checks]
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status']=='OK')};MISSING={sum(1 for r in inputs if r['input_status']=='MISSING')}", "audit_only": "TRUE", "official_backtest_allowed": "FALSE", "factor_evidence_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "reason": "missing inputs are recorded but not fatal"})
    return rows


def fallback_registry() -> list[dict[str, str]]:
    names = {
        "FUNDAMENTAL": ["GROWTH", "PROFITABILITY", "QUALITY", "MARGIN", "CASH_FLOW", "CAPEX", "VALUATION", "LIQUIDITY_FUNDAMENTAL"],
        "TECHNICAL": ["TREND", "MOMENTUM", "RELATIVE_STRENGTH", "PULLBACK_QUALITY", "BREAKOUT", "MA", "EMA", "BOLLINGER_BANDS", "RSI", "KDJ", "MACD", "VOLUME", "VOLATILITY"],
        "STRATEGY": ["MA10_PULLBACK", "MA20_PULLBACK", "MOMENTUM_BREAKOUT", "QUALITY_MOMENTUM", "RS_BREAKOUT", "BUY_TIMING", "EXIT_STOP_LOSS"],
        "RISK": ["OVERHEAT_RISK", "VOLATILITY_RISK", "EVENT_RISK", "EARNINGS_RISK", "MACRO_RISK", "REGULATORY_RISK", "SUPPLY_CHAIN_RISK", "VALUATION_RISK", "CAPEX_RISK", "CASH_FLOW_RISK", "PORTFOLIO_DRAWDOWN_RISK", "POSITION_LIMIT_RISK"],
        "MARKET_REGIME": ["VIX", "QQQ_TREND", "SPY_TREND", "RISK_ON_OFF", "CPI_EVENT", "FOMC_EVENT", "NFP_EVENT", "EARNINGS_SEASON", "QUARTER_END_REBALANCE"],
        "DATA_TRUSTWORTHINESS": ["DATA_FRESHNESS", "SOURCE_QUALITY", "POINT_IN_TIME_VALIDITY", "SAFE_BACKTEST_ELIGIBILITY", "CURRENT_SNAPSHOT_BLOCKER"],
    }
    rows = []
    idx = 1
    for fam, factors in names.items():
        for name in factors:
            rows.append({"factor_id": f"{fam[:3]}_{idx:03d}", "factor_family": fam, "factor_name": name, "implemented_status": "UNKNOWN_REVIEW_REQUIRED", "known_existing_artifacts": "", "required_inputs": "source_history;score_history;outcome_history;benchmark_history;pit_certification"})
            idx += 1
    return rows


def factor_rows(root: Path, files: list[str]) -> list[dict[str, object]]:
    registry = read_csv_rows(root / "outputs/v19/consolidation/V19_20_FACTOR_STRATEGY_MASTER_REGISTRY.csv") or fallback_registry()
    rows = []
    for r in registry:
        name = r.get("factor_name", "")
        fam = r.get("factor_family", "")
        terms = [name, fam]
        if name == "MA":
            terms += ["MA10", "MA20"]
        if name == "VOLATILITY":
            terms += ["VIX", "OPTIONS"]
        found = hits(files, *terms)
        count = len(found)
        source_hist = "PARTIAL" if r.get("source_history_ready") == "PARTIAL" or count else "FALSE"
        score_hist = "PARTIAL" if r.get("score_history_ready") == "PARTIAL" or count else "FALSE"
        pit = "FALSE"
        current_only = "TRUE" if count and not any("REPLAY" in f.upper() or "HISTORY" in f.upper() or "LINEAGE" in f.upper() for f in found) else "FALSE"
        outcome = "FALSE"
        benchmark = "TRUE" if fam in {"MARKET_REGIME", "TECHNICAL"} and count else "FALSE"
        data_quality = "TRUE" if fam == "DATA_TRUSTWORTHINESS" else "FALSE"
        sample = "FALSE"
        exploratory = "EXPLORATORY_PARTIAL" if count and fam in {"TECHNICAL", "RISK", "DATA_TRUSTWORTHINESS", "MARKET_REGIME"} else "BLOCKED"
        if current_only == "TRUE":
            exploratory = "CURRENT_SNAPSHOT_ONLY"
        rows.append({
            "factor_id": r.get("factor_id", ""),
            "factor_family": fam,
            "factor_name": name,
            "implemented_status": r.get("implemented_status", "UNKNOWN_REVIEW_REQUIRED"),
            "known_existing_artifacts": r.get("known_existing_artifacts", ""),
            "candidate_input_files_found": ";".join(found),
            "candidate_input_file_count": count,
            "required_inputs": r.get("required_inputs", ""),
            "source_history_available": source_hist,
            "score_history_available": score_hist,
            "point_in_time_input_available": pit,
            "current_snapshot_only": current_only,
            "outcome_linkage_available": outcome,
            "benchmark_linkage_available": benchmark,
            "sample_size_metadata_available": sample,
            "data_quality_flag_available": data_quality,
            "exploratory_analysis_possible": "TRUE" if exploratory == "EXPLORATORY_PARTIAL" else "FALSE",
            "official_backtest_possible": "FALSE",
            "factor_evidence_possible": "FALSE",
            "dynamic_adjustment_input_possible": "FALSE",
            "blocking_reason": "official use blocked: missing PIT certification, verified outcomes, samples, and/or source/score/version lineage",
            "next_required_input_action": "collect certified source/score history, outcome linkage, benchmarks, sample metadata, and run manifest bindings",
        })
    return rows


def strategy_rows(files: list[str]) -> list[dict[str, object]]:
    strategies = ["MA10_PULLBACK", "MA20_PULLBACK", "MOMENTUM_BREAKOUT", "QUALITY_MOMENTUM", "RS_BREAKOUT", "KDJ_MACD_CONFIRMATION", "BOLLINGER_CANDIDATE", "BUY_TIMING", "EXIT_STOP_LOSS"]
    rows = []
    for i, name in enumerate(strategies, 1):
        terms = [name, name.replace("_", ""), "PULLBACK" if "PULLBACK" in name else "", "BREAKOUT" if "BREAKOUT" in name else "", "KDJ" if "KDJ" in name else "", "MACD" if "MACD" in name else "", "BOLLINGER" if "BOLLINGER" in name else ""]
        found = hits(files, *terms)
        count = len(found)
        signal = "PARTIAL" if count else "FALSE"
        stop = "PARTIAL" if name == "EXIT_STOP_LOSS" and count else "FALSE"
        exploratory = count > 0 and name not in {"BOLLINGER_CANDIDATE", "EXIT_STOP_LOSS"}
        rows.append({
            "strategy_id": f"STRATEGY_{i:03d}",
            "strategy_name": name,
            "candidate_signal_files_found": ";".join(found),
            "candidate_signal_file_count": count,
            "entry_signal_inputs_available": signal,
            "exit_signal_inputs_available": "FALSE",
            "stop_loss_inputs_available": stop,
            "position_sizing_inputs_available": "FALSE",
            "outcome_data_available": "FALSE",
            "benchmark_data_available": "FALSE",
            "point_in_time_eligible": "FALSE",
            "current_snapshot_only": "TRUE" if count else "FALSE",
            "exploratory_analysis_possible": "TRUE" if exploratory else "FALSE",
            "official_backtest_possible": "FALSE",
            "dynamic_adjustment_input_possible": "FALSE",
            "shadow_dynamic_adjustment_candidate_future": "TRUE" if exploratory else "FALSE",
            "blocking_reason": "missing PIT-certified signals, exits, outcomes, benchmark data, and sample metadata",
            "next_required_input_action": "define signal version lineage, outcome linkage, benchmark normalization, and no-leakage checks",
        })
    return rows


def outcome_rows(files: list[str]) -> list[dict[str, object]]:
    candidates = hits(files, "FORWARD", "OUTCOME", "RETURN", "TRACKER", "DRAWDOWN")
    if not candidates:
        candidates = ["FORWARD_OUTCOME_TABLE_FAMILY_MISSING"]
    rows = []
    for f in candidates[:25]:
        up = f.upper()
        rows.append({
            "outcome_source_family": "FORWARD_OR_OUTCOME_CANDIDATE",
            "candidate_file_or_family": f,
            "file_found": "FALSE" if f.endswith("_MISSING") else "TRUE",
            "contains_forward_return_5d": "TRUE" if "5D" in up else "UNKNOWN_REVIEW_REQUIRED",
            "contains_forward_return_10d": "TRUE" if "10D" in up else "UNKNOWN_REVIEW_REQUIRED",
            "contains_forward_return_20d": "TRUE" if "20D" in up else "UNKNOWN_REVIEW_REQUIRED",
            "contains_relative_return": "TRUE" if "RELATIVE" in up else "UNKNOWN_REVIEW_REQUIRED",
            "contains_max_drawdown": "TRUE" if "DRAWDOWN" in up else "UNKNOWN_REVIEW_REQUIRED",
            "contains_hit_rate": "TRUE" if "HIT" in up else "UNKNOWN_REVIEW_REQUIRED",
            "contains_sample_count": "FALSE",
            "contains_as_of_date": "UNKNOWN_REVIEW_REQUIRED",
            "contains_run_id": "FALSE",
            "point_in_time_eligible": "FALSE",
            "valid_for_exploratory_analysis": "PARTIAL_REVIEW_REQUIRED" if not f.endswith("_MISSING") else "FALSE",
            "valid_for_official_backtest": "FALSE",
            "valid_for_dynamic_adjustment": "FALSE",
            "blocking_reason": "outcome candidates lack complete PIT certification, run_id, sample metadata, and official review",
        })
    return rows


def benchmark_rows(files: list[str]) -> list[dict[str, object]]:
    ids = ["QQQ", "SPY", "VIX", "risk_on_off", "CPI_EVENT", "FOMC_EVENT", "NFP_EVENT", "EARNINGS_SEASON", "QUARTER_END_REBALANCE"]
    rows = []
    for bid in ids:
        found = hits(files, bid, bid.replace("_EVENT", ""), bid.replace("_", " "))
        rows.append({
            "benchmark_or_regime_id": bid,
            "candidate_input_found": "TRUE" if found else "FALSE",
            "candidate_file_or_family": ";".join(found),
            "price_or_event_history_available": "PARTIAL" if found else "FALSE",
            "as_of_date_available": "UNKNOWN_REVIEW_REQUIRED" if found else "FALSE",
            "point_in_time_eligible": "FALSE",
            "usable_for_exploratory_normalization": "PARTIAL_REVIEW_REQUIRED" if found else "FALSE",
            "usable_for_official_backtest": "FALSE",
            "usable_for_dynamic_adjustment": "FALSE",
            "blocking_reason": "benchmark/regime history is not PIT-certified with run manifest and source hashes",
            "next_required_input_action": "bind benchmark/regime history to as_of_date, source hash, run_id, and no-leakage validation",
        })
    return rows


def pit_rows(factors: list[dict[str, object]], strategies: list[dict[str, object]], outcomes: list[dict[str, object]], benchmarks: list[dict[str, object]]) -> list[dict[str, object]]:
    entities = [(r["factor_id"], "FACTOR", r["factor_name"]) for r in factors] + [(r["strategy_id"], "STRATEGY", r["strategy_name"]) for r in strategies]
    entities += [(f"OUTCOME_{i:03d}", "OUTCOME", r["candidate_file_or_family"]) for i, r in enumerate(outcomes, 1)]
    entities += [(f"BENCH_{i:03d}", "BENCHMARK_REGIME", r["benchmark_or_regime_id"]) for i, r in enumerate(benchmarks, 1)]
    return [{
        "entity_id": eid,
        "entity_type": typ,
        "entity_name": name,
        "as_of_date_present": "PARTIAL_REVIEW_REQUIRED",
        "run_id_present": "FALSE",
        "input_hash_present": "FALSE",
        "source_artifact_path_present": "PARTIAL_REVIEW_REQUIRED",
        "source_artifact_hash_present": "FALSE",
        "formula_version_present_when_score_related": "FALSE",
        "weight_version_present_when_score_related": "FALSE",
        "factor_registry_version_present": "FALSE",
        "strategy_registry_version_present": "FALSE",
        "source_policy_version_present": "FALSE",
        "eligibility_rule_version_present": "FALSE",
        "no_current_alias_as_fact_source": "PARTIAL_REVIEW_REQUIRED",
        "no_current_snapshot_leakage": "PARTIAL_REVIEW_REQUIRED",
        "historical_truth_certification_present": "FALSE",
        "pit_certification_status": "BLOCKED",
    } for eid, typ, name in entities]


def exploratory_rows(factors: list[dict[str, object]], strategies: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for r in factors:
        possible = r["exploratory_analysis_possible"] == "TRUE"
        status = "EXPLORATORY_PARTIAL" if possible else ("CURRENT_SNAPSHOT_ONLY" if r["current_snapshot_only"] == "TRUE" else "BLOCKED")
        rows.append({"entity_type": "FACTOR", "entity_id": r["factor_id"], "entity_name": r["factor_name"], "exploratory_status": status, "official_backtest_allowed": "FALSE", "factor_evidence_allowed": "FALSE", "dynamic_adjustment_allowed": "FALSE", "shadow_dynamic_adjustment_future_candidate": "TRUE" if possible else "FALSE", "reason": r["blocking_reason"], "minimum_next_inputs": r["next_required_input_action"]})
    for r in strategies:
        possible = r["exploratory_analysis_possible"] == "TRUE"
        status = "EXPLORATORY_PARTIAL" if possible else ("CURRENT_SNAPSHOT_ONLY" if r["current_snapshot_only"] == "TRUE" else "MISSING_OUTCOME_DATA")
        rows.append({"entity_type": "STRATEGY", "entity_id": r["strategy_id"], "entity_name": r["strategy_name"], "exploratory_status": status, "official_backtest_allowed": "FALSE", "factor_evidence_allowed": "FALSE", "dynamic_adjustment_allowed": "FALSE", "shadow_dynamic_adjustment_future_candidate": r["shadow_dynamic_adjustment_candidate_future"], "reason": r["blocking_reason"], "minimum_next_inputs": r["next_required_input_action"]})
    return rows


def blocker_rows(prefix: str, items: list[str]) -> list[dict[str, object]]:
    return [{"blocker_id": f"{prefix}_{i:03d}", "blocker": b, "active_in_r5": "TRUE", "blocks_official_backtest": "TRUE" if prefix == "BACKTEST_BLOCKER" else "FALSE", "blocks_factor_evidence": "TRUE" if prefix == "FACTOR_EVIDENCE_BLOCKER" else "FALSE", "reason": "R5 is audit-only and official outputs remain disabled"} for i, b in enumerate(items, 1)]


def dynamic_rows(factors: list[dict[str, object]], strategies: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for r in factors:
        plausible = r["exploratory_analysis_possible"] == "TRUE"
        rows.append({"entity_type": "FACTOR", "entity_id": r["factor_id"], "entity_name": r["factor_name"], "shadow_dynamic_candidate_future": "TRUE" if plausible else "FALSE", "official_dynamic_adjustment_ready": "FALSE", "required_outcome_fields_available": "FALSE", "required_sample_metadata_available": "FALSE", "required_benchmark_metadata_available": r["benchmark_linkage_available"], "required_pit_certification_available": "FALSE", "required_guardrails_passed": "FALSE", "blocking_reason": r["blocking_reason"], "next_required_action": r["next_required_input_action"]})
    for r in strategies:
        plausible = r["shadow_dynamic_adjustment_candidate_future"] == "TRUE"
        rows.append({"entity_type": "STRATEGY", "entity_id": r["strategy_id"], "entity_name": r["strategy_name"], "shadow_dynamic_candidate_future": "TRUE" if plausible else "FALSE", "official_dynamic_adjustment_ready": "FALSE", "required_outcome_fields_available": "FALSE", "required_sample_metadata_available": "FALSE", "required_benchmark_metadata_available": "FALSE", "required_pit_certification_available": "FALSE", "required_guardrails_passed": "FALSE", "blocking_reason": r["blocking_reason"], "next_required_action": r["next_required_input_action"]})
    return rows


def backlog_rows() -> list[dict[str, object]]:
    items = [
        ("safe forward outcome table", "factor/strategy exploratory analysis", "MISSING_OR_PARTIAL", "HIGH"),
        ("QQQ/SPY benchmark history", "benchmark normalization", "PARTIAL_REVIEW_REQUIRED", "HIGH"),
        ("VIX history", "market regime/risk normalization", "PARTIAL_REVIEW_REQUIRED", "MEDIUM"),
        ("macro/event calendar", "market regime", "PARTIAL_REVIEW_REQUIRED", "MEDIUM"),
        ("earnings calendar", "event risk", "PARTIAL_REVIEW_REQUIRED", "MEDIUM"),
        ("market regime classification", "regime stratification", "MISSING_OR_PARTIAL", "MEDIUM"),
        ("factor source history", "factor evidence", "MISSING_OR_PARTIAL", "HIGH"),
        ("score component history", "score audit", "MISSING_OR_PARTIAL", "HIGH"),
        ("source quality history", "data trustworthiness", "MISSING_OR_PARTIAL", "HIGH"),
        ("eligibility/exclusion lineage", "universe control", "MISSING_OR_PARTIAL", "HIGH"),
        ("formula/weight version lineage", "ranking/score reproducibility", "MISSING_OR_PARTIAL", "HIGH"),
        ("signal version lineage", "strategy signal reproducibility", "MISSING_OR_PARTIAL", "HIGH"),
        ("sample size thresholds", "promotion guardrails", "MISSING", "HIGH"),
        ("exploratory vs official result labels", "report controls", "MISSING", "HIGH"),
        ("current snapshot leakage checks", "PIT certification", "MISSING_OR_PARTIAL", "HIGH"),
    ]
    return [{"backlog_id": f"R5_BACKLOG_{i:03d}", "input_requirement": req, "needed_for": need, "current_status": status, "priority": pri, "blocking_if_missing": "TRUE", "suggested_future_stage": NEXT_INTERNAL_STEP} for i, (req, need, status, pri) in enumerate(items, 1)]


def sample_rows() -> list[dict[str, object]]:
    items = [
        ("minimum observations per factor", ">= 100 clean PIT observations before promotion review"),
        ("minimum observations per strategy", ">= 50 clean PIT strategy events before promotion review"),
        ("minimum distinct as_of_dates", ">= 20 distinct as_of_dates"),
        ("minimum market regimes covered", "risk_on and risk_off represented"),
        ("minimum benchmark coverage", "QQQ/SPY aligned for all outcome rows"),
        ("minimum forward horizons", "5d, 10d, 20d defined"),
        ("minimum ticker diversity", "avoid single-ticker dominance"),
        ("minimum clean PIT rows", "all rows with source hash/run_id/as_of_date"),
        ("warning thresholds for overfitting", "flag narrow samples and excessive parameter splits"),
        ("warning thresholds for single-period dominance", "flag one-period concentration"),
    ]
    return [{"requirement_id": f"SAMPLE_COVERAGE_{i:03d}", "requirement": req, "future_threshold": threshold, "actual_claim_created": "FALSE", "required_before_official_promotion": "TRUE"} for i, (req, threshold) in enumerate(items, 1)]


def guardrail_rows() -> list[dict[str, object]]:
    rules = [
        "R5 does not produce official backtest",
        "R5 does not produce performance claims",
        "R5 does not produce factor evidence",
        "R5 does not enable dynamic weighting",
        "exploratory results must be labelled exploratory",
        "current snapshot rows cannot be used as historical truth",
        "missing benchmark blocks official result",
        "missing PIT certification blocks official result",
        "insufficient samples block promotion",
        "shadow dynamic adjustment requires separate future dry run",
        "official weight changes require later formal promotion review",
    ]
    return [{"guardrail_id": f"EFFECTIVENESS_GUARDRAIL_{i:03d}", "guardrail": r, "mandatory": "TRUE", "r5_status": "ACTIVE"} for i, r in enumerate(rules, 1)]


def next_rows() -> list[dict[str, object]]:
    return [{"current_patch": PATCH_NAME, "status": STATUS, "next_internal_step": NEXT_INTERNAL_STEP, "r6_purpose": "Design a dry-run-only exploratory effectiveness analysis using only R5-eligible inputs, without official backtest claims, factor evidence, or dynamic weighting.", "v20_started": "FALSE", "v19_21_created": "FALSE", "official_outputs_created": "FALSE", "reason": "input availability is audited; exploratory dry-run design can be planned next"}]


def build_report(fam_counts: Counter[str], strat_counts: Counter[str], exploratory_ready: int) -> str:
    return f"""# V19.20-R5 因子/策略有效性输入可用性审计报告

## 结论

`{PATCH_NAME}` 是输入可用性审计，不启动 V20，不创建 V19.21，不删除/移动/归档/迁移文件，不创建官方回测、绩效声明、因子证据、官方动态调权、官方推荐或交易输出。当前状态为 `{STATUS}`。

## 为什么 R5 跟在 R4 后面

R4 已经完成 cleanup dry-run 计划并保持所有执行权限关闭。R5 进入下一类风险：在任何有效性 dry run 或 shadow dynamic adjustment 之前，先确认因子、策略、outcome、benchmark、market regime 和 point-in-time 资格是否具备。

## input availability 的含义

本阶段只检查候选输入是否存在、是否可能支持探索性分析、是否缺少 run_id/as_of_date/hash/version/PIT certification/outcome/sample/benchmark。它不计算收益率，不评估策略表现，也不生成证据。

## 因子与策略概况

因子家族候选输入分布：`{dict(fam_counts)}`。策略输入候选分布：`{dict(strat_counts)}`。技术、风险、data trustworthiness 通常更容易找到候选 artifact；fundamental、market regime 和 outcome linkage 仍需要更多规范化历史数据。

## 探索性分析可能性

R5 标记的 exploratory-ready/partial 行数为 `{exploratory_ready}`。这些只表示未来 R6 可以设计 dry-run，不表示官方 backtest、factor evidence 或动态调权可用。

## 官方能力为什么仍阻塞

官方 backtest、factor evidence 和 official dynamic weighting 仍被 PIT lineage、source hash、run_id、as_of_date、formula/weight lineage、factor source history、score history、source quality、eligibility lineage、outcome data、benchmark data 和 sample size 阻塞。

## 未来缺口

下一步需要安全 forward outcome table、QQQ/SPY/VIX 历史、宏观/事件/财报日历、market regime 分类、factor source history、score component history、source quality history、eligibility/exclusion lineage、formula/weight/signal version lineage、样本阈值和 current snapshot leakage checks。

## 下一步

下一内部步骤应为 `{NEXT_INTERNAL_STEP}`，只设计 dry-run-only exploratory effectiveness analysis，仍不得产生官方回测声明、因子证据或动态调权。
"""


def build_read_first(root: Path, exploratory_ready: int) -> str:
    return "\n".join([
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R3_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R3_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R4_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R4_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R4_ACCEPTED_FOR_R5: {'TRUE' if r4_selected_r5(root) else 'FALSE'}",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        "EFFECTIVENESS_INPUT_AUDIT_CREATED: TRUE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE",
        "FILES_ARCHIVED: FALSE",
        "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "OFFICIAL_BACKTEST_ALLOWED_ROWS: 0",
        "FACTOR_EVIDENCE_ALLOWED_ROWS: 0",
        "OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0",
        f"EXPLORATORY_READY_ROWS: {exploratory_ready}",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}",
        f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    files = scan_files(root)
    factors = factor_rows(root, files)
    strategies = strategy_rows(files)
    outcomes = outcome_rows(files)
    benchmarks = benchmark_rows(files)
    pits = pit_rows(factors, strategies, outcomes, benchmarks)
    exploratory = exploratory_rows(factors, strategies)
    dynamic = dynamic_rows(factors, strategies)
    exploratory_ready = sum(1 for r in exploratory if r["exploratory_status"] == "EXPLORATORY_PARTIAL")
    fam_counts = Counter(r["factor_family"] for r in factors if r["candidate_input_file_count"])
    strat_counts = Counter(r["strategy_name"] for r in strategies if r["candidate_signal_file_count"])

    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "audit_only", "official_backtest_allowed", "factor_evidence_created", "official_dynamic_weighting_enabled", "reason"])
    write_csv(root / OUT["factor"], factors, ["factor_id", "factor_family", "factor_name", "implemented_status", "known_existing_artifacts", "candidate_input_files_found", "candidate_input_file_count", "required_inputs", "source_history_available", "score_history_available", "point_in_time_input_available", "current_snapshot_only", "outcome_linkage_available", "benchmark_linkage_available", "sample_size_metadata_available", "data_quality_flag_available", "exploratory_analysis_possible", "official_backtest_possible", "factor_evidence_possible", "dynamic_adjustment_input_possible", "blocking_reason", "next_required_input_action"])
    write_csv(root / OUT["strategy"], strategies, ["strategy_id", "strategy_name", "candidate_signal_files_found", "candidate_signal_file_count", "entry_signal_inputs_available", "exit_signal_inputs_available", "stop_loss_inputs_available", "position_sizing_inputs_available", "outcome_data_available", "benchmark_data_available", "point_in_time_eligible", "current_snapshot_only", "exploratory_analysis_possible", "official_backtest_possible", "dynamic_adjustment_input_possible", "shadow_dynamic_adjustment_candidate_future", "blocking_reason", "next_required_input_action"])
    write_csv(root / OUT["outcome"], outcomes, ["outcome_source_family", "candidate_file_or_family", "file_found", "contains_forward_return_5d", "contains_forward_return_10d", "contains_forward_return_20d", "contains_relative_return", "contains_max_drawdown", "contains_hit_rate", "contains_sample_count", "contains_as_of_date", "contains_run_id", "point_in_time_eligible", "valid_for_exploratory_analysis", "valid_for_official_backtest", "valid_for_dynamic_adjustment", "blocking_reason"])
    write_csv(root / OUT["benchmark"], benchmarks, ["benchmark_or_regime_id", "candidate_input_found", "candidate_file_or_family", "price_or_event_history_available", "as_of_date_available", "point_in_time_eligible", "usable_for_exploratory_normalization", "usable_for_official_backtest", "usable_for_dynamic_adjustment", "blocking_reason", "next_required_input_action"])
    write_csv(root / OUT["pit"], pits, ["entity_id", "entity_type", "entity_name", "as_of_date_present", "run_id_present", "input_hash_present", "source_artifact_path_present", "source_artifact_hash_present", "formula_version_present_when_score_related", "weight_version_present_when_score_related", "factor_registry_version_present", "strategy_registry_version_present", "source_policy_version_present", "eligibility_rule_version_present", "no_current_alias_as_fact_source", "no_current_snapshot_leakage", "historical_truth_certification_present", "pit_certification_status"])
    write_csv(root / OUT["exploratory"], exploratory, ["entity_type", "entity_id", "entity_name", "exploratory_status", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "shadow_dynamic_adjustment_future_candidate", "reason", "minimum_next_inputs"])
    write_csv(root / OUT["backtest_blockers"], blocker_rows("BACKTEST_BLOCKER", ["missing PIT lineage", "current snapshot leakage risk", "missing source hash", "missing run_id", "missing as_of_date", "missing formula/weight version lineage", "missing factor source history", "missing score component history", "missing source quality history", "missing exclusion/eligibility lineage", "missing outcome data", "missing benchmark data", "insufficient sample size", "no official performance claim allowed", "V19.20-R5 audit-only boundary"]), ["blocker_id", "blocker", "active_in_r5", "blocks_official_backtest", "blocks_factor_evidence", "reason"])
    write_csv(root / OUT["evidence_blockers"], blocker_rows("FACTOR_EVIDENCE_BLOCKER", ["insufficient factor source history", "insufficient score history", "insufficient clean outcome linkage", "insufficient PIT certification", "sample size not established", "benchmark normalization missing", "market regime missing", "current snapshot only", "factor registry version not binding historical rows", "official factor evidence disabled in R5"]), ["blocker_id", "blocker", "active_in_r5", "blocks_official_backtest", "blocks_factor_evidence", "reason"])
    write_csv(root / OUT["dynamic"], dynamic, ["entity_type", "entity_id", "entity_name", "shadow_dynamic_candidate_future", "official_dynamic_adjustment_ready", "required_outcome_fields_available", "required_sample_metadata_available", "required_benchmark_metadata_available", "required_pit_certification_available", "required_guardrails_passed", "blocking_reason", "next_required_action"])
    write_csv(root / OUT["backlog"], backlog_rows(), ["backlog_id", "input_requirement", "needed_for", "current_status", "priority", "blocking_if_missing", "suggested_future_stage"])
    write_csv(root / OUT["sample"], sample_rows(), ["requirement_id", "requirement", "future_threshold", "actual_claim_created", "required_before_official_promotion"])
    write_csv(root / OUT["guardrails"], guardrail_rows(), ["guardrail_id", "guardrail", "mandatory", "r5_status"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r6_purpose", "v20_started", "v19_21_created", "official_outputs_created", "reason"])
    report = build_report(fam_counts, strat_counts, exploratory_ready)
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root, exploratory_ready))
    return {"outputs_created": len(OUT), "inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"), "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"), "files_scanned": len(files), "factor_rows": len(factors), "strategy_rows": len(strategies), "outcome_rows": len(outcomes), "benchmark_rows": len(benchmarks), "exploratory_ready": exploratory_ready, "official_backtest_allowed": 0, "factor_evidence_allowed": 0, "official_dynamic_ready": 0, "fam_counts": dict(fam_counts), "strat_counts": dict(strat_counts), "r4_selected_r5": r4_selected_r5(root)}


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R3_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R3_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R4_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R4_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R4_ACCEPTED_FOR_R5: {'TRUE' if result['r4_selected_r5'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("EFFECTIVENESS_INPUT_AUDIT_CREATED: TRUE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"CANDIDATE_FILES_SCANNED: {result['files_scanned']}")
    print(f"FACTOR_ROWS: {result['factor_rows']}")
    print(f"STRATEGY_ROWS: {result['strategy_rows']}")
    print(f"EXPLORATORY_READY_ROWS: {result['exploratory_ready']}")
    print("OFFICIAL_BACKTEST_ALLOWED_ROWS: 0")
    print("FACTOR_EVIDENCE_ALLOWED_ROWS: 0")
    print("OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0")
    print(f"OUTPUTS_CREATED: {result['outputs_created']}")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R5 factor/strategy effectiveness input availability audit")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
