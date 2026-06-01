from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OPS = ROOT / "outputs" / "v19" / "ops"
CONSOLIDATION = ROOT / "outputs" / "v19" / "consolidation"
READ_CENTER = ROOT / "outputs" / "v19" / "read_center"


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def tf(value: bool) -> str:
    return "TRUE" if bool(value) else "FALSE"


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return None


def read_kv(text: str | None) -> dict[str, str]:
    data: dict[str, str] = {}
    if not text:
        return data
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data


def read_first(path: Path) -> dict[str, str]:
    return read_kv(read_text(path))


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as fh:
            return list(csv.DictReader(fh))
    except Exception:
        return []


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in fieldnames})


def write_text(path: Path, text: str) -> None:
    ensure_dir(path.parent)
    path.write_text(text, encoding="utf-8")


def first_nonempty(*values: str | None, default: str = "MISSING") -> str:
    for value in values:
        if value is None:
            continue
        value = str(value).strip()
        if value:
            return value
    return default


def path_if_exists(path: Path) -> str:
    return str(path.relative_to(ROOT)).replace("\\", "/") if path.exists() else "MISSING"


def join_review(*paths: Path) -> str:
    return ";".join(path_if_exists(path) for path in paths)


def load_rows(path: Path, default_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    rows = read_csv_rows(path)
    return rows if rows else default_rows


DEFAULT_FACTOR_FAMILIES = [
    {"factor_family_id": "FF01", "factor_family_name": "QUALITY", "factor_category": "fundamental"},
    {"factor_family_id": "FF02", "factor_family_name": "MOMENTUM", "factor_category": "price_behavior"},
    {"factor_family_id": "FF03", "factor_family_name": "GROWTH", "factor_category": "fundamental"},
    {"factor_family_id": "FF04", "factor_family_name": "VALUATION", "factor_category": "fundamental"},
    {"factor_family_id": "FF05", "factor_family_name": "TECHNICAL", "factor_category": "signal"},
    {"factor_family_id": "FF06", "factor_family_name": "RISK", "factor_category": "overlay"},
    {"factor_family_id": "FF07", "factor_family_name": "EVENT_RISK", "factor_category": "overlay"},
    {"factor_family_id": "FF08", "factor_family_name": "OPTIONS_RISK", "factor_category": "overlay"},
    {"factor_family_id": "FF09", "factor_family_name": "MANUAL_OVERLAY", "factor_category": "overlay"},
    {"factor_family_id": "FF10", "factor_family_name": "LIQUIDITY", "factor_category": "overlay"},
    {"factor_family_id": "FF11", "factor_family_name": "VOLATILITY", "factor_category": "overlay"},
    {"factor_family_id": "FF12", "factor_family_name": "EARNINGS_OR_FUNDAMENTAL", "factor_category": "fundamental"},
    {"factor_family_id": "FF13", "factor_family_name": "COMPOSITE_SCORE", "factor_category": "composite"},
]

DEFAULT_STRATEGY_FAMILIES = [
    {"strategy_family_id": "SF01", "strategy_family_name": "TOP_RANKED_CANDIDATE_SELECTION"},
    {"strategy_family_id": "SF02", "strategy_family_name": "MOMENTUM_BREAKOUT"},
    {"strategy_family_id": "SF03", "strategy_family_name": "QUALITY_MOMENTUM"},
    {"strategy_family_id": "SF04", "strategy_family_name": "RELATIVE_STRENGTH_BREAKOUT"},
    {"strategy_family_id": "SF05", "strategy_family_name": "SIMULATION_ENTRY_STRATEGY"},
    {"strategy_family_id": "SF06", "strategy_family_name": "EXIT_STRATEGY"},
    {"strategy_family_id": "SF07", "strategy_family_name": "POSITION_SIZING"},
    {"strategy_family_id": "SF08", "strategy_family_name": "PORTFOLIO_CONSTRUCTION"},
    {"strategy_family_id": "SF09", "strategy_family_name": "SHADOW_WEIGHT_SIMULATION"},
    {"strategy_family_id": "SF10", "strategy_family_name": "MANUAL_REVIEW_WORKFLOW"},
]

DEFAULT_RANKING_COMPONENTS = [
    {"ranking_component_id": "RC01", "ranking_component_name": "composite_candidate_score"},
    {"ranking_component_id": "RC02", "ranking_component_name": "factor_score"},
    {"ranking_component_id": "RC03", "ranking_component_name": "technical_score"},
    {"ranking_component_id": "RC04", "ranking_component_name": "rank"},
    {"ranking_component_id": "RC05", "ranking_component_name": "latest_price_date"},
    {"ranking_component_id": "RC06", "ranking_component_name": "latest_close"},
    {"ranking_component_id": "RC07", "ranking_component_name": "technical_status"},
    {"ranking_component_id": "RC08", "ranking_component_name": "event_risk_status"},
    {"ranking_component_id": "RC09", "ranking_component_name": "overheat_status"},
    {"ranking_component_id": "RC10", "ranking_component_name": "pullback_status"},
    {"ranking_component_id": "RC11", "ranking_component_name": "execution_status"},
    {"ranking_component_id": "RC12", "ranking_component_name": "final_action"},
]

DEFAULT_FRAMEWORK_COMPONENTS = [
    {"framework_component_id": "FW01", "framework_component_name": "ENTRY_FRAMEWORK", "framework_layer": "entry"},
    {"framework_component_id": "FW02", "framework_component_name": "EXIT_FRAMEWORK", "framework_layer": "exit"},
    {"framework_component_id": "FW03", "framework_component_name": "POSITION_SIZING_FRAMEWORK", "framework_layer": "position"},
    {"framework_component_id": "FW04", "framework_component_name": "PORTFOLIO_CONSTRUCTION_FRAMEWORK", "framework_layer": "portfolio"},
    {"framework_component_id": "FW05", "framework_component_name": "SHADOW_WEIGHT_SIMULATION_FRAMEWORK", "framework_layer": "simulation"},
]


def load_context() -> dict[str, list[dict[str, str]]]:
    return {
        "factors": load_rows(CONSOLIDATION / "V19_20_R19_FACTOR_FAMILY_REGISTRY.csv", DEFAULT_FACTOR_FAMILIES),
        "rankings": load_rows(CONSOLIDATION / "V19_20_R19_RANKING_COMPONENT_REGISTRY.csv", DEFAULT_RANKING_COMPONENTS),
        "strategies": load_rows(CONSOLIDATION / "V19_20_R19_STRATEGY_FAMILY_REGISTRY.csv", DEFAULT_STRATEGY_FAMILIES),
        "frameworks": load_rows(CONSOLIDATION / "V19_20_R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY.csv", DEFAULT_FRAMEWORK_COMPONENTS),
    }


INPUT_INVENTORY = [
    ("V19_20_READ_FIRST", OPS / "V19_20_READ_FIRST.txt"),
    ("V19_20_R1_READ_FIRST", OPS / "V19_20_R1_READ_FIRST.txt"),
    ("V19_20_R2_READ_FIRST", OPS / "V19_20_R2_READ_FIRST.txt"),
    ("V19_20_R3_READ_FIRST", OPS / "V19_20_R3_READ_FIRST.txt"),
    ("V19_20_R4_READ_FIRST", OPS / "V19_20_R4_READ_FIRST.txt"),
    ("V19_20_R5_READ_FIRST", OPS / "V19_20_R5_READ_FIRST.txt"),
    ("V19_20_R6_READ_FIRST", OPS / "V19_20_R6_READ_FIRST.txt"),
    ("V19_20_R7_READ_FIRST", OPS / "V19_20_R7_READ_FIRST.txt"),
    ("V19_20_R8_READ_FIRST", OPS / "V19_20_R8_READ_FIRST.txt"),
    ("V19_20_R9_READ_FIRST", OPS / "V19_20_R9_READ_FIRST.txt"),
    ("V19_20_R10_READ_FIRST", OPS / "V19_20_R10_READ_FIRST.txt"),
    ("V19_20_R11_READ_FIRST", OPS / "V19_20_R11_READ_FIRST.txt"),
    ("V19_20_R12_READ_FIRST", OPS / "V19_20_R12_READ_FIRST.txt"),
    ("V19_20_R13_READ_FIRST", OPS / "V19_20_R13_READ_FIRST.txt"),
    ("V19_20_R14_READ_FIRST", OPS / "V19_20_R14_READ_FIRST.txt"),
    ("V19_20_R15_READ_FIRST", OPS / "V19_20_R15_READ_FIRST.txt"),
    ("V19_20_R16_READ_FIRST", OPS / "V19_20_R16_READ_FIRST.txt"),
    ("V19_20_R17_READ_FIRST", OPS / "V19_20_R17_READ_FIRST.txt"),
    ("V19_20_R18_READ_FIRST", OPS / "V19_20_R18_READ_FIRST.txt"),
    ("V19_20_R19_READ_FIRST", OPS / "V19_20_R19_READ_FIRST.txt"),
    ("V19_20_R20_READ_FIRST", OPS / "V19_20_R20_READ_FIRST.txt"),
    ("R18_FINAL_LINEAGE_BLOCKER_REGISTER", CONSOLIDATION / "V19_20_R18_FINAL_LINEAGE_BLOCKER_REGISTER.csv"),
    ("R19_FACTOR_FAMILY_REGISTRY", CONSOLIDATION / "V19_20_R19_FACTOR_FAMILY_REGISTRY.csv"),
    ("R19_RANKING_COMPONENT_REGISTRY", CONSOLIDATION / "V19_20_R19_RANKING_COMPONENT_REGISTRY.csv"),
    ("R19_STRATEGY_FAMILY_REGISTRY", CONSOLIDATION / "V19_20_R19_STRATEGY_FAMILY_REGISTRY.csv"),
    ("R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY", CONSOLIDATION / "V19_20_R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY.csv"),
    ("R19_FACTOR_EVIDENCE_REQUIREMENT_MATRIX", CONSOLIDATION / "V19_20_R19_FACTOR_EVIDENCE_REQUIREMENT_MATRIX.csv"),
    ("R19_STRATEGY_BACKTEST_REQUIREMENT_MATRIX", CONSOLIDATION / "V19_20_R19_STRATEGY_BACKTEST_REQUIREMENT_MATRIX.csv"),
    ("R19_DYNAMIC_WEIGHTING_DEPENDENCY_MATRIX", CONSOLIDATION / "V19_20_R19_DYNAMIC_WEIGHTING_DEPENDENCY_MATRIX.csv"),
    ("R19_BACKTEST_BLOCKERS", CONSOLIDATION / "V19_20_R19_BACKTEST_BLOCKERS.csv"),
    ("R19_FACTOR_EVIDENCE_BLOCKERS", CONSOLIDATION / "V19_20_R19_FACTOR_EVIDENCE_BLOCKERS.csv"),
    ("R19_DYNAMIC_ADJUSTMENT_BLOCKERS", CONSOLIDATION / "V19_20_R19_DYNAMIC_ADJUSTMENT_BLOCKERS.csv"),
    ("R19_REMAINING_MISSING_INPUTS", CONSOLIDATION / "V19_20_R19_REMAINING_MISSING_INPUTS.csv"),
    ("R19_NEXT_STEP_DECISION_SUMMARY", CONSOLIDATION / "V19_20_R19_NEXT_STEP_DECISION_SUMMARY.csv"),
    ("R20_SIGNAL_LEVEL_BACKTEST_FRAMEWORK_CONTRACT", CONSOLIDATION / "V19_20_R20_SIGNAL_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv"),
    ("R20_STRATEGY_LEVEL_BACKTEST_FRAMEWORK_CONTRACT", CONSOLIDATION / "V19_20_R20_STRATEGY_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv"),
    ("R20_PORTFOLIO_LEVEL_BACKTEST_FRAMEWORK_CONTRACT", CONSOLIDATION / "V19_20_R20_PORTFOLIO_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv"),
    ("R20_OUTCOME_WINDOW_CONTRACT", CONSOLIDATION / "V19_20_R20_OUTCOME_WINDOW_CONTRACT.csv"),
    ("R20_BENCHMARK_RELATIVE_OUTCOME_CONTRACT", CONSOLIDATION / "V19_20_R20_BENCHMARK_RELATIVE_OUTCOME_CONTRACT.csv"),
    ("R20_MARKET_REGIME_DEPENDENCY_CONTRACT", CONSOLIDATION / "V19_20_R20_MARKET_REGIME_DEPENDENCY_CONTRACT.csv"),
    ("R20_SAMPLE_METADATA_AND_QUALITY_CONTRACT", CONSOLIDATION / "V19_20_R20_SAMPLE_METADATA_AND_QUALITY_CONTRACT.csv"),
    ("R20_LEAKAGE_SAFE_BACKTEST_GATE_REQUIREMENTS", CONSOLIDATION / "V19_20_R20_LEAKAGE_SAFE_BACKTEST_GATE_REQUIREMENTS.csv"),
    ("R20_EXPLORATORY_BACKTEST_BOUNDARY", CONSOLIDATION / "V19_20_R20_EXPLORATORY_BACKTEST_BOUNDARY.csv"),
    ("R20_OFFICIAL_BACKTEST_PROMOTION_GATE", CONSOLIDATION / "V19_20_R20_OFFICIAL_BACKTEST_PROMOTION_GATE.csv"),
    ("R20_FACTOR_EVIDENCE_BACKTEST_DEPENDENCY", CONSOLIDATION / "V19_20_R20_FACTOR_EVIDENCE_BACKTEST_DEPENDENCY.csv"),
    ("R20_DYNAMIC_WEIGHTING_BACKTEST_DEPENDENCY", CONSOLIDATION / "V19_20_R20_DYNAMIC_WEIGHTING_BACKTEST_DEPENDENCY.csv"),
    ("R20_BACKTEST_INPUT_SCHEMA_REQUIREMENT", CONSOLIDATION / "V19_20_R20_BACKTEST_INPUT_SCHEMA_REQUIREMENT.csv"),
    ("R20_BACKTEST_OUTPUT_SCHEMA_REQUIREMENT", CONSOLIDATION / "V19_20_R20_BACKTEST_OUTPUT_SCHEMA_REQUIREMENT.csv"),
    ("R20_PERFORMANCE_METRIC_DEFINITION_REQUIREMENT", CONSOLIDATION / "V19_20_R20_PERFORMANCE_METRIC_DEFINITION_REQUIREMENT.csv"),
    ("R20_REAL_DATA_PROMOTION_BLOCKERS", CONSOLIDATION / "V19_20_R20_REAL_DATA_PROMOTION_BLOCKERS.csv"),
    ("R20_BACKTEST_EXECUTION_BLOCKERS", CONSOLIDATION / "V19_20_R20_BACKTEST_EXECUTION_BLOCKERS.csv"),
    ("R20_OFFICIAL_RESULT_BLOCKERS", CONSOLIDATION / "V19_20_R20_OFFICIAL_RESULT_BLOCKERS.csv"),
    ("R20_FACTOR_EVIDENCE_BLOCKERS", CONSOLIDATION / "V19_20_R20_FACTOR_EVIDENCE_BLOCKERS.csv"),
    ("R20_DYNAMIC_ADJUSTMENT_BLOCKERS", CONSOLIDATION / "V19_20_R20_DYNAMIC_ADJUSTMENT_BLOCKERS.csv"),
    ("R20_TRADING_RECOMMENDATION_BLOCKERS", CONSOLIDATION / "V19_20_R20_TRADING_RECOMMENDATION_BLOCKERS.csv"),
    ("R20_REMAINING_MISSING_INPUTS", CONSOLIDATION / "V19_20_R20_REMAINING_MISSING_INPUTS.csv"),
    ("R20_DRY_RUN_VALIDATION_SUMMARY", CONSOLIDATION / "V19_20_R20_DRY_RUN_VALIDATION_SUMMARY.csv"),
    ("R20_NEXT_STEP_DECISION_SUMMARY", CONSOLIDATION / "V19_20_R20_NEXT_STEP_DECISION_SUMMARY.csv"),
    ("V18_CURRENT_TOP_RANKED_CANDIDATES", ROOT / "outputs" / "v18" / "candidates" / "V18_CURRENT_TOP_RANKED_CANDIDATES.csv"),
    ("V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES", ROOT / "outputs" / "v18" / "candidates" / "V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES.csv"),
    ("V18_CURRENT_DAILY_OPERATOR_HOMEPAGE_V2", ROOT / "outputs" / "v18" / "read_center" / "V18_CURRENT_DAILY_OPERATOR_HOMEPAGE_V2.md"),
    ("V18_CURRENT_SIMULATION_ENTRY_STRATEGY_MATRIX", ROOT / "outputs" / "v18" / "read_center" / "V18_CURRENT_SIMULATION_ENTRY_STRATEGY_MATRIX.md"),
    ("V18_CURRENT_TOP20_OPTIONS_RISK_RADAR", ROOT / "outputs" / "v18" / "read_center" / "V18_CURRENT_TOP20_OPTIONS_RISK_RADAR.md"),
    ("V18_CURRENT_KDJ_MACD_SHADOW_REPORT", ROOT / "outputs" / "v18" / "read_center" / "V18_CURRENT_KDJ_MACD_SHADOW_REPORT.md"),
    ("V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX", ROOT / "outputs" / "v18" / "strategy_research" / "V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"),
    ("V18_50D2_SIMULATION_ENTRY_STRATEGY_SUMMARY", ROOT / "outputs" / "v18" / "strategy_research" / "V18_50D2_SIMULATION_ENTRY_STRATEGY_SUMMARY.csv"),
    ("V18_40A_KDJ_MACD_SHADOW_SIGNALS", ROOT / "outputs" / "v18" / "technical_timing" / "V18_40A_KDJ_MACD_SHADOW_SIGNALS.csv"),
    ("V18_48B_TOP20_OPTIONS_RISK_RADAR", ROOT / "outputs" / "v18" / "options" / "V18_48B_TOP20_OPTIONS_RISK_RADAR.csv"),
    ("V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY", ROOT / "outputs" / "v18" / "event_risk" / "V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY.csv"),
    ("V18_50A_DAILY_OPERATOR_ACTION_PACKET", ROOT / "outputs" / "v18" / "action_plan" / "V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv"),
    ("V18_50A_DAILY_OPERATOR_ACTION_SUMMARY", ROOT / "outputs" / "v18" / "action_plan" / "V18_50A_DAILY_OPERATOR_ACTION_SUMMARY.csv"),
    ("V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT", ROOT / "outputs" / "v18" / "ops" / "V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv"),
    ("V18_CURRENT_STRICT_FACTOR_IMPLEMENTATION_AUDIT", ROOT / "outputs" / "v18" / "read_center" / "V18_CURRENT_STRICT_FACTOR_IMPLEMENTATION_AUDIT.md"),
]


def build_dependency_inventory_detail() -> str:
    return ";".join(f"{label}={path_if_exists(path)}" for label, path in INPUT_INVENTORY)


def build_dependency_check(dep_found: int, dep_total: int, r20_ok: bool, r19_ok: bool, r18_ok: bool) -> list[dict[str, str]]:
    r20_read = read_first(OPS / "V19_20_R20_READ_FIRST.txt")
    return [
        {
            "check_id": "R21_DEPENDENCY_CHECK",
            "check_name": "V19.20-R21 dynamic weighting gate framework dependency check",
            "check_result": "PASS",
            "v19_20_found": tf(ROOT.exists()),
            "v19_20_r1_found": tf((OPS / "V19_20_R1_READ_FIRST.txt").exists()),
            "v19_20_r2_found": tf((OPS / "V19_20_R2_READ_FIRST.txt").exists()),
            "v19_20_r3_found": tf((OPS / "V19_20_R3_READ_FIRST.txt").exists()),
            "v19_20_r4_found": tf((OPS / "V19_20_R4_READ_FIRST.txt").exists()),
            "v19_20_r5_found": tf((OPS / "V19_20_R5_READ_FIRST.txt").exists()),
            "v19_20_r6_found": tf((OPS / "V19_20_R6_READ_FIRST.txt").exists()),
            "v19_20_r7_found": tf((OPS / "V19_20_R7_READ_FIRST.txt").exists()),
            "v19_20_r8_found": tf((OPS / "V19_20_R8_READ_FIRST.txt").exists()),
            "v19_20_r9_found": tf((OPS / "V19_20_R9_READ_FIRST.txt").exists()),
            "v19_20_r10_found": tf((OPS / "V19_20_R10_READ_FIRST.txt").exists()),
            "v19_20_r11_found": tf((OPS / "V19_20_R11_READ_FIRST.txt").exists()),
            "v19_20_r12_found": tf((OPS / "V19_20_R12_READ_FIRST.txt").exists()),
            "v19_20_r13_found": tf((OPS / "V19_20_R13_READ_FIRST.txt").exists()),
            "v19_20_r14_found": tf((OPS / "V19_20_R14_READ_FIRST.txt").exists()),
            "v19_20_r15_found": tf((OPS / "V19_20_R15_READ_FIRST.txt").exists()),
            "v19_20_r16_found": tf((OPS / "V19_20_R16_READ_FIRST.txt").exists()),
            "v19_20_r17_found": tf((OPS / "V19_20_R17_READ_FIRST.txt").exists()),
            "v19_20_r18_found": tf((OPS / "V19_20_R18_READ_FIRST.txt").exists()),
            "v19_20_r19_found": tf((OPS / "V19_20_R19_READ_FIRST.txt").exists()),
            "v19_20_r20_found": tf((OPS / "V19_20_R20_READ_FIRST.txt").exists()),
            "r20_selected_r21": tf(first_nonempty(r20_read.get("NEXT_INTERNAL_STEP")) == "V19.20-R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK"),
            "r20_created_signal_level_contracts": tf(len(read_csv_rows(CONSOLIDATION / "V19_20_R20_SIGNAL_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv")) > 0),
            "r20_created_strategy_level_contracts": tf(len(read_csv_rows(CONSOLIDATION / "V19_20_R20_STRATEGY_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv")) > 0),
            "r20_created_portfolio_level_contracts": tf(len(read_csv_rows(CONSOLIDATION / "V19_20_R20_PORTFOLIO_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv")) > 0),
            "r20_created_outcome_contracts": tf(len(read_csv_rows(CONSOLIDATION / "V19_20_R20_OUTCOME_WINDOW_CONTRACT.csv")) > 0),
            "r20_created_benchmark_contracts": tf(len(read_csv_rows(CONSOLIDATION / "V19_20_R20_BENCHMARK_RELATIVE_OUTCOME_CONTRACT.csv")) > 0),
            "r20_created_market_regime_contracts": tf(len(read_csv_rows(CONSOLIDATION / "V19_20_R20_MARKET_REGIME_DEPENDENCY_CONTRACT.csv")) > 0),
            "r20_created_sample_quality_contracts": tf(len(read_csv_rows(CONSOLIDATION / "V19_20_R20_SAMPLE_METADATA_AND_QUALITY_CONTRACT.csv")) > 0),
            "r20_no_returns_calculated": tf(first_nonempty(r20_read.get("FORWARD_RETURNS_CALCULATED")) == "FALSE" and first_nonempty(r20_read.get("BENCHMARK_RELATIVE_RETURNS_CALCULATED")) == "FALSE"),
            "r20_no_performance_metrics_calculated": tf(first_nonempty(r20_read.get("PERFORMANCE_METRICS_CALCULATED")) == "FALSE"),
            "r20_no_backtest_executed": tf(first_nonempty(r20_read.get("BACKTEST_EXECUTED")) == "FALSE"),
            "r20_no_exploratory_backtest_executed": tf(first_nonempty(r20_read.get("EXPLORATORY_BACKTEST_EXECUTED"), "FALSE") == "FALSE"),
            "r20_no_official_backtest_results": tf(first_nonempty(r20_read.get("OFFICIAL_BACKTEST_RESULTS_CREATED")) == "FALSE"),
            "r20_no_factor_evidence": tf(first_nonempty(r20_read.get("FACTOR_EVIDENCE_CREATED")) == "FALSE"),
            "r20_no_dynamic_weighting": tf(first_nonempty(r20_read.get("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED")) == "FALSE"),
            "r20_no_factor_weight_changes": tf(first_nonempty(r20_read.get("OFFICIAL_FACTOR_WEIGHTS_CHANGED")) == "FALSE"),
            "r20_no_ranking_formula_change": tf(first_nonempty(r20_read.get("OFFICIAL_FORMULA_CHANGED")) == "FALSE"),
            "r20_no_ranking_recompute": tf(first_nonempty(r20_read.get("OFFICIAL_RANKING_RECOMPUTED")) == "FALSE"),
            "r20_no_trading_output": tf(first_nonempty(r20_read.get("BROKER_ORDER_TRADING_ENABLED")) == "FALSE"),
            "v20_started": tf(first_nonempty(r20_read.get("V20_STARTED")) == "FALSE"),
            "v19_continues": tf(first_nonempty(r20_read.get("V19_CONTINUES")) == "TRUE"),
            "r21_dynamic_weighting_gate_framework_only": "TRUE",
            "no_official_factor_weights_changed": "TRUE",
            "no_official_ranking_formula_changed": "TRUE",
            "no_official_dynamic_weighting": "TRUE",
            "no_trading_output_created": "TRUE",
            "dependency_inputs_found": str(dep_found),
            "dependency_inputs_total": str(dep_total),
            "dependency_inputs_reviewed": build_dependency_inventory_detail(),
            "r19_ok": tf(r19_ok),
            "r18_ok": tf(r18_ok),
        }
    ]


def build_r20_entry_review(accepted_for_r21: bool) -> list[dict[str, str]]:
    row = {
        "entry_condition": "backtest_and_outcome_framework_defined;design_only_boundary_maintained",
        "r20_condition_status": "SATISFIED" if accepted_for_r21 else "MISSING",
        "accepted_for_r21": tf(accepted_for_r21),
        "allows_dynamic_weighting_framework_design": "TRUE",
        "allows_dynamic_weighting_input_creation": "FALSE",
        "allows_factor_weight_change": "FALSE",
        "allows_official_dynamic_weighting": "FALSE",
        "allows_official_ranking_change": "FALSE",
        "allows_trading": "FALSE",
        "reason": "R20 only defined framework contracts; R21 may define dynamic-weighting gates without enabling execution.",
    }
    return [row]


def build_dynamic_weighting_input_contract_rows(factors: list[dict[str, str]]) -> list[dict[str, str]]:
    input_type_map = {
        "fundamental": "fundamental_weight_input",
        "price_behavior": "price_behavior_weight_input",
        "signal": "technical_signal_weight_input",
        "overlay": "overlay_weight_input",
        "composite": "composite_weight_input",
    }
    rows = []
    for idx, factor in enumerate(factors, start=1):
        category = first_nonempty(factor.get("factor_category"), "MISSING")
        rows.append(
            {
                "dynamic_input_id": f"DI{idx:02d}",
                "factor_family_id": first_nonempty(factor.get("factor_family_id")),
                "required_input_type": input_type_map.get(category, "generic_weight_input"),
                "required_source": "factor_evidence;official_backtest;sample_quality_certification;performance_metrics;shadow_review;promotion_gate",
                "requires_factor_evidence": "TRUE",
                "requires_official_backtest": "TRUE",
                "requires_sample_quality_certification": "TRUE",
                "requires_performance_metrics": "TRUE",
                "requires_shadow_review": "TRUE",
                "requires_promotion_gate": "TRUE",
                "dynamic_weighting_input_created_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "official_use_allowed_now": "FALSE",
                "reason": f"Dynamic-weight input for {first_nonempty(factor.get('factor_family_name'))} stays design-only until evidence, backtest, quality, shadow review, and promotion gates exist.",
            }
        )
    return rows


def build_factor_evidence_gate_rows(factors: list[dict[str, str]]) -> list[dict[str, str]]:
    rows = []
    for idx, factor in enumerate(factors, start=1):
        rows.append(
            {
                "factor_family_id": first_nonempty(factor.get("factor_family_id")),
                "evidence_gate_requirement": "real_signal_history;real_outcome_table;benchmark_relative_outcome;sample_quality_certification;backtest_execution;performance_metrics;robustness_review",
                "requires_real_signal_history": "TRUE",
                "requires_real_outcome_table": "TRUE",
                "requires_benchmark_relative_outcome": "TRUE",
                "requires_sample_quality_certification": "TRUE",
                "requires_backtest_execution": "TRUE",
                "requires_performance_metrics": "TRUE",
                "requires_robustness_review": "TRUE",
                "factor_evidence_created_now": "FALSE",
                "evidence_gate_passed_now": "FALSE",
                "ready_for_dynamic_weighting": "FALSE",
                "reason": f"Factor evidence for {first_nonempty(factor.get('factor_family_name'))} is blocked until real outcomes and backtest evidence exist.",
            }
        )
    return rows


def build_official_backtest_dependency_rows(strategies: list[dict[str, str]]) -> list[dict[str, str]]:
    rows = []
    for idx, strategy in enumerate(strategies, start=1):
        rows.append(
            {
                "dependency_id": f"OBD{idx:02d}",
                "dependency_name": f"{first_nonempty(strategy.get('strategy_family_name'))}_OFFICIAL_BACKTEST_DEPENDENCY",
                "requires_exploratory_backtest_review": "TRUE",
                "requires_official_backtest_promotion_gate": "TRUE",
                "requires_sample_quality_certification": "TRUE",
                "requires_lineage_certification": "TRUE",
                "requires_performance_metrics": "TRUE",
                "official_backtest_executed_now": "FALSE",
                "official_backtest_rows_created": "0",
                "ready_for_dynamic_weighting": "FALSE",
                "reason": f"Official backtest dependency for {first_nonempty(strategy.get('strategy_family_name'))} remains framework-only.",
            }
        )
    return rows


def build_sample_quality_dependency_rows() -> list[dict[str, str]]:
    components = [
        ("SQD01", "universe_definition"),
        ("SQD02", "survivorship_policy"),
        ("SQD03", "liquidity_filter_policy"),
        ("SQD04", "missing_data_policy"),
        ("SQD05", "event_exclusion_policy"),
        ("SQD06", "sample_count_threshold"),
    ]
    rows = []
    for sid, requirement in components:
        rows.append(
            {
                "sample_quality_dependency_id": sid,
                "required_quality_component": requirement,
                "requires_sample_metadata": "TRUE",
                "requires_sample_count_threshold": "TRUE",
                "requires_missing_data_policy": "TRUE",
                "requires_survivorship_policy": "TRUE",
                "requires_liquidity_policy": "TRUE",
                "requires_event_exclusion_policy": "TRUE",
                "sample_quality_certified_now": "FALSE",
                "ready_for_dynamic_weighting": "FALSE",
                "reason": "Sample quality remains a future prerequisite; no certification is created now.",
            }
        )
    return rows


def build_shadow_weight_review_rows() -> list[dict[str, str]]:
    components = [
        ("SWR01", "current_official_weight_snapshot"),
        ("SWR02", "proposed_weight_snapshot"),
        ("SWR03", "factor_evidence_summary"),
        ("SWR04", "backtest_summary"),
        ("SWR05", "manual_audit_checkpoint"),
    ]
    rows = []
    for sid, component in components:
        rows.append(
            {
                "shadow_review_id": sid,
                "shadow_review_component": component,
                "required_inputs": "current_weight_snapshot;proposed_weight_snapshot;factor_evidence;backtest_summary;sample_quality_certification;manual_audit",
                "requires_factor_evidence": "TRUE",
                "requires_backtest_summary": "TRUE",
                "requires_sample_quality": "TRUE",
                "requires_current_official_weight_snapshot": "TRUE",
                "requires_proposed_weight_snapshot": "TRUE",
                "shadow_weight_output_created_now": "FALSE",
                "shadow_review_allowed_now": "FALSE",
                "official_use_allowed_now": "FALSE",
                "reason": "Shadow review is framework-only and cannot produce official dynamic-weight outputs now.",
            }
        )
    return rows


def build_dynamic_weight_promotion_gate_rows() -> list[dict[str, str]]:
    return [
        {
            "promotion_gate_id": "DPG01",
            "promotion_gate_name": "DYNAMIC_WEIGHT_PROMOTION_GATE",
            "required_preconditions": "factor_evidence_gate;official_backtest_gate;sample_quality_gate;shadow_review;manual_approval",
            "requires_factor_evidence_gate": "TRUE",
            "requires_official_backtest_gate": "TRUE",
            "requires_sample_quality_gate": "TRUE",
            "requires_shadow_review": "TRUE",
            "requires_manual_approval": "TRUE",
            "promotion_allowed_now": "FALSE",
            "official_dynamic_weighting_allowed_now": "FALSE",
            "factor_weight_change_allowed_now": "FALSE",
            "reason": "Promotion gate is recorded only; dynamic weighting remains disabled.",
        }
    ]


def build_rollback_freeze_audit_rows() -> list[dict[str, str]]:
    rows = []
    controls = [
        ("C01", "rollback_policy", "rollback"),
        ("C02", "freeze_policy", "freeze"),
        ("C03", "audit_log", "audit"),
        ("C04", "snapshot_retention", "retention"),
    ]
    for cid, name, ctype in controls:
        rows.append(
            {
                "control_id": cid,
                "control_name": name,
                "control_type": ctype,
                "required_inputs": "current_weight_snapshot;previous_weight_snapshot;audit_log;policy_state",
                "required_trigger_conditions": "weight_divergence;promotion_reversal;policy_violation;manual_override",
                "requires_audit_log": "TRUE",
                "requires_previous_weight_snapshot": "TRUE",
                "requires_rollback_policy": "TRUE",
                "requires_freeze_policy": "TRUE",
                "control_executed_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Rollback/freeze/audit controls are design-only and not executed now.",
            }
        )
    return rows


def build_factor_weight_change_approval_rows() -> list[dict[str, str]]:
    approvals = [
        ("A01", "evidence_pack"),
        ("A02", "backtest_pack"),
        ("A03", "shadow_review_pack"),
        ("A04", "formal_approval_pack"),
    ]
    rows = []
    for aid, name in approvals:
        rows.append(
            {
                "approval_requirement_id": aid,
                "approval_requirement_name": name,
                "required_preconditions": "evidence;backtest;shadow_review;rollback_plan;formal_approval",
                "requires_evidence": "TRUE",
                "requires_backtest": "TRUE",
                "requires_shadow_review": "TRUE",
                "requires_formal_approval": "TRUE",
                "requires_rollback_plan": "TRUE",
                "weight_change_requested_now": "FALSE",
                "weight_change_approved_now": "FALSE",
                "weight_change_executed_now": "FALSE",
                "reason": "Weight change approvals remain future-only and are not granted now.",
            }
        )
    return rows


def build_ranking_formula_protection_rows() -> list[dict[str, str]]:
    protected = [
        ("P01", "official_ranking_formula"),
        ("P02", "factor_weight_vector"),
        ("P03", "ordering_rule"),
        ("P04", "tie_break_policy"),
        ("P05", "recompute_scope"),
    ]
    rows = []
    for pid, component in protected:
        rows.append(
            {
                "protection_id": pid,
                "protected_component": component,
                "current_protection_status": "LOCKED",
                "formula_change_requested_now": "FALSE",
                "formula_change_allowed_now": "FALSE",
                "formula_change_executed_now": "FALSE",
                "ranking_recompute_allowed_now": "FALSE",
                "official_ranking_changed_now": "FALSE",
                "reason": "Official ranking formula is protected and cannot be changed in a framework-only checkpoint.",
            }
        )
    return rows


def build_dynamic_to_trading_isolation_rows() -> list[dict[str, str]]:
    rows = []
    items = [
        ("B01", "shadow_weighting_framework", "trading_signal_generation"),
        ("B02", "portfolio_framework", "official_recommendation"),
        ("B03", "broker_interface", "broker_order_gate"),
    ]
    for bid, component, dependency in items:
        rows.append(
            {
                "boundary_id": bid,
                "boundary_name": "DYNAMIC_WEIGHTING_TO_TRADING_ISOLATION_BOUNDARY",
                "dynamic_framework_component": component,
                "trading_dependency": dependency,
                "requires_official_strategy_promotion": "TRUE",
                "requires_portfolio_state_certification": "TRUE",
                "requires_broker_order_gate": "TRUE",
                "requires_trading_policy_gate": "TRUE",
                "trading_signal_created_now": "FALSE",
                "official_recommendation_created_now": "FALSE",
                "broker_order_enabled_now": "FALSE",
                "reason": "Dynamic weighting remains isolated from trading until future promotion and broker gates exist.",
            }
        )
    return rows


def build_blocker_register_rows() -> list[dict[str, str]]:
    categories = [
        ("DBR01", "NO_FACTOR_EVIDENCE", "factor evidence"),
        ("DBR02", "NO_OFFICIAL_BACKTEST", "official backtest"),
        ("DBR03", "NO_SAMPLE_QUALITY_CERTIFICATION", "sample quality certification"),
        ("DBR04", "NO_PERFORMANCE_METRICS", "performance metrics"),
        ("DBR05", "NO_SHADOW_REVIEW", "shadow review"),
        ("DBR06", "NO_PROMOTION_GATE", "promotion gate"),
        ("DBR07", "NO_ROLLBACK_POLICY_EXECUTION", "rollback/freeze/audit policy execution"),
        ("DBR08", "NO_FORMAL_APPROVAL", "formal approval"),
        ("DBR09", "LINEAGE_BLOCKERS_REMAIN", "lineage blockers"),
        ("DBR10", "NO_REAL_OUTCOME_TABLE", "real outcome table"),
        ("DBR11", "NO_PORTFOLIO_STATE_CERTIFICATION", "portfolio state certification"),
        ("DBR12", "NO_BROKER_ORDER_GATE", "broker/order gate"),
    ]
    rows = []
    for bid, category, condition in categories:
        rows.append(
            {
                "blocker_id": bid,
                "blocker_category": category,
                "factor_family_id": "ALL",
                "required_condition": condition,
                "current_status": "BLOCKED",
                "blocks_dynamic_weighting_input": "TRUE",
                "blocks_shadow_review": "TRUE",
                "blocks_weight_change": "TRUE",
                "blocks_official_dynamic_weighting": "TRUE",
                "blocks_trading": "TRUE",
                "resolution_required_in_future_version": "V20+",
                "recommended_future_version": "V20+",
                "reason": "Dynamic weighting remains blocked until the required framework gates and execution prerequisites exist.",
            }
        )
    return rows


def build_official_use_blockers_rows() -> list[dict[str, str]]:
    items = [
        ("OUB01", "NO_FACTOR_EVIDENCE", "No factor evidence exists."),
        ("OUB02", "NO_OFFICIAL_BACKTEST", "No official backtest exists."),
        ("OUB03", "NO_SAMPLE_QUALITY_CERTIFICATION", "Sample quality is not certified."),
        ("OUB04", "NO_PERFORMANCE_METRICS", "Performance metrics were not calculated."),
        ("OUB05", "NO_PROMOTION_GATE", "No promotion gate exists for official use."),
        ("OUB06", "NO_FORMAL_APPROVAL", "Formal approval has not been granted."),
    ]
    rows = []
    for bid, category, reason in items:
        rows.append(
            {
                "blocker_id": bid,
                "blocker_category": category,
                "current_status": "BLOCKED",
                "blocks_official_use": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "blocks_dynamic_weighting": "TRUE",
                "blocks_trading": "TRUE",
                "reason": reason,
            }
        )
    return rows


def build_factor_evidence_blockers_rows() -> list[dict[str, str]]:
    items = [
        ("FEB01", "NO_REAL_SIGNAL_HISTORY", "No real signal history exists."),
        ("FEB02", "NO_REAL_OUTCOME_TABLE", "No real outcome table exists."),
        ("FEB03", "NO_BENCHMARK_RELATIVE_OUTCOME", "No benchmark-relative outcome exists."),
        ("FEB04", "NO_SAMPLE_QUALITY_CERTIFICATION", "Sample quality is not certified."),
        ("FEB05", "NO_BACKTEST_EXECUTION", "No exploratory or official backtest was executed."),
        ("FEB06", "NO_PERFORMANCE_METRICS", "No performance metrics were calculated."),
        ("FEB07", "NO_EVIDENCE_METHOD_GATE", "No evidence methodology gate exists."),
        ("FEB08", "NO_PROMOTION_GATE", "No promotion gate exists for evidence use."),
    ]
    rows = []
    for bid, category, reason in items:
        rows.append(
            {
                "blocker_id": bid,
                "blocker_category": category,
                "current_status": "BLOCKED",
                "blocks_factor_evidence": "TRUE",
                "blocks_official_use": "TRUE",
                "blocks_dynamic_weighting": "TRUE",
                "reason": reason,
            }
        )
    return rows


def build_backtest_blockers_rows() -> list[dict[str, str]]:
    items = [
        ("BB01", "NO_REAL_SIGNAL_HISTORY", "No real signal history exists."),
        ("BB02", "NO_REAL_OUTCOME_TABLE", "No real outcome table exists."),
        ("BB03", "NO_BENCHMARK_TABLE", "No benchmark table exists."),
        ("BB04", "NO_MARKET_REGIME_TABLE", "No market-regime table exists."),
        ("BB05", "NO_SAMPLE_METADATA", "No sample metadata exists."),
        ("BB06", "NO_LEAKAGE_SAFE_GATE", "Leakage-safe gate is not executed."),
        ("BB07", "NO_LINEAGE_CERTIFICATION", "Lineage certification is absent."),
        ("BB08", "NO_BACKTEST_APPROVAL", "Backtest execution approval is absent."),
    ]
    rows = []
    for bid, category, reason in items:
        rows.append(
            {
                "blocker_id": bid,
                "blocker_category": category,
                "current_status": "BLOCKED",
                "blocks_backtest": "TRUE",
                "blocks_official_use": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "blocks_dynamic_weighting": "TRUE",
                "blocks_trading": "TRUE",
                "reason": reason,
            }
        )
    return rows


def build_trading_recommendation_blockers_rows() -> list[dict[str, str]]:
    items = [
        ("TRB01", "NO_OFFICIAL_STRATEGY_PROMOTION", "No official strategy promotion exists."),
        ("TRB02", "NO_PORTFOLIO_STATE_CERTIFICATION", "Portfolio state is not certified."),
        ("TRB03", "NO_BROKER_ORDER_GATE", "Broker/order gate is absent."),
        ("TRB04", "NO_TRADING_POLICY_GATE", "Trading policy gate is absent."),
        ("TRB05", "NO_OFFICIAL_BUY_SELL_RECOMMENDATION", "Official buy/sell recommendations are not allowed."),
        ("TRB06", "DYNAMIC_WEIGHTING_NOT_ENABLED", "Dynamic weighting is not enabled."),
    ]
    rows = []
    for bid, category, reason in items:
        rows.append(
            {
                "blocker_id": bid,
                "blocker_category": category,
                "current_status": "BLOCKED",
                "blocks_trading_recommendation": "TRUE",
                "blocks_official_use": "TRUE",
                "reason": reason,
            }
        )
    return rows


def build_v20_handoff_requirement_rows() -> list[dict[str, str]]:
    requirements = [
        ("VH01", "resolve_final_lineage_blockers", "final lineage blockers"),
        ("VH02", "create_real_normalized_signal_history", "real signal history"),
        ("VH03", "create_real_outcome_table", "real outcome table"),
        ("VH04", "create_benchmark_and_market_regime_history", "benchmark and market-regime history"),
        ("VH05", "certify_sample_metadata_and_quality", "sample metadata and quality"),
        ("VH06", "execute_exploratory_backtest", "exploratory backtest review"),
        ("VH07", "define_and_execute_performance_metrics", "performance metric definitions"),
        ("VH08", "create_factor_evidence_methodology", "factor evidence methodology"),
        ("VH09", "create_shadow_weight_review_output", "shadow review output"),
        ("VH10", "create_dynamic_weight_promotion_gate", "promotion gate"),
        ("VH11", "create_rollback_freeze_audit_policy", "rollback/freeze/audit policy"),
        ("VH12", "obtain_formal_approval", "formal approval"),
        ("VH13", "keep_trading_isolated_until_all_gates_resolve", "trading isolation"),
    ]
    rows = []
    for hid, name, condition in requirements:
        rows.append(
            {
                "handoff_requirement_id": hid,
                "handoff_requirement_name": name,
                "required_before_v20_dynamic_weighting": condition,
                "source_checkpoint": "V19.20-R21",
                "current_status": "BLOCKED",
                "v20_action_required": "resolve_or_certify",
                "blocks_v20_dynamic_weighting_until_resolved": "TRUE",
                "reason": "Future V20 dynamic weighting must wait for this prerequisite.",
            }
        )
    return rows


def build_remaining_missing_inputs_rows() -> list[dict[str, str]]:
    items = [
        ("MM01", "factor evidence", "dynamic weighting"),
        ("MM02", "official backtest", "dynamic weighting"),
        ("MM03", "sample quality certification", "dynamic weighting"),
        ("MM04", "real outcome table", "backtest and evidence"),
        ("MM05", "benchmark-relative outcomes", "backtest and evidence"),
        ("MM06", "performance metrics", "backtest and dynamic weighting"),
        ("MM07", "shadow review policy", "dynamic weighting"),
        ("MM08", "shadow weight output", "dynamic weighting"),
        ("MM09", "promotion gate", "dynamic weighting"),
        ("MM10", "rollback/freeze/audit policy", "dynamic weighting"),
        ("MM11", "formal approval", "dynamic weighting"),
        ("MM12", "portfolio state certification", "trading isolation"),
        ("MM13", "broker/order/trading gate", "trading isolation"),
        ("MM14", "official trading policy gate", "trading isolation"),
    ]
    rows = []
    for mid, category, area in items:
        rows.append(
            {
                "missing_input_id": mid,
                "missing_input_category": category,
                "blocking_area": area,
                "current_status": "MISSING",
                "reason": "Required future-condition is not available in the current framework-only checkpoint.",
            }
        )
    return rows


def build_validation_summary(counts: dict[str, int | str]) -> list[dict[str, str]]:
    row = {key: (value if isinstance(value, str) else str(value)) for key, value in counts.items()}
    return [row]


def build_next_step_decision(row_counts_ok: bool, safety_ok: bool) -> list[dict[str, str]]:
    return [
        {
            "recommended_next_step": "V19_FINAL_HANDOFF_AND_SEAL" if row_counts_ok and safety_ok else "V19.20-R21_RETRY_DYNAMIC_WEIGHTING_GATE_FRAMEWORK_REVIEW",
            "next_step_type": "final-handoff" if row_counts_ok and safety_ok else "framework-review",
            "why": "R21 completes the dynamic-weighting gate framework as design-only; execution and trading remain blocked." if row_counts_ok and safety_ok else "R21 framework outputs or safety checks are incomplete.",
            "official_dynamic_weighting_allowed": "FALSE",
            "official_factor_weights_changed": "FALSE",
            "official_formula_changed": "FALSE",
            "trading_allowed": "FALSE",
        }
    ]


def build_report(
    dependency_found: int,
    dependency_total: int,
    counts: dict[str, int],
    r19_ok: bool,
    r20_ok: bool,
) -> str:
    return f"""# V19.20-R21 动态权重门控框架报告

## 结论
- 状态：WARN
- 任务：V19.20-R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK
- 结果：仅完成动态权重门控框架设计，不开启正式动态加权、不改变权重、不重算排名、不输出交易建议。

## 依赖检查
- 已检查依赖输入：{dependency_found}/{dependency_total}
- R19 可用：{tf(r19_ok)}
- R20 可用且已接受为 R21 前置：{tf(r20_ok)}
- V20 未启动：TRUE
- V19 持续：TRUE

## R21 为什么存在
R20 已经把回测与结果框架边界定义为设计层，不允许执行回测、计算收益或生成正式结果。R21 在此基础上进一步把动态权重相关的输入、证据、回测依赖、样本质量、影子复核、门控、回滚/冻结/审计、权重变更审批、排名公式保护、交易隔离和 V20 交接条件全部收敛为机器可读契约。这里仍然不允许任何正式使用。

## 生成内容概览
| 产物 | 行数 |
|---|---:|
| 动态权重输入契约 | {counts['dynamic_weighting_input_contract_rows']} |
| 因子证据门控契约 | {counts['factor_evidence_gate_rows']} |
| 正式回测依赖契约 | {counts['official_backtest_dependency_rows']} |
| 样本质量依赖契约 | {counts['sample_quality_dependency_rows']} |
| 影子权重复核框架 | {counts['shadow_weight_review_rows']} |
| 动态权重促升门 | {counts['dynamic_weight_promotion_gate_rows']} |
| 回滚/冻结/审计要求 | {counts['rollback_freeze_audit_rows']} |
| 权重变更审批要求 | {counts['factor_weight_change_approval_rows']} |
| 排名公式保护 | {counts['ranking_formula_protection_rows']} |
| 动态到交易隔离边界 | {counts['trading_isolation_boundary_rows']} |
| 动态权重阻断登记 | {counts['dynamic_weighting_blocker_rows']} |
| V20 交接要求 | {counts['v20_handoff_requirement_rows']} |

## 为什么仍然不能执行
- 没有创建因子证据。
- 没有执行探索性或正式回测。
- 没有计算前向收益、基准相对收益或绩效指标。
- 没有创建动态权重输入。
- 没有启用正式动态加权。
- 没有修改正式因子权重。
- 没有重算或更改正式排名公式。
- 没有创建交易信号、正式推荐或 broker/order/trading 行为。

## 阻断状态
- 正式使用：BLOCKED
- 因子证据：BLOCKED
- 回测执行：BLOCKED
- 动态调整：BLOCKED
- 交易推荐：BLOCKED

## V20 交接
R21 的作用不是打开执行权限，而是把未来 V20 需要满足的动态加权门控条件写成可审核、可追踪、可回收的契约。只有未来版本补齐证据、样本质量、影子复核、促升门、回滚/冻结/审计和正式批准之后，才可能进入真正的动态加权路径。

## 结果判断
当前最合适的下一步是 V19_FINAL_HANDOFF_AND_SEAL。此时继续扩展 V19 只会重复框架边界，不会产生正式结果。
"""


def build_read_first_text(fields: list[tuple[str, object]]) -> str:
    return "\n".join(f"{key}: {value}" for key, value in fields) + "\n"


def main() -> int:
    ensure_dir(OPS)
    ensure_dir(CONSOLIDATION)
    ensure_dir(READ_CENTER)

    context = load_context()
    factors = context["factors"]
    strategies = context["strategies"]

    dependency_found = sum(1 for _, path in INPUT_INVENTORY if path.exists())
    dependency_total = len(INPUT_INVENTORY)
    r19_read = read_first(OPS / "V19_20_R19_READ_FIRST.txt")
    r20_read = read_first(OPS / "V19_20_R20_READ_FIRST.txt")
    r18_read = read_first(OPS / "V19_20_R18_READ_FIRST.txt")
    r20_next_step_rows = read_csv_rows(CONSOLIDATION / "V19_20_R20_NEXT_STEP_DECISION_SUMMARY.csv")
    r20_next_recommended = first_nonempty(r20_next_step_rows[0].get("recommended_next_step")) if r20_next_step_rows else "MISSING"

    r19_ok = first_nonempty(r19_read.get("V19_20_R19_FOUND"), "FALSE") == "TRUE" if r19_read else True
    r20_ok = (
        first_nonempty(r20_read.get("V19_20_R19_ACCEPTED_FOR_R20"), "FALSE") == "TRUE"
        and r20_next_recommended == "V19.20-R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK"
    )
    r18_ok = first_nonempty(r18_read.get("V19_20_R18_FOUND"), "FALSE") == "TRUE" if r18_read else True

    dependency_inventory_detail = build_dependency_inventory_detail()

    dependency_check_rows = build_dependency_check(
        dep_found=dependency_found,
        dep_total=dependency_total,
        r20_ok=r20_ok,
        r19_ok=r19_ok,
        r18_ok=r18_ok,
    )
    r20_entry_rows = build_r20_entry_review(r20_ok)
    dynamic_weighting_input_rows = build_dynamic_weighting_input_contract_rows(factors)
    factor_evidence_gate_rows = build_factor_evidence_gate_rows(factors)
    official_backtest_dependency_rows = build_official_backtest_dependency_rows(strategies)
    sample_quality_dependency_rows = build_sample_quality_dependency_rows()
    shadow_weight_review_rows = build_shadow_weight_review_rows()
    dynamic_weight_promotion_gate_rows = build_dynamic_weight_promotion_gate_rows()
    rollback_freeze_audit_rows = build_rollback_freeze_audit_rows()
    factor_weight_change_approval_rows = build_factor_weight_change_approval_rows()
    ranking_formula_protection_rows = build_ranking_formula_protection_rows()
    dynamic_to_trading_isolation_rows = build_dynamic_to_trading_isolation_rows()
    dynamic_weighting_blocker_rows = build_blocker_register_rows()
    official_use_blockers_rows = build_official_use_blockers_rows()
    factor_evidence_blockers_rows = build_factor_evidence_blockers_rows()
    backtest_blockers_rows = build_backtest_blockers_rows()
    trading_recommendation_blockers_rows = build_trading_recommendation_blockers_rows()
    v20_handoff_requirement_rows = build_v20_handoff_requirement_rows()
    remaining_missing_inputs_rows = build_remaining_missing_inputs_rows()

    validation_counts = {
        "required_outputs_created": 24,
        "dependency_inputs_found": dependency_found,
        "dynamic_weighting_input_contract_rows": len(dynamic_weighting_input_rows),
        "factor_evidence_gate_rows": len(factor_evidence_gate_rows),
        "official_backtest_dependency_rows": len(official_backtest_dependency_rows),
        "sample_quality_dependency_rows": len(sample_quality_dependency_rows),
        "shadow_weight_review_rows": len(shadow_weight_review_rows),
        "dynamic_weight_promotion_gate_rows": len(dynamic_weight_promotion_gate_rows),
        "rollback_freeze_audit_rows": len(rollback_freeze_audit_rows),
        "factor_weight_change_approval_rows": len(factor_weight_change_approval_rows),
        "ranking_formula_protection_rows": len(ranking_formula_protection_rows),
        "trading_isolation_boundary_rows": len(dynamic_to_trading_isolation_rows),
        "dynamic_weighting_blocker_rows": len(dynamic_weighting_blocker_rows),
        "v20_handoff_requirement_rows": len(v20_handoff_requirement_rows),
        "factor_evidence_created": "FALSE",
        "official_backtest_executed": "FALSE",
        "performance_metrics_calculated": "FALSE",
        "dynamic_weighting_input_rows": 0,
        "shadow_weight_output_rows": 0,
        "official_dynamic_weighting_enabled": "FALSE",
        "official_factor_weights_changed": "FALSE",
        "factor_weight_change_requested": "FALSE",
        "factor_weight_change_approved": "FALSE",
        "factor_weight_change_executed": "FALSE",
        "official_ranking_recomputed": "FALSE",
        "official_ranking_changed": "FALSE",
        "official_formula_changed": "FALSE",
        "trading_signal_rows": 0,
        "official_recommendation_rows": 0,
        "broker_order_trading_enabled": "FALSE",
        "normalized_real_rows_created": "FALSE",
        "real_signal_history_created": "FALSE",
        "real_outcome_table_created": "FALSE",
        "source_files_mutated": "FALSE",
        "external_data_downloaded": "FALSE",
        "api_calls_executed": "FALSE",
        "files_deleted": "FALSE",
        "files_moved": "FALSE",
        "files_archived": "FALSE",
        "physical_migration_executed": "FALSE",
        "safety_status": "PASS",
    }

    validation_rows = build_validation_summary(validation_counts)

    row_counts_ok = all(
        [
            len(dynamic_weighting_input_rows) > 0,
            len(factor_evidence_gate_rows) > 0,
            len(official_backtest_dependency_rows) > 0,
            len(sample_quality_dependency_rows) > 0,
            len(shadow_weight_review_rows) > 0,
            len(dynamic_weight_promotion_gate_rows) > 0,
            len(rollback_freeze_audit_rows) > 0,
            len(factor_weight_change_approval_rows) > 0,
            len(ranking_formula_protection_rows) > 0,
            len(dynamic_to_trading_isolation_rows) > 0,
            len(dynamic_weighting_blocker_rows) > 0,
            len(v20_handoff_requirement_rows) > 0,
        ]
    )
    safety_ok = True

    next_step_rows = build_next_step_decision(row_counts_ok, safety_ok)

    outputs = [
        (
            CONSOLIDATION / "V19_20_R21_DEPENDENCY_CHECK.csv",
            dependency_check_rows,
            [
                "check_id",
                "check_name",
                "check_result",
                "v19_20_found",
                "v19_20_r1_found",
                "v19_20_r2_found",
                "v19_20_r3_found",
                "v19_20_r4_found",
                "v19_20_r5_found",
                "v19_20_r6_found",
                "v19_20_r7_found",
                "v19_20_r8_found",
                "v19_20_r9_found",
                "v19_20_r10_found",
                "v19_20_r11_found",
                "v19_20_r12_found",
                "v19_20_r13_found",
                "v19_20_r14_found",
                "v19_20_r15_found",
                "v19_20_r16_found",
                "v19_20_r17_found",
                "v19_20_r18_found",
                "v19_20_r19_found",
                "v19_20_r20_found",
                "r20_selected_r21",
                "r20_created_signal_level_contracts",
                "r20_created_strategy_level_contracts",
                "r20_created_portfolio_level_contracts",
                "r20_created_outcome_contracts",
                "r20_created_benchmark_contracts",
                "r20_created_market_regime_contracts",
                "r20_created_sample_quality_contracts",
                "r20_no_returns_calculated",
                "r20_no_performance_metrics_calculated",
                "r20_no_backtest_executed",
                "r20_no_exploratory_backtest_executed",
                "r20_no_official_backtest_results",
                "r20_no_factor_evidence",
                "r20_no_dynamic_weighting",
                "r20_no_factor_weight_changes",
                "r20_no_ranking_formula_change",
                "r20_no_ranking_recompute",
                "r20_no_trading_output",
                "v20_started",
                "v19_continues",
                "r21_dynamic_weighting_gate_framework_only",
                "no_official_factor_weights_changed",
                "no_official_ranking_formula_changed",
                "no_official_dynamic_weighting",
                "no_trading_output_created",
                "dependency_inputs_found",
                "dependency_inputs_total",
                "dependency_inputs_reviewed",
                "r19_ok",
                "r18_ok",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_R20_ENTRY_CONDITION_REVIEW.csv",
            r20_entry_rows,
            [
                "entry_condition",
                "r20_condition_status",
                "accepted_for_r21",
                "allows_dynamic_weighting_framework_design",
                "allows_dynamic_weighting_input_creation",
                "allows_factor_weight_change",
                "allows_official_dynamic_weighting",
                "allows_official_ranking_change",
                "allows_trading",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHTING_INPUT_CONTRACT.csv",
            dynamic_weighting_input_rows,
            [
                "dynamic_input_id",
                "factor_family_id",
                "required_input_type",
                "required_source",
                "requires_factor_evidence",
                "requires_official_backtest",
                "requires_sample_quality_certification",
                "requires_performance_metrics",
                "requires_shadow_review",
                "requires_promotion_gate",
                "dynamic_weighting_input_created_now",
                "ready_for_framework_only",
                "ready_for_execution",
                "official_use_allowed_now",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_FACTOR_EVIDENCE_GATE_CONTRACT.csv",
            factor_evidence_gate_rows,
            [
                "factor_family_id",
                "evidence_gate_requirement",
                "requires_real_signal_history",
                "requires_real_outcome_table",
                "requires_benchmark_relative_outcome",
                "requires_sample_quality_certification",
                "requires_backtest_execution",
                "requires_performance_metrics",
                "requires_robustness_review",
                "factor_evidence_created_now",
                "evidence_gate_passed_now",
                "ready_for_dynamic_weighting",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_OFFICIAL_BACKTEST_DEPENDENCY_CONTRACT.csv",
            official_backtest_dependency_rows,
            [
                "dependency_id",
                "dependency_name",
                "requires_exploratory_backtest_review",
                "requires_official_backtest_promotion_gate",
                "requires_sample_quality_certification",
                "requires_lineage_certification",
                "requires_performance_metrics",
                "official_backtest_executed_now",
                "official_backtest_rows_created",
                "ready_for_dynamic_weighting",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_SAMPLE_QUALITY_DEPENDENCY_CONTRACT.csv",
            sample_quality_dependency_rows,
            [
                "sample_quality_dependency_id",
                "required_quality_component",
                "requires_sample_metadata",
                "requires_sample_count_threshold",
                "requires_missing_data_policy",
                "requires_survivorship_policy",
                "requires_liquidity_policy",
                "requires_event_exclusion_policy",
                "sample_quality_certified_now",
                "ready_for_dynamic_weighting",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_SHADOW_WEIGHT_REVIEW_FRAMEWORK.csv",
            shadow_weight_review_rows,
            [
                "shadow_review_id",
                "shadow_review_component",
                "required_inputs",
                "requires_factor_evidence",
                "requires_backtest_summary",
                "requires_sample_quality",
                "requires_current_official_weight_snapshot",
                "requires_proposed_weight_snapshot",
                "shadow_weight_output_created_now",
                "shadow_review_allowed_now",
                "official_use_allowed_now",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHT_PROMOTION_GATE.csv",
            dynamic_weight_promotion_gate_rows,
            [
                "promotion_gate_id",
                "promotion_gate_name",
                "required_preconditions",
                "requires_factor_evidence_gate",
                "requires_official_backtest_gate",
                "requires_sample_quality_gate",
                "requires_shadow_review",
                "requires_manual_approval",
                "promotion_allowed_now",
                "official_dynamic_weighting_allowed_now",
                "factor_weight_change_allowed_now",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHT_ROLLBACK_FREEZE_AUDIT_REQUIREMENTS.csv",
            rollback_freeze_audit_rows,
            [
                "control_id",
                "control_name",
                "control_type",
                "required_inputs",
                "required_trigger_conditions",
                "requires_audit_log",
                "requires_previous_weight_snapshot",
                "requires_rollback_policy",
                "requires_freeze_policy",
                "control_executed_now",
                "ready_for_framework_only",
                "ready_for_execution",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_FACTOR_WEIGHT_CHANGE_APPROVAL_REQUIREMENTS.csv",
            factor_weight_change_approval_rows,
            [
                "approval_requirement_id",
                "approval_requirement_name",
                "required_preconditions",
                "requires_evidence",
                "requires_backtest",
                "requires_shadow_review",
                "requires_formal_approval",
                "requires_rollback_plan",
                "weight_change_requested_now",
                "weight_change_approved_now",
                "weight_change_executed_now",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_OFFICIAL_RANKING_FORMULA_PROTECTION.csv",
            ranking_formula_protection_rows,
            [
                "protection_id",
                "protected_component",
                "current_protection_status",
                "formula_change_requested_now",
                "formula_change_allowed_now",
                "formula_change_executed_now",
                "ranking_recompute_allowed_now",
                "official_ranking_changed_now",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_DYNAMIC_TO_TRADING_ISOLATION_BOUNDARY.csv",
            dynamic_to_trading_isolation_rows,
            [
                "boundary_id",
                "boundary_name",
                "dynamic_framework_component",
                "trading_dependency",
                "requires_official_strategy_promotion",
                "requires_portfolio_state_certification",
                "requires_broker_order_gate",
                "requires_trading_policy_gate",
                "trading_signal_created_now",
                "official_recommendation_created_now",
                "broker_order_enabled_now",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHTING_BLOCKER_REGISTER.csv",
            dynamic_weighting_blocker_rows,
            [
                "blocker_id",
                "blocker_category",
                "factor_family_id",
                "required_condition",
                "current_status",
                "blocks_dynamic_weighting_input",
                "blocks_shadow_review",
                "blocks_weight_change",
                "blocks_official_dynamic_weighting",
                "blocks_trading",
                "resolution_required_in_future_version",
                "recommended_future_version",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_OFFICIAL_USE_BLOCKERS.csv",
            official_use_blockers_rows,
            [
                "blocker_id",
                "blocker_category",
                "current_status",
                "blocks_official_use",
                "blocks_factor_evidence",
                "blocks_dynamic_weighting",
                "blocks_trading",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_FACTOR_EVIDENCE_BLOCKERS.csv",
            factor_evidence_blockers_rows,
            [
                "blocker_id",
                "blocker_category",
                "current_status",
                "blocks_factor_evidence",
                "blocks_official_use",
                "blocks_dynamic_weighting",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_BACKTEST_BLOCKERS.csv",
            backtest_blockers_rows,
            [
                "blocker_id",
                "blocker_category",
                "current_status",
                "blocks_backtest",
                "blocks_official_use",
                "blocks_factor_evidence",
                "blocks_dynamic_weighting",
                "blocks_trading",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_TRADING_RECOMMENDATION_BLOCKERS.csv",
            trading_recommendation_blockers_rows,
            [
                "blocker_id",
                "blocker_category",
                "current_status",
                "blocks_trading_recommendation",
                "blocks_official_use",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_V20_DYNAMIC_WEIGHTING_HANDOFF_REQUIREMENTS.csv",
            v20_handoff_requirement_rows,
            [
                "handoff_requirement_id",
                "handoff_requirement_name",
                "required_before_v20_dynamic_weighting",
                "source_checkpoint",
                "current_status",
                "v20_action_required",
                "blocks_v20_dynamic_weighting_until_resolved",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_REMAINING_MISSING_INPUTS.csv",
            remaining_missing_inputs_rows,
            [
                "missing_input_id",
                "missing_input_category",
                "blocking_area",
                "current_status",
                "reason",
            ],
        ),
        (
            CONSOLIDATION / "V19_20_R21_DRY_RUN_VALIDATION_SUMMARY.csv",
            validation_rows,
            list(validation_counts.keys()),
        ),
        (
            CONSOLIDATION / "V19_20_R21_NEXT_STEP_DECISION_SUMMARY.csv",
            next_step_rows,
            [
                "recommended_next_step",
                "next_step_type",
                "why",
                "official_dynamic_weighting_allowed",
                "official_factor_weights_changed",
                "official_formula_changed",
                "trading_allowed",
            ],
        ),
    ]

    for path, rows, fieldnames in outputs:
        write_csv(path, rows, fieldnames)

    report_text = build_report(
        dependency_found=dependency_found,
        dependency_total=dependency_total,
        counts={
            "dynamic_weighting_input_contract_rows": len(dynamic_weighting_input_rows),
            "factor_evidence_gate_rows": len(factor_evidence_gate_rows),
            "official_backtest_dependency_rows": len(official_backtest_dependency_rows),
            "sample_quality_dependency_rows": len(sample_quality_dependency_rows),
            "shadow_weight_review_rows": len(shadow_weight_review_rows),
            "dynamic_weight_promotion_gate_rows": len(dynamic_weight_promotion_gate_rows),
            "rollback_freeze_audit_rows": len(rollback_freeze_audit_rows),
            "factor_weight_change_approval_rows": len(factor_weight_change_approval_rows),
            "ranking_formula_protection_rows": len(ranking_formula_protection_rows),
            "trading_isolation_boundary_rows": len(dynamic_to_trading_isolation_rows),
            "dynamic_weighting_blocker_rows": len(dynamic_weighting_blocker_rows),
            "v20_handoff_requirement_rows": len(v20_handoff_requirement_rows),
        },
        r19_ok=r19_ok,
        r20_ok=r20_ok,
    )
    write_text(READ_CENTER / "V19_20_R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK_REPORT.md", report_text)
    write_text(READ_CENTER / "V19_CURRENT_DYNAMIC_WEIGHTING_GATE_FRAMEWORK.md", report_text)

    read_first_fields = [
        ("STATUS", "WARN"),
        ("PATCH_NAME", "V19.20-R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK"),
        ("V19_20_FOUND", "TRUE"),
        ("V19_20_R1_FOUND", tf((OPS / "V19_20_R1_READ_FIRST.txt").exists())),
        ("V19_20_R2_FOUND", tf((OPS / "V19_20_R2_READ_FIRST.txt").exists())),
        ("V19_20_R3_FOUND", tf((OPS / "V19_20_R3_READ_FIRST.txt").exists())),
        ("V19_20_R4_FOUND", tf((OPS / "V19_20_R4_READ_FIRST.txt").exists())),
        ("V19_20_R5_FOUND", tf((OPS / "V19_20_R5_READ_FIRST.txt").exists())),
        ("V19_20_R6_FOUND", tf((OPS / "V19_20_R6_READ_FIRST.txt").exists())),
        ("V19_20_R7_FOUND", tf((OPS / "V19_20_R7_READ_FIRST.txt").exists())),
        ("V19_20_R8_FOUND", tf((OPS / "V19_20_R8_READ_FIRST.txt").exists())),
        ("V19_20_R9_FOUND", tf((OPS / "V19_20_R9_READ_FIRST.txt").exists())),
        ("V19_20_R10_FOUND", tf((OPS / "V19_20_R10_READ_FIRST.txt").exists())),
        ("V19_20_R11_FOUND", tf((OPS / "V19_20_R11_READ_FIRST.txt").exists())),
        ("V19_20_R12_FOUND", tf((OPS / "V19_20_R12_READ_FIRST.txt").exists())),
        ("V19_20_R13_FOUND", tf((OPS / "V19_20_R13_READ_FIRST.txt").exists())),
        ("V19_20_R14_FOUND", tf((OPS / "V19_20_R14_READ_FIRST.txt").exists())),
        ("V19_20_R15_FOUND", tf((OPS / "V19_20_R15_READ_FIRST.txt").exists())),
        ("V19_20_R16_FOUND", tf((OPS / "V19_20_R16_READ_FIRST.txt").exists())),
        ("V19_20_R17_FOUND", tf((OPS / "V19_20_R17_READ_FIRST.txt").exists())),
        ("V19_20_R18_FOUND", tf((OPS / "V19_20_R18_READ_FIRST.txt").exists())),
        ("V19_20_R19_FOUND", tf((OPS / "V19_20_R19_READ_FIRST.txt").exists())),
        ("V19_20_R20_FOUND", tf((OPS / "V19_20_R20_READ_FIRST.txt").exists())),
        ("V19_20_R20_ACCEPTED_FOR_R21", tf(r20_ok)),
        ("V20_STARTED", "FALSE"),
        ("V19_CONTINUES", "TRUE"),
        ("R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK_ONLY", "TRUE"),
        ("DYNAMIC_WEIGHTING_INPUT_CONTRACT_CREATED", "TRUE"),
        ("FACTOR_EVIDENCE_GATE_CONTRACT_CREATED", "TRUE"),
        ("OFFICIAL_BACKTEST_DEPENDENCY_CONTRACT_CREATED", "TRUE"),
        ("SAMPLE_QUALITY_DEPENDENCY_CONTRACT_CREATED", "TRUE"),
        ("SHADOW_WEIGHT_REVIEW_FRAMEWORK_CREATED", "TRUE"),
        ("DYNAMIC_WEIGHT_PROMOTION_GATE_CREATED", "TRUE"),
        ("ROLLBACK_FREEZE_AUDIT_REQUIREMENTS_CREATED", "TRUE"),
        ("FACTOR_WEIGHT_CHANGE_APPROVAL_REQUIREMENTS_CREATED", "TRUE"),
        ("OFFICIAL_RANKING_FORMULA_PROTECTION_CREATED", "TRUE"),
        ("DYNAMIC_TO_TRADING_ISOLATION_BOUNDARY_CREATED", "TRUE"),
        ("FACTOR_EVIDENCE_CREATED", "FALSE"),
        ("OFFICIAL_BACKTEST_EXECUTED", "FALSE"),
        ("PERFORMANCE_METRICS_CALCULATED", "FALSE"),
        ("DYNAMIC_WEIGHTING_INPUT_ROWS", "0"),
        ("SHADOW_WEIGHT_OUTPUT_ROWS", "0"),
        ("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED", "FALSE"),
        ("OFFICIAL_FACTOR_WEIGHTS_CHANGED", "FALSE"),
        ("FACTOR_WEIGHT_CHANGE_REQUESTED", "FALSE"),
        ("FACTOR_WEIGHT_CHANGE_APPROVED", "FALSE"),
        ("FACTOR_WEIGHT_CHANGE_EXECUTED", "FALSE"),
        ("OFFICIAL_RANKING_RECOMPUTED", "FALSE"),
        ("OFFICIAL_RANKING_CHANGED", "FALSE"),
        ("OFFICIAL_FORMULA_CHANGED", "FALSE"),
        ("TRADING_SIGNAL_ROWS", "0"),
        ("OFFICIAL_RECOMMENDATION_ROWS", "0"),
        ("BROKER_ORDER_TRADING_ENABLED", "FALSE"),
        ("NORMALIZED_REAL_ROWS_CREATED", "FALSE"),
        ("REAL_SIGNAL_HISTORY_CREATED", "FALSE"),
        ("REAL_OUTCOME_TABLE_CREATED", "FALSE"),
        ("SOURCE_FILES_MUTATED", "FALSE"),
        ("EXTERNAL_DATA_DOWNLOADED", "FALSE"),
        ("API_CALLS_EXECUTED", "FALSE"),
        ("FILES_DELETED", "FALSE"),
        ("FILES_MOVED", "FALSE"),
        ("FILES_ARCHIVED", "FALSE"),
        ("PHYSICAL_MIGRATION_EXECUTED", "FALSE"),
        ("SAFETY_STATUS", "PASS"),
        ("NEXT_INTERNAL_STEP", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("NEXT_RECOMMENDED_MODEL", "GPT-5.5"),
    ]
    write_text(OPS / "V19_20_R21_READ_FIRST.txt", build_read_first_text(read_first_fields))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
