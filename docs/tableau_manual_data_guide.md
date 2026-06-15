# Tableau 手工建图数据包说明

## 目标

给 Tableau Desktop / Tableau Public 手工拖拽建图使用，优先连接 `exports/tableau/` 目录下的 `manual_dashboard_*.csv`。DuckDB 文件可通过脚本重新生成，但发布仓库默认只保留 CSV 数据包。

## 推荐连接顺序

1. `manual_dashboard_summary`
2. `manual_dashboard_funnel`
3. `manual_dashboard_segments`
4. `manual_dashboard_stats`
5. `manual_dashboard_srm`
6. `manual_dashboard_annotations`
7. `manual_dashboard_field_dictionary`

## 各表用途

- `manual_dashboard_summary`: 总览卡片，放核心 KPI 和上线建议。
- `manual_dashboard_funnel`: 漏斗图，按版本和阶段展示用户数。
- `manual_dashboard_segments`: 分群诊断，适合做表格、热力图、筛选器。
- `manual_dashboard_stats`: 统计证据，适合做显著性展示。
- `manual_dashboard_srm`: SRM 检查，适合放在底部说明区。
- `manual_dashboard_annotations`: 中文标题、脚注、注释文本，可直接复制进 Tableau。
- `manual_dashboard_field_dictionary`: 字段字典，方便你标注每张表里的中文含义。

## 建图建议

- 主标题：`实验指挥中心`
- 副标题：`SQL 取数生成的 A/B 实验复盘：转化漏斗、统计证据与上线判断。`
- 上线建议：从 `manual_dashboard_summary` 的 `上线建议` 读取
- 统计脚注：直接使用 `manual_dashboard_annotations`
- 筛选维度：`版本`、`渠道`、`设备`、`用户类型`

## 中文字段建议

- `版本`：对照组 / 实验组
- `分群名称`：渠道 + 设备 + 用户类型 + 活跃度
- `显著性结论`：显著正向 / 暂未显著
- `检验方法`：双样本比例 z 检验
- `显著性阈值`：α=0.05

## 取数方式

如果你要在 Tableau 里手工搭建：

- 直接拖 `manual_dashboard_summary` 做 KPI 卡
- 直接拖 `manual_dashboard_funnel` 做条形漏斗
- 直接拖 `manual_dashboard_segments` 做分群表和筛选
- 直接拖 `manual_dashboard_stats` 做统计证据
- 直接拖 `manual_dashboard_annotations` 做文字区
