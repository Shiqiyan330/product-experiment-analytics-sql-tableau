# Tableau 看板搭建指南

本文档说明如何使用 `exports/tableau/` 下的最终 CSV 数据包，复刻已发布的 Tableau Public 看板。

已发布看板：

https://public.tableau.com/app/profile/.81716061/viz/final_17815542884280/AB-test?publish=yes

## 数据源

在 Tableau 中连接以下 CSV：

- `exports/tableau/manual_dashboard_summary.csv`
- `exports/tableau/manual_dashboard_funnel.csv`
- `exports/tableau/manual_dashboard_segments.csv`
- `exports/tableau/manual_dashboard_stats.csv`
- `exports/tableau/manual_dashboard_srm.csv`
- `exports/tableau/manual_dashboard_annotations.csv`
- `exports/tableau/manual_dashboard_field_dictionary.csv`

这些表已经使用中文字段名，工作表标题、表头和注释可以直接在 Tableau 中使用。

## 看板布局

推荐看板尺寸：

```text
1100 x 1600
```

推荐纵向顺序：

1. 标题：`AB-test——是否使用实验组策略？`
2. KPI 卡片
3. 转化漏斗
4. 分群购买率排行
5. 分群明细表
6. 统计证据表
7. 脚注和 Tableau 工具栏

## 工作表

### KPI 卡片

数据源：`manual_dashboard_summary.csv`

创建紧凑的文本表或 KPI 卡片，展示：

- `点击率`
- `购买率`
- `留存率`
- `ARPU`

使用 `版本` 区分实验组和对照组。KPI 区应保持简洁，让读者一眼看到实验组和对照组的核心差异。

### 转化漏斗

数据源：`manual_dashboard_funnel.csv`

创建横向条形图：

- 行：`漏斗阶段`
- 列：`用户数`
- 颜色：`版本`
- 排序：`阶段排序`
- 标签：`用户数` 和 `占分流用户比例`

该图用于解释实验策略是只提升点击，还是继续传导到激活、购买和留存。

### 分群购买率排行

数据源：`manual_dashboard_segments.csv`

创建横向排行图：

- 行：`分群名称`
- 列：`购买率`
- 颜色：`购买率`
- 如视图过密，可筛选 top 10-15 个分群

该视图用于识别实验策略在哪些用户分群上更值得继续观察。

### 分群明细表

数据源：`manual_dashboard_segments.csv`

创建明细表，字段包括：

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

建议从“分群购买率排行”到“分群明细表”添加筛选动作。

### 统计证据表

数据源：`manual_dashboard_stats.csv`

创建条形图或表格视图，字段包括：

- `指标`
- `实验组转化率`
- `对照组转化率`
- `绝对提升百分点`
- `z值`
- `p值展示`
- `显著性阈值`
- `显著性结论`
- `检验方法`

对 `显著性结论` 使用颜色：

- `显著正向`：蓝色或绿色
- `暂未显著`：橙色或灰色

当前 readout 应明确表达：只有点击率达到统计显著。

## 交互设置

添加一个看板筛选动作：

```text
Dashboard > Actions > Add Action > Filter
Source sheet: 分群购买率排行
Target sheet: 分群明细表
Run action on: Select
Clearing selection: Show all values
```

这个交互提供轻量级下钻能力，同时不会让工作簿过度复杂。

## 脚注

使用 `manual_dashboard_annotations.csv` 中的统计说明：

```text
CTR、购买率、留存率为二元转化率，使用双样本比例 z 检验；显著性阈值 α=0.05。
```

推荐最终解读：

```text
实验组显著提升点击率，但购买率和留存率暂未达到统计显著。建议继续小流量观察购买率、留存率与 ARPU。
```

