from __future__ import annotations

from pathlib import Path
import sys

import duckdb

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from scripts.build_tableau_manual_dataset import build_manual_dataset


SQL_FILES = [
    Path("sql/00_create_schema.sql"),
    Path("sql/10_core_marts.sql"),
    Path("sql/20_export_tableau.sql"),
]


def run_pipeline(database_path: str = "experiment_analytics.duckdb") -> None:
    Path("exports/tableau").mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(database_path)
    try:
        for sql_file in SQL_FILES:
            con.execute(sql_file.read_text(encoding="utf-8"))
    finally:
        con.close()
    build_manual_dataset()


if __name__ == "__main__":
    run_pipeline()
