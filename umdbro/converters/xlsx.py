"""XLSX → Markdown via openpyxl. Each sheet becomes a Markdown table."""

from __future__ import annotations

from pathlib import Path


def _cell(value) -> str:
    if value is None:
        return ""
    return str(value).strip().replace("\n", " ").replace("|", "\\|")


def _rows_to_table(rows: list[list]) -> str:
    # Drop fully-empty trailing rows/cols for a tighter table.
    cleaned = [[_cell(v) for v in row] for row in rows]
    cleaned = [r for r in cleaned if any(c for c in r)]
    if not cleaned:
        return ""

    width = max(len(r) for r in cleaned)
    cleaned = [r + [""] * (width - len(r)) for r in cleaned]

    header = "| " + " | ".join(cleaned[0]) + " |"
    sep = "| " + " | ".join(["---"] * width) + " |"
    body = ["| " + " | ".join(r) + " |" for r in cleaned[1:]]
    return "\n".join([header, sep, *body])


def convert(path: Path) -> str:
    from openpyxl import load_workbook  # lazy import

    wb = load_workbook(filename=str(path), read_only=True, data_only=True)

    out: list[str] = []
    for ws in wb.worksheets:
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
        table = _rows_to_table(rows)
        if not table:
            continue
        out.append(f"## {ws.title}")
        out.append("")
        out.append(table)
        out.append("")

    wb.close()
    md = "\n".join(out).strip()
    return md + "\n" if md else ""
