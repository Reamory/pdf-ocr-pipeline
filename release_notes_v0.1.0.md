# Release v0.1.0 — First public release

Today, 2026-07-01.

**Highlights:**

- CPU-only installer for PaddleOCR PP-OCRv6_tiny
  on i5 / R5 grade laptops — no NVIDIA GPU, no cloud.
- 10 minutes from `git clone` to "OCR a PDF".
- Cross-platform: `install.ps1` (Windows) + `install.sh` (Linux/macOS).
- Three-tier OCR routing rule:
  - ≤ 40 tables → render high-DPI PNG, transcribe visually
  - > 40 tables → `paddleocr pp-structurev3` with format preservation
  - Handwriting / classical Chinese → hand off to a vision LLM
- Four-language README: English / 简体中文 / 日本語 / 한국어
- Pinned versions: PaddlePaddle 3.2.2 (avoid 3.3.x oneDNN crash),
  PaddleOCR 3.7.x.

**Benchmarks** (i5-13500H, no dGPU, Windows 11, Python 3.12.7):

| Document | Pages | Time | Throughput | Avg confidence |
|---|---|---|---|---|
| English arXiv paper (mixed figures) | 3 | 9.7 s | 3.22 s/page | 0.969 |
| Chinese single-column PDF | 132 | ~120 s | 0.91 s/page | — |
| Chinese mixed-tables PDF (~12 tables) | 38 | ~55 s | 1.45 s/page | — |

**Quality on the English paper** (text-heavy pages 1 & 3):

- Word recall: 96.5–98.3%
- Word precision: 62.0–98.8% (page 1 low because OCR also reads axis labels)

**Known limitations:**

- Plain-text PDFs (with embedded text layer) need no OCR — use `pdftotext`.
- Figure-heavy pages: precision metric is misleading; trust the recall.
- Tested on Windows 11 + Python 3.12.7; CPython 3.14 has known
  PaddlePaddle compatibility gaps and is not recommended in v0.1.0.

**Install:**

```bash
git clone https://github.com/Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline
bash install.sh          # Linux/macOS
# .\install.ps1         # Windows PowerShell
source scripts/env.sh
python scripts/test_environment.py
python scripts/ocr_pdf.py path/to/scanned.pdf --output out.md
```

**Full Changelog**: see [`CHANGELOG.md`](../blob/main/CHANGELOG.md).

— [@Reamory](https://github.com/Reamory), 2026-07-01
