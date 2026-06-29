"""PPTX → Markdown via python-pptx. Slide titles as H2, body text as bullets."""

from __future__ import annotations

from pathlib import Path


def convert(path: Path) -> str:
    from pptx import Presentation  # lazy import

    prs = Presentation(str(path))

    out: list[str] = []
    for idx, slide in enumerate(prs.slides, start=1):
        title = None
        if slide.shapes.title is not None:
            title = (slide.shapes.title.text or "").strip()

        out.append(f"## {title}" if title else f"## Slide {idx}")
        out.append("")

        for shape in slide.shapes:
            if shape == slide.shapes.title:
                continue
            if not shape.has_text_frame:
                continue
            for para in shape.text_frame.paragraphs:
                text = "".join(run.text for run in para.runs).strip()
                if not text:
                    continue
                indent = "  " * max(0, getattr(para, "level", 0) or 0)
                out.append(f"{indent}- {text}")
        out.append("")

    md = "\n".join(out).strip()
    return md + "\n" if md else ""
