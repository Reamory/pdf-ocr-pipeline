# PDF OCR Pipeline

> 本项目是 **PaddleOCR 的笔记本友好启动器**，不是 PaddleOCR 的替代品。
> 如果你想在没有 NVIDIA GPU 的笔记本（i5 / R5 级）上跑 PaddleOCR PP-OCRv6_tiny，
> 10 分钟装好，用本项目。

Local PDF and image OCR pipeline based on
[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) **PP-OCRv6_tiny**.
CPU only. No cloud. No GPU required.

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.14-blue)]()

---

## Why this exists

PaddleOCR on a laptop without NVIDIA GPU is **doable but painful**:

- oneDNN bug crashes on cold run
- HuggingFace access blocked in mainland China
- `cp314` wheels for PaddlePaddle don't exist on PyPI
- `pp_structurev3` table recognition has its own traps
- an i5 laptop takes 1 s/page — that is fine, but the install is not

`pdf-ocr-pipeline` packages the install script, the shell wrappers, the
three-tier routing rule and every workaround we hit, so a fresh box reaches
"OCR a PDF" in under 10 minutes.

CPU only, tested on i5-13500H (no dGPU). 132-page Chinese PDF: ~2 min total,
**0.91 s/page**.

## Who is this for

- You have a **scanned PDF** (contracts, reports, books, exam papers) and need Markdown
- You build a **RAG / knowledge base / document processing** pipeline that needs OCR
- You are on a **laptop without NVIDIA GPU** but want local OCR
- You are tired of fighting PaddlePaddle wheels / HuggingFace mirrors / `pp_structurev3`

If you have a beefy GPU desktop — just use PaddleOCR directly.

## Three-tier routing (always apply)

Number of tables in the document ⇒ pick this:

| Tables | Method | Tool |
|---|---|---|
| ≤ 40 | Render high-DPI PNG, **read visually, transcribe** | `scripts/render_page.py` |
| > 40 | `paddleocr pp_structurev3`, **preserve format**, sample 5–10% | `scripts/ocr_pdf.py` |
| Handwriting / 古籍 | **Use a vision LLM** (Claude vision or MiniMax-M3) | external |

Plain text PDFs (have an embedded text layer) use any extraction tool; OCR is not needed.

## Install

### Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/Reamory/pdf-ocr-pipeline/main/install.ps1 | iex
```

Or local:

```powershell
git clone git@github.com:Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline
.\install.ps1
.\scripts\env.ps1
python scripts\test_environment.py
```

### Linux / macOS

```bash
curl -fsSL https://raw.githubusercontent.com/Reamory/pdf-ocr-pipeline/main/install.sh | bash
```

Or local:

```bash
git clone git@github.com:Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline
bash install.sh
source scripts/env.sh
python scripts/test_environment.py
```

What `install.*` does:

1. Check Python 3.10–3.14 (cp314 supported)
2. Create `.venv-ocr`
3. Pin PaddlePaddle and PaddleOCR versions (see `references/VERSIONS.md`)
4. Mirror HuggingFace models to a local HF cache
5. Pre-download PP-OCRv6_tiny + layout model
6. Write `scripts/env.[ps1|sh]` for activating the venv

## Quick start

```bash
# Single image -> TXT + Markdown
python scripts/ocr_image.py path/to/image.jpg

# Whole PDF -> Markdown (single column, no tables)
python scripts/ocr_pdf.py path/to/doc.pdf --output out.md

# Render a specific page (for visual table transcription)
python scripts/render_page.py path/to/doc.pdf --page 71 --out p71.png

# After visual transcription: cleanup CommonMark
python scripts/clean_ocr_md.py out.md -o out.clean.md
```

## Project layout

```
pdf-ocr-pipeline/
├── README.md             # this file (GitHub entry)
├── README_zh.md          # 中文版
├── SKILL.md              # Claude Code skill metadata
├── LICENSE               # Apache 2.0
├── CONTRIBUTING.md
├── CHANGELOG.md
├── install.ps1           # Windows installer
├── install.sh            # Unix installer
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

## Benchmarks

i5-13500H, no dGPU, Windows 11, Python 3.14:

| Document | Pages | Time | Throughput |
|---|---|---|---|
| Chinese PDF, single column | 132 | ~120 s | 0.91 s/page |
| Mixed tables (~12 tables) | 38 | ~55 s | 1.45 s/page |
| Scanned image (single) | — | ~0.8 s | — |

## Why no cloud

The user base explicitly forbade cloud OCR in their pipeline. There is no
fallback to Mistral OCR / Baidu OCR / Google Document AI in this repo, by
design. If your threat model allows cloud, this repo probably is not for you.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). TL;DR: read `references/PITFALLS.md`
before opening an issue — most "bugs" are already documented.

## License

Apache 2.0 — see [LICENSE](LICENSE). Built on PaddleOCR / PaddlePaddle (Apache 2.0).

## Maintainer

Maintained by [@Reamory](https://github.com/Reamory). Not affiliated with
PaddlePaddle / Baidu.
