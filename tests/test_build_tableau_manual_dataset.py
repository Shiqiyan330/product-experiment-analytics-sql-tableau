from pathlib import Path
import shutil

import duckdb
import pandas as pd

from scripts.build_tableau_manual_dataset import build_manual_dataset
from scripts.prepare_analysis_data import prepare_synthetic_analysis_data
from scripts.run_sql_pipeline import run_pipeline


def test_build_tableau_manual_dataset_creates_chinese_tables(monkeypatch) -> None:
    project_root = Path(__file__).resolve().parents[1]
    output_root = project_root / ".test-output" / "manual_tableau_case"
    export_dir = output_root / "exports" / "tableau"
    if output_root.exists():
        shutil.rmtree(output_root)

    shutil.copytree(project_root / "sql", output_root / "sql")
    monkeypatch.chdir(output_root)
    prepare_synthetic_analysis_data("data/analysis", seed=42, n_users=1000)
    run_pipeline("experiment_analytics.duckdb")

    written = build_manual_dataset(export_dir, output_root / "experiment_analytics.duckdb")
    names = {path.name for path in written}

    assert "manual_dashboard_summary.csv" in names
    assert "manual_dashboard_annotations.csv" in names
    assert "manual_dashboard_field_dictionary.csv" in names
    assert "experiment_analytics.duckdb" in names

    summary = pd.read_csv(export_dir / "manual_dashboard_summary.csv")
    assert {"版本", "分流用户数", "点击率", "购买率", "ARPU", "上线建议"}.issubset(summary.columns)

    stats = pd.read_csv(export_dir / "manual_dashboard_stats.csv")
    assert {"指标", "z值", "p值", "p值展示", "显著性结论"}.issubset(stats.columns)
    assert stats["p值"].between(0, 1).all()
    assert stats["p值展示"].str.startswith("p").all()

    annotations = pd.read_csv(export_dir / "manual_dashboard_annotations.csv")
    assert "中文文案" in annotations.columns
    assert "实验指挥中心" in set(annotations["中文文案"])

    con = duckdb.connect(str(output_root / "experiment_analytics.duckdb"))
    try:
        tables = con.execute("SHOW TABLES").fetchdf()["name"].tolist()
    finally:
        con.close()
    assert "manual_dashboard_summary" in tables
