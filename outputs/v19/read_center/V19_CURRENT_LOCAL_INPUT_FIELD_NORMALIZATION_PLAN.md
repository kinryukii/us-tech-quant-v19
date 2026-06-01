# V19.20-R12 本地输入字段标准化计划报告

## 结论

`V19.20-R12_LOCAL_INPUT_FIELD_NORMALIZATION_PLAN` 已完成字段清单、schema 映射、PIT/run/hash/version 映射、stale-data 与 leakage 检查字段映射，以及字段派生政策。状态为 `WARN`。本阶段没有创建 normalized real rows，也没有下载数据、调用 API、计算收益或生成官方结果。

## 为什么 R12 跟在 R11 后面

R11 找到了本地候选来源和大量字段缺口。R12 的作用是把这些候选字段对齐到 R9 scaffold schema，明确哪些字段可直接映射、哪些缺失、哪些语义暧昧，以及哪些必须继续阻断。

## 字段清单与映射概况

- 本地字段 inventory 行数：`844`
- signal 字段映射行数：`3600`
- outcome 字段映射行数：`3400`
- benchmark 字段映射行数：`1449`
- market regime 字段映射行数：`784`
- normalization blocker 行数：`15`

## 安全边界

Outcome、benchmark、return 和 performance 相关字段只做映射计划，不计算 forward returns、benchmark-relative returns、hit rate、drawdown 或任何 performance metrics。字段派生当前全部不允许执行；尤其禁止从 current alias 推导 historical truth、从文件名推断 certified run_id、填补 benchmark/outcome 数据、或伪造 version lineage。

## 仍然阻断的事项

PIT/run/hash/version binding 仍未认证，stale-data 和 leakage 检查仍未执行，sample metadata 仍未计算。官方 backtest、performance claim、factor evidence、official dynamic weighting、官方权重/排名变更、交易或推荐输出仍全部阻断。

## 下一步

建议下一内部步骤为 `V19.20-R13_NORMALIZED_SCAFFOLD_DRY_RUN_OR_BLOCKER_REVIEW`。R13 只能在映射足够时尝试 normalized scaffold-only dry run；否则继续输出 blocker review。R13 仍不得计算收益、生成官方结果或启用动态调权。
