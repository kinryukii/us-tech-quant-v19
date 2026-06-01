from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.15"
PATCH_NAME = "SOURCE_QUALITY_HISTORY_REBUILD"

OUT_DIR = "outputs/v19/replay"
OUT_INV = f"{OUT_DIR}/V19_15_SOURCE_QUALITY_HISTORY_SOURCE_INVENTORY.csv"
OUT_PLAN = f"{OUT_DIR}/V19_15_SOURCE_QUALITY_HISTORY_REBUILD_PLAN.csv"
OUT_CLASS = f"{OUT_DIR}/V19_15_SOURCE_QUALITY_CANDIDATE_SAFETY_CLASSIFICATION.csv"
OUT_SCAFFOLD = f"{OUT_DIR}/V19_15_SOURCE_QUALITY_HISTORY_MINIMAL_SCAFFOLD.csv"
OUT_VALID = f"{OUT_DIR}/V19_15_SOURCE_QUALITY_HISTORY_VALIDATION_REQUIREMENTS.csv"
OUT_BLOCK = f"{OUT_DIR}/V19_15_SOURCE_QUALITY_HISTORY_BLOCKERS.csv"
OUT_NEXT = f"{OUT_DIR}/V19_15_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_15_SOURCE_QUALITY_HISTORY_REBUILD_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_SOURCE_QUALITY_HISTORY_REBUILD.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_15_READ_FIRST.txt"

REQ: dict[str, str] = {
    "v19_14_read_first": "outputs/v19/ops/V19_14_READ_FIRST.txt",
    "v19_14_next": "outputs/v19/replay/V19_14_NEXT_STEP_DECISION_SUMMARY.csv",
    "v19_14_blockers": "outputs/v19/replay/V19_14_FORMULA_WEIGHT_VERSION_BLOCKERS.csv",
    "v19_14_scaffold": "outputs/v19/replay/V19_14_FORMULA_WEIGHT_VERSION_MINIMAL_SCAFFOLD.csv",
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

    rf14 = read_kv(root / REQ["v19_14_read_first"])
    _, _, s_next = read_csv(root / REQ["v19_14_next"])
    _, _, s_block = read_csv(root / REQ["v19_14_blockers"])
    v14_scaffold_rows, _, s_scaf = read_csv(root / REQ["v19_14_scaffold"])
    if any(s != "OK" for s in [s_next, s_block, s_scaf]):
        raise RuntimeError("Unreadable required V19.14 inputs.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    v14_status_ok = clean(rf14.get("STATUS")).upper() in {"WARN", "WARN_ACCEPTED_NO_PATCH_NEEDED"}
    required_false_flags = [
        "FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD_EXECUTED",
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
    v14_safe_boundary = all(clean(rf14.get(k)).upper() == "FALSE" for k in required_false_flags)
    prior_stage_ok = v14_status_ok and v14_safe_boundary

    prior_blocked_reason = ""
    if not prior_stage_ok:
        prior_blocked_reason = "V19_14_PRECONDITION_NOT_SATISFIED"
    elif v14_scaffold_rows and clean(v14_scaffold_rows[0].get("formula_weight_version_lineage_id")) == "FWV_BLOCKED_001":
        prior_blocked_reason = "V19_14_FORMULA_WEIGHT_VERSION_LINEAGE_BLOCKED_ONLY"

    candidates = [
        "outputs/v19/registry/V19_0_ACTIVE_SOURCE_REGISTRY.csv",
        "outputs/v19/registry/V19_1_UNIVERSAL_FACTOR_REGISTRY.csv",
        "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv",
        "outputs/v19/replay/V19_10_RECOMPUTE_FEATURE_SOURCE_AVAILABILITY.csv",
        "outputs/v19/replay/V19_10_RECOMPUTE_REQUIRED_INPUT_GAP_MATRIX.csv",
        "outputs/v19/replay/V19_11_HISTORICAL_INPUT_DEPENDENCY_MAP.csv",
        "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_SOURCE_INVENTORY.csv",
        "outputs/v19/replay/V19_13_SCORE_COMPONENT_HISTORY_SOURCE_INVENTORY.csv",
        "outputs/v19/replay/V19_14_FORMULA_WEIGHT_VERSION_SOURCE_INVENTORY.csv",
        "outputs/v19/read_center/V19_14_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD_REPORT.md",
        "outputs/v19/read_center/V19_CURRENT_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD.md",
        "outputs/v19/ops/V19_14_READ_FIRST.txt",
        "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
        "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    ]

    name_terms = ["quality", "freshness", "availability", "policy", "source"]
    for term in name_terms:
        for p in (root / "outputs").rglob(f"*{term}*.csv"):
            rel = str(p.relative_to(root)).replace("\\", "/")
            if rel not in candidates:
                candidates.append(rel)
        for p in (root / "outputs").rglob(f"*{term}*.md"):
            rel = str(p.relative_to(root)).replace("\\", "/")
            if rel not in candidates:
                candidates.append(rel)
        for p in (root / "outputs").rglob(f"*{term}*.txt"):
            rel = str(p.relative_to(root)).replace("\\", "/")
            if rel not in candidates:
                candidates.append(rel)

    inv_rows: list[dict[str, object]] = []
    class_rows: list[dict[str, object]] = []
    scaffold_rows: list[dict[str, object]] = []
    safe_count = 0

    source_quality_terms = ["source_quality", "data_quality", "quality_score", "source_score", "quality"]
    source_policy_terms = ["source_policy", "policy", "eligibility_policy", "source_rule"]
    freshness_terms = ["freshness", "fresh", "staleness", "last_updated", "last_seen"]
    availability_terms = ["availability", "available", "missing", "coverage", "completeness"]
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
        has_source_quality_fields = False
        has_source_policy_fields = False
        has_freshness_fields = False
        has_availability_fields = False
        has_asof = False
        has_historical_sequence = False
        appears_current_snapshot_only = "current" in rel.lower() or "top20" in rel.lower() or "ranked" in rel.lower()
        appears_report_only = is_report
        appears_registry_or_contract = "registry" in rel.lower() or "feature_store" in rel.lower() or "contract" in rel.lower()
        appears_source_quality_relevant = any(t in rel.lower() for t in ["quality", "freshness", "availability", "policy", "source"])
        blocked_reason = ""
        classification = "UNKNOWN_REVIEW_REQUIRED"
        safe_candidate = False

        if exists and is_csv and status == "OK":
            lfields = [f.lower() for f in fields]
            has_source_quality_fields = contains_any(lfields, source_quality_terms)
            has_source_policy_fields = contains_any(lfields, source_policy_terms)
            has_freshness_fields = contains_any(lfields, freshness_terms)
            has_availability_fields = contains_any(lfields, availability_terms)
            asof_col = first_col(fields, asof_terms)
            has_asof = asof_col != ""
            if has_asof:
                vals = {clean(r.get(asof_col)) for r in rows if clean(r.get(asof_col))}
                has_historical_sequence = len(vals) > 1
            appears_current_snapshot_only = appears_current_snapshot_only or contains_any(lfields, ["current", "top20", "rank"])
            appears_source_quality_relevant = appears_source_quality_relevant or has_source_quality_fields or has_source_policy_fields or has_freshness_fields or has_availability_fields
            source_category = "csv_source_quality_candidate"
        elif exists and is_report:
            has_source_quality_fields = any(t in text_probe for t in source_quality_terms)
            has_source_policy_fields = any(t in text_probe for t in source_policy_terms)
            has_freshness_fields = any(t in text_probe for t in freshness_terms)
            has_availability_fields = any(t in text_probe for t in availability_terms)
            has_asof = any(t in text_probe for t in ["as_of_date", "effective_date", "snapshot_date"])
            appears_source_quality_relevant = appears_source_quality_relevant or has_source_quality_fields or has_source_policy_fields or has_freshness_fields or has_availability_fields
            source_category = "report_or_notes"
        elif exists:
            source_category = "other_artifact"
        else:
            source_category = "missing_source"

        has_any_quality_signal = has_source_quality_fields or has_source_policy_fields or has_freshness_fields or has_availability_fields

        if not exists:
            classification = "NOT_RELEVANT"
            blocked_reason = "SOURCE_MISSING"
        elif not appears_source_quality_relevant:
            classification = "NOT_RELEVANT"
            blocked_reason = "not source-quality-history relevant"
        elif appears_report_only:
            classification = "REPORT_ONLY_REVIEW_REQUIRED"
            blocked_reason = "report-only artifact cannot establish executable source quality lineage"
        elif appears_current_snapshot_only:
            classification = "CURRENT_SNAPSHOT_ONLY_BLOCKED"
            blocked_reason = "current snapshot/ranked/top20 leakage risk"
        elif appears_registry_or_contract and not has_historical_sequence:
            classification = "REGISTRY_ONLY_NO_AS_OF_HISTORY"
            blocked_reason = "registry/contract reference lacks historical as-of sequence"
        elif has_any_quality_signal and has_asof and has_historical_sequence:
            classification = "SAFE_AS_OF_SOURCE_QUALITY_CANDIDATE"
            safe_candidate = True
        elif has_any_quality_signal and (not has_asof or not has_historical_sequence):
            classification = "PARTIAL_TIMESTAMP_REVIEW_REQUIRED"
            blocked_reason = "source quality/freshness/availability fields lack complete as-of history"
        elif appears_source_quality_relevant:
            classification = "CURRENT_SOURCE_QUALITY_REFERENCE_ONLY"
            blocked_reason = "source quality reference exists but not historical as-of lineage"
        else:
            classification = "UNKNOWN_REVIEW_REQUIRED"
            blocked_reason = "insufficient source quality lineage evidence"

        if (not prior_stage_ok or prior_blocked_reason) and safe_candidate:
            safe_candidate = False
            classification = "PARTIAL_TIMESTAMP_REVIEW_REQUIRED"
            blocked_reason = prior_blocked_reason or "prior stage not safe"

        if safe_candidate:
            safe_count += 1

        inv_rows.append(
            {
                "source_id": f"SQH_SRC_{i:03d}",
                "source_path": rel,
                "source_exists": b(exists),
                "source_category": source_category,
                "has_source_quality_fields": b(has_source_quality_fields),
                "has_source_policy_fields": b(has_source_policy_fields),
                "has_freshness_fields": b(has_freshness_fields),
                "has_availability_fields": b(has_availability_fields),
                "has_as_of_date_or_snapshot_date": b(has_asof),
                "has_historical_sequence": b(has_historical_sequence),
                "appears_current_snapshot_only": b(appears_current_snapshot_only),
                "appears_report_only": b(appears_report_only),
                "appears_registry_or_contract": b(appears_registry_or_contract),
                "appears_source_quality_relevant": b(appears_source_quality_relevant),
                "safe_as_of_source_quality_candidate": b(safe_candidate),
                "blocked_reason": blocked_reason,
            }
        )
        class_rows.append(
            {
                "source_id": f"SQH_SRC_{i:03d}",
                "source_path": rel,
                "safety_classification": classification,
                "safe_as_of_source_quality_candidate": b(safe_candidate),
                "blocked_reason": blocked_reason,
                "required_review_or_fix": "prove historical source quality lineage with as-of/effective dates and no leakage",
            }
        )

    if safe_count == 0:
        scaffold_rows.append(
            {
                "source_quality_history_id": "SQH_BLOCKED_001",
                "source_path": "",
                "source_row_reference": "",
                "source_id_or_group": "NONE",
                "as_of_or_snapshot_timestamp": "",
                "source_quality_metric": "NONE",
                "source_policy_field": "NONE",
                "freshness_or_availability_field": "NONE",
                "safe_for_future_recompute_input": "FALSE",
                "not_for_recompute_execution_now": "TRUE",
                "source_quality_history_usable_now": "FALSE",
                "recompute_allowed": "FALSE",
                "ranking_allowed": "FALSE",
                "top20_selection_allowed": "FALSE",
                "factor_evidence_allowed": "FALSE",
                "replay_allowed": "FALSE",
                "blocked_reason": "NO_SAFE_AS_OF_SOURCE_QUALITY_CANDIDATE_FOUND",
            }
        )

    plan_rows = [
        {
            "input_group": "SOURCE_QUALITY_HISTORY",
            "planning_scope_only": "TRUE",
            "required_source_quality_metric_definitions": "document source quality metric names, types, and acceptance thresholds",
            "required_source_policy_lineage": "historical source policy state with effective/as-of dates",
            "required_freshness_availability_lineage": "freshness, coverage, missingness, and availability history by source",
            "required_effective_or_as_of_date_proof": "stable as-of/effective timestamps with no file modified-time substitution",
            "dependency_factor_source_history": "V19.12 factor source history lineage must be resolved",
            "dependency_score_component_history": "V19.13 score component history lineage must be resolved",
            "dependency_formula_weight_version_lineage": "V19.14 formula/weight/version lineage must be resolved",
            "required_registry_feature_contract_linkage": "link source quality records to source registry and feature contract entries",
            "required_no_future_data_guardrails": "exclude source quality observations unavailable as of recompute date",
            "required_manual_review_items": "partial timestamps, report-only claims, registry-only current references",
            "validation_before_recompute_use": "all validation requirements must pass before any future recompute stage",
            "source_quality_history_rebuild_executed_now": "FALSE",
            "recompute_authorized_now": "FALSE",
            "usable_for_recompute_now": "FALSE",
            "next_required_stage": "V19.16_EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD",
        }
    ]

    validation_rows = []
    validation_items = [
        "SOURCE_QUALITY_FIELDS_COMPLETE",
        "SOURCE_POLICY_FIELDS_COMPLETE",
        "FRESHNESS_AVAILABILITY_FIELDS_COMPLETE",
        "AS_OF_OR_EFFECTIVE_DATES_AVAILABLE",
        "TICKER_OR_SOURCE_LEVEL_LINEAGE_AVAILABLE_WHERE_NEEDED",
        "NO_CURRENT_ALIAS_LEAKAGE",
        "NO_POST_AS_OF_SOURCE_QUALITY_USAGE",
        "NO_SOURCE_QUALITY_SCORE_USED_FOR_FACTOR_EVIDENCE",
        "NO_DYNAMIC_WEIGHTING_BASED_ON_SOURCE_QUALITY",
        "CONSISTENT_WITH_V19_9_V19_10_V19_11_V19_12_V19_13_V19_14_GUARDRAILS",
        "PROTECTED_HASHES_UNCHANGED",
        "FORBIDDEN_OUTPUT_SCAN_CLEAR",
    ]
    for i, item in enumerate(validation_items, start=1):
        validation_rows.append(
            {
                "validation_id": f"SQH_VLD_{i:03d}",
                "validation_name": item,
                "required_in_v19_15": "TRUE",
                "pass_condition": "must be TRUE before any future execution stage",
                "notes": "",
            }
        )

    blockers = [
        ("SQH_B01", "NO_SAFE_AS_OF_SOURCE_QUALITY_HISTORY_CANDIDATE", "HIGH"),
        ("SQH_B02", "REGISTRY_ONLY_CURRENT_REFERENCE", "HIGH"),
        ("SQH_B03", "MISSING_SOURCE_QUALITY_EFFECTIVE_DATES", "HIGH"),
        ("SQH_B04", "MISSING_FRESHNESS_AVAILABILITY_HISTORY", "HIGH"),
        ("SQH_B05", "REPORT_ONLY_SOURCE_QUALITY_REFERENCES", "HIGH"),
        ("SQH_B06", "FACTOR_SOURCE_HISTORY_UNAVAILABLE", "HIGH"),
        ("SQH_B07", "SCORE_COMPONENT_HISTORY_UNAVAILABLE", "HIGH"),
        ("SQH_B08", "FORMULA_WEIGHT_VERSION_LINEAGE_UNAVAILABLE", "HIGH"),
        ("SQH_B09", "FACTOR_EVIDENCE_DISABLED", "HIGH"),
        ("SQH_B10", "DYNAMIC_WEIGHTS_DISABLED", "HIGH"),
        ("SQH_B11", "RECOMPUTE_RANKING_TOP20_REPLAY_DISABLED_IN_V19_15", "HIGH"),
    ]
    blocker_rows = [
        {
            "blocker_id": bid,
            "blocker_name": name,
            "severity": sev,
            "blocks_recompute_execution": "TRUE",
            "required_fix_or_condition": "address in later rebuild stages with guardrails preserved",
            "notes": prior_blocked_reason if bid == "SQH_B01" and prior_blocked_reason else "",
        }
        for bid, name, sev in blockers
    ]

    next_step = "V19.16_EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD"
    next_rows = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "planning_only": "TRUE",
            "source_quality_history_rebuild_executed": "FALSE",
            "source_quality_history_usable_for_recompute_now": "FALSE",
            "recommended_next_patch": next_step,
            "rationale": "planning completed; source quality history remains not execution-ready",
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
            "has_source_quality_fields",
            "has_source_policy_fields",
            "has_freshness_fields",
            "has_availability_fields",
            "has_as_of_date_or_snapshot_date",
            "has_historical_sequence",
            "appears_current_snapshot_only",
            "appears_report_only",
            "appears_registry_or_contract",
            "appears_source_quality_relevant",
            "safe_as_of_source_quality_candidate",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_PLAN,
        plan_rows,
        [
            "input_group",
            "planning_scope_only",
            "required_source_quality_metric_definitions",
            "required_source_policy_lineage",
            "required_freshness_availability_lineage",
            "required_effective_or_as_of_date_proof",
            "dependency_factor_source_history",
            "dependency_score_component_history",
            "dependency_formula_weight_version_lineage",
            "required_registry_feature_contract_linkage",
            "required_no_future_data_guardrails",
            "required_manual_review_items",
            "validation_before_recompute_use",
            "source_quality_history_rebuild_executed_now",
            "recompute_authorized_now",
            "usable_for_recompute_now",
            "next_required_stage",
        ],
    )
    write_csv(
        root / OUT_CLASS,
        class_rows,
        ["source_id", "source_path", "safety_classification", "safe_as_of_source_quality_candidate", "blocked_reason", "required_review_or_fix"],
    )
    write_csv(
        root / OUT_SCAFFOLD,
        scaffold_rows,
        [
            "source_quality_history_id",
            "source_path",
            "source_row_reference",
            "source_id_or_group",
            "as_of_or_snapshot_timestamp",
            "source_quality_metric",
            "source_policy_field",
            "freshness_or_availability_field",
            "safe_for_future_recompute_input",
            "not_for_recompute_execution_now",
            "source_quality_history_usable_now",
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
        ["validation_id", "validation_name", "required_in_v19_15", "pass_condition", "notes"],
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
            "source_quality_history_rebuild_executed",
            "source_quality_history_usable_for_recompute_now",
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
            "# V19.15 Source Quality History Rebuild Report",
            "",
            "## Scope",
            "- V19.15 is reporting/planning/design only.",
            "- No point-in-time recompute, ranking, top20 selection, replay matrix, evidence, trading, or performance outputs are created.",
            "",
            "## Current Conclusion",
            f"- Prior-stage gate status acceptable: `{b(prior_stage_ok)}`.",
            f"- Safe as-of source quality history candidates found: `{safe_count}`.",
            "- Source quality history usable now: `FALSE`.",
            "",
            "## Blockers",
            "- Historical source quality lineage is incomplete or blocked.",
            "- Registry-only, report-only, and current alias references are not sufficient for recompute use.",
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
        "SOURCE_QUALITY_HISTORY_REBUILD_EXECUTED: FALSE",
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
    print(f"SAFE_ASOF_SOURCE_QUALITY_CANDIDATES: {safe_count}")
    print("SOURCE_QUALITY_HISTORY_REBUILD_EXECUTED: FALSE")
    print("POINT_IN_TIME_RECOMPUTE_EXECUTED: FALSE")
    print(f"PROTECTED_HASHES_UNCHANGED: {b(protected_ok)}")
    print(f"NEXT_RECOMMENDED_STEP: {next_step}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.15 source quality history rebuild plan")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
