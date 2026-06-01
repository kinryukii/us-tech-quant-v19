from __future__ import annotations

import argparse
import csv
import hashlib
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.8"
PATCH_NAME = "HISTORICAL_TOP20_RANKED_SNAPSHOT_REBUILD_DESIGN"

OUT_DIR = "outputs/v19/historical_sources"
OUT_INVENTORY = f"{OUT_DIR}/V19_8_TOP20_RANKED_REBUILD_SOURCE_INVENTORY.csv"
OUT_CONTRACT = f"{OUT_DIR}/V19_8_TOP20_RANKED_REBUILD_CONTRACT.csv"
OUT_METHODS = f"{OUT_DIR}/V19_8_TOP20_RANKED_RECONSTRUCTION_METHODS.csv"
OUT_GUARDRAILS = f"{OUT_DIR}/V19_8_TOP20_RANKED_NO_FUTURE_DATA_GUARDRAILS.csv"
OUT_FEAS = f"{OUT_DIR}/V19_8_TOP20_RANKED_REBUILD_FEASIBILITY_MATRIX.csv"
OUT_BLOCKERS = f"{OUT_DIR}/V19_8_TOP20_RANKED_REBUILD_BLOCKER_REPORT.csv"
OUT_SUMMARY = f"{OUT_DIR}/V19_8_TOP20_RANKED_REBUILD_READINESS_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_8_HISTORICAL_TOP20_RANKED_SNAPSHOT_REBUILD_DESIGN_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_HISTORICAL_TOP20_RANKED_SNAPSHOT_REBUILD_DESIGN_REPORT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_8_READ_FIRST.txt"

REQUIRED = [
    "outputs/v19/ops/V19_7_READ_FIRST.txt",
    "outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_SUMMARY.csv",
    "outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_AS_OF_AVAILABILITY_MATRIX.csv",
    "outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_TOP20_RANKED_BLOCK_CHECK.csv",
    "outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_BLOCKER_REPORT.csv",
    "outputs/v19/historical_sources/V19_6_PRICE_HISTORY_INDEX.csv",
    "outputs/v19/historical_sources/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv",
    "outputs/v19/historical_sources/V19_6_CURRENT_TOP20_CAPTURE_ARCHIVE.csv",
    "outputs/v19/historical_sources/V19_6_CURRENT_RANKED_CAPTURE_ARCHIVE.csv",
    "outputs/v19/historical_sources/V19_6_SOURCE_AVAILABILITY_HISTORY.csv",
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


def parse_date(v: object) -> str:
    s = clean(v)
    if not s:
        return ""
    s = s[:10]
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return ""


def metric_value(rows: list[dict[str, str]], metric: str, default: str = "") -> str:
    for r in rows:
        if clean(r.get("metric")) == metric:
            return clean(r.get("value"))
    return default


def metric_rows(metrics: dict[str, object]) -> list[dict[str, object]]:
    return [{"metric": k, "value": v} for k, v in metrics.items()]


def has_field(fields: Sequence[str], patterns: Sequence[str]) -> bool:
    low = [f.lower() for f in fields]
    return any(p in low for p in patterns)


def classify_source(path_rel: str) -> str:
    p = path_rel.lower()
    if "v19_6_current_top20_capture_archive" in p:
        return "CURRENT_TOP20_CAPTURE"
    if "v19_6_current_ranked_capture_archive" in p:
        return "CURRENT_RANKED_CAPTURE"
    if "outputs/v18/candidates/" in p and "ranked" in p:
        return "V18_RANKED_OUTPUT"
    if "outputs/v18/candidates/" in p and "top" in p:
        return "V18_CANDIDATE_OUTPUT"
    if "history" in p or re.search(r"\d{8}_\d{6}", p):
        if "outputs/v18" in p:
            return "V18_ARCHIVE_OUTPUT"
        return "PRIOR_VERSION_OUTPUT"
    if "price" in p:
        return "PRICE_HISTORY_ONLY"
    return "UNKNOWN_OPTIONAL_SOURCE"


def source_version_guess(path_rel: str) -> str:
    m = re.search(r"(v\d+)", path_rel.lower())
    return m.group(1).upper() if m else "UNKNOWN"


def discover_inventory_files(root: Path) -> list[Path]:
    candidates: set[Path] = set()
    explicit = [
        "outputs/v19/historical_sources/V19_6_CURRENT_TOP20_CAPTURE_ARCHIVE.csv",
        "outputs/v19/historical_sources/V19_6_CURRENT_RANKED_CAPTURE_ARCHIVE.csv",
        "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
        "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    ]
    for p in explicit:
        fp = root / p
        if fp.exists():
            candidates.add(fp)
    patterns = [
        "outputs/v18/candidates/*.csv",
        "outputs/v18/candidates/history/*.csv",
        "outputs/v18/signal_snapshots/history/*.csv",
        "outputs/v18/rolling_coverage/*SNAPSHOT*.csv",
        "outputs/v18/manual_review/*RANKED*.csv",
        "outputs/v18/manual_review/*TOP20*.csv",
        "outputs/v17/**/*.csv",
        "outputs/v16/**/*.csv",
        "state/**/*.csv",
    ]
    for pat in patterns:
        for p in root.glob(pat):
            if p.is_file():
                name = p.name.lower()
                rel = str(p.relative_to(root)).replace("\\", "/").lower()
                if any(k in name for k in ["ranked", "top20", "candidate", "snapshot", "archive", "universe"]):
                    candidates.add(p)
                elif "recommendation_snapshots" in rel or "candidate_forward_tracker" in rel:
                    candidates.add(p)
    return sorted(candidates)


def run(root: Path) -> int:
    missing = [p for p in REQUIRED if not (root / p).exists()]
    if missing:
        raise RuntimeError("Missing required inputs: " + ", ".join(missing))

    # Readability check for required CSV inputs
    for p in REQUIRED[1:]:
        _, _, s = read_csv(root / p)
        if s != "OK":
            raise RuntimeError(f"Required CSV unreadable: {p}:{s}")

    rf7 = read_kv(root / "outputs/v19/ops/V19_7_READ_FIRST.txt")
    r2sum, _, _ = read_csv(root / "outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_SUMMARY.csv")
    r2matrix, _, _ = read_csv(root / "outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_AS_OF_AVAILABILITY_MATRIX.csv")
    block_check, _, _ = read_csv(root / "outputs/v19/replay/V19_7_REPLAY_DRY_RUN_R2_TOP20_RANKED_BLOCK_CHECK.csv")

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    # A) Source inventory
    inv_rows: list[dict[str, object]] = []
    source_files = discover_inventory_files(root)
    for i, fp in enumerate(source_files, start=1):
        rel = str(fp.relative_to(root)).replace("\\", "/")
        rows, fields, status = read_csv(fp)
        exists = fp.exists()
        row_count = len(rows) if status == "OK" else 0
        col_count = len(fields)
        has_ticker = has_field(fields, ["ticker", "symbol"])
        has_rank = has_field(fields, ["rank"])
        has_score = has_field(fields, ["score", "composite_candidate_score"])
        has_date = has_field(fields, ["date", "price_date"])
        has_asof = has_field(fields, ["as_of", "asof"])
        has_ts = has_field(fields, ["snapshot_timestamp", "capture_timestamp"])

        date_values = []
        if status == "OK" and rows:
            candidate_cols = [f for f in fields if f.lower() in {"date", "price_date", "latest_price_date", "as_of_date", "capture_date", "snapshot_date"}]
            for r in rows[:5000]:
                for c in candidate_cols:
                    d = parse_date(r.get(c))
                    if d:
                        date_values.append(d)
                        break
        earliest = min(date_values) if date_values else ""
        latest = max(date_values) if date_values else ""

        category = classify_source(rel)
        appears_current_only = (
            "current_" in rel.lower()
            and "history" not in rel.lower()
            and not re.search(r"\d{8}_\d{6}", rel.lower())
        ) or category in {"CURRENT_TOP20_CAPTURE", "CURRENT_RANKED_CAPTURE"}
        appears_hist = bool(has_date or has_asof or has_ts) and ("history" in rel.lower() or re.search(r"\d{8}_\d{6}", rel.lower()) is not None)

        valid = has_ticker and (has_rank or has_score) and (has_date or has_asof or has_ts) and not appears_current_only
        invalid_reason = ""
        if category in {"CURRENT_TOP20_CAPTURE", "CURRENT_RANKED_CAPTURE"}:
            valid = False
            invalid_reason = "CURRENT_CAPTURE_ONLY_NOT_HISTORICAL"
        elif category == "PRICE_HISTORY_ONLY":
            valid = False
            invalid_reason = "PRICE_ONLY_INSUFFICIENT_FOR_RANK_REBUILD"
        elif not valid:
            if not has_ticker:
                invalid_reason = "MISSING_TICKER_COLUMN"
            elif not (has_rank or has_score):
                invalid_reason = "MISSING_RANK_OR_SCORE_COLUMN"
            elif not (has_date or has_asof or has_ts):
                invalid_reason = "MISSING_DATE_ASOF_OR_SNAPSHOT_TIMESTAMP"
            elif appears_current_only:
                invalid_reason = "APPEARS_CURRENT_ONLY"

        inv_rows.append(
            {
                "source_id": f"SRC_{i:04d}",
                "source_path": rel,
                "source_exists": bool_text(exists),
                "source_category": category,
                "source_version_guess": source_version_guess(rel),
                "row_count": row_count,
                "column_count": col_count,
                "has_ticker_column": bool_text(has_ticker),
                "has_rank_column": bool_text(has_rank),
                "has_score_column": bool_text(has_score),
                "has_date_column": bool_text(has_date),
                "has_as_of_column": bool_text(has_asof),
                "has_snapshot_timestamp": bool_text(has_ts),
                "earliest_date": earliest,
                "latest_date": latest,
                "appears_current_only": bool_text(appears_current_only),
                "appears_historical_sequence": bool_text(appears_hist),
                "valid_candidate_for_rebuild": bool_text(valid),
                "invalid_reason": invalid_reason,
                "notes": "" if status == "OK" else f"csv_read_status_{status}",
            }
        )

    valid_sources = [r for r in inv_rows if clean(r.get("valid_candidate_for_rebuild")) == "TRUE"]
    current_capture_count = sum(1 for r in inv_rows if clean(r.get("source_category")) in {"CURRENT_TOP20_CAPTURE", "CURRENT_RANKED_CAPTURE"})
    hist_seq_count = sum(1 for r in valid_sources if clean(r.get("appears_historical_sequence")) == "TRUE")

    # B) Rebuild contract
    contract_rows = [
        {
            "contract_id": "CTR_001",
            "future_output_name": "historical_ranked_snapshot_sequence_later",
            "purpose": "dated ranked snapshot sequence for as_of replay",
            "created_in_v19_8": "FALSE",
            "allowed_in_v19_8": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "required_primary_key": "as_of_date,ticker",
            "required_columns": "as_of_date,ticker,rank,composite_candidate_score,source_lineage,snapshot_timestamp",
            "required_source_inputs": "true historical ranked snapshots OR validated as_of recompute pipeline",
            "no_future_data_rule": "snapshot_timestamp<=as_of_cutoff and no post-as_of score inputs",
            "current_snapshot_usage_rule": "current captures only baseline reference; never historical truth",
            "validation_requirements": "lineage, as_of monotonicity, duplicate key check",
            "notes": "",
        },
        {
            "contract_id": "CTR_002",
            "future_output_name": "historical_top20_snapshot_sequence_later",
            "purpose": "dated top20 sequence derived from ranked snapshots",
            "created_in_v19_8": "FALSE",
            "allowed_in_v19_8": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "required_primary_key": "as_of_date,ticker",
            "required_columns": "as_of_date,ticker,rank,selection_rule,source_lineage,snapshot_timestamp",
            "required_source_inputs": "historical ranked snapshot sequence",
            "no_future_data_rule": "top20 derived from same-day ranked snapshot only",
            "current_snapshot_usage_rule": "current captures only baseline reference; never historical truth",
            "validation_requirements": "exact 20 entries per as_of unless declared exceptions",
            "notes": "",
        },
        {
            "contract_id": "CTR_003",
            "future_output_name": "historical_ranked_source_availability_later",
            "purpose": "trace source coverage by as_of for ranked rebuild",
            "created_in_v19_8": "FALSE",
            "allowed_in_v19_8": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "required_primary_key": "as_of_date,source_path",
            "required_columns": "as_of_date,source_path,source_status,row_count",
            "required_source_inputs": "ranked source inventory + daily availability checks",
            "no_future_data_rule": "as_of-scoped availability only",
            "current_snapshot_usage_rule": "current capture does not satisfy historical availability",
            "validation_requirements": "source timestamp and lineage completeness",
            "notes": "",
        },
        {
            "contract_id": "CTR_004",
            "future_output_name": "historical_top20_source_availability_later",
            "purpose": "trace source coverage by as_of for top20 rebuild",
            "created_in_v19_8": "FALSE",
            "allowed_in_v19_8": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "required_primary_key": "as_of_date,source_path",
            "required_columns": "as_of_date,source_path,source_status,row_count",
            "required_source_inputs": "top20/ranked historical candidate sources",
            "no_future_data_rule": "as_of-scoped availability only",
            "current_snapshot_usage_rule": "current capture does not satisfy historical availability",
            "validation_requirements": "source timestamp and lineage completeness",
            "notes": "",
        },
        {
            "contract_id": "CTR_005",
            "future_output_name": "ranked_rebuild_validation_log_later",
            "purpose": "auditable ranked rebuild validation results",
            "created_in_v19_8": "FALSE",
            "allowed_in_v19_8": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "required_primary_key": "validation_id",
            "required_columns": "validation_name,status,evidence,blocks_release",
            "required_source_inputs": "ranked rebuild output + lineage trace",
            "no_future_data_rule": "explicit no-future-data checks required",
            "current_snapshot_usage_rule": "must fail if current-only capture used as historical as_of",
            "validation_requirements": "hard fail on fabricated historical rows",
            "notes": "",
        },
        {
            "contract_id": "CTR_006",
            "future_output_name": "top20_rebuild_validation_log_later",
            "purpose": "auditable top20 rebuild validation results",
            "created_in_v19_8": "FALSE",
            "allowed_in_v19_8": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "required_primary_key": "validation_id",
            "required_columns": "validation_name,status,evidence,blocks_release",
            "required_source_inputs": "top20 rebuild output + lineage trace",
            "no_future_data_rule": "explicit no-future-data checks required",
            "current_snapshot_usage_rule": "must fail if current-only capture used as historical as_of",
            "validation_requirements": "hard fail on fabricated historical rows",
            "notes": "",
        },
    ]

    # C) Reconstruction methods
    has_archive_method = hist_seq_count > 0
    method_rows = [
        {
            "method_id": "METHOD_A_USE_EXISTING_HISTORICAL_RANKED_ARCHIVES",
            "method_name": "Use Existing Historical Ranked Archives",
            "description": "Prefer real dated/as_of ranked archives if lineage is valid",
            "required_inputs": "historical ranked archive files with ticker/rank/score/date",
            "advantages": "closest to true historical state; minimal recompute risk",
            "risks": "archive quality and lineage may be inconsistent",
            "future_leakage_risk": "LOW_TO_MEDIUM",
            "allowed_for_v19_8": "TRUE",
            "allowed_for_future_execution": bool_text(has_archive_method),
            "requires_manual_review": "TRUE",
            "recommended_priority": "P0",
            "blocker": "" if has_archive_method else "TRUE_HISTORICAL_RANKED_SEQUENCE_MISSING",
            "notes": "design assessment only in V19.8",
        },
        {
            "method_id": "METHOD_B_RECOMPUTE_RANKED_FROM_POINT_IN_TIME_FEATURE_STORE",
            "method_name": "Recompute Ranked From Point-In-Time Feature Store",
            "description": "Recompute historical ranked sequence from point-in-time feature snapshots",
            "required_inputs": "point-in-time feature store + ranking formula lineage",
            "advantages": "consistent reproducible framework",
            "risks": "requires validated feature store and full lineage",
            "future_leakage_risk": "MEDIUM",
            "allowed_for_v19_8": "TRUE",
            "allowed_for_future_execution": "TRUE",
            "requires_manual_review": "TRUE",
            "recommended_priority": "P1",
            "blocker": "POINT_IN_TIME_FEATURE_STORE_NOT_EXECUTABLE_YET",
            "notes": "future execution only",
        },
        {
            "method_id": "METHOD_C_REPLAY_V18_RANKING_PIPELINE_AS_OF_DATE",
            "method_name": "Replay V18 Ranking Pipeline As-Of Date",
            "description": "Replay V18 ranking with strict as_of source gates",
            "required_inputs": "as_of source snapshots + frozen ranking config",
            "advantages": "close to historical operational behavior",
            "risks": "pipeline replay correctness must be validated",
            "future_leakage_risk": "MEDIUM",
            "allowed_for_v19_8": "TRUE",
            "allowed_for_future_execution": "TRUE",
            "requires_manual_review": "TRUE",
            "recommended_priority": "P1",
            "blocker": "V18_PIPELINE_REPLAY_NOT_VALIDATED_YET",
            "notes": "future execution only",
        },
        {
            "method_id": "METHOD_D_USE_CURRENT_CAPTURE_AS_CURRENT_BASELINE_ONLY",
            "method_name": "Use Current Capture As Baseline Only",
            "description": "Use current Top20/ranked capture only as today baseline reference",
            "required_inputs": "V19_6 current capture archives",
            "advantages": "available now for baseline checks",
            "risks": "cannot represent historical as_of sequence",
            "future_leakage_risk": "HIGH_IF_MISUSED",
            "allowed_for_v19_8": "TRUE",
            "allowed_for_future_execution": "FALSE",
            "requires_manual_review": "TRUE",
            "recommended_priority": "P0",
            "blocker": "CURRENT_CAPTURE_ONLY_NOT_HISTORICAL",
            "notes": "explicitly not allowed for historical rebuild execution",
        },
        {
            "method_id": "METHOD_E_PRICE_ONLY_RECONSTRUCTION_BLOCKED",
            "method_name": "Price-Only Reconstruction Blocked",
            "description": "Block any attempt to infer ranked/top20 from price history alone",
            "required_inputs": "price history only",
            "advantages": "prevents fabricated history",
            "risks": "none; this is a hard safety block",
            "future_leakage_risk": "HIGH",
            "allowed_for_v19_8": "TRUE",
            "allowed_for_future_execution": "FALSE",
            "requires_manual_review": "FALSE",
            "recommended_priority": "P0",
            "blocker": "PRICE_ONLY_RECONSTRUCTION_BLOCKED",
            "notes": "hard block by design",
        },
        {
            "method_id": "METHOD_F_MANUAL_IMPORTED_HISTORICAL_SNAPSHOTS_LATER",
            "method_name": "Manual Imported Historical Snapshots Later",
            "description": "Allow manual historical imports only with source-date lineage proofs",
            "required_inputs": "externally audited historical snapshot files",
            "advantages": "possible fallback if native archives missing",
            "risks": "manual provenance and quality risks",
            "future_leakage_risk": "MEDIUM",
            "allowed_for_v19_8": "TRUE",
            "allowed_for_future_execution": "TRUE",
            "requires_manual_review": "TRUE",
            "recommended_priority": "P2",
            "blocker": "MANUAL_IMPORT_REQUIRES_SOURCE_DATE_LINEAGE",
            "notes": "future execution only",
        },
    ]

    # D) Guardrails
    guardrail_specs = [
        ("GRD_001", "CURRENT_CAPTURE_NOT_HISTORICAL", "top20/ranked current captures", "Current captures cannot be used as historical as_of truth", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_002", "AS_OF_DATE_REQUIRED", "historical ranked/top20 rows", "Every row must contain as_of_date", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_003", "SNAPSHOT_TIMESTAMP_REQUIRED", "historical source rows", "Snapshot timestamp or equivalent source timestamp is required", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_004", "RANK_SCORE_DATE_ALIGNMENT_REQUIRED", "rank and score fields", "Rank/score must align with same as_of snapshot", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_005", "PRICE_ONLY_RANKING_BLOCKED", "price-only sources", "Price-only files are insufficient for ranked/top20 reconstruction", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_006", "FUTURE_SCORE_LEAKAGE_BLOCK", "recomputed ranking paths", "No score inputs with timestamp after as_of cutoff", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_007", "RANKED_SOURCE_LINEAGE_REQUIRED", "ranked reconstruction outputs", "Lineage columns required for each reconstructed row", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_008", "TOP20_DERIVED_ONLY_FROM_RANKED_SNAPSHOT", "top20 reconstruction", "Top20 must be derived from same-day ranked snapshot only", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_009", "V18_CURRENT_ALIAS_NOT_HISTORICAL", "V18 current aliases", "Current alias files are baseline only, not historical sequence", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_010", "MANUAL_IMPORT_REQUIRES_SOURCE_DATE", "manual imported snapshots", "Manual imports need explicit source date and provenance", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_011", "REBUILD_VALIDATION_REQUIRED", "rebuild execution", "Must pass dedicated rebuild validation log checks", "TRUE", "TRUE", "TRUE", "HIGH"),
        ("GRD_012", "NO_FORWARD_RETURNS_IN_REBUILD", "rebuild patch", "Forward returns are forbidden during rebuild patch", "FALSE", "FALSE", "TRUE", "MEDIUM"),
        ("GRD_013", "NO_FACTOR_EVIDENCE_IN_REBUILD", "rebuild patch", "Factor evidence is forbidden during rebuild patch", "FALSE", "FALSE", "TRUE", "MEDIUM"),
        ("GRD_014", "NO_DYNAMIC_WEIGHTING_IN_REBUILD", "rebuild patch", "Dynamic weighting is forbidden during rebuild patch", "FALSE", "FALSE", "TRUE", "MEDIUM"),
        ("GRD_015", "NO_SIMULATED_BUY_SELL_IN_REBUILD", "rebuild patch", "Simulated buy/sell is forbidden during rebuild patch", "FALSE", "FALSE", "TRUE", "MEDIUM"),
    ]
    guard_rows = []
    for gid, name, applies, desc, br, brep, bfe, sev in guardrail_specs:
        guard_rows.append(
            {
                "guardrail_id": gid,
                "rule_name": name,
                "applies_to": applies,
                "rule_description": desc,
                "blocks_rebuild": br,
                "blocks_replay": brep,
                "blocks_factor_evidence": bfe,
                "severity": sev,
                "validation_hint": f"assert_{name.lower()}",
                "notes": "",
            }
        )

    # E) Feasibility matrix
    hist_ranked_ready = len(valid_sources) > 0 and hist_seq_count > 0
    hist_top20_ready = hist_ranked_ready
    current_ref_ready = current_capture_count >= 2
    price_only_allowed = False
    feas_rows = [
        {
            "target": "HISTORICAL_RANKED_SEQUENCE",
            "feasibility_status": "NOT_READY" if not hist_ranked_ready else "PARTIAL_READY",
            "source_candidates_found": len(valid_sources),
            "usable_source_count": hist_seq_count,
            "required_missing_inputs": "true dated ranked snapshots with lineage" if not hist_ranked_ready else "",
            "can_execute_now": bool_text(hist_ranked_ready),
            "earliest_allowed_patch": "V19.9+",
            "recommended_path": "METHOD_A_USE_EXISTING_HISTORICAL_RANKED_ARCHIVES" if hist_ranked_ready else "METHOD_B_RECOMPUTE_RANKED_FROM_POINT_IN_TIME_FEATURE_STORE",
            "blocking_issue": "" if hist_ranked_ready else "TRUE_HISTORICAL_RANKED_SEQUENCE_MISSING",
            "notes": "",
        },
        {
            "target": "HISTORICAL_TOP20_SEQUENCE",
            "feasibility_status": "NOT_READY" if not hist_top20_ready else "PARTIAL_READY",
            "source_candidates_found": len(valid_sources),
            "usable_source_count": hist_seq_count,
            "required_missing_inputs": "historical ranked sequence as upstream source" if not hist_top20_ready else "",
            "can_execute_now": bool_text(hist_top20_ready),
            "earliest_allowed_patch": "V19.9+",
            "recommended_path": "derive from historical ranked snapshots",
            "blocking_issue": "" if hist_top20_ready else "TRUE_HISTORICAL_TOP20_SEQUENCE_MISSING",
            "notes": "",
        },
        {
            "target": "CURRENT_CAPTURE_BASELINE_REFERENCE",
            "feasibility_status": "READY_FOR_REFERENCE_ONLY" if current_ref_ready else "NOT_READY",
            "source_candidates_found": current_capture_count,
            "usable_source_count": current_capture_count,
            "required_missing_inputs": "",
            "can_execute_now": bool_text(current_ref_ready),
            "earliest_allowed_patch": "V19.8",
            "recommended_path": "METHOD_D_USE_CURRENT_CAPTURE_AS_CURRENT_BASELINE_ONLY",
            "blocking_issue": "CURRENT_CAPTURE_ONLY_NOT_HISTORICAL",
            "notes": "reference only",
        },
        {
            "target": "PRICE_ONLY_RECONSTRUCTION",
            "feasibility_status": "BLOCKED",
            "source_candidates_found": sum(1 for r in inv_rows if clean(r.get("source_category")) == "PRICE_HISTORY_ONLY"),
            "usable_source_count": 0,
            "required_missing_inputs": "ranked/top20 dated snapshots",
            "can_execute_now": "FALSE",
            "earliest_allowed_patch": "NEVER_WITH_PRICE_ONLY",
            "recommended_path": "METHOD_E_PRICE_ONLY_RECONSTRUCTION_BLOCKED",
            "blocking_issue": "PRICE_ONLY_RECONSTRUCTION_BLOCKED",
            "notes": "",
        },
        {
            "target": "POINT_IN_TIME_RECOMPUTE_LATER",
            "feasibility_status": "DEFERRED",
            "source_candidates_found": len(valid_sources),
            "usable_source_count": 0,
            "required_missing_inputs": "executable point-in-time feature store + validated ranking replay",
            "can_execute_now": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "recommended_path": "METHOD_B_RECOMPUTE_RANKED_FROM_POINT_IN_TIME_FEATURE_STORE",
            "blocking_issue": "POINT_IN_TIME_FEATURE_STORE_NOT_EXECUTABLE_YET",
            "notes": "",
        },
        {
            "target": "V18_PIPELINE_REPLAY_LATER",
            "feasibility_status": "DEFERRED",
            "source_candidates_found": len(valid_sources),
            "usable_source_count": 0,
            "required_missing_inputs": "validated as_of replay pipeline and source lineage",
            "can_execute_now": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "recommended_path": "METHOD_C_REPLAY_V18_RANKING_PIPELINE_AS_OF_DATE",
            "blocking_issue": "V18_PIPELINE_REPLAY_NOT_VALIDATED_YET",
            "notes": "",
        },
        {
            "target": "MANUAL_IMPORT_LATER",
            "feasibility_status": "DEFERRED",
            "source_candidates_found": len(valid_sources),
            "usable_source_count": 0,
            "required_missing_inputs": "manual imported snapshots with provenance",
            "can_execute_now": "FALSE",
            "earliest_allowed_patch": "V19.9+",
            "recommended_path": "METHOD_F_MANUAL_IMPORTED_HISTORICAL_SNAPSHOTS_LATER",
            "blocking_issue": "MANUAL_IMPORT_REQUIRES_SOURCE_DATE_LINEAGE",
            "notes": "",
        },
    ]

    # F) Blockers
    blocker_rows = [
        {
            "blocker_id": "BLK_001",
            "blocker_type": "TRUE_HISTORICAL_RANKED_SEQUENCE_MISSING",
            "affected_target": "HISTORICAL_RANKED_SEQUENCE",
            "severity": "HIGH",
            "blocks_historical_ranked_rebuild": "TRUE",
            "blocks_historical_top20_rebuild": "TRUE",
            "blocks_real_replay": "TRUE",
            "recommended_fix": "create dated ranked snapshot sequence with lineage",
            "earliest_patch_to_fix": "V19.9+",
            "notes": "",
        },
        {
            "blocker_id": "BLK_002",
            "blocker_type": "TRUE_HISTORICAL_TOP20_SEQUENCE_MISSING",
            "affected_target": "HISTORICAL_TOP20_SEQUENCE",
            "severity": "HIGH",
            "blocks_historical_ranked_rebuild": "FALSE",
            "blocks_historical_top20_rebuild": "TRUE",
            "blocks_real_replay": "TRUE",
            "recommended_fix": "derive top20 from validated historical ranked sequence",
            "earliest_patch_to_fix": "V19.9+",
            "notes": "",
        },
        {
            "blocker_id": "BLK_003",
            "blocker_type": "CURRENT_CAPTURE_ONLY_NOT_HISTORICAL",
            "affected_target": "CURRENT_CAPTURE_BASELINE_REFERENCE",
            "severity": "HIGH",
            "blocks_historical_ranked_rebuild": "TRUE",
            "blocks_historical_top20_rebuild": "TRUE",
            "blocks_real_replay": "TRUE",
            "recommended_fix": "keep current captures reference-only",
            "earliest_patch_to_fix": "N/A",
            "notes": "",
        },
        {
            "blocker_id": "BLK_004",
            "blocker_type": "PRICE_ONLY_RECONSTRUCTION_BLOCKED",
            "affected_target": "PRICE_ONLY_RECONSTRUCTION",
            "severity": "HIGH",
            "blocks_historical_ranked_rebuild": "TRUE",
            "blocks_historical_top20_rebuild": "TRUE",
            "blocks_real_replay": "TRUE",
            "recommended_fix": "require ranked/top20 dated snapshots or validated recompute pipeline",
            "earliest_patch_to_fix": "N/A",
            "notes": "",
        },
        {
            "blocker_id": "BLK_005",
            "blocker_type": "AS_OF_SOURCE_LINEAGE_MISSING",
            "affected_target": "HISTORICAL_RANKED_SEQUENCE",
            "severity": "HIGH",
            "blocks_historical_ranked_rebuild": "TRUE",
            "blocks_historical_top20_rebuild": "TRUE",
            "blocks_real_replay": "TRUE",
            "recommended_fix": "add source lineage and snapshot timestamps",
            "earliest_patch_to_fix": "V19.9+",
            "notes": "",
        },
        {
            "blocker_id": "BLK_006",
            "blocker_type": "POINT_IN_TIME_FEATURE_STORE_NOT_EXECUTABLE_YET",
            "affected_target": "POINT_IN_TIME_RECOMPUTE_LATER",
            "severity": "MEDIUM",
            "blocks_historical_ranked_rebuild": "FALSE",
            "blocks_historical_top20_rebuild": "FALSE",
            "blocks_real_replay": "TRUE",
            "recommended_fix": "complete point-in-time recompute execution layer",
            "earliest_patch_to_fix": "V19.9+",
            "notes": "",
        },
        {
            "blocker_id": "BLK_007",
            "blocker_type": "V18_PIPELINE_REPLAY_NOT_VALIDATED_YET",
            "affected_target": "V18_PIPELINE_REPLAY_LATER",
            "severity": "MEDIUM",
            "blocks_historical_ranked_rebuild": "FALSE",
            "blocks_historical_top20_rebuild": "FALSE",
            "blocks_real_replay": "TRUE",
            "recommended_fix": "validate as_of pipeline replay with no-future-data gates",
            "earliest_patch_to_fix": "V19.9+",
            "notes": "",
        },
    ]

    # G) Readiness summary
    next_step = (
        "V19.9_HISTORICAL_TOP20_RANKED_SNAPSHOT_REBUILD_DRY_RUN"
        if hist_ranked_ready and hist_top20_ready
        else "V19.9_POINT_IN_TIME_RANKED_RECOMPUTE_DESIGN"
    )
    summary = {
        "source_inventory_rows": len(inv_rows),
        "valid_candidate_source_count": len(valid_sources),
        "current_capture_source_count": current_capture_count,
        "historical_sequence_candidate_count": hist_seq_count,
        "rebuild_contract_rows": len(contract_rows),
        "reconstruction_method_rows": len(method_rows),
        "guardrail_count": len(guard_rows),
        "feasibility_rows": len(feas_rows),
        "blocker_rows": len(blocker_rows),
        "historical_ranked_rebuild_ready": bool_text(hist_ranked_ready),
        "historical_top20_rebuild_ready": bool_text(hist_top20_ready),
        "current_capture_reference_ready": bool_text(current_ref_ready),
        "price_only_reconstruction_allowed": bool_text(price_only_allowed),
        "design_only": "TRUE",
        "historical_snapshots_created": "FALSE",
        "replay_executed": "FALSE",
        "forward_returns_created": "FALSE",
        "factor_evidence_created": "FALSE",
        "dynamic_weights_created": "FALSE",
        "simulated_buy_sell_created": "FALSE",
        "official_recommendations_created": "FALSE",
        "trading_enabled": "FALSE",
        "next_recommended_step": next_step,
    }

    # Write CSV outputs
    write_csv(root / OUT_INVENTORY, inv_rows, [
        "source_id", "source_path", "source_exists", "source_category", "source_version_guess",
        "row_count", "column_count", "has_ticker_column", "has_rank_column", "has_score_column",
        "has_date_column", "has_as_of_column", "has_snapshot_timestamp", "earliest_date", "latest_date",
        "appears_current_only", "appears_historical_sequence", "valid_candidate_for_rebuild",
        "invalid_reason", "notes",
    ])
    write_csv(root / OUT_CONTRACT, contract_rows, [
        "contract_id", "future_output_name", "purpose", "created_in_v19_8", "allowed_in_v19_8",
        "earliest_allowed_patch", "required_primary_key", "required_columns", "required_source_inputs",
        "no_future_data_rule", "current_snapshot_usage_rule", "validation_requirements", "notes",
    ])
    write_csv(root / OUT_METHODS, method_rows, [
        "method_id", "method_name", "description", "required_inputs", "advantages", "risks",
        "future_leakage_risk", "allowed_for_v19_8", "allowed_for_future_execution",
        "requires_manual_review", "recommended_priority", "blocker", "notes",
    ])
    write_csv(root / OUT_GUARDRAILS, guard_rows, [
        "guardrail_id", "rule_name", "applies_to", "rule_description", "blocks_rebuild",
        "blocks_replay", "blocks_factor_evidence", "severity", "validation_hint", "notes",
    ])
    write_csv(root / OUT_FEAS, feas_rows, [
        "target", "feasibility_status", "source_candidates_found", "usable_source_count",
        "required_missing_inputs", "can_execute_now", "earliest_allowed_patch",
        "recommended_path", "blocking_issue", "notes",
    ])
    write_csv(root / OUT_BLOCKERS, blocker_rows, [
        "blocker_id", "blocker_type", "affected_target", "severity",
        "blocks_historical_ranked_rebuild", "blocks_historical_top20_rebuild",
        "blocks_real_replay", "recommended_fix", "earliest_patch_to_fix", "notes",
    ])
    write_csv(root / OUT_SUMMARY, metric_rows(summary), ["metric", "value"])

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_hash_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_hash_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    action_hash_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]

    # Hard safety assertions
    current_capture_marked_valid = any(
        clean(r.get("source_category")) in {"CURRENT_TOP20_CAPTURE", "CURRENT_RANKED_CAPTURE"}
        and clean(r.get("valid_candidate_for_rebuild")) == "TRUE"
        for r in inv_rows
    )
    price_only_allowed_in_methods = any(
        clean(r.get("method_id")) == "METHOD_E_PRICE_ONLY_RECONSTRUCTION_BLOCKED"
        and clean(r.get("allowed_for_future_execution")) == "TRUE"
        for r in method_rows
    )

    if not (top_hash_ok and ranked_hash_ok and action_hash_ok):
        status = "FAIL"
    elif current_capture_marked_valid or price_only_allowed_in_methods:
        status = "FAIL"
    elif not hist_ranked_ready or not hist_top20_ready:
        status = "WARN"
    else:
        status = "PASS"

    report = "\n".join(
        [
            "# V19.8 历史Top20/Ranked快照重建设计报告",
            "",
            "## 1) V19.8目的",
            "- 设计安全的历史Top20/Ranked重建契约与可行性评估，不执行重建。",
            "",
            "## 2) V19.7已证明内容",
            "- V19.7 已完成价格/Universe as_of dry-run诊断，但Top20/Ranked历史层缺失，真实重放仍阻塞。",
            "",
            "## 3) 为什么需要历史Top20/Ranked序列",
            "- 没有历史排名快照序列，就无法构建可信的历史as_of重放输入。",
            "",
            "## 4) Source inventory摘要",
            f"- inventory行数: `{len(inv_rows)}`，有效候选源数: `{len(valid_sources)}`，历史序列候选数: `{hist_seq_count}`。",
            "",
            "## 5) 重建契约摘要",
            "- 定义了未来历史ranked/top20序列、source availability、validation log 的合同结构，V19.8不创建这些未来输出。",
            "",
            "## 6) 重建方法",
            "- 支持设计评估：历史档案法、点时特征重算法、V18 as_of重放法、当前捕获基准法、手工导入法。",
            "- 明确阻断：价格单源重建（METHOD_E）永不允许执行。",
            "",
            "## 7) No-future-data护栏",
            "- 明确要求 as_of_date、snapshot_timestamp、source_lineage，对 current capture 作为历史真值的行为进行硬阻断。",
            "",
            "## 8) 可行性矩阵摘要",
            f"- historical_ranked_rebuild_ready=`{bool_text(hist_ranked_ready)}`，historical_top20_rebuild_ready=`{bool_text(hist_top20_ready)}`。",
            f"- current_capture_reference_ready=`{bool_text(current_ref_ready)}`（仅基准引用）。",
            "",
            "## 9) 阻塞项",
            "- 关键阻塞：真实历史ranked/top20序列缺失、as_of lineage不足、pipeline replay未验证。",
            "",
            "## 10) 当前是否可执行历史重建",
            f"- 可执行状态: ranked=`{bool_text(hist_ranked_ready)}`, top20=`{bool_text(hist_top20_ready)}`。",
            "",
            "## 11) 推荐下一步",
            f"- `{next_step}`",
            "",
            "## 12) 安全声明",
            "- 未创建历史快照。",
            "- 未执行重放。",
            "- 未创建 replay feature matrix。",
            "- 未计算 forward returns。",
            "- 未创建 factor evidence。",
            "- 未创建 dynamic weight。",
            "- 未创建 simulated buy/sell。",
            "- 未创建官方推荐。",
            "- 未启用交易执行。",
            "- 未创建绩效结论。",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    # READ_FIRST
    replay_ready = metric_value(r2sum, "real_replay_ready", "FALSE")
    replay_matrix_ready_count = metric_value(r2sum, "replay_feature_matrix_ready_count", "0")
    rf_lines = [
        f"STATUS: {status}",
        "PATCH_VERSION: V19.8",
        "PATCH_NAME: HISTORICAL_TOP20_RANKED_SNAPSHOT_REBUILD_DESIGN",
        "REPORTING_ONLY: TRUE",
        "DESIGN_ONLY: TRUE",
        "HISTORICAL_SNAPSHOTS_CREATED: FALSE",
        "REPLAY_EXECUTED: FALSE",
        "REPLAY_RESULTS_CREATED: FALSE",
        "REPLAY_FEATURE_MATRIX_CREATED: FALSE",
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
        f"V19_7_READ_FIRST_FOUND: {bool_text(bool(rf7))}",
        f"V19_7_STATUS: {clean(rf7.get('STATUS')) or 'MISSING'}",
        f"V19_7_REAL_REPLAY_READY: {replay_ready}",
        f"V19_7_REPLAY_FEATURE_MATRIX_READY_COUNT: {replay_matrix_ready_count}",
        "SOURCE_INVENTORY_WRITTEN: TRUE",
        "REBUILD_CONTRACT_WRITTEN: TRUE",
        "RECONSTRUCTION_METHODS_WRITTEN: TRUE",
        "NO_FUTURE_DATA_GUARDRAILS_WRITTEN: TRUE",
        "FEASIBILITY_MATRIX_WRITTEN: TRUE",
        "BLOCKER_REPORT_WRITTEN: TRUE",
        "READINESS_SUMMARY_WRITTEN: TRUE",
        f"VALID_CANDIDATE_SOURCE_COUNT: {len(valid_sources)}",
        f"HISTORICAL_SEQUENCE_CANDIDATE_COUNT: {hist_seq_count}",
        f"HISTORICAL_RANKED_REBUILD_READY: {bool_text(hist_ranked_ready)}",
        f"HISTORICAL_TOP20_REBUILD_READY: {bool_text(hist_top20_ready)}",
        f"CURRENT_CAPTURE_REFERENCE_READY: {bool_text(current_ref_ready)}",
        f"PRICE_ONLY_RECONSTRUCTION_ALLOWED: {bool_text(price_only_allowed)}",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {bool_text(top_hash_ok)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {bool_text(ranked_hash_ok)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_UNCHANGED: {bool_text(action_hash_ok)}",
        f"NEXT_RECOMMENDED_STEP: {next_step}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"SOURCE_INVENTORY_ROWS: {len(inv_rows)}")
    print(f"VALID_CANDIDATE_SOURCE_COUNT: {len(valid_sources)}")
    print(f"HISTORICAL_SEQUENCE_CANDIDATE_COUNT: {hist_seq_count}")
    print(f"HISTORICAL_RANKED_REBUILD_READY: {bool_text(hist_ranked_ready)}")
    print(f"HISTORICAL_TOP20_REBUILD_READY: {bool_text(hist_top20_ready)}")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top_hash_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_hash_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(action_hash_ok)}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.8 historical top20/ranked snapshot rebuild design")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
