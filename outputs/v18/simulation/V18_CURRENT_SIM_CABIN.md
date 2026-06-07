# V18.8B Current Simulation Cabin

- STATUS: `OK_SIM_CABIN_READY`
- MODE: `SHADOW_ONLY`
- SIM_DATE: `2026-06-02`
- GENERATED_AT: `2026-06-02 12:44:23`
- OFFICIAL_PERMISSION: `OFFICIAL_UNKNOWN_CONSERVATIVE_BLOCK`
- FINAL_ACTION: `BUY_CANDIDATES_REQUIRE_MANUAL_CONFIRMATION`
- BUY_PERMISSION: `UNKNOWN`
- VIX_REGIME: `VIX_NORMAL`
- OFFICIAL_DECISION_IMPACT: `NONE`

## Account

- CASH_USD: `2000.0000`
- MARKET_VALUE_USD: `0.0000`
- EQUITY_USD: `2000.0000`
- REALIZED_PNL_USD: `0.0000`
- UNREALIZED_PNL_USD: `0.0000`
- POSITION_COUNT: `0`
- NEW_TRADE_LOG_ROWS_TODAY: `0`

## Today's Simulation Actions

| action | ticker | quantity | price_usd | notional_usd | reason |
|---|---:|---:|---:|---:|---|
| NO_NEW_ROW | CASH | 0 | 0 | 0 | DUPLICATE_DAILY_ENTRY_ALREADY_EXISTS |

## Current Positions

| ticker | quantity | avg_cost_usd | last_price_usd | market_value_usd | unrealized_pnl_usd |
|---|---:|---:|---:|---:|---:|
| NONE | 0 | 0 | 0 | 0 | 0 |

## Files

- REPORT: `D:\us-tech-quant\outputs\v18\simulation\V18_CURRENT_SIM_CABIN.md`
- READ_FIRST: `D:\us-tech-quant\outputs\v18\simulation\V18_8B_READ_FIRST.txt`
- STATE_ACCOUNT: `D:\us-tech-quant\state\v18\simulation\V18_CURRENT_SIM_ACCOUNT.csv`
- STATE_POSITIONS: `D:\us-tech-quant\state\v18\simulation\V18_CURRENT_PAPER_POSITIONS.csv`
- STATE_TRADE_LOG: `D:\us-tech-quant\state\v18\simulation\V18_CURRENT_PAPER_TRADE_LOG.csv`
- OUTPUT_POSITIONS: `D:\us-tech-quant\outputs\v18\simulation\V18_CURRENT_PAPER_POSITIONS.csv`
- OUTPUT_TRADE_LOG: `D:\us-tech-quant\outputs\v18\simulation\V18_CURRENT_PAPER_TRADE_LOG.csv`
- OUTPUT_PNL: `D:\us-tech-quant\outputs\v18\simulation\V18_CURRENT_PAPER_PNL.csv`

## Interpretation

- This module is shadow-only.
- It does not modify the official decision.
- It records whether the official daily system would allow a simulated trade.
- If official risk gates block buying, the simulation cabin also records no trade.