---
name: umdbro
description: Convert a document (PDF, DOCX, XLSX, PPTX, HTML, CSV) to clean Markdown BEFORE reading it into context, to cut token usage. Trigger whenever the user gives a path to a binary/office document or asks you to read, summarize, or extract from one. Do not trigger for files already in a text format (.md, .txt, code).
---

# umdbro — read documents as Markdown, not binary

`umdbro` strips XML scaffolding, binary blobs, and formatting noise out of office/PDF documents and emits clean Markdown. Reading the `.md` instead of the original costs a fraction of the tokens (often 90–99% fewer).

## When to invoke

The user references a path to one of these and wants you to work with its contents:

`.pdf` · `.docx` · `.xlsx` · `.xls` · `.pptx` · `.html` · `.htm` · `.csv`

Examples: "summarize ~/Downloads/contract.pdf", "what's in this deck <path>.pptx", "pull the figures from report.xlsx".

Do **not** invoke for plain-text files you can already read cheaply (`.md`, `.txt`, source code).

## What to do

1. Run the converter, writing the Markdown alongside the source:

   ```bash
   umdbro "<path>"
   ```

   This creates `<path-with-.md-extension>` next to the original and prints the output path + byte count.

2. **Read the generated `.md` file** into context — not the original binary.

3. Proceed with the user's actual request using the clean Markdown.

### Piping instead of writing a file

If you only need the content transiently and don't want a file left behind:

```bash
umdbro "<path>" --stdout
```

## Fallback

- **0-byte output** → the source is a scanned/image-only PDF with no text layer (OCR is not supported). Tell the user and ask them to paste the relevant text.
- **Unsupported extension** → `umdbro` exits non-zero with a clear message; read the file directly or ask the user how to proceed.
- **`umdbro: command not found`** → it isn't installed. Install with `pip install -e ~/code/umdbro` (or `pip install umdbro`), then retry.
