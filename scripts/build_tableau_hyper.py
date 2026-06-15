from __future__ import annotations

from importlib import import_module
from pathlib import Path
import re
from typing import Iterable

import pandas as pd
from pandas.api.types import is_bool_dtype, is_integer_dtype, is_numeric_dtype


def collect_tableau_csvs(exports_dir: str | Path = "exports/tableau") -> list[Path]:
    """Return Tableau CSV extracts in a deterministic order."""
    root = Path(exports_dir)
    if not root.exists():
        return []
    return sorted(path for path in root.glob("*.csv") if path.is_file())


def _load_hyper_api():
    try:
        return import_module("tableauhyperapi")
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Optional Tableau Hyper export requires the Tableau Hyper API. "
            "Install it with: pip install tableauhyperapi"
        ) from exc


def _table_name(csv_path: Path) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]+", "_", csv_path.stem).strip("_")
    return cleaned or "tableau_export"


def _hyper_sql_type(hyper, series: pd.Series):
    if is_bool_dtype(series):
        return hyper.SqlType.bool()
    if is_integer_dtype(series):
        return hyper.SqlType.big_int()
    if is_numeric_dtype(series):
        return hyper.SqlType.double()
    return hyper.SqlType.text()


def _python_rows(frame: pd.DataFrame) -> Iterable[tuple[object, ...]]:
    clean_frame = frame.where(pd.notna(frame), None)
    for row in clean_frame.itertuples(index=False, name=None):
        yield tuple(value.item() if hasattr(value, "item") else value for value in row)


def build_hyper_from_csv_exports(
    exports_dir: str | Path = "exports/tableau",
    output_path: str | Path = "exports/tableau/experiment_analytics.hyper",
) -> Path:
    csv_files = collect_tableau_csvs(exports_dir)
    if not csv_files:
        raise FileNotFoundError(f"No Tableau CSV exports found in {Path(exports_dir)}")

    hyper = _load_hyper_api()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    schema_name = "Extract"
    with hyper.HyperProcess(telemetry=hyper.Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as process:
        with hyper.Connection(
            endpoint=process.endpoint,
            database=str(output),
            create_mode=hyper.CreateMode.CREATE_AND_REPLACE,
        ) as connection:
            connection.catalog.create_schema(schema_name)
            for csv_path in csv_files:
                frame = pd.read_csv(csv_path)
                table = hyper.TableName(schema_name, _table_name(csv_path))
                table_definition = hyper.TableDefinition(
                    table_name=table,
                    columns=[
                        hyper.TableDefinition.Column(column, _hyper_sql_type(hyper, frame[column]))
                        for column in frame.columns
                    ],
                )
                connection.catalog.create_table(table_definition)
                with hyper.Inserter(connection, table_definition) as inserter:
                    inserter.add_rows(_python_rows(frame))
                    inserter.execute()

    return output


def main() -> None:
    output = build_hyper_from_csv_exports()
    print(f"Wrote Tableau Hyper extract: {output}")


if __name__ == "__main__":
    main()
