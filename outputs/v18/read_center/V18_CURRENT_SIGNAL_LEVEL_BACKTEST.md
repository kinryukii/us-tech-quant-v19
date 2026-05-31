# V18.52B Signal-Level Backtest Harness

- STATUS: `WARN`
- Reporting-only, research-only signal-level harness.
- No portfolio backtest, no equity curve, no official trading claims.
- Entry convention: `SAME_DAY_CLOSE_PROXY` unless richer execution data is available.

## Source Gates
- SOURCE_GATE_OK: `TRUE`
- V18_52A_SOURCE_OK: `TRUE`
- V18_36A_SIGNAL_TRACKING_OK: `TRUE`
- D1_SOURCE_OK: `TRUE`
- D2_SOURCE_OK: `TRUE`

## Signal Cohorts
- BASELINE_TOP20 rows: `20`
- PULLBACK_10D_20D rows: `20`
- MOMENTUM_BREAKOUT rows: `20`
- Total rows: `60`

## Forward Coverage
- 5D complete: `0`
- 10D complete: `0`
- 20D complete: `0`
- Partial windows: `0`
- Pending windows: `0`
- Missing windows: `60`

## Caveats
- Survivorship/current-constituent/timestamp/delisted risks are retained.
- D1/D2 remain research-only and are not official ranking factors.
- Results are preliminary and not trading advice.

## Next
- `formal review V18.52B`
