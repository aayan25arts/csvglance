import csv
from pathlib import Path

from csvglance.analyzer import analyze_csv


def write_csv(path: Path, rows: list[list[str]], delimiter: str = ",") -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=delimiter)
        writer.writerows(rows)


def test_basic_shape(tmp_path: Path):
    p = tmp_path / "data.csv"
    write_csv(
        p,
        [
            ["id", "name", "score"],
            ["1", "Alice", "9.5"],
            ["2", "Bob", "8"],
        ],
    )
    summary = analyze_csv(str(p))
    assert summary.row_count == 2
    assert summary.header == ["id", "name", "score"]


def test_head_and_tail(tmp_path: Path):
    p = tmp_path / "data.csv"
    rows = [["n"]] + [[str(i)] for i in range(20)]
    write_csv(p, rows)
    summary = analyze_csv(str(p), head_n=3, tail_n=3)
    assert [r[0] for r in summary.head_rows] == ["0", "1", "2"]
    assert [r[0] for r in summary.tail_rows] == ["17", "18", "19"]


def test_head_tail_overlap_on_small_file(tmp_path: Path):
    p = tmp_path / "data.csv"
    rows = [["n"]] + [[str(i)] for i in range(4)]
    write_csv(p, rows)
    summary = analyze_csv(str(p), head_n=3, tail_n=3)
    assert [r[0] for r in summary.head_rows] == ["0", "1", "2"]
    assert [r[0] for r in summary.tail_rows] == ["3"]


def test_all_rows_fit_in_head_no_tail(tmp_path: Path):
    p = tmp_path / "data.csv"
    rows = [["n"]] + [[str(i)] for i in range(3)]
    write_csv(p, rows)
    summary = analyze_csv(str(p), head_n=5, tail_n=5)
    assert [r[0] for r in summary.head_rows] == ["0", "1", "2"]
    assert summary.tail_rows == []


def test_empty_file(tmp_path: Path):
    p = tmp_path / "empty.csv"
    p.write_text("", encoding="utf-8")
    summary = analyze_csv(str(p))
    assert summary.row_count == 0
    assert summary.header == []


def test_semicolon_delimiter_detected(tmp_path: Path):
    p = tmp_path / "data.csv"
    write_csv(p, [["a", "b"], ["1", "2"], ["3", "4"]], delimiter=";")
    summary = analyze_csv(str(p))
    assert summary.delimiter == ";"
    assert summary.row_count == 2


def test_ragged_rows_padded(tmp_path: Path):
    p = tmp_path / "data.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        f.write("a,b,c\n1,2\n3,4,5,6\n")
    summary = analyze_csv(str(p))
    assert summary.row_count == 2
    assert summary.head_rows[0] == ["1", "2", ""]
    assert summary.head_rows[1] == ["3", "4", "5"]
