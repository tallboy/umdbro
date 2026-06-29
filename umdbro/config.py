"""Config persistence for umdbro — stored at ~/.umdbro/config.json."""

from __future__ import annotations

import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".umdbro"
CONFIG_PATH = CONFIG_DIR / "config.json"

DEFAULTS = {
    # None → write output alongside the source file.
    "default_output_dir": None,
}


def load_config() -> dict:
    """Load config, falling back to defaults for any missing keys."""
    cfg = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        try:
            cfg.update(json.loads(CONFIG_PATH.read_text()))
        except (json.JSONDecodeError, OSError):
            # Corrupt or unreadable config → use defaults rather than crash.
            pass
    return cfg


def save_config(cfg: dict) -> None:
    """Persist config to ~/.umdbro/config.json, creating the dir if needed."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2) + "\n")


def get_default_output_dir() -> Path | None:
    """Return the configured default output dir, or None if unset."""
    raw = load_config().get("default_output_dir")
    return Path(raw).expanduser() if raw else None
