"""Post-process OCR output Markdown: strip per-page headers/footers, merge short lines.

Usage:
    python scripts/clean_ocr_md.py path/to/input.md --output cleaned.md
    python scripts/clean_ocr_md.py path/to/input.md  # writes to input_cleaned.md
"""
import argparse
import os
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Common per-page header lines (exact matches). Add more if you find new ones.
HEADER_LINES = {
    "CTBA", "CTBA中国招标投标协会", "中国招标投标协会",
    "CHINA TENDERING & BIDDING ASSOCIATION",
    # Common OCR mis-recognitions of "协会" (association) in logos
    "中国招标投标语色", "中国招标投标语会", "中国招标投标销会",
    "中国招标投标销台", "中国招标投标语台", "中国招标投标色会",
    "中国招标双标语色", "中国招标投标视标色", "中国8标投标语会",
    "中国8标视标语台", "中国8标投标语色", "中国8标标投标语台",
}


def clean_text(t):
    """Strip per-page headers/footers/page numbers from a text block."""
    out = []
    for line in t.split("\n"):
        s = line.strip()
        if not s:
            continue
        if s in HEADER_LINES:
            continue
        # Inline header residue like "...CHINA TENDERING & BIDDING ASSOCIATION"
        if "CHINA TENDERING & BIDDING ASSOCIATION" in s:
            s = s.replace("CHINA TENDERING & BIDDING ASSOCIATION", "").strip()
            if not s:
                continue
        # Standalone page number (1-200)
        if re.match(r"^\d{1,3}$", s) and len(s) <= 3:
            continue
        out.append(s)
    return "\n".join(out)


def merge_paragraphs(t):
    """Merge consecutive short lines into paragraphs (Chinese-style)."""
    lines = t.split("\n")
    paras = []
    buf = ""
    for line in lines:
        s = line.strip()
        if not s:
            if buf:
                paras.append(buf)
                buf = ""
            continue
        if buf and re.search(r"[。！？；)]$", buf):
            paras.append(buf)
            buf = s
        elif buf:
            buf += s
        else:
            buf = s
    if buf:
        paras.append(buf)
    return "\n\n".join(paras)


def main():
    parser = argparse.ArgumentParser(description='Clean OCR output Markdown')
    parser.add_argument('input', help='Input Markdown file')
    parser.add_argument('--output', '-o', help='Output file (default: <input>_cleaned.md)')
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[!] File not found: {args.input}")
        return 1

    with open(args.input, "r", encoding="utf-8") as f:
        raw = f.read()

    # Step 1: Strip page markers
    raw = re.sub(r"^## 第 \d+ 页\s*\n", "", raw, flags=re.MULTILINE)

    # Step 2: Clean headers/footers
    raw = clean_text(raw)

    # Step 3: Merge short lines
    raw = merge_paragraphs(raw)

    # Step 4: Normalize list markers
    raw = re.sub(r"^[·•]\s*", r"- ", raw, flags=re.MULTILINE)
    raw = re.sub(r"^-{1,2}\s*", r"- ", raw, flags=re.MULTILINE)

    # Step 5: Compress blank lines
    raw = re.sub(r"\n{3,}", "\n\n", raw)

    out = args.output or args.input.replace(".md", "_cleaned.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(raw)

    src_size = os.path.getsize(args.input) / 1024
    dst_size = os.path.getsize(out) / 1024
    print(f"[OK] {args.input} ({src_size:.1f} KB) → {out} ({dst_size:.1f} KB)")
    print(f"     Compression: {100*(1-dst_size/src_size):.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
