from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.3"
PATCH_NAME = "HISTORICAL_REPLAY_ENGINE_DESIGN"

OUT_CAL = "outputs/v19/replay/V19_3_REPLAY_CALENDAR_DESIGN.csv"
OUT_INPUT = "outputs/v19/replay/V19_3_REPLAY_INPUT_CONTRACT.csv"
OUT_OUTPUT = "outputs/v19/replay/V19_3_REPLAY_OUTPUT_CONTRACT.csv"
OUT_GUARD = "outputs/v19/replay/V19_3_NO_FUTURE_DATA_GUARDRAILS.csv"
OUT_SRC = "outputs/v19/replay/V19_3_REPLAY_SOURCE_REQUIREMENTS.csv"
OUT_DRY = "outputs/v19/replay/V19_3_REPLAY_DRY_RUN_READINESS.csv"
OUT_SUM = "outputs/v19/replay/V19_3_REPLAY_ENGINE_READINESS_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_3_HISTORICAL_REPLAY_ENGINE_DESIGN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_HISTORICAL_REPLAY_ENGINE_DESIGN_REPORT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_3_READ_FIRST.txt"

REQUIRED = [
    "outputs/v19/ops/V19_2_READ_FIRST.txt",
    "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv",
    "outputs/v19/feature_store/V19_2_FEATURE_STORE_SCHEMA.csv",
    "outputs/v19/feature_store/V19_2_FEATURE_SOURCE_REQUIREMENTS.csv",
    "outputs/v19/feature_store/V19_2_FEATURE_REBUILD_PLAN.csv",
    "outputs/v19/feature_store/V19_2_FEATURE_STORE_READINESS_SUMMARY.csv",
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
]

PROTECTED = [
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
]


def clean(v: object) -> str:
    return str(v or "").strip()


def bool_text(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str], str]:
    if not path.exists():
        return [], [], "MISSING"
    for enc in ("utf-8-sig", "utf-8", "cp932", "latin-1"):
        try:
            with path.open("r", encoding=enc, newline="", errors="replace") as f:
                r = csv.DictReader(f)
                rows = [dict(x) for x in r]
                return rows, list(r.fieldnames or []), "OK"
        except Exception:
            continue
    return [], [], "UNREADABLE"


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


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
    if not path.exists():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest().upper()


def run(root: Path) -> int:
    missing = [p for p in REQUIRED if not (root / p).exists()]
    if missing:
        raise RuntimeError("Missing required files: " + ", ".join(missing))

    rf2 = read_kv(root / "outputs/v19/ops/V19_2_READ_FIRST.txt")
    contract_rows, _, c_status = read_csv(root / "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv")
    source_req_rows, _, s_status = read_csv(root / "outputs/v19/feature_store/V19_2_FEATURE_SOURCE_REQUIREMENTS.csv")
    rebuild_rows, _, r_status = read_csv(root / "outputs/v19/feature_store/V19_2_FEATURE_REBUILD_PLAN.csv")
    if c_status != "OK" or s_status != "OK" or r_status != "OK":
        raise RuntimeError("Required V19.2 CSV unreadable.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    cal_rows = [
        {
            "calendar_id": "CAL_001",
            "sampling_method": "MONTHLY_FIRST_TRADING_DAY",
            "intended_use": "baseline replay sampling",
            "date_selection_rule": "PLACEHOLDER_DESIGN_ONLY",
            "minimum_history_required_before_as_of": "252d",
            "forward_window_placeholders": "5d|10d|20d",
            "requires_trading_calendar": "TRUE",
            "requires_price_history": "TRUE",
            "requires_market_regime_labels": "FALSE",
            "deterministic_seed_required": "FALSE",
            "enabled_for_v19_4_dry_run": "TRUE",
            "enabled_for_v19_5_evidence": "TRUE",
            "notes": "",
        },
        {
            "calendar_id": "CAL_002",
            "sampling_method": "WEEKLY_FRIDAY_OR_PREVIOUS_TRADING_DAY",
            "intended_use": "weekly robustness",
            "date_selection_rule": "PLACEHOLDER_DESIGN_ONLY",
            "minimum_history_required_before_as_of": "126d",
            "forward_window_placeholders": "5d|10d|20d",
            "requires_trading_calendar": "TRUE",
            "requires_price_history": "TRUE",
            "requires_market_regime_labels": "FALSE",
            "deterministic_seed_required": "FALSE",
            "enabled_for_v19_4_dry_run": "TRUE",
            "enabled_for_v19_5_evidence": "TRUE",
            "notes": "",
        },
        {
            "calendar_id": "CAL_003",
            "sampling_method": "RANDOM_TRADING_DAYS_SEEDED",
            "intended_use": "randomized stress sample",
            "date_selection_rule": "PLACEHOLDER_DESIGN_ONLY",
            "minimum_history_required_before_as_of": "252d",
            "forward_window_placeholders": "5d|10d|20d",
            "requires_trading_calendar": "TRUE",
            "requires_price_history": "TRUE",
            "requires_market_regime_labels": "FALSE",
            "deterministic_seed_required": "TRUE",
            "enabled_for_v19_4_dry_run": "FALSE",
            "enabled_for_v19_5_evidence": "TRUE",
            "notes": "",
        },
        {
            "calendar_id": "CAL_004",
            "sampling_method": "MARKET_REGIME_ANCHORS_LATER",
            "intended_use": "regime-aware slices",
            "date_selection_rule": "PLACEHOLDER_DESIGN_ONLY",
            "minimum_history_required_before_as_of": "504d",
            "forward_window_placeholders": "20d|60d",
            "requires_trading_calendar": "TRUE",
            "requires_price_history": "TRUE",
            "requires_market_regime_labels": "TRUE",
            "deterministic_seed_required": "FALSE",
            "enabled_for_v19_4_dry_run": "FALSE",
            "enabled_for_v19_5_evidence": "FALSE",
            "notes": "later module dependency",
        },
        {
            "calendar_id": "CAL_005",
            "sampling_method": "EVENT_WINDOW_ANCHORS_LATER",
            "intended_use": "event-window analysis",
            "date_selection_rule": "PLACEHOLDER_DESIGN_ONLY",
            "minimum_history_required_before_as_of": "252d",
            "forward_window_placeholders": "5d|10d|20d",
            "requires_trading_calendar": "TRUE",
            "requires_price_history": "TRUE",
            "requires_market_regime_labels": "FALSE",
            "deterministic_seed_required": "FALSE",
            "enabled_for_v19_4_dry_run": "FALSE",
            "enabled_for_v19_5_evidence": "FALSE",
            "notes": "requires event lag modeling",
        },
        {
            "calendar_id": "CAL_006",
            "sampling_method": "RECENT_ROLLING_WINDOW_LATER",
            "intended_use": "rolling near-term validation",
            "date_selection_rule": "PLACEHOLDER_DESIGN_ONLY",
            "minimum_history_required_before_as_of": "126d",
            "forward_window_placeholders": "5d|10d|20d",
            "requires_trading_calendar": "TRUE",
            "requires_price_history": "TRUE",
            "requires_market_regime_labels": "FALSE",
            "deterministic_seed_required": "FALSE",
            "enabled_for_v19_4_dry_run": "FALSE",
            "enabled_for_v19_5_evidence": "FALSE",
            "notes": "later after replay dry-run",
        },
    ]

    allowed_features = [
        r for r in contract_rows
        if clean(r.get("allowed_for_historical_replay_v1")) == "TRUE"
        or clean(r.get("allowed_for_factor_evidence_v1")) == "TRUE"
    ]

    input_rows = []
    idx = 0
    for r in allowed_features:
        idx += 1
        feature_name = clean(r.get("feature_name"))
        role = clean(r.get("feature_role"))
        low_signal = role in {"DATE_FIELD", "IDENTIFIER"}
        input_rows.append(
            {
                "input_id": f"INP_{idx:04d}",
                "input_type": "FEATURE",
                "feature_id": clean(r.get("feature_id")),
                "feature_name": feature_name,
                "source_module_guess": clean(r.get("source_module_guess")),
                "source_category": clean(r.get("source_category")),
                "feature_role": role,
                "required_for_replay_v1": clean(r.get("allowed_for_historical_replay_v1")),
                "required_for_evidence_v1": clean(r.get("allowed_for_factor_evidence_v1")),
                "allowed_by_v19_2_contract": "TRUE",
                "required_keys": clean(r.get("required_keys")) or "ticker|as_of_date|feature_name",
                "required_time_fields": clean(r.get("required_time_fields")) or "as_of_date",
                "required_as_of_logic": "feature_timestamp<=as_of_cutoff",
                "required_history_depth": "252d",
                "reconstruction_method": "snapshot_archive_or_recompute",
                "no_future_data_rule": "strict_as_of_filter",
                "fallback_if_missing": "exclude_feature_and_log",
                "dry_run_check": "non_null_and_as_of_valid",
                "readiness_status": "WARN_DESIGN_ONLY" if clean(r.get("requires_historical_rebuild")) == "TRUE" else "PASS_DESIGN_ONLY",
                "blocking_issue": "LOW_SIGNAL_CONTENT_BUT_ALLOWED_FOR_JOINING_OR_AUDIT" if low_signal else "",
                "notes": "",
            }
        )

    source_rows = [
        ("SOURCE", "V18_CURRENT_TOP20_HISTORY", "UNIVERSE_HISTORY", "NOT_READY_DESIGN_ONLY", "needs historical snapshot archive"),
        ("SOURCE", "V18_CURRENT_RANKED_HISTORY", "UNIVERSE_HISTORY", "NOT_READY_DESIGN_ONLY", "needs historical snapshot archive"),
        ("SOURCE", "V18_PRICE_HISTORY", "PRICE_HISTORY", "WARN_DESIGN_ONLY", "depends on complete historical cache"),
        ("SOURCE", "V18_SIGNAL_HISTORY", "SIGNAL_HISTORY", "NOT_READY_DESIGN_ONLY", "needs signal matrix history"),
        ("SOURCE", "V18_RISK_HISTORY", "RISK_HISTORY", "NOT_READY_DESIGN_ONLY", "needs event/options timestamped history"),
        ("SOURCE", "V18_SOURCE_QUALITY", "DATA_QUALITY_HISTORY", "WARN_DESIGN_ONLY", "needs read_first lineage capture"),
        ("SOURCE", "V19_REPLAY_CALENDAR", "CALENDAR", "WARN_DESIGN_ONLY", "placeholder design only"),
    ]
    for kind, name, itype, rs, note in source_rows:
        idx += 1
        input_rows.append(
            {
                "input_id": f"INP_{idx:04d}",
                "input_type": itype,
                "feature_id": "",
                "feature_name": name,
                "source_module_guess": name,
                "source_category": kind,
                "feature_role": "DATA_QUALITY_GATE",
                "required_for_replay_v1": "TRUE",
                "required_for_evidence_v1": "TRUE" if itype != "CALENDAR" else "FALSE",
                "allowed_by_v19_2_contract": "TRUE",
                "required_keys": "ticker|as_of_date",
                "required_time_fields": "as_of_date",
                "required_as_of_logic": "source_snapshot_time<=as_of_cutoff",
                "required_history_depth": "252d",
                "reconstruction_method": "historical_rebuild_required",
                "no_future_data_rule": "strict_as_of_filter",
                "fallback_if_missing": "block_replay_and_log",
                "dry_run_check": "source_history_exists",
                "readiness_status": rs,
                "blocking_issue": "HISTORICAL_SOURCE_NOT_REBUILT",
                "notes": note,
            }
        )

    output_rows = [
        ("replay_as_of_snapshot_later", "as-of replay snapshot", "FALSE", "FALSE", "V19.4", "ticker|as_of_date", "ticker,as_of_date,source_state", "forward_return,evidence_metric,dynamic_weight,simulated_decision", "strict_as_of_filter"),
        ("replay_feature_matrix_later", "feature matrix for replay", "FALSE", "FALSE", "V19.4", "ticker|as_of_date|feature_name", "ticker,as_of_date,feature_name,feature_value", "forward_return,equity_curve", "strict_as_of_filter"),
        ("replay_universe_snapshot_later", "point-in-time universe snapshot", "FALSE", "FALSE", "V19.4", "ticker|as_of_date", "ticker,as_of_date,rank_snapshot", "future_rank", "snapshot_archive_required"),
        ("replay_signal_snapshot_later", "point-in-time signal snapshot", "FALSE", "FALSE", "V19.4", "ticker|as_of_date|signal_name", "ticker,as_of_date,signal_name,signal_state", "future_signal", "signal_date<=as_of"),
        ("replay_source_availability_later", "source availability log", "FALSE", "FALSE", "V19.4", "source_module|as_of_date", "source_module,as_of_date,status", "future_source_state", "as_of_source_guard"),
        ("replay_exclusion_log_later", "exclusion reasons", "FALSE", "FALSE", "V19.4", "ticker|as_of_date|feature_name", "ticker,as_of_date,reason_code", "none", "block_if_missing_history"),
        ("replay_validation_log_later", "validation checks", "FALSE", "FALSE", "V19.4", "check_id|as_of_date", "check_id,as_of_date,status", "none", "strict_preflight"),
        ("replay_forward_return_later", "future forward-return calc", "FALSE", "FALSE", "V19.5", "ticker|as_of_date|horizon", "ticker,as_of_date,horizon,forward_return", "none", "must_separate_from_v19_3"),
        ("replay_factor_evidence_later", "factor evidence outputs", "FALSE", "FALSE", "V19.5", "feature_name|window|as_of_date", "feature_name,window,as_of_date,evidence", "none", "needs_replay_results"),
        ("replay_dynamic_weight_later", "dynamic weighting research", "FALSE", "FALSE", "V19.6+", "as_of_date|feature_name", "as_of_date,feature_name,weight_shadow", "official_weight", "blocked_in_v19_3"),
        ("replay_simulated_decision_later", "simulated buy/sell decision", "FALSE", "FALSE", "V19.6+", "ticker|as_of_date|simulation_id", "ticker,as_of_date,simulation_id,decision_state", "official_recommendation", "blocked_in_v19_3"),
    ]

    output_contract_rows = []
    for name, purpose, created, allowed, earliest, pk, req_cols, forb_cols, rule in output_rows:
        output_contract_rows.append(
            {
                "output_name": name,
                "purpose": purpose,
                "created_in_v19_3": created,
                "allowed_in_v19_3": allowed,
                "earliest_allowed_patch": earliest,
                "primary_key": pk,
                "required_columns": req_cols,
                "forbidden_columns_in_v19_3": forb_cols,
                "no_future_data_rule": rule,
                "notes": "",
            }
        )

    guard_rows = [
        ("GRD_001", "AS_OF_DATE_MAX_FILTER", "all_features", "feature_time<=as_of_date", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "where feature_time > as_of_date"),
        ("GRD_002", "VENDOR_TIMESTAMP_REQUIRED_LATER", "vendor_data", "vendor timestamp mandatory for replay execution", "WARN", "FALSE", "TRUE", "TRUE", "TRUE", "check vendor_timestamp is not null"),
        ("GRD_003", "PUBLICATION_LAG_REQUIRED_FOR_FUNDAMENTALS", "fundamental/event", "publication lag model required", "WARN", "TRUE", "TRUE", "TRUE", "TRUE", "check publication_time+lag <= as_of"),
        ("GRD_004", "CURRENT_SNAPSHOT_BLOCK", "snapshot_only", "block snapshot-only features", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "blocked_reason snapshot_only"),
        ("GRD_005", "DELISTED_AND_SURVIVORSHIP_WARNING", "universe", "warn on survivorship bias", "WARN", "FALSE", "TRUE", "TRUE", "TRUE", "check delisted coverage"),
        ("GRD_006", "SIGNAL_DATE_NOT_AFTER_AS_OF", "signals", "signal_date must not exceed as_of", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "where signal_date > as_of_date"),
        ("GRD_007", "PRICE_HISTORY_ENTRY_DATE_CHECK", "prices", "entry date must exist in history", "WARN", "TRUE", "TRUE", "TRUE", "TRUE", "join failure count"),
        ("GRD_008", "FORWARD_RETURN_SEPARATION", "forward_return", "forward return forbidden in v19.3", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "if any forward_return column created"),
        ("GRD_009", "FEATURE_REBUILD_REQUIRED_BLOCK", "rebuild_required", "block unrebuilt required features", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "requires_historical_rebuild true"),
        ("GRD_010", "UNKNOWN_FEATURE_BLOCK", "unknown_features", "block UNKNOWN_REVIEW_REQUIRED", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "feature_role unknown"),
        ("GRD_011", "DYNAMIC_WEIGHT_BLOCK_IN_V19_3", "dynamic_weight", "dynamic weighting forbidden", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "any dynamic_weight output"),
        ("GRD_012", "SIMULATED_BUY_SELL_BLOCK_IN_V19_3", "simulated_decision", "simulated buy/sell forbidden", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "any simulated decision output"),
        ("GRD_013", "OFFICIAL_ACTION_BLOCK", "official_actions", "official recommendation forbidden", "FAIL", "TRUE", "TRUE", "TRUE", "TRUE", "official_buy_sell true"),
        ("GRD_014", "MANUAL_OVERRIDE_LOG_REQUIRED_LATER", "overrides", "manual override audit log required later", "WARN", "FALSE", "TRUE", "TRUE", "TRUE", "check override log"),
    ]
    guardrail_rows = []
    for gid, gname, applies, desc, vio, br, be, bd, bs, hint in guard_rows:
        guardrail_rows.append(
            {
                "guardrail_id": gid,
                "guardrail_name": gname,
                "applies_to": applies,
                "rule_description": desc,
                "violation_status_if_failed": vio,
                "blocks_replay": br,
                "blocks_evidence": be,
                "blocks_dynamic_weighting": bd,
                "blocks_simulated_buy_sell": bs,
                "validation_query_hint": hint,
                "notes": "",
            }
        )

    replay_src_rows = []
    sid = 0
    for rr in rebuild_rows:
        sid += 1
        grp = clean(rr.get("rebuild_group"))
        leakage = clean(rr.get("leakage_risk")).upper()
        ready = "WARN"
        blocking = "HISTORICAL_REBUILD_PENDING"
        if clean(rr.get("feature_count")) == "0":
            ready = "NOT_APPLICABLE_DESIGN_ONLY"
            blocking = "NONE"
        replay_src_rows.append(
            {
                "source_requirement_id": f"SREQ_{sid:03d}",
                "rebuild_group": grp,
                "required_for_v19_4_dry_run": "TRUE",
                "required_for_v19_5_evidence": "TRUE",
                "required_historical_table": clean(rr.get("expected_output_table")) or "feature_values_daily",
                "required_snapshot_archive": "TRUE",
                "required_date_column": "as_of_date",
                "required_ticker_column": "ticker",
                "required_as_of_column": "as_of_date",
                "required_vendor_timestamp": "TRUE" if grp in {"OPTIONS_RISK_HISTORY", "RISK_EVENT_HISTORY"} else "FALSE",
                "required_publication_lag_model": "TRUE" if grp in {"RISK_EVENT_HISTORY"} else "FALSE",
                "current_readiness": ready,
                "blocking_issue": blocking,
                "proposed_fix_or_rebuild": clean(rr.get("proposed_method")),
                "notes": f"leakage_risk={leakage}",
            }
        )

    # add module/category source rows
    extra = Counter((clean(x.get("source_module_guess")), clean(x.get("source_category"))) for x in source_req_rows)
    for (mod, cat), _ in sorted(extra.items()):
        sid += 1
        replay_src_rows.append(
            {
                "source_requirement_id": f"SREQ_{sid:03d}",
                "rebuild_group": f"{cat}::{mod}",
                "required_for_v19_4_dry_run": "TRUE",
                "required_for_v19_5_evidence": "TRUE",
                "required_historical_table": "feature_values_daily",
                "required_snapshot_archive": clean(next((x.get("needs_snapshot_archive") for x in source_req_rows if clean(x.get("source_module_guess")) == mod and clean(x.get("source_category")) == cat), "TRUE")),
                "required_date_column": clean(next((x.get("required_date_column") for x in source_req_rows if clean(x.get("source_module_guess")) == mod and clean(x.get("source_category")) == cat), "as_of_date")),
                "required_ticker_column": clean(next((x.get("required_ticker_column") for x in source_req_rows if clean(x.get("source_module_guess")) == mod and clean(x.get("source_category")) == cat), "ticker")),
                "required_as_of_column": clean(next((x.get("required_as_of_column") for x in source_req_rows if clean(x.get("source_module_guess")) == mod and clean(x.get("source_category")) == cat), "as_of_date")),
                "required_vendor_timestamp": clean(next((x.get("needs_raw_vendor_timestamp") for x in source_req_rows if clean(x.get("source_module_guess")) == mod and clean(x.get("source_category")) == cat), "FALSE")),
                "required_publication_lag_model": clean(next((x.get("needs_publication_lag_model") for x in source_req_rows if clean(x.get("source_module_guess")) == mod and clean(x.get("source_category")) == cat), "FALSE")),
                "current_readiness": "WARN",
                "blocking_issue": "HISTORICAL_SOURCE_CONTRACT_PENDING",
                "proposed_fix_or_rebuild": "build_point_in_time_archive",
                "notes": "",
            }
        )

    dry_checks = [
        ("CHK_001", "V19_2_CONTRACT_FOUND", "PASS" if c_status == "OK" else "FAIL", "TRUE", "TRUE", f"rows={len(contract_rows)}", "none"),
        ("CHK_002", "ALLOWED_REPLAY_FEATURES_FOUND", "PASS" if any(clean(x.get("allowed_for_historical_replay_v1")) == "TRUE" for x in contract_rows) else "WARN", "TRUE", "TRUE", "", "review allowed set"),
        ("CHK_003", "ALLOWED_EVIDENCE_FEATURES_FOUND", "PASS" if any(clean(x.get("allowed_for_factor_evidence_v1")) == "TRUE" for x in contract_rows) else "WARN", "FALSE", "TRUE", "", "review evidence set"),
        ("CHK_004", "DYNAMIC_WEIGHTING_DISABLED", "PASS", "FALSE", "TRUE", "v19.2 count=0", "keep blocked"),
        ("CHK_005", "SIMULATED_BUY_SELL_DISABLED", "PASS", "FALSE", "TRUE", "v19.2 count=0", "keep blocked"),
        ("CHK_006", "CURRENT_SNAPSHOT_BLOCKED", "PASS" if any(clean(x.get("blocked_reason")) == "CURRENT_SNAPSHOT_ONLY_REQUIRES_HISTORICAL_REBUILD" for x in contract_rows) else "WARN", "TRUE", "TRUE", "", "rebuild snapshots"),
        ("CHK_007", "UNKNOWN_FEATURES_BLOCKED", "PASS" if any(clean(x.get("blocked_reason")) == "UNKNOWN_FEATURE_REQUIRES_MANUAL_REVIEW" for x in contract_rows) else "WARN", "TRUE", "TRUE", "", "manual triage"),
        ("CHK_008", "PRICE_HISTORY_REQUIRED", "WARN", "TRUE", "TRUE", "contract only", "build history"),
        ("CHK_009", "TRADING_CALENDAR_REQUIRED", "WARN", "TRUE", "TRUE", "calendar design only", "add trading calendar"),
        ("CHK_010", "UNIVERSE_HISTORY_REQUIRED", "WARN", "TRUE", "TRUE", "needs archive", "archive daily universe"),
        ("CHK_011", "TOP20_HISTORY_REQUIRED", "WARN", "TRUE", "TRUE", "needs archive", "archive top20"),
        ("CHK_012", "RANKED_HISTORY_REQUIRED", "WARN", "TRUE", "TRUE", "needs archive", "archive ranked"),
        ("CHK_013", "SIGNAL_HISTORY_REQUIRED", "WARN", "TRUE", "TRUE", "needs history", "archive signal matrices"),
        ("CHK_014", "RISK_HISTORY_REQUIRED", "WARN", "TRUE", "TRUE", "needs event/options history", "build risk history"),
        ("CHK_015", "SOURCE_QUALITY_HISTORY_REQUIRED", "WARN", "TRUE", "TRUE", "needs read_first lineage", "capture source quality"),
        ("CHK_016", "FORWARD_RETURN_DISABLED_IN_V19_3", "PASS", "FALSE", "TRUE", "design-only", "keep disabled"),
        ("CHK_017", "BACKTEST_RESULTS_DISABLED_IN_V19_3", "PASS", "FALSE", "TRUE", "design-only", "keep disabled"),
    ]
    dry_rows = []
    for cid, name, status, b4, b5, ev, action in dry_checks:
        dry_rows.append(
            {
                "check_id": cid,
                "check_name": name,
                "status": status,
                "blocking_for_v19_4_dry_run": b4,
                "blocking_for_v19_5_evidence": b5,
                "evidence": ev,
                "required_next_action": action,
                "notes": "",
            }
        )

    write_csv(
        root / OUT_CAL,
        cal_rows,
        [
            "calendar_id", "sampling_method", "intended_use", "date_selection_rule",
            "minimum_history_required_before_as_of", "forward_window_placeholders",
            "requires_trading_calendar", "requires_price_history", "requires_market_regime_labels",
            "deterministic_seed_required", "enabled_for_v19_4_dry_run", "enabled_for_v19_5_evidence", "notes",
        ],
    )
    write_csv(
        root / OUT_INPUT,
        input_rows,
        [
            "input_id", "input_type", "feature_id", "feature_name", "source_module_guess", "source_category",
            "feature_role", "required_for_replay_v1", "required_for_evidence_v1", "allowed_by_v19_2_contract",
            "required_keys", "required_time_fields", "required_as_of_logic", "required_history_depth",
            "reconstruction_method", "no_future_data_rule", "fallback_if_missing", "dry_run_check",
            "readiness_status", "blocking_issue", "notes",
        ],
    )
    write_csv(
        root / OUT_OUTPUT,
        output_contract_rows,
        [
            "output_name", "purpose", "created_in_v19_3", "allowed_in_v19_3", "earliest_allowed_patch",
            "primary_key", "required_columns", "forbidden_columns_in_v19_3", "no_future_data_rule", "notes",
        ],
    )
    write_csv(
        root / OUT_GUARD,
        guardrail_rows,
        [
            "guardrail_id", "guardrail_name", "applies_to", "rule_description", "violation_status_if_failed",
            "blocks_replay", "blocks_evidence", "blocks_dynamic_weighting", "blocks_simulated_buy_sell",
            "validation_query_hint", "notes",
        ],
    )
    write_csv(
        root / OUT_SRC,
        replay_src_rows,
        [
            "source_requirement_id", "rebuild_group", "required_for_v19_4_dry_run", "required_for_v19_5_evidence",
            "required_historical_table", "required_snapshot_archive", "required_date_column", "required_ticker_column",
            "required_as_of_column", "required_vendor_timestamp", "required_publication_lag_model",
            "current_readiness", "blocking_issue", "proposed_fix_or_rebuild", "notes",
        ],
    )
    write_csv(
        root / OUT_DRY,
        dry_rows,
        [
            "check_id", "check_name", "status", "blocking_for_v19_4_dry_run", "blocking_for_v19_5_evidence",
            "evidence", "required_next_action", "notes",
        ],
    )

    pass_count = sum(1 for x in dry_rows if x["status"] == "PASS")
    warn_count = sum(1 for x in dry_rows if x["status"] == "WARN")
    fail_count = sum(1 for x in dry_rows if x["status"] == "FAIL")

    allow_replay = sum(1 for x in contract_rows if clean(x.get("allowed_for_historical_replay_v1")) == "TRUE")
    allow_evidence = sum(1 for x in contract_rows if clean(x.get("allowed_for_factor_evidence_v1")) == "TRUE")

    summary_rows = [
        {"metric": "total_contract_features", "value": str(len(contract_rows))},
        {"metric": "allowed_replay_features_from_v19_2", "value": str(allow_replay)},
        {"metric": "allowed_evidence_features_from_v19_2", "value": str(allow_evidence)},
        {"metric": "replay_input_contract_rows", "value": str(len(input_rows))},
        {"metric": "replay_output_contract_rows", "value": str(len(output_contract_rows))},
        {"metric": "guardrail_count", "value": str(len(guardrail_rows))},
        {"metric": "source_requirement_rows", "value": str(len(replay_src_rows))},
        {"metric": "dry_run_readiness_checks", "value": str(len(dry_rows))},
        {"metric": "dry_run_pass_count", "value": str(pass_count)},
        {"metric": "dry_run_warn_count", "value": str(warn_count)},
        {"metric": "dry_run_fail_count", "value": str(fail_count)},
        {"metric": "design_only", "value": "TRUE"},
        {"metric": "replay_engine_created", "value": "FALSE"},
        {"metric": "replay_results_created", "value": "FALSE"},
        {"metric": "forward_returns_created", "value": "FALSE"},
        {"metric": "factor_evidence_created", "value": "FALSE"},
        {"metric": "dynamic_weights_created", "value": "FALSE"},
        {"metric": "simulated_buy_sell_created", "value": "FALSE"},
        {"metric": "official_buy_sell_created", "value": "FALSE"},
        {"metric": "trading_enabled", "value": "FALSE"},
        {"metric": "next_recommended_step", "value": "V19.4_HISTORICAL_REPLAY_DRY_RUN"},
    ]
    write_csv(root / OUT_SUM, summary_rows, ["metric", "value"])

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    action_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]

    if not (top_ok and ranked_ok and action_ok):
        status = "FAIL"
    elif fail_count > 0:
        status = "FAIL"
    elif warn_count > 0:
        status = "WARN"
    else:
        status = "PASS"

    report = "\n".join(
        [
            "# V19.3 历史重放引擎设计报告",
            "",
            "## 1) V19.3目标",
            "- 本补丁仅定义历史重放设计契约，不执行重放、不生成结果。",
            "",
            "## 2) V19.2已验证内容",
            f"- V19.2状态: `{clean(rf2.get('STATUS'))}`",
            f"- 允许重放特征: `{allow_replay}`，允许证据特征: `{allow_evidence}`",
            "",
            "## 3) 为什么要单独设计层",
            "- 历史重放需要严格as-of与无未来数据防护，不能直接用当前快照。",
            "",
            "## 4) 重放日历设计",
            "- 已输出多种采样方法，均为PLACEHOLDER_DESIGN_ONLY。",
            "",
            "## 5) 重放输入契约",
            "- 仅纳入V19.2允许重放/证据字段，并补充源级需求行。",
            "",
            "## 6) 重放输出契约",
            "- 仅定义future输出；V19.3不创建任何重放结果/forward/evidence/dynamic/simulated输出。",
            "",
            "## 7) 无未来数据护栏",
            f"- 护栏数量: `{len(guardrail_rows)}`，覆盖as-of过滤、快照阻断、未知字段阻断。",
            "",
            "## 8) Dry-run就绪状态",
            f"- PASS: `{pass_count}` / WARN: `{warn_count}` / FAIL: `{fail_count}`",
            "",
            "## 9) 当前阻塞项",
            "- 历史重建与源历史归档尚未完成，因此仅可进入dry-run设计准备。",
            "",
            "## 10) 安全声明",
            "- 未创建重放结果。",
            "- 未创建forward returns。",
            "- 未创建factor evidence。",
            "- 未创建dynamic weight。",
            "- 未创建simulated buy/sell。",
            "- 未创建官方推荐。",
            "- 未启用交易执行。",
            "",
            "## 11) 下一步",
            "- `V19.4_HISTORICAL_REPLAY_DRY_RUN`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf_lines = [
        f"STATUS: {status}",
        "PATCH_VERSION: V19.3",
        "PATCH_NAME: HISTORICAL_REPLAY_ENGINE_DESIGN",
        "REPORTING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "REPLAY_ENGINE_CREATED: FALSE",
        "REPLAY_RESULTS_CREATED: FALSE",
        "FORWARD_RETURNS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "DYNAMIC_WEIGHTS_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_WEIGHTS_CHANGED: FALSE",
        "TRADING_EXECUTION_ALLOWED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "PORTFOLIO_BACKTEST_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        f"V19_2_READ_FIRST_FOUND: {bool_text(bool(rf2))}",
        f"V19_2_STATUS: {clean(rf2.get('STATUS')) or 'MISSING'}",
        f"V19_2_CONTRACT_FOUND: {bool_text(c_status == 'OK')}",
        f"V19_2_CONTRACT_ROWS: {len(contract_rows)}",
        f"ALLOWED_REPLAY_FEATURES_FROM_V19_2: {allow_replay}",
        f"ALLOWED_EVIDENCE_FEATURES_FROM_V19_2: {allow_evidence}",
        "REPLAY_CALENDAR_DESIGN_WRITTEN: TRUE",
        "REPLAY_INPUT_CONTRACT_WRITTEN: TRUE",
        "REPLAY_OUTPUT_CONTRACT_WRITTEN: TRUE",
        "NO_FUTURE_DATA_GUARDRAILS_WRITTEN: TRUE",
        "REPLAY_SOURCE_REQUIREMENTS_WRITTEN: TRUE",
        "REPLAY_DRY_RUN_READINESS_WRITTEN: TRUE",
        "REPLAY_ENGINE_READINESS_SUMMARY_WRITTEN: TRUE",
        f"DRY_RUN_PASS_COUNT: {pass_count}",
        f"DRY_RUN_WARN_COUNT: {warn_count}",
        f"DRY_RUN_FAIL_COUNT: {fail_count}",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {bool_text(top_ok)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_UNCHANGED: {bool_text(action_ok)}",
        "NEXT_RECOMMENDED_STEP: V19.4_HISTORICAL_REPLAY_DRY_RUN",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"DRY_RUN_PASS: {pass_count}")
    print(f"DRY_RUN_WARN: {warn_count}")
    print(f"DRY_RUN_FAIL: {fail_count}")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(action_ok)}")

    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.3 historical replay engine design (reporting-only)")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())

