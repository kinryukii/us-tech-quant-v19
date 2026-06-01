# V19.20-R5 因子/策略有效性输入可用性审计报告

## 结论

`V19.20-R5_FACTOR_STRATEGY_EFFECTIVENESS_INPUT_AVAILABILITY_AUDIT` 是输入可用性审计，不启动 V20，不创建 V19.21，不删除/移动/归档/迁移文件，不创建官方回测、绩效声明、因子证据、官方动态调权、官方推荐或交易输出。当前状态为 `WARN`。

## 为什么 R5 跟在 R4 后面

R4 已经完成 cleanup dry-run 计划并保持所有执行权限关闭。R5 进入下一类风险：在任何有效性 dry run 或 shadow dynamic adjustment 之前，先确认因子、策略、outcome、benchmark、market regime 和 point-in-time 资格是否具备。

## input availability 的含义

本阶段只检查候选输入是否存在、是否可能支持探索性分析、是否缺少 run_id/as_of_date/hash/version/PIT certification/outcome/sample/benchmark。它不计算收益率，不评估策略表现，也不生成证据。

## 因子与策略概况

因子家族候选输入分布：`{'FUNDAMENTAL': 1, 'TECHNICAL': 13, 'STRATEGY': 7, 'RISK': 12, 'DATA_TRUSTWORTHINESS': 2}`。策略输入候选分布：`{'KDJ_MACD_CONFIRMATION': 1}`。技术、风险、data trustworthiness 通常更容易找到候选 artifact；fundamental、market regime 和 outcome linkage 仍需要更多规范化历史数据。

## 探索性分析可能性

R5 标记的 exploratory-ready/partial 行数为 `3`。这些只表示未来 R6 可以设计 dry-run，不表示官方 backtest、factor evidence 或动态调权可用。

## 官方能力为什么仍阻塞

官方 backtest、factor evidence 和 official dynamic weighting 仍被 PIT lineage、source hash、run_id、as_of_date、formula/weight lineage、factor source history、score history、source quality、eligibility lineage、outcome data、benchmark data 和 sample size 阻塞。

## 未来缺口

下一步需要安全 forward outcome table、QQQ/SPY/VIX 历史、宏观/事件/财报日历、market regime 分类、factor source history、score component history、source quality history、eligibility/exclusion lineage、formula/weight/signal version lineage、样本阈值和 current snapshot leakage checks。

## 下一步

下一内部步骤应为 `V19.20-R6_EXPLORATORY_FACTOR_STRATEGY_EFFECTIVENESS_DRY_RUN_DESIGN`，只设计 dry-run-only exploratory effectiveness analysis，仍不得产生官方回测声明、因子证据或动态调权。
