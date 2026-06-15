from pathlib import Path
import shutil

import pandas as pd

from scripts.build_tableau_dashboard_inputs import build_tableau_dashboard_inputs
from scripts.prepare_analysis_data import prepare_synthetic_analysis_data
from scripts.run_sql_pipeline import run_pipeline


def test_build_tableau_dashboard_inputs_creates_tableau_starter_pack(monkeypatch) -> None:
    project_root = Path(__file__).resolve().parents[1]
    output_root = project_root / ".test-output" / "tableau_dashboard_pack"
    output_dir = output_root / "dashboard_inputs"
    if output_root.exists():
        shutil.rmtree(output_root)

    shutil.copytree(project_root / "sql", output_root / "sql")
    monkeypatch.chdir(output_root)
    prepare_synthetic_analysis_data("data/analysis", seed=42, n_users=1000)
    run_pipeline("experiment_analytics.duckdb")

    manifest = build_tableau_dashboard_inputs("exports/tableau", output_dir)

    expected_files = {
        "kpi_cards.csv",
        "funnel_steps.csv",
        "segment_heatmap.csv",
        "statistical_tests.csv",
        "recommendation.csv",
        "dashboard_master.csv",
        "tableau_dashboard_pack.xlsx",
    }
    assert expected_files.issubset({path.name for path in manifest})

    kpis = pd.read_csv(output_dir / "kpi_cards.csv")
    assert {"metric_label", "control_value", "treatment_value", "lift_abs", "lift_rel", "p_display"}.issubset(
        kpis.columns
    )
    assert {"点击率", "购买率", "ARPU", "留存率"}.issubset(set(kpis["metric_label"]))

    stats = pd.read_csv(output_dir / "statistical_tests.csv")
    assert {"p_value", "p_display", "alpha", "alpha_display", "test_method", "test_reason"}.issubset(stats.columns)
    assert stats["p_value"].between(0, 1).all()
    assert set(stats["alpha"]) == {0.05}

    master = pd.read_csv(output_dir / "dashboard_master.csv")
    assert {"record_type", "label", "value", "variant", "metric_label", "p_display", "test_method"}.issubset(
        master.columns
    )
    assert {"kpi", "funnel", "segment", "recommendation"}.issubset(set(master["record_type"]))

    workbook = pd.ExcelFile(output_dir / "tableau_dashboard_pack.xlsx")
    assert {"核心指标卡", "转化漏斗", "分群诊断", "统计检验", "上线建议"}.issubset(
        set(workbook.sheet_names)
    )
