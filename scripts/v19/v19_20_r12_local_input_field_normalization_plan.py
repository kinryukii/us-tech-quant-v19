from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R12_LOCAL_INPUT_FIELD_NORMALIZATION_PLAN"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R12_LOCAL_INPUT_FIELD_NORMALIZATION_PLAN"
NEXT_INTERNAL_STEP = "V19.20-R13_NORMALIZED_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R1_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R2_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R3_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R4_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R5_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R6_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R7_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R8_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R9_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R10_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R11_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_R11_LOCAL_INPUT_BACKLOG_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R11_LOCAL_SIGNAL_SOURCE_CANDIDATES.csv",
    "outputs/v19/consolidation/V19_20_R11_LOCAL_PRICE_OUTCOME_SOURCE_CANDIDATES.csv",
    "outputs/v19/consolidation/V19_20_R11_LOCAL_BENCHMARK_SOURCE_CANDIDATES.csv",
    "outputs/v19/consolidation/V19_20_R11_LOCAL_MARKET_REGIME_SOURCE_CANDIDATES.csv",
    "outputs/v19/consolidation/V19_20_R11_REQUIRED_FIELD_GAP_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R11_RUN_ID_HASH_BINDING_GAP_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R11_VERSION_BINDING_GAP_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R11_LOCAL_INPUT_PRIORITY_MATRIX.csv",
    "outputs/v19/consolidation/V19_20_R11_MINIMUM_R12_UNBLOCK_CRITERIA.csv",
    "outputs/v19/consolidation/V19_20_R9_SIGNAL_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_OUTCOME_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_BENCHMARK_TABLE_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_MARKET_REGIME_SCAFFOLD_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_R9_SAMPLE_METADATA_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_PIT_RUN_HASH_BINDING_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_VERSION_BINDING_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_STALE_DATA_CHECK_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R9_LEAKAGE_CHECK_SCAFFOLD.csv",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R12_FIELD_NORMALIZATION_PLAN.csv",
    "inventory": f"{CONSOLIDATION_DIR}/V19_20_R12_LOCAL_FIELD_INVENTORY.csv",
    "signal": f"{CONSOLIDATION_DIR}/V19_20_R12_SIGNAL_FIELD_MAPPING_PLAN.csv",
    "outcome": f"{CONSOLIDATION_DIR}/V19_20_R12_OUTCOME_FIELD_MAPPING_PLAN.csv",
    "benchmark": f"{CONSOLIDATION_DIR}/V19_20_R12_BENCHMARK_FIELD_MAPPING_PLAN.csv",
    "regime": f"{CONSOLIDATION_DIR}/V19_20_R12_MARKET_REGIME_FIELD_MAPPING_PLAN.csv",
    "sample": f"{CONSOLIDATION_DIR}/V19_20_R12_SAMPLE_METADATA_FIELD_MAPPING_PLAN.csv",
    "pit_hash": f"{CONSOLIDATION_DIR}/V19_20_R12_PIT_RUN_HASH_FIELD_MAPPING_PLAN.csv",
    "version": f"{CONSOLIDATION_DIR}/V19_20_R12_VERSION_BINDING_FIELD_MAPPING_PLAN.csv",
    "stale": f"{CONSOLIDATION_DIR}/V19_20_R12_STALE_DATA_FIELD_MAPPING_PLAN.csv",
    "leakage": f"{CONSOLIDATION_DIR}/V19_20_R12_LEAKAGE_CHECK_FIELD_MAPPING_PLAN.csv",
    "derivation": f"{CONSOLIDATION_DIR}/V19_20_R12_FIELD_DERIVATION_POLICY.csv",
    "blockers": f"{CONSOLIDATION_DIR}/V19_20_R12_NORMALIZATION_BLOCKERS.csv",
    "r13": f"{CONSOLIDATION_DIR}/V19_20_R12_MINIMUM_R13_UNBLOCK_CRITERIA.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R12_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R12_LOCAL_INPUT_FIELD_NORMALIZATION_PLAN_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_LOCAL_INPUT_FIELD_NORMALIZATION_PLAN.md",
    "read_first": f"{OPS_DIR}/V19_20_R12_READ_FIRST.txt",
}

SIGNAL_FIELDS = [
    "signal_row_id", "entity_type", "entity_id", "entity_name", "factor_family", "strategy_family",
    "ticker", "as_of_date", "signal_date", "run_id", "source_artifact_id", "source_artifact_path",
    "source_artifact_hash", "input_hash", "signal_value", "signal_bucket", "score_value", "score_bucket",
    "rank_value", "rank_bucket", "factor_registry_version", "strategy_registry_version", "formula_version",
    "weight_version", "source_policy_version", "eligibility_rule_version", "current_snapshot_used",
    "historical_truth_certification_status", "point_in_time_certification_status", "stale_data_flag",
    "leakage_check_status", "valid_for_exploratory", "valid_for_official_backtest", "valid_for_factor_evidence",
    "valid_for_dynamic_adjustment", "blocker_reason",
]
OUTCOME_FIELDS = [
    "outcome_row_id", "ticker", "signal_as_of_date", "signal_run_id", "signal_artifact_id",
    "signal_artifact_hash", "outcome_calc_run_id", "outcome_calc_date", "forward_horizon",
    "forward_start_date", "forward_end_date", "entry_reference_price", "exit_reference_price",
    "forward_return", "max_drawdown_in_window", "max_runup_in_window", "benchmark_id",
    "benchmark_forward_return", "relative_forward_return", "price_source_artifact_id", "price_source_hash",
    "benchmark_source_artifact_id", "benchmark_source_hash", "as_of_validated", "pit_validated",
    "current_snapshot_used", "leakage_check_status", "data_quality_bucket", "sample_quality_bucket",
    "exploratory_allowed", "official_backtest_allowed", "factor_evidence_allowed", "dynamic_adjustment_allowed",
    "blocker_reason",
]
BENCHMARK_FIELDS = [
    "benchmark_row_id", "benchmark_id", "benchmark_ticker", "as_of_date", "price_date", "close_price",
    "adjusted_close_price", "return_1d", "return_5d", "return_10d", "return_20d", "source_artifact_id",
    "source_artifact_hash", "run_id", "current_snapshot_used", "pit_validated", "stale_data_flag",
    "valid_for_exploratory", "valid_for_official_backtest", "valid_for_dynamic_adjustment", "blocker_reason",
]
REGIME_FIELDS = [
    "regime_row_id", "regime_id", "as_of_date", "event_date", "regime_value", "regime_bucket",
    "event_window_flag", "source_artifact_id", "source_artifact_hash", "run_id", "current_snapshot_used",
    "pit_validated", "valid_for_exploratory", "valid_for_official_backtest", "valid_for_dynamic_adjustment",
    "blocker_reason",
]
SAMPLE_FIELDS = [
    "sample_id", "entity_id", "entity_type", "horizon", "sample_count", "unique_ticker_count",
    "distinct_as_of_date_count", "benchmark_coverage_ratio", "outcome_coverage_ratio",
    "market_regime_coverage_ratio", "missing_data_rate", "stale_data_rate", "current_snapshot_leakage_count",
    "single_ticker_concentration", "single_period_concentration", "sample_quality_bucket",
    "overfitting_warning_flag", "valid_for_exploratory", "valid_for_official_backtest",
    "valid_for_shadow_review", "blocker_reason",
]
PIT_HASH_FIELDS = [
    "as_of_date", "signal_date", "run_id", "source_artifact_path", "source_artifact_hash",
    "input_hash", "output_hash", "price_source_hash", "benchmark_source_hash", "no_current_snapshot_leakage",
    "no_post_as_of_usage", "historical_truth_certification_status", "point_in_time_certification_status",
]
VERSION_FIELDS = [
    "factor_registry_version", "strategy_registry_version", "formula_version", "weight_version",
    "source_policy_version", "eligibility_rule_version", "risk_policy_version", "market_regime_version",
    "data_trustworthiness_policy_version",
]
STALE_CHECKS = [
    ("LATEST_PRICE_DATE_ALIGNMENT", "price_date"),
    ("BENCHMARK_PRICE_DATE_ALIGNMENT", "benchmark_price_date"),
    ("STALE_TICKER_DETECTION", "ticker;price_date"),
    ("MISSING_TICKER_HANDLING", "ticker"),
    ("DELISTED_TICKER_HANDLING", "ticker;delisted_flag"),
    ("MIXED_DATE_RANKING_DETECTION", "as_of_date;rank_value"),
    ("MISSING_FORWARD_WINDOW_HANDLING", "forward_start_date;forward_end_date"),
    ("MISSING_BENCHMARK_WINDOW_HANDLING", "benchmark_id;price_date"),
    ("STALE_SOURCE_ARTIFACT_HANDLING", "source_artifact_hash;as_of_date"),
]
LEAKAGE_CHECKS = [
    ("CURRENT_ALIAS_USED_AS_SOURCE", "source_artifact_path;current_snapshot_used"),
    ("CURRENT_SNAPSHOT_FIELD_USED_FOR_HISTORICAL_SIGNAL", "current_snapshot_used;as_of_date"),
    ("SIGNAL_DATE_AFTER_OUTCOME_START", "signal_date;forward_start_date"),
    ("SIGNAL_DATE_AFTER_BENCHMARK_START", "signal_date;benchmark_start_date"),
    ("POST_AS_OF_PRICE_USED_IN_SIGNAL", "as_of_date;price_date"),
    ("POST_AS_OF_BENCHMARK_USED_IN_SIGNAL", "as_of_date;benchmark_price_date"),
    ("POST_AS_OF_EVENT_REGIME_USED_IN_SIGNAL", "as_of_date;event_date"),
    ("FORMULA_WEIGHT_VERSION_AFTER_AS_OF", "as_of_date;formula_version;weight_version"),
    ("SOURCE_MODIFIED_AFTER_AS_OF_WITHOUT_CERTIFICATION", "as_of_date;source_artifact_hash"),
    ("MANUAL_OVERRIDE_AFTER_AS_OF", "as_of_date;manual_override_date"),
]


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv_rows(path: Path, limit: int | None = None) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        return [], []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            reader = csv.DictReader(f)
            rows = [dict(row) for row in reader]
            return (rows if limit is None else rows[:limit]), list(reader.fieldnames or [])
    except Exception:
        return [], []


def bool_s(value: bool) -> str:
    return "TRUE" if value else "FALSE"


def normalize_col(name: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "_" for ch in name).strip("_")


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        csv_rows, _ = read_csv_rows(path) if item.lower().endswith(".csv") else ([], [])
        rows.append({"input_path": item, "input_status": "OK" if path.exists() else "MISSING", "row_count_if_csv": len(csv_rows) if path.exists() and item.lower().endswith(".csv") else 0, "missing_is_blocking": "FALSE"})
    return rows


def r11_selected_r12(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R11_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def candidate_rows(root: Path, filename: str, source_category: str) -> list[dict[str, object]]:
    rows, _ = read_csv_rows(root / filename)
    out = []
    for row in rows:
        path = row.get("candidate_path_or_family", "") or row.get("benchmark_id", "") or row.get("regime_id", "")
        if not path:
            continue
        if str(path).endswith("_LOCAL_SOURCE_MISSING_OR_UNCONFIRMED") or str(path).startswith("NO_LOCAL_"):
            file_found = "FALSE"
        else:
            file_found = row.get("file_found", "TRUE")
        out.append({"candidate_path_or_family": path, "source_category": source_category, "file_found": file_found, "columns_if_csv": row.get("columns_if_csv", ""), "row_count_if_csv": row.get("row_count_if_csv", "")})
    return out


def all_candidates(root: Path) -> list[dict[str, object]]:
    groups = [
        ("outputs/v19/consolidation/V19_20_R11_LOCAL_SIGNAL_SOURCE_CANDIDATES.csv", "SIGNAL"),
        ("outputs/v19/consolidation/V19_20_R11_LOCAL_PRICE_OUTCOME_SOURCE_CANDIDATES.csv", "OUTCOME"),
        ("outputs/v19/consolidation/V19_20_R11_LOCAL_BENCHMARK_SOURCE_CANDIDATES.csv", "BENCHMARK"),
        ("outputs/v19/consolidation/V19_20_R11_LOCAL_MARKET_REGIME_SOURCE_CANDIDATES.csv", "MARKET_REGIME"),
    ]
    candidates: list[dict[str, object]] = []
    seen: set[tuple[str, str]] = set()
    for filename, category in groups:
        for row in candidate_rows(root, filename, category):
            key = (str(row["candidate_path_or_family"]), category)
            if key not in seen:
                seen.add(key)
                candidates.append(row)
    return candidates


def field_inventory(root: Path, candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    for c in candidates:
        path_text = str(c["candidate_path_or_family"])
        path = root / path_text
        file_found = path.exists() if path_text and not path_text.endswith("_MISSING_OR_UNCONFIRMED") else False
        cols = [col for col in str(c.get("columns_if_csv", "")).split(";") if col]
        row_count = c.get("row_count_if_csv", "")
        status = "MISSING"
        reason = "candidate source missing or family placeholder"
        if file_found:
            status = "READABLE"
            reason = "field inventory came from R11 candidate columns"
            if not cols and path.suffix.lower() == ".csv":
                _, cols = read_csv_rows(path, limit=3)
                row_count = ""
            if path.suffix.lower() != ".csv" and not cols:
                status = "READABLE_NON_CSV"
                reason = "non-CSV source; field inventory requires later parser-specific review"
        normalized = [normalize_col(col) for col in cols]
        def like(tokens: list[str]) -> str:
            return ";".join(col for col, norm in zip(cols, normalized) if any(tok in norm for tok in tokens))
        rows.append({
            "candidate_path_or_family": path_text,
            "source_category": c["source_category"],
            "file_found": bool_s(file_found),
            "file_ext": path.suffix.lower() if file_found else "",
            "row_count_if_csv": row_count,
            "columns_if_csv": ";".join(cols),
            "normalized_column_candidates": ";".join(normalized),
            "ticker_like_fields": like(["ticker", "symbol"]),
            "date_like_fields": like(["date", "as_of"]),
            "price_like_fields": like(["price", "close", "adj"]),
            "score_like_fields": like(["score"]),
            "rank_like_fields": like(["rank"]),
            "signal_like_fields": like(["signal", "factor", "strategy"]),
            "risk_like_fields": like(["risk", "volatility", "event"]),
            "benchmark_like_fields": like(["benchmark", "qqq", "spy", "vix", "iwm", "soxx", "vti"]),
            "regime_like_fields": like(["regime", "event", "fomc", "cpi", "nfp", "earnings"]),
            "run_id_like_fields": like(["run_id"]),
            "hash_like_fields": like(["hash"]),
            "version_like_fields": like(["version"]),
            "field_inventory_status": status,
            "reason": reason,
        })
    return rows


def best_local_field(target: str, columns_text: str) -> tuple[str, str]:
    cols = [col for col in columns_text.split(";") if col]
    norms = {col: normalize_col(col) for col in cols}
    aliases = {
        "ticker": ["ticker", "symbol"],
        "benchmark_ticker": ["benchmark_ticker", "ticker", "symbol"],
        "as_of_date": ["as_of_date", "signal_as_of_date", "date"],
        "signal_as_of_date": ["signal_as_of_date", "as_of_date", "date"],
        "signal_date": ["signal_date", "as_of_date", "date"],
        "price_date": ["price_date", "date", "latest_price_date"],
        "event_date": ["event_date", "date"],
        "run_id": ["run_id"],
        "signal_run_id": ["signal_run_id", "run_id"],
        "source_artifact_hash": ["source_artifact_hash", "source_hash", "hash"],
        "signal_artifact_hash": ["signal_artifact_hash", "source_hash", "hash"],
        "price_source_hash": ["price_source_hash", "source_hash", "hash"],
        "benchmark_source_hash": ["benchmark_source_hash", "source_hash", "hash"],
        "source_artifact_path": ["source_artifact_path", "artifact_path", "candidate_path"],
        "close_price": ["close_price", "close", "adjusted_close_price", "adj_close"],
        "adjusted_close_price": ["adjusted_close_price", "adjusted_close", "adj_close", "close_price", "close"],
        "score_value": ["score_value", "score", "composite_score"],
        "rank_value": ["rank_value", "rank"],
        "signal_value": ["signal_value", "signal", "factor_signal"],
        "regime_value": ["regime_value", "regime", "vix", "risk"],
        "benchmark_id": ["benchmark_id"],
        "regime_id": ["regime_id"],
    }
    for alias in aliases.get(target, [target]):
        alias_norm = normalize_col(alias)
        for col, norm in norms.items():
            if norm == alias_norm:
                return col, "DIRECT_MAPPING_FOUND"
    for col, norm in norms.items():
        if normalize_col(target) in norm or norm in normalize_col(target):
            return col, "AMBIGUOUS"
    return "", "MISSING"


def mapping_rows(candidates: list[dict[str, object]], target_fields: list[str], category: str) -> list[dict[str, object]]:
    rows = []
    selected = [c for c in candidates if c["source_category"] == category][:100]
    if not selected:
        selected = [{"candidate_path_or_family": f"NO_{category}_CANDIDATE", "columns_if_csv": "", "file_found": "FALSE", "source_category": category}]
    for c in selected:
        for target in target_fields:
            local, status = best_local_field(target, str(c.get("columns_if_csv", "")))
            direct = status == "DIRECT_MAPPING_FOUND"
            required_official = target in {"ticker", "as_of_date", "signal_as_of_date", "price_date", "run_id", "source_artifact_hash", "signal_artifact_hash", "price_source_hash", "benchmark_source_hash"}
            rows.append({
                "target_scaffold_field": target,
                "candidate_path_or_family": c["candidate_path_or_family"],
                "local_field_candidate": local,
                "mapping_status": status,
                "direct_mapping_possible": bool_s(direct),
                "safe_derivation_possible": "FALSE",
                "derivation_allowed_now": "FALSE",
                "required_for_exploratory": bool_s(target in {"ticker", "as_of_date", "signal_as_of_date", "price_date", "close_price", "score_value", "rank_value", "signal_value"}),
                "required_for_official": bool_s(required_official),
                "blocks_signal_scaffold": bool_s(category == "SIGNAL" and not direct and target in {"ticker", "as_of_date"}),
                "blocks_official_use": "TRUE",
                "leakage_risk": bool_s(target in {"current_snapshot_used", "signal_date", "as_of_date", "signal_as_of_date"}),
                "reason": "mapping plan only; no normalized rows or certified lineage created",
            })
    return rows


def outcome_mapping_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    base = mapping_rows(candidates, OUTCOME_FIELDS, "OUTCOME")
    for row in base:
        target = row["target_scaffold_field"]
        row["requires_future_price_window"] = bool_s(target in {"forward_horizon", "forward_start_date", "forward_end_date", "forward_return", "max_drawdown_in_window", "max_runup_in_window"})
        row["requires_benchmark_alignment"] = bool_s(target in {"benchmark_id", "benchmark_forward_return", "relative_forward_return", "benchmark_source_artifact_id", "benchmark_source_hash"})
        row["requires_post_signal_window"] = bool_s(target in {"forward_start_date", "forward_end_date", "exit_reference_price", "forward_return"})
        row["calculation_allowed_now"] = "FALSE"
        rows.append(row)
    return rows


def benchmark_mapping_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    selected = [c for c in candidates if c["source_category"] == "BENCHMARK"][:120]
    for c in selected:
        bid = str(c["candidate_path_or_family"]).split("_")[0] if str(c["candidate_path_or_family"]).endswith("_LOCAL_SOURCE_MISSING_OR_UNCONFIRMED") else "LOCAL_OR_UNKNOWN"
        for target in BENCHMARK_FIELDS:
            local, status = best_local_field(target, str(c.get("columns_if_csv", "")))
            rows.append({"benchmark_id": bid, "target_scaffold_field": target, "candidate_path_or_family": c["candidate_path_or_family"], "local_field_candidate": local, "mapping_status": status, "direct_mapping_possible": bool_s(status == "DIRECT_MAPPING_FOUND"), "download_required": bool_s(c.get("file_found") != "TRUE"), "download_allowed_now": "FALSE", "blocks_benchmark_scaffold": bool_s(status == "MISSING" and target in {"benchmark_id", "price_date", "close_price"}), "blocks_official_use": "TRUE", "reason": "benchmark mapping plan only; no downloads or benchmark history created"})
    return rows


def regime_mapping_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    selected = [c for c in candidates if c["source_category"] == "MARKET_REGIME"][:120]
    for c in selected:
        rid = str(c["candidate_path_or_family"]).split("_LOCAL_SOURCE")[0] if "_LOCAL_SOURCE" in str(c["candidate_path_or_family"]) else "LOCAL_OR_UNKNOWN"
        for target in REGIME_FIELDS:
            local, status = best_local_field(target, str(c.get("columns_if_csv", "")))
            rows.append({"regime_id": rid, "target_scaffold_field": target, "candidate_path_or_family": c["candidate_path_or_family"], "local_field_candidate": local, "mapping_status": status, "direct_mapping_possible": bool_s(status == "DIRECT_MAPPING_FOUND"), "download_required": bool_s(c.get("file_found") != "TRUE"), "download_allowed_now": "FALSE", "blocks_regime_scaffold": bool_s(status == "MISSING" and target in {"regime_id", "as_of_date", "regime_value"}), "blocks_official_use": "TRUE", "reason": "market-regime mapping plan only; no external event/regime data created"})
    return rows


def sample_mapping_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    selected = candidates[:80] or [{"candidate_path_or_family": "NO_CANDIDATE", "columns_if_csv": ""}]
    for field in SAMPLE_FIELDS:
        for c in selected:
            local, status = best_local_field(field, str(c.get("columns_if_csv", "")))
            rows.append({"target_sample_field": field, "candidate_path_or_family": c["candidate_path_or_family"], "local_field_candidate": local, "mapping_status": status if status != "DIRECT_MAPPING_FOUND" else "POSSIBLE_DERIVATION_REVIEW_REQUIRED", "calculation_required_future": "TRUE", "calculation_allowed_now": "FALSE", "blocks_sample_metadata": "TRUE", "reason": "sample metadata requires future computation; R12 only maps possible fields"})
    return rows


def pit_hash_mapping_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    selected = candidates[:120] or [{"candidate_path_or_family": "NO_CANDIDATE", "columns_if_csv": ""}]
    for c in selected:
        for field in PIT_HASH_FIELDS:
            local, status = best_local_field(field, str(c.get("columns_if_csv", "")))
            rows.append({"target_binding_field": field, "candidate_path_or_family": c["candidate_path_or_family"], "local_field_candidate": local, "mapping_status": status, "hash_can_be_computed_read_only_future": "TRUE" if "hash" in field else "FALSE", "hash_computed_now": "FALSE", "certification_available": "FALSE", "blocks_exploratory": bool_s(status == "MISSING" and field in {"as_of_date", "run_id", "source_artifact_hash"}), "blocks_official": "TRUE", "blocks_dynamic_adjustment": "TRUE", "reason": "PIT/hash binding is not certified in R12"})
    return rows


def version_mapping_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    rows = []
    selected = candidates[:120] or [{"candidate_path_or_family": "NO_CANDIDATE", "columns_if_csv": ""}]
    for c in selected:
        for field in VERSION_FIELDS:
            local, status = best_local_field(field, str(c.get("columns_if_csv", "")))
            rows.append({"version_field": field, "candidate_path_or_family": c["candidate_path_or_family"], "local_field_candidate": local, "mapping_status": status, "default_version_inference_possible": "FALSE", "inference_allowed_now": "FALSE", "blocks_exploratory": bool_s(status == "MISSING"), "blocks_official": "TRUE", "blocks_dynamic_adjustment": "TRUE", "reason": "version inference would fabricate lineage; R12 records the gap only"})
    return rows


def stale_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    selected = candidates[:60] or [{"candidate_path_or_family": "NO_CANDIDATE", "columns_if_csv": ""}]
    rows = []
    for check_id, required in STALE_CHECKS:
        for c in selected:
            local_matches = []
            for field in required.split(";"):
                local, _ = best_local_field(field, str(c.get("columns_if_csv", "")))
                if local:
                    local_matches.append(local)
            rows.append({"stale_check_id": check_id, "required_field": required, "candidate_path_or_family": c["candidate_path_or_family"], "local_field_candidate": ";".join(local_matches), "mapping_status": "DIRECT_MAPPING_FOUND" if local_matches else "MISSING", "check_executable_future": bool_s(bool(local_matches)), "check_executable_now": "FALSE", "blocks_exploratory": bool_s(not local_matches), "blocks_official": "TRUE", "reason": "stale-data check execution is deferred"})
    return rows


def leakage_rows(candidates: list[dict[str, object]]) -> list[dict[str, object]]:
    selected = candidates[:60] or [{"candidate_path_or_family": "NO_CANDIDATE", "columns_if_csv": ""}]
    rows = []
    for check_id, required in LEAKAGE_CHECKS:
        for c in selected:
            local_matches = []
            for field in required.split(";"):
                local, _ = best_local_field(field, str(c.get("columns_if_csv", "")))
                if local:
                    local_matches.append(local)
            rows.append({"leakage_check_id": check_id, "required_field": required, "candidate_path_or_family": c["candidate_path_or_family"], "local_field_candidate": ";".join(local_matches), "mapping_status": "DIRECT_MAPPING_FOUND" if local_matches else "MISSING", "check_executable_future": bool_s(bool(local_matches)), "check_executable_now": "FALSE", "blocks_exploratory": bool_s(not local_matches), "blocks_official": "TRUE", "reason": "leakage check execution is deferred"})
    return rows


def derivation_policy_rows() -> list[dict[str, object]]:
    items = [
        ("DERIVE_001", "standardize ticker capitalization", "TRUE", "FALSE", "TRUE", "future display/schema normalization only"),
        ("DERIVE_002", "parse date from existing date column", "TRUE", "FALSE", "TRUE", "requires accepted date semantics first"),
        ("DERIVE_003", "map equivalent date fields such as latest_price_date", "TRUE", "FALSE", "TRUE", "semantic match must be reviewed"),
        ("DERIVE_004", "map score/rank fields if source artifact is known", "TRUE", "FALSE", "TRUE", "requires artifact lineage review"),
        ("DERIVE_005", "derive forward returns", "FALSE", "FALSE", "TRUE", "blocked: would calculate outcome/performance input"),
        ("DERIVE_006", "derive benchmark-relative returns", "FALSE", "FALSE", "TRUE", "blocked: benchmark-relative calculations prohibited"),
        ("DERIVE_007", "derive performance metrics", "FALSE", "FALSE", "TRUE", "blocked: performance metrics prohibited"),
        ("DERIVE_008", "infer run_id from filename as certified truth", "FALSE", "FALSE", "TRUE", "blocked: would fabricate lineage"),
        ("DERIVE_009", "infer source hash without hash computation plan", "FALSE", "FALSE", "TRUE", "blocked: hash plan required"),
        ("DERIVE_010", "infer PIT certification from current snapshot", "FALSE", "FALSE", "TRUE", "blocked: current snapshots are not historical truth"),
        ("DERIVE_011", "derive historical truth from current alias", "FALSE", "FALSE", "TRUE", "blocked: current aliases are views only"),
        ("DERIVE_012", "fill missing benchmark data", "FALSE", "FALSE", "TRUE", "blocked: no downloads or fabrication"),
        ("DERIVE_013", "fill missing outcome data", "FALSE", "FALSE", "TRUE", "blocked: no outcome rows created"),
        ("DERIVE_014", "fabricate version lineage", "FALSE", "FALSE", "TRUE", "blocked: lineage must be explicit"),
    ]
    return [{"derivation_id": i, "derivation_type": t, "allowed_future_with_review": f, "allowed_now": n, "blocks_official_use": b, "reason": r} for i, t, f, n, b, r in items]


def blocker_rows() -> list[dict[str, object]]:
    blockers = ["missing ticker mapping", "missing as_of_date mapping", "missing signal_date mapping", "missing price_date mapping", "missing run_id mapping", "missing source_hash mapping", "missing version binding", "ambiguous date semantics", "current snapshot only", "missing outcome window", "missing benchmark window", "missing sample metadata fields", "missing stale/leakage check fields", "derivation would fabricate historical truth", "R12 planning-only boundary"]
    return [{"blocker_id": f"NORMALIZATION_BLOCKER_{i:03d}", "blocker": blocker, "active": "TRUE", "blocks_normalized_real_rows": "TRUE", "blocks_official_use": "TRUE", "reason": "R12 records mapping blockers only"} for i, blocker in enumerate(blockers, 1)]


def r13_rows() -> list[dict[str, object]]:
    items = ["R12 field mapping accepted", "P0 source categories selected", "direct mapping found for ticker", "direct mapping found for as_of_date or accepted date semantics", "local signal fields selected", "local price fields selected", "benchmark availability status recorded", "run_id/hash binding strategy selected", "version binding strategy selected or marked blocked", "stale/leakage check fields mapped or blocker rows accepted", "all generated rows labelled scaffold-only", "no official-use flags enabled"]
    return [{"criterion_id": f"R13_CRITERION_{i:03d}", "criterion": item, "required_before_r13": "TRUE", "current_status": "RECORDED_FOR_REVIEW", "execution_allowed_now": "FALSE", "reason": "R13 may only attempt scaffold-only generation if these criteria are accepted"} for i, item in enumerate(items, 1)]


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [("V19_20_FOUND", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists())]
    checks.extend((f"V19_20_R{i}_FOUND", (root / f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt").exists()) for i in range(1, 12))
    checks.extend([("R11_SELECTED_R12", r11_selected_r12(root)), ("V20_NOT_STARTED", True), ("V19_CONTINUES", True), ("R12_FIELD_NORMALIZATION_PLANNING_ONLY", True), ("NO_NORMALIZED_REAL_ROWS", True), ("NO_OFFICIAL_RESULTS", True), ("NO_DYNAMIC_WEIGHTING", True)])
    rows = []
    for check, ok in checks:
        rows.append({"check_id": check, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": bool_s(ok), "field_normalization_planning_only": "TRUE", "normalized_real_rows_created": "FALSE", "official_results_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "reason": "R12 maps fields only; no rows or official outputs are created"})
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status'] == 'OK')};MISSING={sum(1 for r in inputs if r['input_status'] == 'MISSING')}", "field_normalization_planning_only": "TRUE", "normalized_real_rows_created": "FALSE", "official_results_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "reason": "missing inputs are recorded, not fatal"})
    return rows


def next_rows() -> list[dict[str, object]]:
    return [{"current_patch": PATCH_NAME, "status": STATUS, "next_internal_step": NEXT_INTERNAL_STEP, "r13_purpose": "Attempt normalized scaffold-only rows from selected local inputs if mappings are sufficient; otherwise produce blocker review.", "v20_started": "FALSE", "v19_21_created": "FALSE", "official_outputs_created": "FALSE", "reason": "R12 creates field mapping and derivation policy only"}]


def build_report(inv_count: int, signal_count: int, outcome_count: int, benchmark_count: int, regime_count: int, blocker_count: int) -> str:
    return f"""# V19.20-R12 本地输入字段标准化计划报告

## 结论

`{PATCH_NAME}` 已完成字段清单、schema 映射、PIT/run/hash/version 映射、stale-data 与 leakage 检查字段映射，以及字段派生政策。状态为 `{STATUS}`。本阶段没有创建 normalized real rows，也没有下载数据、调用 API、计算收益或生成官方结果。

## 为什么 R12 跟在 R11 后面

R11 找到了本地候选来源和大量字段缺口。R12 的作用是把这些候选字段对齐到 R9 scaffold schema，明确哪些字段可直接映射、哪些缺失、哪些语义暧昧，以及哪些必须继续阻断。

## 字段清单与映射概况

- 本地字段 inventory 行数：`{inv_count}`
- signal 字段映射行数：`{signal_count}`
- outcome 字段映射行数：`{outcome_count}`
- benchmark 字段映射行数：`{benchmark_count}`
- market regime 字段映射行数：`{regime_count}`
- normalization blocker 行数：`{blocker_count}`

## 安全边界

Outcome、benchmark、return 和 performance 相关字段只做映射计划，不计算 forward returns、benchmark-relative returns、hit rate、drawdown 或任何 performance metrics。字段派生当前全部不允许执行；尤其禁止从 current alias 推导 historical truth、从文件名推断 certified run_id、填补 benchmark/outcome 数据、或伪造 version lineage。

## 仍然阻断的事项

PIT/run/hash/version binding 仍未认证，stale-data 和 leakage 检查仍未执行，sample metadata 仍未计算。官方 backtest、performance claim、factor evidence、official dynamic weighting、官方权重/排名变更、交易或推荐输出仍全部阻断。

## 下一步

建议下一内部步骤为 `{NEXT_INTERNAL_STEP}`。R13 只能在映射足够时尝试 normalized scaffold-only dry run；否则继续输出 blocker review。R13 仍不得计算收益、生成官方结果或启用动态调权。
"""


def build_read_first(root: Path) -> str:
    return "\n".join([
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        *[f"V19_20_R{i}_FOUND: {'TRUE' if (root / f'outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt').exists() else 'FALSE'}" for i in range(1, 12)],
        f"V19_20_R11_ACCEPTED_FOR_R12: {'TRUE' if r11_selected_r12(root) else 'FALSE'}",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        "FIELD_NORMALIZATION_PLAN_CREATED: TRUE",
        "NORMALIZED_REAL_ROWS_CREATED: FALSE",
        "REAL_SIGNAL_HISTORY_CREATED: FALSE",
        "REAL_OUTCOME_TABLE_CREATED: FALSE",
        "REAL_BENCHMARK_HISTORY_CREATED: FALSE",
        "REAL_MARKET_REGIME_HISTORY_CREATED: FALSE",
        "EXTERNAL_DATA_DOWNLOADED: FALSE",
        "API_CALLS_EXECUTED: FALSE",
        "FORWARD_RETURNS_CALCULATED: FALSE",
        "BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE",
        "PERFORMANCE_METRICS_CALCULATED: FALSE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE",
        "FILES_ARCHIVED: FALSE",
        "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "OFFICIAL_BACKTEST_ALLOWED_ROWS: 0",
        "FACTOR_EVIDENCE_ALLOWED_ROWS: 0",
        "OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0",
        "DOWNLOAD_ALLOWED_ROWS: 0",
        "REAL_DATA_ROWS_CREATED_NOW: 0",
        "DERIVATION_ALLOWED_NOW_ROWS: 0",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}",
        f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    candidates = all_candidates(root)
    inventory = field_inventory(root, candidates)
    signal = mapping_rows(candidates, SIGNAL_FIELDS, "SIGNAL")
    outcome = outcome_mapping_rows(candidates)
    benchmark = benchmark_mapping_rows(candidates)
    regime = regime_mapping_rows(candidates)
    sample = sample_mapping_rows(candidates)
    pit_hash = pit_hash_mapping_rows(candidates)
    version = version_mapping_rows(candidates)
    stale = stale_rows(candidates)
    leakage = leakage_rows(candidates)
    derivation = derivation_policy_rows()
    blockers = blocker_rows()

    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "field_normalization_planning_only", "normalized_real_rows_created", "official_results_created", "official_dynamic_weighting_enabled", "reason"])
    write_csv(root / OUT["inventory"], inventory, ["candidate_path_or_family", "source_category", "file_found", "file_ext", "row_count_if_csv", "columns_if_csv", "normalized_column_candidates", "ticker_like_fields", "date_like_fields", "price_like_fields", "score_like_fields", "rank_like_fields", "signal_like_fields", "risk_like_fields", "benchmark_like_fields", "regime_like_fields", "run_id_like_fields", "hash_like_fields", "version_like_fields", "field_inventory_status", "reason"])
    write_csv(root / OUT["signal"], signal, ["target_scaffold_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "direct_mapping_possible", "safe_derivation_possible", "derivation_allowed_now", "required_for_exploratory", "required_for_official", "blocks_signal_scaffold", "blocks_official_use", "leakage_risk", "reason"])
    write_csv(root / OUT["outcome"], outcome, ["target_scaffold_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "direct_mapping_possible", "safe_derivation_possible", "derivation_allowed_now", "required_for_exploratory", "required_for_official", "blocks_signal_scaffold", "blocks_official_use", "leakage_risk", "reason", "requires_future_price_window", "requires_benchmark_alignment", "requires_post_signal_window", "calculation_allowed_now"])
    write_csv(root / OUT["benchmark"], benchmark, ["benchmark_id", "target_scaffold_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "direct_mapping_possible", "download_required", "download_allowed_now", "blocks_benchmark_scaffold", "blocks_official_use", "reason"])
    write_csv(root / OUT["regime"], regime, ["regime_id", "target_scaffold_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "direct_mapping_possible", "download_required", "download_allowed_now", "blocks_regime_scaffold", "blocks_official_use", "reason"])
    write_csv(root / OUT["sample"], sample, ["target_sample_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "calculation_required_future", "calculation_allowed_now", "blocks_sample_metadata", "reason"])
    write_csv(root / OUT["pit_hash"], pit_hash, ["target_binding_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "hash_can_be_computed_read_only_future", "hash_computed_now", "certification_available", "blocks_exploratory", "blocks_official", "blocks_dynamic_adjustment", "reason"])
    write_csv(root / OUT["version"], version, ["version_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "default_version_inference_possible", "inference_allowed_now", "blocks_exploratory", "blocks_official", "blocks_dynamic_adjustment", "reason"])
    write_csv(root / OUT["stale"], stale, ["stale_check_id", "required_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "check_executable_future", "check_executable_now", "blocks_exploratory", "blocks_official", "reason"])
    write_csv(root / OUT["leakage"], leakage, ["leakage_check_id", "required_field", "candidate_path_or_family", "local_field_candidate", "mapping_status", "check_executable_future", "check_executable_now", "blocks_exploratory", "blocks_official", "reason"])
    write_csv(root / OUT["derivation"], derivation, ["derivation_id", "derivation_type", "allowed_future_with_review", "allowed_now", "blocks_official_use", "reason"])
    write_csv(root / OUT["blockers"], blockers, ["blocker_id", "blocker", "active", "blocks_normalized_real_rows", "blocks_official_use", "reason"])
    write_csv(root / OUT["r13"], r13_rows(), ["criterion_id", "criterion", "required_before_r13", "current_status", "execution_allowed_now", "reason"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r13_purpose", "v20_started", "v19_21_created", "official_outputs_created", "reason"])
    report = build_report(len(inventory), len(signal), len(outcome), len(benchmark), len(regime), len(blockers))
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root))

    return {
        "inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"),
        "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"),
        "inventory": len(inventory),
        "signal": len(signal),
        "outcome": len(outcome),
        "benchmark": len(benchmark),
        "regime": len(regime),
        "sample": len(sample),
        "pit_hash": len(pit_hash),
        "version": len(version),
        "stale": len(stale),
        "leakage": len(leakage),
        "derivation_allowed_now": sum(1 for r in derivation if r["allowed_now"] == "TRUE"),
        "blockers": len(blockers),
        "r11_ok": r11_selected_r12(root),
    }


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R11_ACCEPTED_FOR_R12: {'TRUE' if result['r11_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("FIELD_NORMALIZATION_PLAN_CREATED: TRUE")
    print("NORMALIZED_REAL_ROWS_CREATED: FALSE")
    print("EXTERNAL_DATA_DOWNLOADED: FALSE")
    print("API_CALLS_EXECUTED: FALSE")
    print("FORWARD_RETURNS_CALCULATED: FALSE")
    print("BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE")
    print("PERFORMANCE_METRICS_CALCULATED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"LOCAL_FIELD_INVENTORY_ROWS: {result['inventory']}")
    print(f"SIGNAL_MAPPING_ROWS: {result['signal']}")
    print(f"OUTCOME_MAPPING_ROWS: {result['outcome']}")
    print(f"BENCHMARK_MAPPING_ROWS: {result['benchmark']}")
    print(f"REGIME_MAPPING_ROWS: {result['regime']}")
    print(f"SAMPLE_MAPPING_ROWS: {result['sample']}")
    print(f"PIT_RUN_HASH_MAPPING_ROWS: {result['pit_hash']}")
    print(f"VERSION_MAPPING_ROWS: {result['version']}")
    print(f"STALE_MAPPING_ROWS: {result['stale']}")
    print(f"LEAKAGE_MAPPING_ROWS: {result['leakage']}")
    print(f"DERIVATION_ALLOWED_NOW_ROWS: {result['derivation_allowed_now']}")
    print(f"NORMALIZATION_BLOCKERS: {result['blockers']}")
    print("REAL_DATA_ROWS_CREATED_NOW: 0")
    print("OFFICIAL_BACKTEST_ALLOWED_ROWS: 0")
    print("FACTOR_EVIDENCE_ALLOWED_ROWS: 0")
    print("OFFICIAL_DYNAMIC_ADJUSTMENT_READY_ROWS: 0")
    print("DOWNLOAD_ALLOWED_ROWS: 0")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R12 local input field normalization plan")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
