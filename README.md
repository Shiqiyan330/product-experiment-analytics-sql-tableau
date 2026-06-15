# 产品实验分析项目：SQL + Tableau A/B Test

Tableau Public 作品页：[AB-test dashboard](https://public.tableau.com/app/profile/.81716061/viz/final_17815542884280/AB-test?publish=yes)

![Tableau Public dashboard](assets/tableau_public_dashboard_full.png)

## 项目概述

这是一个可复现的产品 A/B 实验分析项目。项目从用户级实验数据出发，通过 SQL 构建指标宽表、漏斗表、分群诊断表和统计检验表，并最终在 Tableau Public 上发布一个用于实验决策的可视化看板。

项目场景面向数据分析/产品分析面试：判断实验流量是否可靠，比较实验组与对照组的关键指标，拆解转化漏斗，定位表现较好的用户分群，并用看板给出谨慎的上线判断。

## 分析问题

1. 实验流量分配是否可信？
2. 实验组是否提升了产品互动或转化？
3. 哪个漏斗环节变化最大？
4. 哪些用户分群贡献了更好的表现？
5. 现有证据是否足够支持上线，还是应该继续观察？

## 核心结论

当前看板显示：实验组的点击率有统计显著提升，但购买率和留存率在 `alpha = 0.05` 水平下暂未显著。

推荐解读：

> 实验策略提升了上游点击行为，但下游购买和留存证据还不足以支持全面上线。更稳妥的决策是继续小流量灰度，监控购买率、留存率和 ARPU，并延长实验周期后再判断是否扩大上线。

## 分析流程

项目分为四层：

1. 数据准备：将原始数据或模拟实验数据整理为分析表。
2. SQL 建模：计算 SRM、核心 KPI、漏斗、分群和统计检验结果。
3. Tableau 数据包：导出带中文字段的 CSV，便于手工搭建 Tableau 看板。
4. 看板表达：在 Tableau Public 发布包含 KPI、漏斗、分群诊断和统计证据的实验决策看板。

```text
data/analysis/*.csv
        |
        v
sql/*.sql
        |
        v
exports/tableau/manual_dashboard_*.csv
        |
        v
tableau/final_dashboard.twb + Tableau Public
```

## 仓库结构

```text
assets/
  tableau_public_dashboard_full.png      # 已发布看板截图

data/
  analysis/                              # 分析用 CSV 表
  raw/README.md                          # 原始数据放置说明

docs/
  experiment_readout.md                  # 实验解读模板
  kaggle_data_assessment.md              # Kaggle 数据可用性评估
  metric_dictionary.md                   # 指标口径说明
  project_writeup.md                     # 项目思路与看板叙事
  tableau_dashboard_build_guide.md       # Tableau 手工搭建步骤
  tableau_dashboard_spec.md              # 看板设计规范
  tableau_manual_data_guide.md           # Tableau 数据包说明

exports/tableau/
  manual_dashboard_*.csv                 # 最终 Tableau 数据包

scripts/
  prepare_analysis_data.py               # 生成分析表
  run_sql_pipeline.py                    # 运行 DuckDB SQL 管线
  build_tableau_manual_dataset.py        # 生成中文 Tableau CSV 数据包
  check_outputs.py                       # 校验输出

sql/
  00_create_schema.sql
  10_core_marts.sql
  20_export_tableau.sql

tableau/
  final_dashboard.twb                    # 发布用 Tableau 工作簿

tests/
  test_*.py                              # 可复现性测试
```

## 指标与检验方法

核心指标：

- CTR：`click_users / exposure_users`
- 购买率：`purchase_users / exposure_users`
- 留存率：`retained_users / assigned_users`
- ARPU：`revenue / assigned_users`
- Lift：`treatment_rate - control_rate`

统计方法：

- CTR、购买率、留存率都是二元转化率指标。
- 项目使用双样本比例 z 检验。
- 显著性阈值：`alpha = 0.05`。
- ARPU 在看板中作为方向性业务指标展示，不作为主要显著性结论。

当前统计证据：

| 指标 | p 值 | 结论 |
| --- | ---: | --- |
| 点击率 | 0.003 | 显著正向 |
| 购买率 | 0.231 | 暂未显著 |
| 留存率 | 0.115 | 暂未显著 |

## 复现数据包

安装依赖：

```powershell
pip install -r requirements.txt
```

运行数据管线：

```powershell
python scripts/prepare_analysis_data.py
python scripts/run_sql_pipeline.py
python scripts/check_outputs.py
python scripts/build_tableau_manual_dataset.py
```

运行测试：

```powershell
pytest -q
```

最终 Tableau CSV 数据包会写入：

```text
exports/tableau/manual_dashboard_*.csv
```

## Tableau 看板设计

已发布看板采用“实验决策复盘”的结构：

- KPI 卡片展示点击率、购买率、留存率和 ARPU。
- 漏斗条形图比较实验组和对照组在曝光、点击、激活、购买、留存阶段的差异。
- 分群排行展示渠道、设备、用户类型和活跃度组合下的购买率表现。
- 分群明细表支持从排行视图下钻到样本和行为明细。
- 统计证据表直接展示 p 值和显著性阈值，避免只看业务提升而过度解读。

## 说明

项目会优先尝试使用 Kaggle Marketing A/B 数据集。当真实数据缺少漏斗、收入或留存字段时，项目会使用确定性的模拟产品实验数据来展示完整分析流程。模拟数据用于证明分析方法和工程复现能力，不用于声称真实业务影响。

