"""Reorganize OCR Markdown by chapter (auto-detect 第X章 markers).

Usage:
    python scripts/summarize_by_chapter.py path/to/ocr.md --output chapters.md
"""
import argparse
import os
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Reuse HEADER_LINES from clean_ocr_md
HEADER_LINES = {
    "CTBA", "CTBA中国招标投标协会", "中国招标投标协会",
    "CHINA TENDERING & BIDDING ASSOCIATION",
    "中国招标投标语色", "中国招标投标语会", "中国招标投标销会",
    "中国招标投标销台", "中国招标投标语台", "中国招标投标色会",
    "中国招标双标语色", "中国招标投标视标色", "中国8标投标语会",
    "中国8标视标语台", "中国8标投标语色", "中国8标标投标语台",
}


def clean_page(t):
    out = []
    for line in t.split("\n"):
        s = line.strip()
        if not s:
            continue
        if s in HEADER_LINES:
            continue
        if "CHINA TENDERING & BIDDING ASSOCIATION" in s:
            s = s.replace("CHINA TENDERING & BIDDING ASSOCIATION", "").strip()
            if not s:
                continue
        if re.match(r"^\d{1,3}$", s) and len(s) <= 3:
            continue
        out.append(s)
    return "\n".join(out)


def merge_paragraphs(t):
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
    parser = argparse.ArgumentParser(description='Reorganize OCR Markdown by chapter')
    parser.add_argument('input', help='Input OCR Markdown file')
    parser.add_argument('--output', '-o', help='Output file (default: <input>_按章节.md)')
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[!] File not found: {args.input}")
        return 1

    with open(args.input, "r", encoding="utf-8") as f:
        raw = f.read()

    # Split by pages
    pages = {}
    current = None
    buf = []
    for line in raw.split("\n"):
        m = re.match(r"^## 第 (\d+) 页\s*$", line)
        if m:
            if current is not None:
                pages[current] = "\n".join(buf)
            current = int(m.group(1))
            buf = []
        else:
            buf.append(line)
    if current is not None:
        pages[current] = "\n".join(buf)
    print(f"[*] Found {len(pages)} pages", file=sys.stderr)

    # Find chapters: standalone "第X章" line
    chapter_re = re.compile(r"^第([一二三四五六七八九十]+|\d+)章\s*$")
    chapters = []
    for pn in sorted(pages.keys()):
        for i, line in enumerate(pages[pn].split("\n")):
            m = chapter_re.match(line.strip())
            if m:
                cn = m.group(1)
                # Next non-empty line as title
                title = ""
                for j in range(i + 1, min(i + 5, len(pages[pn].split("\n")))):
                    t = pages[pn].split("\n")[j].strip()
                    if t and not chapter_re.match(t) and len(t) < 30:
                        title = t
                        break
                if not any(c[0] == cn for c in chapters):
                    chapters.append((cn, title, pn))
                break

    print(f"[*] Found {len(chapters)} chapters:", file=sys.stderr)
    for cn, title, pn in chapters:
        print(f"     第{cn}章 P{pn:03d}  {title}", file=sys.stderr)

    # Build chapter ranges
    chapter_ranges = []
    for i, (cn, title, start) in enumerate(chapters):
        end = (chapters[i+1][2] - 1) if i + 1 < len(chapters) else max(pages.keys())
        chapter_ranges.append((cn, title, start, end))

    # Write output
    out = []
    src_name = os.path.splitext(os.path.basename(args.input))[0]
    out.append(f"# {src_name} (按章节)")
    out.append("")
    out.append("> 自动按章节重组 OCR 输出")
    out.append("")
    out.append("## 目录")
    out.append("")
    for cn, title, start, end in chapter_ranges:
        out.append(f"- 第{cn}章 {title}（P{start:03d} - P{end:03d}）")
    out.append("")
    out.append("---")
    out.append("")

    for cn, title, start, end in chapter_ranges:
        out.append(f"# 第{cn}章 {title}")
        out.append("")
        out.append(f"> 页码：P{start:03d} - P{end:03d}（共 {end-start+1} 页）")
        out.append("")
        page_texts = [pages[p] for p in range(start, end + 1) if p in pages]
        cleaned = clean_page("\n".join(page_texts))
        merged = merge_paragraphs(cleaned)
        # Remove duplicate chapter heading
        merged = re.sub(rf"^第{cn}章\s*$\n", "", merged, flags=re.MULTILINE)
        merged = re.sub(rf"^{re.escape(title)}\s*$\n", "", merged, flags=re.MULTILINE)
        out.append(merged)
        out.append("")
        out.append("---")
        out.append("")

    out_path = args.output or args.input.replace(".md", "_按章节.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    src_size = os.path.getsize(args.input) / 1024
    dst_size = os.path.getsize(out_path) / 1024
    print(f"[OK] {args.input} ({src_size:.1f} KB) → {out_path} ({dst_size:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
