# V18.51A Factor Impact / Ablation Audit

- STATUS: `PASS`
- Reporting-only audit. No official ranking logic/weight/trading changes.
- Separates official score components, gates/data-quality filters, risk warnings, report-only and shadow layers.
- D1/D2 are entry-signal research layers and not official ranking factors.

## Source Gates
- SOURCE_GATE_OK: `TRUE`
- CURRENT_TOP20_FOUND: `TRUE`
- CURRENT_RANKED_FOUND: `TRUE`
- TOP20_CHAIN_CONSISTENT_WITH_RANKED: `TRUE`

## Classification Counts
- OFFICIAL_RANKING_FACTOR: `1`
- OFFICIAL_SCORE_COMPONENT: `1`
- GATE_FILTER: `0`
- DATA_QUALITY_FILTER: `16`
- RISK_WARNING: `1`
- ENTRY_SIGNAL: `3`
- REPORT_ONLY: `1`
- SHADOW_ONLY: `1`
- UNKNOWN_OR_UNMAPPED: `13`

## Impact Discrimination
- HIGH_DISCRIMINATION: `4`
- MEDIUM_DISCRIMINATION: `0`
- LOW_DISCRIMINATION: `1`
- LOW_COVERAGE: `0`
- CONSTANT_OR_NEAR_CONSTANT: `0`

## Ablation Limitations
- Exact component ablation is only marked when formula evidence is explicit.
- Where formula evidence is insufficient, proxy sensitivity scenarios are reported without overclaim.

## Next
- Recommend V18.51B Shadow Weight Simulation only after this report is PASS.
