from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R14_NORMALIZATION_BLOCKER_RESOLUTION_PLAN"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R14_NORMALIZATION_BLOCKER_RESOLUTION_PLAN"
NEXT_INTERNAL_STEP = "V19.20-R15_NORMALIZED_SCAFFOLD_DRY_RUN_RETRY_OR_BLOCKER_REVIEW"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"
CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    *[f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt" for i in range(1, 14)],
    "outputs/v19/consolidation/V19_20_R13_MAPPING_READINESS_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R13_SELECTED_SOURCE_MAPPING_SCOPE.csv",
    "outputs/v19/consolidation/V19_20_R13_NORMALIZED_PIT_RUN_HASH_BINDING_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R13_NORMALIZED_VERSION_BINDING_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R13_NORMALIZED_STALE_DATA_CHECK_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R13_NORMALIZED_LEAKAGE_CHECK_REVIEW.csv",
    "outputs/v19/consolidation/V19_20_R13_REAL_DATA_PROMOTION_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R13_OFFICIAL_RESULT_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R13_DYNAMIC_ADJUSTMENT_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R13_MISSING_INPUTS_FOR_NORMALIZED_SCAFFOLD.csv",
    "outputs/v19/consolidation/V19_20_R13_DRY_RUN_VALIDATION_SUMMARY.csv",
    "outputs/v19/consolidation/V19_20_R12_SIGNAL_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_OUTCOME_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_BENCHMARK_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_MARKET_REGIME_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_SAMPLE_METADATA_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_PIT_RUN_HASH_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_VERSION_BINDING_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_STALE_DATA_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_LEAKAGE_CHECK_FIELD_MAPPING_PLAN.csv",
    "outputs/v19/consolidation/V19_20_R12_FIELD_DERIVATION_POLICY.csv",
    "outputs/v19/consolidation/V19_20_R12_NORMALIZATION_BLOCKERS.csv",
    "outputs/v19/consolidation/V19_20_R12_MINIMUM_R13_UNBLOCK_CRITERIA.csv",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R14_BLOCKER_RESOLUTION_PLAN.csv",
    "inventory": f"{CONSOLIDATION_DIR}/V19_20_R14_R13_BLOCKER_INVENTORY.csv",
    "missing": f"{CONSOLIDATION_DIR}/V19_20_R14_MISSING_INPUT_RESOLUTION_MATRIX.csv",
    "alias": f"{CONSOLIDATION_DIR}/V19_20_R14_FIELD_ALIAS_RESOLUTION_PLAN.csv",
    "source": f"{CONSOLIDATION_DIR}/V19_20_R14_SOURCE_PATH_BINDING_PLAN.csv",
    "hash": f"{CONSOLIDATION_DIR}/V19_20_R14_READ_ONLY_HASH_BINDING_PLAN.csv",
    "runid": f"{CONSOLIDATION_DIR}/V19_20_R14_RUN_ID_DESIGN_PLAN.csv",
    "version": f"{CONSOLIDATION_DIR}/V19_20_R14_VERSION_BINDING_RESOLUTION_PLAN.csv",
    "stale": f"{CONSOLIDATION_DIR}/V19_20_R14_STALE_DATA_RULE_RESOLUTION_PLAN.csv",
    "leakage": f"{CONSOLIDATION_DIR}/V19_20_R14_LEAKAGE_RULE_RESOLUTION_PLAN.csv",
    "unresolved": f"{CONSOLIDATION_DIR}/V19_20_R14_UNRESOLVED_BLOCKERS_REGISTER.csv",
    "r15": f"{CONSOLIDATION_DIR}/V19_20_R14_MINIMUM_R15_UNBLOCK_CRITERIA.csv",
    "official": f"{CONSOLIDATION_DIR}/V19_20_R14_OFFICIAL_RESULT_REMAINING_BLOCKERS.csv",
    "dynamic": f"{CONSOLIDATION_DIR}/V19_20_R14_DYNAMIC_ADJUSTMENT_REMAINING_BLOCKERS.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R14_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R14_NORMALIZATION_BLOCKER_RESOLUTION_PLAN_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_NORMALIZATION_BLOCKER_RESOLUTION_PLAN.md",
    "read_first": f"{OPS_DIR}/V19_20_R14_READ_FIRST.txt",
}


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({field: row.get(field, "") for field in fields})


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def read_kv(path: Path) -> dict[str, str]:
    out = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        return [], []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            r = csv.DictReader(f)
            return [dict(x) for x in r], list(r.fieldnames or [])
    except Exception:
        return [], []


def bool_s(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        p = root / item
        csv_rows, _ = read_csv_rows(p) if item.lower().endswith(".csv") else ([], [])
        rows.append({"input_path": item, "input_status": "OK" if p.exists() else "MISSING", "row_count_if_csv": len(csv_rows) if p.exists() and item.lower().endswith(".csv") else 0, "missing_is_blocking": "FALSE"})
    return rows


def r13_selected_r14(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R13_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [("V19_20_FOUND", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists())]
    checks.extend((f"V19_20_R{i}_FOUND", (root / f"outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt").exists()) for i in range(1, 14))
    checks.extend([("R13_SELECTED_R14", r13_selected_r14(root)), ("V20_NOT_STARTED", True), ("V19_CONTINUES", True), ("R14_PLANNING_ONLY", True), ("NO_NORMALIZED_ROWS", True), ("NO_SOURCE_MUTATION", True), ("NO_OFFICIAL_RESULTS", True), ("NO_DYNAMIC_WEIGHTING", True)])
    rows = []
    for check, ok in checks:
        rows.append({"check_id": check, "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED", "observed": bool_s(ok), "blocker_resolution_planning_only": "TRUE", "normalized_rows_created": "FALSE", "source_files_mutated": "FALSE", "official_results_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "reason": "R14 creates blocker-resolution plans only"})
    rows.append({"check_id": "INPUT_REFERENCE_SUMMARY", "check_status": "PASS", "observed": f"OK={sum(1 for r in inputs if r['input_status']=='OK')};MISSING={sum(1 for r in inputs if r['input_status']=='MISSING')}", "blocker_resolution_planning_only": "TRUE", "normalized_rows_created": "FALSE", "source_files_mutated": "FALSE", "official_results_created": "FALSE", "official_dynamic_weighting_enabled": "FALSE", "reason": "missing inputs are recorded, not fatal"})
    return rows


def classify_resolution(text: str) -> str:
    t = text.lower()
    if "ticker" in t or "date" in t or "field" in t:
        return "FIELD_ALIAS_SELECTION"
    if "path" in t or "source" in t:
        return "SOURCE_PATH_BINDING"
    if "hash" in t:
        return "READ_ONLY_HASH_PLAN"
    if "run_id" in t:
        return "RUN_ID_DESIGN"
    if "version" in t or "formula" in t or "weight" in t:
        return "VERSION_BINDING_DESIGN"
    if "stale" in t:
        return "STALE_DATA_RULE_DESIGN"
    if "leakage" in t or "snapshot" in t or "post-as-of" in t:
        return "LEAKAGE_RULE_DESIGN"
    return "REMAIN_BLOCKED"


def blocker_inventory(root: Path) -> list[dict[str, object]]:
    sources = [
        ("V19_20_R13_MISSING_INPUTS_FOR_NORMALIZED_SCAFFOLD.csv", "MISSING_INPUT"),
        ("V19_20_R13_NORMALIZED_PIT_RUN_HASH_BINDING_REVIEW.csv", "PIT_RUN_HASH"),
        ("V19_20_R13_NORMALIZED_VERSION_BINDING_REVIEW.csv", "VERSION_BINDING"),
        ("V19_20_R13_NORMALIZED_STALE_DATA_CHECK_REVIEW.csv", "STALE_DATA"),
        ("V19_20_R13_NORMALIZED_LEAKAGE_CHECK_REVIEW.csv", "LEAKAGE"),
        ("V19_20_R13_REAL_DATA_PROMOTION_BLOCKERS.csv", "REAL_DATA_PROMOTION"),
        ("V19_20_R13_OFFICIAL_RESULT_BLOCKERS.csv", "OFFICIAL_RESULT"),
        ("V19_20_R13_DYNAMIC_ADJUSTMENT_BLOCKERS.csv", "DYNAMIC_ADJUSTMENT"),
    ]
    rows = []
    idx = 1
    for filename, category in sources:
        in_rows, _ = read_csv_rows(root / CONSOLIDATION_DIR / filename)
        for row in in_rows:
            desc = row.get("missing_input") or row.get("binding_field") or row.get("version_field") or row.get("check_name") or row.get("blocker") or "unknown blocker"
            source = row.get("source_path_or_family") or row.get("source_category") or row.get("scaffold_type") or "GLOBAL"
            path = classify_resolution(desc)
            rows.append({"blocker_id": f"R14_BLOCKER_{idx:04d}", "blocker_source_file": filename, "blocker_category": category, "blocker_description": desc, "affected_scaffold_type": row.get("scaffold_type", "GLOBAL"), "affected_source_or_family": source, "blocks_normalized_scaffold": "TRUE", "blocks_real_data_promotion": "TRUE", "blocks_official_result": "TRUE", "blocks_dynamic_adjustment": "TRUE", "resolution_path_candidate": path, "resolution_possible_in_future": bool_s(path != "REMAIN_BLOCKED"), "resolution_allowed_now": "FALSE", "reason": "inventory only; no blocker resolution is executed in R14"})
            idx += 1
    return rows


def missing_resolution_rows() -> list[dict[str, object]]:
    items = [
        ("ticker", "SIGNAL", "field alias selection", "FIELD_ALIAS", True, True, False, False, False, False),
        ("as_of_date", "ALL", "field alias plus semantic date review", "FIELD_ALIAS", True, True, False, False, False, False),
        ("signal_date", "SIGNAL", "field alias or accepted date semantics", "FIELD_ALIAS", True, True, False, False, False, False),
        ("price_date", "OUTCOME/BENCHMARK", "field alias plus price-date semantic review", "FIELD_ALIAS", True, True, False, False, False, False),
        ("benchmark_id", "BENCHMARK", "explicit benchmark identifier selection", "FIELD_ALIAS", True, True, False, False, False, False),
        ("regime_id", "MARKET_REGIME", "explicit regime identifier selection", "FIELD_ALIAS", True, True, False, False, False, False),
        ("run_id", "ALL", "scaffold run_id design; source run_id remains missing if absent", "RUN_ID_DESIGN", False, False, False, True, False, False),
        ("source_hash", "ALL", "future read-only source artifact hash computation plan", "READ_ONLY_HASH", False, False, True, False, False, False),
        ("input_hash", "ALL", "future input hash from selected artifacts", "READ_ONLY_HASH", False, False, True, False, False, False),
        ("output_hash", "ALL", "future output hash after scaffold generation", "READ_ONLY_HASH", False, False, True, False, False, False),
        ("factor_registry_version", "SIGNAL", "version binding design", "VERSION_BINDING", False, False, False, False, True, False),
        ("strategy_registry_version", "SIGNAL", "version binding design", "VERSION_BINDING", False, False, False, False, True, False),
        ("formula_version", "SIGNAL", "version binding design", "VERSION_BINDING", False, False, False, False, True, False),
        ("weight_version", "SIGNAL", "version binding design", "VERSION_BINDING", False, False, False, False, True, False),
        ("source_policy_version", "ALL", "version binding design", "VERSION_BINDING", False, False, False, False, True, False),
        ("eligibility_rule_version", "ALL", "version binding design", "VERSION_BINDING", False, False, False, False, True, False),
        ("stale-data fields", "ALL", "stale-data rule design", "STALE_RULE", False, False, False, False, False, False),
        ("leakage-check fields", "ALL", "leakage-rule design", "LEAKAGE_RULE", False, False, False, False, False, False),
        ("benchmark window fields", "BENCHMARK", "future benchmark window design; no calculation now", "REMAIN_BLOCKED", False, False, False, False, False, True),
        ("outcome window fields", "OUTCOME", "future outcome window design; no returns now", "REMAIN_BLOCKED", False, False, False, False, False, True),
        ("sample metadata fields", "SAMPLE_METADATA", "future sample metadata computation design", "REMAIN_BLOCKED", False, False, False, False, False, True),
    ]
    rows = []
    for missing, scaffold, method, mtype, direct, alias, hashf, runid, version, real in items:
        rows.append({"missing_input": missing, "needed_for_scaffold_type": scaffold, "resolution_method_candidate": method, "resolution_method_type": mtype, "can_resolve_by_direct_field_selection": bool_s(direct), "can_resolve_by_field_alias": bool_s(alias), "can_resolve_by_read_only_hash_future": bool_s(hashf), "can_resolve_by_run_id_design": bool_s(runid), "can_resolve_by_version_binding_design": bool_s(version), "requires_real_data_generation": bool_s(real), "requires_external_download": "FALSE", "resolution_allowed_now": "FALSE", "future_stage_to_resolve": NEXT_INTERNAL_STEP, "reason": "R14 defines the resolution path only; execution remains blocked"})
    return rows


def alias_rows() -> list[dict[str, object]]:
    pairs = [
        ("ticker", "ticker;Ticker;symbol;Symbol", "FALSE"),
        ("date fields", "latest_price_date;price_date;date;as_of_date", "TRUE"),
        ("price fields", "latest_close;close;adj_close;adjusted_close", "TRUE"),
        ("rank fields", "rank;latest_rank", "TRUE"),
        ("score fields", "composite_candidate_score;factor_score;technical_score", "TRUE"),
        ("risk fields", "event_risk;risk_level;options_risk_level", "TRUE"),
    ]
    return [{"target_field": target, "alias_candidate": alias, "semantic_review_required": review, "safe_for_scaffold_future": "TRUE", "safe_for_official_use": "FALSE", "alias_applied_now": "FALSE", "reason": "alias plan only; no source files or normalized rows are changed"} for target, alias, review in pairs]


def source_path_rows() -> list[dict[str, object]]:
    items = ["source file path", "source family", "source version", "source stage", "source role", "source artifact id", "current alias source pointer", "original source path for current alias", "protected baseline pointer if relevant"]
    return [{"binding_item": item, "required_for_signal": "TRUE", "required_for_outcome": "TRUE", "required_for_benchmark": "TRUE", "required_for_regime": "TRUE", "required_for_sample_metadata": "TRUE", "binding_method_future": "bind explicit source metadata in scaffold/run manifest", "binding_applied_now": "FALSE", "blocks_scaffold_if_missing": "TRUE", "blocks_official_if_missing": "TRUE", "reason": "R14 designs path binding only"} for item in items]


def hash_rows() -> list[dict[str, object]]:
    items = ["compute source artifact hash read-only", "compute input hash from source artifacts", "compute output hash after generated scaffold output", "carry protected baseline hash", "recheck V18 protected hashes before cleanup/migration", "block promotion on hash mismatch", "store hash in run manifest"]
    return [{"hash_binding_item": item, "hash_algorithm": "SHA256", "required_for_scaffold": "TRUE", "required_for_official": "TRUE", "hash_computation_allowed_future": "TRUE", "hash_computed_now": "FALSE", "requires_source_mutation": "FALSE", "blocks_official_if_missing": "TRUE", "reason": "future read-only hash plan; no source hashes computed in R14"} for item in items]


def runid_rows() -> list[dict[str, object]]:
    items = [("deterministic run_id from stage_id + timestamp + mode", "scaffold generation"), ("separate source run_id vs normalization run_id", "all scaffold rows"), ("preserve original run_id if present", "legacy inputs"), ("mark missing source run_id as MISSING_SOURCE_RUN_ID", "legacy inputs"), ("do not infer certified historical run_id from filename", "all inputs"), ("allow scaffold-generation run_id for scaffold outputs only", "future scaffold outputs"), ("block official use if source run_id missing", "official gates")]
    return [{"run_id_rule": rule, "applies_to": applies, "allowed_for_scaffold_future": "TRUE", "allowed_for_official_use": "FALSE", "run_id_created_now": "FALSE", "reason": "run_id design only; no certified run IDs created in R14"} for rule, applies in items]


def version_rows() -> list[dict[str, object]]:
    fields = ["factor_registry_version", "strategy_registry_version", "formula_version", "weight_version", "source_policy_version", "eligibility_rule_version", "risk_policy_version", "market_regime_version", "data_trustworthiness_policy_version"]
    return [{"version_field": f, "resolution_method_candidate": "bind from explicit registry/stage metadata when available; otherwise mark blocked", "can_bind_from_existing_registry": bool_s("registry" in f), "can_bind_from_stage_metadata": "TRUE", "can_bind_from_read_first": "TRUE", "requires_manual_review": "TRUE", "inference_allowed_now": "FALSE", "blocks_scaffold_if_missing": "TRUE", "blocks_official_if_missing": "TRUE", "reason": "version inference cannot fabricate lineage"} for f in fields]


def stale_rows() -> list[dict[str, object]]:
    rules = [("latest price date alignment", "ticker;price_date"), ("benchmark price date alignment", "benchmark_id;price_date"), ("stale ticker detection", "ticker;price_date"), ("missing ticker handling", "ticker"), ("delisted ticker handling", "ticker;delisted_flag"), ("mixed-date ranking detection", "as_of_date;rank"), ("missing forward window handling", "forward_start;forward_end"), ("missing benchmark window handling", "benchmark_id;window"), ("stale source artifact handling", "source_hash;as_of_date")]
    return [{"stale_rule": r, "required_fields": f, "resolution_method_candidate": "map fields then execute future check in scaffold-only stage", "can_resolve_from_existing_fields": "PARTIAL_REVIEW_REQUIRED", "requires_future_price_window": bool_s("window" in f or "price" in f), "check_allowed_future": "TRUE", "check_executed_now": "FALSE", "blocks_scaffold_if_unresolved": "TRUE", "blocks_official_if_unresolved": "TRUE", "reason": "R14 does not execute stale-data checks"} for r, f in rules]


def leakage_rows() -> list[dict[str, object]]:
    rules = [("current alias used as source", "source_path;current_snapshot_used"), ("current snapshot field used for historical signal", "current_snapshot_used;as_of_date"), ("signal date after outcome start", "signal_date;forward_start"), ("signal date after benchmark start", "signal_date;benchmark_start"), ("post-as-of price used in signal", "as_of_date;price_date"), ("post-as-of benchmark data used in signal", "as_of_date;benchmark_date"), ("post-as-of event/regime data used in signal", "as_of_date;event_date"), ("formula/weight version after as_of_date", "formula_version;weight_version;as_of_date"), ("source artifact modified after as_of_date without timestamp certification", "source_hash;as_of_date"), ("manual override after as_of_date", "manual_override_date;as_of_date")]
    return [{"leakage_rule": r, "required_fields": f, "resolution_method_candidate": "map fields then execute future scaffold-only leakage review", "can_resolve_from_existing_fields": "PARTIAL_REVIEW_REQUIRED", "requires_future_outcome_or_benchmark_window": bool_s("forward" in f or "benchmark" in f), "check_allowed_future": "TRUE", "check_executed_now": "FALSE", "blocks_scaffold_if_unresolved": "TRUE", "blocks_official_if_unresolved": "TRUE", "reason": "R14 does not execute leakage checks"} for r, f in rules]


def unresolved_rows() -> list[dict[str, object]]:
    items = [("missing forward outcome window", "OUTCOME", "requires future outcome window design", "R15_OR_LATER", "TRUE", "TRUE", "TRUE"), ("missing benchmark window", "BENCHMARK", "requires future benchmark window design", "R15_OR_LATER", "TRUE", "TRUE", "TRUE"), ("missing real sample metadata", "SAMPLE_METADATA", "requires future sample computation", "R15_OR_LATER", "TRUE", "TRUE", "TRUE"), ("missing certified PIT lineage", "ALL", "requires formal lineage certification", "FUTURE_GATE", "TRUE", "TRUE", "TRUE"), ("missing source run_id in older artifacts", "ALL", "cannot be certified by filename", "FUTURE_GATE", "TRUE", "TRUE", "TRUE"), ("missing official version binding", "ALL", "requires explicit registry lineage", "FUTURE_GATE", "TRUE", "TRUE", "TRUE"), ("current snapshot only", "ALL", "cannot become historical truth", "REMAIN_BLOCKED", "TRUE", "TRUE", "TRUE"), ("no official gate review", "ALL", "promotion not approved", "FUTURE_GATE", "FALSE", "TRUE", "TRUE"), ("no real data promotion approval", "ALL", "R14 cannot promote real data", "FUTURE_GATE", "FALSE", "TRUE", "TRUE")]
    return [{"unresolved_blocker": a, "affected_scaffold_type": b, "why_unresolved": c, "required_future_stage": d, "blocks_normalized_scaffold": e, "blocks_official_result": f, "blocks_dynamic_adjustment": g} for a, b, c, d, e, f, g in items]


def r15_rows() -> list[dict[str, object]]:
    items = ["alias resolution plan accepted", "source path binding plan accepted", "read-only hash binding plan accepted", "scaffold run_id design accepted", "selected P0 local source categories frozen", "ticker mapping reviewed", "date mapping reviewed", "source hash strategy reviewed", "version binding strategy reviewed or blocked explicitly", "stale/leakage rule plans accepted", "unresolved blockers accepted", "all outputs remain scaffold-only", "no official-use flags enabled"]
    return [{"criterion_id": f"R15_CRITERION_{i:03d}", "criterion": item, "required_before_r15": "TRUE", "current_status": "RECORDED_FOR_REVIEW", "execution_allowed_now": "FALSE", "reason": "R15 may retry scaffold-only generation only after review"} for i, item in enumerate(items, 1)]


def blocker_rows(prefix: str, items: list[str]) -> list[dict[str, object]]:
    return [{"blocker_id": f"{prefix}_{i:03d}", "blocker": item, "active": "TRUE", "official_use_allowed": "FALSE", "reason": "carried forward by R14 planning-only boundary"} for i, item in enumerate(items, 1)]


def next_rows() -> list[dict[str, object]]:
    return [{"current_patch": PATCH_NAME, "status": STATUS, "next_internal_step": NEXT_INTERNAL_STEP, "r15_purpose": "Retry normalized scaffold-only generation using R14 resolution plans if safe; otherwise continue blocker review.", "v20_started": "FALSE", "v19_21_created": "FALSE", "official_outputs_created": "FALSE", "reason": "R14 produces plans only; R15 may retry scaffold-only generation after review"}]


def build_report(inventory_count: int, missing_count: int, unresolved_count: int) -> str:
    return f"""# V19.20-R14 normalization blocker resolution plan 报告

## 结论

`{PATCH_NAME}` 已把 R13 的 blocker review 转成 resolution plan。状态为 `{STATUS}`。本阶段只规划，不执行：没有生成 normalized real rows，没有计算 hash，没有创建 certified run_id，没有执行 stale/leakage 检查，也没有创建官方结果。

## 为什么 R14 跟在 R13 后面

R13 只生成了带标签的 blocker 行，说明字段映射、PIT/run/hash/version、stale-data 与 leakage 条件仍不足。R14 的作用是把这些 blocker 分类到可审查的未来解决路径。

## blocker 分类

- R13 blocker inventory 行数：`{inventory_count}`
- missing input resolution 行数：`{missing_count}`
- unresolved blocker 行数：`{unresolved_count}`

可规划解决的 blocker 包括字段 alias、source path binding、read-only hash plan、run_id design、version binding design、stale-data rule design 与 leakage-rule design。仍需阻断的 blocker 包括 forward outcome window、benchmark window、real sample metadata、certified PIT lineage、older artifacts missing source run_id、official version binding、current snapshot only、formal gate review 和 real data promotion approval。

## 安全边界

R14 没有下载数据、调用 API、修改源文件、删除/移动/归档文件、迁移文件、计算 forward returns、benchmark-relative returns 或 performance metrics。所有官方 backtest、performance claim、factor evidence、official dynamic weighting、权重/排名变更、买卖建议和交易行为仍然阻断。

## 下一步

建议下一内部步骤为 `{NEXT_INTERNAL_STEP}`。R15 只能在 R14 resolution plans 被接受后重试 scaffold-only generation；否则继续 blocker review。
"""


def build_read_first(root: Path) -> str:
    return "\n".join([
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        *[f"V19_20_R{i}_FOUND: {'TRUE' if (root / f'outputs/v19/ops/V19_20_R{i}_READ_FIRST.txt').exists() else 'FALSE'}" for i in range(1, 14)],
        f"V19_20_R13_ACCEPTED_FOR_R14: {'TRUE' if r13_selected_r14(root) else 'FALSE'}",
        "V20_STARTED: FALSE", "V19_CONTINUES: TRUE", "BLOCKER_RESOLUTION_PLAN_CREATED: TRUE",
        "NORMALIZED_REAL_ROWS_CREATED: FALSE", "REAL_SIGNAL_HISTORY_CREATED: FALSE", "REAL_OUTCOME_TABLE_CREATED: FALSE", "REAL_BENCHMARK_HISTORY_CREATED: FALSE", "REAL_MARKET_REGIME_HISTORY_CREATED: FALSE",
        "FORWARD_RETURNS_CALCULATED: FALSE", "BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE", "PERFORMANCE_METRICS_CALCULATED: FALSE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE", "PERFORMANCE_CLAIMS_CREATED: FALSE", "FACTOR_EVIDENCE_CREATED: FALSE", "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE", "OFFICIAL_RANKING_CHANGED: FALSE", "SIMULATED_BUY_SELL_CREATED: FALSE", "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE", "BROKER_ORDER_TRADING_ENABLED: FALSE",
        "EXTERNAL_DATA_DOWNLOADED: FALSE", "API_CALLS_EXECUTED: FALSE", "SOURCE_FILES_MUTATED: FALSE", "FILES_DELETED: FALSE", "FILES_MOVED: FALSE", "FILES_ARCHIVED: FALSE", "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "RESOLUTION_EXECUTED_NOW_ROWS: 0", "HASH_COMPUTED_NOW_ROWS: 0", "RUN_ID_CREATED_NOW_ROWS: 0", "INFERENCE_ALLOWED_NOW_ROWS: 0", "STALE_CHECK_EXECUTED_NOW_ROWS: 0", "LEAKAGE_CHECK_EXECUTED_NOW_ROWS: 0",
        "OFFICIAL_BACKTEST_ROWS: 0", "FACTOR_EVIDENCE_ROWS: 0", "PERFORMANCE_CLAIM_ROWS: 0", "DYNAMIC_WEIGHTING_INPUT_ROWS: 0", "TRADING_SIGNAL_ROWS: 0",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}", f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]) + "\n"


def build_outputs(root: Path) -> dict[str, int]:
    inputs = input_summary(root)
    inventory = blocker_inventory(root)
    missing = missing_resolution_rows()
    alias = alias_rows()
    source = source_path_rows()
    hashes = hash_rows()
    runids = runid_rows()
    versions = version_rows()
    stale = stale_rows()
    leakage = leakage_rows()
    unresolved = unresolved_rows()
    official = blocker_rows("OFFICIAL_REMAINING", ["R14 planning-only boundary", "no real normalized signal history", "no real outcome table", "no real benchmark table", "no forward return calculation", "no performance metrics", "no certified historical truth", "no official factor evidence lineage", "no sample quality certification", "no formal promotion review"])
    dynamic = blocker_rows("DYNAMIC_REMAINING", ["no official backtest", "no factor evidence", "no certified outcome linkage", "no sample quality", "no shadow review output", "no promotion gate", "no official weight-change authorization", "scaffold-only outputs cannot become dynamic-weight inputs"])

    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "blocker_resolution_planning_only", "normalized_rows_created", "source_files_mutated", "official_results_created", "official_dynamic_weighting_enabled", "reason"])
    write_csv(root / OUT["inventory"], inventory, ["blocker_id", "blocker_source_file", "blocker_category", "blocker_description", "affected_scaffold_type", "affected_source_or_family", "blocks_normalized_scaffold", "blocks_real_data_promotion", "blocks_official_result", "blocks_dynamic_adjustment", "resolution_path_candidate", "resolution_possible_in_future", "resolution_allowed_now", "reason"])
    write_csv(root / OUT["missing"], missing, ["missing_input", "needed_for_scaffold_type", "resolution_method_candidate", "resolution_method_type", "can_resolve_by_direct_field_selection", "can_resolve_by_field_alias", "can_resolve_by_read_only_hash_future", "can_resolve_by_run_id_design", "can_resolve_by_version_binding_design", "requires_real_data_generation", "requires_external_download", "resolution_allowed_now", "future_stage_to_resolve", "reason"])
    write_csv(root / OUT["alias"], alias, ["target_field", "alias_candidate", "semantic_review_required", "safe_for_scaffold_future", "safe_for_official_use", "alias_applied_now", "reason"])
    write_csv(root / OUT["source"], source, ["binding_item", "required_for_signal", "required_for_outcome", "required_for_benchmark", "required_for_regime", "required_for_sample_metadata", "binding_method_future", "binding_applied_now", "blocks_scaffold_if_missing", "blocks_official_if_missing", "reason"])
    write_csv(root / OUT["hash"], hashes, ["hash_binding_item", "hash_algorithm", "required_for_scaffold", "required_for_official", "hash_computation_allowed_future", "hash_computed_now", "requires_source_mutation", "blocks_official_if_missing", "reason"])
    write_csv(root / OUT["runid"], runids, ["run_id_rule", "applies_to", "allowed_for_scaffold_future", "allowed_for_official_use", "run_id_created_now", "reason"])
    write_csv(root / OUT["version"], versions, ["version_field", "resolution_method_candidate", "can_bind_from_existing_registry", "can_bind_from_stage_metadata", "can_bind_from_read_first", "requires_manual_review", "inference_allowed_now", "blocks_scaffold_if_missing", "blocks_official_if_missing", "reason"])
    write_csv(root / OUT["stale"], stale, ["stale_rule", "required_fields", "resolution_method_candidate", "can_resolve_from_existing_fields", "requires_future_price_window", "check_allowed_future", "check_executed_now", "blocks_scaffold_if_unresolved", "blocks_official_if_unresolved", "reason"])
    write_csv(root / OUT["leakage"], leakage, ["leakage_rule", "required_fields", "resolution_method_candidate", "can_resolve_from_existing_fields", "requires_future_outcome_or_benchmark_window", "check_allowed_future", "check_executed_now", "blocks_scaffold_if_unresolved", "blocks_official_if_unresolved", "reason"])
    write_csv(root / OUT["unresolved"], unresolved, ["unresolved_blocker", "affected_scaffold_type", "why_unresolved", "required_future_stage", "blocks_normalized_scaffold", "blocks_official_result", "blocks_dynamic_adjustment"])
    write_csv(root / OUT["r15"], r15_rows(), ["criterion_id", "criterion", "required_before_r15", "current_status", "execution_allowed_now", "reason"])
    write_csv(root / OUT["official"], official, ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["dynamic"], dynamic, ["blocker_id", "blocker", "active", "official_use_allowed", "reason"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r15_purpose", "v20_started", "v19_21_created", "official_outputs_created", "reason"])
    report = build_report(len(inventory), len(missing), len(unresolved))
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root))
    return {"inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"), "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"), "inventory": len(inventory), "missing": len(missing), "alias": len(alias), "source": len(source), "hash": len(hashes), "runid": len(runids), "version": len(versions), "stale": len(stale), "leakage": len(leakage), "unresolved": len(unresolved), "official": len(official), "dynamic": len(dynamic), "r13_ok": r13_selected_r14(root)}


def run(root: Path) -> int:
    r = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_R13_ACCEPTED_FOR_R14: {'TRUE' if r['r13_ok'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("BLOCKER_RESOLUTION_PLAN_CREATED: TRUE")
    print("NORMALIZED_REAL_ROWS_CREATED: FALSE")
    print("SOURCE_FILES_MUTATED: FALSE")
    print("EXTERNAL_DATA_DOWNLOADED: FALSE")
    print("API_CALLS_EXECUTED: FALSE")
    print("FORWARD_RETURNS_CALCULATED: FALSE")
    print("BENCHMARK_RELATIVE_RETURNS_CALCULATED: FALSE")
    print("PERFORMANCE_METRICS_CALCULATED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    for k in ["inputs_ok", "inputs_missing", "inventory", "missing", "alias", "source", "hash", "runid", "version", "stale", "leakage", "unresolved", "official", "dynamic"]:
        print(f"{k.upper()}: {r[k]}")
    print("RESOLUTION_EXECUTED_NOW_ROWS: 0")
    print("HASH_COMPUTED_NOW_ROWS: 0")
    print("RUN_ID_CREATED_NOW_ROWS: 0")
    print("INFERENCE_ALLOWED_NOW_ROWS: 0")
    print("STALE_CHECK_EXECUTED_NOW_ROWS: 0")
    print("LEAKAGE_CHECK_EXECUTED_NOW_ROWS: 0")
    print("OFFICIAL_BACKTEST_ROWS: 0")
    print("FACTOR_EVIDENCE_ROWS: 0")
    print("PERFORMANCE_CLAIM_ROWS: 0")
    print("DYNAMIC_WEIGHTING_INPUT_ROWS: 0")
    print("TRADING_SIGNAL_ROWS: 0")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R14 normalization blocker resolution plan")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
