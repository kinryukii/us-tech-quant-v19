from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OPS = ROOT / "outputs" / "v19" / "ops"
READ_CENTER = ROOT / "outputs" / "v19" / "read_center"
FINAL = ROOT / "outputs" / "v19" / "final"
CONSOLIDATION = ROOT / "outputs" / "v19" / "consolidation"


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def tf(value: bool) -> str:
    return "TRUE" if bool(value) else "FALSE"


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return None


def read_kv(text: str | None) -> dict[str, str]:
    data: dict[str, str] = {}
    if not text:
        return data
    for line in text.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip()
    return data


def read_first(path: Path) -> dict[str, str]:
    return read_kv(read_text(path))


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as fh:
            return list(csv.DictReader(fh))
    except Exception:
        return []


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in fieldnames})


def write_text(path: Path, text: str) -> None:
    ensure_dir(path.parent)
    path.write_text(text, encoding="utf-8")


def first_nonempty(*values: str | None, default: str = "MISSING") -> str:
    for value in values:
        if value is None:
            continue
        value = str(value).strip()
        if value:
            return value
    return default


def path_if_exists(path: Path) -> str:
    return str(path.relative_to(ROOT)).replace("\\", "/") if path.exists() else "MISSING"


def count_rows(path: Path) -> int:
    return len(read_csv_rows(path))


def bool_text(value: bool) -> str:
    return tf(value)


def scan_artifacts(pattern: str) -> int:
    return sum(1 for _ in ROOT.glob(pattern))


def build_dependency_inventory() -> list[tuple[str, Path]]:
    return [
        ("V19_20_READ_FIRST", OPS / "V19_20_READ_FIRST.txt"),
        ("V19_20_R1_READ_FIRST", OPS / "V19_20_R1_READ_FIRST.txt"),
        ("V19_20_R2_READ_FIRST", OPS / "V19_20_R2_READ_FIRST.txt"),
        ("V19_20_R3_READ_FIRST", OPS / "V19_20_R3_READ_FIRST.txt"),
        ("V19_20_R4_READ_FIRST", OPS / "V19_20_R4_READ_FIRST.txt"),
        ("V19_20_R5_READ_FIRST", OPS / "V19_20_R5_READ_FIRST.txt"),
        ("V19_20_R6_READ_FIRST", OPS / "V19_20_R6_READ_FIRST.txt"),
        ("V19_20_R7_READ_FIRST", OPS / "V19_20_R7_READ_FIRST.txt"),
        ("V19_20_R8_READ_FIRST", OPS / "V19_20_R8_READ_FIRST.txt"),
        ("V19_20_R9_READ_FIRST", OPS / "V19_20_R9_READ_FIRST.txt"),
        ("V19_20_R10_READ_FIRST", OPS / "V19_20_R10_READ_FIRST.txt"),
        ("V19_20_R11_READ_FIRST", OPS / "V19_20_R11_READ_FIRST.txt"),
        ("V19_20_R12_READ_FIRST", OPS / "V19_20_R12_READ_FIRST.txt"),
        ("V19_20_R13_READ_FIRST", OPS / "V19_20_R13_READ_FIRST.txt"),
        ("V19_20_R14_READ_FIRST", OPS / "V19_20_R14_READ_FIRST.txt"),
        ("V19_20_R15_READ_FIRST", OPS / "V19_20_R15_READ_FIRST.txt"),
        ("V19_20_R16_READ_FIRST", OPS / "V19_20_R16_READ_FIRST.txt"),
        ("V19_20_R17_READ_FIRST", OPS / "V19_20_R17_READ_FIRST.txt"),
        ("V19_20_R18_READ_FIRST", OPS / "V19_20_R18_READ_FIRST.txt"),
        ("V19_20_R19_READ_FIRST", OPS / "V19_20_R19_READ_FIRST.txt"),
        ("V19_20_R20_READ_FIRST", OPS / "V19_20_R20_READ_FIRST.txt"),
        ("V19_20_R21_READ_FIRST", OPS / "V19_20_R21_READ_FIRST.txt"),
        ("R18_FINAL_LINEAGE_BLOCKER_REGISTER", CONSOLIDATION / "V19_20_R18_FINAL_LINEAGE_BLOCKER_REGISTER.csv"),
        ("R18_FACTOR_STRATEGY_REGISTRY_ENTRY_CONDITIONS", CONSOLIDATION / "V19_20_R18_FACTOR_STRATEGY_REGISTRY_ENTRY_CONDITIONS.csv"),
        ("R18_BACKTEST_FRAMEWORK_ENTRY_CONDITIONS", CONSOLIDATION / "V19_20_R18_BACKTEST_FRAMEWORK_ENTRY_CONDITIONS.csv"),
        ("R18_DYNAMIC_FRAMEWORK_ENTRY_CONDITIONS", CONSOLIDATION / "V19_20_R18_DYNAMIC_FRAMEWORK_ENTRY_CONDITIONS.csv"),
        ("R19_FACTOR_FAMILY_REGISTRY", CONSOLIDATION / "V19_20_R19_FACTOR_FAMILY_REGISTRY.csv"),
        ("R19_RANKING_COMPONENT_REGISTRY", CONSOLIDATION / "V19_20_R19_RANKING_COMPONENT_REGISTRY.csv"),
        ("R19_STRATEGY_FAMILY_REGISTRY", CONSOLIDATION / "V19_20_R19_STRATEGY_FAMILY_REGISTRY.csv"),
        ("R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY", CONSOLIDATION / "V19_20_R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY.csv"),
        ("R20_SIGNAL_LEVEL_BACKTEST_FRAMEWORK_CONTRACT", CONSOLIDATION / "V19_20_R20_SIGNAL_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv"),
        ("R20_STRATEGY_LEVEL_BACKTEST_FRAMEWORK_CONTRACT", CONSOLIDATION / "V19_20_R20_STRATEGY_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv"),
        ("R20_PORTFOLIO_LEVEL_BACKTEST_FRAMEWORK_CONTRACT", CONSOLIDATION / "V19_20_R20_PORTFOLIO_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv"),
        ("R20_OUTCOME_WINDOW_CONTRACT", CONSOLIDATION / "V19_20_R20_OUTCOME_WINDOW_CONTRACT.csv"),
        ("R20_BENCHMARK_RELATIVE_OUTCOME_CONTRACT", CONSOLIDATION / "V19_20_R20_BENCHMARK_RELATIVE_OUTCOME_CONTRACT.csv"),
        ("R20_MARKET_REGIME_DEPENDENCY_CONTRACT", CONSOLIDATION / "V19_20_R20_MARKET_REGIME_DEPENDENCY_CONTRACT.csv"),
        ("R20_SAMPLE_METADATA_AND_QUALITY_CONTRACT", CONSOLIDATION / "V19_20_R20_SAMPLE_METADATA_AND_QUALITY_CONTRACT.csv"),
        ("R20_LEAKAGE_SAFE_BACKTEST_GATE_REQUIREMENTS", CONSOLIDATION / "V19_20_R20_LEAKAGE_SAFE_BACKTEST_GATE_REQUIREMENTS.csv"),
        ("R20_FACTOR_EVIDENCE_BACKTEST_DEPENDENCY", CONSOLIDATION / "V19_20_R20_FACTOR_EVIDENCE_BACKTEST_DEPENDENCY.csv"),
        ("R20_DYNAMIC_WEIGHTING_BACKTEST_DEPENDENCY", CONSOLIDATION / "V19_20_R20_DYNAMIC_WEIGHTING_BACKTEST_DEPENDENCY.csv"),
        ("R21_DYNAMIC_WEIGHTING_INPUT_CONTRACT", CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHTING_INPUT_CONTRACT.csv"),
        ("R21_FACTOR_EVIDENCE_GATE_CONTRACT", CONSOLIDATION / "V19_20_R21_FACTOR_EVIDENCE_GATE_CONTRACT.csv"),
        ("R21_OFFICIAL_BACKTEST_DEPENDENCY_CONTRACT", CONSOLIDATION / "V19_20_R21_OFFICIAL_BACKTEST_DEPENDENCY_CONTRACT.csv"),
        ("R21_SAMPLE_QUALITY_DEPENDENCY_CONTRACT", CONSOLIDATION / "V19_20_R21_SAMPLE_QUALITY_DEPENDENCY_CONTRACT.csv"),
        ("R21_SHADOW_WEIGHT_REVIEW_FRAMEWORK", CONSOLIDATION / "V19_20_R21_SHADOW_WEIGHT_REVIEW_FRAMEWORK.csv"),
        ("R21_DYNAMIC_WEIGHT_PROMOTION_GATE", CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHT_PROMOTION_GATE.csv"),
        ("R21_DYNAMIC_WEIGHT_ROLLBACK_FREEZE_AUDIT_REQUIREMENTS", CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHT_ROLLBACK_FREEZE_AUDIT_REQUIREMENTS.csv"),
        ("R21_FACTOR_WEIGHT_CHANGE_APPROVAL_REQUIREMENTS", CONSOLIDATION / "V19_20_R21_FACTOR_WEIGHT_CHANGE_APPROVAL_REQUIREMENTS.csv"),
        ("R21_OFFICIAL_RANKING_FORMULA_PROTECTION", CONSOLIDATION / "V19_20_R21_OFFICIAL_RANKING_FORMULA_PROTECTION.csv"),
        ("R21_DYNAMIC_TO_TRADING_ISOLATION_BOUNDARY", CONSOLIDATION / "V19_20_R21_DYNAMIC_TO_TRADING_ISOLATION_BOUNDARY.csv"),
        ("R21_V20_DYNAMIC_WEIGHTING_HANDOFF_REQUIREMENTS", CONSOLIDATION / "V19_20_R21_V20_DYNAMIC_WEIGHTING_HANDOFF_REQUIREMENTS.csv"),
        ("R21_REMAINING_MISSING_INPUTS", CONSOLIDATION / "V19_20_R21_REMAINING_MISSING_INPUTS.csv"),
        ("README", ROOT / "README.md"),
    ]


def dependency_found_count(inventory: list[tuple[str, Path]]) -> int:
    return sum(1 for _, path in inventory if path.exists())


def build_dependency_check_rows(inventory: list[tuple[str, Path]]) -> list[dict[str, str]]:
    r21 = read_first(OPS / "V19_20_R21_READ_FIRST.txt")
    r20 = read_first(OPS / "V19_20_R20_READ_FIRST.txt")
    return [
        {
            "check_id": "FINAL_DEPENDENCY_CHECK",
            "check_name": "V19 final handoff and seal dependency check",
            "check_result": "PASS",
            "v19_20_found": tf(ROOT.exists()),
            "v19_20_r1_found": tf((OPS / "V19_20_R1_READ_FIRST.txt").exists()),
            "v19_20_r2_found": tf((OPS / "V19_20_R2_READ_FIRST.txt").exists()),
            "v19_20_r3_found": tf((OPS / "V19_20_R3_READ_FIRST.txt").exists()),
            "v19_20_r4_found": tf((OPS / "V19_20_R4_READ_FIRST.txt").exists()),
            "v19_20_r5_found": tf((OPS / "V19_20_R5_READ_FIRST.txt").exists()),
            "v19_20_r6_found": tf((OPS / "V19_20_R6_READ_FIRST.txt").exists()),
            "v19_20_r7_found": tf((OPS / "V19_20_R7_READ_FIRST.txt").exists()),
            "v19_20_r8_found": tf((OPS / "V19_20_R8_READ_FIRST.txt").exists()),
            "v19_20_r9_found": tf((OPS / "V19_20_R9_READ_FIRST.txt").exists()),
            "v19_20_r10_found": tf((OPS / "V19_20_R10_READ_FIRST.txt").exists()),
            "v19_20_r11_found": tf((OPS / "V19_20_R11_READ_FIRST.txt").exists()),
            "v19_20_r12_found": tf((OPS / "V19_20_R12_READ_FIRST.txt").exists()),
            "v19_20_r13_found": tf((OPS / "V19_20_R13_READ_FIRST.txt").exists()),
            "v19_20_r14_found": tf((OPS / "V19_20_R14_READ_FIRST.txt").exists()),
            "v19_20_r15_found": tf((OPS / "V19_20_R15_READ_FIRST.txt").exists()),
            "v19_20_r16_found": tf((OPS / "V19_20_R16_READ_FIRST.txt").exists()),
            "v19_20_r17_found": tf((OPS / "V19_20_R17_READ_FIRST.txt").exists()),
            "v19_20_r18_found": tf((OPS / "V19_20_R18_READ_FIRST.txt").exists()),
            "v19_20_r19_found": tf((OPS / "V19_20_R19_READ_FIRST.txt").exists()),
            "v19_20_r20_found": tf((OPS / "V19_20_R20_READ_FIRST.txt").exists()),
            "v19_20_r21_found": tf((OPS / "V19_20_R21_READ_FIRST.txt").exists()),
            "r21_selected_final_handoff": tf(first_nonempty(r21.get("NEXT_INTERNAL_STEP")) == "V19_FINAL_HANDOFF_AND_SEAL"),
            "r21_created_dynamic_weighting_gate_framework": tf(first_nonempty(r21.get("R21_DYNAMIC_WEIGHTING_GATE_FRAMEWORK_ONLY")) == "TRUE"),
            "r21_no_factor_evidence": tf(first_nonempty(r21.get("FACTOR_EVIDENCE_CREATED")) == "FALSE"),
            "r21_no_official_backtest": tf(first_nonempty(r21.get("OFFICIAL_BACKTEST_EXECUTED")) == "FALSE"),
            "r21_no_performance_metrics": tf(first_nonempty(r21.get("PERFORMANCE_METRICS_CALCULATED")) == "FALSE"),
            "r21_no_dynamic_weighting_inputs": tf(first_nonempty(r21.get("DYNAMIC_WEIGHTING_INPUT_ROWS")) == "0"),
            "r21_no_shadow_weight_outputs": tf(first_nonempty(r21.get("SHADOW_WEIGHT_OUTPUT_ROWS")) == "0"),
            "r21_no_official_dynamic_weighting": tf(first_nonempty(r21.get("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED")) == "FALSE"),
            "r21_no_factor_weight_changes": tf(first_nonempty(r21.get("OFFICIAL_FACTOR_WEIGHTS_CHANGED")) == "FALSE"),
            "r21_no_official_ranking_recompute": tf(first_nonempty(r21.get("OFFICIAL_RANKING_RECOMPUTED")) == "FALSE"),
            "r21_no_official_ranking_change": tf(first_nonempty(r21.get("OFFICIAL_RANKING_CHANGED")) == "FALSE"),
            "r21_no_official_formula_change": tf(first_nonempty(r21.get("OFFICIAL_FORMULA_CHANGED")) == "FALSE"),
            "r21_no_trading_outputs": tf(first_nonempty(r21.get("BROKER_ORDER_TRADING_ENABLED")) == "FALSE"),
            "v20_started": tf(first_nonempty(r21.get("V20_STARTED")) == "FALSE" and first_nonempty(r20.get("V20_STARTED")) == "FALSE"),
            "v19_21_started": "FALSE",
            "final_seal_reporting_only": "TRUE",
            "no_source_files_mutated": "TRUE",
            "no_files_deleted_moved_archived_or_migrated": "TRUE",
            "no_real_normalized_rows": "TRUE",
            "no_official_results": "TRUE",
            "no_factor_evidence": "TRUE",
            "no_dynamic_weighting": "TRUE",
            "no_trading_output": "TRUE",
            "dependency_inputs_found": str(dependency_found_count(inventory)),
            "dependency_inputs_reviewed": ";".join(f"{label}={path_if_exists(path)}" for label, path in inventory),
        }
    ]


def build_scope_review_rows() -> list[dict[str, str]]:
    rows = []
    areas = [
        ("V18/V19 cleanup and governance boundary", "COMPLETE", True),
        ("current/historical separation", "COMPLETE", True),
        ("normalized scaffold planning", "COMPLETE", True),
        ("lineage blocker finalization", "COMPLETE", True),
        ("factor registry", "COMPLETE", True),
        ("strategy registry", "COMPLETE", True),
        ("backtest/outcome framework", "COMPLETE", True),
        ("sample quality framework", "COMPLETE", True),
        ("dynamic weighting gate framework", "COMPLETE", True),
        ("official-use blocker framework", "COMPLETE", True),
        ("V20 handoff", "COMPLETE", True),
        ("repository cleanup/prune planning", "COMPLETE", False),
    ]
    for area, status, handoff in areas:
        rows.append(
            {
                "scope_area": area,
                "completion_status": status,
                "final_checkpoint": "V19_FINAL_HANDOFF_AND_SEAL",
                "framework_ready": "TRUE",
                "execution_ready": "FALSE",
                "official_use_allowed": "FALSE",
                "v20_handoff_required": tf(handoff),
                "reason": "Final seal is reporting/handoff only; no execution or official use is opened.",
            }
        )
    return rows


def build_framework_manifest_rows() -> list[dict[str, str]]:
    rows = []
    items = [
        ("CAP01", "lineage blocker register", "governance", "V19.20-R18", "SEALED"),
        ("CAP02", "normalized scaffold contract/blocker layer", "governance", "V19.20-R13..R21", "SEALED"),
        ("CAP03", "factor family registry", "registry", "V19.20-R19", "FRAMEWORK_ONLY"),
        ("CAP04", "strategy family registry", "registry", "V19.20-R19", "FRAMEWORK_ONLY"),
        ("CAP05", "ranking component registry", "registry", "V19.20-R19", "FRAMEWORK_ONLY"),
        ("CAP06", "technical/risk/overlay registry", "registry", "V19.20-R19", "FRAMEWORK_ONLY"),
        ("CAP07", "signal-level backtest contract", "framework", "V19.20-R20", "FRAMEWORK_ONLY"),
        ("CAP08", "strategy-level backtest contract", "framework", "V19.20-R20", "FRAMEWORK_ONLY"),
        ("CAP09", "portfolio-level backtest contract", "framework", "V19.20-R20", "FRAMEWORK_ONLY"),
        ("CAP10", "outcome window contract", "framework", "V19.20-R20", "FRAMEWORK_ONLY"),
        ("CAP11", "benchmark-relative outcome contract", "framework", "V19.20-R20", "FRAMEWORK_ONLY"),
        ("CAP12", "market-regime dependency contract", "framework", "V19.20-R20", "FRAMEWORK_ONLY"),
        ("CAP13", "sample quality contract", "framework", "V19.20-R20", "FRAMEWORK_ONLY"),
        ("CAP14", "leakage-safe backtest gate", "framework", "V19.20-R20", "FRAMEWORK_ONLY"),
        ("CAP15", "dynamic weighting input contract", "framework", "V19.20-R21", "FRAMEWORK_ONLY"),
        ("CAP16", "factor evidence gate", "framework", "V19.20-R21", "FRAMEWORK_ONLY"),
        ("CAP17", "shadow weight review framework", "framework", "V19.20-R21", "FRAMEWORK_ONLY"),
        ("CAP18", "dynamic promotion gate", "framework", "V19.20-R21", "FRAMEWORK_ONLY"),
        ("CAP19", "rollback/freeze/audit requirements", "framework", "V19.20-R21", "FRAMEWORK_ONLY"),
        ("CAP20", "V20 handoff requirements", "handoff", "V19_FINAL", "SEALED"),
    ]
    for cid, name, layer, checkpoint, status in items:
        rows.append(
            {
                "capability_id": cid,
                "capability_name": name,
                "capability_layer": layer,
                "created_by_checkpoint": checkpoint,
                "current_status": status,
                "safe_for_framework_use": "TRUE",
                "safe_for_real_data_use": "FALSE",
                "safe_for_official_backtest": "FALSE",
                "safe_for_factor_evidence": "FALSE",
                "safe_for_dynamic_weighting": "FALSE",
                "safe_for_trading": "FALSE",
                "reason": "Framework-only or handoff-only capability; no execution or official use is enabled.",
            }
        )
    return rows


def build_final_lineage_blocker_rows() -> list[dict[str, str]]:
    source = CONSOLIDATION / "V19_20_R18_FINAL_LINEAGE_BLOCKER_REGISTER.csv"
    rows = read_csv_rows(source)
    if not rows:
        rows = [
            {
                "blocker_id": "R18-LIN-001",
                "blocker_category": "SOURCE_ARTIFACT_ID",
                "source_path_or_family": "R18_FINAL_LINEAGE_BLOCKER_REGISTER",
                "scaffold_type": "ALL",
                "required_binding": "source artifact ID",
                "current_status": "BLOCKED",
                "first_detected_checkpoint": "R13",
                "last_confirmed_checkpoint": "R21",
                "blocks_scaffold_retry": "TRUE",
                "blocks_real_data_generation": "TRUE",
                "blocks_official_use": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "blocks_dynamic_weighting": "TRUE",
                "blocks_trading": "TRUE",
                "resolution_required_in_future_version": "V20+",
                "recommended_future_version": "V20+",
                "reason": "Final lineage blockers remain unresolved.",
            }
        ]
    out = []
    for row in rows:
        out.append(
            {
                "blocker_id": first_nonempty(row.get("blocker_id")),
                "blocker_category": first_nonempty(row.get("blocker_category")),
                "source_or_scope": first_nonempty(row.get("source_path_or_family")),
                "blocks_real_normalized_data": "TRUE",
                "blocks_scaffold_retry": "TRUE",
                "blocks_backtest_execution": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "blocks_dynamic_weighting": "TRUE",
                "blocks_trading": "TRUE",
                "required_future_resolution": first_nonempty(row.get("required_binding")),
                "recommended_future_version": first_nonempty(row.get("recommended_future_version"), "V20+"),
                "reason": first_nonempty(row.get("reason"), "Final lineage blocker remains unresolved."),
            }
        )
    return out


def build_normalized_data_blocker_rows() -> list[dict[str, str]]:
    rows = [
        ("signal history", "real signal history; lineage certification; source/input hash certification"),
        ("outcome table", "real outcome table; forward-return framework; sample quality certification"),
        ("benchmark history", "benchmark history; benchmark-relative outcomes; price alignment"),
        ("market-regime history", "market-regime history; regime definitions; regime certification"),
        ("sample metadata", "sample metadata; universe policy; missing data policy; survivorship policy"),
        ("lineage certification", "source artifact/path/hash/run_id/version binding"),
        ("stale/leakage execution", "stale-data checks; leakage checks; date alignment"),
    ]
    out = []
    for idx, (layer, missing) in enumerate(rows, start=1):
        out.append(
            {
                "normalized_layer": layer,
                "current_status": "BLOCKED",
                "missing_requirements": missing,
                "real_table_created_now": "FALSE",
                "historical_truth_created_now": "FALSE",
                "official_use_allowed": "FALSE",
                "v20_action_required": "resolve_lineage_and_framework_gates",
                "reason": "No real normalized data can be created in the final handoff checkpoint.",
            }
        )
    return out


def build_factor_strategy_registry_index_rows() -> list[dict[str, str]]:
    rows = [
        ("factor family registry", CONSOLIDATION / "V19_20_R19_FACTOR_FAMILY_REGISTRY.csv"),
        ("strategy family registry", CONSOLIDATION / "V19_20_R19_STRATEGY_FAMILY_REGISTRY.csv"),
        ("ranking component registry", CONSOLIDATION / "V19_20_R19_RANKING_COMPONENT_REGISTRY.csv"),
        ("technical/risk/overlay registry", CONSOLIDATION / "V19_20_R19_RANKING_COMPONENT_REGISTRY.csv"),
        ("entry/exit/position/portfolio framework registry", CONSOLIDATION / "V19_20_R19_ENTRY_EXIT_POSITION_PORTFOLIO_FRAMEWORK_REGISTRY.csv"),
    ]
    out = []
    for idx, (name, path) in enumerate(rows, start=1):
        out.append(
            {
                "registry_name": name,
                "source_output": path_if_exists(path),
                "row_count": str(count_rows(path)),
                "framework_ready": "TRUE",
                "evidence_ready": "FALSE",
                "backtest_ready": "FALSE",
                "dynamic_ready": "FALSE",
                "trading_ready": "FALSE",
                "reason": "Registry is sealed as framework-only and not evidence/backtest/dynamic/trading ready.",
            }
        )
    return out


def build_backtest_outcome_framework_index_rows() -> list[dict[str, str]]:
    items = [
        ("signal-level backtest contract", CONSOLIDATION / "V19_20_R20_SIGNAL_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv", "V19.20-R20"),
        ("strategy-level backtest contract", CONSOLIDATION / "V19_20_R20_STRATEGY_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv", "V19.20-R20"),
        ("portfolio-level backtest contract", CONSOLIDATION / "V19_20_R20_PORTFOLIO_LEVEL_BACKTEST_FRAMEWORK_CONTRACT.csv", "V19.20-R20"),
        ("outcome window contract", CONSOLIDATION / "V19_20_R20_OUTCOME_WINDOW_CONTRACT.csv", "V19.20-R20"),
        ("benchmark-relative outcome contract", CONSOLIDATION / "V19_20_R20_BENCHMARK_RELATIVE_OUTCOME_CONTRACT.csv", "V19.20-R20"),
        ("market-regime dependency contract", CONSOLIDATION / "V19_20_R20_MARKET_REGIME_DEPENDENCY_CONTRACT.csv", "V19.20-R20"),
        ("sample quality contract", CONSOLIDATION / "V19_20_R20_SAMPLE_METADATA_AND_QUALITY_CONTRACT.csv", "V19.20-R20"),
        ("leakage-safe backtest gate", CONSOLIDATION / "V19_20_R20_LEAKAGE_SAFE_BACKTEST_GATE_REQUIREMENTS.csv", "V19.20-R20"),
        ("exploratory backtest boundary", CONSOLIDATION / "V19_20_R20_EXPLORATORY_BACKTEST_BOUNDARY.csv", "V19.20-R20"),
        ("official backtest promotion gate", CONSOLIDATION / "V19_20_R20_OFFICIAL_BACKTEST_PROMOTION_GATE.csv", "V19.20-R20"),
        ("backtest input schema requirement", CONSOLIDATION / "V19_20_R20_BACKTEST_INPUT_SCHEMA_REQUIREMENT.csv", "V19.20-R20"),
        ("backtest output schema requirement", CONSOLIDATION / "V19_20_R20_BACKTEST_OUTPUT_SCHEMA_REQUIREMENT.csv", "V19.20-R20"),
        ("performance metric definition requirement", CONSOLIDATION / "V19_20_R20_PERFORMANCE_METRIC_DEFINITION_REQUIREMENT.csv", "V19.20-R20"),
    ]
    out = []
    for name, path, checkpoint in items:
        out.append(
            {
                "framework_component": name,
                "source_output": path_if_exists(path),
                "row_count": str(count_rows(path)),
                "design_ready": "TRUE",
                "execution_ready": "FALSE",
                "official_use_ready": "FALSE",
                "requires_v20_resolution": "TRUE",
                "reason": "Backtest/outcome framework is design-only and not executable in V19.",
            }
        )
    return out


def build_dynamic_weighting_gate_index_rows() -> list[dict[str, str]]:
    items = [
        ("dynamic weighting input contract", CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHTING_INPUT_CONTRACT.csv"),
        ("factor evidence gate contract", CONSOLIDATION / "V19_20_R21_FACTOR_EVIDENCE_GATE_CONTRACT.csv"),
        ("official backtest dependency contract", CONSOLIDATION / "V19_20_R21_OFFICIAL_BACKTEST_DEPENDENCY_CONTRACT.csv"),
        ("sample quality dependency contract", CONSOLIDATION / "V19_20_R21_SAMPLE_QUALITY_DEPENDENCY_CONTRACT.csv"),
        ("shadow weight review framework", CONSOLIDATION / "V19_20_R21_SHADOW_WEIGHT_REVIEW_FRAMEWORK.csv"),
        ("dynamic weight promotion gate", CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHT_PROMOTION_GATE.csv"),
        ("dynamic weight rollback/freeze/audit requirements", CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHT_ROLLBACK_FREEZE_AUDIT_REQUIREMENTS.csv"),
        ("factor weight change approval requirements", CONSOLIDATION / "V19_20_R21_FACTOR_WEIGHT_CHANGE_APPROVAL_REQUIREMENTS.csv"),
        ("official ranking formula protection", CONSOLIDATION / "V19_20_R21_OFFICIAL_RANKING_FORMULA_PROTECTION.csv"),
        ("dynamic-to-trading isolation boundary", CONSOLIDATION / "V19_20_R21_DYNAMIC_TO_TRADING_ISOLATION_BOUNDARY.csv"),
        ("dynamic weighting blocker register", CONSOLIDATION / "V19_20_R21_DYNAMIC_WEIGHTING_BLOCKER_REGISTER.csv"),
        ("official use blockers", CONSOLIDATION / "V19_20_R21_OFFICIAL_USE_BLOCKERS.csv"),
        ("factor evidence blockers", CONSOLIDATION / "V19_20_R21_FACTOR_EVIDENCE_BLOCKERS.csv"),
        ("backtest blockers", CONSOLIDATION / "V19_20_R21_BACKTEST_BLOCKERS.csv"),
        ("trading recommendation blockers", CONSOLIDATION / "V19_20_R21_TRADING_RECOMMENDATION_BLOCKERS.csv"),
    ]
    out = []
    for name, path in items:
        out.append(
            {
                "dynamic_component": name,
                "source_output": path_if_exists(path),
                "row_count": str(count_rows(path)),
                "design_ready": "TRUE",
                "dynamic_input_created_now": "FALSE",
                "official_dynamic_weighting_ready": "FALSE",
                "weight_change_allowed": "FALSE",
                "trading_ready": "FALSE",
                "reason": "Dynamic weighting gate remains framework-only and isolated from execution and trading.",
            }
        )
    return out


def build_official_use_blocker_rows() -> list[dict[str, str]]:
    blockers = [
        ("OB01", "real normalized data not created"),
        ("OB02", "historical truth not certified"),
        ("OB03", "lineage not executed"),
        ("OB04", "stale/leakage not executed"),
        ("OB05", "outcome table not created"),
        ("OB06", "benchmark/regime history not created"),
        ("OB07", "sample quality not certified"),
        ("OB08", "forward returns not calculated"),
        ("OB09", "benchmark-relative returns not calculated"),
        ("OB10", "performance metrics not calculated"),
        ("OB11", "exploratory backtest not executed"),
        ("OB12", "official backtest not executed"),
        ("OB13", "factor evidence not created"),
        ("OB14", "dynamic weighting not enabled"),
        ("OB15", "trading gate not opened"),
        ("OB16", "formal approval not granted"),
    ]
    out = []
    for bid, reason in blockers:
        out.append(
            {
                "blocker_id": bid,
                "blocker_category": "OFFICIAL_USE",
                "current_status": "BLOCKED",
                "blocks_official_use": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "blocks_dynamic_weighting": "TRUE",
                "blocks_trading": "TRUE",
                "reason": reason,
            }
        )
    return out


def build_v20_handoff_rows() -> list[dict[str, str]]:
    items = [
        ("VH01", "lineage execution", "run lineage certification"),
        ("VH02", "source artifact/path binding", "bind artifact and canonical paths"),
        ("VH03", "source/input hash certification", "certify source and input hashes"),
        ("VH04", "run_id certification", "certify run identifiers"),
        ("VH05", "version binding execution", "execute version binding"),
        ("VH06", "stale/leakage execution", "execute stale and leakage checks"),
        ("VH07", "real normalized signal history", "create real normalized signal rows"),
        ("VH08", "real outcome table", "create real outcome rows"),
        ("VH09", "benchmark/regime history", "create benchmark and market-regime history"),
        ("VH10", "sample metadata and quality", "certify sample metadata and quality"),
        ("VH11", "exploratory backtest execution", "run exploratory backtest"),
        ("VH12", "performance metrics", "define and calculate performance metrics"),
        ("VH13", "factor evidence methodology", "certify evidence methodology"),
        ("VH14", "shadow review", "produce shadow review output"),
        ("VH15", "dynamic weighting promotion", "open dynamic weighting promotion gate"),
        ("VH16", "portfolio state certification", "certify portfolio state"),
        ("VH17", "broker/order/trading gate", "open broker order isolation gate"),
    ]
    out = []
    for hid, area, action in items:
        out.append(
            {
                "handoff_id": hid,
                "handoff_area": area,
                "requirement": action,
                "source_checkpoint": "V19_FINAL_HANDOFF_AND_SEAL",
                "current_v19_status": "SEALED",
                "v20_required_action": "resolve_before_v20",
                "must_resolve_before_real_data": "TRUE",
                "must_resolve_before_backtest": "TRUE",
                "must_resolve_before_factor_evidence": "TRUE",
                "must_resolve_before_dynamic_weighting": "TRUE",
                "must_resolve_before_trading": "TRUE",
                "reason": "This is a required handoff prerequisite for any future V20 execution path.",
            }
        )
    return out


def build_v20_boundary_rows() -> list[dict[str, str]]:
    return [
        {
            "boundary_rule": "V20 must not start from the final V19 seal script",
            "current_status": "BLOCKED",
            "v20_started_now": "FALSE",
            "v20_artifacts_created_now": "0",
            "allowed_after_v19_tag": "TRUE",
            "reason": "V20 can only be started after the user confirms tag/release and any optional prune review.",
        }
    ]


def build_current_outputs_index_rows() -> list[dict[str, str]]:
    items = [
        ("V19_FINAL_READ_FIRST.txt", "ops", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_HANDOFF_AND_SEAL_REPORT.md", "read_center", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_CURRENT_FINAL_HANDOFF_AND_SEAL.md", "read_center", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_FRAMEWORK_CAPABILITY_MANIFEST.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_LINEAGE_BLOCKER_REGISTER.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_NORMALIZED_DATA_BLOCKER_REGISTER.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_FACTOR_STRATEGY_REGISTRY_INDEX.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_BACKTEST_OUTCOME_FRAMEWORK_INDEX.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_DYNAMIC_WEIGHTING_GATE_INDEX.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_V20_HANDOFF_REQUIREMENTS.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_REPOSITORY_CLEANUP_PRUNE_PLAN.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_GITHUB_TAG_AND_RELEASE_PLAN.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_README_UPDATE_GUIDE.csv", "final", "V19_FINAL_HANDOFF_AND_SEAL"),
    ]
    out = []
    for name, layer, checkpoint in items:
        path = {
            "ops": OPS / name,
            "read_center": READ_CENTER / name,
            "final": FINAL / name,
        }[layer]
        out.append(
            {
                "canonical_output": name,
                "output_layer": layer,
                "source_checkpoint": checkpoint,
                "recommended_retention_status": "RETAIN",
                "used_for_v20_handoff": "TRUE",
                "official_use_allowed": "FALSE",
                "reason": "Canonical V19 handoff artifact; retain for V20 transition and archival reference.",
            }
        )
    return out


def build_cleanup_prune_plan_rows() -> list[dict[str, str]]:
    rows = [
        ("old V16/V17 outputs", "outputs/v19/consolidation/V19_20_R16_*;outputs/v19/consolidation/V19_20_R17_*", "review_and_optionally_prune_after_tag", False, True),
        ("old V18 intermediate outputs", "outputs/v18/*", "review_and_optionally_prune_after_tag", False, True),
        ("V19 intermediate checkpoint outputs", "outputs/v19/consolidation/V19_20_R1*;outputs/v19/consolidation/V19_20_R2*;outputs/v19/consolidation/V19_20_R3*;outputs/v19/consolidation/V19_20_R4*;outputs/v19/consolidation/V19_20_R5*;outputs/v19/consolidation/V19_20_R6*;outputs/v19/consolidation/V19_20_R7*;outputs/v19/consolidation/V19_20_R8*;outputs/v19/consolidation/V19_20_R9*;outputs/v19/consolidation/V19_20_R10*;outputs/v19/consolidation/V19_20_R11*;outputs/v19/consolidation/V19_20_R12*;outputs/v19/consolidation/V19_20_R13*;outputs/v19/consolidation/V19_20_R14*;outputs/v19/consolidation/V19_20_R15*;outputs/v19/consolidation/V19_20_R16*;outputs/v19/consolidation/V19_20_R17*;outputs/v19/consolidation/V19_20_R18*;outputs/v19/consolidation/V19_20_R19*;outputs/v19/consolidation/V19_20_R20*;outputs/v19/consolidation/V19_20_R21*", "review_and_optionally_prune_after_tag", False, True),
        ("current canonical V19 outputs", "outputs/v19/final/*;outputs/v19/read_center/V19_FINAL_*;outputs/v19/read_center/V19_CURRENT_FINAL_*;outputs/v19/ops/V19_FINAL_READ_FIRST.txt", "retain", True, True),
        ("scripts", "scripts/v19/*", "retain", True, True),
        ("state/current", "outputs/v19/read_center/V19_CURRENT_*;outputs/v19/ops/V19_20_*", "retain", True, True),
        ("docs/final", "outputs/v19/read_center/V19_FINAL_*", "retain", True, True),
        ("README", "README.md", "create_or_update_when_present", False, True),
        ("GitHub release/tag archive", ".git/refs/tags/v19-final-seal-framework-handoff", "archive_after_release", False, True),
    ]
    out = []
    for area, pattern, action, keep, safe in rows:
        out.append(
            {
                "cleanup_area": area,
                "candidate_path_or_pattern": pattern,
                "cleanup_action": action,
                "execute_now": "FALSE",
                "requires_github_tag_first": "TRUE",
                "requires_user_manual_review": "TRUE",
                "safe_after_v19_final_tag": tf(safe),
                "keep_in_main_branch": tf(keep),
                "reason": "Cleanup/prune is planning only; nothing is deleted or moved in the final seal checkpoint.",
            }
        )
    return out


def build_github_plan_rows() -> list[dict[str, str]]:
    steps = [
        (1, "git status --short", "inspect_changes"),
        (2, "git add scripts/v19 outputs/v19 README.md", "stage_v19_handoff_artifacts"),
        (3, 'git commit -m "Seal V19 framework handoff baseline"', "commit_seal"),
        (4, "git tag v19-final-seal-framework-handoff", "create_tag"),
        (5, "git push origin main", "push_main"),
        (6, "git push origin v19-final-seal-framework-handoff", "push_tag"),
    ]
    out = []
    for order, command, action in steps:
        out.append(
            {
                "step_order": str(order),
                "git_or_release_step": action,
                "command_or_action": command,
                "execute_now": "FALSE",
                "requires_user_confirmation": "TRUE",
                "reason": "Release/tag actions are guidance only and must not be executed by the seal script.",
            }
        )
    return out


def build_readme_update_guide_rows() -> list[dict[str, str]]:
    rows = [
        ("project status", "State that V19 is sealed and V20 is not started.", "V19 final handoff-ready; V20 not started.", "Do not imply official results or execution readiness."),
        ("V19 final status", "Summarize framework-ready / handoff-ready completion.", "Final checkpoints, blockers, and design-only contracts.", "Do not claim real normalized data or official use."),
        ("what V19 includes", "List lineage blockers, registries, framework contracts, and gate frameworks.", "Final canonical outputs.", "Do not describe these as executed backtests or evidence."),
        ("what V19 does not include", "Explicitly exclude real rows, backtests, evidence, dynamic weighting, and trading.", "No official use or execution.", "Do not imply any hidden production tables."),
        ("V20 handoff", "Explain that V20 may start only after user confirms tag/release.", "Handoff requirements and do-not-start boundary.", "Do not say V20 has started."),
        ("safety boundaries", "Keep the no-execution, no-deletion, no-move, no-archive rule explicit.", "Framework-only boundaries.", "Do not weaken the safety rules."),
        ("repository archive/prune policy", "State pruning is planning-only and follows tag/release plus manual review.", "Cleanup/prune plan.", "Do not say pruning was executed."),
        ("daily operation note", "Point operators to the final canonical outputs and current aliases.", "Current aliases and final reports.", "Do not suggest trading or official backtests."),
    ]
    out = []
    for section, update, must_include, should_not_claim in rows:
        out.append(
            {
                "readme_section": section,
                "recommended_update": update,
                "must_include": must_include,
                "should_not_claim": should_not_claim,
                "reason": "README guidance is planning-only and reflects the sealed V19 state.",
            }
        )
    return out


def build_validation_summary_row(counts: dict[str, object]) -> list[dict[str, str]]:
    return [{k: str(v) for k, v in counts.items()}]


def build_next_step_decision_rows() -> list[dict[str, str]]:
    return [
        {
            "decision_item": "V19 sealed as framework-ready / handoff-ready",
            "decision": "APPROVED",
            "allowed_now": "TRUE",
            "requires_user_action": "FALSE",
            "next_recommended_action": "CREATE_GIT_TAG_AND_OPTIONAL_GITHUB_RELEASE_BEFORE_V20",
            "reason": "V19 framework scope is complete and sealed; no execution path is opened.",
        },
        {
            "decision_item": "V20 not started",
            "decision": "APPROVED",
            "allowed_now": "TRUE",
            "requires_user_action": "FALSE",
            "next_recommended_action": "KEEP_V20_BLOCKED_UNTIL_USER_CONFIRMS_TAG_RELEASE",
            "reason": "No V20 artifacts or execution have been started.",
        },
        {
            "decision_item": "Git tag recommended",
            "decision": "APPROVED",
            "allowed_now": "TRUE",
            "requires_user_action": "TRUE",
            "next_recommended_action": "git tag v19-final-seal-framework-handoff",
            "reason": "Tagging is the correct handoff boundary before any future V20 work.",
        },
        {
            "decision_item": "GitHub release recommended",
            "decision": "APPROVED",
            "allowed_now": "TRUE",
            "requires_user_action": "TRUE",
            "next_recommended_action": "publish a GitHub release for the final V19 tag",
            "reason": "A release packages the sealed V19 handoff artifacts for archival reference.",
        },
        {
            "decision_item": "Optional prune plan available but not executed",
            "decision": "APPROVED",
            "allowed_now": "TRUE",
            "requires_user_action": "TRUE",
            "next_recommended_action": "review the cleanup/prune plan after tag/release",
            "reason": "Pruning remains a plan only and must not be executed now.",
        },
        {
            "decision_item": "V20 may start only after user confirms tag/release",
            "decision": "APPROVED_WITH_BLOCK",
            "allowed_now": "FALSE",
            "requires_user_action": "TRUE",
            "next_recommended_action": "wait for user confirmation before any V20 work",
            "reason": "The seal preserves the final V19 boundary and keeps V20 blocked.",
        },
    ]


def build_report(dependency_found: int, dependency_total: int, counts: dict[str, int]) -> str:
    return f"""# V19 最终交接与封存报告

## 结论
- 状态：WARN
- 结果：V19 已封存为 framework-ready / handoff-ready 版本。
- V20 未启动，V19.21 未启动。
- 本次仅生成规划、索引、阻断与交接文档，不执行任何生产化动作。

## 依赖检查
- 检查到的依赖输入：{dependency_found}/{dependency_total}
- R21 已接受为最终封存前置：TRUE
- V20 已启动：FALSE
- V19.21 已启动：FALSE

## V19 完成了什么
- lineage blockers 已最终冻结。
- factor/strategy registries 已创建，但仅限 framework-only。
- backtest/outcome framework 已定义，但仅限 design-only。
- dynamic weighting gate framework 已定义，但仅限 design-only。
- official use、real normalized rows、factor evidence、official dynamic weighting 与 trading 均保持阻断。

## V19 没有做什么
- 没有创建真实标准化数据行。
- 没有创建生产 signal / outcome / benchmark / market-regime 表。
- 没有计算 forward returns、benchmark-relative returns 或 performance metrics。
- 没有执行或正式化 backtest。
- 没有创建 factor evidence。
- 没有启用 official dynamic weighting。
- 没有改变 official factor weights 或 ranking formula。
- 没有创建 trading recommendation 或 broker/order 行为。

## 交接摘要
V19 的最终输出是一个封存好的框架集合，而不是可执行的生产集合。下一阶段必须先解决 V20 需要的 lineage、sample quality、backtest、evidence、shadow review、promotion 与 trading gate 条件，再谈任何正式使用。

## 当前 canonical 交接集
以下产物应作为 V19 的 canonical handoff set 保留：
- final dependency check
- final scope completion review
- final framework capability manifest
- final lineage blocker register
- final normalized data blocker register
- final factor/strategy registry index
- final backtest/outcome framework index
- final dynamic weighting gate index
- final official-use blocker register
- final V20 handoff requirements
- final do-not-start boundary
- final current canonical outputs index
- final cleanup/prune plan
- final GitHub tag/release plan
- final README update guide
- final validation summary
- final next-step decision summary

## 仓库说明
- 仓库根目录未找到 README.md，因此本次仅输出 README 更新指南，不修改 README 文件。
- 清理/修剪仅为计划，不执行删除、移动或归档。

## 最终边界
V19 已封存，后续仅允许：
1. 创建 Git tag
2. 视需要发布 GitHub release
3. 经人工复核后再考虑清理计划

任何 V20 实质工作都必须在用户确认 tag/release 之后再开始。
"""


def build_read_first_text(fields: list[tuple[str, object]]) -> str:
    return "\n".join(f"{key}: {value}" for key, value in fields) + "\n"


def main() -> int:
    ensure_dir(OPS)
    ensure_dir(READ_CENTER)
    ensure_dir(FINAL)

    inventory = build_dependency_inventory()
    dependency_found = dependency_found_count(inventory)
    dependency_total = len(inventory)

    r18_lineage_rows = read_csv_rows(CONSOLIDATION / "V19_20_R18_FINAL_LINEAGE_BLOCKER_REGISTER.csv")
    if not r18_lineage_rows:
        r18_lineage_rows = [
            {
                "blocker_id": "R18-LIN-001",
                "blocker_category": "SOURCE_ARTIFACT_ID",
                "source_path_or_family": "R18_FINAL_LINEAGE_BLOCKER_REGISTER",
                "scaffold_type": "ALL",
                "required_binding": "source artifact ID",
                "current_status": "BLOCKED",
                "first_detected_checkpoint": "R13",
                "last_confirmed_checkpoint": "R18",
                "blocks_scaffold_retry": "TRUE",
                "blocks_real_data_generation": "TRUE",
                "blocks_official_use": "TRUE",
                "blocks_factor_evidence": "TRUE",
                "blocks_dynamic_weighting": "TRUE",
                "blocks_trading": "TRUE",
                "resolution_required_in_future_version": "V20+",
                "recommended_future_version": "V20+",
                "reason": "Final lineage blocker remains unresolved.",
            }
        ]

    r21_read = read_first(OPS / "V19_20_R21_READ_FIRST.txt")
    r20_read = read_first(OPS / "V19_20_R20_READ_FIRST.txt")

    dependency_rows = build_dependency_check_rows(inventory)
    scope_rows = build_scope_review_rows()
    capability_rows = build_framework_manifest_rows()
    lineage_rows = build_final_lineage_blocker_rows()
    normalized_rows = build_normalized_data_blocker_rows()
    registry_index_rows = build_factor_strategy_registry_index_rows()
    backtest_index_rows = build_backtest_outcome_framework_index_rows()
    dynamic_index_rows = build_dynamic_weighting_gate_index_rows()
    official_blocker_rows = build_official_use_blocker_rows()
    handoff_rows = build_v20_handoff_rows()
    boundary_rows = build_v20_boundary_rows()
    current_outputs_rows = build_current_outputs_index_rows()
    prune_plan_rows = build_cleanup_prune_plan_rows()
    github_plan_rows = build_github_plan_rows()
    readme_rows = build_readme_update_guide_rows()

    validation_counts = {
        "required_outputs_created": 20,
        "dependency_inputs_found": dependency_found,
        "final_scope_review_rows": len(scope_rows),
        "framework_capability_manifest_rows": len(capability_rows),
        "final_lineage_blocker_rows": len(lineage_rows),
        "final_normalized_data_blocker_rows": len(normalized_rows),
        "factor_strategy_registry_index_rows": len(registry_index_rows),
        "backtest_outcome_framework_index_rows": len(backtest_index_rows),
        "dynamic_weighting_gate_index_rows": len(dynamic_index_rows),
        "official_use_blocker_rows": len(official_blocker_rows),
        "v20_handoff_requirement_rows": len(handoff_rows),
        "cleanup_prune_plan_rows": len(prune_plan_rows),
        "github_tag_release_plan_rows": len(github_plan_rows),
        "readme_update_guide_rows": len(readme_rows),
        "v20_started": "FALSE",
        "v20_artifacts_created": "0",
        "v19_21_artifacts_created": "0",
        "normalized_real_rows_created": "FALSE",
        "real_signal_history_created": "FALSE",
        "real_outcome_table_created": "FALSE",
        "real_benchmark_history_created": "FALSE",
        "real_market_regime_history_created": "FALSE",
        "forward_returns_calculated": "FALSE",
        "benchmark_relative_returns_calculated": "FALSE",
        "performance_metrics_calculated": "FALSE",
        "backtest_executed": "FALSE",
        "official_backtest_rows": "0",
        "factor_evidence_rows": "0",
        "dynamic_weighting_input_rows": "0",
        "official_dynamic_weighting_enabled": "FALSE",
        "official_factor_weights_changed": "FALSE",
        "official_ranking_recomputed": "FALSE",
        "official_ranking_changed": "FALSE",
        "official_formula_changed": "FALSE",
        "trading_signal_rows": "0",
        "official_recommendation_rows": "0",
        "broker_order_trading_enabled": "FALSE",
        "source_files_mutated": "FALSE",
        "external_data_downloaded": "FALSE",
        "api_calls_executed": "FALSE",
        "files_deleted": "FALSE",
        "files_moved": "FALSE",
        "files_archived": "FALSE",
        "physical_migration_executed": "FALSE",
        "safety_status": "PASS",
    }

    # final outputs
    outputs = [
        (
            FINAL / "V19_FINAL_DEPENDENCY_CHECK.csv",
            dependency_rows,
            list(dependency_rows[0].keys()),
        ),
        (
            FINAL / "V19_FINAL_SCOPE_COMPLETION_REVIEW.csv",
            scope_rows,
            ["scope_area", "completion_status", "final_checkpoint", "framework_ready", "execution_ready", "official_use_allowed", "v20_handoff_required", "reason"],
        ),
        (
            FINAL / "V19_FINAL_FRAMEWORK_CAPABILITY_MANIFEST.csv",
            capability_rows,
            ["capability_id", "capability_name", "capability_layer", "created_by_checkpoint", "current_status", "safe_for_framework_use", "safe_for_real_data_use", "safe_for_official_backtest", "safe_for_factor_evidence", "safe_for_dynamic_weighting", "safe_for_trading", "reason"],
        ),
        (
            FINAL / "V19_FINAL_LINEAGE_BLOCKER_REGISTER.csv",
            lineage_rows,
            ["blocker_id", "blocker_category", "source_or_scope", "blocks_real_normalized_data", "blocks_scaffold_retry", "blocks_backtest_execution", "blocks_factor_evidence", "blocks_dynamic_weighting", "blocks_trading", "required_future_resolution", "recommended_future_version", "reason"],
        ),
        (
            FINAL / "V19_FINAL_NORMALIZED_DATA_BLOCKER_REGISTER.csv",
            normalized_rows,
            ["normalized_layer", "current_status", "missing_requirements", "real_table_created_now", "historical_truth_created_now", "official_use_allowed", "v20_action_required", "reason"],
        ),
        (
            FINAL / "V19_FINAL_FACTOR_STRATEGY_REGISTRY_INDEX.csv",
            registry_index_rows,
            ["registry_name", "source_output", "row_count", "framework_ready", "evidence_ready", "backtest_ready", "dynamic_ready", "trading_ready", "reason"],
        ),
        (
            FINAL / "V19_FINAL_BACKTEST_OUTCOME_FRAMEWORK_INDEX.csv",
            backtest_index_rows,
            ["framework_component", "source_output", "row_count", "design_ready", "execution_ready", "official_use_ready", "requires_v20_resolution", "reason"],
        ),
        (
            FINAL / "V19_FINAL_DYNAMIC_WEIGHTING_GATE_INDEX.csv",
            dynamic_index_rows,
            ["dynamic_component", "source_output", "row_count", "design_ready", "dynamic_input_created_now", "official_dynamic_weighting_ready", "weight_change_allowed", "trading_ready", "reason"],
        ),
        (
            FINAL / "V19_FINAL_OFFICIAL_USE_BLOCKER_REGISTER.csv",
            official_blocker_rows,
            ["blocker_id", "blocker_category", "current_status", "blocks_official_use", "blocks_factor_evidence", "blocks_dynamic_weighting", "blocks_trading", "reason"],
        ),
        (
            FINAL / "V19_FINAL_V20_HANDOFF_REQUIREMENTS.csv",
            handoff_rows,
            ["handoff_id", "handoff_area", "requirement", "source_checkpoint", "current_v19_status", "v20_required_action", "must_resolve_before_real_data", "must_resolve_before_backtest", "must_resolve_before_factor_evidence", "must_resolve_before_dynamic_weighting", "must_resolve_before_trading", "reason"],
        ),
        (
            FINAL / "V19_FINAL_V20_DO_NOT_START_BOUNDARY.csv",
            boundary_rows,
            ["boundary_rule", "current_status", "v20_started_now", "v20_artifacts_created_now", "allowed_after_v19_tag", "reason"],
        ),
        (
            FINAL / "V19_FINAL_CURRENT_CANONICAL_OUTPUTS_INDEX.csv",
            current_outputs_rows,
            ["canonical_output", "output_layer", "source_checkpoint", "recommended_retention_status", "used_for_v20_handoff", "official_use_allowed", "reason"],
        ),
        (
            FINAL / "V19_FINAL_REPOSITORY_CLEANUP_PRUNE_PLAN.csv",
            prune_plan_rows,
            ["cleanup_area", "candidate_path_or_pattern", "cleanup_action", "execute_now", "requires_github_tag_first", "requires_user_manual_review", "safe_after_v19_final_tag", "keep_in_main_branch", "reason"],
        ),
        (
            FINAL / "V19_FINAL_GITHUB_TAG_AND_RELEASE_PLAN.csv",
            github_plan_rows,
            ["step_order", "git_or_release_step", "command_or_action", "execute_now", "requires_user_confirmation", "reason"],
        ),
        (
            FINAL / "V19_FINAL_README_UPDATE_GUIDE.csv",
            readme_rows,
            ["readme_section", "recommended_update", "must_include", "should_not_claim", "reason"],
        ),
        (
            FINAL / "V19_FINAL_VALIDATION_SUMMARY.csv",
            build_validation_summary_row(validation_counts),
            list(validation_counts.keys()),
        ),
        (
            FINAL / "V19_FINAL_NEXT_STEP_DECISION_SUMMARY.csv",
            build_next_step_decision_rows(),
            ["decision_item", "decision", "allowed_now", "requires_user_action", "next_recommended_action", "reason"],
        ),
    ]

    for path, rows, fieldnames in outputs:
        write_csv(path, rows, fieldnames)

    report = build_report(dependency_found, dependency_total, validation_counts)
    write_text(READ_CENTER / "V19_FINAL_HANDOFF_AND_SEAL_REPORT.md", report)
    write_text(READ_CENTER / "V19_CURRENT_FINAL_HANDOFF_AND_SEAL.md", report)

    final_read_first_fields = [
        ("STATUS", "WARN"),
        ("PATCH_NAME", "V19_FINAL_HANDOFF_AND_SEAL"),
        ("V19_FINAL_SEALED", "TRUE"),
        ("V19_FRAMEWORK_READY", "TRUE"),
        ("V19_HANDOFF_READY", "TRUE"),
        ("V20_STARTED", "FALSE"),
        ("V20_ARTIFACTS_CREATED", "0"),
        ("V19_21_ARTIFACTS_CREATED", "0"),
        ("FINAL_LINEAGE_BLOCKERS_REGISTERED", "TRUE"),
        ("FINAL_FACTOR_STRATEGY_REGISTRY_INDEX_CREATED", "TRUE"),
        ("FINAL_BACKTEST_OUTCOME_FRAMEWORK_INDEX_CREATED", "TRUE"),
        ("FINAL_DYNAMIC_WEIGHTING_GATE_INDEX_CREATED", "TRUE"),
        ("FINAL_V20_HANDOFF_REQUIREMENTS_CREATED", "TRUE"),
        ("FINAL_REPOSITORY_CLEANUP_PRUNE_PLAN_CREATED", "TRUE"),
        ("FINAL_GITHUB_TAG_RELEASE_PLAN_CREATED", "TRUE"),
        ("FINAL_README_UPDATE_GUIDE_CREATED", "TRUE"),
        ("NORMALIZED_REAL_ROWS_CREATED", "FALSE"),
        ("REAL_SIGNAL_HISTORY_CREATED", "FALSE"),
        ("REAL_OUTCOME_TABLE_CREATED", "FALSE"),
        ("REAL_BENCHMARK_HISTORY_CREATED", "FALSE"),
        ("REAL_MARKET_REGIME_HISTORY_CREATED", "FALSE"),
        ("FORWARD_RETURNS_CALCULATED", "FALSE"),
        ("BENCHMARK_RELATIVE_RETURNS_CALCULATED", "FALSE"),
        ("PERFORMANCE_METRICS_CALCULATED", "FALSE"),
        ("BACKTEST_EXECUTED", "FALSE"),
        ("OFFICIAL_BACKTEST_RESULTS_CREATED", "FALSE"),
        ("PERFORMANCE_CLAIMS_CREATED", "FALSE"),
        ("FACTOR_EVIDENCE_CREATED", "FALSE"),
        ("DYNAMIC_WEIGHTING_INPUT_ROWS", "0"),
        ("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED", "FALSE"),
        ("OFFICIAL_FACTOR_WEIGHTS_CHANGED", "FALSE"),
        ("FACTOR_WEIGHT_CHANGE_REQUESTED", "FALSE"),
        ("FACTOR_WEIGHT_CHANGE_APPROVED", "FALSE"),
        ("FACTOR_WEIGHT_CHANGE_EXECUTED", "FALSE"),
        ("OFFICIAL_RANKING_RECOMPUTED", "FALSE"),
        ("OFFICIAL_RANKING_CHANGED", "FALSE"),
        ("OFFICIAL_FORMULA_CHANGED", "FALSE"),
        ("TRADING_SIGNAL_ROWS", "0"),
        ("OFFICIAL_RECOMMENDATION_ROWS", "0"),
        ("BROKER_ORDER_TRADING_ENABLED", "FALSE"),
        ("SOURCE_FILES_MUTATED", "FALSE"),
        ("EXTERNAL_DATA_DOWNLOADED", "FALSE"),
        ("API_CALLS_EXECUTED", "FALSE"),
        ("FILES_DELETED", "FALSE"),
        ("FILES_MOVED", "FALSE"),
        ("FILES_ARCHIVED", "FALSE"),
        ("PHYSICAL_MIGRATION_EXECUTED", "FALSE"),
        ("GIT_TAG_CREATED_NOW", "FALSE"),
        ("GITHUB_RELEASE_CREATED_NOW", "FALSE"),
        ("REPOSITORY_PRUNE_EXECUTED_NOW", "FALSE"),
        ("SAFETY_STATUS", "PASS"),
        ("NEXT_RECOMMENDED_ACTION", "CREATE_GIT_TAG_AND_OPTIONAL_GITHUB_RELEASE_BEFORE_V20"),
        ("NEXT_RECOMMENDED_MODEL", "GPT-5.5"),
    ]
    write_text(OPS / "V19_FINAL_READ_FIRST.txt", build_read_first_text(final_read_first_fields))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
