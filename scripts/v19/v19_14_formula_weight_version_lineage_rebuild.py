from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.14"
PATCH_NAME = "FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD"

OUT_DIR = "outputs/v19/replay"
OUT_INV = f"{OUT_DIR}/V19_14_FORMULA_WEIGHT_VERSION_SOURCE_INVENTORY.csv"
OUT_PLAN = f"{OUT_DIR}/V19_14_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD_PLAN.csv"
OUT_CLASS = f"{OUT_DIR}/V19_14_FORMULA_WEIGHT_VERSION_CANDIDATE_SAFETY_CLASSIFICATION.csv"
OUT_SCAFFOLD = f"{OUT_DIR}/V19_14_FORMULA_WEIGHT_VERSION_MINIMAL_SCAFFOLD.csv"
OUT_VALID = f"{OUT_DIR}/V19_14_FORMULA_WEIGHT_VERSION_VALIDATION_REQUIREMENTS.csv"
OUT_BLOCK = f"{OUT_DIR}/V19_14_FORMULA_WEIGHT_VERSION_BLOCKERS.csv"
OUT_NEXT = f"{OUT_DIR}/V19_14_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_14_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_14_READ_FIRST.txt"

REQ: dict[str, str] = {
    "v19_13_read_first": "outputs/v19/ops/V19_13_READ_FIRST.txt",
    "v19_13_next": "outputs/v19/replay/V19_13_NEXT_STEP_DECISION_SUMMARY.csv",
    "v19_13_blockers": "outputs/v19/replay/V19_13_SCORE_COMPONENT_HISTORY_BLOCKERS.csv",
    "v19_13_scaffold": "outputs/v19/replay/V19_13_SCORE_COMPONENT_HISTORY_MINIMAL_SCAFFOLD.csv",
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

    rf13 = read_kv(root / REQ["v19_13_read_first"])
    _, _, s_next = read_csv(root / REQ["v19_13_next"])
    _, _, s_block = read_csv(root / REQ["v19_13_blockers"])
    v13_scaffold_rows, _, s_scaf = read_csv(root / REQ["v19_13_scaffold"])
    if any(s != "OK" for s in [s_next, s_block, s_scaf]):
        raise RuntimeError("Unreadable required V19.13 inputs.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    v13_status_ok = clean(rf13.get("STATUS")).upper() in {"WARN", "WARN_ACCEPTED_NO_PATCH_NEEDED"}
    required_false_flags = [
        "SCORE_COMPONENT_HISTORY_REBUILD_EXECUTED",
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
    v13_safe_boundary = all(clean(rf13.get(k)).upper() == "FALSE" for k in required_false_flags)
    prior_stage_ok = v13_status_ok and v13_safe_boundary

    prior_blocked_reason = ""
    if not prior_stage_ok:
        prior_blocked_reason = "V19_13_PRECONDITION_NOT_SATISFIED"
    elif v13_scaffold_rows and clean(v13_scaffold_rows[0].get("score_component_history_id")) == "SCH_BLOCKED_001":
        prior_blocked_reason = "V19_13_SCORE_COMPONENT_HISTORY_BLOCKED_ONLY"

    candidates = [
        "scripts/v19/v19_9_point_in_time_ranked_recompute_design.py",
        "scripts/v19/v19_10_recompute_input_availability_audit.py",
        "scripts/v19/v19_13_score_component_history_rebuild_plan.py",
        "scripts/v19/v19_14_formula_weight_version_lineage_rebuild.py",
        "outputs/v19/replay/V19_9_POINT_IN_TIME_RANKED_RECOMPUTE_METHOD_DESIGN.csv",
        "outputs/v19/replay/V19_9_POINT_IN_TIME_SCORE_RECOMPUTE_REQUIREMENTS.csv",
        "outputs/v19/replay/V19_10_RECOMPUTE_FEATURE_SOURCE_AVAILABILITY.csv",
        "outputs/v19/replay/V19_11_REBUILD_PRIORITY_MATRIX.csv",
        "outputs/v19/replay/V19_12_FACTOR_SOURCE_HISTORY_SOURCE_INVENTORY.csv",
        "outputs/v19/replay/V19_13_SCORE_COMPONENT_HISTORY_SOURCE_INVENTORY.csv",
        "outputs/v19/registry/V19_1_UNIVERSAL_FACTOR_REGISTRY.csv",
        "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv",
        "outputs/v19/read_center/V19_13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN_REPORT.md",
        "outputs/v19/read_center/V19_CURRENT_SCORE_COMPONENT_HISTORY_REBUILD_PLAN.md",
        "outputs/v19/ops/V19_13_READ_FIRST.txt",
        "outputs/v18/ops/V18_READ_FIRST.txt",
        "outputs/v18/ranking/V18_CURRENT_RANKED_CANDIDATE_SCORE_EXPLANATION.csv",
    ]

    for p in (root / "outputs").rglob("*formula*.csv"):
        rel = str(p.relative_to(root)).replace("\\", "/")
        if rel not in candidates:
            candidates.append(rel)
    for p in (root / "outputs").rglob("*weight*.csv"):
        rel = str(p.relative_to(root)).replace("\\", "/")
        if rel not in candidates:
            candidates.append(rel)
    for p in (root / "outputs").rglob("*version*.csv"):
        rel = str(p.relative_to(root)).replace("\\", "/")
        if rel not in candidates:
            candidates.append(rel)

    inv_rows: list[dict[str, object]] = []
    class_rows: list[dict[str, object]] = []
    scaffold_rows: list[dict[str, object]] = []
    safe_count = 0

    formula_terms = ["formula", "equation", "expression", "score_formula", "ranking_formula"]
    weight_terms = ["weight", "weights", "factor_weight", "weight_version", "normalized_weight"]
    version_terms = ["version", "version_id", "formula_version", "weight_version", "revision"]
    asof_terms = ["as_of_date", "effective_date", "snapshot_date", "date", "timestamp"]

    for i, rel in enumerate(candidates, start=1):
        p = root / rel
        exists = p.exists()
        suffix = p.suffix.lower()
        is_csv = suffix == ".csv"
        is_code_or_cfg = suffix in {".py", ".ps1", ".json", ".yaml", ".yml", ".toml", ".ini"}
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

        has_formula_terms = False
        has_weight_terms = False
        has_version_identifier = False
        has_effective_date = False
        has_historical_sequence = False
        appears_current_snapshot_only = "current" in rel.lower() or "top20" in rel.lower() or "ranked" in rel.lower()
        appears_config_or_code_lineage = is_code_or_cfg
        appears_report_only = is_report
        appears_formula_weight_relevant = False
        source_category = "UNKNOWN"
        blocked_reason = ""
        classification = "UNKNOWN_REVIEW_REQUIRED"
        safe_candidate = False

        if exists and is_csv and status == "OK":
            lfields = [f.lower() for f in fields]
            has_formula_terms = contains_any(lfields, formula_terms)
            has_weight_terms = contains_any(lfields, weight_terms)
            has_version_identifier = contains_any(lfields, version_terms)
            asof_col = first_col(fields, asof_terms)
            has_effective_date = asof_col != ""
            if has_effective_date:
                vals = {clean(r.get(asof_col)) for r in rows if clean(r.get(asof_col))}
                has_historical_sequence = len(vals) > 1
            appears_formula_weight_relevant = has_formula_terms or has_weight_terms or has_version_identifier or "formula" in rel.lower() or "weight" in rel.lower() or "version" in rel.lower()
            source_category = "csv_lineage_candidate"
            appears_current_snapshot_only = appears_current_snapshot_only or contains_any(lfields, ["current", "top20", "rank"])
        elif exists and is_code_or_cfg:
            has_formula_terms = any(t in text_probe for t in formula_terms)
            has_weight_terms = any(t in text_probe for t in weight_terms)
            has_version_identifier = any(t in text_probe for t in version_terms)
            has_effective_date = any(t in text_probe for t in ["effective_date", "as_of_date", "snapshot_date"])
            appears_formula_weight_relevant = has_formula_terms or has_weight_terms or has_version_identifier or "formula" in rel.lower() or "weight" in rel.lower() or "version" in rel.lower()
            source_category = "code_or_config_reference"
        elif exists and is_report:
            has_formula_terms = any(t in text_probe for t in formula_terms)
            has_weight_terms = any(t in text_probe for t in weight_terms)
            has_version_identifier = any(t in text_probe for t in version_terms)
            has_effective_date = any(t in text_probe for t in ["effective_date", "as_of_date", "snapshot_date"])
            appears_formula_weight_relevant = has_formula_terms or has_weight_terms or has_version_identifier or "formula" in rel.lower() or "weight" in rel.lower() or "version" in rel.lower()
            source_category = "report_or_notes"
        elif exists:
            source_category = "other_artifact"
        else:
            source_category = "missing_source"

        if not exists:
            classification = "NOT_RELEVANT"
            blocked_reason = "SOURCE_MISSING"
        elif not appears_formula_weight_relevant:
            classification = "NOT_RELEVANT"
            blocked_reason = "not formula/weight/version lineage relevant"
        elif appears_report_only:
            classification = "REPORT_ONLY_REVIEW_REQUIRED"
            blocked_reason = "report-only artifact cannot establish executable lineage"
        elif appears_current_snapshot_only and not has_historical_sequence:
            classification = "CURRENT_SNAPSHOT_ONLY_BLOCKED"
            blocked_reason = "current snapshot/ranked/top20 leakage risk"
        elif appears_config_or_code_lineage and not has_effective_date:
            classification = "CODE_ONLY_NO_EFFECTIVE_DATE"
            blocked_reason = "code/config reference without historical effective-date lineage"
        elif (has_formula_terms or has_weight_terms) and has_version_identifier and has_effective_date and has_historical_sequence:
            classification = "SAFE_AS_OF_FORMULA_WEIGHT_VERSION_CANDIDATE"
            safe_candidate = True
        elif has_version_identifier or has_effective_date:
            classification = "PARTIAL_VERSION_LINEAGE_REVIEW_REQUIRED"
            blocked_reason = "partial version/effective-date lineage; historical completeness not proven"
        elif appears_formula_weight_relevant:
            classification = "CURRENT_FORMULA_REFERENCE_ONLY"
            blocked_reason = "formula/weight reference exists but not historical as-of lineage"
        else:
            classification = "UNKNOWN_REVIEW_REQUIRED"
            blocked_reason = "insufficient lineage evidence"

        if not prior_stage_ok and safe_candidate:
            safe_candidate = False
            classification = "UNKNOWN_REVIEW_REQUIRED"
            blocked_reason = prior_blocked_reason or "prior stage not safe"

        if safe_candidate:
            safe_count += 1

        inv_rows.append(
            {
                "source_id": f"FWV_SRC_{i:03d}",
                "source_path": rel,
                "source_exists": b(exists),
                "source_category": source_category,
                "has_formula_terms": b(has_formula_terms),
                "has_weight_terms": b(has_weight_terms),
                "has_version_identifier": b(has_version_identifier),
                "has_effective_date_or_as_of_date": b(has_effective_date),
                "has_historical_sequence": b(has_historical_sequence),
                "appears_current_snapshot_only": b(appears_current_snapshot_only),
                "appears_config_or_code_lineage": b(appears_config_or_code_lineage),
                "appears_report_only": b(appears_report_only),
                "appears_formula_weight_relevant": b(appears_formula_weight_relevant),
                "safe_as_of_lineage_candidate": b(safe_candidate),
                "blocked_reason": blocked_reason,
            }
        )
        class_rows.append(
            {
                "source_id": f"FWV_SRC_{i:03d}",
                "source_path": rel,
                "safety_classification": classification,
                "safe_as_of_lineage_candidate": b(safe_candidate),
                "blocked_reason": blocked_reason,
                "required_review_or_fix": "prove historical formula/weight/version lineage with effective/as-of dates and no leakage",
            }
        )

    if safe_count == 0:
        scaffold_rows.append(
            {
                "formula_weight_version_lineage_id": "FWV_BLOCKED_001",
                "source_path": "",
                "source_row_reference": "",
                "effective_or_as_of_timestamp": "",
                "formula_id": "NONE",
                "weight_id": "NONE",
                "version_id": "NONE",
                "safe_for_future_recompute_input": "FALSE",
                "not_for_recompute_execution_now": "TRUE",
                "formula_lineage_usable_now": "FALSE",
                "weight_lineage_usable_now": "FALSE",
                "version_lineage_usable_now": "FALSE",
                "recompute_allowed": "FALSE",
                "ranking_allowed": "FALSE",
                "top20_selection_allowed": "FALSE",
                "factor_evidence_allowed": "FALSE",
                "replay_allowed": "FALSE",
                "blocked_reason": "NO_SAFE_AS_OF_FORMULA_WEIGHT_VERSION_CANDIDATE_FOUND",
            }
        )

    plan_rows = [
        {
            "input_group": "FORMULA_WEIGHT_VERSION_LINEAGE",
            "planning_scope_only": "TRUE",
            "required_formula_definition_lineage": "historical formula definitions with change history and effective dates",
            "required_factor_weight_lineage": "historical weight sets with version IDs and normalization rules",
            "required_version_effective_date_lineage": "stable version IDs linked to effective/as-of dates",
            "dependency_score_component_history": "V19.13 score component history lineage must be resolved",
            "dependency_factor_source_history": "V19.12 factor source history lineage must be resolved",
            "required_registry_feature_contract_linkage": "link formula/weight versions to registry and feature contract entries",
            "required_no_future_data_guardrails": "enforce no post-as-of formula/weight/version usage",
            "required_manual_review_items": "version exceptions, undocumented formula changes, missing effective dates",
            "validation_before_recompute_use": "all validation requirements must pass before any future recompute stage",
            "lineage_rebuild_executed_now": "FALSE",
            "recompute_authorized_now": "FALSE",
            "usable_for_recompute_now": "FALSE",
            "next_required_stage": "V19.15_SOURCE_QUALITY_HISTORY_REBUILD",
        }
    ]

    validation_rows = []
    validation_items = [
        "FORMULA_FIELDS_COMPLETE",
        "WEIGHTS_SUM_OR_NORMALIZATION_RULES_DOCUMENTED",
        "VERSION_IDS_STABLE",
        "EFFECTIVE_OR_AS_OF_DATES_AVAILABLE",
        "NO_CURRENT_ALIAS_LEAKAGE",
        "NO_POST_AS_OF_FORMULA_WEIGHT_USAGE",
        "NO_DYNAMIC_WEIGHTS_UNLESS_FUTURE_STAGE_ALLOWS",
        "CONSISTENT_WITH_V19_9_V19_10_V19_11_V19_12_V19_13_GUARDRAILS",
        "PROTECTED_HASHES_UNCHANGED",
        "FORBIDDEN_OUTPUT_SCAN_CLEAR",
    ]
    for i, item in enumerate(validation_items, start=1):
        validation_rows.append(
            {
                "validation_id": f"FWV_VLD_{i:03d}",
                "validation_name": item,
                "required_in_v19_14": "TRUE",
                "pass_condition": "must be TRUE before any future execution stage",
                "notes": "",
            }
        )

    blockers = [
        ("FWV_B01", "NO_SAFE_AS_OF_FORMULA_WEIGHT_VERSION_LINEAGE_CANDIDATE", "HIGH"),
        ("FWV_B02", "MISSING_HISTORICAL_FORMULA_EFFECTIVE_DATES", "HIGH"),
        ("FWV_B03", "MISSING_WEIGHT_VERSION_HISTORY", "HIGH"),
        ("FWV_B04", "CODE_ONLY_CURRENT_FORMULA_REFERENCE", "HIGH"),
        ("FWV_B05", "SCORE_COMPONENT_HISTORY_UNAVAILABLE", "HIGH"),
        ("FWV_B06", "FACTOR_SOURCE_HISTORY_UNAVAILABLE", "HIGH"),
        ("FWV_B07", "DYNAMIC_WEIGHTS_DISABLED", "HIGH"),
        ("FWV_B08", "RECOMPUTE_RANKING_TOP20_REPLAY_DISABLED_IN_V19_14", "HIGH"),
    ]
    blocker_rows = [
        {
            "blocker_id": bid,
            "blocker_name": name,
            "severity": sev,
            "blocks_recompute_execution": "TRUE",
            "required_fix_or_condition": "address in later rebuild stages with guardrails preserved",
            "notes": prior_blocked_reason if bid == "FWV_B01" and prior_blocked_reason else "",
        }
        for bid, name, sev in blockers
    ]

    next_step = "V19.15_SOURCE_QUALITY_HISTORY_REBUILD"
    next_rows = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "planning_only": "TRUE",
            "formula_weight_version_lineage_rebuild_executed": "FALSE",
            "formula_weight_version_lineage_usable_for_recompute_now": "FALSE",
            "recommended_next_patch": next_step,
            "rationale": "planning completed; formula/weight/version lineage remains not execution-ready",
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
            "has_formula_terms",
            "has_weight_terms",
            "has_version_identifier",
            "has_effective_date_or_as_of_date",
            "has_historical_sequence",
            "appears_current_snapshot_only",
            "appears_config_or_code_lineage",
            "appears_report_only",
            "appears_formula_weight_relevant",
            "safe_as_of_lineage_candidate",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_PLAN,
        plan_rows,
        [
            "input_group",
            "planning_scope_only",
            "required_formula_definition_lineage",
            "required_factor_weight_lineage",
            "required_version_effective_date_lineage",
            "dependency_score_component_history",
            "dependency_factor_source_history",
            "required_registry_feature_contract_linkage",
            "required_no_future_data_guardrails",
            "required_manual_review_items",
            "validation_before_recompute_use",
            "lineage_rebuild_executed_now",
            "recompute_authorized_now",
            "usable_for_recompute_now",
            "next_required_stage",
        ],
    )
    write_csv(
        root / OUT_CLASS,
        class_rows,
        ["source_id", "source_path", "safety_classification", "safe_as_of_lineage_candidate", "blocked_reason", "required_review_or_fix"],
    )
    write_csv(
        root / OUT_SCAFFOLD,
        scaffold_rows,
        [
            "formula_weight_version_lineage_id",
            "source_path",
            "source_row_reference",
            "effective_or_as_of_timestamp",
            "formula_id",
            "weight_id",
            "version_id",
            "safe_for_future_recompute_input",
            "not_for_recompute_execution_now",
            "formula_lineage_usable_now",
            "weight_lineage_usable_now",
            "version_lineage_usable_now",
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
        ["validation_id", "validation_name", "required_in_v19_14", "pass_condition", "notes"],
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
            "formula_weight_version_lineage_rebuild_executed",
            "formula_weight_version_lineage_usable_for_recompute_now",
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
            "# V19.14 Formula Weight Version Lineage Rebuild Report",
            "",
            "## Scope",
            "- V19.14 is reporting/planning/design only.",
            "- No point-in-time recompute, ranking, top20 selection, replay matrix, evidence, trading, or performance outputs are created.",
            "",
            "## Current Conclusion",
            f"- Prior-stage gate status acceptable: `{b(prior_stage_ok)}`.",
            f"- Safe as-of formula/weight/version lineage candidates found: `{safe_count}`.",
            "- Formula/weight/version lineage usable now: `FALSE`.",
            "",
            "## Blockers",
            "- Historical formula/weight/version lineage is incomplete or blocked.",
            "- Effective-date/version continuity and no-leakage conditions are not yet satisfied.",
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
        "FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD_EXECUTED: FALSE",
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
    print(f"SAFE_ASOF_FORMULA_WEIGHT_VERSION_CANDIDATES: {safe_count}")
    print("FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD_EXECUTED: FALSE")
    print("POINT_IN_TIME_RECOMPUTE_EXECUTED: FALSE")
    print(f"PROTECTED_HASHES_UNCHANGED: {b(protected_ok)}")
    print(f"NEXT_RECOMMENDED_STEP: {next_step}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.14 formula/weight/version lineage rebuild plan")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
