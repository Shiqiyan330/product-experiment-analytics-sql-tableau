# Experiment Readout

## Experiment

- Name: homepage_recommendation_v1
- Data source: deterministic simulated product experiment data unless replaced by a Kaggle dataset.
- Primary metric: purchase rate
- Guardrail metric: ARPU
- Diagnostic metrics: CTR, activation rate, retention rate, segment lift

## Current Result From Kaggle Marketing A/B Data

When `kagglehub` access is available, the project downloads `faviovaz/marketing-ab-testing` and normalizes `marketing_AB.csv` into the canonical analysis tables.

- SRM context: the source data is heavily imbalanced between PSA/control and ad/treatment groups, so the traffic allocation should be discussed as a dataset limitation rather than a clean 50/50 product experiment.
- Purchase rate: treatment is higher than control in the current export.
- Statistical tests: `mart_statistical_tests.csv` reports positive purchase-rate lift with a 95% confidence interval above zero in the current Kaggle run.
- Recommendation: launch for the campaign conversion metric, with caveats that CTR, revenue, and retention are unavailable in this Kaggle dataset.

When Kaggle access is unavailable, the project falls back to deterministic simulated data so the SQL and Tableau workflow remains reproducible offline.

## Readout Structure

1. Check whether variant allocation looks trustworthy.
2. Compare headline metrics between control and treatment.
3. Identify funnel stage movement.
4. Diagnose segment-level differences.
5. Recommend launch, iterate, or hold.

## Limitations

If using synthetic data, this project demonstrates analytical workflow rather than real company impact. If using Kaggle data, document whether treatment assignment is real or simulated.
