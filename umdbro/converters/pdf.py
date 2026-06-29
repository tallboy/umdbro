"""PDF → Markdown via PyMuPDF.

PDFs carry no semantic heading structure unless explicitly tagged, so we infer
heading levels from relative font size: collect every span's size, take the
median as the body baseline, then promote larger text to H1/H2/H3 by ratio.
"""

from __future__ import annotations

import statistics
from pathlib import Path


# Ratio of a line's font size to the body median that promotes it to a heading.
_H1_RATIO = 1.8
_H2_RATIO = 1.4
_H3_RATIO = 1.2


def _heading_prefix(size: float, baseline: float) -> str:
    if baseline <= 0:
        return ""
    ratio = size / baseline
    if ratio >= _H1_RATIO:
        return "# "
    if ratio >= _H2_RATIO:
        return "## "
    if ratio >= _H3_RATIO:
        return "### "
    return ""


def convert(path: Path) -> str:
    import fitz  # PyMuPDF — lazy import

    doc = fitz.open(path)

    # First pass: gather all span sizes to compute the body baseline.
    sizes: list[float] = []
    for page in doc:
        data = page.get_text("dict")
        for block in data.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    if span.get("text", "").strip():
                        sizes.append(round(span["size"], 1))

    baseline = statistics.median(sizes) if sizes else 0.0

    # Second pass: emit Markdown, line by line, inferring headings.
    out: list[str] = []
    for page in doc:
        data = page.get_text("dict")
        for block in data.get("blocks", []):
            for line in block.get("lines", []):
                spans = line.get("spans", [])
                text = "".join(s.get("text", "") for s in spans).strip()
                if not text:
                    continue
                # Use the largest span on the line to classify the whole line.
                max_size = max((s.get("size", 0) for s in spans), default=baseline)
                prefix = _heading_prefix(max_size, baseline)
                out.append(prefix + text if prefix else text)
            out.append("")  # blank line between blocks → paragraph break
        out.append("")  # page break

    doc.close()

    # Collapse runs of blank lines down to a single separator.
    md = "\n".join(out)
    while "\n\n\n" in md:
        md = md.replace("\n\n\n", "\n\n")
    return md.strip() + "\n" if md.strip() else ""
