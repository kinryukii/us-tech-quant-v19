# V19.20-R8 有效性输入 backlog 与数据收集计划报告

## 结论

`V19.20-R8_EFFECTIVENESS_INPUT_BACKLOG_AND_DATA_COLLECTION_PLAN` 将 R7 的 blocker review 转换为具体输入 backlog 和数据收集/脚手架设计要求。R8 不启动 V20，不创建 V19.21，不下载外部数据，不创建 outcome table，不删除/移动/归档/迁移文件，也不创建官方回测、绩效声明、因子证据、官方动态调权、推荐或交易输出。状态为 `WARN`。

## 为什么 R8 跟在 R7 后面

R7 尝试严格探索性计算，但由于缺少安全 outcome、benchmark、run_id、source hash、PIT certification 和 sample metadata，只能生成 blocker review。R8 的任务是把这些 blocker 拆成可执行前的输入需求。

## 缺失输入

关键缺口包括 clean signal table、ticker、as_of_date、run_id、source hash、forward outcome fields、future price windows、QQQ/SPY benchmark、VIX/regime fields、formula/weight/factor/strategy version binding、sample metadata、stale-data flags 和 leakage check fields。

## 安全 outcome table

未来 outcome table 必须包含 signal_as_of_date、signal_run_id、signal_artifact_hash、forward horizon、entry/exit reference price、forward_return、drawdown/runup、benchmark return、relative return、price/benchmark source hash、PIT/leakage/data-quality/sample-quality 字段。R8 只定义字段，不创建实际 outcome rows。

## benchmark 与 market regime

P0 benchmark 是 QQQ/SPY；VIX、risk_on_off、QQQ/SPY trend regime、CPI/FOMC/NFP/event windows、earnings season 和 quarter-end rebalance 是后续 regime 分层输入。R8 不下载任何外部数据。

## signal table 与 PIT/run/hash/version

未来 signal table 必须绑定 entity、ticker、as_of_date、run_id、source artifact/hash、signal/score/rank、factor/strategy registry version、formula/weight/source/eligibility version、stale flag、leakage status 和 valid-for-* flags。

## stale-data 与 leakage

未来必须实现价格日期对齐、stale ticker、missing/delisted ticker、mixed-date ranking、current alias as source、post-as-of price/benchmark/event leakage、current snapshot field in historical row、outcome window 和 benchmark window 对齐检查。

## 最小 unblock plan

最小路径是先定义 clean signal schema，识别候选信号源，绑定 ticker/as_of/run/hash，建立或识别 forward price windows 和 QQQ/SPY windows，加入 stale/leakage checks 和 sample metadata，再以 exploratory-only 标签重新运行 blocker review，最后才尝试 R7-style computation。

## 官方能力仍阻塞

官方 backtest、performance claim、factor evidence 和 dynamic adjustment 仍被 PIT/outcome/benchmark/sample/lineage/source-quality/eligibility/formal-promotion 阻塞，且 R8 边界本身禁止官方结果。

## 下一步

下一内部步骤应为 `V19.20-R9_SIGNAL_OUTCOME_BENCHMARK_SCAFFOLD_PLAN`，即设计 signal/outcome/benchmark scaffold。该步骤仍不能下载数据、创建官方结果或启用动态调权。
