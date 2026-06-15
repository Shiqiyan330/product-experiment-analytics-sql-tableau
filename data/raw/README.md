# 原始数据目录

推荐的 Kaggle 候选数据集：

1. Marketing A/B Testing：https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing
2. Kaggle 搜索候选：`A/B Testing DataSet`
3. 备选方向：电商用户行为或事件日志数据集

请将下载后的原始 CSV 文件放在本目录。原始 Kaggle 文件已被 `.gitignore` 忽略，不会提交到 Git。

如果使用首选 Marketing A/B Testing 数据集，请保存为：

```text
data/raw/marketing_AB.csv
```

然后运行：

```bash
make data
```

数据准备脚本会将 Kaggle 字段规范化为项目统一的分析表，并写入 `data/analysis/`。

如果本地没有合适的 Kaggle 文件，也可以直接运行：

```bash
make data
```

此时脚本会生成确定性的模拟产品实验数据，用于复现 SQL 和 Tableau 分析流程。

