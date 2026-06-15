# Kaggle Data Assessment

## Primary Candidate Dataset

- Name: Marketing A/B Testing
- URL: https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing
- License / usage notes: verify on Kaggle before committing any raw data; keep raw files out of Git.
- Expected use: campaign-level A/B conversion analysis.
- Decision for first implementation: assess first, then integrate only if fields support enough experiment review value.

## Secondary Candidate Dataset

- Name: A/B Testing DataSet
- URL: search Kaggle for "A/B Testing DataSet"
- License / usage notes: verify on Kaggle before use.
- Expected use: experiment metrics such as impressions, clicks, purchases, and earnings when available.

## Integration Path

The project now includes a normalization adapter for the Marketing A/B Testing file when saved as `data/raw/marketing_AB.csv`.

The project also supports automatic download with:

```python
import kagglehub

path = kagglehub.dataset_download("faviovaz/marketing-ab-testing")
```

If Kaggle access is unavailable, the pipeline falls back to deterministic simulated data. If the Kaggle file is present or downloadable, it is transformed into the same canonical tables used by the SQL marts.

Marketing A/B Testing is useful for real A/B conversion analysis, but it is thin for revenue, retention, and detailed funnel behavior. If this dataset is used, the Tableau story should emphasize SRM and conversion metrics, while clearly noting that revenue and retention are unavailable in the raw Kaggle file.
