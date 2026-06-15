from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd


KPI_LABELS = {
    "ctr": "点击率",
    "activation_rate": "激活率",
    "purchase_rate": "购买率",
    "retention_rate": "留存率",
    "arpu": "ARPU",
}

VARIANT_LABELS = {
    "control": "对照组",
    "treatment": "实验组",
}

INFERENCE_LABELS = {
    "positive": "显著正向",
    "inconclusive": "暂未显著",
    "directional": "方向正向",
}

CHANNEL_LABELS = {
    "paid_search": "付费搜索",
    "organic": "自然流量",
    "referral": "推荐流量",
    "social": "社交流量",
}

DEVICE_LABELS = {
    "web": "网页",
    "ios": "iOS",
    "android": "安卓",
}

USER_TYPE_LABELS = {
    "new": "新用户",
    "returning": "回访用户",
}

ACTIVITY_LABELS = {
    "low": "低活跃",
    "medium": "中活跃",
    "high": "高活跃",
}

RECOMMENDATION_LABELS = {
    "launch": "建议上线",
    "iterate": "继续迭代",
    "hold": "暂缓上线",
}

ALPHA = 0.05
PROPORTION_TEST_METHOD = "双样本比例 z 检验"
PROPORTION_TEST_REASON = "二元转化率指标，比较实验组与对照组比例差异"
STAT_FOOTNOTE = (
    "脚注：CTR、购买率、留存率均为二元转化率，使用双样本比例 z 检验评估两组比例差异；"
    "显著性阈值 α=0.05，p 值为双侧检验。ARPU 为均值类指标，本页作为方向性业务指标展示；"
    "如进入严格假设检验，建议使用 Welch t 检验。"
)

FUNNEL_ORDER = {
    "assigned": 1,
    "exposure": 2,
    "click": 3,
    "activation": 4,
    "purchase": 5,
    "return_visit": 6,
}


def _percent(value: float) -> str:
    return f"{value * 100:.2f}%"


def _number(value: float) -> str:
    return f"{value:,.0f}"


def _money(value: float) -> str:
    return f"${value:,.2f}"


def _p_value_from_z(z_score: float) -> float:
    return math.erfc(abs(float(z_score)) / math.sqrt(2))


def _format_p_value(value: float | None) -> str:
    if value is None or pd.isna(value):
        return "p=—"
    return "p<0.001" if float(value) < 0.001 else f"p={float(value):.3f}"


def _cn(value: object, mapping: dict[str, str]) -> str:
    key = str(value)
    return mapping.get(key, key)


def _read_exports(export_dir: str | Path) -> dict[str, pd.DataFrame]:
    base = Path(export_dir)
    required = {
        "metrics": "mart_experiment_metrics.csv",
        "funnel": "mart_funnel_metrics.csv",
        "segments": "mart_segment_metrics.csv",
        "stats": "mart_statistical_tests.csv",
        "recommendation": "mart_recommendation_inputs.csv",
        "srm": "mart_srm_check.csv",
    }
    frames: dict[str, pd.DataFrame] = {}
    for key, filename in required.items():
        path = base / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing required Tableau export: {path}")
        frames[key] = pd.read_csv(path)
    return frames


def _build_statistical_tests(stats: pd.DataFrame) -> pd.DataFrame:
    frame = stats.copy()
    frame["p_value"] = frame["z_score"].apply(_p_value_from_z)
    frame["p_display"] = frame["p_value"].apply(_format_p_value)
    frame["alpha"] = ALPHA
    frame["alpha_display"] = f"α={ALPHA:.2f}"
    frame["test_method"] = PROPORTION_TEST_METHOD
    frame["test_reason"] = PROPORTION_TEST_REASON
    frame["metric_label"] = frame["metric_name"].map(KPI_LABELS).fillna(frame["metric_name"])
    frame["inference_label"] = frame["inference"].map(INFERENCE_LABELS).fillna(frame["inference"])
    return frame


def _build_kpi_cards(metrics: pd.DataFrame, stats: pd.DataFrame) -> pd.DataFrame:
    by_variant = metrics.set_index("variant")
    rows = []
    for idx, metric_key in enumerate(["ctr", "purchase_rate", "arpu", "retention_rate"], start=1):
        control = float(by_variant.loc["control", metric_key])
        treatment = float(by_variant.loc["treatment", metric_key])
        lift_abs = treatment - control
        lift_rel = lift_abs / control if control else 0.0
        stat = stats[stats["metric_name"] == metric_key]
        inference = stat["inference"].iloc[0] if not stat.empty else "directional"
        p_display = stat["p_display"].iloc[0] if not stat.empty else "探索性指标"
        alpha_display = stat["alpha_display"].iloc[0] if not stat.empty else ""
        test_method = stat["test_method"].iloc[0] if not stat.empty else "均值类方向性指标"
        formatter = _money if metric_key == "arpu" else _percent
        rows.append(
            {
                "sort_order": idx,
                "metric_key": metric_key,
                "metric_label": KPI_LABELS[metric_key],
                "control_value": control,
                "treatment_value": treatment,
                "lift_abs": lift_abs,
                "lift_rel": lift_rel,
                "control_display": formatter(control),
                "treatment_display": formatter(treatment),
                "lift_display": f"{lift_rel * 100:+.1f}%",
                "inference": inference,
                "inference_label": _cn(inference, INFERENCE_LABELS),
                "p_display": p_display,
                "alpha_display": alpha_display,
                "test_method": test_method,
            }
        )
    return pd.DataFrame(rows)


def _build_funnel_steps(funnel: pd.DataFrame) -> pd.DataFrame:
    frame = funnel.copy()
    frame["stage_order"] = frame["funnel_stage"].map(FUNNEL_ORDER).fillna(99).astype(int)
    assigned = frame[frame["funnel_stage"] == "assigned"][["variant", "users"]].rename(
        columns={"users": "assigned_users"}
    )
    frame = frame.merge(assigned, on="variant", how="left")
    frame["pct_of_assigned"] = frame["users"] / frame["assigned_users"]
    frame["stage_label"] = frame["funnel_stage"].map(
        {
            "assigned": "01 分流用户",
            "exposure": "02 曝光用户",
            "click": "03 点击用户",
            "activation": "04 激活用户",
            "purchase": "05 购买用户",
            "return_visit": "06 留存用户",
        }
    ).fillna(frame["funnel_stage"])
    return frame.sort_values(["stage_order", "variant"]).reset_index(drop=True)


def _build_segment_heatmap(segments: pd.DataFrame) -> pd.DataFrame:
    frame = segments.copy()
    frame["segment_label"] = (
        frame["channel"].map(CHANNEL_LABELS).fillna(frame["channel"])
        + " | "
        + frame["device"].map(DEVICE_LABELS).fillna(frame["device"])
        + " | "
        + frame["user_type"].map(USER_TYPE_LABELS).fillna(frame["user_type"])
        + " | "
        + frame["activity_segment"].map(ACTIVITY_LABELS).fillna(frame["activity_segment"])
    )
    frame["sample_quality"] = frame["small_sample_flag"].map({1: "样本较小", 0: "样本可靠"})
    return frame.sort_values(["purchase_rate", "assigned_users"], ascending=[False, False]).reset_index(drop=True)


def _build_recommendation(recommendation: pd.DataFrame, srm: pd.DataFrame) -> pd.DataFrame:
    frame = recommendation.copy()
    frame["decision_label"] = frame["recommendation"].map(RECOMMENDATION_LABELS).fillna(frame["recommendation"])
    frame["srm_delta_max"] = srm["user_delta_from_expected"].abs().max()
    frame["headline"] = frame["recommendation"].map(
        {
            "launch": "上线建议：建议上线并持续监控",
            "iterate": "上线建议：继续迭代后再上",
            "hold": "上线建议：暂缓上线",
        }
    ).fillna("上线建议：复核")
    return frame


def _empty_master_row(record_type: str) -> dict[str, object]:
    return {
        "record_type": record_type,
        "chart_group": "",
        "label": "",
        "secondary_label": "",
        "variant": "",
        "metric_key": "",
        "metric_label": "",
        "stage_order": None,
        "stage_label": "06 留存用户",
        "channel": "",
        "device": "",
        "user_type": "",
        "activity_segment": "",
        "segment_label": "",
        "value": None,
        "control_value": None,
        "treatment_value": None,
        "lift_abs": None,
        "lift_rel": None,
        "assigned_users": None,
        "users": None,
        "rate": None,
        "display_value": "",
        "quality": "",
        "inference": "",
        "recommendation": "",
        "kpi_label": "留存率",
        "kpi_value": None,
        "kpi_lift": None,
        "segment_chart_label": "自然流量 | iOS | 新用户 | 中活跃",
        "segment_rate": None,
        "stat_label": "点击率",
        "stat_lift": None,
        "p_value": None,
        "p_display": "",
        "alpha": None,
        "alpha_display": "",
        "test_method": "",
        "test_reason": "",
    }


def _build_dashboard_master(
    kpis: pd.DataFrame,
    funnel: pd.DataFrame,
    segments: pd.DataFrame,
    stats: pd.DataFrame,
    recommendation: pd.DataFrame,
) -> pd.DataFrame:
    rows: list[dict[str, object]] = []

    for row in kpis.itertuples():
        item = _empty_master_row("kpi")
        item.update(
            {
                "chart_group": "核心指标卡",
                "label": row.metric_label,
                "metric_key": row.metric_key,
                "metric_label": row.metric_label,
                "value": row.treatment_value,
                "control_value": row.control_value,
                "treatment_value": row.treatment_value,
                "lift_abs": row.lift_abs,
                "lift_rel": row.lift_rel,
                "display_value": row.treatment_display,
                "inference": row.inference,
                "quality": row.inference_label,
                "kpi_label": row.metric_label,
                "kpi_value": row.treatment_value,
                "kpi_lift": row.lift_rel,
            }
        )
        rows.append(item)

    for row in funnel.itertuples():
        item = _empty_master_row("funnel")
        item.update(
            {
                "chart_group": "转化漏斗",
                "label": row.stage_label,
                "secondary_label": row.funnel_stage,
                "variant": row.variant,
                "stage_order": row.stage_order,
                "stage_label": row.stage_label,
                "value": row.users,
                "assigned_users": row.assigned_users,
                "users": row.users,
                "rate": row.pct_of_assigned,
                "display_value": _number(float(row.users)),
            }
        )
        rows.append(item)

    for row in segments.itertuples():
        item = _empty_master_row("segment")
        item.update(
            {
                "chart_group": "分群诊断",
                "label": row.segment_label,
                "secondary_label": row.sample_quality,
                "variant": row.variant,
                "channel": row.channel,
                "device": row.device,
                "user_type": row.user_type,
                "activity_segment": row.activity_segment,
                "segment_label": row.segment_label,
                "value": row.purchase_rate,
                "assigned_users": row.assigned_users,
                "users": None,
                "rate": row.purchase_rate,
                "display_value": _percent(float(row.purchase_rate)),
                "quality": row.sample_quality,
                "segment_chart_label": row.segment_label,
                "segment_rate": row.purchase_rate,
            }
        )
        rows.append(item)

    for row in stats.itertuples():
        item = _empty_master_row("stat")
        item.update(
            {
                "chart_group": "统计证据",
                "label": row.metric_name,
                "metric_key": row.metric_name,
                "metric_label": KPI_LABELS.get(row.metric_name, row.metric_name),
                "value": row.lift_rel,
                "control_value": row.control_rate,
                "treatment_value": row.treatment_rate,
                "lift_abs": row.lift_abs,
                "lift_rel": row.lift_rel,
                "display_value": f"{float(row.lift_rel) * 100:+.1f}%",
                "inference": row.inference,
                "quality": _cn(row.inference, INFERENCE_LABELS),
                "stat_label": KPI_LABELS.get(row.metric_name, row.metric_name),
                "stat_lift": row.lift_rel,
                "p_value": row.p_value,
                "p_display": row.p_display,
                "alpha": row.alpha,
                "alpha_display": row.alpha_display,
                "test_method": row.test_method,
                "test_reason": row.test_reason,
            }
        )
        rows.append(item)

    rec = recommendation.iloc[0]
    item = _empty_master_row("recommendation")
    item.update(
        {
            "chart_group": "上线建议",
            "label": rec["headline"],
            "value": 1,
            "lift_abs": rec["purchase_rate_lift_abs"],
            "recommendation": rec["recommendation"],
            "display_value": str(rec["decision_label"]),
        }
    )
    rows.append(item)

    return pd.DataFrame(rows)


def build_tableau_dashboard_inputs(
    export_dir: str | Path = "exports/tableau",
    output_dir: str | Path = "tableau/dashboard_inputs",
) -> list[Path]:
    frames = _read_exports(export_dir)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    stats = _build_statistical_tests(frames["stats"])
    kpis = _build_kpi_cards(frames["metrics"], stats)
    funnel = _build_funnel_steps(frames["funnel"])
    segments = _build_segment_heatmap(frames["segments"])
    recommendation = _build_recommendation(frames["recommendation"], frames["srm"])
    master = _build_dashboard_master(kpis, funnel, segments, stats, recommendation)

    tables = {
        "kpi_cards.csv": kpis,
        "funnel_steps.csv": funnel,
        "segment_heatmap.csv": segments,
        "statistical_tests.csv": stats,
        "recommendation.csv": recommendation,
        "dashboard_master.csv": master,
    }

    written: list[Path] = []
    for filename, frame in tables.items():
        path = output / filename
        frame.to_csv(path, index=False)
        written.append(path)

    workbook_path = output / "tableau_dashboard_pack.xlsx"
    with pd.ExcelWriter(workbook_path, engine="openpyxl") as writer:
        kpis.to_excel(writer, sheet_name="核心指标卡", index=False)
        funnel.to_excel(writer, sheet_name="转化漏斗", index=False)
        segments.to_excel(writer, sheet_name="分群诊断", index=False)
        stats.to_excel(writer, sheet_name="统计检验", index=False)
        recommendation.to_excel(writer, sheet_name="上线建议", index=False)
        master.to_excel(writer, sheet_name="仪表板主表", index=False)
    written.append(workbook_path)

    return written


def main() -> None:
    written = build_tableau_dashboard_inputs()
    for path in written:
        print(path)


if __name__ == "__main__":
    main()
