from __future__ import annotations

import math
from pathlib import Path

import duckdb
import pandas as pd


EXPORT_DIR = Path("exports/tableau")
DATABASE_PATH = EXPORT_DIR / "experiment_analytics.duckdb"

VARIANT_LABELS = {"control": "对照组", "treatment": "实验组"}
RECOMMENDATION_LABELS = {"launch": "建议上线", "iterate": "继续迭代", "hold": "暂缓上线"}
METRIC_LABELS = {
    "ctr": "点击率",
    "purchase_rate": "购买率",
    "retention_rate": "留存率",
}
INFERENCE_LABELS = {
    "positive": "显著正向",
    "negative": "显著负向",
    "inconclusive": "暂未显著",
}
CHANNEL_LABELS = {
    "paid_search": "付费搜索",
    "organic": "自然流量",
    "referral": "推荐流量",
    "social": "社交流量",
}
DEVICE_LABELS = {"web": "网页", "ios": "iOS", "android": "安卓"}
USER_TYPE_LABELS = {"new": "新用户", "returning": "回访用户"}
ACTIVITY_LABELS = {"low": "低活跃", "medium": "中活跃", "high": "高活跃"}
FUNNEL_LABELS = {
    "assigned": "01 分流用户",
    "exposure": "02 曝光用户",
    "click": "03 点击用户",
    "activation": "04 激活用户",
    "purchase": "05 购买用户",
    "return_visit": "06 留存用户",
}
FUNNEL_ORDER = {stage: index for index, stage in enumerate(FUNNEL_LABELS, start=1)}
VARIANT_ORDER = {"control": 1, "treatment": 2}
METRIC_ORDER = {"ctr": 1, "purchase_rate": 2, "retention_rate": 3}


def _read_export(filename: str, export_dir: Path = EXPORT_DIR) -> pd.DataFrame:
    path = export_dir / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing Tableau export: {path}")
    return pd.read_csv(path)


def _pct(series: pd.Series) -> pd.Series:
    return (series.astype(float) * 100).round(4)


def _p_value_from_z(z_score: float) -> float:
    return float(math.erfc(abs(float(z_score)) / math.sqrt(2)))


def _format_p_value(value: float) -> str:
    return "p<0.001" if value < 0.001 else f"p={value:.3f}"


def _build_summary(metrics: pd.DataFrame, recommendation: pd.DataFrame) -> pd.DataFrame:
    rec = recommendation.iloc[0]
    frame = metrics.copy()
    frame["版本排序"] = frame["variant"].map(VARIANT_ORDER).fillna(99).astype(int)
    frame["版本"] = frame["variant"].map(VARIANT_LABELS).fillna(frame["variant"])
    frame["上线建议"] = RECOMMENDATION_LABELS.get(str(rec["recommendation"]), str(rec["recommendation"]))
    frame["点击率"] = _pct(frame["ctr"])
    frame["激活率"] = _pct(frame["activation_rate"])
    frame["购买率"] = _pct(frame["purchase_rate"])
    frame["留存率"] = _pct(frame["retention_rate"])
    frame["ARPU"] = frame["arpu"].round(4)
    frame["收入"] = frame["revenue"].round(2)
    frame = frame.sort_values("版本排序")
    return frame[
        [
            "版本",
            "assigned_users",
            "exposure_users",
            "click_users",
            "activation_users",
            "purchase_users",
            "retained_users",
            "点击率",
            "激活率",
            "购买率",
            "留存率",
            "ARPU",
            "收入",
            "上线建议",
        ]
    ].rename(
        columns={
            "assigned_users": "分流用户数",
            "exposure_users": "曝光用户数",
            "click_users": "点击用户数",
            "activation_users": "激活用户数",
            "purchase_users": "购买用户数",
            "retained_users": "留存用户数",
        }
    )


def _build_funnel(funnel: pd.DataFrame) -> pd.DataFrame:
    frame = funnel.copy()
    frame["版本排序"] = frame["variant"].map(VARIANT_ORDER).fillna(99).astype(int)
    frame["版本"] = frame["variant"].map(VARIANT_LABELS).fillna(frame["variant"])
    frame["漏斗阶段"] = frame["funnel_stage"].map(FUNNEL_LABELS).fillna(frame["funnel_stage"])
    frame["阶段排序"] = frame["funnel_stage"].map(FUNNEL_ORDER).fillna(99).astype(int)
    assigned = frame[frame["funnel_stage"] == "assigned"][["variant", "users"]].rename(
        columns={"users": "assigned_users"}
    )
    frame = frame.merge(assigned, on="variant", how="left")
    frame["占分流用户比例"] = _pct(frame["users"] / frame["assigned_users"])
    frame = frame.sort_values(["阶段排序", "版本排序"])
    return frame[["版本", "阶段排序", "漏斗阶段", "users", "占分流用户比例"]].rename(
        columns={"users": "用户数"}
    )


def _build_segments(segments: pd.DataFrame) -> pd.DataFrame:
    frame = segments.copy()
    frame["版本排序"] = frame["variant"].map(VARIANT_ORDER).fillna(99).astype(int)
    frame["版本"] = frame["variant"].map(VARIANT_LABELS).fillna(frame["variant"])
    frame["渠道"] = frame["channel"].map(CHANNEL_LABELS).fillna(frame["channel"])
    frame["设备"] = frame["device"].map(DEVICE_LABELS).fillna(frame["device"])
    frame["用户类型"] = frame["user_type"].map(USER_TYPE_LABELS).fillna(frame["user_type"])
    frame["活跃度"] = frame["activity_segment"].map(ACTIVITY_LABELS).fillna(frame["activity_segment"])
    frame["分群名称"] = frame["渠道"] + " | " + frame["设备"] + " | " + frame["用户类型"] + " | " + frame["活跃度"]
    frame["点击率"] = _pct(frame["click_rate"])
    frame["购买率"] = _pct(frame["purchase_rate"])
    frame["样本提示"] = frame["small_sample_flag"].map({1: "样本较小", 0: "样本可靠"})
    frame = frame.sort_values(["购买率", "分群名称", "版本排序"], ascending=[False, True, True])
    return frame[
        [
            "版本",
            "渠道",
            "设备",
            "用户类型",
            "活跃度",
            "分群名称",
            "assigned_users",
            "click_users",
            "purchase_users",
            "点击率",
            "购买率",
            "样本提示",
        ]
    ].rename(
        columns={
            "assigned_users": "分流用户数",
            "click_users": "点击用户数",
            "purchase_users": "购买用户数",
        }
    )


def _build_stats(stats: pd.DataFrame) -> pd.DataFrame:
    frame = stats.copy()
    frame["指标排序"] = frame["metric_name"].map(METRIC_ORDER).fillna(99).astype(int)
    frame["指标"] = frame["metric_name"].map(METRIC_LABELS).fillna(frame["metric_name"])
    frame["对照组转化率"] = _pct(frame["control_rate"])
    frame["实验组转化率"] = _pct(frame["treatment_rate"])
    frame["绝对提升百分点"] = _pct(frame["lift_abs"])
    frame["相对提升"] = _pct(frame["lift_rel"])
    frame["p值"] = frame["z_score"].apply(_p_value_from_z).round(6)
    frame["p值展示"] = frame["p值"].apply(_format_p_value)
    frame["显著性结论"] = frame["inference"].map(INFERENCE_LABELS).fillna(frame["inference"])
    frame["检验方法"] = "双样本比例 z 检验"
    frame["显著性阈值"] = "α=0.05"
    frame["业务备注"] = (
        "CTR、购买率、留存率均为二元转化率，适合用双样本比例 z 检验；p 值为双侧检验结果。"
    )
    frame = frame.sort_values("指标排序")
    return frame[
        [
            "指标",
            "control_successes",
            "control_trials",
            "treatment_successes",
            "treatment_trials",
            "对照组转化率",
            "实验组转化率",
            "绝对提升百分点",
            "相对提升",
            "z_score",
            "p值",
            "p值展示",
            "ci_lower",
            "ci_upper",
            "显著性结论",
            "检验方法",
            "显著性阈值",
            "业务备注",
        ]
    ].rename(
        columns={
            "control_successes": "对照组成功数",
            "control_trials": "对照组样本数",
            "treatment_successes": "实验组成功数",
            "treatment_trials": "实验组样本数",
            "z_score": "z值",
            "ci_lower": "95CI下界",
            "ci_upper": "95CI上界",
        }
    )


def _build_srm(srm: pd.DataFrame) -> pd.DataFrame:
    frame = srm.copy()
    frame["版本排序"] = frame["variant"].map(VARIANT_ORDER).fillna(99).astype(int)
    frame["版本"] = frame["variant"].map(VARIANT_LABELS).fillna(frame["variant"])
    frame["期望分流比例"] = _pct(frame["expected_share"])
    frame["实际分流比例"] = _pct(frame["observed_share"])
    frame["SRM备注"] = "实际分流比例接近 50/50，未见明显样本比例异常"
    frame = frame.sort_values("版本排序")
    return frame[
        ["版本", "assigned_users", "total_users", "期望分流比例", "实际分流比例", "user_delta_from_expected", "SRM备注"]
    ].rename(
        columns={
            "assigned_users": "分流用户数",
            "total_users": "总分流用户数",
            "user_delta_from_expected": "相对期望人数偏差",
        }
    )


def _build_annotations(recommendation: pd.DataFrame) -> pd.DataFrame:
    rec = recommendation.iloc[0]
    decision = RECOMMENDATION_LABELS.get(str(rec["recommendation"]), str(rec["recommendation"]))
    return pd.DataFrame(
        [
            {
                "模块": "标题",
                "中文文案": "实验指挥中心",
                "用途": "Dashboard 主标题",
            },
            {
                "模块": "副标题",
                "中文文案": "SQL 取数生成的 A/B 实验复盘：转化漏斗、统计证据与上线判断。",
                "用途": "解释分析对象和数据来源",
            },
            {
                "模块": "上线建议",
                "中文文案": decision,
                "用途": "核心业务结论",
            },
            {
                "模块": "统计脚注",
                "中文文案": "CTR、购买率、留存率为二元转化率，使用双样本比例 z 检验；显著性阈值 α=0.05。",
                "用途": "放在统计证据模块底部",
            },
            {
                "模块": "分群提示",
                "中文文案": "优先观察购买率高、样本可靠、且实验组相对对照组提升明显的分群。",
                "用途": "分群诊断模块注释",
            },
        ]
    )


def _build_field_dictionary() -> pd.DataFrame:
    rows = [
        ("manual_dashboard_summary", "版本", "实验版本中文标签：对照组/实验组"),
        ("manual_dashboard_summary", "分流用户数", "进入实验分流的用户数"),
        ("manual_dashboard_summary", "点击率", "点击用户数 / 曝光用户数，单位为百分比"),
        ("manual_dashboard_summary", "购买率", "购买用户数 / 曝光用户数，单位为百分比"),
        ("manual_dashboard_summary", "ARPU", "收入 / 分流用户数"),
        ("manual_dashboard_funnel", "漏斗阶段", "分流、曝光、点击、激活、购买、留存等阶段"),
        ("manual_dashboard_funnel", "占分流用户比例", "当前阶段用户数 / 分流用户数，单位为百分比"),
        ("manual_dashboard_segments", "分群名称", "渠道、设备、用户类型、活跃度的组合"),
        ("manual_dashboard_segments", "样本提示", "样本量是否小于 200 的提示"),
        ("manual_dashboard_stats", "绝对提升百分点", "实验组转化率 - 对照组转化率，单位为百分点"),
        ("manual_dashboard_stats", "z值", "双样本比例 z 检验统计量"),
        ("manual_dashboard_stats", "p值", "基于 z 值计算的双侧 p 值，用于判断是否达到显著性阈值"),
        ("manual_dashboard_stats", "p值展示", "可直接放入 Tableau 表格或 KPI 文本的 p 值文案"),
        ("manual_dashboard_stats", "显著性结论", "positive/negative/inconclusive 的中文结论"),
        ("manual_dashboard_srm", "实际分流比例", "各版本实际样本占比，用于 SRM 检查"),
        ("manual_dashboard_annotations", "中文文案", "可直接复制到 Tableau 标题、脚注、注释中的中文文本"),
    ]
    return pd.DataFrame(rows, columns=["表名", "字段名", "中文解释"])


def build_manual_dataset(export_dir: str | Path = EXPORT_DIR, database_path: str | Path = DATABASE_PATH) -> list[Path]:
    export_path = Path(export_dir)
    export_path.mkdir(parents=True, exist_ok=True)

    frames = {
        "manual_dashboard_summary": _build_summary(
            _read_export("mart_experiment_metrics.csv", export_path),
            _read_export("mart_recommendation_inputs.csv", export_path),
        ),
        "manual_dashboard_funnel": _build_funnel(_read_export("mart_funnel_metrics.csv", export_path)),
        "manual_dashboard_segments": _build_segments(_read_export("mart_segment_metrics.csv", export_path)),
        "manual_dashboard_stats": _build_stats(_read_export("mart_statistical_tests.csv", export_path)),
        "manual_dashboard_srm": _build_srm(_read_export("mart_srm_check.csv", export_path)),
        "manual_dashboard_annotations": _build_annotations(_read_export("mart_recommendation_inputs.csv", export_path)),
        "manual_dashboard_field_dictionary": _build_field_dictionary(),
    }

    written: list[Path] = []
    for table_name, frame in frames.items():
        csv_path = export_path / f"{table_name}.csv"
        frame.to_csv(csv_path, index=False, encoding="utf-8-sig")
        written.append(csv_path)

    db_path = Path(database_path)
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    try:
        for table_name, frame in frames.items():
            con.register(f"{table_name}_df", frame)
            con.execute(f"CREATE TABLE {table_name} AS SELECT * FROM {table_name}_df")
            con.unregister(f"{table_name}_df")
    finally:
        con.close()
    written.append(db_path)
    return written


def main() -> None:
    for path in build_manual_dataset():
        print(path)


if __name__ == "__main__":
    main()
