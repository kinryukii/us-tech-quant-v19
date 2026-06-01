from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.20"
PATCH_NAME = "ENGINEERING_CONSOLIDATION_FACTOR_STRATEGY_EFFECTIVENESS"
STATUS = "WARN"
NEXT_STEP = "POST_V19_20_FORMAL_GATE_REVIEW_BEFORE_ANY_V20_ENTRY"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

OUT = {
    "baseline": f"{CONSOLIDATION_DIR}/V19_20_CURRENT_STATE_BASELINE.csv",
    "prior_status": f"{CONSOLIDATION_DIR}/V19_20_PRIOR_STAGE_STATUS_INDEX.csv",
    "protected_check": f"{CONSOLIDATION_DIR}/V19_20_PROTECTED_BASELINE_CHECK.csv",
    "inventory": f"{CONSOLIDATION_DIR}/V19_20_GLOBAL_ARTIFACT_INVENTORY.csv",
    "classification": f"{CONSOLIDATION_DIR}/V19_20_ARTIFACT_CLASSIFICATION.csv",
    "protected_manifest": f"{CONSOLIDATION_DIR}/V19_20_PROTECTED_ARTIFACT_MANIFEST.csv",
    "cleanup": f"{CONSOLIDATION_DIR}/V19_20_CLEANUP_CANDIDATE_MANIFEST.csv",
    "data_contract": f"{CONSOLIDATION_DIR}/V19_20_DATA_LAYER_CONTRACT.csv",
    "schema_plan": f"{CONSOLIDATION_DIR}/V19_20_CANONICAL_SCHEMA_PLAN.csv",
    "run_manifest_schema": f"{CONSOLIDATION_DIR}/V19_20_RUN_MANIFEST_SCHEMA.csv",
    "current_hist_rules": f"{CONSOLIDATION_DIR}/V19_20_CURRENT_VS_HISTORICAL_DATA_RULES.csv",
    "factor_registry": f"{CONSOLIDATION_DIR}/V19_20_FACTOR_STRATEGY_MASTER_REGISTRY.csv",
    "family_summary": f"{CONSOLIDATION_DIR}/V19_20_FACTOR_FAMILY_COVERAGE_SUMMARY.csv",
    "gap_matrix": f"{CONSOLIDATION_DIR}/V19_20_FACTOR_IMPLEMENTATION_GAP_MATRIX.csv",
    "dynamic_eligibility": f"{CONSOLIDATION_DIR}/V19_20_DYNAMIC_ADJUSTMENT_ELIGIBILITY_MATRIX.csv",
    "reintegration": f"{CONSOLIDATION_DIR}/V19_20_PRIOR_RESULT_REINTEGRATION_INDEX.csv",
    "remap": f"{CONSOLIDATION_DIR}/V19_20_LEGACY_RESULT_REMAP_PLAN.csv",
    "v18_contract": f"{CONSOLIDATION_DIR}/V19_20_V18_RESULT_USAGE_CONTRACT.csv",
    "v19_contract": f"{CONSOLIDATION_DIR}/V19_20_V19_RESULT_USAGE_CONTRACT.csv",
    "backtest_rules": f"{CONSOLIDATION_DIR}/V19_20_BACKTEST_ELIGIBILITY_RULES.csv",
    "evidence_rules": f"{CONSOLIDATION_DIR}/V19_20_FACTOR_EVIDENCE_ELIGIBILITY_RULES.csv",
    "weight_guardrails": f"{CONSOLIDATION_DIR}/V19_20_DYNAMIC_WEIGHTING_GUARDRAILS.csv",
    "factor_effectiveness": f"{CONSOLIDATION_DIR}/V19_20_FACTOR_EFFECTIVENESS_AUDIT_FRAMEWORK.csv",
    "strategy_effectiveness": f"{CONSOLIDATION_DIR}/V19_20_STRATEGY_EFFECTIVENESS_AUDIT_FRAMEWORK.csv",
    "shadow_dynamic": f"{CONSOLIDATION_DIR}/V19_20_SHADOW_DYNAMIC_ADJUSTMENT_FRAMEWORK.csv",
    "weight_blockers": f"{CONSOLIDATION_DIR}/V19_20_OFFICIAL_WEIGHT_CHANGE_BLOCKERS.csv",
    "v20_gate": f"{CONSOLIDATION_DIR}/V19_20_V20_ENTRY_GATE_CHECKLIST.csv",
    "next_summary": f"{CONSOLIDATION_DIR}/V19_20_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_ENGINEERING_CONSOLIDATION_FACTOR_STRATEGY_EFFECTIVENESS_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_ENGINEERING_CONSOLIDATION_FACTOR_STRATEGY_EFFECTIVENESS.md",
    "read_first": f"{OPS_DIR}/V19_20_READ_FIRST.txt",
}

PROTECTED_BASELINES = [
    ("V18_PROTECTED_TOP20", "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv", "3DF88113F"),
    ("V18_PROTECTED_RANKED", "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv", "3BDDAB2A"),
    ("V18_PROTECTED_ACTION_PACKET", "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv", "10B8E783"),
]

PRIOR_READ_FIRST = [
    f"outputs/v19/ops/V19_{stage}_READ_FIRST.txt"
    for stage in ["0", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19"]
]

SCAN_ROOTS = ["outputs/v18", "outputs/v19", "state/v18", "state/v19", "scripts/v18", "scripts/v19"]


def b(value: bool) -> str:
    return "TRUE" if value else "FALSE"


def clean(value: object) -> str:
    return str(value or "").strip()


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


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def read_kv(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip().upper()] = v.strip()
    return data


def sha256(path: Path) -> str:
    if not path.exists():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().upper()


def rel(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def guess_version(path: str) -> str:
    up = path.upper()
    if "V19_20" in up or "V19.20" in up:
        return "V19.20"
    if "V19_" in up or "/V19/" in up or "\\V19\\" in up:
        return "V19"
    if "V18_" in up or "/V18/" in up or "\\V18\\" in up:
        return "V18"
    return "UNKNOWN"


def guess_family(path: str) -> str:
    up = path.upper()
    checks = [
        ("OPS_READ_FIRST", ["READ_FIRST"]),
        ("READ_CENTER", ["READ_CENTER", "_REPORT.MD", "CURRENT_"]),
        ("SCRIPT", ["SCRIPTS/V", ".PY", ".PS1"]),
        ("STATE_CACHE", ["STATE/"]),
        ("CONSOLIDATION", ["CONSOLIDATION", "CONTRACT", "SCHEMA", "REGISTRY", "CLEANUP"]),
        ("REPLAY_AUDIT", ["REPLAY", "DRY_RUN", "BACKFILL", "RECOMPUTE"]),
        ("LINEAGE_AUDIT", ["LINEAGE", "HISTORY", "SOURCE_QUALITY", "ELIGIBILITY"]),
        ("CANDIDATES_RANKING", ["RANKED_CANDIDATES", "RANKING", "SCORE"]),
        ("TOP20", ["TOP20", "TOP_20", "TOP_RANKED"]),
        ("ACTION_PACKET", ["ACTION_PACKET", "ACTION_PLAN"]),
        ("TECHNICAL_TIMING", ["TECHNICAL", "TIMING", "KDJ", "MACD", "BOLLINGER", "RSI", "EMA", "MA10", "MA20"]),
        ("STRATEGY_RESEARCH", ["STRATEGY", "PULLBACK", "BREAKOUT", "BUY_TIMING", "EXIT"]),
        ("EVENT_RISK", ["EVENT_RISK", "EARNINGS", "FOMC", "CPI", "NFP"]),
        ("OPTIONS_RISK", ["OPTIONS", "VOLATILITY", "VIX"]),
        ("PRICE_HISTORY", ["PRICE", "HISTORY", "OHLC", "DAILY_BAR"]),
        ("SOURCE_QUALITY", ["SOURCE", "QUALITY", "FRESHNESS", "TRUST"]),
    ]
    for family, needles in checks:
        if any(n in up for n in needles):
            return family
    return "UNKNOWN_REVIEW_REQUIRED"


def guess_type(path: str, ext: str) -> str:
    up = path.upper()
    if ext in {".py", ".ps1"}:
        return "SCRIPT"
    if "READ_FIRST" in up:
        return "READ_FIRST"
    if ext == ".md":
        return "REPORT"
    if ext == ".csv":
        return "TABLE"
    if ext == ".txt":
        return "TEXT"
    return "UNKNOWN_REVIEW_REQUIRED"


def scan_artifacts(root: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    protected_paths = {p for _, p, _ in PROTECTED_BASELINES}
    for folder in SCAN_ROOTS:
        base = root / folder
        if not base.exists():
            continue
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            r = rel(root, path)
            up = r.upper()
            ext = path.suffix.lower()
            family = guess_family(r)
            is_current = "CURRENT" in up
            is_protected = r in protected_paths or ("V18" in up and ("CURRENT_TOP_RANKED" in up or "CURRENT_RANKED" in up or "ACTION_PACKET" in up))
            is_script = ext in {".py", ".ps1"}
            is_output = r.startswith("outputs/")
            is_read_center = "/read_center/" in r
            is_ops = "/ops/" in r
            is_state = r.startswith("state/")
            is_cache = "__PYCACHE__" in up or ext == ".pyc"
            duplicate_report = is_read_center and "CURRENT_" not in up and ext == ".md"
            old_diag = any(x in up for x in ["DIAGNOSTIC", "DEBUG", "RERUN", "TEMP", "TMP"])
            large_redundant = path.stat().st_size > 25_000_000 and not is_protected
            cleanup = bool(is_cache or old_diag or large_redundant or duplicate_report)
            archive = bool(cleanup or (family in {"REPLAY_AUDIT", "LINEAGE_AUDIT"} and "V19_20" not in up))
            delete_candidate = bool((is_cache or old_diag) and not is_protected and not is_ops and not is_read_center)
            reason = "protected baseline candidate" if is_protected else "review before cleanup; V19.20 does not move/delete" if cleanup or archive else "retain as active/reference artifact"
            rows.append(
                {
                    "artifact_path": r,
                    "artifact_name": path.name,
                    "artifact_ext": ext,
                    "artifact_size_bytes": path.stat().st_size,
                    "version_guess": guess_version(r),
                    "artifact_family": family,
                    "artifact_type_guess": guess_type(r, ext),
                    "is_v18": b("V18" in up),
                    "is_v19": b("V19" in up),
                    "is_script": b(is_script),
                    "is_output": b(is_output),
                    "is_read_center": b(is_read_center),
                    "is_ops": b(is_ops),
                    "is_state": b(is_state),
                    "is_current_alias": b(is_current),
                    "is_protected_candidate": b(is_protected),
                    "is_cleanup_candidate": b(cleanup),
                    "is_archive_candidate": b(archive),
                    "is_delete_candidate": b(delete_candidate),
                    "delete_allowed_now": "FALSE",
                    "move_allowed_now": "FALSE",
                    "reason": reason,
                }
            )
    return rows


@dataclass(frozen=True)
class FactorSpec:
    family: str
    name: str
    description: str


FACTOR_SPECS = [
    *[FactorSpec("FUNDAMENTAL", n, f"{n} fundamental factor family member") for n in ["GROWTH", "PROFITABILITY", "QUALITY", "MARGIN", "CASH_FLOW", "CAPEX", "VALUATION", "LIQUIDITY_FUNDAMENTAL"]],
    *[FactorSpec("TECHNICAL", n, f"{n} technical factor or signal") for n in ["TREND", "MOMENTUM", "RELATIVE_STRENGTH", "PULLBACK_QUALITY", "BREAKOUT", "MA", "EMA", "BOLLINGER_BANDS", "RSI", "KDJ", "MACD", "VOLUME", "VOLATILITY"]],
    *[FactorSpec("STRATEGY", n, f"{n} strategy signal or workflow") for n in ["MA10_PULLBACK", "MA20_PULLBACK", "MOMENTUM_BREAKOUT", "QUALITY_MOMENTUM", "RS_BREAKOUT", "BUY_TIMING", "EXIT_STOP_LOSS"]],
    *[FactorSpec("RISK", n, f"{n} risk control or risk signal") for n in ["OVERHEAT_RISK", "VOLATILITY_RISK", "EVENT_RISK", "EARNINGS_RISK", "MACRO_RISK", "REGULATORY_RISK", "SUPPLY_CHAIN_RISK", "VALUATION_RISK", "CAPEX_RISK", "CASH_FLOW_RISK", "PORTFOLIO_DRAWDOWN_RISK", "POSITION_LIMIT_RISK"]],
    *[FactorSpec("MARKET_REGIME", n, f"{n} market regime input") for n in ["VIX", "QQQ_TREND", "SPY_TREND", "RISK_ON_OFF", "CPI_EVENT", "FOMC_EVENT", "NFP_EVENT", "EARNINGS_SEASON", "QUARTER_END_REBALANCE"]],
    *[FactorSpec("DATA_TRUSTWORTHINESS", n, f"{n} data governance factor") for n in ["DATA_FRESHNESS", "SOURCE_QUALITY", "POINT_IN_TIME_VALIDITY", "SAFE_BACKTEST_ELIGIBILITY", "CURRENT_SNAPSHOT_BLOCKER"]],
]


def artifact_hits(inventory: list[dict[str, object]], token: str) -> list[str]:
    t = token.upper()
    hits = [clean(r["artifact_path"]) for r in inventory if t in clean(r["artifact_path"]).upper()]
    return hits[:8]


def build_factor_registry(inventory: list[dict[str, object]]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for i, spec in enumerate(FACTOR_SPECS, 1):
        hits = artifact_hits(inventory, spec.name)
        family_hits = artifact_hits(inventory, spec.family)
        known = ";".join(hits or family_hits[:4])
        status = "UNKNOWN_REVIEW_REQUIRED"
        usage = "NOT_USED_YET"
        pit = backtest = evidence = dynamic = "FALSE"
        source_history = score_history = "FALSE"
        blocker = "no verified point-in-time source and score history"
        action = "map to canonical layer and locate safe historical inputs"
        if spec.family == "DATA_TRUSTWORTHINESS":
            status = "PARTIAL"
            usage = "REPORT"
            blocker = "governance/audit artifacts exist, but replay blockers still prevent evidence use"
            action = "bind audit checks to run manifest and eligibility gates"
        elif spec.name in {"EVENT_RISK", "EARNINGS_RISK", "VOLATILITY_RISK"} and known:
            status = "PARTIAL"
            usage = "RISK"
            blocker = "risk artifacts may exist but are not official trading signals"
            action = "standardize risk history and as-of lineage"
        elif spec.name in {"KDJ", "MACD"} and known:
            status = "PARTIAL"
            usage = "SHADOW"
            blocker = "technical confirmation artifacts require lineage and outcome validation"
            action = "remap technical signal artifacts to feature factor layer"
        elif spec.name in {"GROWTH", "PROFITABILITY", "QUALITY", "VALUATION", "TREND", "MOMENTUM", "MA", "VOLUME"} and known:
            status = "PARTIAL"
            usage = "REPORT"
            blocker = "current/reference usage found but historical scoring lineage is incomplete"
            action = "extract source/score history and version lineage"
        elif spec.name in {"EMA", "BOLLINGER_BANDS", "RSI"}:
            status = "NOT_IMPLEMENTED" if not known else "PARTIAL"
            usage = "SHADOW" if known else "NOT_USED_YET"
            blocker = "not fully supported by verified existing artifacts"
            action = "define exact signal formula and point-in-time inputs"
        elif spec.family == "MARKET_REGIME":
            status = "PARTIAL" if known else "NOT_IMPLEMENTED"
            usage = "SHADOW" if known else "NOT_USED_YET"
            blocker = "market regime history and no-leakage calendar are not validated"
            action = "create regime source history and event calendar lineage"
        if status == "PARTIAL":
            source_history = "PARTIAL"
            score_history = "PARTIAL"
        rows.append(
            {
                "factor_id": f"{spec.family[:3]}_{i:03d}",
                "factor_family": spec.family,
                "factor_name": spec.name,
                "description": spec.description,
                "implemented_status": status,
                "current_usage": usage,
                "point_in_time_ready": pit,
                "backtest_ready": backtest,
                "factor_evidence_ready": evidence,
                "dynamic_adjustment_ready": dynamic,
                "official_weight_change_allowed_now": "FALSE",
                "source_history_ready": source_history,
                "score_history_ready": score_history,
                "required_inputs": "point_in_time_source_history;score_component_history;formula_weight_version;eligibility_lineage;outcome_history",
                "known_existing_artifacts": known,
                "blocker_reason": blocker,
                "next_engineering_action": action,
            }
        )
    return rows


def build_prior_status(root: Path) -> list[dict[str, object]]:
    rows = []
    for rf in PRIOR_READ_FIRST:
        path = root / rf
        kv = read_kv(path)
        text = read_text(path)
        lines = [x.strip() for x in text.splitlines() if x.strip()]
        rows.append(
            {
                "stage_read_first_path": rf,
                "stage_guess": Path(rf).stem.replace("_READ_FIRST", ""),
                "file_status": "OK" if path.exists() else "MISSING",
                "status": kv.get("STATUS", "MISSING"),
                "reporting_only": kv.get("REPORTING_ONLY", ""),
                "planning_only": kv.get("PLANNING_ONLY", ""),
                "design_only": kv.get("DESIGN_ONLY", ""),
                "factor_evidence_created": kv.get("FACTOR_EVIDENCE_CREATED", ""),
                "performance_claims_created": kv.get("PERFORMANCE_CLAIMS_CREATED", ""),
                "trading_enabled": kv.get("TRADING_ENABLED", kv.get("BROKER_ORDER_TRADING_ENABLED", "")),
                "next_recommended_step": kv.get("NEXT_RECOMMENDED_STEP", ""),
                "summary_excerpt": " | ".join(lines[:5])[:500],
            }
        )
    return rows


def build_protected_check(root: Path) -> list[dict[str, object]]:
    rows = []
    for bid, p, prefix in PROTECTED_BASELINES:
        path = root / p
        observed = sha256(path)
        rows.append(
            {
                "baseline_id": bid,
                "artifact_path": p,
                "exists": b(path.exists()),
                "expected_hash_prefix": prefix,
                "observed_sha256": observed,
                "observed_hash_prefix": observed[: len(prefix)] if observed else "",
                "hash_prefix_matches": b(bool(observed) and observed.startswith(prefix)),
                "mutation_allowed_now": "FALSE",
                "protected_baseline_carried_forward": "TRUE",
                "reason": "known V18 protected baseline hash prefix carried forward; V19.20 is read-only for V18 outputs",
            }
        )
    return rows


def data_layer_contract() -> list[dict[str, object]]:
    items = [
        ("RAW_SOURCE_LAYER", "Raw source layer", "store raw vendor/source extracts", "external source files;manual imports", "canonical fact candidates", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
        ("CANONICAL_FACT_LAYER", "Canonical fact layer", "normalize point-in-time facts", "raw source layer", "feature/factor inputs", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
        ("FEATURE_FACTOR_LAYER", "Feature factor layer", "compute factor components and scores", "canonical facts;formula versions", "strategy/risk/report factors", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
        ("STRATEGY_SIGNAL_LAYER", "Strategy signal layer", "compose factor signals into shadow strategies", "feature factors;market regime;risk", "strategy signal records", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
        ("RISK_LAYER", "Risk layer", "record event/options/portfolio risk blocks", "canonical facts;external calendars;features", "risk flags and blocks", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
        ("MARKET_REGIME_LAYER", "Market regime layer", "record market and event regime context", "market indexes;event calendars", "regime labels and blockers", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
        ("OUTCOME_LAYER", "Outcome layer", "store verified forward outcomes for audit", "price history;benchmark history", "outcome metrics", "FALSE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
        ("REPORT_LAYER", "Report layer", "publish human-readable reports", "all approved layers", "reports and read-first files", "TRUE", "FALSE", "FALSE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
        ("CURRENT_ALIAS_VIEW_LAYER", "Current alias view layer", "expose latest current views only", "report/current outputs", "current aliases", "TRUE", "FALSE", "FALSE", "TRUE", "TRUE", "TRUE", "TRUE", "FALSE", "FALSE"),
    ]
    return [
        {
            "layer_id": lid,
            "layer_name": name,
            "purpose": purpose,
            "allowed_inputs": inputs,
            "allowed_outputs": outputs,
            "current_snapshot_allowed": cur,
            "historical_truth_allowed": hist,
            "point_in_time_required": pit,
            "run_id_required": run,
            "as_of_date_required": asof,
            "input_hash_required": inh,
            "output_hash_required": outh,
            "valid_for_backtest_default": bt,
            "valid_for_dynamic_adjustment_default": dyn,
            "notes": "defaults are conservative; V19.20 authorizes no official backtest or dynamic weighting",
        }
        for lid, name, purpose, inputs, outputs, cur, hist, pit, run, asof, inh, outh, bt, dyn in items
    ]


def run_manifest_schema() -> list[dict[str, object]]:
    fields = [
        "run_id", "run_timestamp", "stage_id", "stage_name", "as_of_date", "input_artifact_paths", "input_hashes",
        "output_artifact_paths", "output_hashes", "formula_version", "weight_version", "factor_registry_version",
        "strategy_registry_version", "source_policy_version", "eligibility_rule_version", "current_snapshot_used",
        "historical_truth_used", "replay_result_created", "official_weight_changed", "official_recommendation_created",
        "performance_claim_created",
    ]
    return [{"field_name": f, "required": "TRUE", "default_or_allowed_value": "explicit value required", "notes": "must be persisted for every future execution-capable stage"} for f in fields]


def rule_rows(kind: str) -> list[dict[str, object]]:
    rules = [
        ("CURRENT_ALIAS_NOT_HISTORY", "Current snapshot outputs and current aliases cannot be used as historical truth", "TRUE"),
        ("POINT_IN_TIME_REQUIRED", "Historical replay requires point-in-time source lineage, score lineage, and as-of cutoffs", "TRUE"),
        ("NO_LEAKAGE", "No post-as-of source values, modified timestamps, or current-only views may enter historical evidence", "TRUE"),
        ("OUTCOME_REQUIRED", "Forward outcomes must be verified separately from factor inputs before any effectiveness audit", "TRUE"),
        ("OFFICIAL_DISABLED", "V19.20 creates frameworks only; official backtest, evidence, dynamic weighting, ranking, recommendations, and trading remain disabled", "TRUE"),
    ]
    return [{"rule_id": f"{kind}_{i:03d}", "rule_name": name, "rule_text": text, "mandatory": mandatory, "v19_20_enforced_as": "CONTRACT_ONLY"} for i, (name, text, mandatory) in enumerate(rules, 1)]


def build_effectiveness_framework(factor_rows: list[dict[str, object]]) -> list[dict[str, object]]:
    metrics = ["forward_return_5d", "forward_return_10d", "forward_return_20d", "relative_return_vs_qqq", "relative_return_vs_spy", "hit_rate", "avg_return", "median_return", "max_drawdown", "sample_count", "confidence_level", "data_quality_flag"]
    rows = []
    for f in factor_rows:
        rows.append(
            {
                "factor_family": f["factor_family"],
                "factor_name": f["factor_name"],
                "required_metrics": ";".join(metrics),
                "required_outcome_fields": "as_of_date;ticker;forward_return_5d;forward_return_10d;forward_return_20d;benchmark_returns;drawdown",
                "minimum_lineage_requirement": "point-in-time source history;score component history;formula/weight version;eligibility lineage;verified outcomes",
                "valid_for_exploratory_analysis": "FALSE",
                "valid_for_official_backtest": "FALSE",
                "blocker_reason": f["blocker_reason"],
            }
        )
    return rows


def build_strategy_framework() -> list[dict[str, object]]:
    strategies = [
        ("MA10_PULLBACK", "MA10;price;volume;risk flags", "pullback toward MA10 with trend confirmation", "time/target/risk exit", "predefined stop under setup low"),
        ("MA20_PULLBACK", "MA20;price;volume;risk flags", "pullback toward MA20 with trend confirmation", "time/target/risk exit", "predefined stop under MA20 failure"),
        ("MOMENTUM_BREAKOUT", "momentum;relative_strength;volume;breakout level", "breakout above validated range", "failed breakout or risk exit", "predefined stop below breakout level"),
        ("QUALITY_MOMENTUM", "quality;growth;momentum;valuation risk", "quality candidate with positive momentum", "factor deterioration or risk exit", "portfolio risk stop"),
        ("RS_BREAKOUT", "relative_strength;trend;volume", "relative strength breakout confirmation", "relative strength failure", "setup invalidation stop"),
        ("KDJ_MACD_CONFIRMATION", "KDJ;MACD;trend", "shadow-only technical confirmation", "confirmation loss", "technical invalidation stop"),
        ("BOLLINGER_CANDIDATE", "BOLLINGER_BANDS;volatility;price", "shadow-only band compression/expansion concept", "band failure", "volatility-adjusted stop"),
        ("BUY_TIMING", "strategy signal;risk;market regime", "timing overlay after ranking context", "timing window expires", "risk-layer stop"),
        ("EXIT_STOP_LOSS", "position risk;drawdown;event risk", "exit/stop-loss control concept", "not applicable", "formal stop-loss policy"),
    ]
    return [
        {
            "strategy_name": name,
            "required_signal_inputs": inputs,
            "required_outcome_fields": "entry_date;exit_date;forward_return_5d;forward_return_10d;forward_return_20d;drawdown;benchmark_return",
            "entry_condition_concept": entry,
            "exit_condition_concept": exitc,
            "stop_loss_concept": stop,
            "blocker_reason": "point-in-time inputs, verified outcomes, and sufficient sample size are not established",
            "usable_now": "FALSE",
            "shadow_only": "TRUE",
            "official_trading_allowed_now": "FALSE",
        }
        for name, inputs, entry, exitc, stop in strategies
    ]


def build_reintegration(inventory: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for r in inventory:
        path = clean(r["artifact_path"])
        if not path.startswith("outputs/") or clean(r["artifact_ext"]) not in {".csv", ".md", ".txt"}:
            continue
        is_current = clean(r["is_current_alias"]) == "TRUE"
        family = clean(r["artifact_family"])
        target = "CURRENT_ALIAS_VIEW_LAYER" if is_current else "REPORT_LAYER"
        if family in {"REPLAY_AUDIT", "LINEAGE_AUDIT", "SOURCE_QUALITY"}:
            target = "REPORT_LAYER"
        elif family in {"PRICE_HISTORY"}:
            target = "OUTCOME_LAYER"
        rows.append(
            {
                "result_path": path,
                "result_version": clean(r["version_guess"]),
                "result_family": family,
                "current_reference_allowed": b(is_current or family in {"READ_CENTER", "OPS_READ_FIRST", "CONSOLIDATION", "REPLAY_AUDIT", "LINEAGE_AUDIT"}),
                "historical_truth_allowed": "FALSE",
                "exploratory_backtest_allowed": "FALSE",
                "official_backtest_allowed": "FALSE",
                "factor_evidence_allowed": "FALSE",
                "dynamic_adjustment_allowed": "FALSE",
                "official_ranking_change_allowed": "FALSE",
                "needs_remap_to_canonical_layer": "TRUE",
                "remap_target_layer": target,
                "deprecation_status": "ACTIVE_REFERENCE" if is_current or "READ_FIRST" in path.upper() else "REVIEW_BEFORE_REUSE",
                "reason": "current aliases are views only; V19 audits support governance/blockers but not performance claims",
            }
        )
    return rows


def build_shadow_dynamic(factor_rows: list[dict[str, object]]) -> list[dict[str, object]]:
    actions = "RAISE_WEIGHT_CANDIDATE;LOWER_WEIGHT_CANDIDATE;KEEP_BASELINE;BLOCK_FACTOR;REQUIRE_MORE_SAMPLES;PROMOTE_TO_SHADOW_TEST;DEMOTE_FROM_SHADOW_TEST"
    return [
        {
            "factor_family": r["factor_family"],
            "factor_name": r["factor_name"],
            "shadow_actions_allowed": actions,
            "official_weight_change_allowed_now": "FALSE",
            "dynamic_adjustment_ready": "FALSE",
            "minimum_requirements": "verified outcomes;sufficient sample size;no current snapshot leakage;point-in-time source and score lineage;formula/weight version lineage",
            "current_decision": "BLOCK_FACTOR" if r["implemented_status"] in {"NOT_IMPLEMENTED", "UNKNOWN_REVIEW_REQUIRED"} else "REQUIRE_MORE_SAMPLES",
            "reason": r["blocker_reason"],
        }
        for r in factor_rows
    ]


def build_outputs(root: Path) -> dict[str, object]:
    before_inventory = scan_artifacts(root)
    prior = build_prior_status(root)
    protected = build_protected_check(root)
    factor_rows = build_factor_registry(before_inventory)
    reintegration = build_reintegration(before_inventory)
    cleanup_rows = [r for r in before_inventory if r["is_cleanup_candidate"] == "TRUE" or r["is_archive_candidate"] == "TRUE" or r["is_delete_candidate"] == "TRUE"]
    family_counts = Counter(clean(r["factor_family"]) for r in factor_rows)
    status_counts = Counter(clean(r["implemented_status"]) for r in factor_rows)

    inv_fields = ["artifact_path", "artifact_name", "artifact_ext", "artifact_size_bytes", "version_guess", "artifact_family", "artifact_type_guess", "is_v18", "is_v19", "is_script", "is_output", "is_read_center", "is_ops", "is_state", "is_current_alias", "is_protected_candidate", "is_cleanup_candidate", "is_archive_candidate", "is_delete_candidate", "delete_allowed_now", "move_allowed_now", "reason"]
    write_csv(root / OUT["inventory"], before_inventory, inv_fields)
    write_csv(root / OUT["classification"], before_inventory, inv_fields)
    write_csv(root / OUT["cleanup"], cleanup_rows, inv_fields)
    write_csv(root / OUT["prior_status"], prior, ["stage_read_first_path", "stage_guess", "file_status", "status", "reporting_only", "planning_only", "design_only", "factor_evidence_created", "performance_claims_created", "trading_enabled", "next_recommended_step", "summary_excerpt"])
    write_csv(root / OUT["protected_check"], protected, ["baseline_id", "artifact_path", "exists", "expected_hash_prefix", "observed_sha256", "observed_hash_prefix", "hash_prefix_matches", "mutation_allowed_now", "protected_baseline_carried_forward", "reason"])
    write_csv(root / OUT["protected_manifest"], [r for r in before_inventory if r["is_protected_candidate"] == "TRUE"], inv_fields)
    write_csv(root / OUT["data_contract"], data_layer_contract(), ["layer_id", "layer_name", "purpose", "allowed_inputs", "allowed_outputs", "current_snapshot_allowed", "historical_truth_allowed", "point_in_time_required", "run_id_required", "as_of_date_required", "input_hash_required", "output_hash_required", "valid_for_backtest_default", "valid_for_dynamic_adjustment_default", "notes"])
    write_csv(root / OUT["run_manifest_schema"], run_manifest_schema(), ["field_name", "required", "default_or_allowed_value", "notes"])
    schema_rows = [
        {"schema_id": "CANONICAL_FACT", "primary_keys": "entity_id;field_name;as_of_date;source_id", "required_dates": "as_of_date;source_effective_date;ingested_at", "required_hashes": "input_hash;output_hash", "blocked_usage": "current snapshot as historical fact"},
        {"schema_id": "FACTOR_SCORE_HISTORY", "primary_keys": "ticker;factor_id;as_of_date;formula_version", "required_dates": "as_of_date;computed_at", "required_hashes": "input_hash;output_hash", "blocked_usage": "score evidence without formula and source lineage"},
        {"schema_id": "STRATEGY_SIGNAL_HISTORY", "primary_keys": "ticker;strategy_id;as_of_date;signal_version", "required_dates": "as_of_date;computed_at", "required_hashes": "input_hash;output_hash", "blocked_usage": "official trading signal"},
        {"schema_id": "OUTCOME_HISTORY", "primary_keys": "ticker;as_of_date;horizon;benchmark_id", "required_dates": "as_of_date;outcome_end_date", "required_hashes": "price_input_hash;output_hash", "blocked_usage": "performance claim before review"},
        {"schema_id": "RUN_MANIFEST", "primary_keys": "run_id", "required_dates": "run_timestamp;as_of_date", "required_hashes": "input_hashes;output_hashes", "blocked_usage": "execution without manifest"},
    ]
    write_csv(root / OUT["schema_plan"], schema_rows, ["schema_id", "primary_keys", "required_dates", "required_hashes", "blocked_usage"])
    write_csv(root / OUT["current_hist_rules"], rule_rows("CURRENT_HISTORICAL"), ["rule_id", "rule_name", "rule_text", "mandatory", "v19_20_enforced_as"])
    write_csv(root / OUT["backtest_rules"], rule_rows("BACKTEST"), ["rule_id", "rule_name", "rule_text", "mandatory", "v19_20_enforced_as"])
    write_csv(root / OUT["evidence_rules"], rule_rows("FACTOR_EVIDENCE"), ["rule_id", "rule_name", "rule_text", "mandatory", "v19_20_enforced_as"])
    write_csv(root / OUT["weight_guardrails"], rule_rows("DYNAMIC_WEIGHTING"), ["rule_id", "rule_name", "rule_text", "mandatory", "v19_20_enforced_as"])
    factor_fields = ["factor_id", "factor_family", "factor_name", "description", "implemented_status", "current_usage", "point_in_time_ready", "backtest_ready", "factor_evidence_ready", "dynamic_adjustment_ready", "official_weight_change_allowed_now", "source_history_ready", "score_history_ready", "required_inputs", "known_existing_artifacts", "blocker_reason", "next_engineering_action"]
    write_csv(root / OUT["factor_registry"], factor_rows, factor_fields)
    family_summary = [{"factor_family": fam, "factor_count": family_counts[fam], "implemented_count": sum(1 for r in factor_rows if r["factor_family"] == fam and r["implemented_status"] == "IMPLEMENTED"), "partial_count": sum(1 for r in factor_rows if r["factor_family"] == fam and r["implemented_status"] == "PARTIAL"), "not_implemented_count": sum(1 for r in factor_rows if r["factor_family"] == fam and r["implemented_status"] == "NOT_IMPLEMENTED"), "unknown_review_required_count": sum(1 for r in factor_rows if r["factor_family"] == fam and r["implemented_status"] == "UNKNOWN_REVIEW_REQUIRED"), "official_weight_change_allowed_count": 0, "dynamic_adjustment_ready_count": 0} for fam in sorted(family_counts)]
    write_csv(root / OUT["family_summary"], family_summary, ["factor_family", "factor_count", "implemented_count", "partial_count", "not_implemented_count", "unknown_review_required_count", "official_weight_change_allowed_count", "dynamic_adjustment_ready_count"])
    gap_rows = [{"factor_family": r["factor_family"], "factor_name": r["factor_name"], "implemented_status": r["implemented_status"], "gap_type": "LINEAGE_OR_IMPLEMENTATION_GAP", "gap_description": r["blocker_reason"], "next_engineering_action": r["next_engineering_action"]} for r in factor_rows]
    write_csv(root / OUT["gap_matrix"], gap_rows, ["factor_family", "factor_name", "implemented_status", "gap_type", "gap_description", "next_engineering_action"])
    write_csv(root / OUT["dynamic_eligibility"], build_shadow_dynamic(factor_rows), ["factor_family", "factor_name", "shadow_actions_allowed", "official_weight_change_allowed_now", "dynamic_adjustment_ready", "minimum_requirements", "current_decision", "reason"])
    reintegration_fields = ["result_path", "result_version", "result_family", "current_reference_allowed", "historical_truth_allowed", "exploratory_backtest_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed", "official_ranking_change_allowed", "needs_remap_to_canonical_layer", "remap_target_layer", "deprecation_status", "reason"]
    write_csv(root / OUT["reintegration"], reintegration, reintegration_fields)
    write_csv(root / OUT["remap"], reintegration, reintegration_fields)
    write_csv(root / OUT["v18_contract"], [r for r in reintegration if r["result_version"] == "V18"], reintegration_fields)
    write_csv(root / OUT["v19_contract"], [r for r in reintegration if r["result_version"] in {"V19", "V19.20"}], reintegration_fields)
    write_csv(root / OUT["factor_effectiveness"], build_effectiveness_framework(factor_rows), ["factor_family", "factor_name", "required_metrics", "required_outcome_fields", "minimum_lineage_requirement", "valid_for_exploratory_analysis", "valid_for_official_backtest", "blocker_reason"])
    write_csv(root / OUT["strategy_effectiveness"], build_strategy_framework(), ["strategy_name", "required_signal_inputs", "required_outcome_fields", "entry_condition_concept", "exit_condition_concept", "stop_loss_concept", "blocker_reason", "usable_now", "shadow_only", "official_trading_allowed_now"])
    write_csv(root / OUT["shadow_dynamic"], build_shadow_dynamic(factor_rows), ["factor_family", "factor_name", "shadow_actions_allowed", "official_weight_change_allowed_now", "dynamic_adjustment_ready", "minimum_requirements", "current_decision", "reason"])
    blockers = ["insufficient point-in-time lineage", "insufficient factor source history", "insufficient score component history", "insufficient formula/weight version lineage", "insufficient source quality history", "insufficient exclusion/eligibility lineage", "insufficient forward outcome data", "insufficient sample size", "current snapshot leakage risk", "performance claim disabled", "official ranking change disabled", "trading disabled"]
    write_csv(root / OUT["weight_blockers"], [{"blocker_id": f"WEIGHT_BLOCKER_{i:03d}", "blocker": x, "blocks_official_weight_change": "TRUE", "blocks_official_dynamic_weighting": "TRUE", "v19_20_status": "ACTIVE"} for i, x in enumerate(blockers, 1)], ["blocker_id", "blocker", "blocks_official_weight_change", "blocks_official_dynamic_weighting", "v19_20_status"])
    gate_items = ["all required V19.20 artifacts generated", "protected V18 hashes verified or missing recorded", "cleanup reviewed without deletion/move", "canonical schema approved", "run manifest contract approved", "factor registry reviewed", "official dynamic weighting still disabled", "official trading/recommendation still disabled"]
    write_csv(root / OUT["v20_gate"], [{"gate_id": f"V20_GATE_{i:03d}", "gate_item": x, "required_before_v20": "TRUE", "v19_20_status": "NOT_READY" if i > 1 else "FRAMEWORK_CREATED", "reason": "V19.20 is foundation/consolidation only"} for i, x in enumerate(gate_items, 1)], ["gate_id", "gate_item", "required_before_v20", "v19_20_status", "reason"])
    baseline_rows = [
        {"metric": "patch_name", "value": PATCH_NAME, "notes": "single consolidated V19.20 stage"},
        {"metric": "status", "value": STATUS, "notes": "conservative WARN because dynamic weighting and evidence remain blocked"},
        {"metric": "artifacts_inventoried_pre_run", "value": len(before_inventory), "notes": "files scanned before V19.20 outputs were written"},
        {"metric": "prior_read_first_ok", "value": sum(1 for r in prior if r["file_status"] == "OK"), "notes": "missing prior files are recorded, not fatal"},
        {"metric": "cleanup_candidates", "value": len(cleanup_rows), "notes": "no cleanup executed"},
        {"metric": "factor_rows", "value": len(factor_rows), "notes": str(dict(status_counts))},
    ]
    write_csv(root / OUT["baseline"], baseline_rows, ["metric", "value", "notes"])
    next_summary = [{"current_patch": PATCH_VERSION, "status": STATUS, "v20_started": "FALSE", "v19_continues": "TRUE", "official_dynamic_weighting_enabled": "FALSE", "official_backtest_results_created": "FALSE", "performance_claims_created": "FALSE", "cleanup_executed": "FALSE", "next_recommended_step": NEXT_STEP, "reason": "foundation consolidation succeeded; many implementation and lineage gaps remain"}]
    write_csv(root / OUT["next_summary"], next_summary, ["current_patch", "status", "v20_started", "v19_continues", "official_dynamic_weighting_enabled", "official_backtest_results_created", "performance_claims_created", "cleanup_executed", "next_recommended_step", "reason"])

    report = build_report(len(before_inventory), len(cleanup_rows), family_summary, status_counts, protected)
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    read_first = build_read_first(protected)
    write_text(root / OUT["read_first"], read_first)

    return {
        "artifacts": len(before_inventory),
        "cleanup": len(cleanup_rows),
        "families": dict(family_counts),
        "statuses": dict(status_counts),
        "outputs": len(OUT),
    }


def build_report(artifact_count: int, cleanup_count: int, family_summary: list[dict[str, object]], status_counts: Counter[str], protected: list[dict[str, object]]) -> str:
    family_lines = "\n".join(
        f"- `{r['factor_family']}`: total {r['factor_count']}, partial {r['partial_count']}, not implemented {r['not_implemented_count']}, unknown {r['unknown_review_required_count']}."
        for r in family_summary
    )
    protected_lines = "\n".join(
        f"- `{r['baseline_id']}`: exists `{r['exists']}`, prefix match `{r['hash_prefix_matches']}`, expected prefix `{r['expected_hash_prefix']}`."
        for r in protected
    )
    return f"""# V19.20 工程整合、因子策略有效性框架报告

## 结论

`{PATCH_VERSION}` 继续属于 V19。它没有启动 V20，也没有执行清理、移动、删除、回测、因子证据、官方调权、官方买卖建议或交易接口行为。当前状态为 `{STATUS}`，原因是本阶段成功创建了工程整合与影子框架，但大量因子仍缺少可审计的 point-in-time 来源、分数历史、版本谱系和前瞻结果数据。

## 本阶段整合内容

- 汇总 V19 既有 READ_FIRST 和 replay/read_center/ops/consolidation 输出。
- 建立全局 artifact inventory 和保守分类。
- 定义统一数据层、canonical schema、run manifest、当前视图与历史事实分离规则。
- 注册六大因子/策略家族，并给出实现缺口、动态调整资格和影子审计框架。
- 建立 V18/V19 既有结果的再接入合同，明确当前引用、历史事实、回测、因子证据和动态调权的边界。
- 识别 cleanup/archive/delete 候选，但不执行任何删除或移动。

## 为什么 V19 继续且 V20 不启动

V19.19 之前已经把 replay readiness 的关键阻塞记录为工程合同。V19.20 发现这些阻塞仍然影响官方有效性评估：当前别名不能当作历史事实，历史 replay 需要 point-in-time lineage，动态权重需要安全历史来源、分数历史、版本谱系、排除/eligibility 谱系、前瞻 outcome 和足够样本。因此本阶段只能建立统一合同和影子框架，不能进入 V20 执行阶段。

## 六大因子家族状态

{family_lines}

实现状态汇总：`{dict(status_counts)}`。`official_weight_change_allowed_now` 对所有因子均为 `FALSE`，`dynamic_adjustment_ready` 对所有因子均为 `FALSE`。

## 官方动态调权为何仍阻塞

官方调权仍被以下条件阻塞：point-in-time lineage 不足、factor source history 不足、score component history 不足、formula/weight version lineage 不足、source quality history 不足、exclusion/eligibility lineage 不足、forward outcome 数据不足、样本不足、current snapshot leakage 风险、performance claim 禁用、official ranking change 禁用、trading 禁用。

## 影子动态调整处理方式

V19.20 只允许影子动作标签：`RAISE_WEIGHT_CANDIDATE`、`LOWER_WEIGHT_CANDIDATE`、`KEEP_BASELINE`、`BLOCK_FACTOR`、`REQUIRE_MORE_SAMPLES`、`PROMOTE_TO_SHADOW_TEST`、`DEMOTE_FROM_SHADOW_TEST`。这些标签不能改变官方权重，不能改变官方排名，也不能生成买卖建议。

## Cleanup 候选

本阶段扫描到 `{artifact_count}` 个既有 artifact，识别 `{cleanup_count}` 个 cleanup/archive/delete 候选。候选只进入 manifest；`delete_allowed_now` 和 `move_allowed_now` 均为 `FALSE`。后续必须人工审查保护基线、current alias、READ_FIRST、accepted review 输出、重复诊断和大型冗余文件后，才能在未来阶段讨论清理执行。

## 受保护内容

{protected_lines}

V18 受保护基线只做 hash prefix 校验和记录，不重写、不移动、不删除。

## 下一步

建议继续 V19 工程收敛：先审查 V19.20 的统一 schema、run manifest、因子注册表和再接入合同；只有在 lineage、outcome、样本和 no-leakage 条件满足并经正式 gate 批准后，才讨论进入 V20 或执行任何清理/回测/动态调权。
"""


def build_read_first(protected: list[dict[str, object]]) -> str:
    prot_ok = all(r["exists"] == "FALSE" or r["hash_prefix_matches"] == "TRUE" for r in protected)
    lines = [
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        "REPORTING_ONLY: TRUE",
        "CONSOLIDATION_ONLY: TRUE",
        "ENGINEERING_DESIGN_ONLY: TRUE",
        "CLEANUP_EXECUTED: FALSE",
        "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "SHADOW_DYNAMIC_ADJUSTMENT_FRAMEWORK_CREATED: TRUE",
        "FACTOR_EFFECTIVENESS_FRAMEWORK_CREATED: TRUE",
        "STRATEGY_EFFECTIVENESS_FRAMEWORK_CREATED: TRUE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        f"PROTECTED_V18_BASELINE_UNCHANGED: {b(prot_ok)}",
        f"NEXT_RECOMMENDED_STEP: {NEXT_STEP}",
    ]
    return "\n".join(lines) + "\n"


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"ARTIFACTS_INVENTORIED: {result['artifacts']}")
    print(f"CLEANUP_CANDIDATES: {result['cleanup']}")
    print(f"FACTOR_FAMILY_COUNTS: {result['families']}")
    print(f"IMPLEMENTATION_STATUS_COUNTS: {result['statuses']}")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print(f"OUTPUT_ARTIFACTS_DECLARED: {result['outputs']}")
    print(f"NEXT_RECOMMENDED_STEP: {NEXT_STEP}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="V19.20 engineering consolidation and factor/strategy effectiveness framework")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
