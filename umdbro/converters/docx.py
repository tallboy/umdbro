"""DOCX → Markdown via python-docx.

Iterates ``doc.element.body`` directly rather than ``doc.paragraphs`` +
``doc.tables`` so paragraph/table interleaving order is preserved — the
high-level collections lose the original sequence.
"""

from __future__ import annotations

from pathlib import Path


def _style_prefix(style_name: str) -> str:
    """Map a Word paragraph style to a Markdown heading prefix."""
    name = (style_name or "").lower()
    if name.startswith("heading 1") or name == "title":
        return "# "
    if name.startswith("heading 2"):
        return "## "
    if name.startswith("heading 3"):
        return "### "
    if name.startswith("heading 4"):
        return "#### "
    if name.startswith("heading 5"):
        return "##### "
    if name.startswith("heading 6"):
        return "###### "
    return ""


def _para_to_md(para) -> str:
    text = para.text.strip()
    if not text:
        return ""
    prefix = _style_prefix(para.style.name if para.style else "")
    if prefix:
        return prefix + text
    name = (para.style.name if para.style else "").lower()
    if "list" in name:
        return f"- {text}"
    return text


def _table_to_md(table) -> str:
    rows = []
    for row in table.rows:
        cells = [c.text.strip().replace("\n", " ") for c in row.cells]
        rows.append("| " + " | ".join(cells) + " |")
    if not rows:
        return ""
    # Insert a header separator after the first row.
    ncols = len(table.rows[0].cells)
    sep = "| " + " | ".join(["---"] * ncols) + " |"
    return "\n".join([rows[0], sep, *rows[1:]])


def convert(path: Path) -> str:
    from docx import Document  # lazy import
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    doc = Document(str(path))
    body = doc.element.body

    out: list[str] = []
    for child in body.iterchildren():
        if child.tag.endswith("}p"):
            md = _para_to_md(Paragraph(child, doc))
            if md:
                out.append(md)
                out.append("")
        elif child.tag.endswith("}tbl"):
            md = _table_to_md(Table(child, doc))
            if md:
                out.append(md)
                out.append("")

    md = "\n".join(out).strip()
    return md + "\n" if md else ""
