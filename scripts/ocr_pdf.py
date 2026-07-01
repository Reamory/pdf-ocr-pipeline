"""End-to-end PDF OCR: PDF → images (high DPI) → OCR → Markdown.

Usage:
    python scripts/ocr_pdf.py path/to/doc.pdf
    python scripts/ocr_pdf.py path/to/doc.pdf --output out.md
    python scripts/ocr_pdf.py path/to/doc.pdf --pages 71-71 --output p71.md
    python scripts/ocr_pdf.py path/to/doc.pdf --model small --dpi 300
"""
import argparse
import os
import sys
import time
import io
import tempfile
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

os.environ.setdefault('PADDLE_PDX_MODEL_SOURCE', 'modelscope')
os.environ.setdefault('PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK', 'true')
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')


def parse_pages(s, total):
    """Parse '1-5,7,10-12' into list of 1-indexed page numbers."""
    if not s:
        return list(range(1, total + 1))
    pages = set()
    for part in s.split(','):
        if '-' in part:
            a, b = part.split('-', 1)
            pages.update(range(int(a), int(b) + 1))
        else:
            pages.add(int(part))
    return sorted(p for p in pages if 1 <= p <= total)


def main():
    parser = argparse.ArgumentParser(description='End-to-end PDF OCR')
    parser.add_argument('pdf', help='Path to PDF file')
    parser.add_argument('--output', '-o', help='Output Markdown file (default: stdout summary, save full to .md)')
    parser.add_argument('--pages', help='Page range like "1-5,7" (default: all)')
    parser.add_argument('--model', choices=['tiny', 'small'], default='tiny',
                        help='PP-OCRv6 model tier (default: tiny)')
    parser.add_argument('--dpi', type=int, default=200, help='Render DPI (default: 200 = 2x)')
    parser.add_argument('--lang', default='ch', help='Language (default: ch)')
    args = parser.parse_args()

    if not os.path.exists(args.pdf):
        print(f"[!] PDF not found: {args.pdf}", file=sys.stderr)
        return 1

    import fitz
    from paddleocr import PaddleOCR

    # === 1. PDF → images ===
    print(f"[*] Opening {args.pdf}", file=sys.stderr)
    doc = fitz.open(args.pdf)
    total = len(doc)
    page_nums = parse_pages(args.pages, total)
    print(f"[*] Total pages: {total}, processing: {len(page_nums)} pages", file=sys.stderr)

    matrix = fitz.Matrix(args.dpi / 72, args.dpi / 72)
    tmp = tempfile.mkdtemp(prefix="ocr_pdf_")
    img_paths = {}
    t0 = time.perf_counter()
    for pn in page_nums:
        page = doc[pn - 1]
        p = os.path.join(tmp, f"p{pn:04d}.png")
        page.get_pixmap(matrix=matrix).save(p)
        img_paths[pn] = p
    pdf2img_time = time.perf_counter() - t0
    print(f"[*] PDF → images ({args.dpi} DPI): {pdf2img_time:.1f}s", file=sys.stderr)
    doc.close()

    # === 2. Load OCR ===
    model_name = f"PP-OCRv6_{args.model}"
    print(f"[*] Loading {model_name}...", file=sys.stderr)
    t0 = time.perf_counter()
    ocr = PaddleOCR(
        text_detection_model_name=f"{model_name}_det",
        text_recognition_model_name=f"{model_name}_rec",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
        lang=args.lang,
    )
    print(f"[*] Model loaded: {time.perf_counter()-t0:.1f}s", file=sys.stderr)

    # === 3. OCR each page ===
    pages_output = []
    page_stats = []
    print(f"[*] OCR running...", file=sys.stderr)
    t_start = time.perf_counter()
    for i, pn in enumerate(page_nums, 1):
        t0 = time.perf_counter()
        result = list(ocr.predict(img_paths[pn]))
        dt = time.perf_counter() - t0

        if result:
            page = result[0]
            texts = page.get("rec_texts", [])
            scores = page.get("rec_scores", [])
            avg_sc = sum(scores)/len(scores) if scores else 0
            pages_output.append((pn, texts))
            page_stats.append({"page": pn, "lines": len(texts),
                               "avg_conf": round(avg_sc, 3), "time_s": round(dt, 2)})
        else:
            pages_output.append((pn, []))
            page_stats.append({"page": pn, "lines": 0, "avg_conf": 0, "time_s": round(dt, 2)})

        # Progress line
        elapsed = time.perf_counter() - t_start
        eta = (len(page_nums) - i) * elapsed / i if i > 0 else 0
        print(f"\r    [{i}/{len(page_nums)}] p{pn:03d} {len(texts):3d}行 "
              f"conf={avg_sc:.2f} {dt:.1f}s  累计{elapsed:.0f}s  ETA{eta:.0f}s ",
              end='', file=sys.stderr)

    total_time = time.perf_counter() - t_start
    print(f"\n[OK] OCR done: {total_time:.1f}s ({total_time/len(page_nums):.2f}s/page, "
          f"{len(page_nums)/(total_time/60):.1f} pages/min)", file=sys.stderr)

    # === 4. Write Markdown ===
    pdf_name = os.path.splitext(os.path.basename(args.pdf))[0]
    out_path = args.output or f"{pdf_name}_OCR.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# {pdf_name}\n\n")
        f.write(f"> OCR 引擎: PaddleOCR {model_name} · "
                f"页数: {len(page_nums)} · "
                f"总耗时: {total_time:.1f}s · "
                f"速度: {total_time/len(page_nums):.2f}s/页\n\n---\n\n")
        for pn, texts in pages_output:
            f.write(f"## 第 {pn} 页\n\n")
            if texts:
                for t in texts:
                    f.write(t + "\n\n")
            else:
                f.write("*(本页无识别内容)*\n\n")
    print(f"[*] Markdown written to: {out_path}", file=sys.stderr)

    # === 5. Write JSON summary ===
    summary_path = os.path.splitext(out_path)[0] + "_summary.json"
    summary = {
        "pdf": os.path.abspath(args.pdf),
        "model": model_name,
        "total_pages": total,
        "processed_pages": len(page_nums),
        "pdf2img_time_s": round(pdf2img_time, 2),
        "ocr_total_time_s": round(total_time, 2),
        "ocr_avg_time_per_page_s": round(total_time/len(page_nums), 2),
        "pages_per_minute": round(len(page_nums)/(total_time/60), 2),
        "total_lines": sum(p["lines"] for p in page_stats),
        "avg_confidence": round(
            sum(p["avg_conf"]*p["lines"] for p in page_stats if p["lines"]>0)
            / sum(p["lines"] for p in page_stats if p["lines"]>0), 3)
        if any(p["lines"]>0 for p in page_stats) else 0,
        "page_stats": page_stats,
    }
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"[*] Summary written to: {summary_path}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
