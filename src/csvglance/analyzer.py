"""CSV analysis: shape and head/tail rows — stdlib csv only."""

from __future__ import annotations

import csv
from collections import deque
from dataclasses import dataclass


@dataclass
class CsvSummary:
    path: str
    header: list[str]
    row_count: int
    head_rows: list[list[str]]
    tail_rows: list[list[str]]
    delimiter: str


def _detect_dialect(sample_text: str) -> csv.Dialect:
    try:
        return csv.Sniffer().sniff(sample_text, delimiters=",;\t|")
    except csv.Error:
        return csv.excel


def analyze_csv(
    path: str,
    *,
    head_n: int = 5,
    tail_n: int = 5,
) -> CsvSummary:
    """Stream a CSV file once, computing shape and head/tail rows."""
    with open(path, "r", newline="", encoding="utf-8", errors="replace") as f:
        sniff_buf = f.read(8192)
        f.seek(0)
        dialect = _detect_dialect(sniff_buf)

        reader = csv.reader(f, dialect)
        try:
            header = next(reader)
        except StopIteration:
            return CsvSummary(
                path=path,
                header=[],
                row_count=0,
                head_rows=[],
                tail_rows=[],
                delimiter=dialect.delimiter,
            )

        col_count = len(header)
        head_rows: list[list[str]] = []
        tail_buffer: deque[list[str]] = deque(maxlen=tail_n)

        row_count = 0
        for row in reader:
            row_count += 1

            if len(row) < col_count:
                row = row + [""] * (col_count - len(row))
            elif len(row) > col_count:
                row = row[:col_count]

            if len(head_rows) < head_n:
                head_rows.append(row)
            tail_buffer.append(row)

        tail_rows = list(tail_buffer)
        if row_count <= head_n:
            tail_rows = []
        elif row_count <= head_n + tail_n:
            overlap = head_n + tail_n - row_count
            tail_rows = tail_rows[overlap:] if overlap > 0 else tail_rows

        return CsvSummary(
            path=path,
            header=header,
            row_count=row_count,
            head_rows=head_rows,
            tail_rows=tail_rows,
            delimiter=dialect.delimiter,
        )
