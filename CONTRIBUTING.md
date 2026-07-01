# Contributing

Thanks for caring.

## TL;DR

1. **Read `references/PITFALLS.md` first.** ~80% of "bugs" are already documented there.
2. **Don't change pinned versions casually.** See `references/VERSIONS.md`.
3. Issues are better than PRs for proposals. Open an issue, link a PDF / image,
   describe what the three-tier routing says, and what you observed.
4. If you must change a pinned version, open an issue with benchmarks first.

## What's in scope

- Bug fixes that match `references/PITFALLS.md` guidance
- Document any new gotcha you find *and* the fix
- Add a test PDF (small) that reproduces a routing edge case
- Improvements to `install.ps1` / `install.sh`
- Translations (welcome: ja / ko / es)

## What's NOT in scope

- Cloud-OCR fallbacks (Mistr via `.env` model, please. Please, please.
- Larger / "better" PaddleOCR variants — we ship PP-OCRv6_tiny on purpose
- Bumping to GPU-required VLMs (Unlimited-OCR, PaddleOCR-VL-0.9B)
- Replacing PaddleOCR entirely

## Style

- Python 3.10+ syntax (`match`, `X | Y`, etc.). Tested on 3.14.
- 4 spaces, no tabs
- Type hints preferred
- Each script should run standalone

## Commit messages

`<area>: <one-liner>`

Areas: `install`, `scripts/ocr_pdf`, `scripts/ocr_image`, `references`, `docs`, `ci`.

Example: `install: pin paddlepaddle to 3.0.0.post136 for cp314`.

## Pull request flow

1. Open an issue with `[WIP]` prefix, link to draft branch
2. Run `python scripts/test_environment.py` — must stay green
3. Update `CHANGELOG.md` under "Unreleased"
4. Open PR
