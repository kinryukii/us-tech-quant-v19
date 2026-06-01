# V19.0 Active Source & Universal Factor Registry

## 1) V19目标
- V19起点仅做盘点与分类：活动数据源、通用因子/信号/风险字段、点时可用性。

## 2) 扫描范围
- 扫描文件数: `1102`
- 字段注册条目: `5271`

## 3) 必需源状态
- V18最终封印文件存在: `TRUE` (`WARN_ACCEPTED_WITH_LIMITATIONS`)
- Current Top20 行数: `20`
- Current Ranked 行数: `317`

## 4) 可选源状态
- OPTIONAL_MISSING 数量: `2`

## 5) 因子角色分布
- UNKNOWN_REVIEW_REQUIRED: 2827
- DATA_QUALITY_GATE: 498
- TIMING_SIGNAL: 478
- DATE_FIELD: 409
- IDENTIFIER: 313
- ALPHA_CANDIDATE: 292
- RISK_FEATURE: 169
- OUTPUT_ACTION_STATE: 140
- POSITION_SCALER_CANDIDATE: 99
- AUDIT_ONLY: 32
- EXIT_SIGNAL_CANDIDATE: 14

## 6) 点时(Point-in-time)就绪
- point_in_time_ready_now: `72` / `5271`
- requires_historical_rebuild: `1052`
- high_future_leakage_risk: `770`

## 7) 可进入未来回测的字段
- can_enter_backtest_now_count: `0`

## 8) 可进入未来动态权重的字段
- can_enter_dynamic_weighting_now_count: `0`

## 9) 被泄漏风险/历史重建阻塞的字段
- blocked_by_rebuild_or_leakage: `1822`

## 10) 边界声明
- 本补丁未创建动态权重、未修改官方排名、未创建买卖建议、未启用交易执行。

## 11) 下一步
- 推荐进入 `V19.2_POINT_IN_TIME_FEATURE_STORE_DESIGN`。
