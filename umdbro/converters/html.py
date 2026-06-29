"""HTML → Markdown via html2text. Preserves structure, drops images."""

from __future__ import annotations

from pathlib import Path


def convert(path: Path) -> str:
    import html2text  # lazy import

    raw = path.read_text(encoding="utf-8", errors="replace")

    h = html2text.HTML2Text()
    h.ignore_images = True   # images add no token value for LLM ingestion
    h.ignore_emphasis = False
    h.body_width = 0         # don't hard-wrap lines
    h.unicode_snob = True

    md = h.handle(raw).strip()
    return md + "\n" if md else ""
