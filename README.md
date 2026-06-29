# umdbro

### u md bro? 🧐

You paste a 4 MB PDF into a Claude Code session and watch your context window evaporate. The model spends thousands of tokens chewing on font tables, XML scaffolding, and base64 image blobs — none of which it needs to answer your question.

**umdbro** fixes that. It strips documents down to clean, structured Markdown built for LLM ingestion. Same content, a fraction of the tokens.

```
$ umdbro big-report.pdf
✓ big-report.pdf → big-report.md (18,204 bytes)
```

That `.pdf` was 3.1 MB. The `.md` is 18 KB. *u md, bro.*

---

## Token reduction in practice

| Format | Typical savings |
|--------|----------------|
| PDF (image-heavy) | ~99–100% |
| PDF (text-heavy) | ~95–98% |
| DOCX | ~85–95% |
| XLSX | ~80–90% |
| PPTX | ~98–99% |

---

## Install

```bash
git clone git@github.com:tallboy/umdbro.git ~/code/umdbro
cd ~/code/umdbro
pip install -e .
umdbro --setup      # optional: pick a default output directory
```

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

## The Claude Code skill (the real point)

This repo ships a Claude Code skill at [`.claude/skills/umdbro/SKILL.md`](.claude/skills/umdbro/SKILL.md). Install it globally and Claude converts documents *for you, automatically*, before reading them into context:

```bash
mkdir -p ~/.claude/skills/umdbro
cp .claude/skills/umdbro/SKILL.md ~/.claude/skills/umdbro/SKILL.md
```

Now the flow is:

1. You drop a file path into a session — "summarize `~/Downloads/contract.pdf`"
2. Claude runs `umdbro ~/Downloads/contract.pdf` → writes `contract.md`
3. Claude reads the clean Markdown instead of the binary
4. You get your answer for a tenth of the tokens

---

## How it works

- **PDF** (PyMuPDF): no semantic headings exist in raw PDF, so it takes the *median* span font size as the body baseline and promotes larger text to H1/H2/H3 by ratio.
- **DOCX** (python-docx): iterates `doc.element.body` directly so paragraphs and tables keep their original interleaving; headings come from Word styles.
- **XLSX** (openpyxl): every sheet becomes a Markdown table.
- **PPTX** (python-pptx): slide titles as headings, body text as bullets (indented by outline level).
- **HTML** (html2text): full structure, images dropped.
- **TXT / CSV / MD**: passthrough (CSV rendered as a table).

Converter dependencies are **lazily imported** — each format only loads its libraries when you actually use it.

---

## Known limitations

- **Scanned PDFs** (image-only, no text layer) produce empty output — OCR isn't supported yet. umdbro warns you when output is 0 bytes.
- PDF heading detection is heuristic; unusual layouts may misclassify a line.
- Legacy `.xls` routes through openpyxl and may not handle every binary variant.
- No OCR, no image captioning, no table extraction from scanned docs.

---

## License

MIT
