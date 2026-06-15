# Kaggle 数据评估

## 首选候选数据集

- 名称：Marketing A/B Testing
- URL：https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing
- 使用说明：原始数据许可和使用限制以 Kaggle 页面为准；原始文件不提交到 Git。
- 适用场景：广告投放或营销活动 A/B 转化分析。
- 当前决策：可以作为真实 A/B 转化数据来源，但需要明确它不包含完整产品漏斗、收入和留存字段。

## 备选数据集

- 名称：A/B Testing DataSet
- 获取方式：在 Kaggle 搜索 `A/B Testing DataSet`
- 使用说明：使用前需要核对数据许可、字段含义和实验背景。
- 适用场景：如果包含 impression、click、purchase、earning 等字段，可用于更完整的实验指标分析。

## 接入方式

如果已下载首选数据集，请将文件保存为：

```text
data/raw/marketing_AB.csv
```

项目也支持通过 `kagglehub` 自动下载：

```python
import kagglehub

path = kagglehub.dataset_download("faviovaz/marketing-ab-testing")
```

如果本地文件存在或 Kaggle 可下载，`prepare_analysis_data.py` 会将其转换为项目统一的分析表结构。

如果 Kaggle 无法访问，项目会自动回退到确定性的模拟产品实验数据，以保证 SQL、测试和 Tableau 数据包可以继续复现。

## 字段适配判断

Marketing A/B Testing 的优点：

- 有真实实验组/对照组字段。
- 有广告展示与转化信息。
- 适合演示 A/B 转化率比较和显著性检验。

主要限制：

- 缺少收入字段，无法直接计算真实 ARPU。
- 缺少留存字段，无法直接分析次日留存。
- 缺少多阶段产品漏斗事件，无法完整拆解曝光、点击、激活、购买、留存。
- 样本分配并非理想 50/50，需要在 readout 中说明分流限制。

## 看板叙事建议

如果最终使用 Kaggle 数据，看板应强调：

- 实验组和对照组转化率对比。
- p 值、置信区间和显著性阈值。
- 数据源本身的样本比例限制。

如果使用模拟产品实验数据，看板应强调：

- SQL + Tableau 的完整分析流程。
- 产品漏斗、收入、留存和分群诊断的综合表达。
- 模拟数据仅用于方法展示，不代表真实业务效果。

