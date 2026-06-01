# V19.8 历史Top20/Ranked快照重建设计报告

## 1) V19.8目的
- 设计安全的历史Top20/Ranked重建契约与可行性评估，不执行重建。

## 2) V19.7已证明内容
- V19.7 已完成价格/Universe as_of dry-run诊断，但Top20/Ranked历史层缺失，真实重放仍阻塞。

## 3) 为什么需要历史Top20/Ranked序列
- 没有历史排名快照序列，就无法构建可信的历史as_of重放输入。

## 4) Source inventory摘要
- inventory行数: `100`，有效候选源数: `1`，历史序列候选数: `0`。

## 5) 重建契约摘要
- 定义了未来历史ranked/top20序列、source availability、validation log 的合同结构，V19.8不创建这些未来输出。

## 6) 重建方法
- 支持设计评估：历史档案法、点时特征重算法、V18 as_of重放法、当前捕获基准法、手工导入法。
- 明确阻断：价格单源重建（METHOD_E）永不允许执行。

## 7) No-future-data护栏
- 明确要求 as_of_date、snapshot_timestamp、source_lineage，对 current capture 作为历史真值的行为进行硬阻断。

## 8) 可行性矩阵摘要
- historical_ranked_rebuild_ready=`FALSE`，historical_top20_rebuild_ready=`FALSE`。
- current_capture_reference_ready=`TRUE`（仅基准引用）。

## 9) 阻塞项
- 关键阻塞：真实历史ranked/top20序列缺失、as_of lineage不足、pipeline replay未验证。

## 10) 当前是否可执行历史重建
- 可执行状态: ranked=`FALSE`, top20=`FALSE`。

## 11) 推荐下一步
- `V19.9_POINT_IN_TIME_RANKED_RECOMPUTE_DESIGN`

## 12) 安全声明
- 未创建历史快照。
- 未执行重放。
- 未创建 replay feature matrix。
- 未计算 forward returns。
- 未创建 factor evidence。
- 未创建 dynamic weight。
- 未创建 simulated buy/sell。
- 未创建官方推荐。
- 未启用交易执行。
- 未创建绩效结论。
