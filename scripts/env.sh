#!/usr/bin/env bash
# Activate venv and set env vars for PDF OCR Pipeline (Linux / macOS)
# Usage:  source scripts/env.sh
#         python scripts/ocr_pdf.py ...

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VENV_DIR="$HOME/.venv-ocr"

# Activate venv
if [ -d "$VENV_DIR" ]; then
    source "$VENV_DIR/bin/activate"
else
    echo "[!] Venv not found at $VENV_DIR"
    echo "    Run install.sh first."
    return 1 2>/dev/null || exit 1
fi

# Set env vars
export PYTHONIOENCODING=utf-8
export PADDLE_PDX_MODEL_SOURCE=modelscope
export PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=true

echo "[OK] PDF OCR Pipeline env activated"
echo "     Python: $(which python)"
echo "     PADDLE_PDX_MODEL_SOURCE=$PADDLE_PDX_MODEL_SOURCE"
