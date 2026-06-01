# V19.20-R9 signal/outcome/benchmark scaffold 计划报告

## 结论

`V19.20-R9_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_PLAN` 只创建 scaffold schema 与 dry-run 规则，不启动 V20，不创建 V19.21，不下载外部数据，不创建真实 signal/outcome/benchmark/regime 行，不计算 forward returns、benchmark-relative returns 或 performance metrics。状态为 `WARN`。

## 为什么 R9 跟在 R8 后面

R8 已把 R7 blocker 转成输入 backlog。R9 进一步把 backlog 变成三类核心输入层的脚手架：clean signal table、safe outcome table、benchmark/market-regime table，并补齐 PIT/run/hash/version、stale-data、leakage 和 sample metadata scaffolds。

## scaffold 的含义

scaffold 是未来数据行的字段合同、校验规则和 dry-run 范围，不是实际数据。它允许后续阶段判断本地安全输入是否足够生成 scaffold-only rows。

## signal/outcome/benchmark/regime 字段

Signal scaffold 需要 entity/ticker/as_of/run/source hash、signal/score/rank、registry/formula/weight/source/eligibility/risk/regime/trustworthiness version、PIT 与 leakage 状态。Outcome scaffold 需要 signal linkage、forward window、entry/exit reference price、returns/drawdown/runup、benchmark linkage 和 quality flags。Benchmark/regime scaffold 需要 QQQ/SPY/IWM/SOXX/VTI 与 VIX/event/regime 的 as_of、source hash、run_id 和 PIT 字段。

## 安全规则

PIT/run/hash binding、version binding、stale-data checks、leakage checks 和 sample metadata 都是未来计算前置条件。任何缺失都会阻塞探索性计算或官方用途。官方用途在 R9 全部为 FALSE。

## 官方结果仍阻塞

R9 不创建 official backtest、performance claim、factor evidence、dynamic weighting、official recommendation 或 trading signal。真实数据生成、forward return 计算和性能指标计算全部列入 blocked real data actions。

## 下一步

下一内部步骤应为 `V19.20-R10_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW`。R10 只能在本地安全输入存在时尝试 scaffold-only dry run；否则应输出 blocker review。
