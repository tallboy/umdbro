# umdbro

### u md bro? 😎

It's *"u mad bro?"* — except your context window is the one that's mad, and the fix is Markdown.

You paste a 4 MB PDF into an LLM session and watch your context window evaporate. The model burns thousands of tokens chewing on font tables, XML scaffolding, and base64 image blobs — none of which it needs to answer your question.

**umdbro** strips documents down to clean, structured Markdown built for LLM ingestion. Same content. A fraction of the tokens. *u mad? u md.*

```
$ umdbro 05.31-investor-deck.pdf
✓ 05.31-investor-deck.pdf → 05.31-investor-deck.md (8,076 bytes)
```

That PDF was **3.7 MB**. The Markdown is **8 KB**. Your context window says thanks.

---

## Real compression (measured, not vibes)

Run against a grab bag of actual documents — pitch decks, a rental application, a design spec, a letter of intent:

| Document            | Type | Original | Markdown | Reduction |
|---------------------|------|---------:|---------:|----------:|
| Slide deck          | PPTX |   9.5 MB |   3.4 KB | **99.97%** |
| Investor deck       | PDF  |   3.7 MB |   7.9 KB | **99.8%**  |
| Rental application  | PDF  |   1.3 MB |   3.0 KB | **99.8%**  |
| Letter of intent    | PDF  |   311 KB |    39 KB | **88%**    |
| Design system spec  | DOCX |    44 KB |    12 KB | **73%**    |

That 8 KB of Markdown is **~2,000 tokens**. The original 3.7 MB PDF? You don't want to know. *u md, bro.*

### Rough rule of thumb

| Format | Typical savings |
|--------|----------------|
| PPTX | ~98–100% |
| PDF (image-heavy) | ~99–100% |
| PDF (text-heavy) | ~88–98% |
| DOCX | ~73–95% |
| XLSX | ~80–90% |

> Image-heavy decks compress hardest — all those megabytes are pixels, and the words survive. A **scanned** PDF (an image *of* text, no text layer) is the one exception: nothing to extract without OCR, so umdbro warns you instead of pretending.

---

## Setup

```bash
git clone git@github.com:tallboy/umdbro.git ~/code/umdbro
cd ~/code/umdbro
pip install -e .       # registers the `umdbro` command
umdbro --setup         # optional: pick a default output directory
```

`umdbro --setup` is an interactive one-liner — point it at a default output folder (or leave it blank to drop the `.md` right next to each source file). Settings live in `~/.umdbro/config.json`; `-o` overrides per run.

---

## Use

```bash
umdbro document.pdf                    # → document.md alongside the source
umdbro report.docx -o ~/notes/out.md   # explicit output path
umdbro data.xlsx --stdout              # pipe Markdown to stdout
umdbro --setup                         # configure the default output dir
umdbro --version
```

### Supported formats

`.pdf` · `.docx` · `.xlsx` / `.xls` · `.pptx` · `.html` / `.htm` · `.txt` · `.csv` · `.md`

---

## The Claude Code skill (the real flex)

This repo ships a Claude Code skill at [`.claude/skills/umdbro/SKILL.md`](.claude/skills/umdbro/SKILL.md). Install it globally and your assistant converts documents *for you, automatically*, before reading them into context:

```bash
mkdir -p ~/.claude/skills/umdbro
cp .claude/skills/umdbro/SKILL.md ~/.claude/skills/umdbro/SKILL.md
```

Now the flow is:

1. You drop a file path into a session — "summarize `~/Downloads/contract.pdf`"
2. The assistant runs `umdbro ~/Downloads/contract.pdf` → writes `contract.md`
3. It reads the clean Markdown instead of the binary
4. You get your answer for a tenth of the tokens, and nobody's mad

---

## How it works

- **PDF** (PyMuPDF): raw PDF has no semantic headings, so umdbro takes the *median* span font size as the body baseline and promotes larger text to H1/H2/H3 by ratio.
- **DOCX** (python-docx): iterates `doc.element.body` directly so paragraphs and tables keep their original interleaving; headings come from Word styles.
- **XLSX** (openpyxl): every sheet becomes a Markdown table.
- **PPTX** (python-pptx): slide titles as headings, body text as bullets (indented by outline level).
- **HTML** (html2text): full structure, images dropped.
- **TXT / CSV / MD**: passthrough (CSV rendered as a table).

Converter dependencies are **lazily imported** — each format only loads its libraries when you actually use it.

---

## Known limitations

- **Scanned PDFs** (image-only, no text layer) produce empty output — OCR isn't supported yet. umdbro warns you when output is 0 bytes instead of writing a useless file.
- PDF heading detection is heuristic; unusual layouts may misclassify a line.
- Legacy `.xls` routes through openpyxl and may not handle every binary variant.
- No OCR, no image captioning, no table extraction from scanned docs.

---

## License

MIT — free for everyone. No one should be mad about token bills.
