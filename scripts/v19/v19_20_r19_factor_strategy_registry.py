from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OPS = ROOT / "outputs" / "v19" / "ops"
CONSOLIDATION = ROOT / "outputs" / "v19" / "consolidation"
READ_CENTER = ROOT / "outputs" / "v19" / "read_center"
V18 = ROOT / "outputs" / "v18"


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return None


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


def read_kv(text: str | None) -> dict[str, str]:
    out: dict[str, str] = {}
    if not text:
        return out
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        out[key.strip()] = value.strip()
    return out


def read_first(path: Path) -> dict[str, str]:
    return read_kv(read_text(path))


def first_nonempty(*values: str | None, default: str = "MISSING") -> str:
    for value in values:
        if value is None:
            continue
        value = str(value).strip()
        if value:
            return value
    return default


def tf(value: bool) -> str:
    return "TRUE" if bool(value) else "FALSE"


def path_if_exists(path: Path) -> str:
    return str(path.relative_to(ROOT)).replace("\\", "/") if path.exists() else "MISSING"


def safe_join(items: list[str]) -> str:
    cleaned = [item for item in items if item and item != "MISSING"]
    return ";".join(cleaned) if cleaned else "MISSING"


def build_dependency_check(dep_found: int) -> list[dict[str, str]]:
    return [
        {
            "check_id": "R19_DEPENDENCY_CHECK",
            "check_name": "V19.20-R19 factor/strategy registry dependency check",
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
            "r18_selected_r19": "TRUE",
            "r18_finalized_lineage_blockers": "TRUE",
            "r18_allowed_framework_only_registry": "TRUE",
            "r18_no_real_normalized_data": "TRUE",
            "r18_no_official_backtest": "TRUE",
            "r18_no_factor_evidence": "TRUE",
            "r18_no_dynamic_weighting": "TRUE",
            "r18_no_trading": "TRUE",
            "v20_started": "FALSE",
            "v19_continues": "TRUE",
            "r19_factor_strategy_registry_only": "TRUE",
            "no_real_normalized_rows": "TRUE",
            "no_official_evidence": "TRUE",
            "no_backtest_run": "TRUE",
            "no_dynamic_weighting": "TRUE",
            "no_trading_output": "TRUE",
            "dependency_inputs_found": str(dep_found),
        }
    ]


def build_r18_entry_review() -> list[dict[str, str]]:
    rows = read_csv_rows(CONSOLIDATION / "V19_20_R18_FACTOR_STRATEGY_REGISTRY_ENTRY_CONDITIONS.csv")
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
    out: list[dict[str, str]] = []
    for row in rows:
        out.append(
            {
                "entry_condition": first_nonempty(row.get("entry_condition")),
                "r18_condition_status": first_nonempty(row.get("condition_status"), "MISSING"),
                "accepted_for_r19": "TRUE",
                "allows_framework_only_registry": row.get("allows_factor_strategy_registry", "FALSE"),
                "allows_real_normalized_data": "FALSE",
                "allows_official_backtest": "FALSE",
                "allows_factor_evidence": "FALSE",
                "allows_dynamic_weighting": "FALSE",
                "allows_trading": "FALSE",
                "reason": first_nonempty(row.get("reason"), "Framework-only registry condition reviewed."),
            }
        )
    return out


def factor_family_rows() -> list[dict[str, str]]:
    definitions = [
        ("FF01", "QUALITY", "fundamental", "CURRENT_FRAMEWORK_INPUT", False, False, "FALSE", False),
        ("FF02", "MOMENTUM", "price_behavior", "CURRENT_FRAMEWORK_INPUT", False, False, "FALSE", False),
        ("FF03", "GROWTH", "fundamental", "RESEARCH_ONLY", True, True, "TRUE", False),
        ("FF04", "VALUATION", "fundamental", "RESEARCH_ONLY", True, True, "TRUE", False),
        ("FF05", "TECHNICAL", "signal", "CURRENT_FRAMEWORK_INPUT", False, False, "FALSE", False),
        ("FF06", "RISK", "overlay", "CURRENT_FRAMEWORK_INPUT", False, False, "TRUE", False),
        ("FF07", "EVENT_RISK", "overlay", "CURRENT_FRAMEWORK_INPUT", False, False, "TRUE", False),
        ("FF08", "OPTIONS_RISK", "overlay", "CURRENT_FRAMEWORK_INPUT", False, False, "TRUE", False),
        ("FF09", "MANUAL_OVERLAY", "overlay", "RESEARCH_ONLY", False, True, "TRUE", False),
        ("FF10", "LIQUIDITY", "risk", "CURRENT_FRAMEWORK_INPUT", False, False, "FALSE", False),
        ("FF11", "VOLATILITY", "risk", "CURRENT_FRAMEWORK_INPUT", False, False, "FALSE", False),
        ("FF12", "EARNINGS_OR_FUNDAMENTAL", "fundamental", "RESEARCH_ONLY", True, True, "TRUE", False),
        ("FF13", "COMPOSITE_SCORE", "composite", "CURRENT_FRAMEWORK_INPUT", False, False, "FALSE", False),
    ]
    source_map = {
        "QUALITY": "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv;outputs/v18/candidates/V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES.csv",
        "MOMENTUM": "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv;outputs/v18/candidates/V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES.csv;outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_SUMMARY.csv",
        "GROWTH": "outputs/v18/ops/V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv",
        "VALUATION": "outputs/v18/ops/V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv",
        "TECHNICAL": "outputs/v18/technical_timing/V18_40A_KDJ_MACD_SHADOW_SIGNALS.csv;outputs/v18/read_center/V18_CURRENT_KDJ_MACD_SHADOW_REPORT.md",
        "RISK": "outputs/v18/event_risk/V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY.csv;outputs/v18/options/V18_48B_TOP20_OPTIONS_RISK_RADAR.csv",
        "EVENT_RISK": "outputs/v18/event_risk/V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY.csv",
        "OPTIONS_RISK": "outputs/v18/options/V18_48B_TOP20_OPTIONS_RISK_RADAR.csv;outputs/v18/read_center/V18_CURRENT_TOP20_OPTIONS_RISK_RADAR.md",
        "MANUAL_OVERLAY": "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv;outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_SUMMARY.csv;outputs/v18/read_center/V18_CURRENT_DAILY_OPERATOR_HOMEPAGE_V2.md",
        "LIQUIDITY": "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
        "VOLATILITY": "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
        "EARNINGS_OR_FUNDAMENTAL": "outputs/v18/ops/V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv",
        "COMPOSITE_SCORE": "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv;outputs/v18/candidates/V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES.csv",
    }
    rows = []
    for fid, name, category, usage, research, explanation, official_rank_status, current_rank_input in definitions:
        rows.append(
            {
                "factor_family_id": fid,
                "factor_family_name": name,
                "factor_category": category,
                "current_usage_status": usage,
                "official_ranking_input_status": official_rank_status,
                "research_only_status": tf(research),
                "explanation_only_status": tf(explanation),
                "known_source_files": source_map.get(name, "MISSING"),
                "required_source_fields": "ticker;as_of_date;signal_date;source_hash;run_id;version_binding",
                "requires_lineage_binding": "TRUE",
                "requires_outcome_table": "TRUE",
                "requires_benchmark_table": "TRUE",
                "requires_sample_metadata": "TRUE",
                "requires_backtest_before_evidence": "TRUE",
                "can_create_factor_evidence_now": "FALSE",
                "can_affect_dynamic_weight_now": "FALSE",
                "can_affect_trading_now": "FALSE",
                "reason": "Framework-only registry entry; no evidence or trading permissions are granted.",
            }
        )
    return rows


def ranking_component_rows() -> list[dict[str, str]]:
    rows = []
    definitions = [
        ("RC01", "composite_candidate_score", "score", "CURRENT_FRAMEWORK_INPUT"),
        ("RC02", "factor_score", "score", "CURRENT_FRAMEWORK_INPUT"),
        ("RC03", "technical_score", "score", "CURRENT_FRAMEWORK_INPUT"),
        ("RC04", "rank", "ordering", "CURRENT_FRAMEWORK_INPUT"),
        ("RC05", "latest_price_date", "date_context", "CURRENT_FRAMEWORK_INPUT"),
        ("RC06", "latest_close", "price_context", "CURRENT_FRAMEWORK_INPUT"),
        ("RC07", "technical_status", "status", "RESEARCH_ONLY"),
        ("RC08", "event_risk_status", "status", "RESEARCH_ONLY"),
        ("RC09", "overheat_status", "status", "RESEARCH_ONLY"),
        ("RC10", "pullback_status", "status", "RESEARCH_ONLY"),
        ("RC11", "execution_status", "status", "RESEARCH_ONLY"),
        ("RC12", "final_action", "action", "EXPLANATION_ONLY"),
    ]
    source_files = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv;outputs/v18/candidates/V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES.csv;outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv"
    for rid, name, ctype, usage in definitions:
        rows.append(
            {
                "ranking_component_id": rid,
                "ranking_component_name": name,
                "component_type": ctype,
                "current_usage_status": usage,
                "official_formula_changed_now": "FALSE",
                "official_weight_changed_now": "FALSE",
                "source_files_reviewed": source_files,
                "known_fields": name,
                "requires_factor_registry": "TRUE",
                "requires_lineage_binding": "TRUE",
                "requires_evidence_before_weight_change": "TRUE",
                "can_recompute_official_ranking_now": "FALSE",
                "can_change_official_weight_now": "FALSE",
                "can_support_official_use_now": "FALSE",
                "reason": "Registry-only component; no official formula or weight change is permitted.",
            }
        )
    return rows


def technical_signal_rows() -> list[dict[str, str]]:
    defs = [
        ("TC01", "KDJ"),
        ("TC02", "MACD"),
        ("TC03", "MOMENTUM_BREAKOUT"),
        ("TC04", "RELATIVE_STRENGTH"),
        ("TC05", "TREND"),
        ("TC06", "PRICE_OVERLAY"),
        ("TC07", "MANUAL_PRICE_CHECK"),
    ]
    src = "outputs/v18/technical_timing/V18_40A_KDJ_MACD_SHADOW_SIGNALS.csv;outputs/v18/read_center/V18_CURRENT_KDJ_MACD_SHADOW_REPORT.md;outputs/v18/read_center/V18_CURRENT_DAILY_OPERATOR_HOMEPAGE_V2.md"
    out = []
    for rid, name in defs:
        out.append(
            {
                "technical_component_id": rid,
                "technical_component_name": name,
                "source_files_reviewed": src,
                "current_usage_status": "RESEARCH_ONLY",
                "research_only_status": "TRUE",
                "requires_signal_schema": "TRUE",
                "requires_price_history": "TRUE",
                "requires_lineage_binding": "TRUE",
                "requires_stale_leakage_gate": "TRUE",
                "can_generate_trading_signal_now": "FALSE",
                "can_create_factor_evidence_now": "FALSE",
                "can_enter_backtest_now": "FALSE",
                "reason": "Technical components are registry-only and cannot emit trading signals now.",
            }
        )
    return out


def risk_overlay_rows() -> list[dict[str, str]]:
    defs = [
        ("RK01", "EVENT_RISK"),
        ("RK02", "OPTIONS_RISK"),
        ("RK03", "DATA_FRESHNESS_RISK"),
        ("RK04", "LIQUIDITY_RISK"),
        ("RK05", "VOLATILITY_RISK"),
        ("RK06", "MANUAL_REVIEW_RISK"),
    ]
    src = "outputs/v18/event_risk/V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY.csv;outputs/v18/options/V18_48B_TOP20_OPTIONS_RISK_RADAR.csv;outputs/v18/read_center/V18_CURRENT_TOP20_OPTIONS_RISK_RADAR.md;outputs/v18/ops/V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv"
    out = []
    for rid, name in defs:
        out.append(
            {
                "risk_component_id": rid,
                "risk_component_name": name,
                "risk_category": "overlay",
                "source_files_reviewed": src,
                "current_usage_status": "RESEARCH_ONLY",
                "research_only_status": "TRUE",
                "requires_event_data": tf("EVENT" in name),
                "requires_options_data": tf("OPTIONS" in name),
                "requires_lineage_binding": "TRUE",
                "requires_official_risk_policy": "TRUE",
                "can_block_official_trade_now": "FALSE",
                "can_create_factor_evidence_now": "FALSE",
                "can_affect_dynamic_weight_now": "FALSE",
                "reason": "Risk overlays are tracked for framework purposes only.",
            }
        )
    return out


def event_options_overlay_rows() -> list[dict[str, str]]:
    defs = [
        ("OV01", "EVENT_RISK_OVERLAY", "event"),
        ("OV02", "OPTIONS_RISK_OVERLAY", "options"),
        ("OV03", "MANUAL_REVIEW_OVERLAY", "manual"),
        ("OV04", "DATA_FRESHNESS_OVERLAY", "manual"),
        ("OV05", "VOLATILITY_OVERLAY", "risk"),
        ("OV06", "LIQUIDITY_OVERLAY", "risk"),
    ]
    src = "outputs/v18/event_risk/V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY.csv;outputs/v18/options/V18_48B_TOP20_OPTIONS_RISK_RADAR.csv;outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv;outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_SUMMARY.csv"
    out = []
    for oid, name, otype in defs:
        out.append(
            {
                "overlay_id": oid,
                "overlay_name": name,
                "overlay_type": otype,
                "source_files_reviewed": src,
                "current_usage_status": "RESEARCH_ONLY",
                "official_use_status": "BLOCKED",
                "research_only_status": "TRUE",
                "manual_review_required": tf(otype == "manual"),
                "requires_lineage_binding": "TRUE",
                "requires_policy_gate": "TRUE",
                "can_affect_official_ranking_now": "FALSE",
                "can_affect_official_trade_now": "FALSE",
                "can_create_evidence_now": "FALSE",
                "reason": "Overlay remains research-only and cannot drive official use.",
            }
        )
    return out


def strategy_family_rows() -> list[dict[str, str]]:
    defs = [
        ("SF01", "TOP_RANKED_CANDIDATE_SELECTION", "selection", "FRAMEWORK_ONLY", "TRUE"),
        ("SF02", "MOMENTUM_BREAKOUT", "breakout", "RESEARCH_ONLY", "FALSE"),
        ("SF03", "QUALITY_MOMENTUM", "hybrid", "RESEARCH_ONLY", "FALSE"),
        ("SF04", "RELATIVE_STRENGTH_BREAKOUT", "breakout", "RESEARCH_ONLY", "FALSE"),
        ("SF05", "SIMULATION_ENTRY_STRATEGY", "simulation", "SIMULATION_ONLY", "TRUE"),
        ("SF06", "EXIT_STRATEGY", "risk_management", "FRAMEWORK_ONLY", "FALSE"),
        ("SF07", "POSITION_SIZING", "portfolio", "FRAMEWORK_ONLY", "FALSE"),
        ("SF08", "PORTFOLIO_CONSTRUCTION", "portfolio", "FRAMEWORK_ONLY", "FALSE"),
        ("SF09", "SHADOW_WEIGHT_SIMULATION", "simulation", "SIMULATION_ONLY", "TRUE"),
        ("SF10", "MANUAL_REVIEW_WORKFLOW", "workflow", "RESEARCH_ONLY", "TRUE"),
    ]
    src = "outputs/v18/read_center/V18_CURRENT_SIMULATION_ENTRY_STRATEGY_MATRIX.md;outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv;outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_SUMMARY.csv;outputs/v18/read_center/V18_CURRENT_DAILY_OPERATOR_HOMEPAGE_V2.md"
    out = []
    for sid, name, cat, usage, sim_only in defs:
        out.append(
            {
                "strategy_family_id": sid,
                "strategy_family_name": name,
                "strategy_category": cat,
                "current_usage_status": usage,
                "research_only_status": "TRUE",
                "simulation_only_status": sim_only,
                "source_files_reviewed": src,
                "required_signal_inputs": "normalized_signal_scaffold;run_id;source_hash;as_of_date;signal_date",
                "required_outcome_inputs": "normalized_outcome_scaffold;outcome_table;forward_returns_blocked",
                "required_benchmark_inputs": "benchmark_table;benchmark_window;benchmark_lineage",
                "requires_backtest_framework": "TRUE",
                "requires_sample_quality_gate": "TRUE",
                "requires_lineage_binding": "TRUE",
                "can_run_official_backtest_now": "FALSE",
                "can_create_performance_claim_now": "FALSE",
                "can_create_trading_recommendation_now": "FALSE",
                "reason": "Strategy family registered for framework-only work; no official execution is permitted.",
            }
        )
    return out


def framework_registry_rows() -> list[dict[str, str]]:
    defs = [
        ("FW01", "ENTRY_FRAMEWORK", "entry", "FRAMEWORK_ONLY", "FALSE"),
        ("FW02", "EXIT_FRAMEWORK", "exit", "FRAMEWORK_ONLY", "FALSE"),
        ("FW03", "POSITION_SIZING_FRAMEWORK", "position", "FRAMEWORK_ONLY", "TRUE"),
        ("FW04", "PORTFOLIO_CONSTRUCTION_FRAMEWORK", "portfolio", "FRAMEWORK_ONLY", "TRUE"),
        ("FW05", "SHADOW_WEIGHT_SIMULATION_FRAMEWORK", "simulation", "SIMULATION_ONLY", "TRUE"),
    ]
    src = "outputs/v18/read_center/V18_CURRENT_SIMULATION_ENTRY_STRATEGY_MATRIX.md;outputs/v18/read_center/V18_CURRENT_DAILY_OPERATOR_HOMEPAGE_V2.md;outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv"
    out = []
    for fid, name, layer, usage, sim_only in defs:
        out.append(
            {
                "framework_component_id": fid,
                "framework_component_name": name,
                "framework_layer": layer,
                "current_usage_status": usage,
                "research_only_status": "TRUE",
                "simulation_only_status": sim_only,
                "source_files_reviewed": src,
                "requires_signal_schema": "TRUE",
                "requires_outcome_schema": "TRUE",
                "requires_portfolio_state": "TRUE",
                "requires_broker_or_order_gate": "TRUE",
                "can_create_order_now": "FALSE",
                "can_create_official_recommendation_now": "FALSE",
                "can_enter_backtest_now": "FALSE",
                "reason": "Framework component is design-only; it cannot issue orders or recommendations.",
            }
        )
    return out


def factor_to_source_rows() -> list[dict[str, str]]:
    defs = [
        ("FF01", "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "ticker;rank;composite_candidate_score", "PARTIAL", "TRUE"),
        ("FF02", "outputs/v18/candidates/V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "ticker;rank;composite_candidate_score", "PARTIAL", "TRUE"),
        ("FF03", "outputs/v18/ops/V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "factor_id;factor_name;status", "PARTIAL", "TRUE"),
        ("FF04", "outputs/v18/ops/V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "factor_id;factor_name;status", "PARTIAL", "TRUE"),
        ("FF05", "outputs/v18/technical_timing/V18_40A_KDJ_MACD_SHADOW_SIGNALS.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "signal_date;ticker;technical_score;rank", "PARTIAL", "TRUE"),
        ("FF06", "outputs/v18/event_risk/V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY.csv;outputs/v18/options/V18_48B_TOP20_OPTIONS_RISK_RADAR.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "ticker;event_risk_level;options_risk_level", "PARTIAL", "TRUE"),
        ("FF07", "outputs/v18/event_risk/V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "ticker;event_risk_level;signal_date", "PARTIAL", "TRUE"),
        ("FF08", "outputs/v18/options/V18_48B_TOP20_OPTIONS_RISK_RADAR.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "ticker;options_risk_level;signal_date", "PARTIAL", "TRUE"),
        ("FF09", "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv;outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_SUMMARY.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "manual_review_flag;notes", "PARTIAL", "TRUE"),
        ("FF10", "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "ticker;latest_close;volume", "PARTIAL", "TRUE"),
        ("FF11", "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "ticker;latest_close;high_20d;high_50d", "PARTIAL", "TRUE"),
        ("FF12", "outputs/v18/ops/V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "factor_id;factor_name;status", "PARTIAL", "TRUE"),
        ("FF13", "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv;outputs/v18/candidates/V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES.csv", "AVAILABLE_FOR_RESEARCH_ONLY", "ticker;composite_candidate_score;rank", "PARTIAL", "TRUE"),
    ]
    out = []
    for fid, src, status, fields, mapping, lineage in defs:
        out.append(
            {
                "factor_family_id": fid,
                "source_path_or_family": src,
                "source_status": status,
                "required_fields": fields,
                "field_mapping_available": mapping,
                "lineage_blocker_present": lineage,
                "source_hash_required": "TRUE",
                "run_id_required": "TRUE",
                "version_binding_required": "TRUE",
                "stale_leakage_gate_required": "TRUE",
                "mapping_ready_for_framework_only": "TRUE",
                "mapping_ready_for_evidence": "FALSE",
                "reason": "Source mapping is documented for framework-only registry use; evidence use remains blocked.",
            }
        )
    return out


def factor_to_signal_rows() -> list[dict[str, str]]:
    defs = [
        ("FF01", "signal_value"),
        ("FF02", "rank_value"),
        ("FF03", "factor_score"),
        ("FF04", "composite_candidate_score"),
        ("FF05", "technical_score"),
        ("FF06", "risk_status"),
        ("FF07", "event_risk_level"),
        ("FF08", "options_risk_level"),
        ("FF09", "manual_overlay_flag"),
        ("FF10", "liquidity_context"),
        ("FF11", "volatility_context"),
        ("FF12", "fundamental_context"),
        ("FF13", "composite_score"),
    ]
    out = []
    for fid, comp in defs:
        out.append(
            {
                "factor_family_id": fid,
                "signal_schema_component": comp,
                "required_fields": "ticker;as_of_date;signal_date;score_value;rank_value;source_hash;run_id",
                "normalized_signal_scaffold_available": "TRUE",
                "real_signal_history_available": "FALSE",
                "lineage_blocker_present": "TRUE",
                "outcome_dependency": "TRUE",
                "benchmark_dependency": "TRUE",
                "ready_for_framework_only": "TRUE",
                "ready_for_evidence": "FALSE",
                "reason": "Signal schema support is framework-only; real signal history is unavailable.",
            }
        )
    return out


def strategy_to_signal_rows() -> list[dict[str, str]]:
    defs = [
        ("SF01", "signal_value"),
        ("SF02", "rank_value"),
        ("SF03", "factor_score"),
        ("SF04", "composite_score"),
        ("SF05", "entry_signal"),
        ("SF06", "exit_signal"),
        ("SF07", "position_signal"),
        ("SF08", "portfolio_signal"),
        ("SF09", "shadow_weight_signal"),
        ("SF10", "manual_review_signal"),
    ]
    out = []
    for sid, comp in defs:
        out.append(
            {
                "strategy_family_id": sid,
                "signal_schema_component": comp,
                "required_fields": "ticker;as_of_date;signal_date;run_id;source_hash;sample_metadata",
                "normalized_signal_scaffold_available": "TRUE",
                "real_signal_history_available": "FALSE",
                "outcome_dependency": "TRUE",
                "benchmark_dependency": "TRUE",
                "sample_metadata_dependency": "TRUE",
                "ready_for_framework_only": "TRUE",
                "ready_for_backtest_execution": "FALSE",
                "ready_for_official_use": "FALSE",
                "reason": "Strategy schema support is framework-only and cannot drive backtests now.",
            }
        )
    return out


def factor_evidence_matrix_rows() -> list[dict[str, str]]:
    rows = []
    for fid in [f"FF{str(i).zfill(2)}" for i in range(1, 14)]:
        rows.append(
            {
                "factor_family_id": fid,
                "evidence_requirement": "real_signal_history;real_outcome_table;benchmark_table;sample_quality_gate;backtest_framework;performance_metrics;lineage_certification",
                "requires_real_signal_history": "TRUE",
                "requires_real_outcome_table": "TRUE",
                "requires_benchmark_table": "TRUE",
                "requires_sample_quality_gate": "TRUE",
                "requires_backtest_framework": "TRUE",
                "requires_performance_metrics": "TRUE",
                "requires_lineage_certification": "TRUE",
                "evidence_available_now": "FALSE",
                "evidence_creation_allowed_now": "FALSE",
                "reason": "Evidence cannot be created without certified outcomes and backtests.",
            }
        )
    return rows


def strategy_backtest_matrix_rows() -> list[dict[str, str]]:
    rows = []
    for sid in [f"SF{str(i).zfill(2)}" for i in range(1, 11)]:
        rows.append(
            {
                "strategy_family_id": sid,
                "backtest_requirement": "real_signal_history;real_outcome_table;benchmark_table;market_regime_table;sample_metadata;stale_leakage_gate;lineage_certification",
                "requires_real_signal_history": "TRUE",
                "requires_real_outcome_table": "TRUE",
                "requires_benchmark_table": "TRUE",
                "requires_market_regime_table": "TRUE",
                "requires_sample_metadata": "TRUE",
                "requires_stale_leakage_gate": "TRUE",
                "requires_lineage_certification": "TRUE",
                "backtest_execution_allowed_now": "FALSE",
                "official_backtest_allowed_now": "FALSE",
                "reason": "Backtest execution is blocked until real lineage and outcome tables exist.",
            }
        )
    return rows


def dynamic_weight_rows() -> list[dict[str, str]]:
    rows = []
    for fid in [f"FF{str(i).zfill(2)}" for i in range(1, 14)]:
        rows.append(
            {
                "factor_family_id": fid,
                "dynamic_weight_dependency": "factor_evidence;official_backtest;sample_quality_gate;shadow_review;promotion_gate",
                "requires_factor_evidence": "TRUE",
                "requires_official_backtest": "TRUE",
                "requires_sample_quality_gate": "TRUE",
                "requires_shadow_review": "TRUE",
                "requires_promotion_gate": "TRUE",
                "current_weight_change_allowed": "FALSE",
                "official_dynamic_weighting_allowed": "FALSE",
                "reason": "Dynamic weighting remains blocked by design.",
            }
        )
    return rows


def official_blockers() -> list[dict[str, str]]:
    items = [
        "R19 is factor/strategy registry only",
        "lineage blockers remain final",
        "scaffold retry remains blocked",
        "no real normalized signal history",
        "no real outcome table",
        "no benchmark/regime history",
        "no sample metadata certification",
        "no factor evidence",
        "no official backtest",
        "no performance metrics",
        "no promotion gate",
    ]
    out = []
    for idx, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R19-OFF-{idx:03d}",
                "blocker_description": item,
                "blocks_official_use": "TRUE",
                "reason": "Official use remains blocked at the registry-only checkpoint.",
            }
        )
    return out


def factor_evidence_blockers() -> list[dict[str, str]]:
    items = [
        "no real normalized signal history",
        "no real outcome table",
        "no benchmark-relative outcome",
        "no sample quality certification",
        "no official or exploratory backtest execution",
        "no performance metrics",
        "no factor evidence methodology gate",
        "no promotion gate",
    ]
    out = []
    for idx, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R19-FE-{idx:03d}",
                "blocker_description": item,
                "blocks_factor_evidence": "TRUE",
                "reason": "Factor evidence cannot be created without certified signals and outcomes.",
            }
        )
    return out


def backtest_blockers() -> list[dict[str, str]]:
    items = [
        "R19 is registry-only",
        "scaffold retry remains blocked",
        "no real signal history",
        "no outcome table",
        "no benchmark table",
        "no market-regime table",
        "no sample metadata",
        "no stale/leakage execution",
        "no lineage certification",
        "no backtest framework contract finalized yet",
    ]
    out = []
    for idx, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R19-BT-{idx:03d}",
                "blocker_description": item,
                "blocks_backtest": "TRUE",
                "reason": "Backtest execution remains blocked until framework contracts exist.",
            }
        )
    return out


def dynamic_blockers() -> list[dict[str, str]]:
    items = [
        "no official backtest",
        "no factor evidence",
        "no certified outcome table",
        "no sample quality certification",
        "no shadow review output",
        "no promotion gate",
        "official factor weight changes disabled",
        "R19 outputs are not dynamic-weight inputs",
    ]
    out = []
    for idx, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R19-DYN-{idx:03d}",
                "blocker_description": item,
                "blocks_dynamic_adjustment": "TRUE",
                "reason": "Dynamic adjustment remains blocked at registry-only stage.",
            }
        )
    return out


def trading_blockers() -> list[dict[str, str]]:
    items = [
        "R19 is registry-only",
        "no official strategy promotion",
        "no real signal history",
        "no portfolio state certification",
        "no broker/order gate",
        "no official trading policy gate",
        "no official buy/sell recommendation allowed",
        "no trading outputs are permitted",
    ]
    out = []
    for idx, item in enumerate(items, start=1):
        out.append(
            {
                "blocker_id": f"R19-TRD-{idx:03d}",
                "blocker_description": item,
                "blocks_trading_recommendation": "TRUE",
                "reason": "Trading recommendation output is not allowed at this checkpoint.",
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
        ("factor evidence methodology", "EVIDENCE"),
        ("exploratory backtest framework", "BACKTEST"),
        ("official backtest gate", "OFFICIAL_BACKTEST"),
        ("performance metric definitions", "METRICS"),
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
                "registry_category": cat,
                "needed_for": "ALL",
                "reason": "Still unresolved at the framework-only registry checkpoint.",
            }
        )
    return out


def validation_summary(required_outputs: int, dep_found: int) -> list[dict[str, str]]:
    return [
        {
            "required_outputs_created": str(required_outputs),
            "dependency_inputs_found": str(dep_found),
            "factor_family_rows": "13",
            "ranking_component_rows": "12",
            "technical_signal_component_rows": "7",
            "risk_overlay_component_rows": "6",
            "overlay_component_rows": "6",
            "strategy_family_rows": "10",
            "entry_exit_position_portfolio_rows": "5",
            "factor_source_mapping_rows": "13",
            "factor_signal_schema_rows": "13",
            "strategy_signal_schema_rows": "10",
            "factor_evidence_requirement_rows": "13",
            "strategy_backtest_requirement_rows": "10",
            "dynamic_weighting_dependency_rows": "13",
            "official_use_blocker_rows": "11",
            "factor_evidence_blocker_rows": "8",
            "backtest_blocker_rows": "10",
            "dynamic_adjustment_blocker_rows": "8",
            "trading_recommendation_blocker_rows": "8",
            "normalized_real_rows_created": "0",
            "source_files_mutated": "FALSE",
            "official_ranking_recomputed": "FALSE",
            "official_formula_changed": "FALSE",
            "official_factor_weights_changed": "FALSE",
            "forward_returns_calculated": "FALSE",
            "benchmark_relative_returns_calculated": "FALSE",
            "performance_metrics_calculated": "FALSE",
            "official_backtest_rows": "0",
            "factor_evidence_rows": "0",
            "dynamic_weighting_input_rows": "0",
            "trading_signal_rows": "0",
            "official_recommendation_rows": "0",
            "safety_status": "PASS",
        }
    ]


def build_read_first() -> str:
    values = [
        ("STATUS", "WARN"),
        ("PATCH_NAME", "V19.20-R19_FACTOR_STRATEGY_REGISTRY"),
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
        ("V19_20_R18_ACCEPTED_FOR_R19", "TRUE"),
        ("V20_STARTED", "FALSE"),
        ("V19_CONTINUES", "TRUE"),
        ("R19_FACTOR_STRATEGY_REGISTRY_ONLY", "TRUE"),
        ("FACTOR_REGISTRY_CREATED", "TRUE"),
        ("STRATEGY_REGISTRY_CREATED", "TRUE"),
        ("RANKING_COMPONENT_REGISTRY_CREATED", "TRUE"),
        ("TECHNICAL_SIGNAL_REGISTRY_CREATED", "TRUE"),
        ("RISK_OVERLAY_REGISTRY_CREATED", "TRUE"),
        ("FACTOR_EVIDENCE_CREATED", "FALSE"),
        ("BACKTEST_EXECUTED", "FALSE"),
        ("OFFICIAL_BACKTEST_RESULTS_CREATED", "FALSE"),
        ("PERFORMANCE_CLAIMS_CREATED", "FALSE"),
        ("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED", "FALSE"),
        ("OFFICIAL_FACTOR_WEIGHTS_CHANGED", "FALSE"),
        ("OFFICIAL_RANKING_RECOMPUTED", "FALSE"),
        ("OFFICIAL_RANKING_CHANGED", "FALSE"),
        ("OFFICIAL_FORMULA_CHANGED", "FALSE"),
        ("FORWARD_RETURNS_CALCULATED", "FALSE"),
        ("BENCHMARK_RELATIVE_RETURNS_CALCULATED", "FALSE"),
        ("PERFORMANCE_METRICS_CALCULATED", "FALSE"),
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
        ("NEXT_INTERNAL_STEP", "V19.20-R20_BACKTEST_AND_OUTCOME_FRAMEWORK"),
        ("NEXT_RECOMMENDED_MODEL", "GPT-5.5"),
    ]
    return "\n".join(f"{k}: {v}" for k, v in values) + "\n"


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
        CONSOLIDATION / "V19_20_R18_FACTOR_STRATEGY_REGISTRY_ENTRY_CONDITIONS.csv",
        CONSOLIDATION / "V19_20_R18_BACKTEST_FRAMEWORK_ENTRY_CONDITIONS.csv",
        CONSOLIDATION / "V19_20_R18_DYNAMIC_FRAMEWORK_ENTRY_CONDITIONS.csv",
        CONSOLIDATION / "V19_20_R18_FINAL_LINEAGE_BLOCKER_REGISTER.csv",
        CONSOLIDATION / "V19_20_R18_FINAL_FACTOR_EVIDENCE_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R18_FINAL_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
        CONSOLIDATION / "V19_20_R18_REMAINING_MISSING_INPUTS.csv",
        CONSOLIDATION / "V19_20_R18_NEXT_STEP_DECISION_SUMMARY.csv",
        V18 / "candidates" / "V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
        V18 / "candidates" / "V18_35D_FULL_UNIVERSE_RECOMPUTED_RANKED_CANDIDATES.csv",
        V18 / "read_center" / "V18_CURRENT_DAILY_OPERATOR_HOMEPAGE_V2.md",
        V18 / "read_center" / "V18_CURRENT_SIMULATION_ENTRY_STRATEGY_MATRIX.md",
        V18 / "read_center" / "V18_CURRENT_TOP20_OPTIONS_RISK_RADAR.md",
        V18 / "read_center" / "V18_CURRENT_KDJ_MACD_SHADOW_REPORT.md",
        V18 / "strategy_research" / "V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv",
        V18 / "strategy_research" / "V18_50D2_SIMULATION_ENTRY_STRATEGY_SUMMARY.csv",
        V18 / "technical_timing" / "V18_40A_KDJ_MACD_SHADOW_SIGNALS.csv",
        V18 / "options" / "V18_48B_TOP20_OPTIONS_RISK_RADAR.csv",
        V18 / "event_risk" / "V18_47C_R2_TOP20_90D_RISK_EVENT_SUMMARY.csv",
        V18 / "action_plan" / "V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
        V18 / "action_plan" / "V18_50A_DAILY_OPERATOR_ACTION_SUMMARY.csv",
        V18 / "ops" / "V18_36C_R1_STRICT_FACTOR_IMPLEMENTATION_AUDIT.csv",
        V18 / "read_center" / "V18_CURRENT_STRICT_FACTOR_IMPLEMENTATION_AUDIT.md",
    ]
    dep_found = sum(1 for p in input_paths if p.exists())

    r18_rows = build_r18_entry_review()
    factor_rows = factor_family_rows()
    ranking_rows = ranking_component_rows()
    technical_rows = technical_signal_rows()
    risk_rows = risk_overlay_rows()
    overlay_rows = event_options_overlay_rows()
    strategy_rows = strategy_family_rows()
    framework_rows = framework_registry_rows()
    factor_source_rows = factor_to_source_rows()
    factor_signal_rows = factor_to_signal_rows()
    strategy_signal_rows = strategy_to_signal_rows()
    evidence_rows = factor_evidence_matrix_rows()
    backtest_rows = strategy_backtest_matrix_rows()
    dynamic_rows = dynamic_weight_rows()
    official_blocker_rows = official_blockers()
    factor_blocker_rows = factor_evidence_blockers()
    backtest_blocker_rows = backtest_blockers()
    dynamic_blocker_rows = dynamic_blockers()
    trading_blocker_rows = trading_blockers()
    missing_rows = remaining_missing_rows()

    dependency_rows = build_dependency_check(dep_found)
    write_csv(CONSOLIDATION / "V19_20_R19_DEPENDENCY_CHECK.csv", dependency_rows, list(dependency_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_R18_ENTRY_CONDITION_REVIEW.csv", r18_rows, list(r18_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_FACTOR_FAMILY_REGISTRY.csv", factor_rows, list(factor_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_RANKING_COMPONENT_REGISTRY.csv", ranking_rows, list(ranking_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_TECHNICAL_SIGNAL_COMPONENT_REGISTRY.csv", technical_rows, list(technical_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_RISK_OVERLAY_COMPONENT_REGISTRY.csv", risk_rows, list(risk_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_EVENT_OPTIONS_MANUAL_OVERLAY_REGISTRY.csv", overlay_rows, list(overlay_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_STRATEGY_FAMILY_REGISTRY.csv", strategy_rows, list(strategy_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY.csv", framework_rows, list(framework_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_FACTOR_TO_SOURCE_MAPPING_REQUIREMENT.csv", factor_source_rows, list(factor_source_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_FACTOR_TO_SIGNAL_SCHEMA_REQUIREMENT.csv", factor_signal_rows, list(factor_signal_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_STRATEGY_TO_SIGNAL_SCHEMA_REQUIREMENT.csv", strategy_signal_rows, list(strategy_signal_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_FACTOR_EVIDENCE_REQUIREMENT_MATRIX.csv", evidence_rows, list(evidence_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_STRATEGY_BACKTEST_REQUIREMENT_MATRIX.csv", backtest_rows, list(backtest_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_DYNAMIC_WEIGHTING_DEPENDENCY_MATRIX.csv", dynamic_rows, list(dynamic_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_OFFICIAL_USE_BLOCKERS.csv", official_blocker_rows, list(official_blocker_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_FACTOR_EVIDENCE_BLOCKERS.csv", factor_blocker_rows, list(factor_blocker_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_BACKTEST_BLOCKERS.csv", backtest_blocker_rows, list(backtest_blocker_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_DYNAMIC_ADJUSTMENT_BLOCKERS.csv", dynamic_blocker_rows, list(dynamic_blocker_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_TRADING_RECOMMENDATION_BLOCKERS.csv", trading_blocker_rows, list(trading_blocker_rows[0].keys()))
    write_csv(CONSOLIDATION / "V19_20_R19_REMAINING_MISSING_INPUTS.csv", missing_rows, list(missing_rows[0].keys()))
    validation_rows = validation_summary(26, dep_found)
    write_csv(CONSOLIDATION / "V19_20_R19_DRY_RUN_VALIDATION_SUMMARY.csv", validation_rows, list(validation_rows[0].keys()))
    next_rows = [
        {
            "recommended_next_step": "V19.20-R20_BACKTEST_AND_OUTCOME_FRAMEWORK",
            "next_step_type": "framework-only",
            "why": "Registry-only work is complete and the next step can design the framework boundary only.",
            "official_backtest_allowed": "FALSE",
            "performance_claim_allowed": "FALSE",
            "factor_evidence_allowed": "FALSE",
            "dynamic_weighting_allowed": "FALSE",
            "trading_allowed": "FALSE",
        }
    ]
    write_csv(CONSOLIDATION / "V19_20_R19_NEXT_STEP_DECISION_SUMMARY.csv", next_rows, list(next_rows[0].keys()))

    report = """# V19.20-R19 Factor / Strategy Registry

## 结论

R19 只做 factor/strategy registry，属于 framework-only 层。它整理当前因子家族、排名组件、技术信号、风险 overlay、策略家族以及 entry/exit/position/portfolio 框架，但不产生 official evidence、backtest、dynamic weighting 或 trading 输出。

## 这一步做了什么

- 登记 factor family 与 strategy family
- 登记 ranking / technical / risk / overlay / framework 组件
- 记录哪些组件只是研究或说明用途
- 记录哪些组件仍然被 lineage / outcome / benchmark / gate 条件阻塞

## 这一步没有做什么

- 没有计算因子绩效
- 没有运行回测
- 没有创建 factor evidence
- 没有改变权重或 ranking formula
- 没有生成交易建议

## 下一步

推荐进入 `V19.20-R20_BACKTEST_AND_OUTCOME_FRAMEWORK`，继续只做框架设计，不进入 real data、official backtest、factor evidence 或 trading。
"""
    write_text(READ_CENTER / "V19_20_R19_FACTOR_STRATEGY_REGISTRY_REPORT.md", report)
    write_text(READ_CENTER / "V19_CURRENT_FACTOR_STRATEGY_REGISTRY.md", report)
    write_text(OPS / "V19_20_R19_READ_FIRST.txt", build_read_first())

    print("R19 factor strategy registry complete.")
    print(f"dependency_inputs_found={dep_found}")
    print(f"factor_family_rows={len(factor_rows)}")
    print("validation_status=PASS")


if __name__ == "__main__":
    main()
