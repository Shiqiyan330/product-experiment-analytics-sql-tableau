# Tableau Dashboard Specification

## Objective

Build a Tableau dashboard that communicates an A/B experiment decision clearly enough for a product or operations team to act on it.

The dashboard should not simply show metric lift. It should separate statistical evidence from business direction:

- CTR is statistically significant.
- Purchase rate and retention rate are not statistically significant.
- ARPU is directional and should be monitored rather than overclaimed.

## Audience

The dashboard is designed for product managers, operations analysts, and data analysts who need a fast experiment readout:

- What changed?
- Is the change statistically reliable?
- Where should the team investigate next?
- Should the feature launch?

## Data Sources

Use the final Tableau package:

```text
exports/tableau/manual_dashboard_summary.csv
exports/tableau/manual_dashboard_funnel.csv
exports/tableau/manual_dashboard_segments.csv
exports/tableau/manual_dashboard_stats.csv
exports/tableau/manual_dashboard_srm.csv
exports/tableau/manual_dashboard_annotations.csv
```

The SQL pipeline also produces intermediate `mart_*.csv` files, but those are treated as reproducible build artifacts rather than portfolio-facing files.

## Page Structure

The dashboard is a single-page experiment command center.

### Header

Title:

```text
AB-test——是否使用实验组策略？
```

Subtitle or note:

```text
SQL 取数生成的 A/B 实验复盘：转化漏斗、统计证据与上线判断。
```

### KPI Area

Show compact treatment-control comparisons for:

- 点击率
- 购买率
- 留存率
- ARPU

The KPI area should make it obvious that CTR improved, but it should not imply that all downstream metrics are significant.

### Funnel

Show treatment and control side by side across:

1. 分流用户
2. 曝光用户
3. 点击用户
4. 激活用户
5. 购买用户
6. 留存用户

The funnel explains whether the treatment effect stays upstream or reaches conversion.

### Segment Diagnosis

Rank segments by purchase rate and expose detail rows for:

- 渠道
- 设备
- 用户类型
- 活跃度
- 版本
- 分流用户数
- 点击用户数
- 购买用户数

This turns the dashboard from a top-line readout into a next-step investigation tool.

### Statistical Evidence

Display:

- 指标
- 实验组转化率
- 对照组转化率
- 绝对提升百分点
- z值
- p值展示
- 显著性阈值
- 显著性结论
- 检验方法

The expected conclusion is:

```text
点击率显著正向；购买率和留存率暂未显著。
```

## Visual Style

Use a quiet analytic style:

- White background.
- Muted gridlines.
- Strong color only for comparison and significance.
- Avoid decorative gradients.
- Keep labels visible because this project is meant to be reviewed as a portfolio artifact.

## Decision Language

Use cautious decision language:

```text
建议继续小流量观察，而不是立即全面上线。
```

Reason:

```text
实验组显著提升点击率，但购买率、留存率尚未达到 α=0.05 的显著性标准；ARPU 仅作为方向性指标辅助判断。
```

