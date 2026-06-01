# V19.11 缺失历史输入重建计划报告

## 1) 目的
- V19.11 为规划层（PLANNING_ONLY/REPORTING_ONLY/DESIGN_ONLY），仅输出缺失历史输入的重建计划，不执行重建与重算。

## 2) 安全边界
- 未执行历史输入重建。
- 未执行点时重算。
- 未创建历史 ranked/Top20。
- 未创建 replay feature matrix。
- 未计算 forward returns、未生成 factor evidence。
- 未创建 dynamic weights、simulated buy/sell、官方推荐。
- 未发生 broker/order/trading 行为，未创建性能结论。

## 3) 缺失输入总结
- 需优先补齐：FACTOR_SOURCE_HISTORY、SCORE_COMPONENT_HISTORY、RANKING_FORMULA_AND_WEIGHT_VERSION、SOURCE_QUALITY_HISTORY、EXCLUSION_AND_ELIGIBILITY_RULES。
- AS_OF_CALENDAR 仍需执行就绪校验。
- CURRENT_ALIASES_REFERENCE_ONLY 永远不能作为历史真值。
- PRICE_HISTORY_UP_TO_AS_OF 与 TICKER_UNIVERSE_AS_OF 目前仅作为可用依赖层。

## 4) 为什么重算仍被阻断
- 缺少关键历史输入链路与 as_of 时间戳谱系，无法满足无未来数据约束。
- price-only 重建被硬阻断，current aliases 仅可参考。

## 5) 安全分期路线
- V19.12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD
- V19.13_SCORE_COMPONENT_HISTORY_REBUILD_PLAN
- V19.14_FORMULA_WEIGHT_VERSION_LINEAGE_REBUILD
- V19.15_SOURCE_QUALITY_HISTORY_REBUILD
- V19.16_EXCLUSION_ELIGIBILITY_LINEAGE_REBUILD
- V19.17_RECOMPUTE_DRY_RUN_READINESS_REVIEW

## 6) 下一步建议
- `V19.12_FACTOR_SOURCE_HISTORY_REBUILD_PLAN_OR_MINIMAL_REBUILD`
