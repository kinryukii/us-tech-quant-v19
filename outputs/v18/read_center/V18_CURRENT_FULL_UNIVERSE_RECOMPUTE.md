# V18.35D 全总池真实因子/技术/排名重算

- STATUS: `WARN_V18_35D_FULL_UNIVERSE_RECOMPUTE_REVIEW_NEEDED`
- RUN_ID: `V18_35D_20260602_155358`
- GENERATED_AT: `2026-06-02T15:53:58`

## 说明
这不是单纯把 ticker 放进列表，而是对全部 total universe ticker 尝试真实计算。
`calculation_attempted=TRUE` 表示该 ticker 已进入计算尝试；`rank_eligible=TRUE` 表示 factor 和 technical 都成功并完成 ranking merge。
缺价格或历史数据的 ticker 不会被伪造分数，只会写入失败原因。

## 汇总
- raw universe token count: `336`
- sanitized universe count: `323`
- invalid pseudo ticker count: `0`
- invalid pseudo tickers: ``
- universe source rejected token count: `13`
- universe source rejected token sample: `0, 105, 11, 20, 250, 252, 303, 318, 323, 325, TICKER, TICKERS, TRUE`
- yfinance failed ticker count raw: `5`
- yfinance failed tickers: `CDTX, CFLT, COG, JFROG, MPW`
- price unavailable excluded count: `5`
- price unavailable excluded tickers: `CDTX, CFLT, COG, JFROG, MPW`
- current price refresh blocking failed ticker count: `0`
- targeted stale retry attempted/success/still stale: `0` / `0` / `0`
- targeted stale retry still stale tickers: ``
- 总池数量: `323`
- 实际尝试计算数量: `323`
- price data available/missing: `318` / `5`
- factor success/failure: `318` / `5`
- technical success/failure: `318` / `5`
- ranking merge success/failure: `318` / `5`
- rank eligible/ineligible: `318` / `5`
- recomputed ranked latest_price_date distribution: `2026-06-01=318`
- yfinance recompute date validation ok: `TRUE`
- apply executed: `TRUE`
- backup path: `D:\us-tech-quant\archive\v18\full_universe_recompute_backups\V18_35D_20260602_155358`
- expected freeze not expanded yet: `FALSE`

## Failure Buckets
| bucket | count |
| --- | ---: |
| `UNAVAILABLE_PRICE_DATA_EXCLUDED` | 5 |

## Failed Ticker Samples
| ticker | bucket | reason |
| --- | --- | --- |
| `CDTX` | `UNAVAILABLE_PRICE_DATA_EXCLUDED` | yfinance returned empty data |
| `CFLT` | `UNAVAILABLE_PRICE_DATA_EXCLUDED` | yfinance returned empty data |
| `COG` | `UNAVAILABLE_PRICE_DATA_EXCLUDED` | yfinance returned empty data |
| `JFROG` | `UNAVAILABLE_PRICE_DATA_EXCLUDED` | yfinance returned empty data |
| `MPW` | `UNAVAILABLE_PRICE_DATA_EXCLUDED` | yfinance returned empty data |

## Top 20 Recomputed Candidates
| rank | ticker | score | latest_price_date |
| ---: | --- | ---: | --- |
| 1 | `INTC` | 58.005333 | 2026-06-01 |
| 2 | `WOLF` | 54.386338 | 2026-06-01 |
| 3 | `SITM` | 54.273376 | 2026-06-01 |
| 4 | `VIAV` | 53.043011 | 2026-06-01 |
| 5 | `BE` | 52.720759 | 2026-06-01 |
| 6 | `TSEM` | 50.839022 | 2026-06-01 |
| 7 | `POWL` | 50.686501 | 2026-06-01 |
| 8 | `TTMI` | 50.344505 | 2026-06-01 |
| 9 | `CIEN` | 50.31216 | 2026-06-01 |
| 10 | `IRDM` | 50.22904 | 2026-06-01 |
| 11 | `AEHR` | 50.059573 | 2026-06-01 |
| 12 | `ICHR` | 49.224428 | 2026-06-01 |
| 13 | `FORM` | 48.979118 | 2026-06-01 |
| 14 | `STM` | 48.805173 | 2026-06-01 |
| 15 | `GLW` | 48.579454 | 2026-06-01 |
| 16 | `BW` | 48.308567 | 2026-06-01 |
| 17 | `LITE` | 48.1774 | 2026-06-01 |
| 18 | `ACLS` | 47.958803 | 2026-06-01 |
| 19 | `SOXL` | 47.0 | 2026-06-01 |
| 20 | `ON` | 46.812089 | 2026-06-01 |

## Operator Next Action
- 若 rank_ineligible 仍较多，先补 price_cache/full history，再重跑本步骤。
- 如 apply 后 full candidates 大于 freeze count，这是预期状态：本任务不扩展 freeze ledger。
- freeze 扩展需要单独任务和备份策略。

## Final Conclusion
All total universe tickers were attempted.
No fake scores were created.
No trading/order/account/freeze logic was modified.
`AUTO_TRADE DISABLED`, `AUTO_SELL DISABLED`, `OFFICIAL_DECISION_IMPACT NONE`.
