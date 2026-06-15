from pathlib import Path
import shutil

from scripts.prepare_analysis_data import prepare_synthetic_analysis_data
from scripts.run_sql_pipeline import run_pipeline
from scripts.check_outputs import check_outputs


def test_sql_pipeline_exports_expected_files(monkeypatch) -> None:
    project_root = Path(__file__).resolve().parents[1]
    output_root = project_root / ".test-output" / "sql_case"
    if output_root.exists():
        shutil.rmtree(output_root)

    shutil.copytree(project_root / "sql", output_root / "sql")
    monkeypatch.chdir(output_root)

    prepare_synthetic_analysis_data("data/analysis", seed=42, n_users=1000)
    run_pipeline("experiment_analytics.duckdb")
    check_outputs("exports/tableau")

    manual_summary = output_root / "exports" / "tableau" / "manual_dashboard_summary.csv"
    assert manual_summary.exists()
