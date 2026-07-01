"""Smoke test for PDF OCR Pipeline. Run after install to confirm everything works.

Usage:
    python scripts/test_environment.py
"""
import os
import sys
import io
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Set env vars BEFORE any paddleocr import
os.environ.setdefault('PADDLE_PDX_MODEL_SOURCE', 'modelscope')
os.environ.setdefault('PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK', 'true')
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')


def check(name, fn):
    try:
        result = fn()
        print(f"  [OK] {name}: {result}")
        return True
    except Exception as e:
        print(f"  [X]  {name}: {e}")
        return False


def main():
    print("=" * 60)
    print(" PDF OCR Pipeline - Environment Test")
    print("=" * 60)

    failures = 0

    # 1. Python version
    print("\n[1] Python")
    pyver = sys.version_info
    py_str = f"{pyver.major}.{pyver.minor}.{pyver.micro}"
    print(f"  Python: {py_str}")
    if pyver.major == 3 and pyver.minor == 12:
        print(f"  [OK] Python 3.12 (recommended)")
    elif pyver.major == 3 and pyver.minor == 13:
        print(f"  [!]  Python 3.13 (should work but not officially tested)")
    elif pyver.major == 3 and pyver.minor >= 14:
        print(f"  [X]  Python 3.14+ has no paddlepaddle wheel. Use 3.12.")
        failures += 1
    else:
        print(f"  [X]  Python {pyver.major}.{pyver.minor} unsupported")
        failures += 1

    # 2. Critical imports
    print("\n[2] Imports")
    failures += not check("SSL module", lambda: __import__("_ssl") and "ok")
    failures += not check("paddle", lambda: f"v{__import__('paddle').__version__}")
    failures += not check("paddleocr", lambda: f"v{__import__('paddleocr').__version__}")
    failures += not check("fitz (PyMuPDF)", lambda: f"v{__import__('fitz').__version__}")
    try:
        import psutil
        print(f"  [OK] psutil: v{psutil.__version__}")
    except ImportError:
        print(f"  [!]  psutil not installed (optional, for memory measurement)")

    # 3. PaddleOCR model load
    print("\n[3] PaddleOCR model load (downloads if not cached)")
    try:
        from paddleocr import PaddleOCR
        t0 = time.perf_counter()
        ocr = PaddleOCR(
            text_detection_model_name="PP-OCRv6_tiny_det",
            text_recognition_model_name="PP-OCRv6_tiny_rec",
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,
            lang="ch",
        )
        print(f"  [OK] Model loaded in {time.perf_counter()-t0:.1f}s")
    except Exception as e:
        print(f"  [X]  Model load failed: {e}")
        failures += 1
        print("\n" + "=" * 60)
        print(f" FAILED ({failures} issues)")
        print("=" * 60)
        print("\nSee references/PITFALLS.md for the most common causes.")
        return 1

    # 4. Synthetic image test
    print("\n[4] OCR on synthetic test image")
    try:
        from PIL import Image, ImageDraw, ImageFont
        import tempfile

        # Create a synthetic image with known text
        img = Image.new('RGB', (800, 200), 'white')
        d = ImageDraw.Draw(img)
        # Use a font that exists on most systems
        try:
            font = ImageFont.truetype("arial.ttf", 36)
        except OSError:
            try:
                font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 36)
            except OSError:
                font = ImageFont.load_default()
        d.text((20, 60), "Hello OCR Test 2026", fill='black', font=font)

        tmp = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        img.save(tmp.name)
        tmp.close()

        t0 = time.perf_counter()
        result = list(ocr.predict(tmp.name))
        dt = time.perf_counter() - t0

        if result:
            page = result[0]
            texts = page.get("rec_texts", [])
            scores = page.get("rec_scores", [])
            print(f"  [OK] OCR ran in {dt:.2f}s, found {len(texts)} lines")
            print(f"       Result: {texts[:3]}")
            os.unlink(tmp.name)
        else:
            print(f"  [X]  No result returned")
            failures += 1
    except Exception as e:
        print(f"  [X]  OCR test failed: {e}")
        failures += 1

    # 5. Memory check
    print("\n[5] Memory")
    try:
        import psutil
        proc = psutil.Process(os.getpid())
        mem_mb = proc.memory_info().rss / 1024 / 1024
        print(f"  [OK] Process RSS: {mem_mb:.0f} MB")
        if mem_mb > 4000:
            print(f"  [!]  Memory high. PP-OCRv6_tiny expected ~500 MB")
    except ImportError:
        print(f"  [-]  psutil not available, skipping memory check")

    # Summary
    print("\n" + "=" * 60)
    if failures == 0:
        print(" All checks passed. Ready for OCR.")
    else:
        print(f" FAILED ({failures} issues)")
    print("=" * 60)
    print("\nSee references/PITFALLS.md for troubleshooting.")

    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
