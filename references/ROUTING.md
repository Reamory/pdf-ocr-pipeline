# Three-Tier Routing — Detailed Decision Tree

The central routing rule for OCR work. Use this when the user asks "how should I process this?".

---

## Decision tree (top-level)

```
START
  │
  ├─ Q1: Does the document contain handwriting or ancient characters (古籍/手写/篆书)?
  │   │
  │   YES → Tier 3: Vision LLM (Claude Code vision / MiniMax-M3)
  │           Skip PaddleOCR entirely.
  │           END
  │
  ├─ Q2: Does the document contain tables?
  │   │
  │   NO → Tier 1: PP-OCRv6_tiny on CPU
  │           Fast path. Done in 1 second per page.
  │           END
  │
  └─ Q3: How many tables are there in total?
      │
      ├─ ≤ 40 tables → Tier 1: Visual transcription
      │                  - 4× DPI render the page(s) with tables
      │                  - Read visually (Claude / human)
      │                  - Transcribe to Markdown
      │                  END
      │
      └─ > 40 tables → Tier 2: paddleocr pp_structurev3
                       - Run pp_structurev3
                       - Preserve column structure, merged cells, color coding
                       - Sample 5-10% of tables for human review
                       - Fix the rest based on sample patterns
                       END
```

---

## Tier 1: Visual transcription (≤ 40 tables)

**When to use**:
- Single document with up to 40 tables
- Tables have complex structure (merged cells, color coding)
- User wants 100% accuracy on a known small set

**Steps**:
1. Render the page at 4× (288 DPI):
   ```python
   import fitz
   doc = fitz.open(pdf_path)
   page = doc[page_num - 1]  # 0-indexed
   mat = fitz.Matrix(4, 4)
   pix = page.get_pixmap(matrix=mat)
   pix.save("p001.png")
   ```
2. Open the PNG in any image viewer OR drag to Claude Code
3. Read each cell, transcribe to Markdown:
   ```markdown
   | Col A | Col B | Col C |
   |---|---|---|
   | A1 | B1 | C1 |
   | A2 | B2 | C2 |
   ```
4. For complex cells (multi-line content), use `<br>` for line breaks
5. For symbols like ★, count them carefully

**Time budget**: ~2-5 minutes per table for a careful transcription.

**Output file**: `第X页_表名.md`

---

## Tier 2: paddleocr pp_structurev3 (> 40 tables)

**When to use**:
- Bulk processing (40+ tables)
- Tables are mostly standard (no extreme color coding)
- 90-95% accuracy is acceptable

**Install** (one-time):
```bash
uv pip install --python .venv/Scripts/python.exe "paddlex[ocr,genai-client]>=3.7.0,<3.8.0"
```

**Usage**:
```python
from paddleocr import PPStructure
import os
os.environ['PADDLE_PDX_MODEL_SOURCE'] = 'modelscope'
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'true'

engine = PPStructure(
    show_log=False,
    use_gpu=False,
    lang='ch',
    table=True,        # enable table recognition
    ocr=True,          # enable text OCR for cells
    layout=True,       # enable layout analysis
)
result = engine("page.png")
for region in result:
    if region['type'] == 'table':
        html = region['res']['html']  # table as HTML
        # Save html to file
    elif region['type'] == 'text':
        text = region['res']['text']
```

**Format preservation**:
- The output `html` is a complete `<table>` with `<tr>`, `<td>`, `colspan`, etc.
- To keep format consistent with the source, render the HTML back to PNG and
  visually verify, OR convert to Markdown manually

**Post-processing**:
1. Sample 5-10% of pages and visually verify the table output
2. Identify common errors (e.g., "all merged cells get split" → fix script)
3. Apply regex fixes to the remaining 90-95%
4. Re-render a few sample pages and verify

---

## Tier 3: Vision LLM (handwriting / 古籍)

**When to use**:
- Ancient Chinese documents (竖排, 繁体, 异体字)
- Handwritten notes
- Mixed scripts
- Documents with traditional characters and seal/印

**NOT** recommended for printed modern text (use Tier 1 or Tier 2).

**How to use**:
1. Render the page at 4× DPI (same as Tier 1)
2. Drag the PNG into Claude Code
3. Ask Claude to transcribe the text

**Prompt template**:
```
请识别这张图片中的文字,保留原始的繁体字/异体字/印章位置,输出为 Markdown。
如有竖排,转为横排;如有印章,标记为 [印章: XXX]。
```

**Accuracy**: ~95% for clean handwriting, ~80-90% for noisy scans.

---

## Why this routing

| Method | Speed (per table) | Accuracy | Setup cost |
|---|---|---|---|
| Visual transcription | 2-5 min | ~100% | 0 (just render) |
| pp_structurev3 | 1-3 sec | ~90-95% | 5 min install |
| Vision LLM (Claude) | 10-30 sec | ~95% | 0 (already have) |

The threshold of 40 tables is based on:
- 40 tables × 3 min = 2 hours of human work
- 40 tables × 2 sec = 80 sec of automated work + 10% review (4 tables) × 5 min = 20 min
- Crossover point: ~40 tables

Below 40 tables, human is faster end-to-end. Above 40, automation wins.

---

## Anti-patterns

- ❌ Run pp_structurev3 on a 5-page document with 1 table (overkill)
- ❌ Visually transcribe 100 tables in a 500-page document (too slow)
- ❌ Try PaddleOCR on handwriting (will give garbage)
- ❌ Mix text OCR (PP-OCRv6) with table OCR (pp_structurev3) for the same page (inconsistent)
- ❌ Skip the routing decision and just run the "default" on every document

---

## Worked examples

### Example 1: 132-page Chinese procurement manual
- Q1: Handwriting? No
- Q2: Tables? Yes, ~5 tables scattered throughout
- Q3: ≤ 40? Yes
- **Route**: Tier 1 — render each table page, transcribe visually
- **Time**: 5 tables × 5 min = 25 min
- **Result**: 5 perfectly transcribed Markdown tables

### Example 2: 200-page financial report with 60 tables
- Q1: Handwriting? No
- Q2: Tables? Yes, many
- Q3: > 40? Yes
- **Route**: Tier 2 — pp_structurev3 batch
- **Time**: 200 pages × 3 sec = 10 min + 6 sample reviews × 5 min = 30 min
- **Result**: 60 tables as HTML/Markdown, ~92% accurate, 5-8% need manual fix

### Example 3: Scanned hand-written meeting minutes
- Q1: Handwriting? YES
- **Route**: Tier 3 — Claude vision
- **Time**: 5 pages × 20 sec = 100 sec
- **Result**: Best-effort transcription, ~90% accurate

### Example 4: Single clean invoice (no tables)
- Q1: Handwriting? No
- Q2: Tables? No
- **Route**: Tier 1 (default text) — PP-OCRv6_tiny
- **Time**: 0.81s
- **Result**: 100% accurate text extraction
