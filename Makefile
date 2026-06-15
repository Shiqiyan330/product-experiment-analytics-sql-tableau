.PHONY: data sql check dashboard test

data:
	python scripts/prepare_analysis_data.py

sql:
	python scripts/run_sql_pipeline.py

check:
	python scripts/check_outputs.py

dashboard:
	python scripts/build_tableau_manual_dataset.py

test:
	pytest -q
