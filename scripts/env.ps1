# Activate venv and set env vars for PDF OCR Pipeline (Windows)
# Usage:  . .\scripts\env.ps1
#         python scripts\ocr_pdf.py ...
#
# Or directly:
#         .\scripts\env.ps1 ; python scripts\ocr_pdf.py ...

$SkillDir = Split-Path -Parent $PSScriptRoot
$VenvDir = "C:\Users\chiqu\.venv-ocr"
$VenvPy = "$VenvDir\Scripts\python.exe"

# Activate venv
if (Test-Path $VenvPy) {
    & "$VenvDir\Scripts\Activate.ps1"
} else {
    Write-Host "[!] Venv not found at $VenvDir" -ForegroundColor Yellow
    Write-Host "    Run install.ps1 first." -ForegroundColor Yellow
    return
}

# Set env vars (CRITICAL — these are why PaddleOCR works in restricted networks)
$env:PYTHONIOENCODING = "utf-8"
$env:PADDLE_PDX_MODEL_SOURCE = "modelscope"
$env:PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK = "true"

Write-Host "[OK] PDF OCR Pipeline env activated" -ForegroundColor Green
Write-Host "     Python: $VenvPy" -ForegroundColor Gray
Write-Host "     PADDLE_PDX_MODEL_SOURCE=$env:PADDLE_PDX_MODEL_SOURCE" -ForegroundColor Gray
