from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.9"
PATCH_NAME = "POINT_IN_TIME_RANKED_RECOMPUTE_DESIGN"

OUT_DIR = "outputs/v19/replay"
OUT_INPUT_CONTRACT = f"{OUT_DIR}/V19_9_POINT_IN_TIME_RANKED_RECOMPUTE_INPUT_CONTRACT.csv"
OUT_METHOD_DESIGN = f"{OUT_DIR}/V19_9_POINT_IN_TIME_RANKED_RECOMPUTE_METHOD_DESIGN.csv"
OUT_SCORE_REQ = f"{OUT_DIR}/V19_9_POINT_IN_TIME_SCORE_RECOMPUTE_REQUIREMENTS.csv"
OUT_UNIVERSE_REQ = f"{OUT_DIR}/V19_9_POINT_IN_TIME_UNIVERSE_REQUIREMENTS.csv"
OUT_GUARDRAILS = f"{OUT_DIR}/V19_9_NO_FUTURE_DATA_RANKED_RECOMPUTE_GUARDRAILS.csv"
OUT_READY = f"{OUT_DIR}/V19_9_RECOMPUTE_EXECUTION_READINESS_MATRIX.csv"
OUT_BLOCKED = f"{OUT_DIR}/V19_9_BLOCKED_RECOMPUTE_FEATURES.csv"
OUT_NEXT = f"{OUT_DIR}/V19_9_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_9_POINT_IN_TIME_RANKED_RECOMPUTE_DESIGN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_POINT_IN_TIME_RANKED_RECOMPUTE_DESIGN.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_9_READ_FIRST.txt"

REQUIRED_PATH_CANDIDATES: dict[str, list[str]] = {
    "v19_8_read_first": ["outputs/v19/ops/V19_8_READ_FIRST.txt"],
    "v19_8_readiness": [
        "outputs/v19/replay/V19_8_HISTORICAL_TOP20_RANKED_REBUILD_READINESS_SUMMARY.csv",
        "outputs/v19/historical_sources/V19_8_TOP20_RANKED_REBUILD_READINESS_SUMMARY.csv",
    ],
    "v19_8_feasibility": [
        "outputs/v19/replay/V19_8_HISTORICAL_TOP20_RANKED_REBUILD_FEASIBILITY_MATRIX.csv",
        "outputs/v19/historical_sources/V19_8_TOP20_RANKED_REBUILD_FEASIBILITY_MATRIX.csv",
    ],
    "v19_8_inventory": [
        "outputs/v19/replay/V19_8_HISTORICAL_TOP20_RANKED_SOURCE_INVENTORY.csv",
        "outputs/v19/historical_sources/V19_8_TOP20_RANKED_REBUILD_SOURCE_INVENTORY.csv",
    ],
    "v19_8_blockers": [
        "outputs/v19/replay/V19_8_HISTORICAL_TOP20_RANKED_BLOCKER_REPORT.csv",
        "outputs/v19/historical_sources/V19_8_TOP20_RANKED_REBUILD_BLOCKER_REPORT.csv",
    ],
    "v19_6_price_index": [
        "outputs/v19/source_rebuild/V19_6_PRICE_HISTORY_INDEX.csv",
        "outputs/v19/historical_sources/V19_6_PRICE_HISTORY_INDEX.csv",
    ],
    "v19_6_universe_hist": [
        "outputs/v19/source_rebuild/V19_6_TICKER_UNIVERSE_CANDIDATE_HISTORY.csv",
        "outputs/v19/historical_sources/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv",
    ],
    "v19_2_feature_contract": ["outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv"],
    "v18_current_top20": ["outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"],
    "v18_current_ranked": ["outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"],
}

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


def resolve_required_paths(root: Path) -> dict[str, Path]:
    resolved: dict[str, Path] = {}
    missing: list[str] = []
    for key, candidates in REQUIRED_PATH_CANDIDATES.items():
        found = None
        for rel in candidates:
            p = root / rel
            if p.exists():
                found = p
                break
        if not found:
            missing.append(f"{key} -> {candidates[0]}")
        else:
            resolved[key] = found
    if missing:
        raise RuntimeError("Missing required inputs: " + ", ".join(missing))
    return resolved


def run(root: Path) -> int:
    resolved = resolve_required_paths(root)

    rf8 = read_kv(resolved["v19_8_read_first"])
    readiness_rows, _, rs = read_csv(resolved["v19_8_readiness"])
    _, _, fs = read_csv(resolved["v19_8_feasibility"])
    _, _, is_ = read_csv(resolved["v19_8_inventory"])
    _, _, bs = read_csv(resolved["v19_8_blockers"])
    _, _, ps = read_csv(resolved["v19_6_price_index"])
    _, _, us = read_csv(resolved["v19_6_universe_hist"])
    feature_rows, _, cs = read_csv(resolved["v19_2_feature_contract"])
    _, _, ts = read_csv(resolved["v18_current_top20"])
    _, _, rks = read_csv(resolved["v18_current_ranked"])
    if any(s != "OK" for s in [rs, fs, is_, bs, ps, us, cs, ts, rks]):
        raise RuntimeError("One or more required CSV inputs are unreadable.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    v19_8_status = clean(rf8.get("STATUS")) or "MISSING"
    hist_ranked_ready = clean(metric(readiness_rows, "historical_ranked_rebuild_ready", "FALSE")) == "TRUE"
    hist_top20_ready = clean(metric(readiness_rows, "historical_top20_rebuild_ready", "FALSE")) == "TRUE"
    current_ref_ready = clean(metric(readiness_rows, "current_capture_reference_ready", "FALSE")) == "TRUE"
    price_only_allowed = clean(metric(readiness_rows, "price_only_reconstruction_allowed", "FALSE")) == "TRUE"

    input_contract_rows = [
        {
            "input_group": "AS_OF_CALENDAR",
            "required_for_future_recompute": "TRUE",
            "required_fields": "as_of_date,is_observed_trading_date",
            "source_reference": str(resolved["v19_6_universe_hist"].relative_to(root)).replace("\\", "/"),
            "point_in_time_rule": "as_of_date <= source_timestamp",
            "availability_status_now": "PARTIAL",
            "allowed_for_future_recompute": "TRUE",
            "notes": "calendar set must be explicit and deterministic",
        },
        {
            "input_group": "TICKER_UNIVERSE_AS_OF",
            "required_for_future_recompute": "TRUE",
            "required_fields": "as_of_date,ticker,eligibility_flags",
            "source_reference": str(resolved["v19_6_universe_hist"].relative_to(root)).replace("\\", "/"),
            "point_in_time_rule": "universe row date must be <= as_of_date",
            "availability_status_now": "PARTIAL",
            "allowed_for_future_recompute": "TRUE",
            "notes": "current top20/ranked cannot define historical universe",
        },
        {
            "input_group": "PRICE_HISTORY_UP_TO_AS_OF",
            "required_for_future_recompute": "TRUE",
            "required_fields": "ticker,date,close,source_file",
            "source_reference": str(resolved["v19_6_price_index"].relative_to(root)).replace("\\", "/"),
            "point_in_time_rule": "use only dates <= as_of_date",
            "availability_status_now": "AVAILABLE",
            "allowed_for_future_recompute": "TRUE",
            "notes": "price-only cannot reconstruct ranked/top20 by itself",
        },
        {
            "input_group": "FACTOR_SOURCE_HISTORY",
            "required_for_future_recompute": "TRUE",
            "required_fields": "factor_inputs,effective_timestamp",
            "source_reference": "V19_2_POINT_IN_TIME_FEATURE_CONTRACT",
            "point_in_time_rule": "effective timestamp <= as_of_date",
            "availability_status_now": "NOT_EXECUTABLE_YET",
            "allowed_for_future_recompute": "FALSE",
            "notes": "needs future point-in-time recompute execution layer",
        },
        {
            "input_group": "SCORE_COMPONENT_HISTORY",
            "required_for_future_recompute": "TRUE",
            "required_fields": "component_name,component_value,effective_timestamp",
            "source_reference": "V19_2_POINT_IN_TIME_FEATURE_CONTRACT",
            "point_in_time_rule": "component timestamp <= as_of_date",
            "availability_status_now": "PARTIAL",
            "allowed_for_future_recompute": "FALSE",
            "notes": "requires validated component lineage",
        },
        {
            "input_group": "SOURCE_QUALITY_HISTORY",
            "required_for_future_recompute": "TRUE",
            "required_fields": "source_name,as_of_date,quality_status",
            "source_reference": "V19_6_SOURCE_AVAILABILITY_HISTORY",
            "point_in_time_rule": "quality status must be as_of-scoped",
            "availability_status_now": "PARTIAL",
            "allowed_for_future_recompute": "TRUE",
            "notes": "",
        },
        {
            "input_group": "RANKING_FORMULA_AND_WEIGHT_VERSION",
            "required_for_future_recompute": "TRUE",
            "required_fields": "formula_version,weight_version,effective_date",
            "source_reference": "ops/read_first + code lineage",
            "point_in_time_rule": "version effective_date <= as_of_date",
            "availability_status_now": "PARTIAL",
            "allowed_for_future_recompute": "TRUE",
            "notes": "must freeze version per as_of",
        },
        {
            "input_group": "EXCLUSION_AND_ELIGIBILITY_RULES",
            "required_for_future_recompute": "TRUE",
            "required_fields": "rule_name,rule_value,effective_date",
            "source_reference": "ops/read_first + universe policy outputs",
            "point_in_time_rule": "rules must be as_of-effective only",
            "availability_status_now": "PARTIAL",
            "allowed_for_future_recompute": "TRUE",
            "notes": "",
        },
        {
            "input_group": "CURRENT_ALIASES_REFERENCE_ONLY",
            "required_for_future_recompute": "TRUE",
            "required_fields": "ticker,rank,score,current_snapshot_date",
            "source_reference": "V18 current top/ranked aliases",
            "point_in_time_rule": "reference-only, never historical truth",
            "availability_status_now": "AVAILABLE",
            "allowed_for_future_recompute": "FALSE",
            "notes": "for validation/diff only",
        },
    ]

    method_rows = []
    for i, (step, desc) in enumerate(
        [
            ("POINT_IN_TIME_UNIVERSE_SELECTION", "select eligible universe strictly by as_of-effective rules"),
            ("POINT_IN_TIME_FEATURE_ASSEMBLY", "assemble only features available at or before as_of"),
            ("POINT_IN_TIME_FACTOR_SCORING", "compute factor components from point-in-time inputs"),
            ("POINT_IN_TIME_COMPOSITE_SCORE_REBUILD", "rebuild composite score using frozen formula/weights"),
            ("POINT_IN_TIME_RANK_ASSIGNMENT", "assign ranked order from rebuilt composite scores"),
            ("POINT_IN_TIME_TOPN_SELECTION", "derive topN from same as_of ranked output"),
            ("VALIDATION_AND_DIFF_AGAINST_CURRENT_REFERENCE", "compare current snapshot for sanity only"),
            ("REPLAY_HANDOFF_BLOCKED_UNTIL_EXECUTION_APPROVED", "do not execute replay until readiness gates pass"),
        ],
        start=1,
    ):
        method_rows.append(
            {
                "step_id": f"MTH_{i:03d}",
                "method_step": step,
                "description": desc,
                "allowed_in_v19_9": "TRUE",
                "execution_enabled_now": "FALSE",
                "requires_no_future_guardrails": "TRUE",
                "notes": "design-only",
            }
        )

    score_req_rows = []
    blocked_feature_rows = []
    for i, r in enumerate(feature_rows, start=1):
        role = clean(r.get("feature_role")) or "UNKNOWN"
        fname = clean(r.get("feature_name"))
        src = clean(r.get("source_module_guess"))
        pit_ready = clean(r.get("point_in_time_ready_now")) == "TRUE"
        hist_rebuild = clean(r.get("requires_historical_rebuild")) == "TRUE"
        leak = clean(r.get("future_leakage_risk")) or "UNKNOWN"
        allowed_replay = clean(r.get("allowed_for_historical_replay_v1")) == "TRUE"
        allowed_evidence = clean(r.get("allowed_for_factor_evidence_v1")) == "TRUE"
        allowed_future_recompute = bool(pit_ready and allowed_replay and not hist_rebuild and leak != "HIGH")

        score_req_rows.append(
            {
                "requirement_id": f"SCR_{i:05d}",
                "feature_name": fname,
                "feature_role": role,
                "source_module_guess": src,
                "requires_as_of_or_effective_timestamp": "TRUE",
                "no_future_data_rule": "feature timestamp <= as_of_date",
                "missing_data_policy": "block_or_impute_with_explicit_flag",
                "allowed_for_future_recompute": bool_text(allowed_future_recompute),
                "blocked_reason": "" if allowed_future_recompute else "HIGH_LEAKAGE_OR_NOT_POINT_IN_TIME_READY",
                "notes": "derived from V19.2 contract; no restriction loosening",
            }
        )
        if not allowed_future_recompute:
            blocked_feature_rows.append(
                {
                    "blocked_id": f"BLF_{i:05d}",
                    "feature_name": fname,
                    "feature_role": role,
                    "source_module_guess": src,
                    "block_reason": "NOT_POINT_IN_TIME_READY_OR_RESTRICTED",
                    "requires_historical_rebuild": bool_text(hist_rebuild),
                    "future_leakage_risk": leak,
                    "allowed_for_factor_evidence_v1": bool_text(allowed_evidence),
                    "notes": "",
                }
            )

    universe_req_rows = [
        {
            "requirement_id": "UNI_001",
            "requirement_name": "UNIVERSE_AS_OF_DATE_REQUIRED",
            "required_fields": "as_of_date,ticker",
            "source_reference": str(resolved["v19_6_universe_hist"].relative_to(root)).replace("\\", "/"),
            "allowed_now": "TRUE",
            "execution_enabled_now": "FALSE",
            "notes": "design-only, no execution",
        },
        {
            "requirement_id": "UNI_002",
            "requirement_name": "EXCLUSION_RULES_AS_OF_REQUIRED",
            "required_fields": "rule_name,rule_value,effective_date",
            "source_reference": "policy and source quality history",
            "allowed_now": "TRUE",
            "execution_enabled_now": "FALSE",
            "notes": "",
        },
        {
            "requirement_id": "UNI_003",
            "requirement_name": "CURRENT_ALIASES_REFERENCE_ONLY",
            "required_fields": "ticker,rank,score",
            "source_reference": "V18 current aliases",
            "allowed_now": "TRUE",
            "execution_enabled_now": "FALSE",
            "notes": "must not be historical truth",
        },
        {
            "requirement_id": "UNI_004",
            "requirement_name": "PRICE_ONLY_MEMBERSHIP_INFERENCE_BLOCKED",
            "required_fields": "ticker,date,close",
            "source_reference": str(resolved["v19_6_price_index"].relative_to(root)).replace("\\", "/"),
            "allowed_now": "TRUE",
            "execution_enabled_now": "FALSE",
            "notes": "hard block for ranked/top20 reconstruction",
        },
    ]

    guardrail_rows = [
        ("GRD_001", "BLOCK_LATEST_CURRENT_SCORE_LEAKAGE", "must block latest/current score leakage into historical as_of recompute", "score component history must be point-in-time scoped with timestamp <= as_of_date", "prevents future leakage in historical score reconstruction"),
        ("GRD_002", "BLOCK_CURRENT_RANK_LEAKAGE", "must block using current rank as historical rank truth", "rank must be recomputed from point-in-time inputs for each as_of_date", "prevents rank leakage from current snapshot"),
        ("GRD_003", "BLOCK_CURRENT_TOP20_MEMBERSHIP_LEAKAGE", "must block using current Top20 membership as historical truth", "Top20 must be derived from historical as_of ranked output", "prevents current-membership leakage"),
        ("GRD_004", "BLOCK_POST_AS_OF_PRICE_DATA", "must block post-as_of price rows in historical recompute", "price data used must satisfy date <= as_of_date", "prevents look-ahead leakage from prices"),
        ("GRD_005", "BLOCK_POST_AS_OF_EVENT_RISK_DATA", "must block post-as_of event/risk data", "event/risk effective timestamp must be <= as_of_date", "prevents look-ahead leakage from event/risk inputs"),
        ("GRD_006", "BLOCK_FORWARD_RETURNS_USAGE", "V19.9 design stage cannot compute or use forward returns", "forward-return flow remains disabled until dedicated later patch", "prevents outcome leakage and premature performance logic"),
        ("GRD_007", "BLOCK_DYNAMIC_WEIGHTS_USAGE", "V19.9 design stage cannot produce dynamic weights", "dynamic weighting requires future explicit enablement and validation", "prevents unauthorized weighting behavior"),
        ("GRD_008", "BLOCK_SIMULATED_BUY_SELL_OUTPUTS", "V19.9 design stage cannot produce simulated buy/sell decisions", "simulation path remains blocked until replay and evidence gates pass", "prevents strategy decision output generation"),
        ("GRD_009", "BLOCK_OFFICIAL_RECOMMENDATION_GENERATION", "V19.9 design stage cannot create official recommendations", "official recommendation flow remains disabled", "prevents production recommendation side effects"),
        ("GRD_010", "BLOCK_PRICE_ONLY_RANKING_RECONSTRUCTION", "price-only data is insufficient to reconstruct ranked/top20 membership", "full point-in-time feature and score lineage must be available", "prevents invalid reconstruction from weak inputs"),
        ("GRD_011", "BLOCK_EXECUTION_UNTIL_REQUIRED_HISTORY_PRESENT", "execution cannot run until required historical inputs are complete", "all required input contract groups must be satisfied", "prevents unsafe execution when dependencies are incomplete"),
        ("GRD_012", "BLOCK_FACTOR_EVIDENCE_GENERATION", "V19.9 is design-only and must not generate factor evidence, efficacy claims, attribution, or outcome-based validation", "factor evidence stays disabled until dedicated later-stage workflow is approved", "prevents premature evidence generation and leakage from future outcomes"),
        ("GRD_013", "BLOCK_BROKER_ORDER_TRADING_BEHAVIOR", "V19.9 must not call broker APIs, create orders, enable trading, or modify execution behavior", "broker/order/trading pathways remain disabled", "prevents execution-side effects and live-trading behavior"),
        ("GRD_014", "BLOCK_POST_AS_OF_SOURCE_QUALITY_NEWS_DATA", "future recompute must not use source-quality/news/event/risk data with timestamp after as_of_date", "all source-quality/news/event/risk inputs must satisfy timestamp <= as_of_date", "prevents look-ahead leakage from non-price data domains"),
    ]
    guard_rows = [
        {
            "guardrail_id": gid,
            "guardrail_category": cat,
            "blocked_now": "TRUE",
            "execution_allowed_now": "FALSE",
            "applies_to_v19_9": "TRUE",
            "reason": reason,
            "required_future_condition": cond,
            "safety_effect": effect,
            "severity": "HIGH",
            "notes": "",
        }
        for gid, cat, reason, cond, effect in guardrail_rows
    ]

    hist_ranked_not_ready = not hist_ranked_ready
    hist_top20_not_ready = not hist_top20_ready
    recompute_allowed_now = False
    next_step = "V19.10_RECOMPUTE_INPUT_AVAILABILITY_AUDIT"
    if not hist_ranked_not_ready and not hist_top20_not_ready:
        next_step = "V19.10_POINT_IN_TIME_RANKED_RECOMPUTE_DRY_RUN"

    readiness_matrix_rows = [
        {
            "target": "POINT_IN_TIME_RANKED_RECOMPUTE_EXECUTION",
            "status": "NOT_READY",
            "can_execute_now": "FALSE",
            "blocking_issue": "HISTORICAL_RANKED_OR_TOP20_SEQUENCE_NOT_READY",
            "required_next_action": next_step,
            "notes": "",
        },
        {
            "target": "POINT_IN_TIME_TOP20_DERIVATION",
            "status": "NOT_READY",
            "can_execute_now": "FALSE",
            "blocking_issue": "HISTORICAL_TOP20_SEQUENCE_NOT_READY",
            "required_next_action": next_step,
            "notes": "",
        },
        {
            "target": "CURRENT_ALIAS_REFERENCE_CHECK",
            "status": "DESIGN_READY_ONLY",
            "can_execute_now": "FALSE",
            "blocking_issue": "REFERENCE_ONLY_NO_EXECUTION",
            "required_next_action": next_step,
            "notes": "",
        },
    ]

    next_summary_rows = [
        {
            "current_patch": "V19.9",
            "status": "WARN",
            "historical_ranked_ready": bool_text(hist_ranked_ready),
            "historical_top20_ready": bool_text(hist_top20_ready),
            "point_in_time_recompute_execution_allowed_now": "FALSE",
            "recommended_next_patch": next_step,
            "rationale": "conservative design complete, execution remains blocked",
            "notes": "",
        }
    ]

    write_csv(
        root / OUT_INPUT_CONTRACT,
        input_contract_rows,
        [
            "input_group",
            "required_for_future_recompute",
            "required_fields",
            "source_reference",
            "point_in_time_rule",
            "availability_status_now",
            "allowed_for_future_recompute",
            "notes",
        ],
    )
    write_csv(
        root / OUT_METHOD_DESIGN,
        method_rows,
        [
            "step_id",
            "method_step",
            "description",
            "allowed_in_v19_9",
            "execution_enabled_now",
            "requires_no_future_guardrails",
            "notes",
        ],
    )
    write_csv(
        root / OUT_SCORE_REQ,
        score_req_rows,
        [
            "requirement_id",
            "feature_name",
            "feature_role",
            "source_module_guess",
            "requires_as_of_or_effective_timestamp",
            "no_future_data_rule",
            "missing_data_policy",
            "allowed_for_future_recompute",
            "blocked_reason",
            "notes",
        ],
    )
    write_csv(
        root / OUT_UNIVERSE_REQ,
        universe_req_rows,
        ["requirement_id", "requirement_name", "required_fields", "source_reference", "allowed_now", "execution_enabled_now", "notes"],
    )
    write_csv(
        root / OUT_GUARDRAILS,
        guard_rows,
        [
            "guardrail_id",
            "guardrail_category",
            "blocked_now",
            "execution_allowed_now",
            "applies_to_v19_9",
            "reason",
            "required_future_condition",
            "safety_effect",
            "severity",
            "notes",
        ],
    )
    write_csv(root / OUT_READY, readiness_matrix_rows, ["target", "status", "can_execute_now", "blocking_issue", "required_next_action", "notes"])
    write_csv(
        root / OUT_BLOCKED,
        blocked_feature_rows,
        [
            "blocked_id",
            "feature_name",
            "feature_role",
            "source_module_guess",
            "block_reason",
            "requires_historical_rebuild",
            "future_leakage_risk",
            "allowed_for_factor_evidence_v1",
            "notes",
        ],
    )
    write_csv(
        root / OUT_NEXT,
        next_summary_rows,
        [
            "current_patch",
            "status",
            "historical_ranked_ready",
            "historical_top20_ready",
            "point_in_time_recompute_execution_allowed_now",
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
    if recompute_allowed_now or price_only_allowed:
        status = "FAIL"

    report = "\n".join(
        [
            "# V19.9 点时排名重算设计报告",
            "",
            "## 1) 目的",
            "- 本补丁仅产出设计与约束文档，不执行点时重算。",
            "",
            "## 2) V19.8 结论确认",
            f"- V19.8 状态：`{v19_8_status}`。",
            "- 历史 ranked 序列与历史 Top20 序列均未就绪（NOT_READY）。",
            f"- current capture 仅可参考：`{bool_text(current_ref_ready)}`。",
            f"- price-only 重建保持阻断：`{bool_text(not price_only_allowed)}`。",
            "",
            "## 3) 点时重算输入契约",
            "- 定义 as_of 日期集、as_of universe、as_of 前价格、因子源历史、评分组件历史、源质量历史、版本化公式/权重、以及 as_of 排除与资格规则。",
            "- 明确当前 Top20/当前 ranked 文件仅用于参考与对比，禁止作为历史真值。",
            "",
            "## 4) 方法设计",
            "- 包含 universe 选择、特征装配、因子评分、综合分重建、排序、TopN 选择、与当前参考对比验证。",
            "- 明确：在执行审批前，replay handoff 必须保持阻断。",
            "",
            "## 5) 无未来数据护栏",
            "- 显式阻断：当前分数泄漏、当前排名泄漏、当前 Top20 泄漏、post-as_of 价格数据、post-as_of 事件/风险/源质量/新闻数据。",
            "- 显式阻断：forward returns、factor evidence 生成、dynamic weights、simulated buy/sell、官方推荐生成、broker/order/trading 行为、price-only 排名重建。",
            "- 显式阻断：在必需历史输入未完整前，禁止执行重算。",
            "",
            "## 6) 执行就绪性",
            "- 当前结论保持 NOT_READY；V19.9 不允许执行点时重算。",
            "",
            "## 7) 安全声明",
            "- 未执行点时重算。",
            "- 未创建历史 ranked 候选。",
            "- 未创建历史 Top20 快照。",
            "- 未创建 replay feature matrix。",
            "- 未计算 forward returns。",
            "- 未生成 factor evidence。",
            "- 未创建 dynamic weights。",
            "- 未创建 simulated buy/sell 决策。",
            "- 未创建官方推荐。",
            "- 未发生 broker/order/trading 行为。",
            "- 未创建性能结论。",
            "",
            "## 8) 下一步建议",
            f"- `{next_step}`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf_lines = [
        f"STATUS: {status}",
        "REPORTING_ONLY: TRUE",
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
        f"V19_8_STATUS: {v19_8_status}",
        f"V19_8_HISTORICAL_RANKED_NOT_READY: {bool_text(not hist_ranked_ready)}",
        f"V19_8_HISTORICAL_TOP20_NOT_READY: {bool_text(not hist_top20_ready)}",
        f"CURRENT_CAPTURE_REFERENCE_ONLY: {bool_text(current_ref_ready)}",
        f"PRICE_ONLY_RECONSTRUCTION_BLOCKED: {bool_text(not price_only_allowed)}",
        "INPUT_CONTRACT_WRITTEN: TRUE",
        "METHOD_DESIGN_WRITTEN: TRUE",
        "SCORE_RECOMPUTE_REQUIREMENTS_WRITTEN: TRUE",
        "UNIVERSE_REQUIREMENTS_WRITTEN: TRUE",
        "NO_FUTURE_DATA_GUARDRAILS_WRITTEN: TRUE",
        "RECOMPUTE_EXECUTION_READINESS_MATRIX_WRITTEN: TRUE",
        "BLOCKED_RECOMPUTE_FEATURES_WRITTEN: TRUE",
        "NEXT_STEP_DECISION_SUMMARY_WRITTEN: TRUE",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {bool_text(top_ok)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_UNCHANGED: {bool_text(action_ok)}",
        f"NEXT_RECOMMENDED_STEP: {next_step}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"INPUT_CONTRACT_ROWS: {len(input_contract_rows)}")
    print(f"SCORE_REQUIREMENT_ROWS: {len(score_req_rows)}")
    print(f"BLOCKED_FEATURE_ROWS: {len(blocked_feature_rows)}")
    print("RECOMPUTE_EXECUTION_ALLOWED_NOW: FALSE")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(action_ok)}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.9 point-in-time ranked recompute design")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
