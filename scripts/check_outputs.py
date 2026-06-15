from __future__ import annotations

from pathlib import Path

import pandas as pd


EXPECTED = {
    "mart_srm_check.csv": {"variant", "assigned_users", "observed_share"},
    "mart_experiment_metrics.csv": {"variant", "ctr", "purchase_rate", "arpu"},
    "mart_funnel_metrics.csv": {"variant", "funnel_stage", "users"},
    "mart_segment_metrics.csv": {"channel", "device", "variant", "purchase_rate"},
    "mart_recommendation_inputs.csv": {"recommendation", "purchase_rate_lift_abs", "arpu_lift_abs"},
    "mart_statistical_tests.csv": {"metric_name", "control_rate", "treatment_rate", "lift_abs", "z_score", "ci_lower", "ci_upper"},
}

EXPECTED_MANUAL = {
    "manual_dashboard_summary.csv": {"版本", "分流用户数", "点击率", "购买率", "ARPU", "上线建议"},
    "manual_dashboard_funnel.csv": {"版本", "阶段排序", "漏斗阶段", "用户数", "占分流用户比例"},
    "manual_dashboard_segments.csv": {"版本", "渠道", "设备", "用户类型", "分群名称", "购买率", "样本提示"},
    "manual_dashboard_stats.csv": {"指标", "绝对提升百分点", "z值", "p值", "p值展示", "显著性结论", "检验方法", "显著性阈值"},
    "manual_dashboard_srm.csv": {"版本", "分流用户数", "实际分流比例", "SRM备注"},
    "manual_dashboard_annotations.csv": {"模块", "中文文案", "用途"},
    "manual_dashboard_field_dictionary.csv": {"表名", "字段名", "中文解释"},
}


def check_outputs(export_dir: str | Path = "exports/tableau") -> None:
    base = Path(export_dir)
    for filename, columns in EXPECTED.items():
        path = base / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing export: {path}")
        df = pd.read_csv(path)
        missing = columns - set(df.columns)
        if missing:
            raise AssertionError(f"{filename} missing columns: {sorted(missing)}")
        if df.empty:
            raise AssertionError(f"{filename} has no rows")
    for filename, columns in EXPECTED_MANUAL.items():
        path = base / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing manual Tableau export: {path}")
        df = pd.read_csv(path)
        missing = columns - set(df.columns)
        if missing:
            raise AssertionError(f"{filename} missing columns: {sorted(missing)}")
        if df.empty:
            raise AssertionError(f"{filename} has no rows")
    db_path = base / "experiment_analytics.duckdb"
    if not db_path.exists():
        raise FileNotFoundError(f"Missing manual Tableau database: {db_path}")


if __name__ == "__main__":
    check_outputs()
    print("All Tableau exports passed checks.")
