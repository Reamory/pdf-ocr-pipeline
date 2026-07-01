# PDF OCR Pipeline

> A batteries-included installer for [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)
> **PP-OCRv6_tiny** on **CPU-only laptops** — no NVIDIA GPU, no cloud, 10 minutes from
> `git clone` to "OCR a PDF".

This repo is the install script, three shell wrappers, the three-tier routing rule, and
every workaround we ran into while getting PaddleOCR to behave on a non-GPU Windows /
Linux box. It is **not** a faster or better OCR engine — it is the missing glue around
PaddleOCR for laptop users.

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.14-blue)]()
[![PaddleOCR](https://img.shields.io/badge/PaddleOCR-PP--OCRv6__tiny-FFB300)]()

**English** | [简体中文](README_zh.md) | [日本語](README_ja.md) | [한국어](README_ko.md)

---

## Real example: 3 pages of an English research paper

**Input**: `Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System` —
23-page arXiv paper, dense academic layout with embedded figures, formulas, citations.

**Command**:

```bash
python scripts/ocr_pdf.py path/to/paper.pdf --pages 1-3 --output out.md
```

**Result after 9.7 s** (one-time model load + 3 pages):

```
[*] Model loaded: 1.0s
[*] OCR running...
    [1/3] p001  115 lines  conf=0.964  3.6s
    [2/3] p002  106 lines  conf=0.966  3.1s
    [3/3] p003   94 lines  conf=0.979  3.0s
[OK] OCR done: 9.7s (3.22s/page, 18.6 pages/min)
```

**Quality measured against the PDF's embedded text layer** (PyMuPDF ground truth
on the text-heavy pages 1 and 3):

| Page | Lines | Avg conf. | Word recall | Word precision | F1 |
|------|-------|-----------|-------------|----------------|------|
| 1    | 115   | 0.964     | 98.3%       | 62.0%          | 76.0% |
| 2    | 106   | 0.966     | mostly figure + math (N/A) | — | — |
| 3    | 94    | 0.979     | 96.5%       | 98.8%          | 97.7% |

> Honest note: page 1 precision drops to 62% because PP-OCRv6_tiny also picks up
> axis labels, tick numbers and figure annotations that PyMuPDF returns as empty
> strings. The 96–98% **word recall** on text-heavy pages is the metric to trust.

The Markdown output (abridged, page 1):

```markdown
# Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System

Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System
Deployment on Open-Ended Task Streams
Zewen Liu¹, Zhan Shi², Yisi Sang², Bing He², Minhua Lin³, Tianxin Wei⁴
Dakuo Wang⁵, Benoit Dumoulin², Wei Jin¹, Hanqing Lu²

Abstract
Auto-harness systems such as A-Evolve, GEPA, and Meta-Harness improve LLM agents
by optimizing prompts, skills, tools, memo-ries, and supporting infrastructure from exe-
cution feedback, but they are typically eval-uated on fixed offline benchmarks. Real de-
ployments instead present open-ended task streams…
```

---

## Quick start (10 minutes, real numbers)

```bash
# 1) Clone
git clone https://github.com/Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline

# 2) Install (~3–8 min, one-off)
bash install.sh          # Linux / macOS
# .\install.ps1         # Windows PowerShell

# 3) Activate
source scripts/env.sh    # Linux / macOS
# .\scripts\env.ps1      # Windows PowerShell

# 4) Verify (should print "All checks passed")
python scripts/test_environment.py

# 5) Run
python scripts/ocr_pdf.py path/to/scanned.pdf --output out.md
```

What `install.*` does:

1. Pick Python 3.12.7 (CPython 3.14 has PaddlePaddle compatibility gaps)
2. Create a venv at `.venv-ocr`
3. Install **pinned** PaddlePaddle 3.2.2 (NOT 3.3.x — oneDNN crash) + PaddleOCR 3.7.x
4. Pre-download PP-OCRv6_tiny + layout model (≈ 600 MB)
5. Mirror HuggingFace → local cache so re-installs are offline-friendly
6. Drop `env.[ps1|sh]` next to your scripts for activation

> Offline / behind a corporate proxy? See [references/PITFALLS.md](references/PITFALLS.md)
> for the cert-bundle env var trick — `SSL_CERT_FILE` and `CURL_CA_BUNDLE` pointing
> at Git for Windows' `mingw64/etc/ssl/certs/ca-bundle.crt` saved this author's life.

---

## Three-tier routing (always apply)

| Tables in document | Method | Tool |
|---|---|---|
| ≤ 40 | Render high-DPI PNG → read visually → transcribe | `scripts/render_page.py` |
| > 40 | `paddleocr pp-structurev3` with format preservation, sample 5–10% | `scripts/ocr_pdf.py` |
| Handwriting / classical Chinese | Hand off to a vision LLM (Claude vision) | external |

A PDF with an embedded text layer (most modern PDFs) needs no OCR at all —
extract with `pdftotext` or PyMuPDF.

---

## Who is this for

- You have a **scanned PDF** (contracts, reports, books, exam papers) and need Markdown
- You build a **RAG / knowledge base / document processing** pipeline that needs OCR
- You are on a **laptop without an NVIDIA GPU** but want local OCR
- You have wrestled with PaddlePaddle wheels, HuggingFace mirrors, or
  `pp_structurev3` quirks and would like a packaged version

If you have a beefy GPU desktop — just call PaddleOCR directly.

---

## After install: what to actually do

| I want to …                            | Run …                                                         |
|---|---|
| OCR a single image                     | `python scripts/ocr_image.py image.jpg`                       |
| OCR a whole PDF → Markdown             | `python scripts/ocr_pdf.py doc.pdf --output out.md`            |
| OCR specific pages only                | `python scripts/ocr_pdf.py doc.pdf --pages 1-3 -o out.md`     |
| Render a page to PNG (for manual table transcription) | `python scripts/render_page.py doc.pdf --page 71 --out p71.png` |
| Clean up OCR'd Markdown                | `python scripts/clean_ocr_md.py out.md -o out.clean.md`        |
| Run a chapter-level summary            | `python scripts/summarize_by_chapter.py out.md`               |
| Diagnose environment issues            | `python scripts/test_environment.py`                          |

---

## Project layout

```
pdf-ocr-pipeline/
├── README.md             # English (this file)
├── README_zh.md          # 简体中文
├── README_ja.md          # 日本語
├── SKILL.md              # Claude Code skill metadata
├── LICENSE               # Apache 2.0
├── CONTRIBUTING.md
├── CHANGELOG.md
├── install.ps1           # Windows installer
├── install.sh            # Linux / macOS installer
├── scripts/
│   ├── ocr_pdf.py
│   ├── ocr_image.py
│   ├── render_page.py
│   ├── clean_ocr_md.py
│   ├── summarize_by_chapter.py
│   ├── test_environment.py
│   ├── env.ps1
│   └── env.sh
└── references/
    ├── PITFALLS.md       # every gotcha and the fix
    ├── VERSIONS.md       # pinned versions, do not upgrade casually
    └── ROUTING.md        # detailed decision tree
```

---

## Benchmarks

| Document                                          | Pages | Time | Throughput | Notes |
|---|---|---|---|---|
| English research paper (arXiv), mixed figures      | 3     | 9.7 s | 3.22 s/page | i5-13500H, no dGPU, Win11, Python 3.12.7 — **this run** |
| Chinese single-column PDF                          | 132   | ~120 s | 0.91 s/page | i5-13500H, no dGPU — reported in CHANGELOG, not retested on this machine |
| Chinese PDF with ~12 mixed tables                  | 38    | ~55 s  | 1.45 s/page | per CHANGELOG |

> Numbers will differ on your hardware. PP-OCRv6_tiny is a CPU-only model
> intended for laptops; expect 2–4 s/page on i5 / R5 grade, 1 s/page on
> M-series Macs, sub-second on desktops.

---

## Why no cloud fallback

By design. The pipeline targets users with confidentiality constraints
or unstable internet. There is **no** Mistral / Baidu OCR / Google Document AI
fallback in this repo — not even behind a flag. If your threat model allows
cloud OCR, you almost certainly want a different repo.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). TL;DR: read
[references/PITFALLS.md](references/PITFALLS.md) first — most "bugs" are
already documented.

## License

Apache 2.0 — see [LICENSE](LICENSE). Built on PaddleOCR / PaddlePaddle
(both Apache 2.0).

## Maintainer

[@Reamory](https://github.com/Reamory) — not affiliated with PaddlePaddle
or Baidu.
