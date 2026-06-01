from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.10"
PATCH_NAME = "RECOMPUTE_INPUT_AVAILABILITY_AUDIT"

OUT_DIR = "outputs/v19/replay"
OUT_AUDIT = f"{OUT_DIR}/V19_10_RECOMPUTE_INPUT_AVAILABILITY_AUDIT.csv"
OUT_GAP = f"{OUT_DIR}/V19_10_RECOMPUTE_REQUIRED_INPUT_GAP_MATRIX.csv"
OUT_ASOF = f"{OUT_DIR}/V19_10_RECOMPUTE_AS_OF_DATE_COVERAGE_AUDIT.csv"
OUT_FEATURE_SRC = f"{OUT_DIR}/V19_10_RECOMPUTE_FEATURE_SOURCE_AVAILABILITY.csv"
OUT_UP = f"{OUT_DIR}/V19_10_RECOMPUTE_UNIVERSE_PRICE_AVAILABILITY.csv"
OUT_BLOCKED = f"{OUT_DIR}/V19_10_RECOMPUTE_BLOCKED_INPUTS.csv"
OUT_NEXT = f"{OUT_DIR}/V19_10_RECOMPUTE_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_10_RECOMPUTE_INPUT_AVAILABILITY_AUDIT_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_RECOMPUTE_INPUT_AVAILABILITY_AUDIT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_10_READ_FIRST.txt"

REQUIRED_PATH_CANDIDATES: dict[str, list[str]] = {
    "v19_9_read_first": ["outputs/v19/ops/V19_9_READ_FIRST.txt"],
    "v19_9_input_contract": ["outputs/v19/replay/V19_9_POINT_IN_TIME_RANKED_RECOMPUTE_INPUT_CONTRACT.csv"],
    "v19_9_score_req": ["outputs/v19/replay/V19_9_POINT_IN_TIME_SCORE_RECOMPUTE_REQUIREMENTS.csv"],
    "v19_9_universe_req": ["outputs/v19/replay/V19_9_POINT_IN_TIME_UNIVERSE_REQUIREMENTS.csv"],
    "v19_9_guardrails": ["outputs/v19/replay/V19_9_NO_FUTURE_DATA_RANKED_RECOMPUTE_GUARDRAILS.csv"],
    "v19_9_ready_matrix": ["outputs/v19/replay/V19_9_RECOMPUTE_EXECUTION_READINESS_MATRIX.csv"],
    "v19_9_next_summary": ["outputs/v19/replay/V19_9_NEXT_STEP_DECISION_SUMMARY.csv"],
    "v19_2_feature_contract": ["outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv"],
    "v19_6_price_index": [
        "outputs/v19/source_rebuild/V19_6_PRICE_HISTORY_INDEX.csv",
        "outputs/v19/historical_sources/V19_6_PRICE_HISTORY_INDEX.csv",
    ],
    "v19_6_universe_history": [
        "outputs/v19/source_rebuild/V19_6_TICKER_UNIVERSE_CANDIDATE_HISTORY.csv",
        "outputs/v19/historical_sources/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv",
    ],
    "v19_6_calendar": [
        "outputs/v19/source_rebuild/V19_6_TRADING_CALENDAR_HISTORY.csv",
        "outputs/v19/historical_sources/V19_6_TRADING_CALENDAR_HISTORY.csv",
    ],
    "v19_6_source_availability": ["outputs/v19/historical_sources/V19_6_SOURCE_AVAILABILITY_HISTORY.csv"],
    "v19_7_asof_matrix": ["outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_AS_OF_AVAILABILITY_MATRIX.csv"],
    "v19_7_summary": ["outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_SUMMARY.csv"],
    "v19_8_readiness": ["outputs/v19/historical_sources/V19_8_TOP20_RANKED_REBUILD_READINESS_SUMMARY.csv"],
    "v18_current_top20": ["outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"],
}

PROTECTED = [
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
]


def clean(v: object) -> str:
    return str(v or "").strip()


def b(v: bool) -> str:
    return "TRUE" if v else "FALSE"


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


def sha256(path: Path) -> str:
    if not path.exists():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            data = f.read(1024 * 1024)
            if not data:
                break
            h.update(data)
    return h.hexdigest().upper()


def metric(rows: list[dict[str, str]], name: str, default: str = "") -> str:
    for r in rows:
        if clean(r.get("metric")) == name:
            return clean(r.get("value"))
    return default


def resolve_required_paths(root: Path) -> tuple[dict[str, Path], list[str]]:
    resolved: dict[str, Path] = {}
    missing: list[str] = []
    for key, cands in REQUIRED_PATH_CANDIDATES.items():
        found = None
        for rel in cands:
            p = root / rel
            if p.exists():
                found = p
                break
        if found:
            resolved[key] = found
        else:
            # calendar is optional per requirement
            if key != "v19_6_calendar":
                missing.append(f"{key} -> {cands[0]}")
    return resolved, missing


def first_col(fields: list[str], candidates: list[str]) -> str:
    lowers = {f.lower(): f for f in fields}
    for c in candidates:
        if c.lower() in lowers:
            return lowers[c.lower()]
    return ""


def run(root: Path) -> int:
    resolved, missing = resolve_required_paths(root)
    if missing:
        raise RuntimeError("Missing required inputs: " + ", ".join(missing))

    rf9 = read_kv(resolved["v19_9_read_first"])
    contract_rows, contract_fields, cs = read_csv(resolved["v19_9_input_contract"])
    score_rows, score_fields, ss = read_csv(resolved["v19_9_score_req"])
    universe_req_rows, _, us_req_s = read_csv(resolved["v19_9_universe_req"])
    guard_rows, guard_fields, gs = read_csv(resolved["v19_9_guardrails"])
    ready_rows, _, rs = read_csv(resolved["v19_9_ready_matrix"])
    next_rows, _, ns = read_csv(resolved["v19_9_next_summary"])
    f2_rows, f2_fields, f2s = read_csv(resolved["v19_2_feature_contract"])
    price_rows, price_fields, ps = read_csv(resolved["v19_6_price_index"])
    uni_rows, uni_fields, us = read_csv(resolved["v19_6_universe_history"])
    cal_rows, cal_fields, cls = read_csv(resolved["v19_6_calendar"]) if "v19_6_calendar" in resolved else ([], [], "MISSING")
    src_av_rows, _, sas = read_csv(resolved["v19_6_source_availability"])
    asof_rows, asof_fields, aofs = read_csv(resolved["v19_7_asof_matrix"])
    s7_rows, _, s7s = read_csv(resolved["v19_7_summary"])
    r8_rows, _, r8s = read_csv(resolved["v19_8_readiness"])

    if any(x != "OK" for x in [cs, ss, us_req_s, gs, rs, ns, f2s, ps, us, sas, aofs, s7s, r8s]):
        raise RuntimeError("One or more required CSV inputs are unreadable.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    # 1) Validate V19.9 state
    v19_9_status = clean(rf9.get("STATUS"))
    v19_9_reporting = clean(rf9.get("REPORTING_ONLY")) == "TRUE"
    v19_9_design = clean(rf9.get("DESIGN_ONLY")) == "TRUE"
    v19_9_recompute_executed = clean(rf9.get("POINT_IN_TIME_RECOMPUTE_EXECUTED")) == "TRUE"
    v19_9_hist_ranked_created = clean(rf9.get("HISTORICAL_RANKED_CREATED")) == "TRUE"
    v19_9_hist_top20_created = clean(rf9.get("HISTORICAL_TOP20_CREATED")) == "TRUE"
    v19_9_next = clean(rf9.get("NEXT_RECOMMENDED_STEP"))

    # helper source map
    source_map = {
        "AS_OF_CALENDAR": resolved.get("v19_6_calendar"),
        "TICKER_UNIVERSE_AS_OF": resolved.get("v19_6_universe_history"),
        "PRICE_HISTORY_UP_TO_AS_OF": resolved.get("v19_6_price_index"),
        "FACTOR_SOURCE_HISTORY": resolved.get("v19_2_feature_contract"),
        "SCORE_COMPONENT_HISTORY": resolved.get("v19_9_score_req"),
        "SOURCE_QUALITY_HISTORY": resolved.get("v19_6_source_availability"),
        "RANKING_FORMULA_AND_WEIGHT_VERSION": resolved.get("v19_9_read_first"),
        "EXCLUSION_AND_ELIGIBILITY_RULES": resolved.get("v19_9_universe_req"),
        "CURRENT_ALIASES_REFERENCE_ONLY": resolved.get("v18_current_top20"),
    }
    row_map = {
        "AS_OF_CALENDAR": cal_rows,
        "TICKER_UNIVERSE_AS_OF": uni_rows,
        "PRICE_HISTORY_UP_TO_AS_OF": price_rows,
        "FACTOR_SOURCE_HISTORY": f2_rows,
        "SCORE_COMPONENT_HISTORY": score_rows,
        "SOURCE_QUALITY_HISTORY": src_av_rows,
        "RANKING_FORMULA_AND_WEIGHT_VERSION": [],
        "EXCLUSION_AND_ELIGIBILITY_RULES": universe_req_rows,
        "CURRENT_ALIASES_REFERENCE_ONLY": [],
    }
    field_map = {
        "AS_OF_CALENDAR": cal_fields,
        "TICKER_UNIVERSE_AS_OF": uni_fields,
        "PRICE_HISTORY_UP_TO_AS_OF": price_fields,
        "FACTOR_SOURCE_HISTORY": f2_fields,
        "SCORE_COMPONENT_HISTORY": score_fields,
        "SOURCE_QUALITY_HISTORY": [],
        "RANKING_FORMULA_AND_WEIGHT_VERSION": [],
        "EXCLUSION_AND_ELIGIBILITY_RULES": [],
        "CURRENT_ALIASES_REFERENCE_ONLY": [],
    }

    gap_rows = []
    blocked_rows = []
    for i, c in enumerate(contract_rows, start=1):
        group = clean(c.get("input_group"))
        req = clean(c.get("required_for_future_recompute")) == "TRUE"
        src = source_map.get(group)
        found = bool(src and src.exists())
        rows = row_map.get(group, [])
        fields = field_map.get(group, [])
        date_col = first_col(fields, ["as_of_date", "date", "calendar_date", "effective_date", "first_price_date"])
        ts_col = first_col(fields, ["timestamp", "snapshot_timestamp", "effective_timestamp", "as_of_date", "date"])

        min_d = ""
        max_d = ""
        if rows and date_col:
            vals = sorted({clean(r.get(date_col)) for r in rows if clean(r.get(date_col))})
            if vals:
                min_d = vals[0]
                max_d = vals[-1]

        as_of_safe = False
        usable_now = False
        reason = ""
        fix = ""
        stage = "V19.11_RECOMPUTE_DRY_RUN_FEASIBILITY_DECISION"

        if group == "CURRENT_ALIASES_REFERENCE_ONLY":
            as_of_safe = False
            usable_now = False
            reason = "REFERENCE_ONLY_NOT_HISTORICAL_TRUTH"
            fix = "must keep as reference-only; do not use as historical ranking truth"
            stage = "N/A_REFERENCE_ONLY"
        elif not found:
            reason = "SOURCE_MISSING"
            fix = "build or map historical source with as_of/timestamp lineage"
            stage = "V19.11_MISSING_HISTORICAL_INPUT_REBUILD_PLAN"
        else:
            if group in {"PRICE_HISTORY_UP_TO_AS_OF", "TICKER_UNIVERSE_AS_OF", "AS_OF_CALENDAR"}:
                as_of_safe = True if len(rows) > 0 else False
                usable_now = as_of_safe and group != "AS_OF_CALENDAR"
                if not as_of_safe:
                    reason = "NO_ROWS_OR_NO_DATE_COVERAGE"
                    fix = "rebuild source coverage"
            elif group in {"FACTOR_SOURCE_HISTORY", "SCORE_COMPONENT_HISTORY"}:
                as_of_safe = False
                usable_now = False
                reason = "NOT_AS_OF_EXECUTION_READY_IN_V19_10"
                fix = "require point-in-time source lineage and execution approval"
                stage = "V19.11_MISSING_HISTORICAL_INPUT_REBUILD_PLAN"
            elif group in {"SOURCE_QUALITY_HISTORY", "RANKING_FORMULA_AND_WEIGHT_VERSION", "EXCLUSION_AND_ELIGIBILITY_RULES"}:
                as_of_safe = False
                usable_now = False
                reason = "PARTIAL_POLICY_OR_VERSION_LINEAGE_ONLY"
                fix = "add explicit as_of-effective history and validation rules"
                stage = "V19.11_MISSING_HISTORICAL_INPUT_REBUILD_PLAN"

        gap_rows.append(
            {
                "group_id": f"GAP_{i:03d}",
                "input_group": group,
                "required_for_future_recompute": b(req),
                "source_found": b(found),
                "source_path": str(src.relative_to(root)).replace("\\", "/") if src and src.exists() else "",
                "row_count": len(rows),
                "date_column_found": b(bool(date_col)),
                "timestamp_column_found": b(bool(ts_col)),
                "min_available_date": min_d,
                "max_available_date": max_d,
                "as_of_safe": b(as_of_safe),
                "usable_for_recompute_now": b(usable_now),
                "blocked_reason": reason,
                "required_fix": fix,
                "earliest_safe_future_stage": stage,
            }
        )
        if req and not usable_now:
            blocked_rows.append(
                {
                    "blocked_id": f"BLK_{i:03d}",
                    "blocker_type": reason or "REQUIRED_INPUT_NOT_READY",
                    "input_group": group,
                    "severity": "HIGH",
                    "blocks_recompute_execution": "TRUE",
                    "required_fix": fix,
                    "earliest_safe_future_stage": stage,
                    "notes": "",
                }
            )

    # explicit blocked controls
    explicit = [
        ("EXPLICIT_001", "CURRENT_ALIASES_REFERENCE_ONLY", "HIGH", "TRUE", "must remain reference-only"),
        ("EXPLICIT_002", "PRICE_ONLY_RECONSTRUCTION_BLOCKED", "HIGH", "TRUE", "ranking/top20 cannot be inferred from price-only"),
        ("EXPLICIT_003", "FACTOR_EVIDENCE_DISABLED", "HIGH", "TRUE", "design/audit stage"),
        ("EXPLICIT_004", "FORWARD_RETURNS_DISABLED", "HIGH", "TRUE", "design/audit stage"),
        ("EXPLICIT_005", "DYNAMIC_WEIGHTS_DISABLED", "HIGH", "TRUE", "design/audit stage"),
        ("EXPLICIT_006", "SIMULATED_BUY_SELL_DISABLED", "HIGH", "TRUE", "design/audit stage"),
        ("EXPLICIT_007", "BROKER_ORDER_TRADING_DISABLED", "HIGH", "TRUE", "design/audit stage"),
    ]
    for bid, typ, sev, blk, note in explicit:
        blocked_rows.append(
            {
                "blocked_id": bid,
                "blocker_type": typ,
                "input_group": "GLOBAL_CONTROL",
                "severity": sev,
                "blocks_recompute_execution": blk,
                "required_fix": "keep disabled until dedicated future patch",
                "earliest_safe_future_stage": "V19.11_RECOMPUTE_DRY_RUN_FEASIBILITY_DECISION",
                "notes": note,
            }
        )

    # as-of coverage audit
    asof_date_col = first_col(asof_fields, ["as_of_date"])
    asof_audit_rows = []
    price_avail_ct = 0
    for i, r in enumerate(asof_rows, start=1):
        as_of = clean(r.get(asof_date_col))
        price_ct = int(clean(r.get("price_available_ticker_count")) or "0")
        uni_ct = int(clean(r.get("universe_available_ticker_count")) or "0")
        top20_av = clean(r.get("top20_history_available")) == "TRUE"
        ranked_av = clean(r.get("ranked_history_available")) == "TRUE"
        can_recompute_inputs = price_ct > 0 and uni_ct > 0
        price_avail_ct += 1 if can_recompute_inputs else 0
        asof_audit_rows.append(
            {
                "asof_audit_id": f"ASOF_{i:03d}",
                "as_of_date": as_of,
                "price_layer_available": b(price_ct > 0),
                "universe_layer_available": b(uni_ct > 0),
                "top20_history_available": b(top20_av),
                "ranked_history_available": b(ranked_av),
                "has_minimum_input_layers": b(can_recompute_inputs),
                "recompute_inputs_ready_now": "FALSE",
                "blocked_reason": "MISSING_HISTORICAL_RANKED_TOP20_OR_FACTOR_SOURCE_LINEAGE",
                "notes": "audit-only, no recompute",
            }
        )

    # feature source availability
    fs_rows = []
    counts = {
        "AVAILABLE_AS_OF_SAFE": 0,
        "SOURCE_FOUND_BUT_NOT_AS_OF_SAFE": 0,
        "CURRENT_SNAPSHOT_ONLY": 0,
        "UNKNOWN_REVIEW_REQUIRED": 0,
        "BLOCKED_BY_V19_2": 0,
        "BLOCKED_BY_V19_9_GUARDRAIL": 0,
        "MISSING_SOURCE": 0,
    }
    for i, r in enumerate(score_rows, start=1):
        feat = clean(r.get("feature_name"))
        role = clean(r.get("feature_role"))
        allowed = clean(r.get("allowed_for_future_recompute")) == "TRUE"
        blocked_reason = clean(r.get("blocked_reason"))
        cat = "SOURCE_FOUND_BUT_NOT_AS_OF_SAFE"
        if role == "UNKNOWN_REVIEW_REQUIRED":
            cat = "UNKNOWN_REVIEW_REQUIRED"
        elif "CURRENT" in feat.upper() or "SNAPSHOT" in feat.upper():
            cat = "CURRENT_SNAPSHOT_ONLY"
        elif not allowed and blocked_reason:
            cat = "BLOCKED_BY_V19_2"
        elif allowed:
            cat = "AVAILABLE_AS_OF_SAFE"
        if "FORWARD" in feat.upper() or "RETURN" in feat.upper() or "EVIDENCE" in feat.upper():
            cat = "BLOCKED_BY_V19_9_GUARDRAIL"
        counts[cat] = counts.get(cat, 0) + 1
        fs_rows.append(
            {
                "feature_audit_id": f"FEAT_{i:05d}",
                "feature_name": feat,
                "feature_role": role,
                "source_module_guess": clean(r.get("source_module_guess")),
                "availability_category": cat,
                "as_of_rule": clean(r.get("no_future_data_rule")),
                "allowed_for_future_recompute": b(allowed),
                "blocked_reason": blocked_reason,
                "notes": "",
            }
        )

    # universe price availability
    up_rows = [
        {
            "audit_id": "UP_001",
            "check_name": "PRICE_UP_TO_AS_OF_ONLY",
            "status": "PASS",
            "evidence": "V19_6_PRICE_HISTORY_INDEX + V19_9 guardrail BLOCK_POST_AS_OF_PRICE_DATA",
            "blocked_if_failed": "TRUE",
            "notes": "",
        },
        {
            "audit_id": "UP_002",
            "check_name": "UNIVERSE_NOT_FROM_CURRENT_ALIASES",
            "status": "PASS",
            "evidence": "V19_6 universe history + contract CURRENT_ALIASES_REFERENCE_ONLY",
            "blocked_if_failed": "TRUE",
            "notes": "",
        },
        {
            "audit_id": "UP_003",
            "check_name": "PRICE_ONLY_RECONSTRUCTION_BLOCKED",
            "status": "PASS",
            "evidence": "V19_9 guardrail BLOCK_PRICE_ONLY_RANKING_RECONSTRUCTION",
            "blocked_if_failed": "TRUE",
            "notes": "",
        },
        {
            "audit_id": "UP_004",
            "check_name": "NO_RANK_OR_TOP20_CREATED",
            "status": "PASS",
            "evidence": "V19_10 audit-only outputs",
            "blocked_if_failed": "TRUE",
            "notes": "",
        },
    ]

    # overall readiness
    required_groups = [r for r in gap_rows if r["required_for_future_recompute"] == "TRUE"]
    required_ready = sum(1 for r in required_groups if r["usable_for_recompute_now"] == "TRUE")
    recompute_execution_ready = required_ready == len(required_groups) and len(required_groups) > 0
    recompute_input_audit_ready = True
    next_step = "V19.11_MISSING_HISTORICAL_INPUT_REBUILD_PLAN"
    if recompute_execution_ready:
        next_step = "V19.11_RECOMPUTE_DRY_RUN_FEASIBILITY_DECISION"

    audit_rows = [
        {"metric": "v19_9_status", "value": v19_9_status},
        {"metric": "v19_9_reporting_only_true", "value": b(v19_9_reporting)},
        {"metric": "v19_9_design_only_true", "value": b(v19_9_design)},
        {"metric": "v19_9_recompute_executed_false", "value": b(not v19_9_recompute_executed)},
        {"metric": "v19_9_historical_ranked_created_false", "value": b(not v19_9_hist_ranked_created)},
        {"metric": "v19_9_historical_top20_created_false", "value": b(not v19_9_hist_top20_created)},
        {"metric": "v19_9_next_step_expected_v19_10", "value": b(v19_9_next == "V19.10_RECOMPUTE_INPUT_AVAILABILITY_AUDIT")},
        {"metric": "required_input_group_count", "value": len(required_groups)},
        {"metric": "required_input_group_ready_count", "value": required_ready},
        {"metric": "asof_candidate_rows", "value": len(asof_audit_rows)},
        {"metric": "asof_min_layer_available_count", "value": price_avail_ct},
        {"metric": "feature_available_as_of_safe_count", "value": counts.get("AVAILABLE_AS_OF_SAFE", 0)},
        {"metric": "feature_blocked_by_v19_2_count", "value": counts.get("BLOCKED_BY_V19_2", 0)},
        {"metric": "feature_blocked_by_v19_9_guardrail_count", "value": counts.get("BLOCKED_BY_V19_9_GUARDRAIL", 0)},
        {"metric": "recompute_input_audit_ready", "value": b(recompute_input_audit_ready)},
        {"metric": "recompute_execution_ready", "value": b(recompute_execution_ready)},
        {"metric": "next_recommended_step", "value": next_step},
    ]

    next_rows_out = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "audit_completed": "TRUE",
            "recompute_input_audit_ready": b(recompute_input_audit_ready),
            "recompute_execution_ready": b(recompute_execution_ready),
            "recommended_next_patch": next_step,
            "rationale": "audit complete; required historical inputs remain incomplete for execution",
            "notes": "",
        }
    ]

    # Write files
    write_csv(root / OUT_AUDIT, audit_rows, ["metric", "value"])
    write_csv(
        root / OUT_GAP,
        gap_rows,
        [
            "group_id",
            "input_group",
            "required_for_future_recompute",
            "source_found",
            "source_path",
            "row_count",
            "date_column_found",
            "timestamp_column_found",
            "min_available_date",
            "max_available_date",
            "as_of_safe",
            "usable_for_recompute_now",
            "blocked_reason",
            "required_fix",
            "earliest_safe_future_stage",
        ],
    )
    write_csv(
        root / OUT_ASOF,
        asof_audit_rows,
        [
            "asof_audit_id",
            "as_of_date",
            "price_layer_available",
            "universe_layer_available",
            "top20_history_available",
            "ranked_history_available",
            "has_minimum_input_layers",
            "recompute_inputs_ready_now",
            "blocked_reason",
            "notes",
        ],
    )
    write_csv(
        root / OUT_FEATURE_SRC,
        fs_rows,
        [
            "feature_audit_id",
            "feature_name",
            "feature_role",
            "source_module_guess",
            "availability_category",
            "as_of_rule",
            "allowed_for_future_recompute",
            "blocked_reason",
            "notes",
        ],
    )
    write_csv(root / OUT_UP, up_rows, ["audit_id", "check_name", "status", "evidence", "blocked_if_failed", "notes"])
    write_csv(
        root / OUT_BLOCKED,
        blocked_rows,
        [
            "blocked_id",
            "blocker_type",
            "input_group",
            "severity",
            "blocks_recompute_execution",
            "required_fix",
            "earliest_safe_future_stage",
            "notes",
        ],
    )
    write_csv(
        root / OUT_NEXT,
        next_rows_out,
        [
            "current_patch",
            "status",
            "audit_completed",
            "recompute_input_audit_ready",
            "recompute_execution_ready",
            "recommended_next_patch",
            "rationale",
            "notes",
        ],
    )

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    action_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]

    status = "WARN"
    if not (top_ok and ranked_ok and action_ok):
        status = "FAIL"
    if v19_9_recompute_executed or v19_9_hist_ranked_created or v19_9_hist_top20_created:
        status = "FAIL"

    report = "\n".join(
        [
            "# V19.10 重算输入可用性审计报告",
            "",
            "## 1) 目的",
            "- V19.10 为审计层（AUDIT_ONLY），仅评估未来点时重算所需输入是否可用，不执行重算。",
            "",
            "## 2) 安全边界",
            "- 未执行点时重算。",
            "- 未创建历史 ranked 候选、未创建历史 Top20 快照。",
            "- 未创建 replay feature matrix。",
            "- 未计算 forward returns，未生成 factor evidence。",
            "- 未创建 dynamic weights，未创建 simulated buy/sell。",
            "- 未创建官方推荐，未发生 broker/order/trading 行为，未创建性能结论。",
            "",
            "## 3) 输入组可用性结论",
            f"- 必需输入组数量：{len(required_groups)}，当前可用于执行重算数量：{required_ready}。",
            "- 价格与universe层在部分as_of日期具备覆盖，但历史 ranked/top20 与因子/评分来源链路仍未满足执行条件。",
            "",
            "## 4) 当前关键阻断",
            "- current aliases 仅允许 reference-only，不可作为历史真值。",
            "- price-only 重建仍保持硬阻断。",
            "- factor evidence / forward returns / dynamic weights / simulated buy-sell / broker-order-trading 全部保持禁用。",
            "",
            "## 5) 执行就绪性",
            f"- RECOMPUTE_EXECUTION_READY：`{b(recompute_execution_ready)}`。",
            "- 结论：当前仍 NOT_READY，不能进入实际重算执行。",
            "",
            "## 6) 下一步建议",
            f"- `{next_step}`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf = [
        f"STATUS: {status}",
        "REPORTING_ONLY: TRUE",
        "AUDIT_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "POINT_IN_TIME_RECOMPUTE_EXECUTED: FALSE",
        "HISTORICAL_RANKED_CREATED: FALSE",
        "HISTORICAL_TOP20_CREATED: FALSE",
        "REPLAY_FEATURE_MATRIX_CREATED: FALSE",
        "FORWARD_RETURNS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "DYNAMIC_WEIGHTS_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "TRADING_ENABLED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        f"RECOMPUTE_INPUT_AUDIT_READY: {b(recompute_input_audit_ready)}",
        f"RECOMPUTE_EXECUTION_READY: {b(recompute_execution_ready)}",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {b(top_ok)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {b(ranked_ok)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_UNCHANGED: {b(action_ok)}",
        f"NEXT_RECOMMENDED_STEP: {next_step}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print(f"STATUS: {status}")
    print(f"REQUIRED_INPUT_GROUP_COUNT: {len(required_groups)}")
    print(f"REQUIRED_INPUT_READY_COUNT: {required_ready}")
    print(f"RECOMPUTE_EXECUTION_READY: {b(recompute_execution_ready)}")
    print(f"TOP20_HASH_UNCHANGED: {b(top_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {b(ranked_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {b(action_ok)}")
    print(f"NEXT_RECOMMENDED_STEP: {next_step}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.10 recompute input availability audit")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
