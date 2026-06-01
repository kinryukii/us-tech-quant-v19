from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R4_CLEANUP_EXECUTION_DRY_RUN_PLAN"
STATUS = "WARN"
THIS_INTERNAL_STEP = "V19.20-R4_CLEANUP_EXECUTION_DRY_RUN_PLAN"
NEXT_INTERNAL_STEP = "V19.20-R5_FACTOR_STRATEGY_EFFECTIVENESS_INPUT_AVAILABILITY_AUDIT"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R1_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R2_READ_FIRST.txt",
    "outputs/v19/ops/V19_20_R3_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_GLOBAL_ARTIFACT_INVENTORY.csv",
    "outputs/v19/consolidation/V19_20_ARTIFACT_CLASSIFICATION.csv",
    "outputs/v19/consolidation/V19_20_CLEANUP_CANDIDATE_MANIFEST.csv",
    "outputs/v19/consolidation/V19_20_PROTECTED_ARTIFACT_MANIFEST.csv",
    "outputs/v19/consolidation/V19_20_PROTECTED_BASELINE_CHECK.csv",
    "outputs/v19/consolidation/V19_20_R2_CURRENT_ALIAS_VIEW_RULES.csv",
    "outputs/v19/consolidation/V19_20_R2_HISTORICAL_TRUTH_CERTIFICATION_RULES.csv",
    "outputs/v19/consolidation/V19_20_R2_BLOCKED_PHYSICAL_MIGRATION_ACTIONS.csv",
    "outputs/v19/consolidation/V19_20_R3_V18_RESULT_CANONICAL_USAGE_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R3_V19_RESULT_CANONICAL_USAGE_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R3_CURRENT_REFERENCE_ONLY_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R3_GOVERNANCE_EVIDENCE_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_R3_HISTORICAL_TRUTH_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_R3_BACKTEST_FACTOR_EVIDENCE_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_R3_DYNAMIC_ADJUSTMENT_INPUT_BLOCKLIST.csv",
    "outputs/v19/consolidation/V19_20_R3_BLOCKED_RECOMPUTE_AND_PROMOTION_ACTIONS.csv",
]

OUT = {
    "plan": f"{CONSOLIDATION_DIR}/V19_20_R4_CLEANUP_DRY_RUN_PLAN.csv",
    "review": f"{CONSOLIDATION_DIR}/V19_20_R4_CLEANUP_CANDIDATE_REVIEW.csv",
    "protected_keep": f"{CONSOLIDATION_DIR}/V19_20_R4_PROTECTED_KEEP_LIST.csv",
    "archive_future": f"{CONSOLIDATION_DIR}/V19_20_R4_ARCHIVE_CANDIDATE_FUTURE_ONLY.csv",
    "delete_future": f"{CONSOLIDATION_DIR}/V19_20_R4_DELETE_CANDIDATE_FUTURE_ONLY.csv",
    "manual_review": f"{CONSOLIDATION_DIR}/V19_20_R4_MANUAL_REVIEW_REQUIRED.csv",
    "blocked": f"{CONSOLIDATION_DIR}/V19_20_R4_BLOCKED_FROM_CLEANUP.csv",
    "reason_codes": f"{CONSOLIDATION_DIR}/V19_20_R4_CLEANUP_REASON_CODE_DICTIONARY.csv",
    "safety": f"{CONSOLIDATION_DIR}/V19_20_R4_CLEANUP_SAFETY_CHECKLIST.csv",
    "rollback": f"{CONSOLIDATION_DIR}/V19_20_R4_ROLLBACK_REQUIREMENTS.csv",
    "approval": f"{CONSOLIDATION_DIR}/V19_20_R4_HUMAN_APPROVAL_REQUIREMENTS.csv",
    "git": f"{CONSOLIDATION_DIR}/V19_20_R4_GIT_STATUS_REQUIREMENTS.csv",
    "blockers": f"{CONSOLIDATION_DIR}/V19_20_R4_CLEANUP_EXECUTION_BLOCKERS.csv",
    "next": f"{CONSOLIDATION_DIR}/V19_20_R4_NEXT_STEP_DECISION_SUMMARY.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R4_CLEANUP_EXECUTION_DRY_RUN_PLAN_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_CLEANUP_EXECUTION_DRY_RUN_PLAN.md",
    "read_first": f"{OPS_DIR}/V19_20_R4_READ_FIRST.txt",
}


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
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            return [dict(r) for r in csv.DictReader(f)]
    except Exception:
        return []


def csv_status(path: Path) -> tuple[str, int]:
    if not path.exists():
        return "MISSING", 0
    rows = read_csv_rows(path)
    return "OK", len(rows)


def input_summary(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        path = root / item
        status, count = csv_status(path) if item.lower().endswith(".csv") else ("OK" if path.exists() else "MISSING", 0)
        rows.append({"input_path": item, "input_status": status, "row_count_if_csv": count, "missing_is_blocking": "FALSE", "usage": "dry_run_reference"})
    return rows


def r3_selected_r4(root: Path) -> bool:
    return read_kv(root / "outputs/v19/ops/V19_20_R3_READ_FIRST.txt").get("NEXT_INTERNAL_STEP") == THIS_INTERNAL_STEP


def plan_rows(root: Path, inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    checks = [
        ("V19_20_EXISTS", (root / "outputs/v19/ops/V19_20_READ_FIRST.txt").exists(), "V19.20 exists"),
        ("V19_20_R1_EXISTS", (root / "outputs/v19/ops/V19_20_R1_READ_FIRST.txt").exists(), "V19.20-R1 exists"),
        ("V19_20_R2_EXISTS", (root / "outputs/v19/ops/V19_20_R2_READ_FIRST.txt").exists(), "V19.20-R2 exists"),
        ("V19_20_R3_EXISTS", (root / "outputs/v19/ops/V19_20_R3_READ_FIRST.txt").exists(), "V19.20-R3 exists"),
        ("R3_SELECTED_R4", r3_selected_r4(root), "R3 selected R4 cleanup dry-run plan"),
        ("V20_NOT_STARTED", True, "R4 does not start V20"),
        ("V19_CONTINUES", True, "V19 internal checkpoints continue"),
        ("R4_DRY_RUN_ONLY", True, "R4 is dry-run-only"),
        ("NO_FILE_DELETION", True, "file deletion is blocked"),
        ("NO_FILE_MOVEMENT", True, "file movement is blocked"),
        ("NO_ARCHIVE_EXECUTION", True, "archive execution is blocked"),
        ("NO_PHYSICAL_MIGRATION", True, "physical migration is blocked"),
    ]
    rows = [
        {
            "check_id": cid,
            "check_status": "PASS" if ok else "WARN_MISSING_OR_UNCONFIRMED",
            "observed": "TRUE" if ok else "FALSE",
            "dry_run_only": "TRUE",
            "delete_allowed_now": "FALSE",
            "move_allowed_now": "FALSE",
            "archive_allowed_now": "FALSE",
            "physical_migration_allowed_now": "FALSE",
            "v20_started": "FALSE",
            "reason": reason,
        }
        for cid, ok, reason in checks
    ]
    rows.append({
        "check_id": "INPUT_REFERENCE_SUMMARY",
        "check_status": "PASS",
        "observed": f"OK={sum(1 for r in inputs if r['input_status'] == 'OK')};MISSING={sum(1 for r in inputs if r['input_status'] == 'MISSING')}",
        "dry_run_only": "TRUE",
        "delete_allowed_now": "FALSE",
        "move_allowed_now": "FALSE",
        "archive_allowed_now": "FALSE",
        "physical_migration_allowed_now": "FALSE",
        "v20_started": "FALSE",
        "reason": "missing inputs are recorded but not fatal",
    })
    return rows


def contract_paths(root: Path) -> set[str]:
    paths: set[str] = set()
    for rel in [
        "outputs/v19/consolidation/V19_20_R3_V18_RESULT_CANONICAL_USAGE_CONTRACT.csv",
        "outputs/v19/consolidation/V19_20_R3_V19_RESULT_CANONICAL_USAGE_CONTRACT.csv",
    ]:
        for row in read_csv_rows(root / rel):
            p = row.get("result_path_or_family", "")
            if "/" in p or "\\" in p:
                paths.add(p.replace("\\", "/"))
    return paths


def classify_candidate(row: dict[str, str], r3_paths: set[str]) -> dict[str, str]:
    path = row.get("artifact_path", row.get("artifact_path_or_family", "")).replace("\\", "/")
    name = row.get("artifact_name") or Path(path).name
    up = path.upper()
    ext = (row.get("artifact_ext") or Path(path).suffix).lower()
    family = row.get("artifact_family", "UNKNOWN_REVIEW_REQUIRED")
    size = int(row.get("artifact_size_bytes") or 0)
    is_protected = row.get("is_protected_candidate", "FALSE") == "TRUE" or any(x in up for x in ["V18_CURRENT_TOP_RANKED_CANDIDATES", "V18_CURRENT_RANKED_CANDIDATES", "V18_50A_DAILY_OPERATOR_ACTION_PACKET"])
    is_read_first = "READ_FIRST" in up
    is_formal = any(x in up for x in ["FORMAL", "GATE", "REVIEW", "REPORT"]) or "READ_CENTER" in up
    is_governance = is_read_first or is_formal or any(x in up for x in ["CONSOLIDATION", "LINEAGE", "REPLAY", "CONTRACT", "BLOCKER", "GUARDRAIL", "MANIFEST"])
    is_current = row.get("is_current_alias", "FALSE") == "TRUE" or "CURRENT" in up
    is_r3_ref = path in r3_paths
    is_pyc = ext == ".pyc" or "__PYCACHE__" in up
    is_temp = any(x in up for x in ["TMP", "TEMP", "RERUN", "DEBUG"])
    is_large = size > 25_000_000
    is_unknown = family in {"UNKNOWN_REVIEW_REQUIRED", ""} or row.get("artifact_type_guess", "") == "UNKNOWN_REVIEW_REQUIRED"
    duplicate_report = is_formal and "CURRENT_" not in up and ext == ".md"
    performance = any(x in up for x in ["BACKTEST", "PERFORMANCE", "FACTOR_EVIDENCE", "FORWARD_RETURN", "DYNAMIC_WEIGHT"])
    hist_candidate = any(x in up for x in ["HISTORY", "HISTORICAL", "LINEAGE"])

    if is_protected:
        classification, code = "PROTECTED_KEEP", "PROTECTED_V18_BASELINE"
    elif is_read_first:
        classification, code = "KEEP_GOVERNANCE_EVIDENCE", "ACCEPTED_READ_FIRST"
    elif "V19_20" in up or "V19_CURRENT_" in up:
        classification, code = "KEEP_GOVERNANCE_EVIDENCE", "FORMAL_REVIEW_EVIDENCE"
    elif is_governance:
        classification, code = "KEEP_GOVERNANCE_EVIDENCE", "GOVERNANCE_EVIDENCE"
    elif is_current:
        classification, code = "KEEP_CURRENT_REFERENCE", "CURRENT_ALIAS_VIEW"
    elif is_r3_ref:
        classification, code = "KEEP_HISTORICAL_OR_LINEAGE_REVIEW_REQUIRED", "R3_USAGE_CONTRACT_REFERENCED"
    elif hist_candidate:
        classification, code = "KEEP_HISTORICAL_OR_LINEAGE_REVIEW_REQUIRED", "HISTORICAL_LINEAGE_UNCERTAIN"
    elif is_pyc:
        classification, code = "FUTURE_DELETE_CANDIDATE", "PYC_CACHE_FUTURE_DELETE"
    elif is_temp:
        classification, code = "FUTURE_DELETE_CANDIDATE", "TEMP_RERUN_NOISE_FUTURE_DELETE"
    elif is_large:
        classification, code = "FUTURE_ARCHIVE_CANDIDATE", "LARGE_REDUNDANT_OUTPUT_FUTURE_ARCHIVE"
    elif duplicate_report:
        classification, code = "FUTURE_ARCHIVE_CANDIDATE", "DUPLICATE_REPORT_FUTURE_ARCHIVE"
    elif is_unknown or "STATE/" in up:
        classification, code = "MANUAL_REVIEW_REQUIRED", "UNKNOWN_REVIEW_REQUIRED"
    else:
        classification, code = "MANUAL_REVIEW_REQUIRED", "UNKNOWN_REVIEW_REQUIRED"

    blocked = classification in {"PROTECTED_KEEP", "KEEP_CURRENT_REFERENCE", "KEEP_GOVERNANCE_EVIDENCE", "KEEP_HISTORICAL_OR_LINEAGE_REVIEW_REQUIRED", "BLOCKED_FROM_CLEANUP"}
    return {
        "artifact_path": path,
        "artifact_name": name,
        "artifact_ext": ext,
        "artifact_size_bytes": str(size),
        "version_guess": row.get("version_guess", ""),
        "artifact_family": family,
        "artifact_type_guess": row.get("artifact_type_guess", ""),
        "is_protected_candidate": "TRUE" if is_protected else "FALSE",
        "is_current_alias": "TRUE" if is_current else "FALSE",
        "is_read_first": "TRUE" if is_read_first else "FALSE",
        "is_formal_review_or_report": "TRUE" if is_formal else "FALSE",
        "is_governance_evidence": "TRUE" if is_governance else "FALSE",
        "is_current_reference_only": "TRUE" if is_current else "FALSE",
        "is_historical_truth_candidate": "TRUE" if hist_candidate else "FALSE",
        "is_performance_or_evidence_output": "TRUE" if performance else "FALSE",
        "is_duplicate_or_redundant_candidate": "TRUE" if duplicate_report else "FALSE",
        "is_cache_or_temp_candidate": "TRUE" if is_pyc or is_temp else "FALSE",
        "is_large_file_candidate": "TRUE" if is_large else "FALSE",
        "r3_usage_contract_status": "REFERENCED_BY_R3_CONTRACT" if is_r3_ref else "NOT_REFERENCED_OR_FAMILY_ONLY",
        "r4_cleanup_classification": classification,
        "future_archive_candidate": "TRUE" if classification == "FUTURE_ARCHIVE_CANDIDATE" else "FALSE",
        "future_delete_candidate": "TRUE" if classification == "FUTURE_DELETE_CANDIDATE" else "FALSE",
        "manual_review_required": "TRUE" if classification == "MANUAL_REVIEW_REQUIRED" else "FALSE",
        "cleanup_blocked": "TRUE" if blocked else "FALSE",
        "delete_allowed_now": "FALSE",
        "move_allowed_now": "FALSE",
        "archive_allowed_now": "FALSE",
        "reason_code": code,
        "reason": "R4 is dry-run-only; classification is advisory and requires future review/approval before any action",
    }


def review_rows(root: Path) -> list[dict[str, str]]:
    rows = read_csv_rows(root / "outputs/v19/consolidation/V19_20_CLEANUP_CANDIDATE_MANIFEST.csv")
    if not rows:
        rows = read_csv_rows(root / "outputs/v19/consolidation/V19_20_GLOBAL_ARTIFACT_INVENTORY.csv")
    r3_paths = contract_paths(root)
    return [classify_candidate(row, r3_paths) for row in rows]


def protected_keep_rows(root: Path, review: list[dict[str, str]]) -> list[dict[str, object]]:
    rows = [
        {
            "artifact_path_or_family": r["artifact_path"],
            "protected_reason": r["reason_code"],
            "delete_allowed_now": "FALSE",
            "move_allowed_now": "FALSE",
            "archive_allowed_now": "FALSE",
            "requires_hash_recheck_before_any_future_cleanup": "TRUE",
        }
        for r in review
        if r["r4_cleanup_classification"] in {"PROTECTED_KEEP", "KEEP_GOVERNANCE_EVIDENCE"} or "V19_20" in r["artifact_path"].upper()
    ]
    for row in read_csv_rows(root / "outputs/v19/consolidation/V19_20_PROTECTED_ARTIFACT_MANIFEST.csv"):
        p = row.get("artifact_path", "")
        if p and not any(x["artifact_path_or_family"] == p for x in rows):
            rows.append({"artifact_path_or_family": p, "protected_reason": "PROTECTED_ARTIFACT_MANIFEST", "delete_allowed_now": "FALSE", "move_allowed_now": "FALSE", "archive_allowed_now": "FALSE", "requires_hash_recheck_before_any_future_cleanup": "TRUE"})
    return rows


def archive_rows(review: list[dict[str, str]]) -> list[dict[str, object]]:
    return [{
        "artifact_path_or_family": r["artifact_path"],
        "archive_reason": r["reason_code"],
        "future_archive_candidate": "TRUE",
        "archive_allowed_now": "FALSE",
        "required_pre_archive_review": "human approval;rollback plan;exact path list;hash snapshot;R3 contract review",
        "rollback_requirement": "archive location and restore command plan required before future execution",
        "reason": r["reason"],
    } for r in review if r["future_archive_candidate"] == "TRUE"]


def delete_rows(review: list[dict[str, str]]) -> list[dict[str, object]]:
    return [{
        "artifact_path_or_family": r["artifact_path"],
        "delete_reason": r["reason_code"],
        "future_delete_candidate": "TRUE",
        "delete_allowed_now": "FALSE",
        "required_pre_delete_review": "human approval;rollback plan;exact path list;hash snapshot;protected/current/governance exclusion",
        "rollback_requirement": "restore source or regenerate cache plan required before future execution",
        "reason": r["reason"],
    } for r in review if r["future_delete_candidate"] == "TRUE"]


def manual_rows(review: list[dict[str, str]]) -> list[dict[str, object]]:
    return [{
        "artifact_path_or_family": r["artifact_path"],
        "manual_review_reason": r["reason_code"],
        "required_reviewer_decision": "KEEP_OR_FUTURE_ARCHIVE_OR_FUTURE_DELETE_WITH_EVIDENCE",
        "minimum_evidence_before_cleanup": "source role;R3 contract status;hash;current alias/source link;lineage/governance status",
        "reason": r["reason"],
    } for r in review if r["manual_review_required"] == "TRUE"]


def blocked_rows(review: list[dict[str, str]]) -> list[dict[str, object]]:
    explicit = [
        ("protected V18 baseline outputs", "protected baseline cleanup blocked"),
        ("V19 accepted READ_FIRST / formal review artifacts", "accepted review artifacts must remain available"),
        ("governance evidence", "governance evidence is not cleanup-safe"),
        ("current aliases before source-link replacement", "current alias replacement requires validation first"),
        ("artifacts with historical/lineage uncertainty", "lineage uncertainty blocks cleanup"),
        ("artifacts referenced by R2/R3 contracts", "contract references require review"),
        ("any artifact required by current V19.20 outputs", "current V19.20 outputs are active stage evidence"),
    ]
    rows = [{"artifact_path_or_family": item, "blocked_reason": reason, "cleanup_blocked": "TRUE", "delete_allowed_now": "FALSE", "move_allowed_now": "FALSE", "archive_allowed_now": "FALSE"} for item, reason in explicit]
    for r in review:
        if r["cleanup_blocked"] == "TRUE":
            rows.append({"artifact_path_or_family": r["artifact_path"], "blocked_reason": r["reason_code"], "cleanup_blocked": "TRUE", "delete_allowed_now": "FALSE", "move_allowed_now": "FALSE", "archive_allowed_now": "FALSE"})
    return rows


def reason_code_rows() -> list[dict[str, str]]:
    codes = {
        "PROTECTED_V18_BASELINE": "V18 protected baseline or related protected artifact must be kept",
        "ACCEPTED_READ_FIRST": "accepted READ_FIRST safety artifact must be kept",
        "FORMAL_REVIEW_EVIDENCE": "formal review/gate/report output must be kept",
        "GOVERNANCE_EVIDENCE": "governance evidence must be kept",
        "CURRENT_ALIAS_VIEW": "current alias is a view requiring source-link validation before replacement",
        "CURRENT_REFERENCE_REQUIRED": "current reference is still needed",
        "R3_USAGE_CONTRACT_REFERENCED": "artifact is referenced by R3 usage contract",
        "HISTORICAL_LINEAGE_UNCERTAIN": "historical or lineage role is uncertain",
        "DUPLICATE_REPORT_FUTURE_ARCHIVE": "possible duplicate report may be archive candidate later",
        "OLD_DIAGNOSTIC_FUTURE_ARCHIVE": "old diagnostic may be archive candidate later",
        "PYC_CACHE_FUTURE_DELETE": "Python bytecode cache may be delete candidate later",
        "TEMP_RERUN_NOISE_FUTURE_DELETE": "temporary rerun/debug noise may be delete candidate later",
        "LARGE_REDUNDANT_OUTPUT_FUTURE_ARCHIVE": "large redundant output may be archive candidate later",
        "UNKNOWN_REVIEW_REQUIRED": "uncertain artifact needs manual review",
        "EXECUTION_DISABLED_IN_R4": "R4 never authorizes delete/move/archive",
    }
    return [{"reason_code": k, "meaning": v, "delete_allowed_now": "FALSE", "move_allowed_now": "FALSE", "archive_allowed_now": "FALSE"} for k, v in codes.items()]


def checklist_rows() -> list[dict[str, str]]:
    checks = [
        "protected manifest reviewed", "R3 usage contracts reviewed", "current alias source-link validation completed",
        "READ_FIRST/formal review artifacts excluded", "git status clean or intentionally documented", "rollback plan created",
        "exact file list frozen", "human approval recorded", "hash snapshot taken before cleanup", "dry-run report reviewed",
        "deletion/move/archive flags explicitly enabled only in a later approved execution stage",
    ]
    return [{"check_id": f"CLEANUP_SAFETY_{i:03d}", "check_item": c, "r4_readiness_status": "NOT_READY", "execution_ready": "FALSE", "reason": "R4 is dry-run-only"} for i, c in enumerate(checks, 1)]


def rollback_rows() -> list[dict[str, str]]:
    items = ["git branch/commit backup", "file hash snapshot", "exact path list", "archive location", "restore command plan", "post-cleanup validation command list", "protected baseline hash recheck", "current alias revalidation", "READ_FIRST regeneration/review"]
    return [{"rollback_requirement_id": f"ROLLBACK_{i:03d}", "rollback_requirement": item, "required_before_future_cleanup": "TRUE", "complete_in_r4": "FALSE", "reason": "future cleanup cannot execute without rollback controls"} for i, item in enumerate(items, 1)]


def approval_rows() -> list[dict[str, str]]:
    items = ["delete execution", "move execution", "archive execution", "canonical physical migration", "current alias rewrite", "cleanup candidate promotion from dry-run to execution"]
    return [{"approval_item": item, "approval_required": "TRUE", "who_must_approve": "human operator/reviewer", "minimum_review_inputs": "R4 dry-run lists;R3 contracts;protected manifest;rollback plan;git status;exact file list", "execution_allowed_in_r4": "FALSE"} for item in items]


def git_rows() -> list[dict[str, str]]:
    checks = ["git status --short", "git log --oneline -5", "optional branch/tag backup", "ensure no unrelated uncommitted work", "ensure cleanup dry-run manifests are committed or otherwise backed up", "ensure protected baseline hashes match before and after"]
    return [{"git_check_id": f"GIT_CHECK_{i:03d}", "git_check": c, "required_before_future_cleanup_execution": "TRUE", "required_to_generate_r4_plan": "FALSE", "r4_status": "DOCUMENTED_REQUIREMENT_ONLY"} for i, c in enumerate(checks, 1)]


def blocker_rows() -> list[dict[str, str]]:
    blockers = ["protected manifest not reviewed", "R3 usage contracts not reviewed", "current aliases not source-linked", "rollback plan missing", "human approval missing", "exact file list not frozen", "git state not reviewed", "protected hash check missing", "accepted review artifacts included", "delete/move/archive flags not explicitly enabled in a future approved execution stage"]
    return [{"blocker_id": f"CLEANUP_BLOCKER_{i:03d}", "blocker": b, "blocks_cleanup_execution": "TRUE", "active_in_r4": "TRUE", "reason": "cleanup execution is blocked until this condition is resolved in a later approved stage"} for i, b in enumerate(blockers, 1)]


def next_rows() -> list[dict[str, str]]:
    return [{
        "current_patch": PATCH_NAME,
        "status": STATUS,
        "next_internal_step": NEXT_INTERNAL_STEP,
        "r5_purpose": "Audit which factor/strategy effectiveness inputs are actually available under the V19.20 canonical/contract rules before exploratory effectiveness calculation or shadow dynamic adjustment dry run.",
        "v20_started": "FALSE",
        "v19_21_created": "FALSE",
        "cleanup_executed": "FALSE",
        "files_deleted": "FALSE",
        "files_moved": "FALSE",
        "files_archived": "FALSE",
        "reason": "cleanup dry-run plan is defined; effectiveness input availability audit should be next",
    }]


def build_report(counts: Counter[str]) -> str:
    return f"""# V19.20-R4 cleanup execution dry-run 计划报告

## 结论

`{PATCH_NAME}` 是 V19.20 内部 dry-run-only 检查点。它不启动 V20，不创建 V19.21，不删除、移动、归档或物理迁移任何文件，也不重写旧输出、重算排名、创建历史事实、官方回测、绩效声明、因子证据、官方动态调权、买卖建议或交易行为。当前状态为 `{STATUS}`。

## 为什么 R4 跟在 R3 后面

R3 已经把 V18/V19 既有结果映射为 canonical usage contracts，并确认 current reference 与 governance evidence 不是 historical truth 或 performance evidence。R4 因此可以用这些合同来做 cleanup 候选的 dry-run 分类，但不能执行 cleanup。

## 使用的分类

R4 使用 `PROTECTED_KEEP`、`KEEP_CURRENT_REFERENCE`、`KEEP_GOVERNANCE_EVIDENCE`、`KEEP_HISTORICAL_OR_LINEAGE_REVIEW_REQUIRED`、`FUTURE_ARCHIVE_CANDIDATE`、`FUTURE_DELETE_CANDIDATE`、`MANUAL_REVIEW_REQUIRED`、`BLOCKED_FROM_CLEANUP` 八类。分类统计为：`{dict(counts)}`。

## 保护和保留类型

V18 protected baseline、accepted READ_FIRST、formal review/gate outputs、V19.20/R1/R2/R3 输出、governance evidence、current aliases 和 R3 合同引用对象都不会在 R4 中删除、移动或归档。

## 未来 archive/delete 候选

可能的未来 archive 候选包括重复报告、旧诊断、大型冗余输出和非关键旧 read-center 副本。可能的未来 delete 候选仅限 `.pyc`、`__pycache__`、临时 rerun/debug 噪声等低风险缓存类对象。即使被列为候选，R4 仍将 `archive_allowed_now/delete_allowed_now` 设为 `FALSE`。

## 手动审查

不确定 state cache、unknown family、合同映射不完整、source/hash 不清楚的 current alias、可能支持调试的旧输出，以及混合信号 cleanup 候选，都进入 manual review。

## 为什么 current aliases 和 governance evidence 不删除

current aliases 是 views，不是 fact sources，但仍可能服务 daily operator convenience；删除或替换前必须完成 source-link/hash 验证。governance evidence 记录安全边界、gate、blocker 和合同，不能当作 performance evidence，也不能作为 cleanup 噪声删除。

## 人审和 rollback

未来任何 delete/move/archive 执行前都必须有人审批准、rollback plan、git 状态检查、hash snapshot、精确路径清单、protected baseline hash 复核和 post-cleanup validation。R4 只记录这些前置条件。

## 下一步

下一内部步骤应为 `{NEXT_INTERNAL_STEP}`，先审计 factor/strategy effectiveness 输入在 V19.20 canonical/contract 规则下是否实际可用，再考虑任何探索性有效性计算或 shadow dynamic adjustment dry run。
"""


def build_read_first(root: Path, review: list[dict[str, str]]) -> str:
    delete_allowed = sum(1 for r in review if r["delete_allowed_now"] != "FALSE")
    move_allowed = sum(1 for r in review if r["move_allowed_now"] != "FALSE")
    archive_allowed = sum(1 for r in review if r["archive_allowed_now"] != "FALSE")
    lines = [
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R3_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R3_READ_FIRST.txt').exists() else 'FALSE'}",
        f"V19_20_R3_ACCEPTED_FOR_R4: {'TRUE' if r3_selected_r4(root) else 'FALSE'}",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        "CLEANUP_DRY_RUN_PLAN_CREATED: TRUE",
        "CLEANUP_EXECUTED: FALSE",
        "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE",
        "FILES_ARCHIVED: FALSE",
        "PHYSICAL_MIGRATION_EXECUTED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE",
        f"DELETE_ALLOWED_ROWS: {delete_allowed}",
        f"MOVE_ALLOWED_ROWS: {move_allowed}",
        f"ARCHIVE_ALLOWED_ROWS: {archive_allowed}",
        "HUMAN_APPROVAL_REQUIRED_BEFORE_EXECUTION: TRUE",
        "ROLLBACK_REQUIRED_BEFORE_EXECUTION: TRUE",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}",
        f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]
    return "\n".join(lines) + "\n"


REVIEW_FIELDS = [
    "artifact_path", "artifact_name", "artifact_ext", "artifact_size_bytes", "version_guess", "artifact_family",
    "artifact_type_guess", "is_protected_candidate", "is_current_alias", "is_read_first", "is_formal_review_or_report",
    "is_governance_evidence", "is_current_reference_only", "is_historical_truth_candidate", "is_performance_or_evidence_output",
    "is_duplicate_or_redundant_candidate", "is_cache_or_temp_candidate", "is_large_file_candidate", "r3_usage_contract_status",
    "r4_cleanup_classification", "future_archive_candidate", "future_delete_candidate", "manual_review_required",
    "cleanup_blocked", "delete_allowed_now", "move_allowed_now", "archive_allowed_now", "reason_code", "reason",
]


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_summary(root)
    review = review_rows(root)
    counts = Counter(r["r4_cleanup_classification"] for r in review)
    write_csv(root / OUT["plan"], plan_rows(root, inputs), ["check_id", "check_status", "observed", "dry_run_only", "delete_allowed_now", "move_allowed_now", "archive_allowed_now", "physical_migration_allowed_now", "v20_started", "reason"])
    write_csv(root / OUT["review"], review, REVIEW_FIELDS)
    write_csv(root / OUT["protected_keep"], protected_keep_rows(root, review), ["artifact_path_or_family", "protected_reason", "delete_allowed_now", "move_allowed_now", "archive_allowed_now", "requires_hash_recheck_before_any_future_cleanup"])
    write_csv(root / OUT["archive_future"], archive_rows(review), ["artifact_path_or_family", "archive_reason", "future_archive_candidate", "archive_allowed_now", "required_pre_archive_review", "rollback_requirement", "reason"])
    write_csv(root / OUT["delete_future"], delete_rows(review), ["artifact_path_or_family", "delete_reason", "future_delete_candidate", "delete_allowed_now", "required_pre_delete_review", "rollback_requirement", "reason"])
    write_csv(root / OUT["manual_review"], manual_rows(review), ["artifact_path_or_family", "manual_review_reason", "required_reviewer_decision", "minimum_evidence_before_cleanup", "reason"])
    write_csv(root / OUT["blocked"], blocked_rows(review), ["artifact_path_or_family", "blocked_reason", "cleanup_blocked", "delete_allowed_now", "move_allowed_now", "archive_allowed_now"])
    write_csv(root / OUT["reason_codes"], reason_code_rows(), ["reason_code", "meaning", "delete_allowed_now", "move_allowed_now", "archive_allowed_now"])
    write_csv(root / OUT["safety"], checklist_rows(), ["check_id", "check_item", "r4_readiness_status", "execution_ready", "reason"])
    write_csv(root / OUT["rollback"], rollback_rows(), ["rollback_requirement_id", "rollback_requirement", "required_before_future_cleanup", "complete_in_r4", "reason"])
    write_csv(root / OUT["approval"], approval_rows(), ["approval_item", "approval_required", "who_must_approve", "minimum_review_inputs", "execution_allowed_in_r4"])
    write_csv(root / OUT["git"], git_rows(), ["git_check_id", "git_check", "required_before_future_cleanup_execution", "required_to_generate_r4_plan", "r4_status"])
    write_csv(root / OUT["blockers"], blocker_rows(), ["blocker_id", "blocker", "blocks_cleanup_execution", "active_in_r4", "reason"])
    write_csv(root / OUT["next"], next_rows(), ["current_patch", "status", "next_internal_step", "r5_purpose", "v20_started", "v19_21_created", "cleanup_executed", "files_deleted", "files_moved", "files_archived", "reason"])
    report = build_report(counts)
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first(root, review))
    return {
        "outputs_created": len(OUT),
        "inputs_ok": sum(1 for r in inputs if r["input_status"] == "OK"),
        "inputs_missing": sum(1 for r in inputs if r["input_status"] == "MISSING"),
        "counts": dict(counts),
        "review_rows": len(review),
        "delete_allowed": sum(1 for r in review if r["delete_allowed_now"] != "FALSE"),
        "move_allowed": sum(1 for r in review if r["move_allowed_now"] != "FALSE"),
        "archive_allowed": sum(1 for r in review if r["archive_allowed_now"] != "FALSE"),
        "r3_selected_r4": r3_selected_r4(root),
    }


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print(f"V19_20_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R1_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R1_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R2_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R2_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R3_FOUND: {'TRUE' if (root / 'outputs/v19/ops/V19_20_R3_READ_FIRST.txt').exists() else 'FALSE'}")
    print(f"V19_20_R3_ACCEPTED_FOR_R4: {'TRUE' if result['r3_selected_r4'] else 'FALSE'}")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("CLEANUP_DRY_RUN_PLAN_CREATED: TRUE")
    print("CLEANUP_EXECUTED: FALSE")
    print("FILES_DELETED: FALSE")
    print("FILES_MOVED: FALSE")
    print("FILES_ARCHIVED: FALSE")
    print("PHYSICAL_MIGRATION_EXECUTED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"CLEANUP_REVIEW_ROWS: {result['review_rows']}")
    print(f"CLASSIFICATION_COUNTS: {result['counts']}")
    print(f"DELETE_ALLOWED_ROWS: {result['delete_allowed']}")
    print(f"MOVE_ALLOWED_ROWS: {result['move_allowed']}")
    print(f"ARCHIVE_ALLOWED_ROWS: {result['archive_allowed']}")
    print(f"OUTPUTS_CREATED: {result['outputs_created']}")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R4 cleanup execution dry-run plan")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
