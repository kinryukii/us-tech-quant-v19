# V19.9 点时排名重算设计报告

## 1) 目的
- 本补丁仅产出设计与约束文档，不执行点时重算。

## 2) V19.8 结论确认
- V19.8 状态：`WARN`。
- 历史 ranked 序列与历史 Top20 序列均未就绪（NOT_READY）。
- current capture 仅可参考：`TRUE`。
- price-only 重建保持阻断：`TRUE`。

## 3) 点时重算输入契约
- 定义 as_of 日期集、as_of universe、as_of 前价格、因子源历史、评分组件历史、源质量历史、版本化公式/权重、以及 as_of 排除与资格规则。
- 明确当前 Top20/当前 ranked 文件仅用于参考与对比，禁止作为历史真值。

## 4) 方法设计
- 包含 universe 选择、特征装配、因子评分、综合分重建、排序、TopN 选择、与当前参考对比验证。
- 明确：在执行审批前，replay handoff 必须保持阻断。

## 5) 无未来数据护栏
- 显式阻断：当前分数泄漏、当前排名泄漏、当前 Top20 泄漏、post-as_of 价格数据、post-as_of 事件/风险/源质量/新闻数据。
- 显式阻断：forward returns、factor evidence 生成、dynamic weights、simulated buy/sell、官方推荐生成、broker/order/trading 行为、price-only 排名重建。
- 显式阻断：在必需历史输入未完整前，禁止执行重算。

## 6) 执行就绪性
- 当前结论保持 NOT_READY；V19.9 不允许执行点时重算。

## 7) 安全声明
- 未执行点时重算。
- 未创建历史 ranked 候选。
- 未创建历史 Top20 快照。
- 未创建 replay feature matrix。
- 未计算 forward returns。
- 未生成 factor evidence。
- 未创建 dynamic weights。
- 未创建 simulated buy/sell 决策。
- 未创建官方推荐。
- 未发生 broker/order/trading 行为。
- 未创建性能结论。

## 8) 下一步建议
- `V19.10_RECOMPUTE_INPUT_AVAILABILITY_AUDIT`
