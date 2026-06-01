from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.12"
PATCH_NAME = "FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD"

OUT_DIR = "outputs/v19/source_rebuild"
OUT_DIR_REPLAY = "outputs/v19/replay"
OUT_INV = f"{OUT_DIR}/V19_12_FACTOR_SOURCE_HISTORY_SOURCE_INVENTORY.csv"
OUT_PLAN = f"{OUT_DIR}/V19_12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN.csv"
OUT_CLASS = f"{OUT_DIR}/V19_12_FACTOR_SOURCE_HISTORY_CANDIDATE_SAFETY_CLASSIFICATION.csv"
OUT_SCAFFOLD = f"{OUT_DIR}/V19_12_FACTOR_SOURCE_HISTORY_MINIMAL_SCAFFOLD.csv"
OUT_VALID = f"{OUT_DIR}/V19_12_FACTOR_SOURCE_HISTORY_VALIDATION_REQUIREMENTS.csv"
OUT_BLOCK = f"{OUT_DIR}/V19_12_FACTOR_SOURCE_HISTORY_BLOCKERS.csv"
OUT_NEXT = f"{OUT_DIR}/V19_12_FACTOR_SOURCE_HISTORY_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_INV_REPLAY = f"{OUT_DIR_REPLAY}/V19_12_FACTOR_SOURCE_HISTORY_SOURCE_INVENTORY.csv"
OUT_PLAN_REPLAY = f"{OUT_DIR_REPLAY}/V19_12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN.csv"
OUT_CLASS_REPLAY = f"{OUT_DIR_REPLAY}/V19_12_CANDIDATE_SAFETY_CLASSIFICATION.csv"
OUT_SCAFFOLD_REPLAY = f"{OUT_DIR_REPLAY}/V19_12_FACTOR_SOURCE_HISTORY_MINIMAL_SCAFFOLD.csv"
OUT_VALID_REPLAY = f"{OUT_DIR_REPLAY}/V19_12_FACTOR_SOURCE_HISTORY_VALIDATION_REQUIREMENTS.csv"
OUT_BLOCK_REPLAY = f"{OUT_DIR_REPLAY}/V19_12_FACTOR_SOURCE_HISTORY_BLOCKERS.csv"
OUT_NEXT_REPLAY = f"{OUT_DIR_REPLAY}/V19_12_NEXT_STEP_DECISION_SUMMARY.csv"
# Backward compatibility aliases in source_rebuild.
OUT_CLASS_ALIAS = f"{OUT_DIR}/V19_12_CANDIDATE_SAFETY_CLASSIFICATION.csv"
OUT_NEXT_ALIAS = f"{OUT_DIR}/V19_12_NEXT_STEP_DECISION_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_FACTOR_SOURCE_HISTORY_REBUILD_PLAN.md"
OUT_REPORT_CURRENT_ALIAS = "outputs/v19/read_center/V19_CURRENT_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_12_READ_FIRST.txt"

REQ: dict[str, list[str]] = {
    "v19_11_read_first": ["outputs/v19/ops/V19_11_READ_FIRST.txt"],
    "v19_11_plan": ["outputs/v19/replay/V19_11_MISSING_HISTORICAL_INPUT_REBUILD_PLAN.csv"],
    "v19_11_prio": ["outputs/v19/replay/V19_11_REBUILD_PRIORITY_MATRIX.csv"],
    "v19_11_dep": ["outputs/v19/replay/V19_11_HISTORICAL_INPUT_DEPENDENCY_MAP.csv"],
    "v19_11_valid": ["outputs/v19/replay/V19_11_REBUILD_VALIDATION_REQUIREMENTS.csv"],
    "v19_11_risk": ["outputs/v19/replay/V19_11_REBUILD_BLOCKERS_AND_RISKS.csv"],
    "v19_11_seq": ["outputs/v19/replay/V19_11_SAFE_STAGE_SEQUENCE.csv"],
    "v19_11_next": ["outputs/v19/replay/V19_11_NEXT_STEP_DECISION_SUMMARY.csv"],
    "v19_10_feat": ["outputs/v19/replay/V19_10_RECOMPUTE_FEATURE_SOURCE_AVAILABILITY.csv"],
    "v19_10_gap": ["outputs/v19/replay/V19_10_RECOMPUTE_REQUIRED_INPUT_GAP_MATRIX.csv"],
    "v19_2_contract": ["outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv"],
    "v19_9_guard": ["outputs/v19/replay/V19_9_NO_FUTURE_DATA_RANKED_RECOMPUTE_GUARDRAILS.csv"],
    "v19_6_price": [
        "outputs/v19/source_rebuild/V19_6_PRICE_HISTORY_INDEX.csv",
        "outputs/v19/historical_sources/V19_6_PRICE_HISTORY_INDEX.csv",
    ],
    "v19_6_uni": [
        "outputs/v19/source_rebuild/V19_6_TICKER_UNIVERSE_CANDIDATE_HISTORY.csv",
        "outputs/v19/historical_sources/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv",
    ],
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


def resolve(root: Path) -> tuple[dict[str, Path], list[str]]:
    out: dict[str, Path] = {}
    miss: list[str] = []
    for k, cands in REQ.items():
        pick = None
        for rel in cands:
            p = root / rel
            if p.exists():
                pick = p
                break
        if pick:
            out[k] = pick
        else:
            miss.append(f"{k}->{cands[0]}")
    return out, miss


def first_col(fields: list[str], options: list[str]) -> str:
    lmap = {f.lower(): f for f in fields}
    for o in options:
        if o.lower() in lmap:
            return lmap[o.lower()]
    return ""


def contains_any(cols: list[str], needles: list[str]) -> bool:
    c = " ".join(x.lower() for x in cols)
    return any(n.lower() in c for n in needles)


def guess_source_type(path: str) -> str:
    p = path.lower()
    if "feature_store" in p:
        return "FEATURE_CONTRACT_OR_SCHEMA"
    if "registry" in p:
        return "FACTOR_REGISTRY"
    if "price_history" in p:
        return "PRICE_ONLY_SOURCE"
    if "universe" in p:
        return "UNIVERSE_SOURCE"
    if "ranked" in p or "top20" in p or "action_packet" in p:
        return "CURRENT_SNAPSHOT_OR_ACTION"
    return "UNKNOWN_SOURCE"


def run(root: Path) -> int:
    resolved, miss = resolve(root)
    if miss:
        raise RuntimeError("Missing required inputs: " + ", ".join(miss))

    rf11 = read_kv(resolved["v19_11_read_first"])
    _, _, s1 = read_csv(resolved["v19_11_plan"])
    _, _, s2 = read_csv(resolved["v19_11_prio"])
    _, _, s3 = read_csv(resolved["v19_11_dep"])
    _, _, s4 = read_csv(resolved["v19_11_valid"])
    _, _, s5 = read_csv(resolved["v19_11_risk"])
    _, _, s6 = read_csv(resolved["v19_11_seq"])
    next11_rows, _, s7 = read_csv(resolved["v19_11_next"])
    feat10_rows, _, s8 = read_csv(resolved["v19_10_feat"])
    gap10_rows, _, s9 = read_csv(resolved["v19_10_gap"])
    contract_rows, contract_fields, s10 = read_csv(resolved["v19_2_contract"])
    _, guard_fields, s11 = read_csv(resolved["v19_9_guard"])
    price_rows, price_fields, s12 = read_csv(resolved["v19_6_price"])
    uni_rows, uni_fields, s13 = read_csv(resolved["v19_6_uni"])
    if any(s != "OK" for s in [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13]):
        raise RuntimeError("Unreadable required input CSV.")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    # Validate V19.11 preconditions
    v11_status = clean(rf11.get("STATUS"))
    v11_reporting = clean(rf11.get("REPORTING_ONLY")) == "TRUE"
    v11_planning = clean(rf11.get("PLANNING_ONLY")) == "TRUE"
    v11_design = clean(rf11.get("DESIGN_ONLY")) == "TRUE"
    v11_rebuild_exec = clean(rf11.get("HISTORICAL_INPUT_REBUILD_EXECUTED")) == "TRUE"
    v11_recompute_exec = clean(rf11.get("POINT_IN_TIME_RECOMPUTE_EXECUTED")) == "TRUE"
    v11_plan_ready = clean(rf11.get("REBUILD_PLAN_READY")) == "TRUE"
    v11_rebuild_ready = clean(rf11.get("REBUILD_EXECUTION_READY")) == "TRUE"
    v11_recompute_ready = clean(rf11.get("RECOMPUTE_EXECUTION_READY")) == "TRUE"
    v11_next = clean(rf11.get("NEXT_RECOMMENDED_STEP"))

    # Candidate source inventory set (local only)
    candidate_paths = [
        resolved["v19_2_contract"],
        root / "outputs/v19/feature_store/V19_2_FEATURE_SOURCE_REQUIREMENTS.csv",
        root / "outputs/v19/registry/V19_0_ACTIVE_SOURCE_REGISTRY.csv",
        root / "outputs/v19/registry/V19_1_UNIVERSAL_FACTOR_REGISTRY.csv",
        resolved["v19_10_feat"],
        resolved["v19_6_price"],
        resolved["v19_6_uni"],
        root / "outputs/v19/historical_sources/V19_6_SOURCE_AVAILABILITY_HISTORY.csv",
        root / "outputs/v19/historical_sources/V19_8_TOP20_RANKED_REBUILD_SOURCE_INVENTORY.csv",
        root / "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
        root / "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
    ]

    inv_rows = []
    class_rows = []
    safe_candidates = 0
    scaffold_rows = []

    for i, p in enumerate(candidate_paths, start=1):
        exists = p.exists()
        rows: list[dict[str, str]] = []
        fields: list[str] = []
        status = "MISSING"
        if exists:
            rows, fields, status = read_csv(p)
        row_count = len(rows) if status == "OK" else 0
        col_count = len(fields) if status == "OK" else 0
        id_col = first_col(fields, ["ticker", "security_id", "symbol"])
        asof_col = first_col(fields, ["as_of_date", "effective_date", "snapshot_timestamp", "date", "timestamp"])
        factor_like = contains_any(fields, ["factor", "signal", "alpha", "feature"])
        leak_like = contains_any(fields, ["rank", "score", "top20", "action", "recommendation"])
        price_only = contains_any(fields, ["open", "high", "low", "close", "volume"]) and not factor_like
        uses_current = leak_like and contains_any(fields, ["current", "top20", "rank", "score"])

        min_date = ""
        max_date = ""
        if row_count > 0 and asof_col:
            vals = sorted({clean(r.get(asof_col)) for r in rows if clean(r.get(asof_col))})
            if vals:
                min_date = vals[0]
                max_date = vals[-1]

        # conservative safety classification
        classification = "UNKNOWN_REVIEW_REQUIRED"
        safe = False
        blocked_reason = ""
        source_type = guess_source_type(str(p).replace("\\", "/"))
        likely_group = "FACTOR_SOURCE_HISTORY"

        if not exists or status != "OK":
            classification = "NOT_RELEVANT"
            blocked_reason = "SOURCE_MISSING_OR_UNREADABLE"
        elif price_only:
            classification = "PRICE_ONLY_NOT_FACTOR_SOURCE"
            blocked_reason = "price-only data cannot reconstruct factor source history"
        elif uses_current:
            classification = "CURRENT_SNAPSHOT_ONLY_BLOCKED"
            blocked_reason = "current/rank/score/top20/action leakage risk"
        elif leak_like:
            classification = "RANK_SCORE_TOP20_LEAKAGE_BLOCKED"
            blocked_reason = "rank/score/top20/action fields present"
        elif factor_like and row_count > 0 and asof_col:
            classification = "SAFE_AS_OF_FACTOR_SOURCE_CANDIDATE"
            safe = True
        elif factor_like and row_count > 0 and not asof_col:
            classification = "PARTIAL_TIMESTAMP_REVIEW_REQUIRED"
            blocked_reason = "factor-like fields present but missing as_of/effective/snapshot timestamp"
        elif not factor_like:
            classification = "NOT_RELEVANT"
            blocked_reason = "no factor-like fields detected"

        if safe:
            safe_candidates += 1

        inv_rows.append(
            {
                "source_id": f"SRC_{i:03d}",
                "source_path": str(p.relative_to(root)).replace("\\", "/") if exists else str(p).replace("\\", "/"),
                "source_exists": b(exists),
                "row_count": row_count,
                "column_count": col_count,
                "identifier_columns_found": id_col,
                "timestamp_columns_found": asof_col,
                "factor_like_columns_found": b(factor_like),
                "rank_score_top20_action_columns_found": b(leak_like),
                "source_type": source_type,
                "likely_factor_group": likely_group,
                "min_date": min_date,
                "max_date": max_date,
                "appears_historical_sequence": b(bool(asof_col and row_count > 0)),
                "uses_current_snapshot": b(uses_current),
                "uses_price_only": b(price_only),
                "safe_for_factor_source_history": b(safe),
                "safety_classification": classification,
                "blocked_reason": blocked_reason,
            }
        )
        class_rows.append(
            {
                "source_id": f"SRC_{i:03d}",
                "source_path": str(p.relative_to(root)).replace("\\", "/") if exists else str(p).replace("\\", "/"),
                "safety_classification": classification,
                "safe_for_factor_source_history": b(safe),
                "blocked_reason": blocked_reason,
                "required_review_or_fix": "add as_of/effective/snapshot timestamp lineage and remove leakage fields",
            }
        )

        # minimal scaffold can include metadata-only rows for safe candidates only
        if safe:
            sample_limit = min(10, row_count)
            group_col = first_col(fields, ["feature_role", "factor_group", "source_group"])
            factor_field_col = first_col(fields, ["feature_name", "factor_name", "signal_name"])
            for j in range(sample_limit):
                rr = rows[j]
                scaffold_rows.append(
                    {
                        "factor_source_history_id": f"FSH_{i:03d}_{j+1:03d}",
                        "source_path": str(p.relative_to(root)).replace("\\", "/"),
                        "source_row_reference": str(j + 2),  # header offset
                        "source_record_id": clean(rr.get(first_col(fields, ["id", "record_id", "source_id"]))),
                        "ticker_or_security_id": clean(rr.get(id_col)) if id_col else "",
                        "as_of_or_effective_or_snapshot_timestamp": clean(rr.get(asof_col)) if asof_col else "",
                        "factor_source_group": clean(rr.get(group_col)) if group_col else "UNKNOWN_GROUP",
                        "factor_source_field": clean(rr.get(factor_field_col)) if factor_field_col else "UNKNOWN_FIELD",
                        "raw_value_allowed": "TRUE",
                        "normalized_value_created": "FALSE",
                        "safe_for_future_recompute_input": "TRUE",
                        "not_for_recompute_execution_now": "TRUE",
                        "evidence_generation_allowed": "FALSE",
                        "ranking_allowed": "FALSE",
                        "top20_selection_allowed": "FALSE",
                        "blocked_reason": "",
                    }
                )

    # if no safe scaffold rows, write a blocking stub row (non-usable)
    scaffold_created = len(scaffold_rows) > 0
    if not scaffold_created:
        scaffold_rows.append(
            {
                "factor_source_history_id": "FSH_BLOCKED_001",
                "source_path": "",
                "source_row_reference": "",
                "source_record_id": "",
                "ticker_or_security_id": "",
                "as_of_or_effective_or_snapshot_timestamp": "",
                "factor_source_group": "NONE",
                "factor_source_field": "NONE",
                "raw_value_allowed": "FALSE",
                "normalized_value_created": "FALSE",
                "safe_for_future_recompute_input": "FALSE",
                "not_for_recompute_execution_now": "TRUE",
                "evidence_generation_allowed": "FALSE",
                "ranking_allowed": "FALSE",
                "top20_selection_allowed": "FALSE",
                "blocked_reason": "NO_SAFE_AS_OF_FACTOR_SOURCE_CANDIDATE_FOUND",
            }
        )

    minimal_rebuild_executed = False
    usable_for_recompute_now = False
    can_minimal_now = scaffold_created

    plan_rows = [
        {
            "input_group": "FACTOR_SOURCE_HISTORY",
            "current_v19_11_priority": "P0",
            "required_source_artifacts": "local factor-source files with as_of/effective/snapshot timestamp lineage",
            "required_timestamp_fields": "as_of_date/effective_date/snapshot_timestamp",
            "allowed_source_types": "SAFE_AS_OF_FACTOR_SOURCE_CANDIDATE",
            "blocked_source_types": "CURRENT_SNAPSHOT_ONLY_BLOCKED,PRICE_ONLY_NOT_FACTOR_SOURCE,RANK_SCORE_TOP20_LEAKAGE_BLOCKED",
            "minimum_viable_rebuild_definition": "metadata-level historical factor-source references with as_of-safe timestamps",
            "validation_acceptance_criteria": "non-zero safe candidates + timestamp lineage + no leakage + guardrail preserved",
            "can_minimal_rebuild_now": b(can_minimal_now),
            "minimal_rebuild_executed": b(minimal_rebuild_executed),
            "usable_for_recompute_now": b(usable_for_recompute_now),
            "remaining_gaps": "true factor-source historical lineage still incomplete for recompute execution",
            "next_required_stage": "V19.13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN",
        }
    ]

    valid_rows = []
    valid_names = [
        "SOURCE_EXISTS",
        "ROW_COUNT_NON_ZERO",
        "IDENTIFIER_PRESENT_WHERE_REQUIRED",
        "AS_OF_EFFECTIVE_SNAPSHOT_TIMESTAMP_PRESENT",
        "HISTORICAL_SEQUENCE_SUPPORT",
        "NO_CURRENT_ALIAS_RANK_SCORE_TOP20_ACTION_LEAKAGE",
        "NO_PRICE_ONLY_RECONSTRUCTION",
        "NO_FACTOR_EVIDENCE_GENERATION",
        "NO_FORWARD_RETURNS",
        "NO_DYNAMIC_WEIGHTS",
        "NO_SIMULATED_DECISIONS",
        "NO_BROKER_ORDER_TRADING",
        "NO_OFFICIAL_RECOMMENDATION",
        "PROTECTED_HASHES_UNCHANGED",
        "UTF8_REPORT_READABLE",
    ]
    for i, name in enumerate(valid_names, start=1):
        valid_rows.append(
            {
                "validation_id": f"VLD_{i:03d}",
                "validation_name": name,
                "required_in_v19_12": "TRUE",
                "pass_condition": "must be TRUE before any future execution stage",
                "notes": "",
            }
        )

    block_rows = [
        ("B01", "CURRENT_ALIAS_RANK_SCORE_TOP20_ACTION_BLOCKED", "HIGH"),
        ("B02", "PRICE_ONLY_RECONSTRUCTION_BLOCKED", "HIGH"),
        ("B03", "NO_SAFE_AS_OF_FACTOR_SOURCE_CANDIDATE" if not scaffold_created else "SAFE_CANDIDATES_PRESENT_BUT_EXECUTION_STILL_BLOCKED", "HIGH"),
        ("B04", "FACTOR_EVIDENCE_DISABLED", "HIGH"),
        ("B05", "FORWARD_RETURNS_DISABLED", "HIGH"),
        ("B06", "DYNAMIC_WEIGHTS_DISABLED", "HIGH"),
        ("B07", "SIMULATED_BUY_SELL_DISABLED", "HIGH"),
        ("B08", "BROKER_ORDER_TRADING_DISABLED", "HIGH"),
    ]
    blockers_out = [
        {
            "blocker_id": bid,
            "blocker_name": name,
            "severity": sev,
            "blocks_recompute_execution": "TRUE",
            "required_fix_or_condition": "address in later rebuild stages with guardrail preservation",
            "notes": "",
        }
        for bid, name, sev in block_rows
    ]

    next_step = "V19.13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN"
    if not scaffold_created:
        next_step = "V19.13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN"

    next_rows = [
        {
            "current_patch": PATCH_VERSION,
            "status": "WARN",
            "factor_source_history_plan_created": "TRUE",
            "factor_source_history_minimal_scaffold_created": b(scaffold_created),
            "factor_source_history_rebuild_executed": "FALSE",
            "factor_source_history_usable_for_recompute_now": "FALSE",
            "recommended_next_patch": next_step,
            "rationale": "planning completed; factor-source history not yet execution-ready",
            "notes": "",
        }
    ]

    write_csv(
        root / OUT_INV,
        inv_rows,
        [
            "source_id",
            "source_path",
            "source_exists",
            "row_count",
            "column_count",
            "identifier_columns_found",
            "timestamp_columns_found",
            "factor_like_columns_found",
            "rank_score_top20_action_columns_found",
            "source_type",
            "likely_factor_group",
            "min_date",
            "max_date",
            "appears_historical_sequence",
            "uses_current_snapshot",
            "uses_price_only",
            "safe_for_factor_source_history",
            "safety_classification",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_INV_REPLAY,
        inv_rows,
        [
            "source_id",
            "source_path",
            "source_exists",
            "row_count",
            "column_count",
            "identifier_columns_found",
            "timestamp_columns_found",
            "factor_like_columns_found",
            "rank_score_top20_action_columns_found",
            "source_type",
            "likely_factor_group",
            "min_date",
            "max_date",
            "appears_historical_sequence",
            "uses_current_snapshot",
            "uses_price_only",
            "safe_for_factor_source_history",
            "safety_classification",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_PLAN,
        plan_rows,
        [
            "input_group",
            "current_v19_11_priority",
            "required_source_artifacts",
            "required_timestamp_fields",
            "allowed_source_types",
            "blocked_source_types",
            "minimum_viable_rebuild_definition",
            "validation_acceptance_criteria",
            "can_minimal_rebuild_now",
            "minimal_rebuild_executed",
            "usable_for_recompute_now",
            "remaining_gaps",
            "next_required_stage",
        ],
    )
    write_csv(
        root / OUT_PLAN_REPLAY,
        plan_rows,
        [
            "input_group",
            "current_v19_11_priority",
            "required_source_artifacts",
            "required_timestamp_fields",
            "allowed_source_types",
            "blocked_source_types",
            "minimum_viable_rebuild_definition",
            "validation_acceptance_criteria",
            "can_minimal_rebuild_now",
            "minimal_rebuild_executed",
            "usable_for_recompute_now",
            "remaining_gaps",
            "next_required_stage",
        ],
    )
    write_csv(
        root / OUT_CLASS,
        class_rows,
        ["source_id", "source_path", "safety_classification", "safe_for_factor_source_history", "blocked_reason", "required_review_or_fix"],
    )
    write_csv(
        root / OUT_CLASS_ALIAS,
        class_rows,
        ["source_id", "source_path", "safety_classification", "safe_for_factor_source_history", "blocked_reason", "required_review_or_fix"],
    )
    write_csv(
        root / OUT_CLASS_REPLAY,
        class_rows,
        ["source_id", "source_path", "safety_classification", "safe_for_factor_source_history", "blocked_reason", "required_review_or_fix"],
    )
    write_csv(
        root / OUT_SCAFFOLD,
        scaffold_rows,
        [
            "factor_source_history_id",
            "source_path",
            "source_row_reference",
            "source_record_id",
            "ticker_or_security_id",
            "as_of_or_effective_or_snapshot_timestamp",
            "factor_source_group",
            "factor_source_field",
            "raw_value_allowed",
            "normalized_value_created",
            "safe_for_future_recompute_input",
            "not_for_recompute_execution_now",
            "evidence_generation_allowed",
            "ranking_allowed",
            "top20_selection_allowed",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_SCAFFOLD_REPLAY,
        scaffold_rows,
        [
            "factor_source_history_id",
            "source_path",
            "source_row_reference",
            "source_record_id",
            "ticker_or_security_id",
            "as_of_or_effective_or_snapshot_timestamp",
            "factor_source_group",
            "factor_source_field",
            "raw_value_allowed",
            "normalized_value_created",
            "safe_for_future_recompute_input",
            "not_for_recompute_execution_now",
            "evidence_generation_allowed",
            "ranking_allowed",
            "top20_selection_allowed",
            "blocked_reason",
        ],
    )
    write_csv(
        root / OUT_VALID,
        valid_rows,
        ["validation_id", "validation_name", "required_in_v19_12", "pass_condition", "notes"],
    )
    write_csv(
        root / OUT_VALID_REPLAY,
        valid_rows,
        ["validation_id", "validation_name", "required_in_v19_12", "pass_condition", "notes"],
    )
    write_csv(
        root / OUT_BLOCK,
        blockers_out,
        ["blocker_id", "blocker_name", "severity", "blocks_recompute_execution", "required_fix_or_condition", "notes"],
    )
    write_csv(
        root / OUT_BLOCK_REPLAY,
        blockers_out,
        ["blocker_id", "blocker_name", "severity", "blocks_recompute_execution", "required_fix_or_condition", "notes"],
    )
    write_csv(
        root / OUT_NEXT,
        next_rows,
        [
            "current_patch",
            "status",
            "factor_source_history_plan_created",
            "factor_source_history_minimal_scaffold_created",
            "factor_source_history_rebuild_executed",
            "factor_source_history_usable_for_recompute_now",
            "recommended_next_patch",
            "rationale",
            "notes",
        ],
    )
    write_csv(
        root / OUT_NEXT_ALIAS,
        next_rows,
        [
            "current_patch",
            "status",
            "factor_source_history_plan_created",
            "factor_source_history_minimal_scaffold_created",
            "factor_source_history_rebuild_executed",
            "factor_source_history_usable_for_recompute_now",
            "recommended_next_patch",
            "rationale",
            "notes",
        ],
    )
    write_csv(
        root / OUT_NEXT_REPLAY,
        next_rows,
        [
            "current_patch",
            "status",
            "factor_source_history_plan_created",
            "factor_source_history_minimal_scaffold_created",
            "factor_source_history_rebuild_executed",
            "factor_source_history_usable_for_recompute_now",
            "recommended_next_patch",
            "rationale",
            "notes",
        ],
    )

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    action_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]
    protected_ok = top_ok and ranked_ok and action_ok

    status = "WARN"
    if not protected_ok or v11_rebuild_exec or v11_recompute_exec:
        status = "FAIL"

    report = "\n".join(
        [
            "# V19.12 因子来源历史重建计划/最小脚手架报告",
            "",
            "## 1) 范围与边界",
            "- V19.12 以规划为主（REPORTING_ONLY）。",
            "- 不执行点时重算，不创建历史 ranked/Top20，不创建 replay 矩阵。",
            "- 不生成 factor evidence/forward returns/dynamic weights/simulated decisions，不触发交易相关行为。",
            "",
            "## 2) 最小脚手架决策",
            f"- FACTOR_SOURCE_HISTORY_MINIMAL_SCAFFOLD_CREATED：`{b(scaffold_created)}`。",
            "- 即使创建脚手架，也仅为来源历史元数据/原始引用，不允许用于当前重算执行。",
            "- FACTOR_SOURCE_HISTORY_REBUILD_EXECUTED：`FALSE`。",
            "- FACTOR_SOURCE_HISTORY_USABLE_FOR_RECOMPUTE_NOW：`FALSE`。",
            "",
            "## 3) 来源分类结论",
            f"- 安全候选数量：{safe_candidates}。",
            "- 当前别名/排名/Top20/行动包相关字段仍被阻断，price-only 仍被阻断。",
            "",
            "## 4) 下一步建议",
            f"- `{next_step}`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)
    write_text(root / OUT_REPORT_CURRENT_ALIAS, report)

    rf = [
        f"STATUS: {status}",
        "REPORTING_ONLY: TRUE",
        "PLANNING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "FACTOR_SOURCE_HISTORY_REBUILD_PLAN_CREATED: TRUE",
        f"FACTOR_SOURCE_HISTORY_MINIMAL_SCAFFOLD_CREATED: {b(scaffold_created)}",
        "FACTOR_SOURCE_HISTORY_REBUILD_EXECUTED: FALSE",
        "FACTOR_SOURCE_HISTORY_USABLE_FOR_RECOMPUTE_NOW: FALSE",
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
        f"V19_11_STATUS: {v11_status}",
        f"V19_11_REPORTING_ONLY_TRUE: {b(v11_reporting)}",
        f"V19_11_PLANNING_ONLY_TRUE: {b(v11_planning)}",
        f"V19_11_DESIGN_ONLY_TRUE: {b(v11_design)}",
        f"V19_11_REBUILD_PLAN_READY_TRUE: {b(v11_plan_ready)}",
        f"V19_11_REBUILD_EXECUTION_READY_FALSE: {b(not v11_rebuild_ready)}",
        f"V19_11_RECOMPUTE_EXECUTION_READY_FALSE: {b(not v11_recompute_ready)}",
        f"V19_11_NEXT_STEP_EXPECTED: {b(v11_next == 'V19.12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD')}",
        f"PROTECTED_HASHES_UNCHANGED: {b(protected_ok)}",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED[1]]}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED[2]]}",
        f"NEXT_RECOMMENDED_STEP: {next_step}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_INVENTORY_ROWS: {len(inv_rows)}")
    print(f"SAFE_CANDIDATE_COUNT: {safe_candidates}")
    print(f"MINIMAL_SCAFFOLD_CREATED: {b(scaffold_created)}")
    print("FACTOR_SOURCE_HISTORY_REBUILD_EXECUTED: FALSE")
    print("FACTOR_SOURCE_HISTORY_USABLE_FOR_RECOMPUTE_NOW: FALSE")
    print(f"PROTECTED_HASHES_UNCHANGED: {b(protected_ok)}")
    print(f"NEXT_RECOMMENDED_STEP: {next_step}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.12 factor source history rebuild plan or minimal scaffold")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
