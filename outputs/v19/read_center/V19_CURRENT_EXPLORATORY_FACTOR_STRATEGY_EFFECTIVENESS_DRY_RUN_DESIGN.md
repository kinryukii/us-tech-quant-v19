# V19.20-R6 探索性因子/策略有效性 dry-run 设计报告

## 结论

`V19.20-R6_EXPLORATORY_FACTOR_STRATEGY_EFFECTIVENESS_DRY_RUN_DESIGN` 只创建探索性 dry-run 设计合同，不计算未来收益、不生成官方回测、不生成绩效声明、不生成官方因子证据、不启用官方动态调权、不改变权重、不生成推荐或交易输出。当前状态为 `WARN`。

## 为什么 R6 跟在 R5 后面

R5 已经审计输入可用性，并发现只有有限的 exploratory partial 资格，官方 backtest、factor evidence 和 dynamic adjustment ready 行数均为 0。R6 因此只设计未来 dry-run 如何计算、如何标注、如何防泄漏，以及哪些输入仍缺失。

## exploratory dry-run design 的含义

R6 定义 future contract：评估粒度、必需信号字段、outcome metric、benchmark normalization、样本质量、PIT/leakage 规则、报告标签和 shadow-only 解释边界。它不是 backtest，也不是 evidence。

## 实体范围

R6 scope 分类统计：`{'EXPLORATORY_SCOPE_BLOCKED': 20, 'CURRENT_SNAPSHOT_ONLY': 32, 'EXPLORATORY_SCOPE_PARTIAL': 3, 'MISSING_OUTCOME_DATA': 8}`。included/partial 只表示未来 R7 可以考虑 dry-run；blocked、current snapshot only、missing outcome/benchmark/PIT 的实体不能计算。

## 指标与归一化

未来指标包括 forward_return_1d/5d/10d/20d、相对 QQQ/SPY 收益、max drawdown、hit rate、avg/median return、sample_count、coverage_ratio、market regime bucket 和 data quality bucket。QQQ/SPY/VIX/risk_on_off/event window 只用于探索性归一化设计，官方用途仍为 FALSE。

## 样本质量与 PIT 安全

未来 dry-run 必须满足最小样本、ticker 多样性、as_of_date 覆盖、benchmark 覆盖、regime 多样性，并对 current snapshot leakage 和 post-as-of leakage 采取零容忍。PIT 至少 partial 才能探索，未来官方用途必须 certified。

## 标签要求

任何未来输出必须标注 EXPLORATORY_ONLY、NOT_OFFICIAL_BACKTEST、NOT_FACTOR_EVIDENCE、NOT_PERFORMANCE_CLAIM、NOT_TRADING_SIGNAL 或 SHADOW_ONLY 等标签，防止被误读为官方结果。

## 为什么官方能力仍阻塞

PIT 未认证、样本不足、benchmark/regime/source hash/run_id/as_of_date/version 缺失、current snapshot leakage 风险，以及 R6 边界本身，都阻止官方 claim、官方 backtest、factor evidence、dynamic weighting 和 trading。

## 下一步

下一内部步骤应为 `V19.20-R7_EXPLORATORY_EFFECTIVENESS_COMPUTATION_DRY_RUN_OR_BLOCKER_REVIEW`。R7 只能在安全时尝试 dry-run-only exploratory computation；否则应生成 blocker review。
