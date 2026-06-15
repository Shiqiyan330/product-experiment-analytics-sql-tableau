# Product Experiment Analytics: SQL + Tableau A/B Test

Tableau Public: [AB-test dashboard](https://public.tableau.com/app/profile/.81716061/viz/final_17815542884280/AB-test?publish=yes)

![Tableau Public dashboard](assets/tableau_public_dashboard_full.png)

## Project Overview

This repository is a reproducible product experiment analytics project. It turns user-level experiment data into SQL marts, statistical evidence tables, and a Tableau Public dashboard for deciding whether a product strategy should be launched, iterated, or held.

The project is designed around a product analytics interview scenario: diagnose an A/B test, validate traffic quality, compare funnel movement, identify high-performing user segments, and communicate the decision in a dashboard.

## Business Questions

1. Is the experiment traffic split trustworthy?
2. Did the treatment group improve product engagement or conversion?
3. Which funnel stage changed the most?
4. Which user segments contributed the strongest performance?
5. Is the evidence strong enough to launch, or should the team continue testing?

## Key Result

The current dashboard shows that the treatment group has a statistically significant lift in click-through rate, while purchase rate and retention rate are not statistically significant at `alpha = 0.05`.

Recommended interpretation:

> The treatment improves upstream engagement, but downstream purchase and retention evidence is not yet strong enough for a full launch. A safer decision is to continue a small traffic rollout, monitor purchase/retention/ARPU, and extend the experiment before scaling.

## Analytics Workflow

The workflow has four layers:

1. Data preparation: normalize raw or synthetic experiment data into analysis tables.
2. SQL marts: compute SRM, KPI, funnel, segment, and statistical-test tables.
3. Tableau data package: export Chinese-labeled CSV tables for manual Tableau dashboard construction.
4. Dashboard communication: publish a Tableau Public dashboard with KPI cards, funnel movement, segment diagnosis, and statistical evidence.

```text
data/analysis/*.csv
        |
        v
sql/*.sql
        |
        v
exports/tableau/manual_dashboard_*.csv
        |
        v
tableau/final_dashboard.twb + Tableau Public
```

## Repository Structure

```text
assets/
  tableau_public_dashboard_full.png      # Published dashboard screenshot

data/
  analysis/                              # Analysis-ready CSV tables
  raw/README.md                          # Raw data instructions

docs/
  experiment_readout.md                  # Experiment interpretation template
  kaggle_data_assessment.md              # Kaggle dataset suitability notes
  metric_dictionary.md                   # Metric definitions
  project_writeup.md                     # Full project thinking and dashboard story
  tableau_dashboard_build_guide.md       # Tableau build steps
  tableau_dashboard_spec.md              # Dashboard design spec
  tableau_manual_data_guide.md           # Manual Tableau data guide

exports/tableau/
  manual_dashboard_*.csv                 # Final Tableau-ready data package

scripts/
  prepare_analysis_data.py               # Build analysis tables
  run_sql_pipeline.py                    # Run DuckDB SQL pipeline
  build_tableau_manual_dataset.py        # Build Chinese Tableau CSV package
  check_outputs.py                       # Validate outputs

sql/
  00_create_schema.sql
  10_core_marts.sql
  20_export_tableau.sql

tableau/
  final_dashboard.twb                    # Tableau workbook used for publication

tests/
  test_*.py                              # Reproducibility checks
```

## Metrics And Tests

Core metrics:

- CTR: `click_users / exposure_users`
- Purchase rate: `purchase_users / exposure_users`
- Retention rate: `retained_users / assigned_users`
- ARPU: `revenue / assigned_users`
- Lift: `treatment_rate - control_rate`

Statistical method:

- CTR, purchase rate, and retention rate are binary conversion metrics.
- The project uses a two-sample proportion z-test.
- Significance threshold: `alpha = 0.05`.
- ARPU is treated as a directional business metric in the dashboard.

Current statistical evidence:

| Metric | p-value | Conclusion |
| --- | ---: | --- |
| CTR | 0.003 | Significant positive lift |
| Purchase rate | 0.231 | Not significant |
| Retention rate | 0.115 | Not significant |

## Reproduce The Data Package

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the pipeline:

```powershell
python scripts/prepare_analysis_data.py
python scripts/run_sql_pipeline.py
python scripts/check_outputs.py
python scripts/build_tableau_manual_dataset.py
```

Run tests:

```powershell
pytest -q
```

The final Tableau-ready CSVs are written to:

```text
exports/tableau/manual_dashboard_*.csv
```

## Tableau Dashboard Design

The published dashboard is structured as a decision readout:

- KPI cards summarize click rate, purchase rate, retention, and ARPU.
- Funnel bars compare treatment and control across exposure, click, activation, purchase, and retention.
- Segment ranking highlights high-performing combinations of channel, device, user type, and activity level.
- Detail table supports drill-down from segment ranking.
- Statistical evidence table makes the p-value and significance threshold visible.

## Notes

The project can use a Kaggle marketing A/B dataset when available, but the final product experiment workflow may fall back to deterministic synthetic data when real funnel, revenue, and retention fields are missing. Synthetic data is used to demonstrate the analysis workflow rather than claim real business impact.

