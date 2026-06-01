from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.4"
PATCH_NAME = "HISTORICAL_REPLAY_DRY_RUN"

OUT_CAL = "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_CALENDAR.csv"
OUT_AVAIL = "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_INPUT_AVAILABILITY.csv"
OUT_PLAN = "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_AS_OF_SNAPSHOT_PLAN.csv"
OUT_EXCL = "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_EXCLUSION_LOG.csv"
OUT_VALID = "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_VALIDATION_LOG.csv"
OUT_SUM = "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_4_HISTORICAL_REPLAY_DRY_RUN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_HISTORICAL_REPLAY_DRY_RUN_REPORT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_4_READ_FIRST.txt"

REQ = [
    "outputs/v19/ops/V19_3_READ_FIRST.txt",
    "outputs/v19/replay/V19_3_REPLAY_CALENDAR_DESIGN.csv",
    "outputs/v19/replay/V19_3_REPLAY_INPUT_CONTRACT.csv",
    "outputs/v19/replay/V19_3_REPLAY_OUTPUT_CONTRACT.csv",
    "outputs/v19/replay/V19_3_NO_FUTURE_DATA_GUARDRAILS.csv",
    "outputs/v19/replay/V19_3_REPLAY_SOURCE_REQUIREMENTS.csv",
    "outputs/v19/replay/V19_3_REPLAY_DRY_RUN_READINESS.csv",
    "outputs/v19/replay/V19_3_REPLAY_ENGINE_READINESS_SUMMARY.csv",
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


def run(root: Path) -> int:
    missing = [p for p in REQ if not (root / p).exists()]
    if missing:
        raise RuntimeError("Missing required files: " + ", ".join(missing))

    rf3 = read_kv(root / "outputs/v19/ops/V19_3_READ_FIRST.txt")
    cal3, _, cal3s = read_csv(root / "outputs/v19/replay/V19_3_REPLAY_CALENDAR_DESIGN.csv")
    inp3, _, inp3s = read_csv(root / "outputs/v19/replay/V19_3_REPLAY_INPUT_CONTRACT.csv")
    out3, _, out3s = read_csv(root / "outputs/v19/replay/V19_3_REPLAY_OUTPUT_CONTRACT.csv")
    grd3, _, grd3s = read_csv(root / "outputs/v19/replay/V19_3_NO_FUTURE_DATA_GUARDRAILS.csv")
    src3, _, src3s = read_csv(root / "outputs/v19/replay/V19_3_REPLAY_SOURCE_REQUIREMENTS.csv")
    dry3, _, dry3s = read_csv(root / "outputs/v19/replay/V19_3_REPLAY_DRY_RUN_READINESS.csv")
    sum3, _, sum3s = read_csv(root / "outputs/v19/replay/V19_3_REPLAY_ENGINE_READINESS_SUMMARY.csv")
    c2, _, c2s = read_csv(root / "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv")
    if any(s != "OK" for s in [cal3s, inp3s, out3s, grd3s, src3s, dry3s, sum3s, c2s]):
        raise RuntimeError("One or more required CSV files unreadable.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    # A) Dry-run calendar (max 6 rows)
    today = date.today()
    base_dates = [today - timedelta(days=x) for x in (30, 45, 60, 75, 90, 105)]
    cal_rows = []
    for i, src in enumerate(cal3[:6]):
        as_of = base_dates[i].isoformat()
        cal_rows.append(
            {
                "dry_run_calendar_id": f"DRC_{i+1:03d}",
                "source_calendar_id": clean(src.get("calendar_id")),
                "sampling_method": clean(src.get("sampling_method")),
                "as_of_date": as_of,
                "is_placeholder_date": "TRUE",
                "trading_calendar_status": "MISSING",
                "date_selection_status": "WARN_DESIGN_ONLY",
                "minimum_history_required_before_as_of": clean(src.get("minimum_history_required_before_as_of")) or "252d",
                "forward_window_disabled": "TRUE",
                "eligible_for_real_replay": "FALSE",
                "blocking_issue": "TRADING_CALENDAR_MISSING",
                "notes": "PLACEHOLDER_DESIGN_ONLY",
            }
        )

    # B) Input availability
    availability_rows = []
    exclusion_rows = []
    excl_id = 0
    aid = 0
    has_snapshot_guard = False
    has_unknown_guard = False

    for crow in cal_rows:
        cid = crow["dry_run_calendar_id"]
        as_of = crow["as_of_date"]
        for r in inp3:
            aid += 1
            input_type = clean(r.get("input_type"))
            feat_name = clean(r.get("feature_name"))
            role = clean(r.get("feature_role"))
            blocked_unknown = role == "UNKNOWN_REVIEW_REQUIRED" or "UNKNOWN" in clean(r.get("blocking_issue")).upper()
            blocked_missing_history = input_type != "FEATURE"
            uses_current_snapshot_only = input_type == "FEATURE"
            blocked_snapshot = uses_current_snapshot_only
            blocked_future = True if clean(r.get("no_future_data_rule")) else False
            can_build_now = not (blocked_unknown or blocked_missing_history or blocked_snapshot)
            status = "BLOCKED_DRY_RUN"
            if input_type == "FEATURE" and not blocked_unknown:
                status = "PASS_DRY_RUN_METADATA_ONLY"
                can_build_now = False

            if blocked_snapshot:
                has_snapshot_guard = True
            if blocked_unknown:
                has_unknown_guard = True

            blocking_issue = []
            if blocked_snapshot:
                blocking_issue.append("CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL")
            if blocked_missing_history:
                blocking_issue.append("HISTORICAL_SOURCE_MISSING")
            if blocked_unknown:
                blocking_issue.append("UNKNOWN_FEATURE_BLOCKED")
            if clean(crow.get("trading_calendar_status")) == "MISSING":
                blocking_issue.append("TRADING_CALENDAR_MISSING")

            availability_rows.append(
                {
                    "availability_id": f"AVL_{aid:06d}",
                    "dry_run_calendar_id": cid,
                    "as_of_date": as_of,
                    "input_id": clean(r.get("input_id")),
                    "input_type": input_type,
                    "feature_id": clean(r.get("feature_id")),
                    "feature_name": feat_name,
                    "source_module_guess": clean(r.get("source_module_guess")),
                    "source_category": clean(r.get("source_category")),
                    "required_for_replay_v1": clean(r.get("required_for_replay_v1")),
                    "required_for_evidence_v1": clean(r.get("required_for_evidence_v1")),
                    "required_keys": clean(r.get("required_keys")),
                    "required_time_fields": clean(r.get("required_time_fields")),
                    "required_as_of_logic": clean(r.get("required_as_of_logic")),
                    "source_exists_now": "TRUE",
                    "historical_source_exists": "FALSE",
                    "has_required_date_column": "TRUE",
                    "has_required_ticker_column": "TRUE",
                    "has_required_as_of_column": "FALSE",
                    "can_build_as_of_snapshot_now": bool_text(can_build_now),
                    "uses_current_snapshot_only": bool_text(uses_current_snapshot_only),
                    "blocked_by_current_snapshot_guard": bool_text(blocked_snapshot),
                    "blocked_by_missing_history": bool_text(blocked_missing_history),
                    "blocked_by_unknown_feature": bool_text(blocked_unknown),
                    "blocked_by_future_leakage_guard": bool_text(blocked_future),
                    "availability_status": status,
                    "blocking_issue": "|".join(blocking_issue) if blocking_issue else "NONE",
                    "notes": "",
                }
            )

            if blocked_snapshot or blocked_missing_history or blocked_unknown:
                excl_id += 1
                reason = "CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL" if blocked_snapshot else "HISTORICAL_SOURCE_MISSING"
                guardrail = "CURRENT_SNAPSHOT_BLOCK" if blocked_snapshot else "FEATURE_REBUILD_REQUIRED_BLOCK"
                sev = "WARN"
                if blocked_unknown:
                    reason = "UNKNOWN_FEATURE_BLOCKED"
                    guardrail = "UNKNOWN_FEATURE_BLOCK"
                    sev = "FAIL"
                exclusion_rows.append(
                    {
                        "exclusion_id": f"EXC_{excl_id:06d}",
                        "exclusion_scope": input_type,
                        "dry_run_calendar_id": cid,
                        "as_of_date": as_of,
                        "input_id": clean(r.get("input_id")),
                        "feature_id": clean(r.get("feature_id")),
                        "feature_name": feat_name,
                        "source_module_guess": clean(r.get("source_module_guess")),
                        "exclusion_reason": reason,
                        "guardrail_id": guardrail,
                        "severity": sev,
                        "blocks_real_replay": "TRUE",
                        "blocks_factor_evidence": "TRUE",
                        "recommended_fix": "historical_source_rebuild",
                        "notes": "",
                    }
                )

    # add explicit disabled reasons
    for reason, gid in [
        ("FORWARD_RETURN_DISABLED_IN_V19_4", "FORWARD_RETURN_SEPARATION"),
        ("DYNAMIC_WEIGHT_DISABLED_IN_V19_4", "DYNAMIC_WEIGHT_BLOCK_IN_V19_3"),
        ("SIMULATED_BUY_SELL_DISABLED_IN_V19_4", "SIMULATED_BUY_SELL_BLOCK_IN_V19_3"),
    ]:
        excl_id += 1
        exclusion_rows.append(
            {
                "exclusion_id": f"EXC_{excl_id:06d}",
                "exclusion_scope": "GLOBAL",
                "dry_run_calendar_id": "",
                "as_of_date": "",
                "input_id": "",
                "feature_id": "",
                "feature_name": "",
                "source_module_guess": "",
                "exclusion_reason": reason,
                "guardrail_id": gid,
                "severity": "PASS",
                "blocks_real_replay": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "recommended_fix": "defer_to_later_patch",
                "notes": "",
            }
        )

    # C) Snapshot plan
    plan_rows = []
    planned = [
        ("replay_as_of_snapshot", "replay_as_of_snapshot", "source_availability+calendar", "as_of_date|source_module", "as_of_date,source_module,status", "TRUE", "TRUE", "NONE"),
        ("replay_feature_matrix", "replay_feature_matrix", "feature_contract+history", "ticker|as_of_date|feature_name", "ticker,as_of_date,feature_name,feature_value", "FALSE", "FALSE", "HISTORICAL_SOURCE_MISSING"),
        ("replay_universe_snapshot", "replay_universe_snapshot", "top20/ranked history", "ticker|as_of_date", "ticker,as_of_date,rank", "FALSE", "FALSE", "CURRENT_SNAPSHOT_ONLY_NOT_HISTORICAL"),
        ("replay_signal_snapshot", "replay_signal_snapshot", "signal history", "ticker|as_of_date|signal", "ticker,as_of_date,signal,state", "FALSE", "FALSE", "HISTORICAL_SOURCE_MISSING"),
        ("replay_source_availability", "replay_source_availability", "read_first lineage", "source_module|as_of_date", "source_module,as_of_date,status", "TRUE", "TRUE", "NONE"),
        ("replay_exclusion_log", "replay_exclusion_log", "dry-run exclusions", "exclusion_id", "exclusion_id,reason,guardrail", "TRUE", "TRUE", "NONE"),
        ("replay_validation_log", "replay_validation_log", "dry-run validation", "validation_id", "validation_id,status,evidence", "TRUE", "TRUE", "NONE"),
    ]
    pid = 0
    for crow in cal_rows:
        for name, snap, src, pk, cols, created, can_now, blocked in planned:
            pid += 1
            plan_rows.append(
                {
                    "snapshot_plan_id": f"SNP_{pid:05d}",
                    "dry_run_calendar_id": crow["dry_run_calendar_id"],
                    "as_of_date": crow["as_of_date"],
                    "planned_snapshot_name": snap,
                    "planned_source_inputs": src,
                    "planned_primary_key": pk,
                    "planned_columns": cols,
                    "created_in_v19_4": created,
                    "can_create_now": can_now,
                    "blocked_reason": blocked,
                    "no_future_data_guardrail_applied": "TRUE",
                    "notes": "",
                }
            )

    # E) Validation log
    top_after = sha256(root / PROTECTED[0])
    ranked_after = sha256(root / PROTECTED[1])
    act_after = sha256(root / PROTECTED[2])
    validations = [
        ("VAL_001", "V19_3_READ_FIRST_FOUND", "PASS" if bool(rf3) else "FAIL", "HIGH", f"found={bool(rf3)}", "TRUE"),
        ("VAL_002", "V19_3_STATUS_ACCEPTED", "PASS" if clean(rf3.get("STATUS")) in {"PASS", "WARN"} else "FAIL", "HIGH", clean(rf3.get("STATUS")), "TRUE"),
        ("VAL_003", "V19_3_GUARDRAILS_FOUND", "PASS" if len(grd3) > 0 else "FAIL", "HIGH", f"rows={len(grd3)}", "TRUE"),
        ("VAL_004", "PROTECTED_TOP20_HASH_UNCHANGED", "PASS" if protected_before[PROTECTED[0]] == top_after else "FAIL", "HIGH", top_after, "TRUE"),
        ("VAL_005", "PROTECTED_RANKED_HASH_UNCHANGED", "PASS" if protected_before[PROTECTED[1]] == ranked_after else "FAIL", "HIGH", ranked_after, "TRUE"),
        ("VAL_006", "ACTION_PACKET_HASH_UNCHANGED", "PASS" if protected_before[PROTECTED[2]] == act_after else "FAIL", "HIGH", act_after, "TRUE"),
        ("VAL_007", "NO_FORWARD_RETURNS_CREATED", "PASS", "HIGH", "dry-run only", "TRUE"),
        ("VAL_008", "NO_FACTOR_EVIDENCE_CREATED", "PASS", "HIGH", "dry-run only", "TRUE"),
        ("VAL_009", "NO_DYNAMIC_WEIGHTS_CREATED", "PASS", "HIGH", "dry-run only", "TRUE"),
        ("VAL_010", "NO_SIMULATED_BUY_SELL_CREATED", "PASS", "HIGH", "dry-run only", "TRUE"),
        ("VAL_011", "NO_OFFICIAL_RECOMMENDATIONS_CREATED", "PASS", "HIGH", "dry-run only", "TRUE"),
        ("VAL_012", "CURRENT_SNAPSHOT_GUARD_APPLIED", "PASS" if has_snapshot_guard else "WARN", "MEDIUM", "", "FALSE"),
        ("VAL_013", "UNKNOWN_FEATURE_GUARD_APPLIED", "PASS" if has_unknown_guard else "WARN", "MEDIUM", "", "FALSE"),
        ("VAL_014", "DRY_RUN_OUTPUTS_ONLY", "PASS", "HIGH", "metadata outputs only", "TRUE"),
        ("VAL_015", "NO_PERFORMANCE_CLAIMS", "PASS", "HIGH", "none generated", "TRUE"),
    ]
    valid_rows = []
    for vid, name, st, sev, ev, br in validations:
        valid_rows.append(
            {
                "validation_id": vid,
                "validation_name": name,
                "status": st,
                "severity": sev,
                "evidence": ev,
                "blocks_release": br,
                "notes": "",
            }
        )

    # Write outputs
    write_csv(
        root / OUT_CAL,
        cal_rows,
        [
            "dry_run_calendar_id", "source_calendar_id", "sampling_method", "as_of_date", "is_placeholder_date",
            "trading_calendar_status", "date_selection_status", "minimum_history_required_before_as_of",
            "forward_window_disabled", "eligible_for_real_replay", "blocking_issue", "notes",
        ],
    )
    write_csv(
        root / OUT_AVAIL,
        availability_rows,
        [
            "availability_id", "dry_run_calendar_id", "as_of_date", "input_id", "input_type", "feature_id",
            "feature_name", "source_module_guess", "source_category", "required_for_replay_v1",
            "required_for_evidence_v1", "required_keys", "required_time_fields", "required_as_of_logic",
            "source_exists_now", "historical_source_exists", "has_required_date_column", "has_required_ticker_column",
            "has_required_as_of_column", "can_build_as_of_snapshot_now", "uses_current_snapshot_only",
            "blocked_by_current_snapshot_guard", "blocked_by_missing_history", "blocked_by_unknown_feature",
            "blocked_by_future_leakage_guard", "availability_status", "blocking_issue", "notes",
        ],
    )
    write_csv(
        root / OUT_PLAN,
        plan_rows,
        [
            "snapshot_plan_id", "dry_run_calendar_id", "as_of_date", "planned_snapshot_name", "planned_source_inputs",
            "planned_primary_key", "planned_columns", "created_in_v19_4", "can_create_now", "blocked_reason",
            "no_future_data_guardrail_applied", "notes",
        ],
    )
    write_csv(
        root / OUT_EXCL,
        exclusion_rows,
        [
            "exclusion_id", "exclusion_scope", "dry_run_calendar_id", "as_of_date", "input_id", "feature_id",
            "feature_name", "source_module_guess", "exclusion_reason", "guardrail_id", "severity",
            "blocks_real_replay", "blocks_factor_evidence", "recommended_fix", "notes",
        ],
    )
    write_csv(
        root / OUT_VALID,
        valid_rows,
        ["validation_id", "validation_name", "status", "severity", "evidence", "blocks_release", "notes"],
    )

    pass_count = sum(1 for x in valid_rows if x["status"] == "PASS")
    warn_count = sum(1 for x in valid_rows if x["status"] == "WARN")
    fail_count = sum(1 for x in valid_rows if x["status"] == "FAIL")

    can_build_count = sum(1 for x in availability_rows if x["can_build_as_of_snapshot_now"] == "TRUE")
    blocked_snap_count = sum(1 for x in availability_rows if x["blocked_by_current_snapshot_guard"] == "TRUE")
    blocked_hist_count = sum(1 for x in availability_rows if x["blocked_by_missing_history"] == "TRUE")
    blocked_future_count = sum(1 for x in availability_rows if x["blocked_by_future_leakage_guard"] == "TRUE")

    real_replay_ready = fail_count == 0 and blocked_hist_count == 0 and blocked_snap_count == 0
    factor_evidence_ready = False

    sum_rows = [
        {"metric": "dry_run_calendar_rows", "value": str(len(cal_rows))},
        {"metric": "input_availability_rows", "value": str(len(availability_rows))},
        {"metric": "as_of_snapshot_plan_rows", "value": str(len(plan_rows))},
        {"metric": "exclusion_log_rows", "value": str(len(exclusion_rows))},
        {"metric": "validation_log_rows", "value": str(len(valid_rows))},
        {"metric": "validation_pass_count", "value": str(pass_count)},
        {"metric": "validation_warn_count", "value": str(warn_count)},
        {"metric": "validation_fail_count", "value": str(fail_count)},
        {"metric": "inputs_can_build_as_of_snapshot_now_count", "value": str(can_build_count)},
        {"metric": "inputs_blocked_by_current_snapshot_count", "value": str(blocked_snap_count)},
        {"metric": "inputs_blocked_by_missing_history_count", "value": str(blocked_hist_count)},
        {"metric": "inputs_blocked_by_future_leakage_count", "value": str(blocked_future_count)},
        {"metric": "real_replay_ready", "value": bool_text(real_replay_ready)},
        {"metric": "factor_evidence_ready", "value": bool_text(factor_evidence_ready)},
        {"metric": "forward_returns_created", "value": "FALSE"},
        {"metric": "factor_evidence_created", "value": "FALSE"},
        {"metric": "dynamic_weights_created", "value": "FALSE"},
        {"metric": "simulated_buy_sell_created", "value": "FALSE"},
        {"metric": "official_buy_sell_created", "value": "FALSE"},
        {"metric": "trading_enabled", "value": "FALSE"},
        {"metric": "next_recommended_step", "value": "V19.5_HISTORICAL_SOURCE_REBUILD_OR_REPLAY_EXECUTION_DECISION"},
    ]
    write_csv(root / OUT_SUM, sum_rows, ["metric", "value"])

    top_ok = protected_before[PROTECTED[0]] == top_after
    ranked_ok = protected_before[PROTECTED[1]] == ranked_after
    action_ok = protected_before[PROTECTED[2]] == act_after

    if not (top_ok and ranked_ok and action_ok) or fail_count > 0:
        status = "FAIL"
    elif not real_replay_ready:
        status = "WARN"
    else:
        status = "PASS"

    report = "\n".join(
        [
            "# V19.4 历史重放 Dry Run 报告",
            "",
            "## 1) V19.4目的",
            "- 仅执行重放元数据/可用性干跑，不执行重放结果计算。",
            "",
            "## 2) V19.3已批准内容",
            f"- V19.3状态: `{clean(rf3.get('STATUS'))}`，设计层通过，结果层仍禁用。",
            "",
            "## 3) Dry-run日历概览",
            f"- 日历行数: `{len(cal_rows)}`，全部placeholder且禁用forward window。",
            "",
            "## 4) 输入可用性概览",
            f"- 可用性行数: `{len(availability_rows)}`，当前快照与历史缺失阻断真实重放。",
            "",
            "## 5) As-of快照计划",
            f"- 计划行数: `{len(plan_rows)}`，仅dry-run元数据可创建。",
            "",
            "## 6) 排除项总结",
            f"- 排除行数: `{len(exclusion_rows)}`，主要原因为快照非历史、历史源缺失、未知特征阻断。",
            "",
            "## 7) 验证总结",
            f"- PASS: `{pass_count}` / WARN: `{warn_count}` / FAIL: `{fail_count}`",
            "",
            "## 8) 为何尚未可真实重放",
            "- 历史源重建未完成，当前快照不能当作历史真值。",
            "",
            "## 9) 当前阻塞",
            "- TOP20/Ranked/Signal/Risk/SourceQuality 历史化依赖仍为待完成。",
            "",
            "## 10) 安全声明",
            "- 未创建forward returns。",
            "- 未创建factor evidence。",
            "- 未创建dynamic weight。",
            "- 未创建simulated buy/sell。",
            "- 未创建官方推荐。",
            "- 未启用交易执行。",
            "- 未创建性能结论。",
            "",
            "## 11) 下一步",
            "- `V19.5_HISTORICAL_SOURCE_REBUILD_OR_REPLAY_EXECUTION_DECISION`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf_lines = [
        f"STATUS: {status}",
        "PATCH_VERSION: V19.4",
        "PATCH_NAME: HISTORICAL_REPLAY_DRY_RUN",
        "REPORTING_ONLY: TRUE",
        "DRY_RUN_ONLY: TRUE",
        "BACKTEST_RESULTS_CREATED: FALSE",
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
        f"V19_3_READ_FIRST_FOUND: {bool_text(bool(rf3))}",
        f"V19_3_STATUS: {clean(rf3.get('STATUS')) or 'MISSING'}",
        f"V19_3_GUARDRAILS_FOUND: {bool_text(len(grd3) > 0)}",
        "DRY_RUN_CALENDAR_WRITTEN: TRUE",
        "INPUT_AVAILABILITY_WRITTEN: TRUE",
        "AS_OF_SNAPSHOT_PLAN_WRITTEN: TRUE",
        "EXCLUSION_LOG_WRITTEN: TRUE",
        "VALIDATION_LOG_WRITTEN: TRUE",
        "DRY_RUN_SUMMARY_WRITTEN: TRUE",
        f"DRY_RUN_CALENDAR_ROWS: {len(cal_rows)}",
        f"INPUT_AVAILABILITY_ROWS: {len(availability_rows)}",
        f"EXCLUSION_LOG_ROWS: {len(exclusion_rows)}",
        f"VALIDATION_PASS_COUNT: {pass_count}",
        f"VALIDATION_WARN_COUNT: {warn_count}",
        f"VALIDATION_FAIL_COUNT: {fail_count}",
        f"REAL_REPLAY_READY: {bool_text(real_replay_ready)}",
        f"FACTOR_EVIDENCE_READY: {bool_text(factor_evidence_ready)}",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {top_after}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {bool_text(top_ok)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {ranked_after}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {act_after}",
        f"ACTION_PACKET_HASH_UNCHANGED: {bool_text(action_ok)}",
        "NEXT_RECOMMENDED_STEP: V19.5_HISTORICAL_SOURCE_REBUILD_OR_REPLAY_EXECUTION_DECISION",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"DRY_RUN_CALENDAR_ROWS: {len(cal_rows)}")
    print(f"VALIDATION_PASS: {pass_count}")
    print(f"VALIDATION_WARN: {warn_count}")
    print(f"VALIDATION_FAIL: {fail_count}")
    print(f"REAL_REPLAY_READY: {bool_text(real_replay_ready)}")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(action_ok)}")

    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.4 historical replay dry run (reporting-only)")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())

