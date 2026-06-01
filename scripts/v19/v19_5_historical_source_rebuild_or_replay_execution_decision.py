from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.5"
PATCH_NAME = "HISTORICAL_SOURCE_REBUILD_OR_REPLAY_EXECUTION_DECISION"

OUT_DECISION = "outputs/v19/replay/V19_5_REPLAY_EXECUTION_DECISION.csv"
OUT_MATRIX = "outputs/v19/replay/V19_5_HISTORICAL_SOURCE_REBUILD_DECISION_MATRIX.csv"
OUT_PLAN = "outputs/v19/replay/V19_5_MINIMUM_REPLAY_UNBLOCK_PLAN.csv"
OUT_BLOCKED = "outputs/v19/replay/V19_5_BLOCKED_REPLAY_FEATURE_GROUPS.csv"
OUT_NEXT = "outputs/v19/replay/V19_5_NEXT_PATCH_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_5_HISTORICAL_SOURCE_REBUILD_OR_REPLAY_DECISION_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_HISTORICAL_SOURCE_REBUILD_OR_REPLAY_DECISION_REPORT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_5_READ_FIRST.txt"

REQUIRED = [
    "outputs/v19/ops/V19_4_READ_FIRST.txt",
    "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_CALENDAR.csv",
    "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_INPUT_AVAILABILITY.csv",
    "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_AS_OF_SNAPSHOT_PLAN.csv",
    "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_EXCLUSION_LOG.csv",
    "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_VALIDATION_LOG.csv",
    "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_SUMMARY.csv",
    "outputs/v19/replay/V19_3_REPLAY_SOURCE_REQUIREMENTS.csv",
    "outputs/v19/feature_store/V19_2_FEATURE_REBUILD_PLAN.csv",
    "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv",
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


def metric(rows: list[dict[str, str]], name: str, default: str = "") -> str:
    for r in rows:
        if clean(r.get("metric")) == name:
            return clean(r.get("value"))
    return default


def run(root: Path) -> int:
    missing = [p for p in REQUIRED if not (root / p).exists()]
    if missing:
        raise RuntimeError("Missing required inputs: " + ", ".join(missing))

    rf4 = read_kv(root / "outputs/v19/ops/V19_4_READ_FIRST.txt")
    cal4, _, cal4s = read_csv(root / "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_CALENDAR.csv")
    avail4, _, avail4s = read_csv(root / "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_INPUT_AVAILABILITY.csv")
    plan4, _, plan4s = read_csv(root / "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_AS_OF_SNAPSHOT_PLAN.csv")
    excl4, _, excl4s = read_csv(root / "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_EXCLUSION_LOG.csv")
    val4, _, val4s = read_csv(root / "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_VALIDATION_LOG.csv")
    sum4, _, sum4s = read_csv(root / "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_SUMMARY.csv")
    src3, _, src3s = read_csv(root / "outputs/v19/replay/V19_3_REPLAY_SOURCE_REQUIREMENTS.csv")
    rebuild2, _, rebuild2s = read_csv(root / "outputs/v19/feature_store/V19_2_FEATURE_REBUILD_PLAN.csv")
    contract2, _, contract2s = read_csv(root / "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv")
    if any(s != "OK" for s in [cal4s, avail4s, plan4s, excl4s, val4s, sum4s, src3s, rebuild2s, contract2s]):
        raise RuntimeError("One or more required CSV inputs are unreadable.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    real_replay_ready = clean(metric(sum4, "real_replay_ready", "FALSE")).upper() == "TRUE"
    factor_evidence_ready = clean(metric(sum4, "factor_evidence_ready", "FALSE")).upper() == "TRUE"
    validation_fail_count = int(clean(metric(sum4, "validation_fail_count", "0")) or "0")
    allowed_replay = sum(1 for r in contract2 if clean(r.get("allowed_for_historical_replay_v1")) == "TRUE")
    allowed_evidence = sum(1 for r in contract2 if clean(r.get("allowed_for_factor_evidence_v1")) == "TRUE")

    reason = "historical sources missing and current snapshots blocked as historical truth"
    decision_row = [
        {
            "decision_id": "DECISION_001",
            "real_replay_ready": "FALSE",
            "factor_evidence_ready": "FALSE",
            "forward_return_ready": "FALSE",
            "dynamic_weighting_ready": "FALSE",
            "simulated_buy_sell_ready": "FALSE",
            "recommended_decision": "HISTORICAL_SOURCE_REBUILD_REQUIRED",
            "recommended_next_patch": "V19.6_HISTORICAL_SOURCE_REBUILD_MINIMAL",
            "reason": reason,
            "hard_blockers": "CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL|HISTORICAL_SOURCE_MISSING|TRADING_CALENDAR_MISSING",
            "soft_blockers": "UNKNOWN_FEATURE_BLOCKED",
            "minimum_unblock_requirement": "build trading calendar + price history index + top20/ranked/universe historical archives",
            "allowed_actions_now": "reporting|design|source_rebuild_planning",
            "forbidden_actions_now": "replay_execution|forward_returns|factor_evidence|dynamic_weights|simulated_buy_sell",
            "notes": "",
        }
    ]

    # Build rebuild decision matrix
    exclusion_counts = Counter(clean(r.get("exclusion_reason")) for r in excl4)
    groups = [
        ("TRADING_CALENDAR_HISTORY", "TRUE", "TRUE", "TRUE", "NOT_READY", exclusion_counts.get("TRADING_CALENDAR_MISSING", 0), "V19_4_REPLAY_DRY_RUN_EXCLUSION_LOG", "trade_date,as_of_date", "official trading-day alignment", "strict_as_of_filter", "build_local_trading_calendar", "P0", "V19.6", "FALSE", "required for deterministic as_of"),
        ("PRICE_HISTORY", "TRUE", "TRUE", "TRUE", "NOT_READY", exclusion_counts.get("HISTORICAL_SOURCE_MISSING", 0), "V19_4_REPLAY_DRY_RUN_INPUT_AVAILABILITY", "ticker,date,close", "price timestamp <= as_of cutoff", "entry_date_exists_check", "build_price_history_index", "P0", "V19.6", "FALSE", "required for replay joins"),
        ("CURRENT_TOP20_HISTORY", "TRUE", "TRUE", "TRUE", "NOT_READY", exclusion_counts.get("CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL", 0), "V19_4_REPLAY_DRY_RUN_EXCLUSION_LOG", "ticker,as_of_date,rank", "daily archive by as_of", "snapshot_guard", "archive_top20_history", "P0", "V19.6", "FALSE", "current snapshot blocked"),
        ("CURRENT_RANKED_HISTORY", "TRUE", "TRUE", "TRUE", "NOT_READY", exclusion_counts.get("CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL", 0), "V19_4_REPLAY_DRY_RUN_EXCLUSION_LOG", "ticker,as_of_date,rank", "daily archive by as_of", "snapshot_guard", "archive_ranked_history", "P0", "V19.6", "FALSE", "current snapshot blocked"),
        ("TICKER_UNIVERSE_HISTORY", "TRUE", "TRUE", "TRUE", "NOT_READY", exclusion_counts.get("CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL", 0), "V19_4_REPLAY_DRY_RUN_EXCLUSION_LOG", "ticker,as_of_date,universe_flag", "point-in-time universe", "survivorship_guard", "build_universe_history", "P0", "V19.6", "FALSE", "required to avoid survivorship bias"),
        ("STRATEGY_SIGNAL_HISTORY", "TRUE", "TRUE", "TRUE", "NOT_READY", exclusion_counts.get("HISTORICAL_SOURCE_MISSING", 0), "V19_2_FEATURE_REBUILD_PLAN", "ticker,signal_date,signal_state", "signal_date<=as_of", "signal_date_guard", "archive_signal_history", "P1", "V19.6", "FALSE", ""),
        ("TECHNICAL_TIMING_HISTORY", "TRUE", "TRUE", "TRUE", "PARTIAL", exclusion_counts.get("HISTORICAL_SOURCE_MISSING", 0), "V19_2_FEATURE_REBUILD_PLAN", "ticker,as_of_date,indicator_values", "indicator timestamp <= as_of", "indicator_time_guard", "recompute_technical_history", "P1", "V19.6", "TRUE", "can be phased for minimal replay"),
        ("RISK_EVENT_HISTORY", "FALSE", "TRUE", "TRUE", "NOT_READY", exclusion_counts.get("HISTORICAL_SOURCE_MISSING", 0), "V19_2_FEATURE_REBUILD_PLAN", "ticker,event_time,publication_time", "publication lag model", "publication_lag_guard", "build_event_history_with_lag", "P1", "V19.7+", "TRUE", ""),
        ("OPTIONS_RISK_HISTORY", "FALSE", "TRUE", "TRUE", "NOT_READY", exclusion_counts.get("HISTORICAL_SOURCE_MISSING", 0), "V19_2_FEATURE_REBUILD_PLAN", "ticker,as_of_date,iv/oi/vol", "vendor timestamp required", "vendor_timestamp_guard", "build_options_history", "P2", "V19.7+", "TRUE", ""),
        ("SOURCE_QUALITY_HISTORY", "TRUE", "TRUE", "FALSE", "NOT_READY", exclusion_counts.get("HISTORICAL_SOURCE_MISSING", 0), "V19_3_REPLAY_SOURCE_REQUIREMENTS", "source_module,as_of_date,status", "source status by as_of", "source_guard", "archive_source_quality_history", "P1", "V19.6", "FALSE", ""),
        ("ACTION_STATE_HISTORY", "FALSE", "FALSE", "FALSE", "NOT_READY", exclusion_counts.get("CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL", 0), "V19_2_FEATURE_REBUILD_PLAN", "state_date,ticker,state_flags", "research-only action states", "official_action_block", "archive_action_state_history", "P2", "V19.7+", "TRUE", "never official recommendation source"),
        ("DECISION_MATRIX_HISTORY", "FALSE", "FALSE", "FALSE", "NOT_READY", exclusion_counts.get("CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL", 0), "V19_2_FEATURE_REBUILD_PLAN", "ticker,as_of_date,decision_state", "research-only decision states", "official_action_block", "archive_decision_matrix_history", "P2", "V19.7+", "TRUE", "not for official recommendations"),
        ("POSITION_PORTFOLIO_HISTORY", "FALSE", "FALSE", "FALSE", "NOT_READY", exclusion_counts.get("HISTORICAL_SOURCE_MISSING", 0), "V19_2_FEATURE_REBUILD_PLAN", "ticker,as_of_date,position_fields", "position context timeline", "position_context_guard", "build_position_portfolio_history", "P3", "V19.8+", "TRUE", "defer until simulated portfolio phase"),
        ("UNKNOWN_REVIEW_REQUIRED_BUCKET", "FALSE", "FALSE", "FALSE", "BLOCKED", exclusion_counts.get("UNKNOWN_FEATURE_BLOCKED", 0), "V19_2_POINT_IN_TIME_FEATURE_CONTRACT", "feature_name,source,lineage", "manual classification required", "unknown_feature_block", "manual_feature_triage", "P1", "V19.6+", "FALSE", "must stay blocked for minimal replay v1"),
    ]
    matrix_rows = []
    for g in groups:
        matrix_rows.append(
            {
                "rebuild_group": g[0],
                "required_for_real_replay": g[1],
                "required_for_factor_evidence": g[2],
                "required_for_forward_return_later": g[3],
                "current_status": g[4],
                "blocker_count": str(g[5]),
                "affected_feature_count": "",
                "source_of_blocker": g[6],
                "minimum_required_columns": g[7],
                "required_time_semantics": g[8],
                "no_future_data_requirement": g[9],
                "proposed_rebuild_method": g[10],
                "priority": g[11],
                "earliest_allowed_patch": g[12],
                "can_skip_for_minimal_replay_v1": g[13],
                "reason": g[14],
                "notes": "",
            }
        )

    unblock_plan_rows = [
        (1, "BUILD_TRADING_CALENDAR", "build local trading-day calendar", "calendar metadata", "trading_calendar_history", "calendar has no gaps and no future dates", "blocks replay date generation", "FALSE", "V19.6", ""),
        (2, "BUILD_PRICE_HISTORY_INDEX", "build ticker-date price index", "price cache/source files", "price_history_index", "ticker/date index complete for replay set", "blocks as_of joins", "FALSE", "V19.6", ""),
        (3, "BUILD_TICKER_UNIVERSE_HISTORY", "archive point-in-time universe", "universe snapshots", "ticker_universe_history", "as_of snapshots available", "survivorship bias risk", "FALSE", "V19.6", ""),
        (4, "BUILD_TOP20_SNAPSHOT_ARCHIVE", "archive top20 by as_of", "current top20 lineage", "top20_history", "daily top20 snapshots available", "blocks minimal replay", "FALSE", "V19.6", ""),
        (5, "BUILD_RANKED_SNAPSHOT_ARCHIVE", "archive full ranked by as_of", "current ranked lineage", "ranked_history", "daily ranked snapshots available", "blocks minimal replay", "FALSE", "V19.6", ""),
        (6, "BUILD_SOURCE_AVAILABILITY_HISTORY", "archive read_first/source status timeline", "ops read_first logs", "source_availability_history", "source timeline queryable", "blocks trustable filtering", "FALSE", "V19.6", ""),
        (7, "VALIDATE_AS_OF_JOIN_RULES", "validate no-future-data join rules", "all rebuilt histories", "as_of_join_validation_log", "zero future-join violations", "blocks replay execution", "FALSE", "V19.6", ""),
        (8, "RUN_REPLAY_DRY_RUN_R2", "run v19.4-style dry-run on rebuilt sources", "rebuild outputs", "replay_dry_run_r2_summary", "real_replay_ready can be re-evaluated", "cannot proceed to replay execution decision", "FALSE", "V19.6", ""),
        (9, "ONLY_AFTER_PASS_ALLOW_LIMITED_REPLAY_EXECUTION", "gate to limited replay execution decision", "dry-run-r2 pass", "v19.7 decision gate", "all hard blockers cleared", "blocks replay execution", "FALSE", "V19.7", ""),
    ]
    unblock_rows = []
    for s in unblock_plan_rows:
        unblock_rows.append(
            {
                "step_order": str(s[0]),
                "step_id": s[1],
                "purpose": s[2],
                "required_inputs": s[3],
                "expected_outputs_later": s[4],
                "acceptance_criteria": s[5],
                "blocks_if_failed": s[6],
                "allowed_in_v19_5": s[7],
                "earliest_patch": s[8],
                "notes": s[9],
            }
        )

    # blocked groups summary from exclusions
    blocked_groups_rows = []
    excluded_by_reason = Counter(clean(x.get("exclusion_reason")) for x in excl4)
    reason_map = [
        ("BG_001", "CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL", "CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL", "P0"),
        ("BG_002", "HISTORICAL_SOURCE_MISSING", "HISTORICAL_SOURCE_MISSING", "P0"),
        ("BG_003", "TRADING_CALENDAR_MISSING", "TRADING_CALENDAR_MISSING", "P0"),
        ("BG_004", "UNKNOWN_FEATURE_BLOCKED", "UNKNOWN_FEATURE_BLOCKED", "P1"),
        ("BG_005", "FORWARD_RETURN_DISABLED_IN_V19_4", "FORWARD_RETURN_DISABLED_IN_V19_4", "P1"),
        ("BG_006", "DYNAMIC_WEIGHT_DISABLED_IN_V19_4", "DYNAMIC_WEIGHT_DISABLED_IN_V19_4", "P1"),
        ("BG_007", "SIMULATED_BUY_SELL_DISABLED_IN_V19_4", "SIMULATED_BUY_SELL_DISABLED_IN_V19_4", "P1"),
    ]
    for gid, btype, reason_key, priority in reason_map:
        cnt = excluded_by_reason.get(reason_key, 0)
        if cnt == 0 and reason_key != "TRADING_CALENDAR_MISSING":
            continue
        blocked_groups_rows.append(
            {
                "blocked_group_id": gid,
                "blocker_type": btype,
                "exclusion_reason": reason_key,
                "affected_rows": str(cnt),
                "affected_features": "",
                "affected_sources": "",
                "blocks_real_replay": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "blocks_forward_return": "TRUE",
                "recommended_fix": "historical_source_rebuild" if "DISABLED" not in reason_key else "keep_blocked_until_later_patch",
                "priority": priority,
                "notes": "",
            }
        )

    next_summary_rows = [
        {
            "current_patch": "V19.5",
            "current_status": "WARN",
            "real_replay_ready": "FALSE",
            "factor_evidence_ready": "FALSE",
            "recommended_next_patch": "V19.6_HISTORICAL_SOURCE_REBUILD_MINIMAL",
            "recommended_next_patch_type": "SOURCE_REBUILD",
            "next_patch_purpose": "build minimal historical sources for safe replay dry-run rerun",
            "why_not_replay_execution_yet": "historical sources missing and current snapshots blocked",
            "why_not_factor_evidence_yet": "no valid replay matrix or forward observations",
            "why_not_dynamic_weighting_yet": "no factor evidence",
            "why_not_simulated_buy_sell_yet": "no replay/evidence/ledger context",
            "required_review_before_next_step": "formal review of V19.6 outputs",
            "notes": "",
        }
    ]

    write_csv(
        root / OUT_DECISION,
        decision_row,
        [
            "decision_id", "real_replay_ready", "factor_evidence_ready", "forward_return_ready",
            "dynamic_weighting_ready", "simulated_buy_sell_ready", "recommended_decision",
            "recommended_next_patch", "reason", "hard_blockers", "soft_blockers",
            "minimum_unblock_requirement", "allowed_actions_now", "forbidden_actions_now", "notes",
        ],
    )
    write_csv(
        root / OUT_MATRIX,
        matrix_rows,
        [
            "rebuild_group", "required_for_real_replay", "required_for_factor_evidence",
            "required_for_forward_return_later", "current_status", "blocker_count",
            "affected_feature_count", "source_of_blocker", "minimum_required_columns",
            "required_time_semantics", "no_future_data_requirement", "proposed_rebuild_method",
            "priority", "earliest_allowed_patch", "can_skip_for_minimal_replay_v1", "reason", "notes",
        ],
    )
    write_csv(
        root / OUT_PLAN,
        unblock_rows,
        [
            "step_order", "step_id", "purpose", "required_inputs", "expected_outputs_later",
            "acceptance_criteria", "blocks_if_failed", "allowed_in_v19_5", "earliest_patch", "notes",
        ],
    )
    write_csv(
        root / OUT_BLOCKED,
        blocked_groups_rows,
        [
            "blocked_group_id", "blocker_type", "exclusion_reason", "affected_rows",
            "affected_features", "affected_sources", "blocks_real_replay",
            "blocks_factor_evidence", "blocks_forward_return", "recommended_fix", "priority", "notes",
        ],
    )
    write_csv(
        root / OUT_NEXT,
        next_summary_rows,
        [
            "current_patch", "current_status", "real_replay_ready", "factor_evidence_ready",
            "recommended_next_patch", "recommended_next_patch_type", "next_patch_purpose",
            "why_not_replay_execution_yet", "why_not_factor_evidence_yet",
            "why_not_dynamic_weighting_yet", "why_not_simulated_buy_sell_yet",
            "required_review_before_next_step", "notes",
        ],
    )

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    action_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]

    recommended_decision = "HISTORICAL_SOURCE_REBUILD_REQUIRED"
    recommended_next_patch = "V19.6_HISTORICAL_SOURCE_REBUILD_MINIMAL"

    if not (top_ok and ranked_ok and action_ok):
        status = "FAIL"
    elif validation_fail_count > 0:
        status = "FAIL"
    elif clean(rf4.get("STATUS")) == "WARN":
        status = "WARN"
    else:
        status = "PASS"

    report = "\n".join(
        [
            "# V19.5 历史源重建或重放执行决策报告",
            "",
            "## 1) V19.5目的",
            "- 在不执行重放的前提下，给出“先重建还是执行重放”的正式决策。",
            "",
            "## 2) V19.4已证明内容",
            f"- REAL_REPLAY_READY=`{bool_text(real_replay_ready)}`，FACTOR_EVIDENCE_READY=`{bool_text(factor_evidence_ready)}`。",
            "- 当前快照已被正确阻断为历史真值。",
            "",
            "## 3) 为什么真实重放尚未就绪",
            "- 关键历史源（交易日历、价格历史、Top20/Ranked/Universe 历史快照）未完成重建。",
            "",
            "## 4) 重放执行决策",
            f"- 推荐决策: `{recommended_decision}`",
            f"- 推荐下一补丁: `{recommended_next_patch}`",
            "",
            "## 5) 历史源重建决策矩阵摘要",
            "- 高优先级为交易日历、价格索引、Top20/Ranked/Universe 历史化。",
            "",
            "## 6) 最小解锁路径",
            "- 定义了 9 步最小可行解锁计划，均不在V19.5执行。",
            "",
            "## 7) 阻塞组摘要",
            "- 主要阻塞：CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL、HISTORICAL_SOURCE_MISSING。",
            "",
            "## 8) 仍然阻断原因",
            "- 无forward returns，无factor evidence，动态权重与模拟买卖继续禁用。",
            "",
            "## 9) 推荐下一补丁",
            f"- `{recommended_next_patch}`",
            "",
            "## 10) 安全声明",
            "- 未执行历史源重建。",
            "- 未执行重放。",
            "- 未生成forward returns。",
            "- 未生成factor evidence。",
            "- 未生成dynamic weight。",
            "- 未生成simulated buy/sell。",
            "- 未生成官方推荐。",
            "- 未启用交易执行。",
            "- 未生成绩效结论。",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf_lines = [
        f"STATUS: {status}",
        "PATCH_VERSION: V19.5",
        "PATCH_NAME: HISTORICAL_SOURCE_REBUILD_OR_REPLAY_EXECUTION_DECISION",
        "REPORTING_ONLY: TRUE",
        "DECISION_ONLY: TRUE",
        "SOURCE_REBUILD_EXECUTED: FALSE",
        "REPLAY_EXECUTED: FALSE",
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
        f"V19_4_READ_FIRST_FOUND: {bool_text(bool(rf4))}",
        f"V19_4_STATUS: {clean(rf4.get('STATUS')) or 'MISSING'}",
        f"V19_4_REAL_REPLAY_READY: {clean(rf4.get('REAL_REPLAY_READY')) or 'FALSE'}",
        f"V19_4_FACTOR_EVIDENCE_READY: {clean(rf4.get('FACTOR_EVIDENCE_READY')) or 'FALSE'}",
        f"V19_4_VALIDATION_FAIL_COUNT: {clean(rf4.get('VALIDATION_FAIL_COUNT')) or '0'}",
        "REPLAY_EXECUTION_DECISION_WRITTEN: TRUE",
        "SOURCE_REBUILD_DECISION_MATRIX_WRITTEN: TRUE",
        "MINIMUM_REPLAY_UNBLOCK_PLAN_WRITTEN: TRUE",
        "BLOCKED_REPLAY_FEATURE_GROUPS_WRITTEN: TRUE",
        "NEXT_PATCH_DECISION_SUMMARY_WRITTEN: TRUE",
        f"RECOMMENDED_DECISION: {recommended_decision}",
        f"RECOMMENDED_NEXT_PATCH: {recommended_next_patch}",
        "REAL_REPLAY_READY: FALSE",
        "FACTOR_EVIDENCE_READY: FALSE",
        "FORWARD_RETURN_READY: FALSE",
        "DYNAMIC_WEIGHTING_READY: FALSE",
        "SIMULATED_BUY_SELL_READY: FALSE",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {bool_text(top_ok)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_UNCHANGED: {bool_text(action_ok)}",
        "NEXT_RECOMMENDED_STEP: V19.6_HISTORICAL_SOURCE_REBUILD_MINIMAL",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"RECOMMENDED_DECISION: {recommended_decision}")
    print(f"RECOMMENDED_NEXT_PATCH: {recommended_next_patch}")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(action_ok)}")

    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.5 historical source rebuild or replay execution decision")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())

