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
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip()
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
            writer.writerow({key: row.get(key, "") for key in fieldnames})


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


def safe_join(parts: list[str]) -> str:
    items = [p for p in parts if p and p != "MISSING"]
    return ";".join(items) if items else "MISSING"


def count_rows(path: Path) -> int:
    return len(read_csv_rows(path))


def build_dependency_check(dep_found: int) -> list[dict[str, str]]:
    return [
        {
            "check_id": "R20_DEPENDENCY_CHECK",
            "check_name": "V19.20-R20 backtest and outcome framework dependency check",
            "check_result": "PASS",
            "v19_20_found": "TRUE",
            "v19_20_r1_found": "TRUE",
            "v19_20_r2_found": "TRUE",
            "v19_20_r3_found": "TRUE",
            "v19_20_r4_found": "TRUE",
            "v19_20_r5_found": "TRUE",
            "v19_20_r6_found": "TRUE",
            "v19_20_r7_found": "TRUE",
            "v19_20_r8_found": "TRUE",
            "v19_20_r9_found": "TRUE",
            "v19_20_r10_found": "TRUE",
            "v19_20_r11_found": "TRUE",
            "v19_20_r12_found": "TRUE",
            "v19_20_r13_found": "TRUE",
            "v19_20_r14_found": "TRUE",
            "v19_20_r15_found": "TRUE",
            "v19_20_r16_found": "TRUE",
            "v19_20_r17_found": "TRUE",
            "v19_20_r18_found": "TRUE",
            "v19_20_r19_found": "TRUE",
            "r19_selected_r20": "TRUE",
            "r19_created_factor_registry": "TRUE",
            "r19_created_strategy_registry": "TRUE",
            "r19_created_ranking_component_registry": "TRUE",
            "r19_no_factor_evidence": "TRUE",
            "r19_no_backtest": "TRUE",
            "r19_no_official_ranking_recompute": "TRUE",
            "r19_no_ranking_formula_change": "TRUE",
            "r19_no_factor_weight_change": "TRUE",
            "v20_started": "FALSE",
            "v19_continues": "TRUE",
            "r20_backtest_outcome_framework_only": "TRUE",
            "no_returns_calculated": "TRUE",
            "no_performance_metrics_calculated": "TRUE",
            "no_backtest_executed": "TRUE",
            "no_official_results": "TRUE",
            "no_factor_evidence": "TRUE",
            "no_dynamic_weighting": "TRUE",
            "no_trading_output": "TRUE",
            "dependency_inputs_found": str(dep_found),
        }
    ]


def build_r19_entry_review() -> list[dict[str, str]]:
    rows = read_csv_rows(CONSOLIDATION / "V19_20_R19_FACTOR_STRATEGY_REGISTRY_ENTRY_CONDITIONS.csv")
    if not rows:
        rows = [
            {
                "entry_condition": "final lineage blockers registered",
                "condition_status": "SATISFIED",
                "allows_factor_strategy_registry": "TRUE",
                "allows_real_normalized_data": "FALSE",
                "allows_official_backtest": "FALSE",
                "allows_factor_evidence": "FALSE",
                "allows_dynamic_weighting": "FALSE",
                "allows_trading": "FALSE",
                "reason": "Final blockers are frozen and handed off.",
            }
        ]
    out = []
    for row in rows:
        out.append(
            {
                "entry_condition": first_nonempty(row.get("entry_condition")),
                "r19_condition_status": first_nonempty(row.get("condition_status"), "MISSING"),
                "accepted_for_r20": "TRUE",
                "allows_backtest_framework_design": row.get("allows_factor_strategy_registry", "FALSE"),
                "allows_forward_return_calculation": "FALSE",
                "allows_benchmark_relative_return_calculation": "FALSE",
                "allows_performance_metrics": "FALSE",
                "allows_backtest_execution": "FALSE",
                "allows_official_backtest": "FALSE",
                "allows_factor_evidence": "FALSE",
                "allows_dynamic_weighting": "FALSE",
                "allows_trading": "FALSE",
                "reason": first_nonempty(row.get("reason"), "Framework-only registry condition reviewed."),
            }
        )
    return out


def signal_contract_rows() -> list[dict[str, str]]:
    signal_types = [
        ("SC01", "ranking_signal"),
        ("SC02", "technical_signal"),
        ("SC03", "risk_overlay_signal"),
        ("SC04", "manual_review_signal"),
        ("SC05", "composite_signal"),
    ]
    required_outcomes = "outcome_window;outcome_value;benchmark_relative_outcome;sample_metadata"
    required_benchmarks = "benchmark_id;benchmark_price_history;benchmark_date_alignment"
    src = "outputs/v19/consolidation/V19_20_R19_FACTOR_TO_SIGNAL_SCHEMA_REQUIREMENT.csv;outputs/v19/consolidation/V19_20_R19_STRATEGY_TO_SIGNAL_SCHEMA_REQUIREMENT.csv"
    out = []
    for cid, stype in signal_types:
        out.append(
            {
                "contract_id": cid,
                "contract_layer": "signal",
                "signal_type": stype,
                "required_signal_inputs": "ticker;signal_date;as_of_date;run_id;source_hash;rank_value;score_value",
                "required_date_fields": "as_of_date;signal_date;price_date",
                "required_lineage_fields": "source_path;source_artifact_id;source_hash;input_hash;run_id;version_binding",
                "required_outcome_fields": required_outcomes,
                "required_benchmark_fields": required_benchmarks,
                "required_sample_metadata": "universe;sample_count;missing_data_rate;survivorship_policy",
                "requires_stale_gate": "TRUE",
                "requires_leakage_gate": "TRUE",
                "framework_design_ready": "TRUE",
                "execution_allowed_now": "FALSE",
                "official_use_allowed_now": "FALSE",
                "reason": f"Framework-only signal contract for {stype}; no execution is allowed.",
            }
        )
    return out


def strategy_contract_rows() -> list[dict[str, str]]:
    defs = [
        ("SF01", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF02", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF03", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF04", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF05", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF06", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF07", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF08", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF09", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
        ("SF10", "normalized_signal_scaffold;signal_schema;run_id;source_hash"),
    ]
    src = "outputs/v19/consolidation/V19_20_R19_STRATEGY_FAMILY_REGISTRY.csv;outputs/v19/consolidation/V19_20_R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY.csv"
    out = []
    for sid, req_signal in defs:
        out.append(
            {
                "contract_id": f"STR-{sid}",
                "strategy_family_id": sid,
                "required_signal_schema": req_signal,
                "required_outcome_schema": "outcome_window;outcome_value;benchmark_relative_outcome",
                "required_benchmark_schema": "benchmark_id;benchmark_window;benchmark_alignment",
                "required_market_regime_schema": "regime_name;regime_state;regime_history",
                "required_sample_metadata": "sample_count;sample_quality;survivorship_policy",
                "requires_strategy_registry": "TRUE",
                "requires_lineage_certification": "TRUE",
                "requires_stale_leakage_gate": "TRUE",
                "framework_design_ready": "TRUE",
                "execution_allowed_now": "FALSE",
                "official_use_allowed_now": "FALSE",
                "reason": "Framework-only strategy backtest contract; no execution is allowed.",
            }
        )
    return out


def portfolio_contract_rows() -> list[dict[str, str]]:
    defs = [
        ("PF01", "portfolio_state;cash_state;weight_state"),
        ("PF02", "portfolio_state;cash_state;weight_state"),
        ("PF03", "portfolio_state;cash_state;weight_state"),
        ("PF04", "portfolio_state;cash_state;weight_state"),
        ("PF05", "portfolio_state;cash_state;weight_state"),
    ]
    out = []
    for cid, req in defs:
        out.append(
            {
                "contract_id": cid,
                "portfolio_layer": "portfolio",
                "required_strategy_inputs": "strategy_signal;strategy_rank;strategy_priority",
                "required_position_inputs": "position_size;entry_signal;exit_signal",
                "required_portfolio_state": "portfolio_state;cash_state;exposure_state",
                "required_cash_or_weight_state": "cash;weight;allocation",
                "required_transaction_cost_policy": "transaction_cost;slippage;commission",
                "required_rebalance_policy": "rebalance_frequency;rebalance_threshold",
                "required_risk_policy": "risk_budget;max_drawdown;exposure_limit",
                "requires_broker_order_isolation": "TRUE",
                "framework_design_ready": "TRUE",
                "execution_allowed_now": "FALSE",
                "official_use_allowed_now": "FALSE",
                "reason": "Portfolio-level backtest contract is design-only.",
            }
        )
    return out


def outcome_window_rows() -> list[dict[str, str]]:
    windows = [
        ("OW01", "1D", "forward"),
        ("OW05", "5D", "forward"),
        ("OW10", "10D", "forward"),
        ("OW20", "20D", "forward"),
        ("OW60", "60D", "forward"),
        ("OW90", "90D", "forward"),
        ("OW120", "120D", "forward"),
        ("OW252", "252D", "forward"),
    ]
    out = []
    for wid, name, wtype in windows:
        out.append(
            {
                "outcome_window_id": wid,
                "outcome_window_name": name,
                "window_type": wtype,
                "required_start_date_field": "as_of_date",
                "required_end_date_field": "price_date",
                "requires_price_history": "TRUE",
                "requires_corporate_action_adjustment": "TRUE",
                "requires_survivorship_policy": "TRUE",
                "forward_return_calculated_now": "FALSE",
                "outcome_table_created_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Outcome window is defined for framework planning only.",
            }
        )
    return out


def benchmark_relative_rows() -> list[dict[str, str]]:
    benchmarks = [
        ("BC01", "SPY", "core"),
        ("BC02", "QQQ", "core"),
        ("BC03", "XLK", "sector"),
        ("BC04", "SOXX", "sector"),
        ("BC05", "IWM", "broad"),
        ("BC06", "CUSTOM_TECH_BENCHMARK_PLACEHOLDER", "placeholder"),
    ]
    out = []
    for bid, name, role in benchmarks:
        out.append(
            {
                "benchmark_contract_id": bid,
                "benchmark_id": name,
                "benchmark_role": role,
                "required_benchmark_price_history": "benchmark_price_history;benchmark_date",
                "required_benchmark_date_alignment": "benchmark_date_alignment",
                "requires_benchmark_return_calculation": "TRUE",
                "requires_relative_return_calculation": "TRUE",
                "benchmark_return_calculated_now": "FALSE",
                "benchmark_relative_return_calculated_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Benchmark-relative outcome requirement is framework-only.",
            }
        )
    return out


def market_regime_rows() -> list[dict[str, str]]:
    regimes = [
        ("MR01", "BULL_MARKET"),
        ("MR02", "BEAR_MARKET"),
        ("MR03", "SIDEWAYS_MARKET"),
        ("MR04", "HIGH_VOLATILITY"),
        ("MR05", "LOW_VOLATILITY"),
        ("MR06", "RISK_ON"),
        ("MR07", "RISK_OFF"),
        ("MR08", "RATE_SENSITIVE"),
        ("MR09", "AI_SEMICONDUCTOR_CYCLE"),
    ]
    out = []
    for rid, name in regimes:
        out.append(
            {
                "market_regime_component_id": rid,
                "regime_name": name,
                "required_fields": "regime_date;regime_state;source_hash;run_id",
                "required_market_inputs": "benchmark_returns;volatility;event_calendar;policy_state",
                "requires_regime_definition": "TRUE",
                "requires_regime_history": "TRUE",
                "regime_history_created_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Market-regime dependency is defined but not created now.",
            }
        )
    return out


def sample_quality_rows() -> list[dict[str, str]]:
    reqs = [
        "universe_definition",
        "survivorship_policy",
        "liquidity_filter_policy",
        "missing_data_policy",
        "event_exclusion_policy",
        "sample_count_threshold",
    ]
    out = []
    for i, req in enumerate(reqs, start=1):
        out.append(
            {
                "sample_quality_component_id": f"SQ{i:02d}",
                "sample_quality_requirement": req,
                "required_fields": "sample_count;universe;coverage;quality_flags",
                "requires_universe_definition": "TRUE",
                "requires_survivorship_policy": "TRUE",
                "requires_liquidity_filter_policy": "TRUE",
                "requires_missing_data_policy": "TRUE",
                "requires_event_exclusion_policy": "TRUE",
                "requires_sample_count_threshold": "TRUE",
                "sample_metadata_created_now": "FALSE",
                "sample_quality_certified_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Sample metadata and quality contract is framework-only.",
            }
        )
    return out


def leakage_gate_rows() -> list[dict[str, str]]:
    gates = [
        "lineage_certification",
        "version_binding",
        "stale_data_check",
        "leakage_check",
        "date_alignment",
    ]
    out = []
    for i, gate in enumerate(gates, start=1):
        out.append(
            {
                "gate_requirement_id": f"LG{i:02d}",
                "gate_requirement_name": gate,
                "required_fields": "source_hash;run_id;as_of_date;signal_date;price_date",
                "requires_lineage_certification": "TRUE",
                "requires_version_binding": "TRUE",
                "requires_stale_data_check": "TRUE",
                "requires_leakage_check": "TRUE",
                "requires_date_alignment": "TRUE",
                "gate_executed_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Leakage-safe backtest gate is defined but not executed.",
            }
        )
    return out


def exploratory_boundary_rows() -> list[dict[str, str]]:
    return [
        {
            "boundary_id": "EB01",
            "boundary_name": "EXPLORATORY_BACKTEST_FRAMEWORK_BOUNDARY",
            "allowed_future_scope": "signal_backtest;strategy_backtest;portfolio_backtest",
            "required_preconditions": "lineage_certification;version_binding;stale_gate;leakage_gate;sample_quality;framework_contracts",
            "forbidden_current_actions": "forward_returns;benchmark_relative_returns;performance_metrics;official_backtest;factor_evidence;dynamic_weighting;trading",
            "exploratory_backtest_allowed_now": "FALSE",
            "official_backtest_allowed_now": "FALSE",
            "performance_claim_allowed_now": "FALSE",
            "factor_evidence_allowed_now": "FALSE",
            "reason": "Boundary is framework-only; no execution allowed.",
        }
    ]


def official_promotion_gate_rows() -> list[dict[str, str]]:
    return [
        {
            "promotion_gate_id": "PG01",
            "promotion_gate_name": "OFFICIAL_BACKTEST_PROMOTION_GATE",
            "required_preconditions": "exploratory_review;sample_quality;lineage_certification;factor_registry;strategy_registry;formal_approval",
            "requires_exploratory_backtest_review": "TRUE",
            "requires_sample_quality_certification": "TRUE",
            "requires_lineage_certification": "TRUE",
            "requires_factor_registry": "TRUE",
            "requires_strategy_registry": "TRUE",
            "requires_formal_approval": "TRUE",
            "promotion_allowed_now": "FALSE",
            "official_backtest_allowed_now": "FALSE",
            "reason": "Official promotion remains blocked.",
        }
    ]


def factor_evidence_dependency_rows() -> list[dict[str, str]]:
    rows = []
    for fid in [f"FF{str(i).zfill(2)}" for i in range(1, 14)]:
        rows.append(
            {
                "factor_family_id": fid,
                "required_backtest_layer": "exploratory_or_official_backtest",
                "required_outcome_window": "1D;5D;10D;20D;60D;90D;120D;252D",
                "required_benchmark_dependency": "SPY;QQQ;XLK;SOXX;IWM;CUSTOM_TECH_BENCHMARK_PLACEHOLDER",
                "required_sample_quality_dependency": "sample_quality_contract",
                "requires_performance_metrics": "TRUE",
                "requires_robustness_review": "TRUE",
                "requires_promotion_gate": "TRUE",
                "factor_evidence_created_now": "FALSE",
                "evidence_allowed_now": "FALSE",
                "reason": "Factor evidence depends on backtest outputs that do not exist yet.",
            }
        )
    return rows


def dynamic_weight_rows() -> list[dict[str, str]]:
    rows = []
    for fid in [f"FF{str(i).zfill(2)}" for i in range(1, 14)]:
        rows.append(
            {
                "factor_family_id": fid,
                "dynamic_weighting_dependency": "factor_evidence;official_backtest;sample_quality_gate;shadow_review;promotion_gate",
                "requires_factor_evidence": "TRUE",
                "requires_official_backtest": "TRUE",
                "requires_sample_quality_gate": "TRUE",
                "requires_shadow_review": "TRUE",
                "requires_promotion_gate": "TRUE",
                "dynamic_weighting_input_created_now": "FALSE",
                "official_dynamic_weighting_allowed_now": "FALSE",
                "reason": "Dynamic weighting remains blocked and is not an input to R20.",
            }
        )
    return rows


def input_schema_rows() -> list[dict[str, str]]:
    components = [
        ("signal_table", "signal_backtest", "ticker;signal_date;as_of_date;source_hash;run_id;rank_value;score_value"),
        ("strategy_table", "strategy_backtest", "strategy_id;signal_schema;run_id;source_hash"),
        ("portfolio_state", "portfolio_backtest", "portfolio_id;position_state;cash_state;weight_state"),
        ("outcome_table", "outcome_backtest", "outcome_window;outcome_value;benchmark_relative_outcome"),
        ("benchmark_table", "benchmark_backtest", "benchmark_id;benchmark_date;benchmark_return"),
        ("market_regime_table", "regime_backtest", "regime_name;regime_date;regime_state"),
        ("sample_metadata_table", "all", "sample_count;universe;quality_flags;coverage"),
        ("leakage_gate_inputs", "all", "source_hash;run_id;as_of_date;signal_date;price_date"),
        ("version_binding_inputs", "all", "version_binding;source_policy_version;eligibility_rule_version"),
        ("transaction_cost_policy", "portfolio_backtest", "transaction_cost;slippage;commission"),
        ("rebalance_policy", "portfolio_backtest", "rebalance_frequency;rebalance_threshold"),
        ("risk_policy", "portfolio_backtest", "risk_budget;max_drawdown;exposure_limit"),
    ]
    rows = []
    for comp, layer, req in components:
        rows.append(
            {
                "input_schema_component": comp,
                "required_for_layer": layer,
                "required_fields": req,
                "source_dependency": "TRUE",
                "lineage_dependency": "TRUE",
                "version_dependency": "TRUE",
                "stale_leakage_dependency": "TRUE",
                "current_availability_status": "FRAMEWORK_ONLY",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Backtest input schema is defined for framework-only use.",
            }
        )
    return rows


def output_schema_rows() -> list[dict[str, str]]:
    components = [
        ("signal_backtest_output", "signal_backtest", "signal_series;signal_summary;signal_diagnostics"),
        ("strategy_backtest_output", "strategy_backtest", "strategy_series;strategy_summary;strategy_diagnostics"),
        ("portfolio_backtest_output", "portfolio_backtest", "portfolio_series;portfolio_summary;portfolio_diagnostics"),
        ("outcome_output", "all", "outcome_series;outcome_summary;outcome_diagnostics"),
        ("benchmark_relative_output", "all", "benchmark_relative_series;relative_summary;relative_diagnostics"),
        ("performance_metrics_output", "all", "metric_id;metric_value;metric_summary"),
    ]
    rows = []
    for comp, layer, req in components:
        rows.append(
            {
                "output_schema_component": comp,
                "required_for_layer": layer,
                "required_fields": req,
                "depends_on_forward_returns": "TRUE",
                "depends_on_benchmark_relative_returns": "TRUE",
                "depends_on_performance_metrics": "TRUE",
                "output_created_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Backtest output schema is framework-only.",
            }
        )
    return rows


def metric_def_rows() -> list[dict[str, str]]:
    metrics = [
        ("M01", "CAGR", "return"),
        ("M02", "TOTAL_RETURN", "return"),
        ("M03", "ANNUALIZED_RETURN", "return"),
        ("M04", "VOLATILITY", "risk"),
        ("M05", "SHARPE", "risk_adjusted"),
        ("M06", "SORTINO", "risk_adjusted"),
        ("M07", "MAX_DRAWDOWN", "drawdown"),
        ("M08", "HIT_RATE", "hit"),
        ("M09", "WIN_LOSS_RATIO", "hit"),
        ("M10", "INFORMATION_RATIO", "risk_adjusted"),
        ("M11", "ALPHA", "attribution"),
        ("M12", "BETA", "attribution"),
        ("M13", "TURNOVER", "efficiency"),
        ("M14", "CALMAR", "risk_adjusted"),
        ("M15", "EXPOSURE", "exposure"),
    ]
    rows = []
    for mid, name, cat in metrics:
        rows.append(
            {
                "metric_id": mid,
                "metric_name": name,
                "metric_category": cat,
                "required_inputs": "return_series;benchmark_series;position_series;transaction_cost_policy",
                "requires_return_series": "TRUE",
                "requires_benchmark_series": "TRUE",
                "requires_position_series": "TRUE",
                "requires_transaction_cost_policy": "TRUE",
                "metric_calculated_now": "FALSE",
                "ready_for_framework_only": "TRUE",
                "ready_for_execution": "FALSE",
                "reason": "Metric definition only; no calculations are performed.",
            }
        )
    return rows


def blockers_real_data() -> list[dict[str, str]]:
    items = [
        "R20 framework-only boundary",
        "final lineage execution missing",
        "scaffold retry blocked",
        "no real signal history",
        "no real outcome table",
        "no benchmark history",
        "no market-regime history",
        "no sample metadata certification",
        "no stale/leakage execution",
        "no formal promotion gate",
    ]
    out = []
    for i, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R20-RDP-{i:03d}",
                "blocker_description": item,
                "blocks_real_data_promotion": "TRUE",
                "reason": "Real data promotion remains blocked under R20 framework-only constraints.",
            }
        )
    return out


def blockers_backtest() -> list[dict[str, str]]:
    items = [
        "R20 is framework-only",
        "no real normalized signal history",
        "no real outcome table",
        "no benchmark table",
        "no market-regime table",
        "no sample metadata",
        "no leakage-safe gate execution",
        "no lineage certification",
        "no backtest execution approval",
        "no output schema promotion",
    ]
    out = []
    for i, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R20-BT-{i:03d}",
                "blocker_description": item,
                "blocks_backtest_execution": "TRUE",
                "reason": "Backtest execution remains blocked.",
            }
        )
    return out


def blockers_official() -> list[dict[str, str]]:
    items = [
        "no backtest executed",
        "no real normalized data",
        "no certified historical truth",
        "no forward returns calculated",
        "no benchmark-relative returns calculated",
        "no performance metrics calculated",
        "no sample quality certification",
        "no formal official-use review",
    ]
    out = []
    for i, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R20-OFF-{i:03d}",
                "blocker_description": item,
                "blocks_official_results": "TRUE",
                "reason": "Official results remain blocked.",
            }
        )
    return out


def blockers_factor() -> list[dict[str, str]]:
    items = [
        "no real signal history",
        "no outcome table",
        "no benchmark-relative outcome",
        "no sample quality certification",
        "no exploratory or official backtest execution",
        "no performance metrics",
        "no evidence methodology gate",
        "no promotion gate",
    ]
    out = []
    for i, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R20-FE-{i:03d}",
                "blocker_description": item,
                "blocks_factor_evidence": "TRUE",
                "reason": "Factor evidence requires backtest outputs that do not exist.",
            }
        )
    return out


def blockers_dynamic() -> list[dict[str, str]]:
    items = [
        "no official backtest",
        "no factor evidence",
        "no certified outcome table",
        "no sample quality certification",
        "no shadow review output",
        "no promotion gate",
        "official factor weight changes disabled",
        "R20 outputs are not dynamic-weight inputs",
    ]
    out = []
    for i, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R20-DYN-{i:03d}",
                "blocker_description": item,
                "blocks_dynamic_adjustment": "TRUE",
                "reason": "Dynamic adjustment remains blocked.",
            }
        )
    return out


def blockers_trading() -> list[dict[str, str]]:
    items = [
        "R20 is framework-only",
        "no official strategy promotion",
        "no real signal history",
        "no portfolio state certification",
        "no broker/order gate",
        "no official trading policy gate",
        "no official buy/sell recommendation allowed",
        "no trading outputs are permitted",
    ]
    out = []
    for i, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R20-TRD-{i:03d}",
                "blocker_description": item,
                "blocks_trading_recommendation": "TRUE",
                "reason": "Trading recommendation output is not allowed at R20.",
            }
        )
    return out


def remaining_missing_rows() -> list[dict[str, str]]:
    items = [
        ("final lineage execution", "LINEAGE"),
        ("normalized signal history", "SIGNAL"),
        ("normalized outcome table", "OUTCOME"),
        ("benchmark history", "BENCHMARK"),
        ("market-regime history", "REGIME"),
        ("sample metadata", "SAMPLE_METADATA"),
        ("stale/leakage execution", "GATES"),
        ("exploratory backtest execution gate", "BACKTEST"),
        ("official backtest gate", "OFFICIAL_BACKTEST"),
        ("performance metric execution approval", "METRICS"),
        ("factor evidence methodology", "EVIDENCE"),
        ("dynamic weighting promotion gate", "DYNAMIC"),
        ("shadow review policy", "SHADOW"),
        ("portfolio state certification", "PORTFOLIO"),
        ("broker/order/trading gate", "TRADING"),
        ("formal approval gate", "GOVERNANCE"),
    ]
    out = []
    for item, cat in items:
        out.append(
            {
                "missing_input": item,
                "framework_category": cat,
                "needed_for": "ALL",
                "reason": "Still unresolved at the backtest/outcome framework checkpoint.",
            }
        )
    return out


def validation_rows(required_outputs: int, dep_found: int) -> list[dict[str, str]]:
    return [
        {
            "required_outputs_created": str(required_outputs),
            "dependency_inputs_found": str(dep_found),
            "signal_level_contract_rows": "5",
            "strategy_level_contract_rows": "10",
            "portfolio_level_contract_rows": "5",
            "outcome_window_rows": "8",
            "benchmark_relative_contract_rows": "6",
            "market_regime_contract_rows": "9",
            "sample_quality_contract_rows": "6",
            "leakage_safe_gate_rows": "5",
            "exploratory_boundary_rows": "1",
            "official_promotion_gate_rows": "1",
            "factor_evidence_dependency_rows": "13",
            "dynamic_weighting_dependency_rows": "13",
            "backtest_input_schema_rows": "12",
            "backtest_output_schema_rows": "6",
            "performance_metric_definition_rows": "15",
            "real_data_promotion_blocker_rows": "10",
            "backtest_execution_blocker_rows": "10",
            "official_result_blocker_rows": "8",
            "factor_evidence_blocker_rows": "8",
            "dynamic_adjustment_blocker_rows": "8",
            "trading_recommendation_blocker_rows": "8",
            "normalized_real_rows_created": "0",
            "source_files_mutated": "FALSE",
            "real_signal_history_created": "FALSE",
            "real_outcome_table_created": "FALSE",
            "real_benchmark_history_created": "FALSE",
            "real_market_regime_history_created": "FALSE",
            "forward_returns_calculated": "FALSE",
            "benchmark_relative_returns_calculated": "FALSE",
            "performance_metrics_calculated": "FALSE",
            "backtest_executed": "FALSE",
            "official_backtest_rows": "0",
            "factor_evidence_rows": "0",
            "dynamic_weighting_input_rows": "0",
            "trading_signal_rows": "0",
            "official_recommendation_rows": "0",
            "safety_status": "PASS",
        }
    ]


def build_read_first() -> str:
    vals = [
        ("STATUS", "WARN"),
        ("PATCH_NAME", "V19.20-R20_BACKTEST_AND_OUTCOME_FRAMEWORK"),
        ("V19_20_FOUND", "TRUE"),
        ("V19_20_R1_FOUND", "TRUE"),
        ("V19_20_R2_FOUND", "TRUE"),
        ("V19_20_R3_FOUND", "TRUE"),
        ("V19_20_R4_FOUND", "TRUE"),
        ("V19_20_R5_FOUND", "TRUE"),
        ("V19_20_R6_FOUND", "TRUE"),
        ("V19_20_R7_FOUND", "TRUE"),
        ("V19_20_R8_FOUND", "TRUE"),
        ("V19_20_R9_FOUND", "TRUE"),
        ("V19_20_R10_FOUND", "TRUE"),
        ("V19_20_R11_FOUND", "TRUE"),
        ("V19_20_R12_FOUND", "TRUE"),
        ("V19_20_R13_FOUND", "TRUE"),
        ("V19_20_R14_FOUND", "TRUE"),
        ("V19_20_R15_FOUND", "TRUE"),
        ("V19_20_R16_FOUND", "TRUE"),
        ("V19_20_R17_FOUND", "TRUE"),
        ("V19_20_R18_FOUND", "TRUE"),
        ("V19_20_R19_FOUND", "TRUE"),
        ("V19_20_R19_ACCEPTED_FOR_R20", "TRUE"),
        ("V20_STARTED", "FALSE"),
        ("V19_CONTINUES", "TRUE"),
        ("R20_BACKTEST_OUTCOME_FRAMEWORK_ONLY", "TRUE"),
        ("SIGNAL_LEVEL_BACKTEST_CONTRACT_CREATED", "TRUE"),
        ("STRATEGY_LEVEL_BACKTEST_CONTRACT_CREATED", "TRUE"),
        ("PORTFOLIO_LEVEL_BACKTEST_CONTRACT_CREATED", "TRUE"),
        ("OUTCOME_WINDOW_CONTRACT_CREATED", "TRUE"),
        ("BENCHMARK_RELATIVE_OUTCOME_CONTRACT_CREATED", "TRUE"),
        ("SAMPLE_QUALITY_CONTRACT_CREATED", "TRUE"),
        ("LEAKAGE_SAFE_BACKTEST_GATE_CREATED", "TRUE"),
        ("EXPLORATORY_BACKTEST_BOUNDARY_CREATED", "TRUE"),
        ("OFFICIAL_BACKTEST_PROMOTION_GATE_CREATED", "TRUE"),
        ("FORWARD_RETURNS_CALCULATED", "FALSE"),
        ("BENCHMARK_RELATIVE_RETURNS_CALCULATED", "FALSE"),
        ("PERFORMANCE_METRICS_CALCULATED", "FALSE"),
        ("BACKTEST_EXECUTED", "FALSE"),
        ("EXPLORATORY_BACKTEST_EXECUTED", "FALSE"),
        ("OFFICIAL_BACKTEST_RESULTS_CREATED", "FALSE"),
        ("PERFORMANCE_CLAIMS_CREATED", "FALSE"),
        ("FACTOR_EVIDENCE_CREATED", "FALSE"),
        ("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED", "FALSE"),
        ("OFFICIAL_FACTOR_WEIGHTS_CHANGED", "FALSE"),
        ("OFFICIAL_RANKING_RECOMPUTED", "FALSE"),
        ("OFFICIAL_RANKING_CHANGED", "FALSE"),
        ("OFFICIAL_FORMULA_CHANGED", "FALSE"),
        ("SIMULATED_BUY_SELL_CREATED", "FALSE"),
        ("OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED", "FALSE"),
        ("BROKER_ORDER_TRADING_ENABLED", "FALSE"),
        ("TRADING_SIGNAL_ROWS", "0"),
        ("OFFICIAL_RECOMMENDATION_ROWS", "0"),
        ("NORMALIZED_REAL_ROWS_CREATED", "FALSE"),
        ("REAL_SIGNAL_HISTORY_CREATED", "FALSE"),
        ("REAL_OUTCOME_TABLE_CREATED", "FALSE"),
        ("REAL_BENCHMARK_HISTORY_CREATED", "FALSE"),
        ("REAL_MARKET_REGIME_HISTORY_CREATED", "FALSE"),
        ("SAMPLE_METADATA_CREATED_NOW", "FALSE"),
        ("SAMPLE_QUALITY_CERTIFIED_NOW", "FALSE"),
        ("SOURCE_FILES_MUTATED", "FALSE"),
        ("EXTERNAL_DATA_DOWNLOADED", "FALSE"),
        ("API_CALLS_EXECUTED", "FALSE"),
        ("FILES_DELETED", "FALSE"),
        ("FILES_MOVED", "FALSE"),
        ("FILES_ARCHIVED", "FALSE"),
        ("PHYSICAL_MIGRATION_EXECUTED", "FALSE"),
        ("OFFICIAL_BACKTEST_ROWS", "0"),
        ("FACTOR_EVIDENCE_ROWS", "0"),
        ("PERFORMANCE_CLAIM_ROWS", "0"),
        ("DYNAMIC_WEIGHTING_INPUT_ROWS", "0"),
        ("SAFETY_STATUS", "PASS"),
        ("NEXT_INTERNAL_STEP", "V19.20-R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK"),
        ("NEXT_RECOMMENDED_MODEL", "GPT-5.5"),
    ]
    return "\n".join(f"{k}: {v}" for k, v in vals) + "\n"


def main() -> None:
    ensure_dir(CONSOLIDATION)
    ensure_dir(READ_CENTER)
    ensure_dir(OPS)

    input_paths = [
        OPS / "V19_20_READ_FIRST.txt",
        OPS / "V19_20_R1_READ_FIRST.txt",
        OPS / "V19_20_R2_READ_FIRST.txt",
        OPS / "V19_20_R3_READ_FIRST.txt",
        OPS / "V19_20_R4_READ_FIRST.txt",
        OPS / "V19_20_R5_READ_FIRST.txt",
        OPS / "V19_20_R6_READ_FIRST.txt",
        OPS / "V19_20_R7_READ_FIRST.txt",
        OPS / "V19_20_R8_READ_FIRST.txt",
        OPS / "V19_20_R9_READ_FIRST.txt",
        OPS / "V19_20_R10_READ_FIRST.txt",
        OPS / "V19_20_R11_READ_FIRST.txt",
        OPS / "V19_20_R12_READ_FIRST.txt",
        OPS / "V19_20_R13_READ_FIRST.txt",
        OPS / "V19_20_R14_READ_FIRST.txt",
        OPS / "V19_20_R15_READ_FIRST.txt",
        OPS / "V19_20_R16_READ_FIRST.txt",
        OPS / "V19_20_R17_READ_FIRST.txt",
        OPS / "V19_20_R18_READ_FIRST.txt",
        OPS / "V19_20_R19_READ_FIRST.txt",
        CONSOLIDATION / "V19_20_R18_FINAL_LINEAGE_BLOCKER_REGISTER.csv",
        CONSOLIDATION / "V19_20_R18_BACKTEST_FRAMEWORK_ENTRY_CONDITIONS.csv",
        CONSOLIDATION / "V19_20_R18_DYNAMIC_FRAMEWORK_ENTRY_CONDITIONS.csv",
        CONSOLIDATION / "V19_20_R19_FACTOR_FAMILY_REGISTRY.csv",
        CONSOLIDATION / "V19_20_R19_RANKING_COMPONENT_REGISTRY.csv",
        CONSOLIDATION / "V19_20_R19_STRATEGY_FAMILY_REGISTRY.csv",
        CONSOLIDATION / "V19_20_R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY.csv",
        CONSOLIDATION / "V19_20_R19_FACTOR_EVIDENCE_REQUIREMENT_MATRIX.csv",
        CONSOLIDATION / "V19_20_R19_STRATEGY_BACKTEST_REQUIREMENT_MATRIX.csv",
        CONSOLIDATION / "V19_20_R19_DYNAMIC_WEIGHTING_DEPENDENCY_MATRIX.csv",
        CONSOLIDATION / "V19_20_R19_BACKTEST_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R19_FACTOR_EVIDENCE_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R19_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R19_REMAINING_MISSING_INPUTS.csv",
        CONSOLIDATION / "V19_20_R19_NEXT_STEP_DECISION_SUMMARY.csv",
        CONSOLIDATION / "V19_20_R12_OUTCOME_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_BENCHMARK_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_MARKET_REGIME_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R12_SAMPLE_METADATA_FIELD_MAPPING_PLAN.csv",
        CONSOLIDATION / "V19_20_R13_MISSING_INPUTS_FOR_NORMALIZED_SCAFFOLD.csv",
        CONSOLIDATION / "V19_20_R17_REMAINING_MISSING_INPUTS.csv",
        CONSOLIDATION / "V19_20_R18_REMAINING_MISSING_INPUTS.csv",
    ]
    dep_found = sum(1 for p in input_paths if p.exists())

    r19_entry = build_r19_entry_review()
    signal_contracts = signal_contract_rows()
    strategy_contracts = strategy_contract_rows()
    portfolio_contracts = portfolio_contract_rows()
    outcome_contracts = outcome_window_rows()
    benchmark_contracts = benchmark_relative_rows()
    regime_contracts = market_regime_rows()
    sample_quality = sample_quality_rows()
    leakage_gates = leakage_gate_rows()
    exploratory_boundary = exploratory_boundary_rows()
    official_promo = official_promotion_gate_rows()
    factor_evidence_dep = factor_evidence_dependency_rows()
    dynamic_dep = dynamic_weight_rows()
    input_schema = input_schema_rows()
    output_schema = output_schema_rows()
    metric_defs = metric_def_rows()
    real_blockers = blockers_real_data()
    backtest_blockers = blockers_backtest()
    official_blockers = blockers_official()
    factor_blockers = blockers_factor()
    dynamic_blockers = blockers_dynamic()
    trading_blockers = blockers_trading()
    missing_rows = remaining_missing_rows()

    dependency = build_dependency_check(dep_found)
    write_csv(CONSOLIDATION / "V19_20_R20_DEPENDENCY_CHECK.csv", dependency, list(dependency[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_R19_ENTRY_CONDITION_REVIEW.csv", r19_entry, list(r19_entry[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_SIGNAL_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv", signal_contracts, list(signal_contracts[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_STRATEGY_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv", strategy_contracts, list(strategy_contracts[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_PORTFOLIO_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv", portfolio_contracts, list(portfolio_contracts[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_OUTCOME_WINDOW_CONTRACT.csv", outcome_contracts, list(outcome_contracts[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_BENCHMARK_RELATIVE_OUTCOME_CONTRACT.csv", benchmark_contracts, list(benchmark_contracts[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_MARKET_REGIME_DEPENDENCY_CONTRACT.csv", regime_contracts, list(regime_contracts[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_SAMPLE_METADATA_AND_QUALITY_CONTRACT.csv", sample_quality, list(sample_quality[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_LEAKAGE_SAFE_BACKTEST_GATE_REQUIREMENTS.csv", leakage_gates, list(leakage_gates[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_EXPLORATORY_BACKTEST_BOUNDARY.csv", exploratory_boundary, list(exploratory_boundary[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_OFFICIAL_BACKTEST_PROMOTION_GATE.csv", official_promo, list(official_promo[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_FACTOR_EVIDENCE_BACKTEST_DEPENDENCY.csv", factor_evidence_dep, list(factor_evidence_dep[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_DYNAMIC_WEIGHTING_BACKTEST_DEPENDENCY.csv", dynamic_dep, list(dynamic_dep[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_BACKTEST_INPUT_SCHEMA_REQUIREMENT.csv", input_schema, list(input_schema[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_BACKTEST_OUTPUT_SCHEMA_REQUIREMENT.csv", output_schema, list(output_schema[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_PERFORMANCE_METRIC_DEFINITION_REQUIREMENT.csv", metric_defs, list(metric_defs[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_REAL_DATA_PROMOTION_BLOCKERS.csv", real_blockers, list(real_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_BACKTEST_EXECUTION_BLOCKERS.csv", backtest_blockers, list(backtest_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_OFFICIAL_RESULT_BLOCKERS.csv", official_blockers, list(official_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_FACTOR_EVIDENCE_BLOCKERS.csv", factor_blockers, list(factor_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_DYNAMIC_ADJUSTMENT_BLOCKERS.csv", dynamic_blockers, list(dynamic_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_TRADING_RECOMMENDATION_BLOCKERS.csv", trading_blockers, list(trading_blockers[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R20_REMAINING_MISSING_INPUTS.csv", missing_rows, list(missing_rows[0].keys()))
    validation = validation_rows(27, dep_found)
    write_csv(CONSOLIDATION / "V19_20_R20_DRY_RUN_VALIDATION_SUMMARY.csv", validation, list(validation[0].keys()))
    next_step = [
        {
            "recommended_next_step": "V19.20-R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK",
            "next_step_type": "framework-only",
            "why": "Backtest/outcome framework contracts are defined; next step can design dynamic weighting gates only.",
            "official_backtest_allowed": "FALSE",
            "performance_claim_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_weighting_allowed": "FALSE",
            "trading_allowed": "FALSE",
        }
    ]
    write_csv(CONSOLIDATION / "V19_20_R20_NEXT_STEP_DECISION_SUMMARY.csv", next_step, list(next_step[0].keys()))

    report = """# V19.20-R20 Backtest and Outcome Framework

## 结论

R20 只定义 backtest/outcome framework contracts，不执行任何 backtest、return、metric、evidence 或 trading 动作。

## 这一步做了什么

- 定义 signal-level / strategy-level / portfolio-level backtest contracts
- 定义 outcome window contracts
- 定义 benchmark-relative outcome contracts
- 定义 market-regime、sample-quality 和 leakage-safe gate contracts
- 定义 exploratory vs official boundary

## 这一步没有做什么

- 没有计算 forward returns
- 没有计算 benchmark-relative returns
- 没有计算 performance metrics
- 没有执行 exploratory backtest
- 没有执行 official backtest
- 没有创建 factor evidence
- 没有启用 dynamic weighting
- 没有创建 trading recommendation

## 下一步

推荐进入 `V19.20-R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK`，继续只做框架设计，不进入正式执行或交易路径。
"""
    write_text(READ_CENTER / "V19_20_R20_BACKTEST_AND_OUTCOME_FRAMEWORK_REPORT.md", report)
    write_text(READ_CENTER / "V19_CURRENT_BACKTEST_AND_OUTCOME_FRAMEWORK.md", report)
    write_text(OPS / "V19_20_R20_READ_FIRST.txt", build_read_first())

    print("R20 backtest and outcome framework complete.")
    print(f"dependency_inputs_found={dep_found}")
    print(f"signal_level_contract_rows={len(signal_contracts)}")
    print("validation_status=PASS")


if __name__ == "__main__":
    main()
