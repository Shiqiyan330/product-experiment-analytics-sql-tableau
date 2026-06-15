COPY mart_srm_check TO 'exports/tableau/mart_srm_check.csv' (HEADER, DELIMITER ',');
COPY mart_experiment_metrics TO 'exports/tableau/mart_experiment_metrics.csv' (HEADER, DELIMITER ',');
COPY mart_funnel_metrics TO 'exports/tableau/mart_funnel_metrics.csv' (HEADER, DELIMITER ',');
COPY mart_segment_metrics TO 'exports/tableau/mart_segment_metrics.csv' (HEADER, DELIMITER ',');
COPY mart_recommendation_inputs TO 'exports/tableau/mart_recommendation_inputs.csv' (HEADER, DELIMITER ',');
COPY mart_statistical_tests TO 'exports/tableau/mart_statistical_tests.csv' (HEADER, DELIMITER ',');
