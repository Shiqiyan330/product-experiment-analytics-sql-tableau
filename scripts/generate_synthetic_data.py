from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


CHANNELS = ["organic", "paid_search", "social", "referral"]
DEVICES = ["ios", "android", "web"]
USER_TYPES = ["new", "returning"]
SEGMENTS = ["low", "medium", "high"]


def generate_all(output_dir: str | Path = "data/synthetic", seed: int = 20260613, n_users: int = 20000) -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    users = pd.DataFrame(
        {
            "user_id": np.arange(1, n_users + 1),
            "channel": rng.choice(CHANNELS, n_users, p=[0.40, 0.25, 0.25, 0.10]),
            "device": rng.choice(DEVICES, n_users, p=[0.35, 0.40, 0.25]),
            "user_type": rng.choice(USER_TYPES, n_users, p=[0.55, 0.45]),
            "activity_segment": rng.choice(SEGMENTS, n_users, p=[0.45, 0.35, 0.20]),
        }
    )

    variants = np.where(users["user_id"] % 2 == 0, "treatment", "control")
    assignments = pd.DataFrame(
        {
            "experiment_id": "homepage_recommendation_v1",
            "user_id": users["user_id"],
            "variant": variants,
            "assigned_at": "2026-06-01",
            "assignment_source": "simulated_hash_bucket",
        }
    )

    rows = []
    order_rows = []
    for user in users.merge(assignments, on="user_id").itertuples(index=False):
        base_click = 0.22
        base_activate = 0.12
        treatment_bonus = 0.025 if user.variant == "treatment" else 0.0
        high_bonus = 0.02 if user.activity_segment == "high" else 0.0

        rows.append((user.user_id, "2026-06-02 10:00:00", "2026-06-02", "exposure", user.variant))
        clicked = rng.random() < base_click + treatment_bonus + high_bonus
        if clicked:
            rows.append((user.user_id, "2026-06-02 10:02:00", "2026-06-02", "click", user.variant))
        activated = clicked and rng.random() < base_activate + treatment_bonus
        if activated:
            rows.append((user.user_id, "2026-06-02 10:05:00", "2026-06-02", "activation", user.variant))
        purchased = activated and rng.random() < 0.28
        if purchased:
            rows.append((user.user_id, "2026-06-02 10:08:00", "2026-06-02", "purchase", user.variant))
            revenue = round(float(rng.gamma(shape=2.0, scale=35.0)), 2)
            order_rows.append((user.user_id, "2026-06-02 10:08:00", "2026-06-02", revenue, 0.0, user.variant))
        retained = rng.random() < (0.18 + (0.015 if user.variant == "treatment" else 0.0))
        if retained:
            rows.append((user.user_id, "2026-06-03 10:00:00", "2026-06-03", "return_visit", user.variant))

    events = pd.DataFrame(rows, columns=["user_id", "event_time", "event_date", "event_type", "variant"])
    orders = pd.DataFrame(order_rows, columns=["user_id", "order_time", "order_date", "revenue", "refund_amount", "variant"])

    users.to_csv(out / "users.csv", index=False)
    assignments.to_csv(out / "experiment_assignments.csv", index=False)
    events.to_csv(out / "events.csv", index=False)
    orders.to_csv(out / "orders.csv", index=False)


if __name__ == "__main__":
    generate_all()
