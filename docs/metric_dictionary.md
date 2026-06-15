# 指标字典

## SRM

SRM（Sample Ratio Mismatch，样本比例不一致）用于检查实验组和对照组的实际分流比例是否明显偏离预期比例。

本项目导出各版本的分流用户数和实际分流占比，用于判断实验流量是否可信。

## CTR

```text
click_users / exposure_users
```

点击率，衡量曝光用户中发生点击行为的比例。

## 激活率

```text
activation_users / exposure_users
```

衡量曝光用户中到达激活事件的比例。

## 购买率

```text
purchase_users / exposure_users
```

衡量曝光用户中最终产生购买行为的比例，是本项目重点观察的下游转化指标。

## 留存率

```text
retained_users / assigned_users
```

衡量实验分流用户中次日回访的比例。当前项目中的留存字段来自模拟产品实验数据。

## ARPU

```text
revenue / assigned_users
```

平均每分流用户收入，用于观察实验策略的收入方向。

## Lift

```text
treatment_rate - control_rate
```

实验组相对对照组的绝对提升值。对于转化率指标，该值通常以百分点解释。

## 95% 置信区间

```text
lift_abs +/- 1.96 * standard_error
```

本项目使用正态近似计算两个独立比例差异的置信区间。该方法适合轻量级实验复盘，但不能替代完整的生产级实验平台。

## p 值

p 值用于衡量在“实验组和对照组无真实差异”的假设下，观察到当前或更极端差异的概率。

本项目中：

- `p < 0.05`：认为达到统计显著。
- `p >= 0.05`：认为暂未达到统计显著。

