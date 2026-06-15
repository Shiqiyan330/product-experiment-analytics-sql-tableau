CREATE OR REPLACE VIEW dim_users AS
SELECT * FROM read_csv_auto('data/analysis/users.csv');

CREATE OR REPLACE VIEW fact_experiment_assignment AS
SELECT * FROM read_csv_auto('data/analysis/experiment_assignments.csv');

CREATE OR REPLACE VIEW fact_events AS
SELECT * FROM read_csv_auto('data/analysis/events.csv');

CREATE OR REPLACE VIEW fact_orders AS
SELECT
  CAST(user_id AS BIGINT) AS user_id,
  order_time,
  order_date,
  CAST(revenue AS DOUBLE) AS revenue,
  CAST(refund_amount AS DOUBLE) AS refund_amount,
  variant
FROM read_csv_auto('data/analysis/orders.csv', all_varchar = true);
