<#
.SYNOPSIS
    One-click installer for PDF OCR Pipeline (PaddleOCR PP-OCRv6_tiny on CPU)

.DESCRIPTION
    Installs:
    - Python 3.12.7 (via python.org embeddable zip, NOT uv - SSL broken)
    - venv at C:\Users\chiqu\.venv-ocr
    - paddlepaddle 3.2.2 (NOT 3.3.x - oneDNN bug)
    - paddleocr 3.7.0
    - PyMuPDF, psutil
    - Models cached to C:\Users\chiqu\.paddlex

.NOTES
    Tested 2026-07-01. See ../references/PITFALLS.md for what was fixed.
    Re-test if upgrading any pinned version.
#>

$ErrorActionPreference = "Stop"

$SkillDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$EmbedDir = "C:\Users\chiqu\python312_embed"
$VenvDir  = "C:\Users\chiqu\.venv-ocr"
$PyVer    = "3.12.7"
$PyZipUrl = "https://www.python.org/ftp/python/$PyVer/python-$PyVer-embed-amd64.zip"

function Step($msg) { Write-Host "`n[+] $msg" -ForegroundColor Cyan }
function Ok($msg)   { Write-Host "    [OK] $msg" -ForegroundColor Green }
function Warn($msg) { Write-Host "    [!] $msg" -ForegroundColor Yellow }
function Fail($msg) { Write-Host "    [X] $msg" -ForegroundColor Red; exit 1 }

# === 0. Sanity: check we are NOT on Python 3.14 only ===
Step "Sanity checks"
$py314 = & "C:\Python314\python.exe" --version 2>&1
if ($py314 -match "3\.14") {
    Ok "Detected system Python 3.14 (will NOT use it for OCR venv)"
}

# === 1. Python 3.12.7 via python.org embeddable ===
Step "Installing Python $PyVer (embeddable) into $EmbedDir"
if (-not (Test-Path "$EmbedDir\python.exe")) {
    New-Item -ItemType Directory -Path $EmbedDir -Force | Out-Null
    $zipPath = "$env:TEMP\python-$PyVer-embed.zip"
    Write-Host "    Downloading $PyZipUrl ..."
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $PyZipUrl -OutFile $zipPath -UseBasicParsing
    } catch {
        Fail "Download failed: $_"
    }
    Write-Host "    Extracting ..."
    Expand-Archive -Path $zipPath -DestinationPath $EmbedDir -Force
    Remove-Item $zipPath
    Ok "Python $PyVer embeddable installed"
} else {
    Ok "Python $PyVer already installed"
}

# Verify SSL works
$sslTest = & "$EmbedDir\python.exe" -c "import _ssl; print('OK')" 2>&1
if ($sslTest -notmatch "OK") {
    Fail "Python $PyVer SSL broken: $sslTest. Reinstall embeddable."
}
Ok "Python SSL works"

# === 2. venv ===
Step "Creating venv at $VenvDir"
if (Test-Path $VenvDir) {
    Warn "Venv already exists, will reuse"
} else {
    # uv is not on PATH by default - find it
    $uvPath = (Get-Command "uv" -ErrorAction SilentlyContinue).Source
    if (-not $uvPath) {
        # Try pip-installed uv
        $uvPath = "C:\Users\chiqu\AppData\Local\Programs\Python\Python314\Scripts\uv.exe"
        if (-not (Test-Path $uvPath)) {
            Warn "uv not on PATH; installing via pip"
            & "C:\Python314\python.exe" -m pip install uv 2>&1 | Out-Null
            $uvPath = "C:\Users\chiqu\AppData\Local\Programs\Python\Python314\Scripts\uv.exe"
        }
    }
    Write-Host "    Using uv: $uvPath"
    & $uvPath venv --python "$EmbedDir\python.exe" $VenvDir
    if ($LASTEXITCODE -ne 0) { Fail "venv creation failed" }
    Ok "venv created"
}

# === 3. Install pinned packages ===
Step "Installing pinned packages (Paddle 3.2.2 + PaddleOCR 3.7.0)"
$uvPath = (Get-Command "uv" -ErrorAction SilentlyContinue).Source
if (-not $uvPath) { $uvPath = "C:\Users\chiqu\AppData\Local\Programs\Python\Python314\Scripts\uv.exe" }
& $uvPath pip install --python "$VenvDir\Scripts\python.exe" `
    "paddlepaddle==3.2.2" `
    "PyMuPDF" `
    "psutil" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) { Fail "paddlepaddle install failed" }
Ok "paddlepaddle 3.2.2 + PyMuPDF + psutil"

& $uvPath pip install --python "$VenvDir\Scripts\python.exe" `
    "paddleocr>=3.7.0,<3.8.0" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) { Fail "paddleocr install failed" }
Ok "paddleocr 3.7.x"

# Optional: PP-StructureV3 (only if user wants table auto-recognition)
# Uncomment to install:
# & $uvPath pip install --python "$VenvDir\Scripts\python.exe" "paddlex[ocr,genai-client]>=3.7.0,<3.8.0"

# === 4. Smoke test ===
Step "Running smoke test"
$env:PYTHONIOENCODING = "utf-8"
$env:PADDLE_PDX_MODEL_SOURCE = "modelscope"
$env:PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK = "true"
$testScript = Join-Path $SkillDir "scripts\test_environment.py"
& "$VenvDir\Scripts\python.exe" $testScript 2>&1
if ($LASTEXITCODE -ne 0) { Fail "Smoke test failed" }

# === 5. Done ===
Write-Host "`n========================================" -ForegroundColor Green
Write-Host " PDF OCR Pipeline installed!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Activate:  .\$VenvDir\Scripts\Activate.ps1"
Write-Host "Or:        $VenvDir\Scripts\python.exe scripts\ocr_pdf.py ..."
Write-Host ""
Write-Host "Sample:"
Write-Host "  $VenvDir\Scripts\python.exe $($SkillDir)\scripts\ocr_image.py C:\path\to\image.jpg"
Write-Host "  $VenvDir\Scripts\python.exe $($SkillDir)\scripts\ocr_pdf.py C:\path\to\doc.pdf --output out.md"
Write-Host ""
Write-Host "See $($SkillDir)\references\PITFALLS.md for troubleshooting."
