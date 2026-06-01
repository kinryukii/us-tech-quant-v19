from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence


PATCH_NAME = "V19.20-R1_POST_GATE_EXECUTION_DECISION"
STATUS = "WARN"
REVIEWED_STAGE = "V19.20_ENGINEERING_CONSOLIDATION_FACTOR_STRATEGY_EFFECTIVENESS"
FORMAL_REVIEW_VERDICT = "WARN_ACCEPTED_NO_PATCH_NEEDED"
NEXT_INTERNAL_STEP = "V19.20-R2_CANONICAL_DATA_LAYER_AND_RUN_MANIFEST_EXECUTION_PLAN"
NEXT_RECOMMENDED_MODEL = "GPT-5.5"

CONSOLIDATION_DIR = "outputs/v19/consolidation"
READ_CENTER_DIR = "outputs/v19/read_center"
OPS_DIR = "outputs/v19/ops"

INPUTS = [
    "outputs/v19/ops/V19_20_READ_FIRST.txt",
    "outputs/v19/consolidation/V19_20_V20_ENTRY_GATE_CHECKLIST.csv",
    "outputs/v19/consolidation/V19_20_NEXT_STEP_DECISION_SUMMARY.csv",
    "outputs/v19/consolidation/V19_20_DATA_LAYER_CONTRACT.csv",
    "outputs/v19/consolidation/V19_20_CANONICAL_SCHEMA_PLAN.csv",
    "outputs/v19/consolidation/V19_20_RUN_MANIFEST_SCHEMA.csv",
    "outputs/v19/consolidation/V19_20_PRIOR_RESULT_REINTEGRATION_INDEX.csv",
    "outputs/v19/consolidation/V19_20_LEGACY_RESULT_REMAP_PLAN.csv",
    "outputs/v19/consolidation/V19_20_CLEANUP_CANDIDATE_MANIFEST.csv",
    "outputs/v19/consolidation/V19_20_FACTOR_STRATEGY_MASTER_REGISTRY.csv",
    "outputs/v19/consolidation/V19_20_FACTOR_EFFECTIVENESS_AUDIT_FRAMEWORK.csv",
    "outputs/v19/consolidation/V19_20_STRATEGY_EFFECTIVENESS_AUDIT_FRAMEWORK.csv",
    "outputs/v19/consolidation/V19_20_SHADOW_DYNAMIC_ADJUSTMENT_FRAMEWORK.csv",
]

OUT = {
    "decision": f"{CONSOLIDATION_DIR}/V19_20_R1_POST_GATE_DECISION.csv",
    "acceptance": f"{CONSOLIDATION_DIR}/V19_20_R1_FORMAL_REVIEW_ACCEPTANCE.csv",
    "notes": f"{CONSOLIDATION_DIR}/V19_20_R1_NON_BLOCKING_NOTES_REGISTER.csv",
    "sequence": f"{CONSOLIDATION_DIR}/V19_20_R1_NEXT_EXECUTION_SEQUENCE.csv",
    "boundary": f"{CONSOLIDATION_DIR}/V19_20_R1_EXECUTION_BOUNDARY_CONTRACT.csv",
    "no_v20": f"{CONSOLIDATION_DIR}/V19_20_R1_NO_V20_ENTRY_GATE.csv",
    "r2_plan": f"{CONSOLIDATION_DIR}/V19_20_R1_CANONICAL_DATA_LAYER_NEXT_STEP_PLAN.csv",
    "r3_plan": f"{CONSOLIDATION_DIR}/V19_20_R1_PRIOR_RESULT_REMAP_NEXT_STEP_PLAN.csv",
    "cleanup_prereq": f"{CONSOLIDATION_DIR}/V19_20_R1_CLEANUP_EXECUTION_PREREQUISITES.csv",
    "effectiveness_prereq": f"{CONSOLIDATION_DIR}/V19_20_R1_EFFECTIVENESS_AUDIT_PREREQUISITES.csv",
    "report": f"{READ_CENTER_DIR}/V19_20_R1_POST_GATE_EXECUTION_DECISION_REPORT.md",
    "report_current": f"{READ_CENTER_DIR}/V19_CURRENT_POST_GATE_EXECUTION_DECISION.md",
    "read_first": f"{OPS_DIR}/V19_20_R1_READ_FIRST.txt",
}


def b(value: bool) -> str:
    return "TRUE" if value else "FALSE"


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


def read_csv_count(path: Path) -> tuple[str, int]:
    if not path.exists():
        return "MISSING", 0
    try:
        with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as f:
            return "OK", sum(1 for _ in csv.DictReader(f))
    except Exception:
        return "UNREADABLE", 0


def input_status_rows(root: Path) -> list[dict[str, object]]:
    rows = []
    for item in INPUTS:
        status, count = read_csv_count(root / item) if item.lower().endswith(".csv") else ("OK" if (root / item).exists() else "MISSING", 0)
        rows.append(
            {
                "input_path": item,
                "input_status": status,
                "row_count_if_csv": count,
                "required_for_r1_decision": "REFERENCE_ONLY",
                "missing_is_blocking": "FALSE",
            }
        )
    return rows


def acceptance_rows() -> list[dict[str, object]]:
    return [
        {
            "reviewed_stage": REVIEWED_STAGE,
            "formal_review_verdict": FORMAL_REVIEW_VERDICT,
            "blocking_findings_count": 0,
            "patch_required": "FALSE",
            "v20_started": "FALSE",
            "accepted_as_foundation": "TRUE",
            "accepted_status": "ACCEPTED_FOR_CONTINUED_V19_INTERNAL_EXECUTION_PLANNING",
            "reason": "formal gate review accepted V19.20 with no blocking findings and no patch required; R1 preserves conservative boundaries",
        }
    ]


def notes_rows() -> list[dict[str, object]]:
    return [
        {
            "note_id": "OVERBROAD_PROTECTED_CANDIDATE_CLASSIFICATION_FOR_ONE_V18_PYC_CACHE",
            "severity": "NON_BLOCKING",
            "action_now": "NO_PATCH_REQUIRED",
            "future_action": "REFINE_CLASSIFICATION_WHEN_CLEANUP_EXECUTION_STAGE_BEGINS",
            "safety_status": "SAFE_BECAUSE_DELETE_AND_MOVE_DISABLED",
            "reason": "the exact protected V18 baseline files were not delete/move/cleanup allowed",
        },
        {
            "note_id": "ELIGIBILITY_CSV_CURRENT_ALIAS_VIEW_WORDING_COULD_BE_CLEARER",
            "severity": "NON_BLOCKING",
            "action_now": "NO_PATCH_REQUIRED",
            "future_action": "MAKE_CURRENT_ALIAS_VIEW_NOT_FACT_SOURCE_WORDING_EXPLICIT_IN_NEXT_REFINEMENT",
            "safety_status": "SAFE_BECAUSE_REPORT_AND_REINTEGRATION_CONTRACT_ALREADY_COVER_MEANING",
            "reason": "current alias view semantics are already covered by V19.20 report and reintegration usage contracts",
        },
    ]


def sequence_rows() -> list[dict[str, object]]:
    items = [
        ("CANONICAL_DATA_LAYER_AND_RUN_MANIFEST_EXECUTION_PLAN", "define canonical folders/tables, artifact IDs, hashes, run manifest, and version bindings", "TRUE", "FALSE"),
        ("PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT_PLAN", "map V18/V19 legacy outputs into canonical usage contracts without recomputation", "TRUE", "FALSE"),
        ("CLEANUP_EXECUTION_DRY_RUN_PLAN", "prepare cleanup dry-run and exact candidate review before any deletion/move", "TRUE", "FALSE"),
        ("FACTOR_STRATEGY_EFFECTIVENESS_INPUT_AVAILABILITY_AUDIT", "audit whether safe point-in-time inputs and outcome fields exist for exploratory effectiveness analysis", "TRUE", "FALSE"),
        ("SHADOW_DYNAMIC_ADJUSTMENT_DRY_RUN_PLAN", "design shadow-only raise/lower/block/sample actions without changing official weights", "TRUE", "FALSE"),
        ("V19_FINAL_ENGINEERING_GATE_REVIEW", "review whether V19 internal planning is complete enough for any future V20 entry decision", "TRUE", "FALSE"),
        ("V20_ENTRY_DECISION_ONLY_AFTER_V19_FINAL_GATE", "decide whether V20 may start only after final V19 gate completion", "FALSE", "FALSE"),
    ]
    rows = []
    for i, (step, purpose, allowed_now, execution_allowed_now) in enumerate(items, 1):
        rows.append(
            {
                "sequence_order": i,
                "step_id": f"V19_20_R1_SEQ_{i:03d}",
                "step_name": step,
                "purpose": purpose,
                "allowed_now": allowed_now,
                "execution_allowed_now": execution_allowed_now,
                "requires_human_review_before_execution": "TRUE",
                "creates_official_backtest_results": "FALSE",
                "changes_official_weights": "FALSE",
                "starts_v20": "FALSE",
                "reason": "R1 authorizes internal V19 planning order only; execution remains gated",
            }
        )
    return rows


def boundary_rows() -> list[dict[str, object]]:
    boundaries = [
        ("NO_V20_START", "no V20 start"),
        ("NO_FILE_DELETION", "no file deletion"),
        ("NO_FILE_MOVEMENT", "no file movement"),
        ("NO_OFFICIAL_RANKING_CHANGE", "no official ranking change"),
        ("NO_OFFICIAL_FACTOR_WEIGHT_CHANGE", "no official factor weight change"),
        ("NO_OFFICIAL_DYNAMIC_WEIGHTING", "no official dynamic weighting"),
        ("NO_OFFICIAL_BACKTEST_RESULT", "no official backtest result"),
        ("NO_PERFORMANCE_CLAIM", "no performance claim"),
        ("NO_FACTOR_EVIDENCE", "no factor evidence"),
        ("NO_SIMULATED_BUY_SELL", "no simulated buy/sell"),
        ("NO_OFFICIAL_BUY_SELL_RECOMMENDATION", "no official buy/sell recommendation"),
        ("NO_BROKER_ORDER_TRADING", "no broker/order/trading"),
        ("CURRENT_ALIASES_ARE_VIEWS", "current aliases remain views, not fact sources"),
        ("CURRENT_SNAPSHOTS_NOT_HISTORICAL_TRUTH", "current snapshots cannot become historical truth"),
        ("CLEANUP_MANIFEST_ONLY", "cleanup candidates are manifest-only until later approval"),
        ("EFFECTIVENESS_EXPLORATORY_ONLY", "effectiveness audits must remain exploratory until point-in-time eligibility is proven"),
        ("SHADOW_DYNAMIC_NO_OFFICIAL_WEIGHT_CHANGE", "shadow dynamic adjustment cannot change official weights"),
    ]
    return [
        {
            "boundary_id": bid,
            "boundary": text,
            "preserved_in_r1": "TRUE",
            "allowed_now": "FALSE",
            "requires_future_approval_to_change": "TRUE",
            "reason": "V19.20-R1 is post-gate decision-only and does not authorize execution behavior",
        }
        for bid, text in boundaries
    ]


def no_v20_rows() -> list[dict[str, object]]:
    gates = [
        "canonical data layer execution plan accepted",
        "prior-result remap plan accepted",
        "cleanup dry-run plan accepted",
        "effectiveness input audit completed",
        "shadow dynamic adjustment dry-run plan completed",
        "V19 final engineering gate review passed",
        "V19 final protected baseline check passed",
        "V19 final current-vs-historical separation check passed",
        "V19 final official-weight-change blocker check passed",
    ]
    return [
        {
            "gate_id": f"NO_V20_GATE_{i:03d}",
            "required_before_v20_entry": item,
            "complete_now": "FALSE",
            "v20_entry_allowed_now": "FALSE",
            "reason": "V20 entry is blocked until every R1 no-entry prerequisite is complete and formally reviewed",
        }
        for i, item in enumerate(gates, 1)
    ]


def r2_plan_rows() -> list[dict[str, object]]:
    scopes = [
        "canonical layer folder/table design",
        "run manifest implementation plan",
        "artifact ID design",
        "input/output hash requirement",
        "current alias view rules",
        "historical truth source rules",
        "factor registry version binding",
        "strategy registry version binding",
        "formula/weight/source/eligibility version binding",
        "no physical migration yet unless separately approved",
    ]
    return [
        {
            "next_internal_step": NEXT_INTERNAL_STEP,
            "scope_order": i,
            "scope_item": item,
            "planning_design_only": "TRUE",
            "execution_allowed_now": "FALSE",
            "migration_allowed_now": "FALSE",
            "reason": "R2 should convert V19.20 contracts into an execution plan before any physical migration",
        }
        for i, item in enumerate(scopes, 1)
    ]


def r3_plan_rows() -> list[dict[str, object]]:
    scopes = [
        "map V18 ranking/Top20/action/risk/options/technical/action outputs into canonical usage contracts",
        "map V19 audit/replay/lineage/consolidation outputs into governance contracts",
        "classify current-reference-only vs historical-truth-eligible",
        "block unsafe historical truth promotion",
        "no recomputation yet",
        "no performance claim",
    ]
    return [
        {
            "future_internal_step": "V19.20-R3_PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT_PLAN",
            "scope_order": i,
            "scope_item": item,
            "planning_design_only": "TRUE",
            "recomputation_allowed_now": "FALSE",
            "performance_claim_allowed_now": "FALSE",
            "reason": "R3 should remap usage contracts before any recompute, evidence, or official performance work",
        }
        for i, item in enumerate(scopes, 1)
    ]


def cleanup_prereq_rows() -> list[dict[str, object]]:
    items = [
        "protected manifest reviewed",
        "cleanup candidate manifest reviewed",
        "rollback plan created",
        "git status checked",
        "human approval recorded",
        "dry-run output generated",
        "exact file list frozen",
        "V18 protected baseline hash check passed",
        "accepted review artifacts excluded",
        "delete/move flags explicitly switched only in a later approved execution stage",
    ]
    return [
        {
            "prerequisite_id": f"CLEANUP_PREREQ_{i:03d}",
            "prerequisite": item,
            "complete_now": "FALSE",
            "cleanup_execution_allowed_now": "FALSE",
            "delete_allowed_now": "FALSE",
            "move_allowed_now": "FALSE",
            "reason": "cleanup execution is not allowed in R1",
        }
        for i, item in enumerate(items, 1)
    ]


def effectiveness_prereq_rows() -> list[dict[str, object]]:
    items = [
        "point-in-time eligible inputs identified",
        "forward outcome data identified",
        "sample size thresholds defined",
        "benchmark series QQQ/SPY/VIX availability checked",
        "market regime fields availability checked",
        "current snapshot leakage blocked",
        "exploratory vs official result labels defined",
        "official performance claims disabled",
        "official dynamic weighting disabled",
    ]
    return [
        {
            "prerequisite_id": f"EFFECTIVENESS_PREREQ_{i:03d}",
            "prerequisite": item,
            "complete_now": "FALSE" if i <= 7 else "TRUE",
            "official_results_allowed_now": "FALSE",
            "official_performance_claim_allowed_now": "FALSE",
            "official_dynamic_weighting_allowed_now": "FALSE",
            "reason": "effectiveness audit cannot create official results until all input, outcome, sample, and no-leakage checks pass",
        }
        for i, item in enumerate(items, 1)
    ]


def decision_rows(inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    return [
        {
            "decision_id": "V19_20_R1_DECISION_001",
            "patch_name": PATCH_NAME,
            "status": STATUS,
            "formal_review_verdict": FORMAL_REVIEW_VERDICT,
            "formal_review_accepted": "TRUE",
            "blocking_findings_count": 0,
            "patch_required": "FALSE",
            "v20_started": "FALSE",
            "v19_continues": "TRUE",
            "post_gate_decision_only": "TRUE",
            "input_files_ok_count": sum(1 for row in inputs if row["input_status"] == "OK"),
            "input_files_missing_count": sum(1 for row in inputs if row["input_status"] == "MISSING"),
            "next_internal_step": NEXT_INTERNAL_STEP,
            "next_recommended_model": NEXT_RECOMMENDED_MODEL,
            "reason": "accept V19.20 gate review and define conservative V19 internal execution order before any V20 entry",
        }
    ]


def build_report() -> str:
    return f"""# V19.20-R1 闸门后执行决策报告

## 结论

`{PATCH_NAME}` 正式接受 V19.20 的闸门审查结论：`{FORMAL_REVIEW_VERDICT}`。本检查点不启动 V20，不创建 V19.21，不执行清理、移动、删除、迁移、官方回测、官方因子证据、官方动态调权、官方推荐或交易行为。当前状态保持为 `{STATUS}`，因为 V19.20 被接受为继续 V19 内部执行规划的基础，但仍然是保守边界内的设计/决策阶段。

## 为什么不需要补丁

正式审查没有发现阻塞问题，`blocking_findings_count` 为 `0`，`patch_required` 为 `FALSE`。两条审查备注都是非阻塞：一个是 V18 `.pyc` 缓存文件的 protected-candidate 分类偏宽，另一个是 eligibility CSV 对 current alias view 的措辞还可以更明确。两者都没有打开删除、移动、历史事实、官方回测、官方调权或交易权限。

## 为什么 V20 仍不能启动

V20 入口仍需要完成多个 V19 内部条件：canonical data layer 执行计划、prior-result remap 计划、cleanup dry-run 计划、effectiveness input audit、shadow dynamic adjustment dry-run、V19 final engineering gate review，以及最终 protected baseline、current-vs-historical 和 official-weight-change blocker 检查。R1 明确记录 `V20_STARTED: FALSE`。

## 下一内部步骤

下一步应为 `{NEXT_INTERNAL_STEP}`。原因是 V19.20 已经定义了数据层、schema、run manifest 和使用合同，但还没有把它们转成可执行前的详细计划。R2 应继续保持 planning/design-only，重点包括 canonical layer 文件夹/表设计、run manifest 实施计划、artifact ID、输入输出 hash、current alias view 规则、historical truth 规则，以及 factor/strategy/formula/weight/source/eligibility 版本绑定。

## 为什么不能执行 cleanup

cleanup 目前只能停留在 manifest 和 dry-run 计划阶段。删除、移动或归档之前必须完成 protected manifest 审查、cleanup candidate manifest 审查、rollback plan、git status、人工批准、dry-run 输出、精确文件清单冻结、V18 protected baseline hash 检查、accepted review artifacts 排除，并且只能在未来获批执行阶段显式切换 delete/move flags。

## 为什么 effectiveness audit 还要等

因子/策略有效性审计必须先确认 point-in-time eligible inputs、forward outcome data、样本阈值、QQQ/SPY/VIX benchmark、market regime fields 和 current snapshot leakage block。官方 performance claims、官方 factor evidence 和官方 dynamic weighting 仍然禁用。

## Shadow dynamic adjustment

影子动态调整仍只能作为未来 dry-run 规划。它可以设计 raise/lower/block/require-more-samples/promote/demote 等影子动作，但不能改变官方权重、官方排名、官方推荐或交易行为。

## R2 应做什么

R2 应把 V19.20 的 canonical data layer 与 run manifest 合同转成下一层执行前计划，并继续保持无迁移、无清理执行、无官方回测、无调权、无推荐、无交易。
"""


def build_read_first() -> str:
    lines = [
        f"STATUS: {STATUS}",
        f"PATCH_NAME: {PATCH_NAME}",
        "FORMAL_REVIEW_ACCEPTED: TRUE",
        "PATCH_REQUIRED: FALSE",
        "V20_STARTED: FALSE",
        "V19_CONTINUES: TRUE",
        "POST_GATE_DECISION_ONLY: TRUE",
        "FILES_DELETED: FALSE",
        "FILES_MOVED: FALSE",
        "CLEANUP_EXECUTED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_FACTOR_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE",
        "OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "BROKER_ORDER_TRADING_ENABLED: FALSE",
        f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}",
        f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}",
    ]
    return "\n".join(lines) + "\n"


def build_outputs(root: Path) -> dict[str, object]:
    inputs = input_status_rows(root)
    write_csv(root / OUT["decision"], decision_rows(inputs), ["decision_id", "patch_name", "status", "formal_review_verdict", "formal_review_accepted", "blocking_findings_count", "patch_required", "v20_started", "v19_continues", "post_gate_decision_only", "input_files_ok_count", "input_files_missing_count", "next_internal_step", "next_recommended_model", "reason"])
    write_csv(root / OUT["acceptance"], acceptance_rows(), ["reviewed_stage", "formal_review_verdict", "blocking_findings_count", "patch_required", "v20_started", "accepted_as_foundation", "accepted_status", "reason"])
    write_csv(root / OUT["notes"], notes_rows(), ["note_id", "severity", "action_now", "future_action", "safety_status", "reason"])
    write_csv(root / OUT["sequence"], sequence_rows(), ["sequence_order", "step_id", "step_name", "purpose", "allowed_now", "execution_allowed_now", "requires_human_review_before_execution", "creates_official_backtest_results", "changes_official_weights", "starts_v20", "reason"])
    write_csv(root / OUT["boundary"], boundary_rows(), ["boundary_id", "boundary", "preserved_in_r1", "allowed_now", "requires_future_approval_to_change", "reason"])
    write_csv(root / OUT["no_v20"], no_v20_rows(), ["gate_id", "required_before_v20_entry", "complete_now", "v20_entry_allowed_now", "reason"])
    write_csv(root / OUT["r2_plan"], r2_plan_rows(), ["next_internal_step", "scope_order", "scope_item", "planning_design_only", "execution_allowed_now", "migration_allowed_now", "reason"])
    write_csv(root / OUT["r3_plan"], r3_plan_rows(), ["future_internal_step", "scope_order", "scope_item", "planning_design_only", "recomputation_allowed_now", "performance_claim_allowed_now", "reason"])
    write_csv(root / OUT["cleanup_prereq"], cleanup_prereq_rows(), ["prerequisite_id", "prerequisite", "complete_now", "cleanup_execution_allowed_now", "delete_allowed_now", "move_allowed_now", "reason"])
    write_csv(root / OUT["effectiveness_prereq"], effectiveness_prereq_rows(), ["prerequisite_id", "prerequisite", "complete_now", "official_results_allowed_now", "official_performance_claim_allowed_now", "official_dynamic_weighting_allowed_now", "reason"])
    report = build_report()
    write_text(root / OUT["report"], report)
    write_text(root / OUT["report_current"], report)
    write_text(root / OUT["read_first"], build_read_first())
    return {
        "outputs_created": len(OUT),
        "inputs_ok": sum(1 for row in inputs if row["input_status"] == "OK"),
        "inputs_missing": sum(1 for row in inputs if row["input_status"] == "MISSING"),
    }


def run(root: Path) -> int:
    result = build_outputs(root)
    print(f"STATUS: {STATUS}")
    print(f"PATCH_NAME: {PATCH_NAME}")
    print("FORMAL_REVIEW_ACCEPTED: TRUE")
    print("PATCH_REQUIRED: FALSE")
    print("V20_STARTED: FALSE")
    print("V19_CONTINUES: TRUE")
    print("POST_GATE_DECISION_ONLY: TRUE")
    print("FILES_DELETED: FALSE")
    print("FILES_MOVED: FALSE")
    print("CLEANUP_EXECUTED: FALSE")
    print("OFFICIAL_DYNAMIC_WEIGHTING_ENABLED: FALSE")
    print("OFFICIAL_BACKTEST_RESULTS_CREATED: FALSE")
    print("PERFORMANCE_CLAIMS_CREATED: FALSE")
    print("FACTOR_EVIDENCE_CREATED: FALSE")
    print(f"INPUT_FILES_OK: {result['inputs_ok']}")
    print(f"INPUT_FILES_MISSING: {result['inputs_missing']}")
    print(f"OUTPUTS_CREATED: {result['outputs_created']}")
    print(f"NEXT_INTERNAL_STEP: {NEXT_INTERNAL_STEP}")
    print(f"NEXT_RECOMMENDED_MODEL: {NEXT_RECOMMENDED_MODEL}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="V19.20-R1 post-gate execution decision")
    parser.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = parser.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
