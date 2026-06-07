# US Tech Quant Research System

A research-first quantitative equity analysis system for U.S. technology and growth stocks.

This repository contains the current development snapshot of a multi-stage quantitative research pipeline. The system is designed to support factor research, candidate ranking, market-context analysis, backtest preparation, evidence accumulation, and daily research reporting.

The project is currently under active development. The latest clean GitHub snapshot is stored on the `v19` branch and includes the V20 research pipeline progress through **V20.88**.

---

## Project Status

**Current status:** Active development / research-only system
**Latest clean GitHub branch:** `v19`
**Latest included V20 stage:** V20.88
**Trading mode:** Research-only, no automatic trading
**Official recommendation mode:** Not enabled
**Automatic portfolio execution:** Not enabled

This system is not a production trading bot. It is a research and decision-support framework. All current outputs should be treated as research evidence, diagnostics, and operator-review material.

---

## Current Development Stage

The project has moved beyond a simple ranking table. The current V20 pipeline includes:

* candidate universe preparation;
* current market price refresh;
* normalized research dataset construction;
* factor scoring and factor evidence layers;
* entry-strategy backtest preparation;
* random as-of backtest experiments;
* factor effectiveness ablation;
* shadow dynamic weighting research;
* daily one-click research runner;
* operator-review reports;
* user-readable research reports;
* multi-run observation framework;
* promotion readiness gate;
* market regime evidence export;
* downside risk evidence export;
* benchmark comparison evidence export.

The system is currently in the **evidence validation and research-gate phase**.
This means the framework can generate structured research outputs, but it is still blocked from producing official trading recommendations until enough multi-run and multi-path evidence has accumulated.

---

## Version Progress Overview

### V18 / V19 Foundation

V18 and V19 established the earlier research framework, including:

* full-universe candidate generation;
* stable daily research outputs;
* factor registry design;
* official and shadow book separation;
* current price refresh integration;
* initial trade-readiness and research-readiness reports.

V19 acts as a framework handoff layer before the deeper V20 research pipeline.

---

### V20 Main Pipeline Progress

V20 is the current active research pipeline.

Major completed areas include:

| Area                                     | Status                                                  |
| ---------------------------------------- | ------------------------------------------------------- |
| Normalized research dataset              | Completed                                               |
| Factor research dataset                  | Completed                                               |
| Factor evidence layer                    | Completed                                               |
| Factor score layer                       | Completed                                               |
| Yahoo current price refresh              | Completed                                               |
| Benchmark price refresh                  | Completed                                               |
| Backtest input preparation               | Completed                                               |
| Entry strategy matrix                    | Completed                                               |
| Factor effectiveness ablation            | Completed                                               |
| Shadow dynamic weighting design          | Completed                                               |
| Portfolio-level exploratory backtest     | Completed                                               |
| Daily operator report                    | Completed                                               |
| Daily one-click research runner          | Completed                                               |
| User-readable current decision report    | Completed                                               |
| Multi-run observation framework          | Completed, but evidence still limited                   |
| Candidate dynamic weight dry-run         | Completed, blocked from official promotion              |
| Context rerank overlay                   | Completed as research layer                             |
| Buy-zone distance layer                  | Completed as research layer                             |
| Market regime refresh layer              | Completed                                               |
| Leveraged ETF rotation research design   | Completed as research-only layer                        |
| Multi-path strategy benchmark validation | Implemented, currently blocked by insufficient evidence |
| Certified multi-path evidence export     | Implemented, partial coverage                           |
| Evidence gap closure planner             | Completed                                               |
| Regime-conditioned evidence export       | Completed, partial coverage                             |
| Downside risk evidence export            | Completed, partial coverage                             |
| Benchmark comparison evidence export     | Completed, partial coverage                             |

---

## Latest Included Stages

The current clean GitHub snapshot includes development through:

* **V20.73** Current context research rerank dry-run
* **V20.73-R1** Context rerank sanity and guardrail patch
* **V20.74** Daily operation report with context rerank integration
* **V20.75** Daily rank change attribution
* **V20.76** Overlay-to-shadow operational rank dry-run
* **V20.77** Dynamic buy-zone distance layer
* **V20.77-R1** Real technical buy-zone refresh
* **V20.78** Price-sensitive technical factor recompute layer
* **V20.79** Market regime refresh layer
* **V20.79A** Leveraged ETF rotation universe and signal design
* **V20.79A-R1** Controlled ETF pair cache attachment
* **V20.80** Ranking delta diagnostic
* **V20.81** Current score lineage overlay binding audit
* **V20.82** Multi-path strategy benchmark validation layer
* **V20.83** Authoritative official current ranking export
* **V20.84** Certified multi-path evidence export layer
* **V20.85** Multi-path evidence gap closure planner
* **V20.86** Regime-conditioned evidence export
* **V20.87** Downside risk evidence export
* **V20.88** Certified benchmark comparison evidence export

---

## Current Blocking Points

The system intentionally blocks official promotion in several areas.

Current major blockers:

1. **Insufficient multi-run history**
   The system needs more daily observations before shadow feedback can be promoted to official weighting logic.

2. **Insufficient multi-path evidence**
   V20.82 is implemented but remains blocked because the multi-path validation evidence is not yet strong enough.

3. **Partial ETF rotation evidence**
   Leveraged ETF rotation research exists, but it is not certified for official use.

4. **Partial coverage in evidence exports**
   V20.86, V20.87, and V20.88 successfully export evidence, but coverage is still partial.

5. **Official recommendation gate remains closed**
   The system does not yet produce official buy/sell recommendations or portfolio actions.

These are deliberate safety and research-governance constraints, not runtime failures.

---

## Repository Snapshot Note

The `v19` branch is a clean GitHub snapshot through V20.88.

Large generated datasets and row-level backtest outputs are intentionally excluded from this GitHub snapshot because they exceed normal GitHub repository size limits. The repository focuses on:

* source scripts;
* PowerShell runners;
* test files;
* compact CSV summaries;
* markdown research reports;
* manifests;
* current-stage outputs.

Large generated research artifacts should be stored separately through local storage, release artifacts, cloud storage, or Git LFS if needed in the future.

---

## Repository Structure

Typical project structure:

```text
scripts/
  v20/
    v20_xx_*.py
    test_v20_xx_*.py
    run_v20_xx_*.ps1

outputs/
  v20/
    consolidation/
    read_center/
    ops/

inputs/
  v20/
    current_market/
    outcome_benchmark/

state/
  v18/
  v20/

archive/
  v18/
```

Main file categories:

| Path                         | Purpose                               |
| ---------------------------- | ------------------------------------- |
| `scripts/v20/*.py`           | V20 stage implementation scripts      |
| `scripts/v20/test_v20_*.py`  | stage-level validation tests          |
| `scripts/v20/run_v20_*.ps1`  | PowerShell wrappers                   |
| `outputs/v20/consolidation/` | structured CSV / JSON outputs         |
| `outputs/v20/read_center/`   | human-readable markdown reports       |
| `outputs/v20/ops/`           | manifests, run logs, read-first files |
| `inputs/v20/`                | staged input data and market cache    |
| `state/v20/`                 | persistent state and provider cache   |

---

## Validation Pattern

Most V20 stages follow a strict validation pattern:

1. Python compile check;
2. PowerShell parser check;
3. wrapper execution;
4. required output check;
5. manifest validation;
6. policy-boundary check;
7. test script execution;
8. current alias generation;
9. final status summary.

This structure is used to keep research outputs auditable and reproducible.

---

## Current System Philosophy

The system follows a research-first design:

* no automatic trading;
* no hidden portfolio mutation;
* no official recommendation without gate approval;
* clear separation between shadow research and operator-accepted decisions;
* evidence accumulation before promotion;
* explicit blocker reporting;
* current market snapshot and historical backtest logic are kept separate;
* partial coverage must be labeled instead of silently treated as complete.

---

## V20 Development Plan

The next development phase should focus on practical usability and evidence completion.

### Priority 1: Practical Daily Read Layer

Planned objective:

Create a daily practical research layer that converts existing V20 outputs into a directly readable decision-support table.

Expected outputs may include:

* current Top 20 research candidates;
* relative strength versus QQQ / SPY;
* buy-zone status;
* chase-risk label;
* downside-risk label;
* regime-adjusted caution label;
* practical action bias, such as observe, wait for pullback, small-size watch, or avoid;
* explanation column for operator review.

This layer should remain research-only and should not bypass official recommendation gates.

---

### Priority 2: Buy-Zone and Pullback Distance Upgrade

Planned objective:

Improve the dynamic buy-zone system with more price-sensitive technical logic.

Target features:

* MA10 / MA20 / MA50 reference zones;
* ATR-based distance;
* recent high drawdown;
* extension / overheat detection;
* near-entry watchlist;
* high-rank-but-not-buyable table;
* invalid buy-zone reason.

---

### Priority 3: Multi-Path Evidence Completion

Planned objective:

Close the evidence gaps identified by V20.82 to V20.85.

Target work:

* identify missing required evidence paths;
* improve benchmark strategy comparison coverage;
* improve ETF rotation evidence certification;
* strengthen factor multi-path validation;
* keep promotion blocked until requirements are actually satisfied.

---

### Priority 4: Regime, Downside Risk, and Benchmark Coverage Expansion

Planned objective:

Expand partial coverage in V20.86, V20.87, and V20.88.

Target work:

* wider regime bucket coverage;
* deeper downside-risk component coverage;
* more complete benchmark comparison evidence;
* stronger input binding audits;
* improved component evidence matrix.

---

### Priority 5: Multi-Run Observation Accumulation

Planned objective:

Accumulate enough daily research runs to support future promotion decisions.

Target work:

* run daily current research pipeline;
* append run observations;
* evaluate factor stability;
* evaluate entry-strategy stability;
* evaluate regime-conditioned effectiveness;
* keep dynamic weighting in dry-run mode until evidence is sufficient.

---

## Not Yet Implemented / Not Yet Enabled

The following are intentionally not enabled:

* official buy / sell recommendation engine;
* automatic portfolio rebalancing;
* automatic broker integration;
* real-money trade execution;
* fully certified dynamic factor weighting;
* fully certified ETF rotation strategy;
* production-grade risk engine;
* production-grade order management system.

---

## Intended Use

This repository is intended for:

* quantitative research development;
* factor research experiments;
* ranking pipeline design;
* backtest infrastructure research;
* research report generation;
* market context diagnostics;
* operator-reviewed decision support.

It is not intended to be used as a standalone automated trading system.

---

## Disclaimer

This project is for research and educational purposes only.
It does not provide financial advice, investment recommendations, or automated trading instructions.
All outputs require independent review before any real-world decision is made.
