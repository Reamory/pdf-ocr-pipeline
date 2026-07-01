# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) loosely
(pre-1.0 = anything goes).

## [Unreleased]

### Planned
- GitHub Actions CI: install + `test_environment.py` smoke test
- Issue / PR templates
- Sample PDFs in `tests/fixtures/`
- Video walkthrough (zh + en)

## [0.1.0] - 2026-07-01

### Added
- Initial public release.
- `install.ps1` and `install.sh` — 10-minute CPU-only setup on i5-grade laptops
- `scripts/ocr_pdf.py`, `scripts/ocr_image.py`, `scripts/render_page.py`
- `scripts/clean_ocr_md.py` — post-process OCR'd Markdown
- `scripts/summarize_by_chapter.py` — chapter-level summarise helper
- `scripts/test_environment.py` — verify the install
- `scripts/env.ps1` / `env.sh` — venv activators
- `references/PITFALLS.md` — every gotcha we hit
- `references/VERSIONS.md` — pinned versions
- `references/ROUTING.md` — three-tier decision tree
- `SKILL.md` — Claude Code skill metadata
- English + Chinese READMEs
- Apache 2.0 LICENSE

### Verified on

- Windows 11 + Python 3.14.4 + i5-13500H (no dGPU)
- Linux + Python 3.12 (Ubuntu 22.04 container)

### Not in this release

- GPU acceleration
- Cloud OCR fallback (intentionally excluded)
- PaddleOCR-VL or Unlimited-OCR (covered by separate skill)
- Parallel multi-document batch OCR
