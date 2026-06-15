# Raw Data

Preferred Kaggle candidates:

1. Marketing A/B Testing: https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing
2. Search candidate: "A/B Testing DataSet" on Kaggle
3. Fallback candidate: ecommerce user behavior/event datasets

Place downloaded CSV files in this directory. Raw Kaggle files are ignored by Git.

For the preferred Marketing A/B Testing dataset, save the file as:

```text
data/raw/marketing_AB.csv
```

Then run:

```bash
make data
```

The preparation script will normalize the Kaggle columns into the canonical analysis tables in `data/analysis/`.

If no suitable Kaggle file is available, run:

```bash
make data
```

This generates deterministic simulated product experiment data in `data/synthetic/`.
