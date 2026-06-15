import pandas as pd

from scripts.generate_synthetic_data import generate_all


def test_generate_all_creates_required_tables() -> None:
    output_dir = ".test-output/synthetic_case"
    generate_all(output_dir, seed=42, n_users=1000)

    expected = [
        "users.csv",
        "experiment_assignments.csv",
        "events.csv",
        "orders.csv",
    ]
    for name in expected:
        assert pd.io.common.file_exists(f"{output_dir}/{name}")

    users = pd.read_csv(f"{output_dir}/users.csv")
    assignments = pd.read_csv(f"{output_dir}/experiment_assignments.csv")
    events = pd.read_csv(f"{output_dir}/events.csv")

    assert {"user_id", "channel", "device", "user_type", "activity_segment"}.issubset(users.columns)
    assert {"experiment_id", "user_id", "variant", "assigned_at", "assignment_source"}.issubset(assignments.columns)
    assert {"user_id", "event_time", "event_date", "event_type", "variant"}.issubset(events.columns)
    assert set(assignments["variant"].unique()) == {"control", "treatment"}
