# V19.2 点时特征仓设计报告

## 1) V19.2目标
- 本模块仅做设计与契约定义，不执行回测、不生成动态权重、不生成买卖建议。

## 2) V19.0已验证内容
- V19.0状态: `WARN`，已完成源与特征盘点。

## 3) 为什么需要点时特征仓
- 当前大量字段为快照输出，缺历史as-of链路，必须先做点时结构再做历史重放。

## 4) 提议的Schema
- `feature_values_daily`, `feature_values_event`, `source_availability_daily`, `ticker_universe_daily`, `signal_events_daily`, `risk_flags_daily`。
- `factor_evidence_later`, `dynamic_weight_later`, `simulated_decision_later`为后续模块占位。

## 5) 特征可用性汇总
- total_features: `5271`
- historical_replay_v1_allow: `71`
- factor_evidence_v1_allow: `64`
- dynamic_weighting_v1_allow: `0` (固定为0)
- simulated_buy_sell_v1_allow: `0` (固定为0)

## 6) 阻塞类别
- CURRENT_SNAPSHOT_ONLY_REQUIRES_HISTORICAL_REBUILD: `955`
- UNKNOWN_FEATURE_REQUIRES_MANUAL_REVIEW: `2827`
- HIGH_FUTURE_LEAKAGE_RISK: `0`

## 7) 重建计划
- 已输出11个重建分组，覆盖Top20/Ranked/技术时序/信号/风险/决策/仓位上下文历史化。

## 8) 安全声明
- 未创建回测结果。
- 未创建动态权重。
- 未创建买卖建议。
- 未启用交易执行/券商/下单。

## 9) 下一步
- `V19.3_HISTORICAL_REPLAY_ENGINE_DESIGN`
