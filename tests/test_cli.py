import csv
from pathlib import Path

from click.testing import CliRunner

from csvglance.cli import main


def write_csv(path: Path, rows: list[list[str]]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def test_cli_runs_on_valid_file(tmp_path: Path):
    p = tmp_path / "data.csv"
    write_csv(p, [["id", "name"], ["1", "Alice"], ["2", "Bob"]])
    runner = CliRunner()
    result = runner.invoke(main, [str(p)])
    assert result.exit_code == 0
    assert "2 rows x 2 cols" in result.output
    assert "id" in result.output


def test_cli_missing_file_errors():
    runner = CliRunner()
    result = runner.invoke(main, ["does-not-exist.csv"])
    assert result.exit_code != 0


def test_cli_head_tail_options(tmp_path: Path):
    p = tmp_path / "data.csv"
    rows = [["n"]] + [[str(i)] for i in range(20)]
    write_csv(p, rows)
    runner = CliRunner()
    result = runner.invoke(main, [str(p), "--head", "2", "--tail", "2"])
    assert result.exit_code == 0
    assert "Head" not in result.output
    assert "Tail" not in result.output
    assert "0" in result.output
    assert "19" in result.output
