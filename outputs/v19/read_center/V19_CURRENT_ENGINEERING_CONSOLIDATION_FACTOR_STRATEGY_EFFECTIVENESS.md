# V19.20 工程整合、因子策略有效性框架报告

## 结论

`V19.20` 继续属于 V19。它没有启动 V20，也没有执行清理、移动、删除、回测、因子证据、官方调权、官方买卖建议或交易接口行为。当前状态为 `WARN`，原因是本阶段成功创建了工程整合与影子框架，但大量因子仍缺少可审计的 point-in-time 来源、分数历史、版本谱系和前瞻结果数据。

## 本阶段整合内容

- 汇总 V19 既有 READ_FIRST 和 replay/read_center/ops/consolidation 输出。
- 建立全局 artifact inventory 和保守分类。
- 定义统一数据层、canonical schema、run manifest、当前视图与历史事实分离规则。
- 注册六大因子/策略家族，并给出实现缺口、动态调整资格和影子审计框架。
- 建立 V18/V19 既有结果的再接入合同，明确当前引用、历史事实、回测、因子证据和动态调权的边界。
- 识别 cleanup/archive/delete 候选，但不执行任何删除或移动。

## 为什么 V19 继续且 V20 不启动

V19.19 之前已经把 replay readiness 的关键阻塞记录为工程合同。V19.20 发现这些阻塞仍然影响官方有效性评估：当前别名不能当作历史事实，历史 replay 需要 point-in-time lineage，动态权重需要安全历史来源、分数历史、版本谱系、排除/eligibility 谱系、前瞻 outcome 和足够样本。因此本阶段只能建立统一合同和影子框架，不能进入 V20 执行阶段。

## 六大因子家族状态

- `DATA_TRUSTWORTHINESS`: total 5, partial 5, not implemented 0, unknown 0.
- `FUNDAMENTAL`: total 8, partial 2, not implemented 0, unknown 6.
- `MARKET_REGIME`: total 9, partial 9, not implemented 0, unknown 0.
- `RISK`: total 12, partial 3, not implemented 0, unknown 9.
- `STRATEGY`: total 7, partial 0, not implemented 0, unknown 7.
- `TECHNICAL`: total 13, partial 9, not implemented 0, unknown 4.

实现状态汇总：`{'UNKNOWN_REVIEW_REQUIRED': 26, 'PARTIAL': 28}`。`official_weight_change_allowed_now` 对所有因子均为 `FALSE`，`dynamic_adjustment_ready` 对所有因子均为 `FALSE`。

## 官方动态调权为何仍阻塞

官方调权仍被以下条件阻塞：point-in-time lineage 不足、factor source history 不足、score component history 不足、formula/weight version lineage 不足、source quality history 不足、exclusion/eligibility lineage 不足、forward outcome 数据不足、样本不足、current snapshot leakage 风险、performance claim 禁用、official ranking change 禁用、trading 禁用。

## 影子动态调整处理方式

V19.20 只允许影子动作标签：`RAISE_WEIGHT_CANDIDATE`、`LOWER_WEIGHT_CANDIDATE`、`KEEP_BASELINE`、`BLOCK_FACTOR`、`REQUIRE_MORE_SAMPLES`、`PROMOTE_TO_SHADOW_TEST`、`DEMOTE_FROM_SHADOW_TEST`。这些标签不能改变官方权重，不能改变官方排名，也不能生成买卖建议。

## Cleanup 候选

本阶段扫描到 `4000` 个既有 artifact，识别 `637` 个 cleanup/archive/delete 候选。候选只进入 manifest；`delete_allowed_now` 和 `move_allowed_now` 均为 `FALSE`。后续必须人工审查保护基线、current alias、READ_FIRST、accepted review 输出、重复诊断和大型冗余文件后，才能在未来阶段讨论清理执行。

## 受保护内容

- `V18_PROTECTED_TOP20`: exists `TRUE`, prefix match `TRUE`, expected prefix `3DF88113F`.
- `V18_PROTECTED_RANKED`: exists `TRUE`, prefix match `TRUE`, expected prefix `3BDDAB2A`.
- `V18_PROTECTED_ACTION_PACKET`: exists `TRUE`, prefix match `TRUE`, expected prefix `10B8E783`.

V18 受保护基线只做 hash prefix 校验和记录，不重写、不移动、不删除。

## 下一步

建议继续 V19 工程收敛：先审查 V19.20 的统一 schema、run manifest、因子注册表和再接入合同；只有在 lineage、outcome、样本和 no-leakage 条件满足并经正式 gate 批准后，才讨论进入 V20 或执行任何清理/回测/动态调权。
