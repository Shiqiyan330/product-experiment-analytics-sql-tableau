from pathlib import Path

import pandas as pd

from scripts.prepare_analysis_data import download_marketing_ab_with_kagglehub, prepare_from_marketing_ab


def test_prepare_from_marketing_ab_normalizes_kaggle_columns() -> None:
    root = Path(".test-output/marketing_ab_case")
    raw_dir = root / "raw"
    out_dir = root / "analysis"
    raw_dir.mkdir(parents=True, exist_ok=True)
    raw_file = raw_dir / "marketing_AB.csv"
    raw_file.write_text(
        "\n".join(
            [
                "user id,test group,converted,total ads,most ads day,most ads hour",
                "1,ad,True,12,Monday,10",
                "2,psa,False,3,Tuesday,18",
                "3,ad,False,8,Monday,11",
                "4,psa,True,20,Friday,14",
            ]
        ),
        encoding="utf-8",
    )

    prepare_from_marketing_ab(raw_file, out_dir)

    users = pd.read_csv(out_dir / "users.csv")
    assignments = pd.read_csv(out_dir / "experiment_assignments.csv")
    events = pd.read_csv(out_dir / "events.csv")
    orders = pd.read_csv(out_dir / "orders.csv")

    assert set(assignments["variant"]) == {"control", "treatment"}
    assert assignments.loc[assignments["user_id"] == 1, "variant"].iloc[0] == "treatment"
    assert assignments.loc[assignments["user_id"] == 2, "variant"].iloc[0] == "control"
    assert {"user_id", "channel", "device", "user_type", "activity_segment"}.issubset(users.columns)
    assert set(events["event_type"]) == {"exposure", "purchase"}
    assert len(events[events["event_type"] == "exposure"]) == 4
    assert len(events[events["event_type"] == "purchase"]) == 2
    assert orders.empty


def test_download_marketing_ab_with_kagglehub_finds_downloaded_file() -> None:
    root = Path(".test-output/kagglehub_case")
    dataset_dir = root / "dataset"
    dataset_dir.mkdir(parents=True, exist_ok=True)
    expected = dataset_dir / "marketing_AB.csv"
    expected.write_text("user id,test group,converted,total ads,most ads day,most ads hour\n", encoding="utf-8")

    def fake_downloader(dataset: str) -> str:
        assert dataset == "faviovaz/marketing-ab-testing"
        return str(dataset_dir)

    assert download_marketing_ab_with_kagglehub(fake_downloader) == expected
