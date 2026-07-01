"""Render a single PDF page to a high-DPI PNG for visual inspection.

Usage:
    python scripts/render_page.py path/to/doc.pdf --page 71 --out p71.png
    python scripts/render_page.py path/to/doc.pdf --page 71 --dpi 288 --out p71.png
    python scripts/render_page.py path/to/doc.pdf --pages 71-72 --out p.png
"""
import argparse
import os
import sys

import fitz


def main():
    parser = argparse.ArgumentParser(description='Render PDF page(s) as high-DPI PNG')
    parser.add_argument('pdf', help='Path to PDF file')
    parser.add_argument('--page', type=int, help='Single page number (1-indexed)')
    parser.add_argument('--pages', help='Page range like "71-72" (1-indexed, inclusive)')
    parser.add_argument('--out', default='page.png', help='Output PNG path (default: page.png)')
    parser.add_argument('--dpi', type=int, default=288, help='Render DPI (default: 288 = 4x)')
    args = parser.parse_args()

    if not os.path.exists(args.pdf):
        print(f"[!] PDF not found: {args.pdf}")
        return 1

    if not args.page and not args.pages:
        print("[!] Specify --page N or --pages N-M")
        return 1

    doc = fitz.open(args.pdf)
    total = len(doc)
    matrix = fitz.Matrix(args.dpi / 72, args.dpi / 72)

    if args.page:
        if not (1 <= args.page <= total):
            print(f"[!] Page {args.page} out of range (1-{total})")
            return 1
        page = doc[args.page - 1]
        pix = page.get_pixmap(matrix=matrix)
        pix.save(args.out)
        print(f"[OK] Page {args.page} → {args.out} ({pix.width}x{pix.height}, {os.path.getsize(args.out)/1024:.0f} KB)")
    else:
        # Range
        a, b = map(int, args.pages.split('-'))
        a, b = max(1, a), min(total, b)
        base, ext = os.path.splitext(args.out)
        for pn in range(a, b + 1):
            page = doc[pn - 1]
            pix = page.get_pixmap(matrix=matrix)
            out = f"{base}_p{pn:03d}{ext}"
            pix.save(out)
            print(f"[OK] Page {pn} → {out} ({pix.width}x{pix.height}, {os.path.getsize(out)/1024:.0f} KB)")

    doc.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
