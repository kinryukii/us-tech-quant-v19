# V19.20-R4 cleanup execution dry-run 计划报告

## 结论

`V19.20-R4_CLEANUP_EXECUTION_DRY_RUN_PLAN` 是 V19.20 内部 dry-run-only 检查点。它不启动 V20，不创建 V19.21，不删除、移动、归档或物理迁移任何文件，也不重写旧输出、重算排名、创建历史事实、官方回测、绩效声明、因子证据、官方动态调权、买卖建议或交易行为。当前状态为 `WARN`。

## 为什么 R4 跟在 R3 后面

R3 已经把 V18/V19 既有结果映射为 canonical usage contracts，并确认 current reference 与 governance evidence 不是 historical truth 或 performance evidence。R4 因此可以用这些合同来做 cleanup 候选的 dry-run 分类，但不能执行 cleanup。

## 使用的分类

R4 使用 `PROTECTED_KEEP`、`KEEP_CURRENT_REFERENCE`、`KEEP_GOVERNANCE_EVIDENCE`、`KEEP_HISTORICAL_OR_LINEAGE_REVIEW_REQUIRED`、`FUTURE_ARCHIVE_CANDIDATE`、`FUTURE_DELETE_CANDIDATE`、`MANUAL_REVIEW_REQUIRED`、`BLOCKED_FROM_CLEANUP` 八类。分类统计为：`{'KEEP_HISTORICAL_OR_LINEAGE_REVIEW_REQUIRED': 94, 'KEEP_CURRENT_REFERENCE': 17, 'KEEP_GOVERNANCE_EVIDENCE': 262, 'MANUAL_REVIEW_REQUIRED': 9, 'FUTURE_DELETE_CANDIDATE': 254, 'PROTECTED_KEEP': 1}`。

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

下一内部步骤应为 `V19.20-R5_FACTOR_STRATEGY_EFFECTIVENESS_INPUT_AVAILABILITY_AUDIT`，先审计 factor/strategy effectiveness 输入在 V19.20 canonical/contract 规则下是否实际可用，再考虑任何探索性有效性计算或 shadow dynamic adjustment dry run。
