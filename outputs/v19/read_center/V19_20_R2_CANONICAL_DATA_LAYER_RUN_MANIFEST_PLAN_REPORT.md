# V19.20-R2 canonical data layer 与 run manifest 计划报告

## 结论

`V19.20-R2_CANONICAL_DATA_LAYER_AND_RUN_MANIFEST_EXECUTION_PLAN` 是 V19.20 内部检查点，不启动 V20，不创建 V19.21，不执行物理数据库迁移、文件删除、文件移动、清理执行、官方回测、绩效声明、因子证据、官方动态调权、官方推荐或交易行为。当前状态为 `WARN`。

## 为什么 R2 接在 R1 之后

R1 已经接受 V19.20 的正式闸门审查，并把下一步指定为 canonical data layer 与 run manifest 执行前计划。R2 的作用是把 V19.20 的概念合同转成更具体的文件夹、表、artifact ID、hash、manifest 和版本绑定规则，但仍然只是计划。

## canonical data layer 是什么

canonical data layer 是未来统一管理 raw source、canonical fact、feature/factor、strategy signal、risk、market regime、outcome、report、current alias view 和 governance audit 的分层合同。R2 只提出 folder/table map，不创建生产数据库表，也不把既有输出移动到新位置。

## 为什么现在不执行物理迁移

物理迁移需要精确文件清单、rollback plan、人审批准、protected baseline hash check、run manifest、输入输出 hash、版本绑定和历史事实认证。R2 尚未完成这些执行前条件，因此所有 migration_allowed_now 和 physical_write_allowed_now 都保持 `FALSE`。

## 为什么 cleanup/backtest/dynamic adjustment 前必须有 run manifest

run manifest 必须记录 run_id、stage、as_of_date、输入输出 artifact、hash、formula/weight/factor/strategy/source/eligibility 版本、current snapshot 使用情况、historical truth 认证状态，以及官方禁用标志。没有这些字段，未来清理、回测、因子证据和动态调权都不可审计。

## current aliases 是 view，不是事实源

R2 明确修正并强化此前的非阻塞措辞：current aliases 只能是 views，不能作为 fact sources，不能变成 historical truth，不能用于 official backtest evidence，只能用于 daily operator convenience。未来它们必须指向带 hash 的 canonical source artifacts，且不得覆盖 canonical historical artifacts。

## historical truth certification 需要什么

历史事实认证需要 as_of_date、run_id、point-in-time input lineage、source artifact hash、必要的 formula/weight/version lineage、factor source history、score component history、source quality history、exclusion/eligibility lineage，并且必须阻断 current snapshot leakage 和 post-as-of source usage。R2 默认认证状态为 `BLOCKED_OR_PARTIAL_UNLESS_PROVEN`。

## registry version 如何绑定未来 run

未来 run 必须绑定 factor_registry_version、strategy_registry_version、formula_version、weight_version、source_policy_version、eligibility_rule_version、risk_policy_version、market_regime_version 和 data_trustworthiness_policy_version。缺失任何关键版本都会阻塞官方回测、因子证据、官方动态调权、官方排名变化和绩效声明。

## 为什么 R3 应该是下一步

R2 已经定义 canonical data layer 和 run manifest 的执行前计划。下一步应为 `V19.20-R3_PRIOR_RESULT_REMAP_TO_CANONICAL_CONTRACT_PLAN`，把 V18/V19 既有结果映射到 canonical usage contract；该步骤仍不得执行物理迁移、重算、绩效声明或官方动态调权。
