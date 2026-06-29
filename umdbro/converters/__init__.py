"""Converter registry with lazy imports.

Each format maps to a ``(module, function)`` pair. The module is only imported
when that format is actually requested, so a missing optional dependency never
breaks an unrelated conversion.
"""

from __future__ import annotations

import importlib
from pathlib import Path
from typing import Callable

# extension → (module path, callable name)
_REGISTRY: dict[str, tuple[str, str]] = {
    ".pdf": ("umdbro.converters.pdf", "convert"),
    ".docx": ("umdbro.converters.docx", "convert"),
    ".xlsx": ("umdbro.converters.xlsx", "convert"),
    ".xls": ("umdbro.converters.xlsx", "convert"),
    ".pptx": ("umdbro.converters.pptx", "convert"),
    ".html": ("umdbro.converters.html", "convert"),
    ".htm": ("umdbro.converters.html", "convert"),
    ".txt": ("umdbro.converters.text", "convert"),
    ".csv": ("umdbro.converters.text", "convert"),
    ".md": ("umdbro.converters.text", "convert"),
}

SUPPORTED_EXTENSIONS = sorted(_REGISTRY.keys())


class UnsupportedFormatError(ValueError):
    """Raised when no converter is registered for a file's extension."""


def get_converter(path: Path) -> Callable[[Path], str]:
    """Return the convert callable for ``path`` based on its extension.

    Lazy-imports the converter module so format-specific dependencies only
    load when needed.
    """
    ext = path.suffix.lower()
    entry = _REGISTRY.get(ext)
    if entry is None:
        raise UnsupportedFormatError(
            f"No converter for '{ext}'. Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
        )
    module_name, func_name = entry
    module = importlib.import_module(module_name)
    return getattr(module, func_name)


def convert(path: Path) -> str:
    """Convert ``path`` to Markdown using the registered converter."""
    return get_converter(path)(path)
