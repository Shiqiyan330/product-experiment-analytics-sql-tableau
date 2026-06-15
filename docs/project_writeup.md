# A/B Test Dashboard Project Writeup

## 1. Project Goal

This project simulates a product analytics workflow for an A/B experiment. The goal is not only to calculate metric differences, but to help a product team decide whether an experimental strategy is ready to launch.

The dashboard answers five questions:

1. Was traffic allocation reliable?
2. Did the treatment group improve key metrics?
3. Where did the funnel change?
4. Which segments performed best?
5. What decision should the team make next?

## 2. Data And Pipeline

The project uses analysis-ready user, event, assignment, and order tables under `data/analysis/`.

The SQL pipeline creates experiment marts for:

- SRM and traffic split checks.
- Core experiment metrics.
- Funnel steps.
- Segment diagnostics.
- Statistical tests.
- Recommendation inputs.

The Tableau-facing layer is exported as Chinese-labeled CSV files under `exports/tableau/manual_dashboard_*.csv`. This keeps the dashboard easy to build manually in Tableau while preserving a reproducible SQL/Python pipeline.

## 3. Metric Logic

The dashboard separates upstream engagement, downstream conversion, and business value:

- CTR measures whether the new strategy attracts more clicks.
- Purchase rate measures whether clicks convert into transactions.
- Retention rate checks whether users return after assignment.
- ARPU gives a directional read on revenue quality.

This separation matters because a product change can improve clicks without improving purchases. In that case, the right decision is usually not a full launch, but more focused iteration.

## 4. Statistical Design

CTR, purchase rate, and retention rate are binary conversion metrics, so the project uses a two-sample proportion z-test.

Dashboard convention:

- `alpha = 0.05`
- p-value is shown directly in the statistical evidence table.
- A metric is considered significant only when `p < 0.05`.
- ARPU is treated as a directional business metric, not the primary statistical test.

Current results:

| Metric | p-value | Interpretation |
| --- | ---: | --- |
| CTR | 0.003 | Significant positive lift |
| Purchase rate | 0.231 | Not statistically significant |
| Retention rate | 0.115 | Not statistically significant |

## 5. Dashboard Story

The Tableau dashboard is designed as an experiment command center.

The top KPI area gives an immediate answer on whether the experiment looks promising. The funnel section then explains where the behavior changed. Segment ranking and the detail table help identify which user groups should be studied further. The statistical evidence table prevents the dashboard from overclaiming an effect that is only directional.

The intended readout is:

> The treatment significantly improves click-through rate, but purchase and retention effects are not statistically significant. The product team should avoid a full launch based only on CTR, continue a controlled rollout, and monitor downstream conversion and ARPU.

## 6. What This Project Demonstrates

This repository demonstrates:

- SQL metric modeling for product experiments.
- A/B test interpretation with significance thresholds.
- Funnel and segment decomposition.
- Tableau dashboard design for decision support.
- Reproducible analysis packaging with scripts and tests.

## 7. Resume-Safe Summary

Built a SQL + Tableau A/B experiment analytics project covering SRM checks, conversion funnel metrics, segment diagnostics, two-sample proportion z-tests, and a Tableau Public decision dashboard. The final readout identified statistically significant CTR lift while purchase and retention metrics remained inconclusive, leading to a controlled rollout recommendation.

