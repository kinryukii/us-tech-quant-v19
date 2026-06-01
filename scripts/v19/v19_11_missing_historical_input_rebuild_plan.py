from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.11"
PATCH_NAME = "MISSING_HISTORICAL_INPUT_REBUILD_PLAN"

OUT_DIR = "outputs/v19/replay"
OUT_PLAN = f"{OUT_DIR}/V19_11_MISSING_HISTORICAL_INPUT_REBUILD_PLAN.csv"
OUT_PRIORITY = f"{OUT_DIR}/V19_11_REBUILD_PRIORITY_MATRIX.csv"
OUT_DEP = f"{OUT_DIR}/V19_11_HISTORICAL_INPUT_DEPENDENCY_MAP.csv"
OUT_VALID = f"{OUT_DIR}/V19_11_REBUILD_VALIDATION_REQUIREMENTS.csv"
OUT_RISK = f"{OUT_DIR}/V19_11_REBUILD_BLOCKERS_AND_RISKS.csv"
OUT_STAGE = f"{OUT_DIR}/V19_11_SAFE_STAGE_SEQUENCE.csv"
OUT_NEXT = f"{OUT_DIR}/V19_11_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_11_MISSING_HISTORICAL_INPUT_REBUILD_PLAN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_MISSING_HISTORICAL_INPUT_REBUILD_PLAN.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_11_READ_FIRST.txt"

REQ: dict[str, list[str]] = {
    "v19_10_read_first": ["outputs/v19/ops/V19_10_READ_FIRST.txt"],
    "v19_10_audit": ["outputs/v19/replay/V19_10_RECOMPUTE_INPUT_AVAILABILITY_AUDIT.csv"],
    "v19_10_gap": ["outputs/v19/replay/V19_10_RECOMPUTE_REQUIRED_INPUT_GAP_MATRIX.csv"],
    "v19_10_asof": ["outputs/v19/replay/V19_10_RECOMPUTE_AS_OF_DATE_COVERAGE_AUDIT.csv"],
    "v19_10_feature": ["outputs/v19/replay/V19_10_RECOMPUTE_FEATURE_SOURCE_AVAILABILITY.csv"],
    "v19_10_up": ["outputs/v19/replay/V19_10_RECOMPUTE_UNIVERSE_PRICE_AVAILABILITY.csv"],
    "v19_10_blocked": ["outputs/v19/replay/V19_10_RECOMPUTE_BLOCKED_INPUTS.csv"],
    "v19_10_next": ["outputs/v19/replay/V19_10_RECOMPUTE_NEXT_STEP_DECISION_SUMMARY.csv"],
    "v19_9_guardrails": ["outputs/v19/replay/V19_9_NO_FUTURE_DATA_RANKED_RECOMPUTE_GUARDRAILS.csv"],
    "v19_2_contract": ["outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv"],
    "v19_6_price": [
        "outputs/v19/source_rebuild/V19_6_PRICE_HISTORY_INDEX.csv",
        "outputs/v19/historical_sources/V19_6_PRICE_HISTORY_INDEX.csv",
    ],
    "v19_6_uni": [
        "outputs/v19/source_rebuild/V19_6_TICKER_UNIVERSE_CANDIDATE_HISTORY.csv",
        "outputs/v19/historical_sources/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv",
    ],
    "v18_top20": ["outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"],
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
                return [dict(x) for x in r], list(r.fieldnames or []), "OK"
        except Exception:
            continue
    return [], [], "UNREADABLE"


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


def sha256(path: Path) -> str:
    if not path.exists():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            x = f.read(1024 * 1024)
            if not x:
                break
            h.update(x)
    return h.hexdigest().upper()


def resolve(root: Path) -> tuple[dict[str, Path], list[str]]:
    out: dict[str, Path] = {}
    miss: list[str] = []
    for k, cands in REQ.items():
        chosen = None
        for rel in cands:
            p = root / rel
            if p.exists():
                chosen = p
                break
        if chosen:
            out[k] = chosen
        else:
            miss.append(f"{k}->{cands[0]}")
    return out, miss


def run(root: Path) -> int:
    resolved, miss = resolve(root)
    if miss:
        raise RuntimeError("Missing required inputs: " + ", ".join(miss))

    rf10 = read_kv(resolved["v19_10_read_first"])
    audit_rows, _, a_s = read_csv(resolved["v19_10_audit"])
    gap_rows, _, g_s = read_csv(resolved["v19_10_gap"])
    asof_rows, _, ao_s = read_csv(resolved["v19_10_asof"])
    feat_rows, _, f_s = read_csv(resolved["v19_10_feature"])
    up_rows, _, up_s = read_csv(resolved["v19_10_up"])
    blk_rows, _, b_s = read_csv(resolved["v19_10_blocked"])
    next_rows, _, n_s = read_csv(resolved["v19_10_next"])
    guard_rows, _, gr_s = read_csv(resolved["v19_9_guardrails"])
    _, _, c_s = read_csv(resolved["v19_2_contract"])
    price_rows, _, p_s = read_csv(resolved["v19_6_price"])
    uni_rows, _, u_s = read_csv(resolved["v19_6_uni"])
    if any(s != "OK" for s in [a_s, g_s, ao_s, f_s, up_s, b_s, n_s, gr_s, c_s, p_s, u_s]):
        raise RuntimeError("Unreadable required input CSV.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    # validate V19.10 state
    v10_status = clean(rf10.get("STATUS"))
    v10_reporting = clean(rf10.get("REPORTING_ONLY")) == "TRUE"
    v10_audit_only = clean(rf10.get("AUDIT_ONLY")) == "TRUE"
    v10_design_only = clean(rf10.get("DESIGN_ONLY")) == "TRUE"
    v10_audit_ready = clean(rf10.get("RECOMPUTE_INPUT_AUDIT_READY")) == "TRUE"
    v10_exec_ready = clean(rf10.get("RECOMPUTE_EXECUTION_READY")) == "TRUE"
    v10_next = clean(rf10.get("NEXT_RECOMMENDED_STEP"))

    # groups and planning rows
    wanted_groups = [
        "FACTOR_SOURCE_HISTORY",
        "SCORE_COMPONENT_HISTORY",
        "SOURCE_QUALITY_HISTORY",
        "RANKING_FORMULA_AND_WEIGHT_VERSION",
        "EXCLUSION_AND_ELIGIBILITY_RULES",
        "AS_OF_CALENDAR",
        "CURRENT_ALIASES_REFERENCE_ONLY",
        "PRICE_HISTORY_UP_TO_AS_OF",
        "TICKER_UNIVERSE_AS_OF",
    ]
    gap_by_group = {clean(r.get("input_group")): r for r in gap_rows}

    plan_rows = []
    prio_rows = []
    for idx, g in enumerate(wanted_groups, start=1):
        r = gap_by_group.get(g, {})
        source_found = clean(r.get("source_found")) == "TRUE"
        blocked_reason = clean(r.get("blocked_reason")) or "UNKNOWN"
        usable_now = clean(r.get("usable_for_recompute_now")) == "TRUE"

        if g in {"PRICE_HISTORY_UP_TO_AS_OF", "TICKER_UNIVERSE_AS_OF"}:
            rebuild_type = "REFERENCE_DEPENDENCY_ALREADY_AVAILABLE"
            can_rebuild_v11 = False
            exec_allowed_now = False
            prio = "P3"
            stage = "N/A_REFERENCE_READY"
            why = "already available as dependency; V19.11 does not execute rebuild"
        elif g == "CURRENT_ALIASES_REFERENCE_ONLY":
            rebuild_type = "NON_REBUILDABLE_FOR_HISTORICAL_TRUTH"
            can_rebuild_v11 = False
            exec_allowed_now = False
            prio = "P0"
            stage = "N/A_REFERENCE_ONLY"
            why = "must remain reference-only; cannot be historical truth"
        elif g == "AS_OF_CALENDAR":
            rebuild_type = "AS_OF_EXECUTION_CALENDAR_QUALIFICATION"
            can_rebuild_v11 = False
            exec_allowed_now = False
            prio = "P1"
            stage = "V19.12+"
            why = "coverage exists but execution readiness chain incomplete"
        elif g in {"FACTOR_SOURCE_HISTORY", "SCORE_COMPONENT_HISTORY"}:
            rebuild_type = "HISTORICAL_LINEAGE_REBUILD_REQUIRED"
            can_rebuild_v11 = False
            exec_allowed_now = False
            prio = "P0"
            stage = "V19.12+"
            why = "as_of-safe lineage not execution-ready"
        elif g in {"SOURCE_QUALITY_HISTORY", "RANKING_FORMULA_AND_WEIGHT_VERSION", "EXCLUSION_AND_ELIGIBILITY_RULES"}:
            rebuild_type = "POLICY_VERSION_LINEAGE_REBUILD_REQUIRED"
            can_rebuild_v11 = False
            exec_allowed_now = False
            prio = "P1"
            stage = "V19.14+"
            why = "partial policy/version lineage, not execution-safe yet"
        else:
            rebuild_type = "UNKNOWN"
            can_rebuild_v11 = False
            exec_allowed_now = False
            prio = "P2"
            stage = "V19.15+"
            why = "conservative hold"

        required_artifacts = clean(r.get("source_path"))
        if not required_artifacts:
            required_artifacts = "historical source artifacts with as_of/effective lineage"

        plan_rows.append(
            {
                "input_group": g,
                "current_v19_10_status": "USABLE_NOW" if usable_now else "NOT_READY",
                "source_found": b(source_found),
                "current_blocked_reason": blocked_reason,
                "required_rebuild_type": rebuild_type,
                "can_rebuild_in_v19_11": b(can_rebuild_v11),
                "rebuild_execution_allowed_now": b(exec_allowed_now),
                "required_source_artifacts": required_artifacts,
                "required_timestamp_fields": "as_of_date/effective_date/snapshot_timestamp",
                "required_as_of_rule": "all contributing timestamps must be <= as_of_date",
                "dependency_on_existing_artifacts": "V19_6 price/universe + V19_9 contract/guardrails + V19_10 audit",
                "validation_acceptance_criteria": "non-zero rows + timestamp lineage + no future leakage + guardrail compliance",
                "priority_level": prio,
                "earliest_safe_execution_stage": stage,
                "why_not_executable_now": why,
            }
        )
        prio_rows.append(
            {
                "priority_level": prio,
                "input_group": g,
                "reason": why,
                "required_before_stage": "recompute dry-run" if prio in {"P0", "P1"} else "later validation/reporting",
                "notes": "",
            }
        )

    # dependency map
    dep_rows = [
        ("AS_OF_CALENDAR", "POINT_IN_TIME_RANKED_RECOMPUTE", "REQUIRED", "calendar gating for as_of-safe joins"),
        ("TICKER_UNIVERSE_AS_OF", "POINT_IN_TIME_RANKED_RECOMPUTE", "REQUIRED", "universe layer is base dependency"),
        ("PRICE_HISTORY_UP_TO_AS_OF", "POINT_IN_TIME_RANKED_RECOMPUTE", "REQUIRED", "price layer required before scoring"),
        ("FACTOR_SOURCE_HISTORY", "POINT_IN_TIME_FACTOR_SCORING", "REQUIRED", "missing as_of-safe factor lineage"),
        ("SCORE_COMPONENT_HISTORY", "POINT_IN_TIME_COMPOSITE_SCORE_REBUILD", "REQUIRED", "component history incomplete"),
        ("RANKING_FORMULA_AND_WEIGHT_VERSION", "POINT_IN_TIME_COMPOSITE_SCORE_REBUILD", "REQUIRED", "formula version lineage missing"),
        ("EXCLUSION_AND_ELIGIBILITY_RULES", "POINT_IN_TIME_UNIVERSE_SELECTION", "REQUIRED", "eligibility lineage incomplete"),
        ("SOURCE_QUALITY_HISTORY", "POINT_IN_TIME_FEATURE_ASSEMBLY", "REQUIRED", "source quality/freshness lineage partial"),
        ("POINT_IN_TIME_RANKED_RECOMPUTE", "FUTURE_TOPN_SELECTION", "BLOCKED", "recompute not ready"),
        ("FUTURE_TOPN_SELECTION", "FUTURE_REPLAY_HANDOFF", "BLOCKED", "topN cannot proceed before recompute readiness"),
    ]
    dep_out = [
        {
            "dependency_id": f"DEP_{i:03d}",
            "from_node": a,
            "to_node": b2,
            "dependency_type": t,
            "reason": r,
        }
        for i, (a, b2, t, r) in enumerate(dep_rows, start=1)
    ]

    # validation requirements
    valid_checks = [
        "SOURCE_FILE_EXISTS",
        "ROW_COUNT_NON_ZERO",
        "TICKER_OR_SECURITY_ID_PRESENT_WHERE_REQUIRED",
        "AS_OF_OR_EFFECTIVE_TIMESTAMP_PRESENT",
        "NO_POST_AS_OF_LEAKAGE",
        "CURRENT_ALIASES_NOT_HISTORICAL_TRUTH",
        "PRICE_ONLY_RECONSTRUCTION_NOT_USED",
        "V19_2_AND_V19_9_GUARDRAILS_PRESERVED",
        "PROTECTED_HASHES_UNCHANGED",
        "UTF8_REPORT_READABLE",
        "NO_RESULT_BEARING_OUTPUTS_IN_PLANNING_STAGE",
    ]
    valid_rows = [
        {
            "validation_id": f"VAL_{i:03d}",
            "validation_name": name,
            "applies_to": "all_rebuild_groups",
            "required_in_future_rebuild_stage": "TRUE",
            "must_pass_before_recompute_execution": "TRUE",
            "notes": "",
        }
        for i, name in enumerate(valid_checks, start=1)
    ]

    # blockers and risks
    risk_names = [
        "CURRENT_ALIASES_REFERENCE_ONLY",
        "MISSING_HISTORICAL_SCORE_COMPONENT_HISTORY",
        "MISSING_OR_UNSAFE_FACTOR_SOURCE_HISTORY",
        "MISSING_OR_PARTIAL_SOURCE_QUALITY_FRESHNESS_HISTORY",
        "MISSING_FORMULA_WEIGHT_VERSION_LINEAGE",
        "MISSING_EXCLUSION_ELIGIBILITY_LINEAGE",
        "PRICE_ONLY_RECONSTRUCTION_BLOCKED",
        "FACTOR_EVIDENCE_DISABLED",
        "FORWARD_RETURNS_DISABLED",
        "DYNAMIC_WEIGHTS_DISABLED",
        "SIMULATED_BUY_SELL_DISABLED",
        "BROKER_ORDER_TRADING_DISABLED",
    ]
    risk_rows = [
        {
            "risk_id": f"RSK_{i:03d}",
            "risk_or_blocker": n,
            "severity": "HIGH",
            "blocks_recompute_execution": "TRUE",
            "required_mitigation": "address in staged rebuild plan before any recompute execution",
            "notes": "",
        }
        for i, n in enumerate(risk_names, start=1)
    ]

    # safe stage sequence
    stage_rows = [
        ("V19.12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD", "P0", "planned", "factor source lineage"),
        ("V19.13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN", "P0", "planned", "score component lineage"),
        ("V19.14_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD", "P1", "planned", "formula/weight lineage"),
        ("V19.15_SOURCE_QUALITY_HISTORY_REBUILD", "P1", "planned", "source quality/freshness"),
        ("V19.16_EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD", "P1", "planned", "eligibility lineage"),
        ("V19.17_RECOMPUTE_DRY_RUN_READINESS_REVIEW", "P0/P1 gate", "planned", "readiness gate only"),
    ]
    stage_out = [
        {
            "sequence_order": i,
            "future_stage": s,
            "priority_focus": p,
            "status_now": st,
            "purpose": pu,
        }
        for i, (s, p, st, pu) in enumerate(stage_rows, start=1)
    ]

    # readiness and next step
    rebuild_plan_ready = True
    rebuild_execution_ready = False
    recompute_execution_ready = False
    next_step = "V19.12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD"
    next_summary_rows = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "rebuild_plan_ready": b(rebuild_plan_ready),
            "rebuild_execution_ready": b(rebuild_execution_ready),
            "recompute_execution_ready": b(recompute_execution_ready),
            "recommended_next_patch": next_step,
            "rationale": "missing historical inputs identified; staged rebuild required before recompute",
            "notes": "",
        }
    ]

    write_csv(
        root / OUT_PLAN,
        plan_rows,
        [
            "input_group",
            "current_v19_10_status",
            "source_found",
            "current_blocked_reason",
            "required_rebuild_type",
            "can_rebuild_in_v19_11",
            "rebuild_execution_allowed_now",
            "required_source_artifacts",
            "required_timestamp_fields",
            "required_as_of_rule",
            "dependency_on_existing_artifacts",
            "validation_acceptance_criteria",
            "priority_level",
            "earliest_safe_execution_stage",
            "why_not_executable_now",
        ],
    )
    write_csv(
        root / OUT_PRIORITY,
        prio_rows,
        ["priority_level", "input_group", "reason", "required_before_stage", "notes"],
    )
    write_csv(
        root / OUT_DEP,
        dep_out,
        ["dependency_id", "from_node", "to_node", "dependency_type", "reason"],
    )
    write_csv(
        root / OUT_VALID,
        valid_rows,
        ["validation_id", "validation_name", "applies_to", "required_in_future_rebuild_stage", "must_pass_before_recompute_execution", "notes"],
    )
    write_csv(
        root / OUT_RISK,
        risk_rows,
        ["risk_id", "risk_or_blocker", "severity", "blocks_recompute_execution", "required_mitigation", "notes"],
    )
    write_csv(
        root / OUT_STAGE,
        stage_out,
        ["sequence_order", "future_stage", "priority_focus", "status_now", "purpose"],
    )
    write_csv(
        root / OUT_NEXT,
        next_summary_rows,
        ["current_patch", "status", "rebuild_plan_ready", "rebuild_execution_ready", "recompute_execution_ready", "recommended_next_patch", "rationale", "notes"],
    )

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    action_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]

    status = "WARN"
    if not (top_ok and ranked_ok and action_ok):
        status = "FAIL"

    report = "\n".join(
        [
            "# V19.11 缺失历史输入重建计划报告",
            "",
            "## 1) 目的",
            "- V19.11 为规划层（PLANNING_ONLY/REPORTING_ONLY/DESIGN_ONLY），仅输出缺失历史输入的重建计划，不执行重建与重算。",
            "",
            "## 2) 安全边界",
            "- 未执行历史输入重建。",
            "- 未执行点时重算。",
            "- 未创建历史 ranked/Top20。",
            "- 未创建 replay feature matrix。",
            "- 未计算 forward returns、未生成 factor evidence。",
            "- 未创建 dynamic weights、simulated buy/sell、官方推荐。",
            "- 未发生 broker/order/trading 行为，未创建性能结论。",
            "",
            "## 3) 缺失输入总结",
            "- 需优先补齐：FACTOR_SOURCE_HISTORY、SCORE_COMPONENT_HISTORY、RANKING_FORMULA_AND_WEIGHT_VERSION、SOURCE_QUALITY_HISTORY、EXCLUSION_AND_ELIGIBILITY_RULES。",
            "- AS_OF_CALENDAR 仍需执行就绪校验。",
            "- CURRENT_ALIASES_REFERENCE_ONLY 永远不能作为历史真值。",
            "- PRICE_HISTORY_UP_TO_AS_OF 与 TICKER_UNIVERSE_AS_OF 目前仅作为可用依赖层。",
            "",
            "## 4) 为什么重算仍被阻断",
            "- 缺少关键历史输入链路与 as_of 时间戳谱系，无法满足无未来数据约束。",
            "- price-only 重建被硬阻断，current aliases 仅可参考。",
            "",
            "## 5) 安全分期路线",
            "- V19.12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD",
            "- V19.13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN",
            "- V19.14_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD",
            "- V19.15_SOURCE_QUALITY_HISTORY_REBUILD",
            "- V19.16_EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD",
            "- V19.17_RECOMPUTE_DRY_RUN_READINESS_REVIEW",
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
        "PLANNING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "HISTORICAL_INPUT_REBUILD_EXECUTED: FALSE",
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
        f"REBUILD_PLAN_READY: {b(rebuild_plan_ready)}",
        f"REBUILD_EXECUTION_READY: {b(rebuild_execution_ready)}",
        f"RECOMPUTE_EXECUTION_READY: {b(recompute_execution_ready)}",
        f"V19_10_STATUS: {v10_status}",
        f"V19_10_REPORTING_ONLY_TRUE: {b(v10_reporting)}",
        f"V19_10_AUDIT_ONLY_TRUE: {b(v10_audit_only)}",
        f"V19_10_DESIGN_ONLY_TRUE: {b(v10_design_only)}",
        f"V19_10_RECOMPUTE_INPUT_AUDIT_READY_TRUE: {b(v10_audit_ready)}",
        f"V19_10_RECOMPUTE_EXECUTION_READY_FALSE: {b(not v10_exec_ready)}",
        f"V19_10_NEXT_STEP_EXPECTED: {b(v10_next == 'V19.11_MISSING_HISTORICAL_INPUT_REBUILD_PLAN')}",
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
    print(f"MISSING_INPUT_GROUP_COUNT: {len(plan_rows)}")
    print("REBUILD_PLAN_READY: TRUE")
    print("REBUILD_EXECUTION_READY: FALSE")
    print("RECOMPUTE_EXECUTION_READY: FALSE")
    print(f"TOP20_HASH_UNCHANGED: {b(top_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {b(ranked_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {b(action_ok)}")
    print(f"NEXT_RECOMMENDED_STEP: {next_step}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.11 missing historical input rebuild plan")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
