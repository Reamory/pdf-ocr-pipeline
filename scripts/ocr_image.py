"""OCR a single image. Outputs recognized text to stdout (or file with --output).

Usage:
    python scripts/ocr_image.py path/to/image.jpg
    python scripts/ocr_image.py path/to/image.jpg --output result.txt
    python scripts/ocr_image.py path/to/image.jpg --model small
"""
import argparse
import os
import sys
import time
import io
import json

# Force UTF-8 on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Critical env vars (must be set before paddleocr import)
os.environ.setdefault('PADDLE_PDX_MODEL_SOURCE', 'modelscope')
os.environ.setdefault('PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK', 'true')
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')


def main():
    parser = argparse.ArgumentParser(description='OCR a single image using PaddleOCR PP-OCRv6_tiny')
    parser.add_argument('image', help='Path to image file (jpg/png/webp/bmp)')
    parser.add_argument('--output', '-o', help='Output file (default: stdout)')
    parser.add_argument('--model', choices=['tiny', 'small'], default='tiny',
                        help='PP-OCRv6 model tier (default: tiny)')
    parser.add_argument('--lang', default='ch', help='Language (default: ch)')
    args = parser.parse_args()

    if not os.path.exists(args.image):
        print(f"[!] Image not found: {args.image}", file=sys.stderr)
        return 1

    from paddleocr import PaddleOCR

    model_name = f"PP-OCRv6_{args.model}"
    print(f"[*] Loading {model_name} (lang={args.lang})...", file=sys.stderr)

    ocr = PaddleOCR(
        text_detection_model_name=f"{model_name}_det",
        text_recognition_model_name=f"{model_name}_rec",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
        lang=args.lang,
    )

    print(f"[*] Running OCR on {args.image}...", file=sys.stderr)
    t0 = time.perf_counter()
    result = list(ocr.predict(args.image))
    dt = time.perf_counter() - t0

    if not result:
        print("[!] No result returned", file=sys.stderr)
        return 1

    page = result[0]
    texts = page.get("rec_texts", [])
    scores = page.get("rec_scores", [])
    boxes = page.get("rec_boxes", [])

    print(f"[OK] {len(texts)} lines in {dt:.2f}s (avg conf: {sum(scores)/len(scores):.3f if scores else 0})", file=sys.stderr)

    # Format output
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            for i, (t, s) in enumerate(zip(texts, scores)):
                f.write(f"[{i+1}] (conf={s:.2f}) {t}\n")
        print(f"[*] Written to {args.output}", file=sys.stderr)
    else:
        for i, (t, s) in enumerate(zip(texts, scores), 1):
            print(f"[{i}] (conf={s:.2f}) {t}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
