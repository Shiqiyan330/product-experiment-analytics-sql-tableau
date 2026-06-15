# Metric Dictionary

## SRM

Sample ratio mismatch checks whether observed variant allocation differs materially from expected allocation. This project exports assigned users and observed share by variant for review.

## CTR

`click_users / exposure_users`

Measures the share of exposed users who clicked.

## Activation Rate

`activation_users / exposure_users`

Measures the share of exposed users who reached the activation event.

## Purchase Rate

`purchase_users / exposure_users`

Measures downstream conversion after exposure.

## Retention Rate

`retained_users / assigned_users`

Measures the share of assigned users who returned the next day in the synthetic dataset.

## ARPU

`revenue / assigned_users`

Measures revenue per assigned user.

## Lift

`treatment_rate - control_rate`

Measures the absolute treatment-control difference for a selected rate metric.

## 95% Confidence Interval

`lift_abs +/- 1.96 * standard_error`

The project uses a normal approximation for two independent proportions. This is a lightweight experiment readout method, not a replacement for a production experimentation platform.
