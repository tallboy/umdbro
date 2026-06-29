"""umdbro CLI — u md bro?

    umdbro document.pdf                   # → document.md alongside source
    umdbro report.docx -o ~/notes/out.md  # explicit output path
    umdbro data.xlsx --stdout             # pipe to stdout
    umdbro --setup                        # configure default output dir
"""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console

from . import __version__
from .config import get_default_output_dir, load_config, save_config
from .converters import SUPPORTED_EXTENSIONS, UnsupportedFormatError, convert as run_convert

console = Console()
err = Console(stderr=True)


def _resolve_output(src: Path, output: str | None) -> Path:
    """Decide where the .md goes: -o flag > configured dir > alongside source."""
    if output:
        return Path(output).expanduser()
    default_dir = get_default_output_dir()
    if default_dir:
        return default_dir / (src.stem + ".md")
    return src.with_suffix(".md")


def _run_setup() -> None:
    cfg = load_config()
    current = cfg.get("default_output_dir") or "(alongside source file)"
    console.print(f"[bold]umdbro setup[/bold] — current default output dir: [cyan]{current}[/cyan]")
    answer = click.prompt(
        "Default output directory (blank = write alongside source)",
        default="",
        show_default=False,
    ).strip()
    cfg["default_output_dir"] = answer or None
    save_config(cfg)
    where = answer or "alongside source file"
    console.print(f"[green]✓[/green] Saved. Output will go to: [cyan]{where}[/cyan]")


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("source", required=False, type=click.Path(path_type=Path))
@click.option("-o", "--output", default=None, help="Explicit output path (.md).")
@click.option("--stdout", "to_stdout", is_flag=True, help="Write Markdown to stdout instead of a file.")
@click.option("--setup", "setup", is_flag=True, help="Configure the default output directory.")
@click.version_option(__version__, "-V", "--version", prog_name="umdbro")
def main(source: Path | None, output: str | None, to_stdout: bool, setup: bool) -> None:
    """u md bro? — strip a document down to clean Markdown for LLM ingestion.

    Supported: """ + ", ".join(SUPPORTED_EXTENSIONS)
    if setup:
        _run_setup()
        return

    if source is None:
        err.print("[red]error:[/red] no SOURCE file given. Try [cyan]umdbro --help[/cyan].")
        sys.exit(2)

    src = source.expanduser()
    if not src.exists():
        err.print(f"[red]error:[/red] file not found: {src}")
        sys.exit(1)

    try:
        md = run_convert(src)
    except UnsupportedFormatError as e:
        err.print(f"[red]error:[/red] {e}")
        sys.exit(1)
    except Exception as e:  # converter blew up on a malformed file
        err.print(f"[red]error:[/red] failed to convert {src.name}: {e}")
        sys.exit(1)

    if to_stdout:
        sys.stdout.write(md)
        return

    dest = _resolve_output(src, output)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(md, encoding="utf-8")

    nbytes = len(md.encode("utf-8"))
    if nbytes == 0:
        err.print(
            f"[yellow]⚠[/yellow]  {dest} is 0 bytes — likely a scanned PDF with no text layer "
            f"(OCR not supported). Paste the relevant text manually."
        )
    else:
        console.print(f"[green]✓[/green] {src.name} → [cyan]{dest}[/cyan] ({nbytes:,} bytes)")


if __name__ == "__main__":
    main()
