CREATE OR REPLACE TABLE mart_srm_check AS
WITH counts AS (
  SELECT variant, COUNT(DISTINCT user_id) AS assigned_users
  FROM fact_experiment_assignment
  GROUP BY variant
),
totals AS (
  SELECT SUM(assigned_users) AS total_users FROM counts
)
SELECT
  c.variant,
  c.assigned_users,
  t.total_users,
  0.5 AS expected_share,
  c.assigned_users * 1.0 / t.total_users AS observed_share,
  c.assigned_users - (t.total_users * 0.5) AS user_delta_from_expected
FROM counts c
CROSS JOIN totals t;

CREATE OR REPLACE TABLE mart_experiment_metrics AS
WITH assigned AS (
  SELECT variant, COUNT(DISTINCT user_id) AS assigned_users
  FROM fact_experiment_assignment
  GROUP BY variant
),
events AS (
  SELECT
    variant,
    COUNT(DISTINCT CASE WHEN event_type = 'exposure' THEN user_id END) AS exposure_users,
    COUNT(DISTINCT CASE WHEN event_type = 'click' THEN user_id END) AS click_users,
    COUNT(DISTINCT CASE WHEN event_type = 'activation' THEN user_id END) AS activation_users,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS purchase_users,
    COUNT(DISTINCT CASE WHEN event_type = 'return_visit' THEN user_id END) AS retained_users
  FROM fact_events
  GROUP BY variant
),
orders AS (
  SELECT variant, SUM(revenue) AS revenue, SUM(refund_amount) AS refund_amount
  FROM fact_orders
  GROUP BY variant
)
SELECT
  a.variant,
  a.assigned_users,
  e.exposure_users,
  e.click_users,
  e.activation_users,
  e.purchase_users,
  e.retained_users,
  COALESCE(o.revenue, 0) AS revenue,
  COALESCE(o.refund_amount, 0) AS refund_amount,
  e.click_users * 1.0 / NULLIF(e.exposure_users, 0) AS ctr,
  e.activation_users * 1.0 / NULLIF(e.exposure_users, 0) AS activation_rate,
  e.purchase_users * 1.0 / NULLIF(e.exposure_users, 0) AS purchase_rate,
  e.retained_users * 1.0 / NULLIF(a.assigned_users, 0) AS retention_rate,
  COALESCE(o.revenue, 0) * 1.0 / NULLIF(a.assigned_users, 0) AS arpu
FROM assigned a
JOIN events e USING (variant)
LEFT JOIN orders o USING (variant);

CREATE OR REPLACE TABLE mart_funnel_metrics AS
SELECT variant, 'assigned' AS funnel_stage, COUNT(DISTINCT user_id) AS users
FROM fact_experiment_assignment
GROUP BY variant
UNION ALL
SELECT variant, event_type AS funnel_stage, COUNT(DISTINCT user_id) AS users
FROM fact_events
WHERE event_type IN ('exposure', 'click', 'activation', 'purchase', 'return_visit')
GROUP BY variant, event_type;

CREATE OR REPLACE TABLE mart_segment_metrics AS
WITH user_events AS (
  SELECT
    u.channel,
    u.device,
    u.user_type,
    u.activity_segment,
    a.variant,
    COUNT(DISTINCT a.user_id) AS assigned_users,
    COUNT(DISTINCT CASE WHEN e.event_type = 'click' THEN e.user_id END) AS click_users,
    COUNT(DISTINCT CASE WHEN e.event_type = 'purchase' THEN e.user_id END) AS purchase_users
  FROM dim_users u
  JOIN fact_experiment_assignment a USING (user_id)
  LEFT JOIN fact_events e USING (user_id, variant)
  GROUP BY u.channel, u.device, u.user_type, u.activity_segment, a.variant
)
SELECT
  channel,
  device,
  user_type,
  activity_segment,
  variant,
  assigned_users,
  click_users,
  purchase_users,
  click_users * 1.0 / NULLIF(assigned_users, 0) AS click_rate,
  purchase_users * 1.0 / NULLIF(assigned_users, 0) AS purchase_rate,
  CASE WHEN assigned_users < 200 THEN 1 ELSE 0 END AS small_sample_flag
FROM user_events;

CREATE OR REPLACE TABLE mart_recommendation_inputs AS
WITH metrics AS (
  SELECT * FROM mart_experiment_metrics
),
wide AS (
  SELECT
    MAX(CASE WHEN variant = 'control' THEN purchase_rate END) AS control_purchase_rate,
    MAX(CASE WHEN variant = 'treatment' THEN purchase_rate END) AS treatment_purchase_rate,
    MAX(CASE WHEN variant = 'control' THEN arpu END) AS control_arpu,
    MAX(CASE WHEN variant = 'treatment' THEN arpu END) AS treatment_arpu
  FROM metrics
)
SELECT
  control_purchase_rate,
  treatment_purchase_rate,
  treatment_purchase_rate - control_purchase_rate AS purchase_rate_lift_abs,
  control_arpu,
  treatment_arpu,
  treatment_arpu - control_arpu AS arpu_lift_abs,
  CASE
    WHEN treatment_purchase_rate > control_purchase_rate AND treatment_arpu >= control_arpu THEN 'launch'
    WHEN treatment_purchase_rate > control_purchase_rate THEN 'iterate'
    ELSE 'hold'
  END AS recommendation
FROM wide;

CREATE OR REPLACE TABLE mart_statistical_tests AS
WITH metric_counts AS (
  SELECT
    'ctr' AS metric_name,
    variant,
    click_users AS successes,
    exposure_users AS trials
  FROM mart_experiment_metrics
  UNION ALL
  SELECT
    'purchase_rate' AS metric_name,
    variant,
    purchase_users AS successes,
    exposure_users AS trials
  FROM mart_experiment_metrics
  UNION ALL
  SELECT
    'retention_rate' AS metric_name,
    variant,
    retained_users AS successes,
    assigned_users AS trials
  FROM mart_experiment_metrics
),
wide AS (
  SELECT
    metric_name,
    MAX(CASE WHEN variant = 'control' THEN successes END) AS control_successes,
    MAX(CASE WHEN variant = 'control' THEN trials END) AS control_trials,
    MAX(CASE WHEN variant = 'treatment' THEN successes END) AS treatment_successes,
    MAX(CASE WHEN variant = 'treatment' THEN trials END) AS treatment_trials
  FROM metric_counts
  GROUP BY metric_name
),
rates AS (
  SELECT
    metric_name,
    control_successes,
    control_trials,
    treatment_successes,
    treatment_trials,
    control_successes * 1.0 / NULLIF(control_trials, 0) AS control_rate,
    treatment_successes * 1.0 / NULLIF(treatment_trials, 0) AS treatment_rate
  FROM wide
),
stats AS (
  SELECT
    metric_name,
    control_successes,
    control_trials,
    treatment_successes,
    treatment_trials,
    control_rate,
    treatment_rate,
    treatment_rate - control_rate AS lift_abs,
    (treatment_rate - control_rate) / NULLIF(control_rate, 0) AS lift_rel,
    SQRT(
      (control_rate * (1 - control_rate) / NULLIF(control_trials, 0)) +
      (treatment_rate * (1 - treatment_rate) / NULLIF(treatment_trials, 0))
    ) AS standard_error
  FROM rates
)
SELECT
  metric_name,
  control_successes,
  control_trials,
  treatment_successes,
  treatment_trials,
  control_rate,
  treatment_rate,
  lift_abs,
  lift_rel,
  standard_error,
  lift_abs / NULLIF(standard_error, 0) AS z_score,
  lift_abs - 1.96 * standard_error AS ci_lower,
  lift_abs + 1.96 * standard_error AS ci_upper,
  CASE
    WHEN ci_lower > 0 THEN 'positive'
    WHEN ci_upper < 0 THEN 'negative'
    ELSE 'inconclusive'
  END AS inference
FROM stats;
