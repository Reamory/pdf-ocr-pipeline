---
name: pdf-ocr-pipeline
description: >
  Local PDF and image OCR pipeline based on PaddleOCR PP-OCRv6_tiny (CPU, no GPU required).
  Use this skill whenever the user wants to:
  (1) extract text from PDFs or scanned images on a Windows / Linux / macOS laptop without NVIDIA GPU;
  (2) build a document processing / RAG / knowledge-base ingestion pipeline that needs OCR;
  (3) set up a reproducible OCR environment on a new machine;
  (4) package the pipeline into a desktop application.
  Triggers on phrases like "OCR this PDF", "extract text from images", "set up PaddleOCR locally",
  "PDF 转 Markdown", "我电脑能跑 OCR 吗", "帮我装一下 OCR 环境".
  Operates CPU-only (i5 laptop grade is sufficient), no cloud APIs, no GPU required.
  Implements the three-tier routing rule: tables <= 40 use visual transcription, tables > 40 use
  paddleocr pp_structurev3 with format preservation, handwriting / ancient documents go directly
  to a vision LLM (Claude Code vision / MiniMax-M3). Never proposes cloud solutions.
---

# PDF OCR Pipeline (Local, CPU-only)

> 端到端本地 PDF / 图像 OCR 解决方案。基于 PaddleOCR PP-OCRv6_tiny，CPU 可跑，**无需 GPU / 不上云**。
> 笔记本 (i5 级) 即可使用，132 页中文 PDF 约 2 分钟，0.91 秒/页。

---

## 0. When to use this skill

Trigger on ANY of:
- "OCR this PDF/image" / "PDF 转文字" / "提取 PDF 内容"
- "Set up OCR on a new machine" / "装一下 OCR 环境"
- "Build a desktop OCR app" / "我想做个 OCR 应用"
- "PaddleOCR 怎么装" / "pp_structurev3 表格识别"
- "I have scanned PDFs I need to extract" / "扫描件转 Markdown"

Do NOT use this skill for:
- GPU-required VLM (Unlimited-OCR, PaddleOCR-VL-0.9B) — refer to `cloud-ocr-*.md` if user explicitly asks
- Cloud OCR APIs (Mistral, Baidu OCR API) — user has explicitly forbidden cloud in this pipeline
- Handwriting / ancient documents → escalate to vision LLM, do NOT use this skill

---

## 1. Quick start (one command)

**Windows (PowerShell)**:
```powershell
irm "https://raw.githubusercontent.com/<user>/pdf-ocr-pipeline/main/install.ps1" | iex
```

**Linux / macOS**:
```bash
curl -fsSL "https://raw.githubusercontent.com/<user>/pdf-ocr-pipeline/main/install.sh" | bash
```

Local install (no network):
```powershell
cd C:\Users\chiqu\.claude\skills\pdf-ocr-pipeline
.\install.ps1
```

After install, verify:
```powershell
.\scripts\test_environment.ps1
```

Expected output: `✓ All checks passed. Ready for OCR.`

---

## 2. Three-tier routing (the core algorithm)

This is the central rule. **Memorize it. Apply it in every product proposal.**

| Scenario | Method | Tool | Accuracy |
|---|---|---|---|
| **Tables ≤ 40** | Visual transcription | Render PNG (4×/288 DPI) + read manually | ~100% |
| **Tables > 40** | Auto + format preservation | `paddleocr pp_structurev3` + 5-10% human review | ~90-95% |
| **Handwriting / 古籍** | Vision LLM | Claude Code vision / MiniMax-M3 | ~95% |
| **Always** | — | — | **NEVER cloud** |

**Decision tree**:
1. Ask: "How many tables in the document(s)?"
   - ≤ 40 → render high-DPI PNG, read visually, transcribe to Markdown
   - > 40 → `paddleocr pp_structurev3`, preserve column structure, then sample 5-10% for human review
2. Ask: "Is there handwriting or ancient characters?"
   - Yes → escalate to vision LLM, do not attempt PaddleOCR
3. Default text OCR: `PP-OCRv6_tiny` on CPU

---

## 3. Verified hardware (real measurements, not estimates)

Tested on 2026-07-01:

| Hardware | PP-OCRv6_tiny | PP-OCRv6_small | PP-OCRv6_medium |
|---|---|---|---|
| 13th Gen Intel i5-13500H (12c/16t, 16GB) | **0.81s/image** ✅ | 2.61s/image | 48.63s/image ⚠️ |
| Intel Xeon 8350C (16c/32t, 240W) | 0.32s/image | 0.79s/image | 2.05s/image |

**Conclusion**:
- Always use `tiny` for default processing
- `small` is the backup if you need better detection
- `medium` is **NOT viable** on laptops (oneDNN bug + too slow)

---

## 4. What this skill provides

```
pdf-ocr-pipeline/
├── SKILL.md                       # This file
├── README.md                      # Human-friendly quick start
├── install.ps1                    # Windows one-click installer
├── install.sh                     # Linux / macOS installer
├── scripts/
│   ├── env.ps1                    # Activate venv + set env vars (Windows)
│   ├── env.sh                     # Linux / macOS equivalent
│   ├── ocr_pdf.py                 # End-to-end PDF → Markdown
│   ├── ocr_image.py               # Single image OCR
│   ├── render_page.py             # High-DPI page render (for visual reading)
│   ├── summarize_by_chapter.py    # Chapter-based summary (auto-detect 第X章)
│   ├── clean_ocr_md.py            # Post-process OCR output (strip headers/footers)
│   └── test_environment.py        # Smoke test
├── references/
│   ├── PITFALLS.md                # Every gotcha we hit + the fix
│   ├── VERSIONS.md                # Pinned versions (DO NOT upgrade without testing)
│   └── ROUTING.md                 # Detailed decision tree with examples
└── samples/
    └── real_pdf_ocr/              # Test outputs from a 132-page Chinese PDF
```

---

## 5. Five-min verification (after install)

Run this to confirm everything works:

```powershell
# Windows
.\scripts\env.ps1
python scripts\test_environment.py
```

What it does:
1. Imports paddle, paddleocr, pymupdf
2. Creates a `PaddleOCR(use_doc_orientation_classify=False, ...)` instance with tiny model
3. Runs OCR on a sample image (built into the script)
4. Prints: time/image, confidence, memory RSS

**Expected output**:
```
✓ Paddle 3.2.2 imported
✓ PaddleOCR 3.7.0 imported
✓ Model download skipped (cached)
✓ OCR on test image: 0.81s, conf 0.96
✓ Memory RSS: 464 MB
✓ All checks passed. Ready for OCR.
```

If any check fails, see `references/PITFALLS.md`.

---

## 6. The seven pitfalls (always check these first)

When OCR fails, the failure is almost always one of these. Don't debug randomly — check PITFALLS.md.

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | `ImportError: DLL load failed _ssl` | uv-installed Python 3.12 has broken SSL | Use python.org embeddable zip instead |
| 2 | `No model hoster is available` | HuggingFace blocked in user's network | Set `PADDLE_PDX_MODEL_SOURCE=modelscope` |
| 3 | `ConvertPirAttribute2RuntimeAttribute not support` | Paddle 3.3.1 oneDNN bug on Windows | Downgrade to Paddle 3.2.2 |
| 4 | `gbk codec can't encode character` | Windows console defaults to GBK | Set `PYTHONIOENCODING=utf-8` |
| 5 | `paddlepaddle has no cp314 wheel` | PaddlePaddle lags Python 3.14 by months | Pin Python to 3.12 in venv |
| 6 | Tables get destroyed in output | PP-OCRv6_tiny can't preserve column structure | Use visual transcription (≤40) or pp_structurev3 (>40) |
| 7 | Medium model takes 48s/image | oneDNN + hybrid P/E core architecture issue | Always use tiny; medium is unusable on laptops |

---

## 7. End-to-end usage example

```powershell
# Set up env (once per shell)
.\scripts\env.ps1

# Single image
python scripts\ocr_image.py C:\path\to\image.jpg

# PDF
python scripts\ocr_pdf.py "D:\path\to\document.pdf" --output out.md

# Specific pages only (faster)
python scripts\ocr_pdf.py "D:\path\to\doc.pdf" --pages 71-71

# High-DPI render for visual table reading
python scripts\render_page.py "D:\path\to\doc.pdf" --page 71 --dpi 288 --out p71.png

# Chapter-organized summary
python scripts\summarize_by_chapter.py "D:\path\to\doc.pdf" --out chapters.md

# Smoke test
python scripts\test_environment.py
```

---

## 8. Building a desktop app (future)

When the user wants to wrap this in a desktop UI:

**Option A: Python GUI (fastest)**
- PySide6 / PyQt6 + threading for non-blocking OCR
- ~100 lines of UI code
- Distribute with PyInstaller (or uv tool install)
- Pros: zero API boundary, easy
- Cons: looks like a "developer tool"

**Option B: Tauri + Rust + Python sidecar**
- Tauri 2.x for the UI (HTML/CSS/JS, small binary)
- Python OCR as a sidecar process via stdin/stdout
- Pros: native, small, fast
- Cons: 2 languages to ship

**Option C: Electron + Python sidecar**
- Easier than Tauri for web devs
- Cons: large binary (~150MB)

**Recommendation**: Start with Option A. Tauri if user wants polish. Electron if they want web-tech.

Packaging considerations:
- Bundle the venv into the installer (use PyInstaller for A, sidecar `.exe` for B/C)
- Pre-download the 170 MB of OCR models into the install
- Total install size: ~250 MB

---

## 9. Version policy (READ BEFORE UPGRADING)

**Pinned versions** (do not change without testing — see `references/VERSIONS.md`):
- Python 3.12.x (NOT 3.13, NOT 3.14 — PaddlePaddle lags)
- paddlepaddle 3.2.2 (NOT 3.3.x — oneDNN bug)
- paddleocr 3.7.x (matches Paddle 3.2.x)
- PyMuPDF 1.28.x
- Python 3.12.7+ via python.org embeddable (NOT via uv — SSL broken)

**Re-test if you upgrade**:
- PaddlePaddle major.minor → rerun all PITFALLS items 1, 3, 5
- paddleocr major.minor → check 6, 7
- Python minor → check 1, 5
- PyMuPDF major → check 4 (encoding issues can return)

---

## 10. Anti-patterns (do NOT do these)

- ❌ `pip install paddleocr` directly on system Python (will fail on 3.14, win on 3.12)
- ❌ `uv python install` (SSL broken on Windows)
- ❌ `paddlepaddle-gpu` on a non-NVIDIA laptop (waste of time)
- ❌ Suggesting cloud APIs in product proposals (user forbids)
- ❌ Setting `PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=false` (will hang on HF check)
- ❌ Using `PP-OCRv6_medium` on laptops (48s/image is unusable)
- ❌ Auto-detecting tables with PP-OCRv6_tiny (loses column structure)
- ❌ Skipping the venv (system site-packages will conflict)
