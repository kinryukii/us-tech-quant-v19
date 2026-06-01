# V19.20-R3 prior result remap to canonical contract 报告

## 结论

`V19.20-R3_PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT_PLAN` 是 V19.20 内部合同检查点。它不启动 V20，不创建 V19.21，不执行物理 remap，不重算排名，不创建历史 ranked/Top20 truth，不删除或移动文件，不生成官方回测、绩效声明、因子证据、官方动态调权、买卖建议或交易输出。当前状态为 `WARN`。

## 为什么 R3 跟在 R2 后面

R2 已经定义 canonical data layer、artifact ID、run manifest、hash、current alias view 和 historical truth certification 规则。R3 的职责是把 V18/V19 既有结果映射到这些 canonical usage contracts，但只写合同，不迁移文件。

## prior-result remap 的含义

remap 在 R3 中只表示分类和使用边界：哪些结果可作为 current reference，哪些可作为 governance evidence，哪些只是 report reference，哪些可作为未来 remap candidate，哪些必须 blocked。它不是物理迁移，也不是 recompute。

## V18 结果分类

R3 写入了 `750` 条 V18 合同/候选行。V18 protected Top20、ranked candidates 和 action packet 继续受保护且不可变。V18 current aliases 只能作为 current-reference/report 使用；ranking、Top20、action、technical、event/options risk 和 state cache 默认不能成为 historical truth 或官方证据。

## V19 结果分类

R3 写入了 `226` 条 V19 合同/候选行。V19 replay、lineage、blocked-readiness、data layer、run manifest、cleanup manifest 和 consolidation 输出可支持 governance/contract/blocker 证据，但不能作为 performance evidence，也不能启用官方动态调权。

## current-reference only

current ranked、Top20、action packet、operator/technical/risk/options reports 和 V19 current reports 都是 views/reference only。current aliases 是 view，不是 fact source，不能升级为 historical truth。

## governance evidence 不是 performance evidence

READ_FIRST、formal review、protected baseline checks、point-in-time contracts、lineage audits、blocked readiness、separation rules、dynamic weighting guardrails 和 cleanup manifests 支持安全边界和 gate，但不证明收益率或策略有效性。

## 官方 backtest/factor evidence/dynamic adjustment 为什么仍阻塞

缺少 as_of_date、run_id、source hash、point-in-time lineage、formula/weight lineage、factor source history、score component history、source quality history、exclusion/eligibility lineage、样本和 outcome linkage 的结果，都不能进入官方 backtest、factor evidence 或 dynamic adjustment。

## 下一步

下一内部步骤应为 `V19.20-R4_CLEANUP_EXECUTION_DRY_RUN_PLAN`。R4 应使用 V19.20 cleanup candidate manifests 和 R3 canonical usage contracts 准备 dry-run-only cleanup 计划，但仍不得删除或移动文件。
