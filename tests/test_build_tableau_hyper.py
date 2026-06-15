from pathlib import Path

import pytest

from scripts.build_tableau_hyper import build_hyper_from_csv_exports, collect_tableau_csvs


def _clean_csvs(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for path in root.glob("*"):
        if path.is_file():
            path.unlink()


def test_collect_tableau_csvs_returns_sorted_csv_files() -> None:
    root = Path(".test-output/tableau_hyper_collect")
    _clean_csvs(root)
    (root / "mart_z.csv").write_text("id,value\n1,2\n", encoding="utf-8")
    (root / "mart_a.csv").write_text("id,value\n1,2\n", encoding="utf-8")
    (root / "notes.txt").write_text("skip me\n", encoding="utf-8")

    assert [path.name for path in collect_tableau_csvs(root)] == ["mart_a.csv", "mart_z.csv"]


def test_build_hyper_from_csv_exports_requires_csv_files() -> None:
    root = Path(".test-output/tableau_hyper_empty")
    _clean_csvs(root)
    with pytest.raises(FileNotFoundError, match="No Tableau CSV exports found"):
        build_hyper_from_csv_exports(root, root / "experiment_analytics.hyper")


def test_build_hyper_from_csv_exports_has_actionable_dependency_error(monkeypatch) -> None:
    root = Path(".test-output/tableau_hyper_dependency")
    _clean_csvs(root)
    (root / "mart_example.csv").write_text("id,value\n1,2\n", encoding="utf-8")

    def fake_import(name: str):
        if name == "tableauhyperapi":
            raise ModuleNotFoundError(name)
        raise AssertionError(f"unexpected import: {name}")

    monkeypatch.setattr("scripts.build_tableau_hyper.import_module", fake_import)

    with pytest.raises(RuntimeError, match="pip install tableauhyperapi"):
        build_hyper_from_csv_exports(root, root / "experiment_analytics.hyper")
