#!/usr/bin/env bash
# One-click installer for PDF OCR Pipeline (Linux / macOS)
# Installs Python 3.12 + venv + paddlepaddle 3.2.2 + paddleocr 3.7.0

set -e

SKILL_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$HOME/.venv-ocr"
PY_VERSION="3.12.7"

# Detect platform
OS="$(uname -s)"
case "$OS" in
    Linux)  PLATFORM="linux" ;;
    Darwin) PLATFORM="macos" ;;
    *) echo "Unsupported OS: $OS"; exit 1 ;;
esac

step() { printf "\n\033[1;36m[+] %s\033[0m\n" "$1"; }
ok()   { printf "    \033[1;32m[OK] %s\033[0m\n" "$1"; }
warn() { printf "    \033[1;33m[!] %s\033[0m\n" "$1"; }
fail() { printf "    \033[1;31m[X] %s\033[0m\n" "$1"; exit 1; }

# === 0. uv ===
step "Checking for uv"
if ! command -v uv &> /dev/null; then
    warn "uv not found; installing"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi
ok "uv available: $(uv --version)"

# === 1. Python 3.12 ===
step "Installing Python $PY_VERSION"
uv python install "$PY_VERSION"

# === 2. venv ===
step "Creating venv at $VENV_DIR"
if [ -d "$VENV_DIR" ]; then
    warn "venv already exists, will reuse"
else
    uv venv --python "$PY_VERSION" "$VENV_DIR"
    ok "venv created"
fi

# === 3. Packages ===
step "Installing pinned packages"
uv pip install --python "$VENV_DIR/bin/python" \
    "paddlepaddle==3.2.2" \
    "PyMuPDF" \
    "psutil"
ok "paddlepaddle 3.2.2 + PyMuPDF + psutil"

uv pip install --python "$VENV_DIR/bin/python" \
    "paddleocr>=3.7.0,<3.8.0"
ok "paddleocr 3.7.x"

# === 4. Smoke test ===
step "Running smoke test"
export PYTHONIOENCODING=utf-8
export PADDLE_PDX_MODEL_SOURCE=modelscope
export PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=true
"$VENV_DIR/bin/python" "$SKILL_DIR/scripts/test_environment.py"

# === 5. Done ===
printf "\n\033[1;32m========================================\033[0m\n"
printf "\033[1;32m PDF OCR Pipeline installed!\033[0m\n"
printf "\033[1;32m========================================\033[0m\n"
printf "\n"
printf "Activate:  source $VENV_DIR/bin/activate\n"
printf "Sample:    $VENV_DIR/bin/python $SKILL_DIR/scripts/ocr_image.py /path/to/image.jpg\n"
printf "           $VENV_DIR/bin/python $SKILL_DIR/scripts/ocr_pdf.py /path/to/doc.pdf --output out.md\n"
printf "\nSee $SKILL_DIR/references/PITFALLS.md for troubleshooting.\n"
