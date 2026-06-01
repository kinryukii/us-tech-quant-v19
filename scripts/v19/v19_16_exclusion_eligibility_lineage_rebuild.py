from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.16"
PATCH_NAME = "EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD"

OUT_DIR = "outputs/v19/replay"
OUT_INV = f"{OUT_DIR}/V19_16_EXCLUSION_ELIGIBILITY_SOURCE_INVENTORY.csv"
OUT_PLAN = f"{OUT_DIR}/V19_16_EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD_PLAN.csv"
OUT_CLASS = f"{OUT_DIR}/V19_16_EXCLUSION_ELIGIBILITY_CANDIDATE_SAFETY_CLASSIFICATION.csv"
OUT_SCAFFOLD = f"{OUT_DIR}/V19_16_EXCLUSION_ELIGIBILITY_MINIMAL_SCAFFOLD.csv"
OUT_VALID = f"{OUT_DIR}/V19_16_EXCLUSION_ELIGIBILITY_VALIDATION_REQUIREMENTS.csv"
OUT_BLOCK = f"{OUT_DIR}/V19_16_EXCLUSION_ELIGIBILITY_BLOCKERS.csv"
OUT_NEXT = f"{OUT_DIR}/V19_16_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_16_EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_16_READ_FIRST.txt"

REQ: dict[str, str] = {
    "v19_15_read_first": "outputs/v19/ops/V19_15_READ_FIRST.txt",
    "v19_15_next": "outputs/v19/replay/V19_15_NEXT_STEP_DECISION_SUMMARY.csv",
    "v19_15_blockers": "outputs/v19/replay/V19_15_SOURCE_QUALITY_HISTORY_BLOCKERS.csv",
    "v19_15_scaffold": "outputs/v19/replay/V19_15_SOURCE_QUALITY_HISTORY_MINIMAL_SCAFFOLD.csv",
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
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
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


def contains_any(items: list[str], needles: list[str]) -> bool:
    hay = " ".join(x.lower() for x in items)
    return any(n.lower() in hay for n in needles)


def first_col(fields: list[str], options: list[str]) -> str:
    m = {f.lower(): f for f in fields}
    for o in options:
        if o.lower() in m:
            return m[o.lower()]
    return ""


def run(root: Path) -> int:
    missing_req = [k for k, rel in REQ.items() if not (root / rel).exists()]
    if missing_req:
        raise RuntimeError("Missing required inputs: " + ", ".join(missing_req))

    rf15 = read_kv(root / REQ["v19_15_read_first"])
    _, _, s_next = read_csv(root / REQ["v19_15_next"])
    _, _, s_block = read_csv(root / REQ["v19_15_blockers"])
    v15_scaffold_rows, _, s_scaf = read_csv(root / REQ["v19_15_scaffold"])
    if any(s != "OK" for s in [s_next, s_block, s_scaf]):
        raise RuntimeError("Unreadable required V19.15 inputs.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    v15_status_ok = clean(rf15.get("STATUS")).upper() in {"WARN", "WARN_ACCEPTED_NO_PATCH_NEEDED"}
    required_false_flags = [
        "SOURCE_QUALITY_HISTORY_REBUILD_EXECUTED",
        "POINT_IN_TIME_RECOMPUTE_EXECUTED",
        "HISTORICAL_RANKED_CREATED",
        "HISTORICAL_TOP20_CREATED",
        "REPLAY_FEATURE_MATRIX_CREATED",
        "FORWARD_RETURNS_CREATED",
        "FACTOR_EVIDENCE_CREATED",
        "DYNAMIC_WEIGHTS_CREATED",
        "SIMULATED_BUY_SELL_CREATED",
        "OFFICIAL_RECOMMENDATION_CREATED",
        "BROKER_API_USED",
        "ORDER_EXECUTION_USED",
        "TRADING_ENABLED",
        "PERFORMANCE_CLAIMS_CREATED",
    ]
    v15_safe_boundary = all(clean(rf15.get(k)).upper() == "FALSE" for k in required_false_flags)
    prior_stage_ok = v15_status_ok and v15_safe_boundary

    prior_blocked_reason = ""
    if not prior_stage_ok:
        prior_blocked_reason = "V19_15_PRECONDITION_NOT_SATISFIED"
    elif v15_scaffold_rows and clean(v15_scaffold_rows[0].get("source_quality_history_id")) == "SQH_BLOCKED_001":
        prior_blocked_reason = "V19_15_SOURCE_QUALITY_HISTORY_BLOCKED_ONLY"

    candidates = [
        "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
        "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
        "outputs/v19/historical_sources/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv",
        "outputs/v19/replay/V19_10_RECOMPUTE_UNIVERSE_PRICE_AVAILABILITY.csv",
        "outputs/v19/replay/V19_10_RECOMPUTE_REQUIRED_INPUT_GAP_MATRIX.csv",
        "outputs/v19/replay/V19_11_HISTORICAL_INPUT_DEPENDENCY_MAP.csv",
        "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_SOURCE_INVENTORY.csv",
        "outputs/v19/replay/V19_13_SCORE_COMPONENT_HISTORY_SOURCE_INVENTORY.csv",
        "outputs/v19/replay/V19_14_FORMULA_WEIGHT_VERSION_SOURCE_INVENTORY.csv",
        "outputs/v19/replay/V19_15_SOURCE_QUALITY_HISTORY_SOURCE_INVENTORY.csv",
        "outputs/v19/registry/V19_0_ACTIVE_SOURCE_REGISTRY.csv",
        "outputs/v19/registry/V19_1_UNIVERSAL_FACTOR_REGISTRY.csv",
        "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv",
        "outputs/v19/read_center/V19_15_SOURCE_QUALITY_HISTORY_REBUILD_REPORT.md",
        "outputs/v19/read_center/V19_CURRENT_SOURCE_QUALITY_HISTORY_REBUILD.md",
        "outputs/v19/ops/V19_15_READ_FIRST.txt",
    ]

    name_terms = [
        "eligib",
        "exclu",
        "universe",
        "block",
        "risk",
        "event",
        "missing",
        "stale",
        "delist",
        "liquidity",
        "market_cap",
        "availability",
    ]
    for term in name_terms:
        for ext in ("csv", "md", "txt"):
            for p in (root / "outputs").rglob(f"*{term}*.{ext}"):
                rel = str(p.relative_to(root)).replace("\\", "/")
                if rel not in candidates:
                    candidates.append(rel)

    inv_rows: list[dict[str, object]] = []
    class_rows: list[dict[str, object]] = []
    scaffold_rows: list[dict[str, object]] = []
    safe_count = 0

    eligibility_terms = ["eligible", "eligibility", "allowed", "admissible", "qualified"]
    exclusion_terms = ["exclude", "exclusion", "excluded", "ineligible", "hard_lock", "blocked"]
    blocked_terms = ["blocked_reason", "blocker", "reason", "reject_reason", "exclusion_reason"]
    universe_terms = ["universe", "membership", "member", "candidate_universe", "ticker_universe"]
    price_filter_terms = ["price", "close", "volume", "liquidity", "market_cap", "stale", "delisted"]
    asof_terms = ["as_of_date", "effective_date", "snapshot_date", "date", "timestamp"]

    for i, rel in enumerate(candidates, start=1):
        p = root / rel
        exists = p.exists()
        suffix = p.suffix.lower()
        is_csv = suffix == ".csv"
        is_report = suffix in {".md", ".txt"}

        rows: list[dict[str, str]] = []
        fields: list[str] = []
        status = "MISSING"
        if exists and is_csv:
            rows, fields, status = read_csv(p)
        elif exists:
            status = "OK_NONCSV"

        text_probe = ""
        if exists and not is_csv:
            try:
                text_probe = p.read_text(encoding="utf-8", errors="replace")[:20000].lower()
            except Exception:
                text_probe = ""

        source_category = "UNKNOWN"
        has_ticker = False
        has_eligibility_fields = False
        has_exclusion_fields = False
        has_blocked_reason_fields = False
        has_universe_membership_fields = False
        has_asof = False
        has_historical_sequence = False
        appears_current_snapshot_only = "current" in rel.lower() or "top20" in rel.lower() or "ranked" in rel.lower()
        appears_report_only = is_report
        appears_registry_or_contract = "registry" in rel.lower() or "feature_store" in rel.lower() or "contract" in rel.lower()
        appears_price_only_filter = False
        appears_relevant = any(
            t in rel.lower()
            for t in ["eligib", "exclu", "universe", "block", "risk", "event", "missing", "stale", "delist", "liquidity", "market_cap", "availability"]
        )
        blocked_reason = ""
        classification = "UNKNOWN_REVIEW_REQUIRED"
        safe_candidate = False

        if exists and is_csv and status == "OK":
            lfields = [f.lower() for f in fields]
            has_ticker = first_col(fields, ["ticker", "symbol", "security_id"]) != ""
            has_eligibility_fields = contains_any(lfields, eligibility_terms)
            has_exclusion_fields = contains_any(lfields, exclusion_terms)
            has_blocked_reason_fields = contains_any(lfields, blocked_terms)
            has_universe_membership_fields = contains_any(lfields, universe_terms)
            has_price_filter = contains_any(lfields, price_filter_terms)
            asof_col = first_col(fields, asof_terms)
            has_asof = asof_col != ""
            if has_asof:
                vals = {clean(r.get(asof_col)) for r in rows if clean(r.get(asof_col))}
                has_historical_sequence = len(vals) > 1
            appears_current_snapshot_only = appears_current_snapshot_only or contains_any(lfields, ["current", "top20", "rank"])
            appears_price_only_filter = has_price_filter and not (has_eligibility_fields or has_exclusion_fields or has_blocked_reason_fields or has_universe_membership_fields)
            appears_relevant = appears_relevant or has_eligibility_fields or has_exclusion_fields or has_blocked_reason_fields or has_universe_membership_fields or has_price_filter
            source_category = "csv_exclusion_eligibility_candidate"
        elif exists and is_report:
            has_eligibility_fields = any(t in text_probe for t in eligibility_terms)
            has_exclusion_fields = any(t in text_probe for t in exclusion_terms)
            has_blocked_reason_fields = any(t in text_probe for t in blocked_terms)
            has_universe_membership_fields = any(t in text_probe for t in universe_terms)
            has_asof = any(t in text_probe for t in ["as_of_date", "effective_date", "snapshot_date"])
            appears_price_only_filter = any(t in text_probe for t in price_filter_terms) and not (has_eligibility_fields or has_exclusion_fields)
            appears_relevant = appears_relevant or has_eligibility_fields or has_exclusion_fields or has_blocked_reason_fields or has_universe_membership_fields or appears_price_only_filter
            source_category = "report_or_notes"
        elif exists:
            source_category = "other_artifact"
        else:
            source_category = "missing_source"

        has_any_lineage_signal = has_eligibility_fields or has_exclusion_fields or has_blocked_reason_fields or has_universe_membership_fields

        if not exists:
            classification = "NOT_RELEVANT"
            blocked_reason = "SOURCE_MISSING"
        elif not appears_relevant:
            classification = "NOT_RELEVANT"
            blocked_reason = "not exclusion/eligibility lineage relevant"
        elif appears_report_only:
            classification = "REPORT_ONLY_REVIEW_REQUIRED"
            blocked_reason = "report-only artifact cannot establish executable exclusion/eligibility lineage"
        elif appears_current_snapshot_only:
            classification = "CURRENT_SNAPSHOT_ONLY_BLOCKED"
            blocked_reason = "current snapshot/ranked/top20 leakage risk"
        elif appears_registry_or_contract and not has_historical_sequence:
            classification = "REGISTRY_ONLY_NO_AS_OF_HISTORY"
            blocked_reason = "registry/contract reference lacks historical as-of sequence"
        elif appears_price_only_filter:
            classification = "PRICE_ONLY_FILTER_NOT_FULL_ELIGIBILITY"
            blocked_reason = "price/liquidity availability alone cannot prove full eligibility"
        elif has_any_lineage_signal and has_asof and has_historical_sequence:
            classification = "SAFE_AS_OF_EXCLUSION_ELIGIBILITY_CANDIDATE"
            safe_candidate = True
        elif has_any_lineage_signal and (not has_asof or not has_historical_sequence):
            classification = "PARTIAL_TIMESTAMP_REVIEW_REQUIRED"
            blocked_reason = "eligibility/exclusion fields lack complete as-of history"
        elif appears_relevant:
            classification = "CURRENT_ELIGIBILITY_REFERENCE_ONLY"
            blocked_reason = "eligibility/exclusion reference exists but not historical as-of lineage"
        else:
            classification = "UNKNOWN_REVIEW_REQUIRED"
            blocked_reason = "insufficient exclusion/eligibility lineage evidence"

        if (not prior_stage_ok or prior_blocked_reason) and safe_candidate:
            safe_candidate = False
            classification = "PARTIAL_TIMESTAMP_REVIEW_REQUIRED"
            blocked_reason = prior_blocked_reason or "prior stage not safe"

        if safe_candidate:
            safe_count += 1

        inv_rows.append(
            {
                "source_id": f"EEL_SRC_{i:03d}",
                "source_path": rel,
                "source_exists": b(exists),
                "source_category": source_category,
                "has_ticker": b(has_ticker),
                "has_eligibility_fields": b(has_eligibility_fields),
                "has_exclusion_fields": b(has_exclusion_fields),
                "has_blocked_reason_fields": b(has_blocked_reason_fields),
                "has_universe_membership_fields": b(has_universe_membership_fields),
                "has_as_of_date_or_snapshot_date": b(has_asof),
                "has_historical_sequence": b(has_historical_sequence),
                "appears_current_snapshot_only": b(appears_current_snapshot_only),
                "appears_report_only": b(appears_report_only),
                "appears_registry_or_contract": b(appears_registry_or_contract),
                "appears_price_only_filter": b(appears_price_only_filter),
                "appears_exclusion_eligibility_relevant": b(appears_relevant),
                "safe_as_of_exclusion_eligibility_candidate": b(safe_candidate),
                "blocked_reason": blocked_reason,
            }
        )
        class_rows.append(
            {
                "source_id": f"EEL_SRC_{i:03d}",
                "source_path": rel,
                "safety_classification": classification,
                "safe_as_of_exclusion_eligibility_candidate": b(safe_candidate),
                "blocked_reason": blocked_reason,
                "required_review_or_fix": "prove historical exclusion/eligibility lineage with as-of/effective dates and no leakage",
            }
        )

    if safe_count == 0:
        scaffold_rows.append(
            {
                "exclusion_eligibility_lineage_id": "EEL_BLOCKED_001",
                "source_path": "",
                "source_row_reference": "",
                "ticker_or_universe_id": "",
                "as_of_or_snapshot_timestamp": "",
                "eligibility_field": "NONE",
                "exclusion_field": "NONE",
                "blocked_reason_field": "NONE",
                "safe_for_future_recompute_input": "FALSE",
                "not_for_recompute_execution_now": "TRUE",
                "exclusion_eligibility_lineage_usable_now": "FALSE",
                "recompute_allowed": "FALSE",
                "ranking_allowed": "FALSE",
                "top20_selection_allowed": "FALSE",
                "factor_evidence_allowed": "FALSE",
                "replay_allowed": "FALSE",
                "blocked_reason": "NO_SAFE_AS_OF_EXCLUSION_ELIGIBILITY_CANDIDATE_FOUND",
            }
        )

    plan_rows = [
        {
            "input_group": "EXCLUSION_ELIGIBILITY_LINEAGE",
            "planning_scope_only": "TRUE",
            "required_as_of_universe_membership_proof": "ticker-level universe membership with as-of/effective dates",
            "required_as_of_exclusion_rule_definitions": "historical exclusion rules with version and effective-date lineage",
            "required_eligibility_rule_version_lineage": "stable rule version IDs linked to eligibility outcomes",
            "required_blocked_reason_taxonomy": "normalized blocked reason taxonomy and historical mappings",
            "required_ticker_level_lineage": "ticker-level eligibility/exclusion state by as-of date",
            "required_registry_feature_contract_linkage": "link eligibility rules to source registry and feature contract entries",
            "dependency_factor_source_history": "V19.12 factor source history lineage must be resolved",
            "dependency_score_component_history": "V19.13 score component history lineage must be resolved",
            "dependency_formula_weight_version_lineage": "V19.14 formula/weight/version lineage must be resolved",
            "dependency_source_quality_history": "V19.15 source quality history lineage must be resolved",
            "required_no_future_data_guardrails": "exclude eligibility/exclusion states unavailable as of recompute date",
            "required_manual_review_items": "partial timestamps, report-only claims, price-only filters, current aliases",
            "validation_before_recompute_use": "all validation requirements must pass before any future recompute stage",
            "exclusion_eligibility_lineage_rebuild_executed_now": "FALSE",
            "recompute_authorized_now": "FALSE",
            "usable_for_recompute_now": "FALSE",
            "next_required_stage": "V19.17_RECOMPUTE_DRY_RUN_READINESS_REVIEW",
        }
    ]

    validation_rows = []
    validation_items = [
        "ELIGIBILITY_FIELDS_COMPLETE",
        "EXCLUSION_FIELDS_COMPLETE",
        "BLOCKED_REASON_FIELDS_COMPLETE",
        "TICKER_LEVEL_AS_OF_DATES_AVAILABLE",
        "UNIVERSE_MEMBERSHIP_LINEAGE_AVAILABLE",
        "RULE_VERSION_EFFECTIVE_DATE_LINEAGE_AVAILABLE",
        "NO_CURRENT_ALIAS_LEAKAGE",
        "NO_POST_AS_OF_ELIGIBILITY_EXCLUSION_USAGE",
        "NO_PRICE_ONLY_RECONSTRUCTION_OF_ELIGIBILITY",
        "NO_FACTOR_EVIDENCE_USAGE",
        "NO_DYNAMIC_WEIGHTING",
        "CONSISTENT_WITH_V19_9_V19_10_V19_11_V19_12_V19_13_V19_14_V19_15_GUARDRAILS",
        "PROTECTED_HASHES_UNCHANGED",
        "FORBIDDEN_OUTPUT_SCAN_CLEAR",
    ]
    for i, item in enumerate(validation_items, start=1):
        validation_rows.append(
            {
                "validation_id": f"EEL_VLD_{i:03d}",
                "validation_name": item,
                "required_in_v19_16": "TRUE",
                "pass_condition": "must be TRUE before any future execution stage",
                "notes": "",
            }
        )

    blockers = [
        ("EEL_B01", "NO_SAFE_AS_OF_EXCLUSION_ELIGIBILITY_HISTORY_CANDIDATE", "HIGH"),
        ("EEL_B02", "CURRENT_ELIGIBILITY_REFERENCE_ONLY", "HIGH"),
        ("EEL_B03", "MISSING_EXCLUSION_RULE_EFFECTIVE_DATES", "HIGH"),
        ("EEL_B04", "MISSING_ELIGIBILITY_VERSION_HISTORY", "HIGH"),
        ("EEL_B05", "MISSING_BLOCKED_REASON_LINEAGE", "HIGH"),
        ("EEL_B06", "REPORT_ONLY_EXCLUSION_ELIGIBILITY_REFERENCES", "HIGH"),
        ("EEL_B07", "PRICE_ONLY_FILTER_CANNOT_PROVE_FULL_ELIGIBILITY", "HIGH"),
        ("EEL_B08", "FACTOR_SOURCE_HISTORY_UNAVAILABLE", "HIGH"),
        ("EEL_B09", "SCORE_COMPONENT_HISTORY_UNAVAILABLE", "HIGH"),
        ("EEL_B10", "FORMULA_WEIGHT_VERSION_LINEAGE_UNAVAILABLE", "HIGH"),
        ("EEL_B11", "SOURCE_QUALITY_HISTORY_UNAVAILABLE", "HIGH"),
        ("EEL_B12", "FACTOR_EVIDENCE_DISABLED", "HIGH"),
        ("EEL_B13", "DYNAMIC_WEIGHTS_DISABLED", "HIGH"),
        ("EEL_B14", "RECOMPUTE_RANKING_TOP20_REPLAY_DISABLED_IN_V19_16", "HIGH"),
    ]
    blocker_rows = [
        {
            "blocker_id": bid,
            "blocker_name": name,
            "severity": sev,
            "blocks_recompute_execution": "TRUE",
            "required_fix_or_condition": "address in later rebuild stages with guardrails preserved",
            "notes": prior_blocked_reason if bid == "EEL_B01" and prior_blocked_reason else "",
        }
        for bid, name, sev in blockers
    ]

    next_step = "V19.17_RECOMPUTE_DRY_RUN_READINESS_REVIEW"
    next_rows = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "planning_only": "TRUE",
            "exclusion_eligibility_lineage_rebuild_executed": "FALSE",
            "exclusion_eligibility_lineage_usable_for_recompute_now": "FALSE",
            "recommended_next_patch": next_step,
            "rationale": "planning completed; exclusion/eligibility lineage remains not execution-ready",
            "notes": prior_blocked_reason,
        }
    ]

    write_csv(
        root / OUT_INV,
        inv_rows,
        [
            "source_id",
            "source_path",
            "source_exists",
            "source_category",
            "has_ticker",
            "has_eligibility_fields",
            "has_exclusion_fields",
            "has_blocked_reason_fields",
            "has_universe_membership_fields",
            "has_as_of_date_or_snapshot_date",
            "has_historical_sequence",
            "appears_current_snapshot_only",
            "appears_report_only",
            "appears_registry_or_contract",
            "appears_price_only_filter",
            "appears_exclusion_eligibility_relevant",
            "safe_as_of_exclusion_eligibility_candidate",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_PLAN,
        plan_rows,
        [
            "input_group",
            "planning_scope_only",
            "required_as_of_universe_membership_proof",
            "required_as_of_exclusion_rule_definitions",
            "required_eligibility_rule_version_lineage",
            "required_blocked_reason_taxonomy",
            "required_ticker_level_lineage",
            "required_registry_feature_contract_linkage",
            "dependency_factor_source_history",
            "dependency_score_component_history",
            "dependency_formula_weight_version_lineage",
            "dependency_source_quality_history",
            "required_no_future_data_guardrails",
            "required_manual_review_items",
            "validation_before_recompute_use",
            "exclusion_eligibility_lineage_rebuild_executed_now",
            "recompute_authorized_now",
            "usable_for_recompute_now",
            "next_required_stage",
        ],
    )
    write_csv(
        root / OUT_CLASS,
        class_rows,
        ["source_id", "source_path", "safety_classification", "safe_as_of_exclusion_eligibility_candidate", "blocked_reason", "required_review_or_fix"],
    )
    write_csv(
        root / OUT_SCAFFOLD,
        scaffold_rows,
        [
            "exclusion_eligibility_lineage_id",
            "source_path",
            "source_row_reference",
            "ticker_or_universe_id",
            "as_of_or_snapshot_timestamp",
            "eligibility_field",
            "exclusion_field",
            "blocked_reason_field",
            "safe_for_future_recompute_input",
            "not_for_recompute_execution_now",
            "exclusion_eligibility_lineage_usable_now",
            "recompute_allowed",
            "ranking_allowed",
            "top20_selection_allowed",
            "factor_evidence_allowed",
            "replay_allowed",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_VALID,
        validation_rows,
        ["validation_id", "validation_name", "required_in_v19_16", "pass_condition", "notes"],
    )
    write_csv(
        root / OUT_BLOCK,
        blocker_rows,
        ["blocker_id", "blocker_name", "severity", "blocks_recompute_execution", "required_fix_or_condition", "notes"],
    )
    write_csv(
        root / OUT_NEXT,
        next_rows,
        [
            "current_patch",
            "status",
            "planning_only",
            "exclusion_eligibility_lineage_rebuild_executed",
            "exclusion_eligibility_lineage_usable_for_recompute_now",
            "recommended_next_patch",
            "rationale",
            "notes",
        ],
    )

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    protected_ok = all(protected_before[p] == protected_after[p] for p in PROTECTED)

    status = "WARN"
    if not protected_ok:
        status = "FAIL"

    report = "\n".join(
        [
            "# V19.16 Exclusion Eligibility Lineage Rebuild Report",
            "",
            "## Scope",
            "- V19.16 is reporting/planning/design only.",
            "- No point-in-time recompute, ranking, top20 selection, replay matrix, evidence, trading, or performance outputs are created.",
            "",
            "## Current Conclusion",
            f"- Prior-stage gate status acceptable: `{b(prior_stage_ok)}`.",
            f"- Safe as-of exclusion/eligibility candidates found: `{safe_count}`.",
            "- Exclusion/eligibility lineage usable now: `FALSE`.",
            "",
            "## Blockers",
            "- Historical exclusion/eligibility lineage is incomplete or blocked.",
            "- Current aliases, report-only references, and price-only filters are not sufficient for recompute use.",
            "",
            "## Next Step",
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
        "EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD_EXECUTED: FALSE",
        "POINT_IN_TIME_RECOMPUTE_EXECUTED: FALSE",
        "HISTORICAL_RANKED_CREATED: FALSE",
        "HISTORICAL_TOP20_CREATED: FALSE",
        "REPLAY_FEATURE_MATRIX_CREATED: FALSE",
        "FORWARD_RETURNS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "DYNAMIC_WEIGHTS_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "TRADING_ENABLED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        f"PROTECTED_TOP20_HASH: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_RANKED_HASH: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_ACTION_PACKET_HASH: {protected_after[PROTECTED[2]]}",
        f"NEXT_RECOMMENDED_STEP: {next_step}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_INVENTORY_ROWS: {len(inv_rows)}")
    print(f"SAFE_ASOF_EXCLUSION_ELIGIBILITY_CANDIDATES: {safe_count}")
    print("EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD_EXECUTED: FALSE")
    print("POINT_IN_TIME_RECOMPUTE_EXECUTED: FALSE")
    print(f"PROTECTED_HASHES_UNCHANGED: {b(protected_ok)}")
    print(f"NEXT_RECOMMENDED_STEP: {next_step}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.16 exclusion/eligibility lineage rebuild plan")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
