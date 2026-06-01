from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.2"
PATCH_NAME = "POINT_IN_TIME_FEATURE_STORE_DESIGN"

OUT_CONTRACT = "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv"
OUT_SCHEMA = "outputs/v19/feature_store/V19_2_FEATURE_STORE_SCHEMA.csv"
OUT_SOURCE_REQ = "outputs/v19/feature_store/V19_2_FEATURE_SOURCE_REQUIREMENTS.csv"
OUT_REBUILD = "outputs/v19/feature_store/V19_2_FEATURE_REBUILD_PLAN.csv"
OUT_READINESS = "outputs/v19/feature_store/V19_2_FEATURE_STORE_READINESS_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_2_POINT_IN_TIME_FEATURE_STORE_DESIGN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_POINT_IN_TIME_FEATURE_STORE_DESIGN_REPORT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_2_READ_FIRST.txt"

REQ_V19 = [
    "outputs/v19/ops/V19_0_READ_FIRST.txt",
    "outputs/v19/registry/V19_0_ACTIVE_SOURCE_REGISTRY.csv",
    "outputs/v19/registry/V19_1_UNIVERSAL_FACTOR_REGISTRY.csv",
    "outputs/v19/registry/V19_1_POINT_IN_TIME_READINESS_SUMMARY.csv",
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


def parse_bool(v: object) -> bool:
    return clean(v).upper() in {"TRUE", "1", "YES", "Y"}


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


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


def table_for_role(role: str) -> str:
    r = role.upper()
    if r in {"ALPHA_CANDIDATE", "TIMING_SIGNAL", "RISK_FEATURE", "DATA_QUALITY_GATE"}:
        return "feature_values_daily"
    if r in {"OUTPUT_ACTION_STATE", "EXIT_SIGNAL_CANDIDATE", "POSITION_SCALER_CANDIDATE"}:
        return "signal_events_daily"
    if r in {"DATE_FIELD", "IDENTIFIER"}:
        return "ticker_universe_daily"
    if r == "AUDIT_ONLY":
        return "source_availability_daily"
    return "feature_values_event"


def grain_for_role(role: str) -> str:
    r = role.upper()
    if r in {"DATE_FIELD", "IDENTIFIER"}:
        return "ticker_daily"
    if r in {"OUTPUT_ACTION_STATE", "EXIT_SIGNAL_CANDIDATE", "POSITION_SCALER_CANDIDATE"}:
        return "ticker_event"
    return "ticker_asof_daily"


def run(root: Path) -> int:
    missing = []
    req_paths: dict[str, Path] = {}
    for rel in REQ_V19:
        p = root / rel
        if not p.exists():
            missing.append(rel)
        else:
            req_paths[rel] = p

    if missing:
        raise RuntimeError(f"Missing required V19.0 inputs: {', '.join(missing)}")

    reg_rows, reg_fields, reg_status = read_csv(req_paths["outputs/v19/registry/V19_1_UNIVERSAL_FACTOR_REGISTRY.csv"])
    if reg_status != "OK" or not reg_rows:
        raise RuntimeError("Universal factor registry missing/unreadable.")

    v19_rf = read_kv(req_paths["outputs/v19/ops/V19_0_READ_FIRST.txt"])
    v19_status = clean(v19_rf.get("STATUS"))

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    contract_rows: list[dict[str, object]] = []
    source_req_acc: dict[tuple[str, str], dict[str, object]] = {}
    rebuild_groups = {
        "CURRENT_TOP20_HISTORY": {"cats": {"CURRENT_TOP20"}, "method": "archive_daily_current_top20", "dep": "ticker+as_of snapshot"},
        "CURRENT_RANKED_HISTORY": {"cats": {"CURRENT_RANKED"}, "method": "archive_daily_current_ranked", "dep": "ticker+as_of snapshot"},
        "TECHNICAL_TIMING_HISTORY": {"cats": {"TECHNICAL_TIMING"}, "method": "recompute_from_price_history", "dep": "price cache + as_of"},
        "STRATEGY_SIGNAL_HISTORY": {"cats": {"STRATEGY_RESEARCH", "SIGNAL_BACKTEST"}, "method": "persist_signal_matrix_daily", "dep": "strategy run logs"},
        "RISK_EVENT_HISTORY": {"cats": {"EVENT_RISK"}, "method": "event timestamp normalization", "dep": "event_time + publish_lag"},
        "OPTIONS_RISK_HISTORY": {"cats": {"OPTIONS_RISK"}, "method": "options snapshot archive", "dep": "vendor timestamp"},
        "ACTION_STATE_HISTORY": {"cats": {"ACTION_PACKET", "OPS_READ_FIRST"}, "method": "read-only action state snapshots", "dep": "daily artifact capture"},
        "SOURCE_QUALITY_HISTORY": {"cats": {"SEALED_BASELINE", "OPS_READ_FIRST", "READ_CENTER_REPORT", "BACKTEST_READINESS"}, "method": "source gate history rollup", "dep": "read_first log lineage"},
        "DECISION_MATRIX_HISTORY": {"cats": {"DECISION_MATRIX"}, "method": "decision state archive", "dep": "ticker+as_of decision snapshots"},
        "POSITION_PORTFOLIO_HISTORY": {"cats": {"POSITION_PORTFOLIO_MATRIX", "EXIT_MATRIX"}, "method": "position-context simulation ledger", "dep": "sim/real position feed"},
        "UNKNOWN_REVIEW_REQUIRED_BUCKET": {"cats": {"UNKNOWN"}, "method": "manual triage then map role", "dep": "feature owner review"},
    }
    rebuild_count_by_group: Counter[str] = Counter()

    for r in reg_rows:
        feature_name = clean(r.get("feature_name"))
        role = clean(r.get("feature_role")) or "UNKNOWN_REVIEW_REQUIRED"
        source_cat = clean(r.get("source_category")) or "UNKNOWN"
        source_mod = clean(r.get("source_module_guess")) or "UNKNOWN"
        pit_ready = parse_bool(r.get("point_in_time_ready_now"))
        req_rebuild = parse_bool(r.get("requires_historical_rebuild"))
        req_asof = parse_bool(r.get("requires_as_of_date"))
        leakage = clean(r.get("future_leakage_risk")).upper() or "UNKNOWN"
        audit_only = parse_bool(r.get("audit_only"))

        is_unknown = role == "UNKNOWN_REVIEW_REQUIRED"
        snapshot_only = req_rebuild and not pit_ready
        unsafe_word = any(x in feature_name.lower() for x in ["buy", "sell", "order", "broker", "trading", "position", "portfolio", "weight"])
        dynamic_block = True
        sim_block = True

        allow_replay = (
            pit_ready
            and not req_rebuild
            and role not in {"AUDIT_ONLY", "UNKNOWN_REVIEW_REQUIRED", "OUTPUT_ACTION_STATE"}
            and not unsafe_word
        )
        allow_evidence = (
            allow_replay
            and not audit_only
            and leakage != "HIGH"
            and (not req_asof or pit_ready)
        )

        blocked_reason = "NONE"
        if dynamic_block:
            blocked_reason = "V19_2_DESIGN_ONLY_DYNAMIC_BLOCK"
        if sim_block:
            blocked_reason = "V19_2_DESIGN_ONLY_SIM_BLOCK"
        if is_unknown:
            blocked_reason = "UNKNOWN_FEATURE_REQUIRES_MANUAL_REVIEW"
            allow_replay = False
            allow_evidence = False
        elif unsafe_word:
            blocked_reason = "ACTION_OR_POSITION_FIELD_BLOCKED_IN_V19_2"
            allow_replay = False
            allow_evidence = False
        elif snapshot_only:
            blocked_reason = "CURRENT_SNAPSHOT_ONLY_REQUIRES_HISTORICAL_REBUILD"
            allow_replay = False
            allow_evidence = False
        elif leakage == "HIGH":
            blocked_reason = "HIGH_FUTURE_LEAKAGE_RISK"
            allow_evidence = False

        if not pit_ready and blocked_reason == "NONE":
            blocked_reason = "POINT_IN_TIME_NOT_READY"
            allow_replay = False
            allow_evidence = False

        priority = "P0" if allow_replay else ("P1" if role in {"ALPHA_CANDIDATE", "TIMING_SIGNAL", "RISK_FEATURE"} else "P2")
        table = table_for_role(role)
        grain = grain_for_role(role)

        contract_rows.append(
            {
                "feature_id": clean(r.get("feature_id")),
                "feature_name": feature_name,
                "source_module_guess": source_mod,
                "source_category": source_cat,
                "feature_role": role,
                "observed_dtype": clean(r.get("observed_dtype")),
                "proposed_feature_store_table": table,
                "proposed_primary_key": "ticker|as_of_date|feature_name",
                "required_keys": "ticker|as_of_date|feature_name",
                "required_time_fields": "as_of_date",
                "required_value_fields": "feature_value",
                "point_in_time_requirement": clean(r.get("point_in_time_requirement")),
                "point_in_time_ready_now": bool_text(pit_ready),
                "requires_historical_rebuild": bool_text(req_rebuild),
                "requires_as_of_date": bool_text(req_asof),
                "future_leakage_risk": leakage,
                "allowed_for_historical_replay_v1": bool_text(allow_replay),
                "allowed_for_factor_evidence_v1": bool_text(allow_evidence),
                "allowed_for_dynamic_weighting_v1": "FALSE",
                "allowed_for_simulated_buy_sell_v1": "FALSE",
                "blocked_reason": blocked_reason,
                "rebuild_priority": priority,
                "recommended_storage_grain": grain,
                "notes": "",
            }
        )

        key = (source_mod, source_cat)
        if key not in source_req_acc:
            source_req_acc[key] = {
                "source_module_guess": source_mod,
                "source_category": source_cat,
                "required_for_feature_store_v1": "FALSE",
                "required_historical_files": "YES",
                "required_date_column": "as_of_date_or_signal_date",
                "required_ticker_column": "ticker",
                "required_as_of_column": "as_of_date",
                "needs_snapshot_archive": "TRUE" if snapshot_only else "FALSE",
                "needs_daily_recompute": "TRUE" if source_cat in {"TECHNICAL_TIMING", "STRATEGY_RESEARCH"} else "FALSE",
                "needs_raw_vendor_timestamp": "TRUE" if source_cat in {"OPTIONS_RISK", "EVENT_RISK"} else "FALSE",
                "needs_event_timestamp": "TRUE" if source_cat in {"EVENT_RISK", "SIGNAL_BACKTEST"} else "FALSE",
                "needs_publication_lag_model": "TRUE" if source_cat in {"EVENT_RISK", "OPTIONS_RISK"} else "FALSE",
                "readiness_status": "PARTIAL",
                "blocking_issue": "",
                "notes": "",
                "_allow_replay_any": False,
                "_blocked": 0,
                "_total": 0,
            }
        source_req_acc[key]["_total"] += 1
        if allow_replay:
            source_req_acc[key]["_allow_replay_any"] = True
            source_req_acc[key]["required_for_feature_store_v1"] = "TRUE"
        if blocked_reason != "NONE":
            source_req_acc[key]["_blocked"] += 1

        assigned = False
        for grp, meta in rebuild_groups.items():
            if source_cat in meta["cats"]:
                rebuild_count_by_group[grp] += 1
                assigned = True
                break
        if not assigned:
            rebuild_count_by_group["UNKNOWN_REVIEW_REQUIRED_BUCKET"] += 1

    source_req_rows = []
    for _, row in sorted(source_req_acc.items(), key=lambda x: (x[0][1], x[0][0])):
        if row["_blocked"] == row["_total"]:
            row["readiness_status"] = "NOT_READY"
            row["blocking_issue"] = "ALL_FEATURES_BLOCKED_OR_REQUIRE_REBUILD"
        elif row["_allow_replay_any"]:
            row["readiness_status"] = "READY_FOR_RESEARCH"
            row["blocking_issue"] = "NONE"
        else:
            row["readiness_status"] = "PARTIAL"
            row["blocking_issue"] = "POINT_IN_TIME_GAPS"
        row.pop("_allow_replay_any", None)
        row.pop("_blocked", None)
        row.pop("_total", None)
        source_req_rows.append(row)

    schema_rows = [
        {
            "table_name": "feature_values_daily",
            "purpose": "daily factor/signal/risk values at as_of",
            "primary_key": "ticker|as_of_date|feature_name",
            "required_columns": "ticker,as_of_date,feature_name,feature_value,source_module",
            "optional_columns": "raw_timestamp,ingest_time,quality_flag",
            "allowed_feature_roles": "ALPHA_CANDIDATE|TIMING_SIGNAL|RISK_FEATURE|DATA_QUALITY_GATE",
            "point_in_time_rule": "value must be known on or before as_of_date close",
            "future_leakage_guard": "reject if publication_time > as_of_cutoff",
            "used_in_v19_2": "TRUE",
            "used_later": "TRUE",
            "notes": "",
        },
        {
            "table_name": "feature_values_event",
            "purpose": "event timestamped features",
            "primary_key": "ticker|event_time|feature_name",
            "required_columns": "ticker,event_time,as_of_date,feature_name,feature_value",
            "optional_columns": "publication_time,lag_model",
            "allowed_feature_roles": "RISK_FEATURE|DATA_QUALITY_GATE|TIMING_SIGNAL",
            "point_in_time_rule": "event_time/publication_time alignment required",
            "future_leakage_guard": "enforce lag model",
            "used_in_v19_2": "TRUE",
            "used_later": "TRUE",
            "notes": "",
        },
        {
            "table_name": "source_availability_daily",
            "purpose": "source gate/availability flags",
            "primary_key": "source_module|as_of_date",
            "required_columns": "source_module,as_of_date,status",
            "optional_columns": "reason,blocking_issue",
            "allowed_feature_roles": "AUDIT_ONLY|DATA_QUALITY_GATE",
            "point_in_time_rule": "status snapshot by day",
            "future_leakage_guard": "no future status backfill in replay",
            "used_in_v19_2": "TRUE",
            "used_later": "TRUE",
            "notes": "",
        },
        {
            "table_name": "ticker_universe_daily",
            "purpose": "point-in-time tradable universe snapshot",
            "primary_key": "ticker|as_of_date",
            "required_columns": "ticker,as_of_date,universe_flag",
            "optional_columns": "rank,composite_score",
            "allowed_feature_roles": "IDENTIFIER|DATE_FIELD|ALPHA_CANDIDATE",
            "point_in_time_rule": "snapshot must be archived daily",
            "future_leakage_guard": "no reuse of future ranks",
            "used_in_v19_2": "TRUE",
            "used_later": "TRUE",
            "notes": "",
        },
        {
            "table_name": "signal_events_daily",
            "purpose": "research decision/exit/position state events",
            "primary_key": "ticker|as_of_date|state_name",
            "required_columns": "ticker,as_of_date,state_name,state_value",
            "optional_columns": "confidence,reason",
            "allowed_feature_roles": "OUTPUT_ACTION_STATE|EXIT_SIGNAL_CANDIDATE|POSITION_SCALER_CANDIDATE",
            "point_in_time_rule": "research-only states",
            "future_leakage_guard": "not executable, no live permission",
            "used_in_v19_2": "TRUE",
            "used_later": "TRUE",
            "notes": "",
        },
        {
            "table_name": "risk_flags_daily",
            "purpose": "risk and data-quality flags",
            "primary_key": "ticker|as_of_date|risk_name",
            "required_columns": "ticker,as_of_date,risk_name,risk_level",
            "optional_columns": "evidence,source_module",
            "allowed_feature_roles": "RISK_FEATURE|DATA_QUALITY_GATE",
            "point_in_time_rule": "flag evidence must be timestamp-valid",
            "future_leakage_guard": "disallow future event usage",
            "used_in_v19_2": "TRUE",
            "used_later": "TRUE",
            "notes": "",
        },
        {
            "table_name": "factor_evidence_later",
            "purpose": "future factor evidence outputs",
            "primary_key": "feature_name|as_of_date|window",
            "required_columns": "feature_name,as_of_date,window,evidence_metric",
            "optional_columns": "sample_count",
            "allowed_feature_roles": "ALPHA_CANDIDATE|TIMING_SIGNAL|RISK_FEATURE",
            "point_in_time_rule": "derived only after replay engine",
            "future_leakage_guard": "strict rolling-window cutoff",
            "used_in_v19_2": "FALSE",
            "used_later": "TRUE",
            "notes": "design only",
        },
        {
            "table_name": "dynamic_weight_later",
            "purpose": "future dynamic shadow weight research",
            "primary_key": "as_of_date|feature_name",
            "required_columns": "as_of_date,feature_name,weight_shadow",
            "optional_columns": "constraints,guardrail_status",
            "allowed_feature_roles": "ALPHA_CANDIDATE|TIMING_SIGNAL|RISK_FEATURE",
            "point_in_time_rule": "no official weight rewrite",
            "future_leakage_guard": "strict no-forward-use",
            "used_in_v19_2": "FALSE",
            "used_later": "TRUE",
            "notes": "design only",
        },
        {
            "table_name": "simulated_decision_later",
            "purpose": "future simulated buy/sell decision backtest",
            "primary_key": "ticker|as_of_date|simulation_id",
            "required_columns": "ticker,as_of_date,simulation_id,decision_state",
            "optional_columns": "entry_proxy,exit_proxy,pnl_proxy",
            "allowed_feature_roles": "OUTPUT_ACTION_STATE|TIMING_SIGNAL|RISK_FEATURE",
            "point_in_time_rule": "simulation only",
            "future_leakage_guard": "no execution permission",
            "used_in_v19_2": "FALSE",
            "used_later": "TRUE",
            "notes": "design only",
        },
    ]

    rebuild_rows = []
    for grp, meta in rebuild_groups.items():
        cnt = rebuild_count_by_group.get(grp, 0)
        rebuild_rows.append(
            {
                "rebuild_group": grp,
                "source_categories": "|".join(sorted(meta["cats"])),
                "feature_count": str(cnt),
                "rebuild_required": "TRUE",
                "priority": "P0" if grp in {"CURRENT_TOP20_HISTORY", "CURRENT_RANKED_HISTORY", "STRATEGY_SIGNAL_HISTORY"} else "P1",
                "proposed_method": meta["method"],
                "leakage_risk": "HIGH" if grp in {"UNKNOWN_REVIEW_REQUIRED_BUCKET", "RISK_EVENT_HISTORY"} else "MEDIUM",
                "dependency": meta["dep"],
                "expected_output_table": "feature_values_daily" if "HISTORY" in grp else "feature_values_event",
                "notes": "",
            }
        )

    total = len(contract_rows)
    allow_replay_cnt = sum(1 for x in contract_rows if x["allowed_for_historical_replay_v1"] == "TRUE")
    allow_evidence_cnt = sum(1 for x in contract_rows if x["allowed_for_factor_evidence_v1"] == "TRUE")
    allow_dyn_cnt = sum(1 for x in contract_rows if x["allowed_for_dynamic_weighting_v1"] == "TRUE")
    allow_sim_cnt = sum(1 for x in contract_rows if x["allowed_for_simulated_buy_sell_v1"] == "TRUE")
    blocked_snapshot_cnt = sum(1 for x in contract_rows if x["blocked_reason"] == "CURRENT_SNAPSHOT_ONLY_REQUIRES_HISTORICAL_REBUILD")
    blocked_unknown_cnt = sum(1 for x in contract_rows if x["blocked_reason"] == "UNKNOWN_FEATURE_REQUIRES_MANUAL_REVIEW")
    blocked_high_leak_cnt = sum(1 for x in contract_rows if x["blocked_reason"] == "HIGH_FUTURE_LEAKAGE_RISK")
    req_rebuild_cnt = sum(1 for x in contract_rows if x["requires_historical_rebuild"] == "TRUE")
    req_asof_cnt = sum(1 for x in contract_rows if x["requires_as_of_date"] == "TRUE")

    readiness_rows = [
        {"metric": "total_features", "value": str(total)},
        {"metric": "contract_rows", "value": str(total)},
        {"metric": "allowed_for_historical_replay_v1_count", "value": str(allow_replay_cnt)},
        {"metric": "allowed_for_factor_evidence_v1_count", "value": str(allow_evidence_cnt)},
        {"metric": "allowed_for_dynamic_weighting_v1_count", "value": str(allow_dyn_cnt)},
        {"metric": "allowed_for_simulated_buy_sell_v1_count", "value": str(allow_sim_cnt)},
        {"metric": "blocked_current_snapshot_only_count", "value": str(blocked_snapshot_cnt)},
        {"metric": "blocked_unknown_review_count", "value": str(blocked_unknown_cnt)},
        {"metric": "blocked_high_leakage_count", "value": str(blocked_high_leak_cnt)},
        {"metric": "requires_historical_rebuild_count", "value": str(req_rebuild_cnt)},
        {"metric": "requires_as_of_date_count", "value": str(req_asof_cnt)},
        {"metric": "design_only", "value": "TRUE"},
        {"metric": "backtest_results_created", "value": "FALSE"},
        {"metric": "dynamic_weights_created", "value": "FALSE"},
        {"metric": "simulated_buy_sell_created", "value": "FALSE"},
    ]

    write_csv(
        root / OUT_CONTRACT,
        contract_rows,
        [
            "feature_id", "feature_name", "source_module_guess", "source_category", "feature_role", "observed_dtype",
            "proposed_feature_store_table", "proposed_primary_key", "required_keys", "required_time_fields",
            "required_value_fields", "point_in_time_requirement", "point_in_time_ready_now", "requires_historical_rebuild",
            "requires_as_of_date", "future_leakage_risk", "allowed_for_historical_replay_v1",
            "allowed_for_factor_evidence_v1", "allowed_for_dynamic_weighting_v1", "allowed_for_simulated_buy_sell_v1",
            "blocked_reason", "rebuild_priority", "recommended_storage_grain", "notes",
        ],
    )
    write_csv(
        root / OUT_SCHEMA,
        schema_rows,
        [
            "table_name", "purpose", "primary_key", "required_columns", "optional_columns", "allowed_feature_roles",
            "point_in_time_rule", "future_leakage_guard", "used_in_v19_2", "used_later", "notes",
        ],
    )
    write_csv(
        root / OUT_SOURCE_REQ,
        source_req_rows,
        [
            "source_module_guess", "source_category", "required_for_feature_store_v1", "required_historical_files",
            "required_date_column", "required_ticker_column", "required_as_of_column", "needs_snapshot_archive",
            "needs_daily_recompute", "needs_raw_vendor_timestamp", "needs_event_timestamp",
            "needs_publication_lag_model", "readiness_status", "blocking_issue", "notes",
        ],
    )
    write_csv(
        root / OUT_REBUILD,
        rebuild_rows,
        [
            "rebuild_group", "source_categories", "feature_count", "rebuild_required", "priority", "proposed_method",
            "leakage_risk", "dependency", "expected_output_table", "notes",
        ],
    )
    write_csv(root / OUT_READINESS, readiness_rows, ["metric", "value"])

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    act_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]

    if not (top_ok and ranked_ok and act_ok):
        status = "FAIL"
    elif allow_replay_cnt == 0 or allow_evidence_cnt == 0 or req_rebuild_cnt > total * 0.5:
        status = "WARN"
    else:
        status = "PASS"

    report = "\n".join(
        [
            "# V19.2 点时特征仓设计报告",
            "",
            "## 1) V19.2目标",
            "- 本模块仅做设计与契约定义，不执行回测、不生成动态权重、不生成买卖建议。",
            "",
            "## 2) V19.0已验证内容",
            f"- V19.0状态: `{v19_status}`，已完成源与特征盘点。",
            "",
            "## 3) 为什么需要点时特征仓",
            "- 当前大量字段为快照输出，缺历史as-of链路，必须先做点时结构再做历史重放。",
            "",
            "## 4) 提议的Schema",
            "- `feature_values_daily`, `feature_values_event`, `source_availability_daily`, `ticker_universe_daily`, `signal_events_daily`, `risk_flags_daily`。",
            "- `factor_evidence_later`, `dynamic_weight_later`, `simulated_decision_later`为后续模块占位。",
            "",
            "## 5) 特征可用性汇总",
            f"- total_features: `{total}`",
            f"- historical_replay_v1_allow: `{allow_replay_cnt}`",
            f"- factor_evidence_v1_allow: `{allow_evidence_cnt}`",
            f"- dynamic_weighting_v1_allow: `{allow_dyn_cnt}` (固定为0)",
            f"- simulated_buy_sell_v1_allow: `{allow_sim_cnt}` (固定为0)",
            "",
            "## 6) 阻塞类别",
            f"- CURRENT_SNAPSHOT_ONLY_REQUIRES_HISTORICAL_REBUILD: `{blocked_snapshot_cnt}`",
            f"- UNKNOWN_FEATURE_REQUIRES_MANUAL_REVIEW: `{blocked_unknown_cnt}`",
            f"- HIGH_FUTURE_LEAKAGE_RISK: `{blocked_high_leak_cnt}`",
            "",
            "## 7) 重建计划",
            "- 已输出11个重建分组，覆盖Top20/Ranked/技术时序/信号/风险/决策/仓位上下文历史化。",
            "",
            "## 8) 安全声明",
            "- 未创建回测结果。",
            "- 未创建动态权重。",
            "- 未创建买卖建议。",
            "- 未启用交易执行/券商/下单。",
            "",
            "## 9) 下一步",
            "- `V19.3_HISTORICAL_REPLAY_ENGINE_DESIGN`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf_lines = [
        f"STATUS: {status}",
        "PATCH_VERSION: V19.2",
        "PATCH_NAME: POINT_IN_TIME_FEATURE_STORE_DESIGN",
        "REPORTING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "BACKTEST_ENGINE_CREATED: FALSE",
        "BACKTEST_RESULTS_CREATED: FALSE",
        "DYNAMIC_WEIGHTS_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "TRADING_EXECUTION_ALLOWED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "PORTFOLIO_BACKTEST_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        f"V19_0_READ_FIRST_FOUND: {bool_text(bool(v19_rf))}",
        f"V19_0_STATUS: {v19_status or 'MISSING'}",
        "UNIVERSAL_FACTOR_REGISTRY_FOUND: TRUE",
        f"UNIVERSAL_FACTOR_REGISTRY_ROWS: {len(reg_rows)}",
        "FEATURE_CONTRACT_WRITTEN: TRUE",
        "FEATURE_STORE_SCHEMA_WRITTEN: TRUE",
        "FEATURE_SOURCE_REQUIREMENTS_WRITTEN: TRUE",
        "FEATURE_REBUILD_PLAN_WRITTEN: TRUE",
        "FEATURE_STORE_READINESS_SUMMARY_WRITTEN: TRUE",
        f"ALLOWED_FOR_HISTORICAL_REPLAY_V1_COUNT: {allow_replay_cnt}",
        f"ALLOWED_FOR_FACTOR_EVIDENCE_V1_COUNT: {allow_evidence_cnt}",
        f"ALLOWED_FOR_DYNAMIC_WEIGHTING_V1_COUNT: {allow_dyn_cnt}",
        f"ALLOWED_FOR_SIMULATED_BUY_SELL_V1_COUNT: {allow_sim_cnt}",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {bool_text(top_ok)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_UNCHANGED: {bool_text(act_ok)}",
        "NEXT_RECOMMENDED_STEP: V19.3_HISTORICAL_REPLAY_ENGINE_DESIGN",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"CONTRACT_ROWS: {len(contract_rows)}")
    print(f"ALLOWED_REPLAY: {allow_replay_cnt}")
    print(f"ALLOWED_EVIDENCE: {allow_evidence_cnt}")
    print(f"ALLOWED_DYNAMIC: {allow_dyn_cnt}")
    print(f"ALLOWED_SIM_BUY_SELL: {allow_sim_cnt}")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(act_ok)}")

    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.2 point-in-time feature store design (reporting-only)")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())

