"""Plain-text passthrough for .txt / .csv / .md.

.txt and .md pass through verbatim. .csv is rendered as a Markdown table so it
reads cleanly in an LLM context.
"""

from __future__ import annotations

import csv
import io
from pathlib import Path


def _csv_to_table(raw: str) -> str:
    reader = csv.reader(io.StringIO(raw))
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        return ""

    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]

    def fmt(row):
        return "| " + " | ".join(c.strip().replace("|", "\\|") for c in row) + " |"

    header = fmt(rows[0])
    sep = "| " + " | ".join(["---"] * width) + " |"
    body = [fmt(r) for r in rows[1:]]
    return "\n".join([header, sep, *body])


def convert(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")

    if path.suffix.lower() == ".csv":
        table = _csv_to_table(raw)
        return table + "\n" if table else ""

    # .txt / .md → verbatim
    return raw if raw.endswith("\n") else raw + "\n"
