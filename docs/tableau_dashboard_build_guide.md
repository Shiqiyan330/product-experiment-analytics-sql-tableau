# Tableau Dashboard Build Guide

This guide documents how the published Tableau Public dashboard can be rebuilt from the final CSV package in `exports/tableau/`.

Published dashboard:

https://public.tableau.com/app/profile/.81716061/viz/final_17815542884280/AB-test?publish=yes

## Data Sources

Connect Tableau to these CSV files:

- `exports/tableau/manual_dashboard_summary.csv`
- `exports/tableau/manual_dashboard_funnel.csv`
- `exports/tableau/manual_dashboard_segments.csv`
- `exports/tableau/manual_dashboard_stats.csv`
- `exports/tableau/manual_dashboard_srm.csv`
- `exports/tableau/manual_dashboard_annotations.csv`
- `exports/tableau/manual_dashboard_field_dictionary.csv`

The fields are already labeled in Chinese so the worksheet titles, table headers, and annotations can be used directly in Tableau.

## Dashboard Layout

Recommended dashboard size:

```text
1100 x 1600
```

Recommended vertical order:

1. Title: `AB-test——是否使用实验组策略？`
2. KPI cards
3. Conversion funnel
4. Segment purchase-rate ranking
5. Segment detail table
6. Statistical evidence table
7. Footnote and Tableau toolbar

## Worksheets

### KPI Cards

Source: `manual_dashboard_summary.csv`

Create a compact text table for:

- `点击率`
- `购买率`
- `留存率`
- `ARPU`

Use `版本` as the treatment/control split. Keep the KPI area concise so the audience immediately sees the treatment-control comparison.

### Conversion Funnel

Source: `manual_dashboard_funnel.csv`

Build a horizontal bar chart:

- Rows: `漏斗阶段`
- Columns: `用户数`
- Color: `版本`
- Sort: `阶段排序`
- Label: `用户数` and `占分流用户比例`

This chart explains whether the treatment only increases clicks or also moves downstream funnel stages.

### Segment Purchase Ranking

Source: `manual_dashboard_segments.csv`

Build a horizontal ranking chart:

- Rows: `分群名称`
- Columns: `购买率`
- Color: `购买率`
- Filter: top 10-15 segments if the view is crowded

Use this view to identify where the treatment strategy looks most promising.

### Segment Detail Table

Source: `manual_dashboard_segments.csv`

Build a table with:

- `样本提示`
- `活跃度`
- `渠道`
- `用户类型`
- `设备`
- `版本`
- `分流用户数`
- `点击用户数`
- `购买用户数`
- `点击率`
- `购买率`

Add a dashboard filter action from the segment ranking chart to this detail table.

### Statistical Evidence Table

Source: `manual_dashboard_stats.csv`

Build a bar or table view with:

- `指标`
- `实验组转化率`
- `对照组转化率`
- `绝对提升百分点`
- `z值`
- `p值展示`
- `显著性阈值`
- `显著性结论`
- `检验方法`

Use color on `显著性结论`:

- `显著正向`: blue or green
- `暂未显著`: orange or gray

The current readout should show that only CTR is statistically significant.

## Interaction

Add one dashboard action:

```text
Dashboard > Actions > Add Action > Filter
Source sheet: 分群购买率排行
Target sheet: 分群明细表
Run action on: Select
Clearing selection: Show all values
```

This gives the dashboard a lightweight drill-down path without making the workbook complicated.

## Footnote

Use the statistical note from `manual_dashboard_annotations.csv`:

```text
CTR、购买率、留存率为二元转化率，使用双样本比例 z 检验；显著性阈值 α=0.05。
```

Recommended final interpretation:

```text
实验组显著提升点击率，但购买率和留存率暂未达到统计显著。建议继续小流量观察购买率、留存率与 ARPU。
```

