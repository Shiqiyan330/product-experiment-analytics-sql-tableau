from __future__ import annotations

from pathlib import Path
import shutil
import sys
from typing import Callable

import pandas as pd

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from scripts.generate_synthetic_data import generate_all


CANONICAL_FILES = [
    "users.csv",
    "experiment_assignments.csv",
    "events.csv",
    "orders.csv",
]


def _activity_segment(total_ads: pd.Series) -> pd.Series:
    ranks = total_ads.rank(method="first", pct=True)
    return pd.cut(
        ranks,
        bins=[0, 0.45, 0.80, 1.0],
        labels=["low", "medium", "high"],
        include_lowest=True,
    ).astype(str)


def prepare_from_marketing_ab(raw_file: str | Path, output_dir: str | Path = "data/analysis") -> None:
    raw_path = Path(raw_file)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_path)
    normalized = df.rename(
        columns={
            "user id": "user_id",
            "test group": "test_group",
            "total ads": "total_ads",
            "most ads day": "most_ads_day",
            "most ads hour": "most_ads_hour",
        }
    )
    required = {"user_id", "test_group", "converted", "total_ads", "most_ads_day", "most_ads_hour"}
    missing = required - set(normalized.columns)
    if missing:
        raise ValueError(f"Marketing A/B file missing columns: {sorted(missing)}")

    users = pd.DataFrame(
        {
            "user_id": normalized["user_id"],
            "channel": "kaggle_marketing",
            "device": "unknown",
            "user_type": "unknown",
            "activity_segment": _activity_segment(normalized["total_ads"]),
        }
    )
    assignments = pd.DataFrame(
        {
            "experiment_id": "marketing_ab_campaign",
            "user_id": normalized["user_id"],
            "variant": normalized["test_group"].map({"ad": "treatment", "psa": "control"}).fillna(normalized["test_group"]),
            "assigned_at": "dataset_period",
            "assignment_source": "raw_kaggle_marketing_ab",
        }
    )

    exposure_events = pd.DataFrame(
        {
            "user_id": normalized["user_id"],
            "event_time": "dataset_period",
            "event_date": "dataset_period",
            "event_type": "exposure",
            "variant": assignments["variant"],
        }
    )
    converted_mask = normalized["converted"].astype(str).str.lower().isin(["true", "1", "yes"])
    purchase_events = pd.DataFrame(
        {
            "user_id": normalized.loc[converted_mask, "user_id"],
            "event_time": "dataset_period",
            "event_date": "dataset_period",
            "event_type": "purchase",
            "variant": assignments.loc[converted_mask, "variant"],
        }
    )
    events = pd.concat([exposure_events, purchase_events], ignore_index=True)
    orders = pd.DataFrame(columns=["user_id", "order_time", "order_date", "revenue", "refund_amount", "variant"])

    users.to_csv(out / "users.csv", index=False)
    assignments.to_csv(out / "experiment_assignments.csv", index=False)
    events.to_csv(out / "events.csv", index=False)
    orders.to_csv(out / "orders.csv", index=False)


def prepare_synthetic_analysis_data(output_dir: str | Path = "data/analysis", seed: int = 20260613, n_users: int = 20000) -> None:
    synthetic_dir = Path("data/synthetic")
    generate_all(synthetic_dir, seed=seed, n_users=n_users)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    for filename in CANONICAL_FILES:
        shutil.copyfile(synthetic_dir / filename, out / filename)


def find_marketing_ab_file(dataset_dir: str | Path) -> Path:
    base = Path(dataset_dir)
    candidates = list(base.rglob("marketing_AB.csv"))
    if not candidates:
        raise FileNotFoundError(f"marketing_AB.csv not found under {base}")
    return candidates[0]


def download_marketing_ab_with_kagglehub(
    downloader: Callable[[str], str] | None = None,
    dataset: str = "faviovaz/marketing-ab-testing",
) -> Path:
    if downloader is None:
        import kagglehub

        downloader = kagglehub.dataset_download
    dataset_dir = downloader(dataset)
    return find_marketing_ab_file(dataset_dir)


def main() -> None:
    raw_marketing_ab = Path("data/raw/marketing_AB.csv")
    if raw_marketing_ab.exists():
        prepare_from_marketing_ab(raw_marketing_ab)
        print("Prepared analysis data from data/raw/marketing_AB.csv")
        return

    try:
        downloaded_file = download_marketing_ab_with_kagglehub()
    except Exception as exc:
        prepare_synthetic_analysis_data()
        print(f"Prepared deterministic synthetic analysis data; Kaggle download unavailable: {exc}")
        return

    prepare_from_marketing_ab(downloaded_file)
    print(f"Prepared analysis data from Kaggle download: {downloaded_file}")


if __name__ == "__main__":
    main()
