# 七个坑 (PITFALLS) — Full Log

All the gotchas hit on 2026-07-01 building the pipeline. Listed in order of severity.

---

## 坑 #1: `ImportError: DLL load failed _ssl`

**Symptom**:
```
ImportError: DLL load failed while importing _ssl
```

**Root cause**:
`uv python install 3.12` produces a CPython 3.12.x build on Windows whose
`libssl-3-x64.dll` and `libcrypto-3-x64.dll` are not loadable. This is a
known issue with uv's standalone Python distribution on Windows.

**Reproduce**:
```bash
uv python install 3.12
uv venv --python 3.12 .venv
.venv/Scripts/python.exe -c "import _ssl"
# → ImportError
```

**Fix**:
Use **python.org embeddable zip** instead of uv's Python.

```powershell
$pyDir = "C:\Users\chiqu\python312_embed"
New-Item -ItemType Directory -Path $pyDir -Force
Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.12.7/python-3.12.7-embed-amd64.zip" -OutFile "$pyDir\python.zip" -UseBasicParsing
Expand-Archive -Path "$pyDir\python.zip" -DestinationPath $pyDir -Force
# Test
& "$pyDir\python.exe" -c "import _ssl; print('OK')"
```

Then create venv from this interpreter:
```powershell
uv venv --python "C:\Users\chiqu\python312_embed\python.exe" .venv
```

**Detection**: if `import _ssl` fails on a venv, the Python is broken. Reinstall via embeddable.

---

## 坑 #2: `No model hoster is available`

**Symptom**:
```
[33mNo model hoster is available! Please check your network connection to one of the following
model hoster: HuggingFace (https://huggingface.co), ModelScope (https://modelscope.cn),
AIStudio (https://aistudio.baidu.com), or BOS (https://paddle-model-ecology.bj.bcebos.com).
```

**Root cause**:
PaddlePaddle/PaddleX tries HuggingFace first with a 1-second timeout. In networks
where HF is blocked (very common in China), this fails fast but the code then
also fails the other hosts in some cases. Sometimes the timeout chain fails entirely.

**Fix**:
Set the model source env var **and** disable the connectivity check.

```python
import os
os.environ['PADDLE_PDX_MODEL_SOURCE'] = 'modelscope'  # or 'aistudio' or 'bos'
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'true'
```

**Do this BEFORE importing paddleocr**.

**Why modelscope**:
- HuggingFace: blocked in many networks
- ModelScope: works in most networks, has all OCR models
- AIStudio: requires Baidu login
- BOS: Baidu internal, sometimes accessible

**Detection**: if you see "No model hoster is available" or "Connecting to huggingface" hanging, set these env vars.

---

## 坑 #3: `ConvertPirAttribute2RuntimeAttribute not support`

**Symptom**:
```
NotImplementedError: (Unimplemented) ConvertPirAttribute2RuntimeAttribute not support
[pir::ArrayAttribute<pir::DoubleAttribute>]
(at ../paddle/fluid/framework/new_executor/instruction/onednn/onednn_instruction.cc:118)
```

**Root cause**:
PaddlePaddle 3.3.1 has a bug in its oneDNN integration on Windows where the new
PIR (Paddle Intermediate Representation) compiler cannot convert
`ArrayAttribute<DoubleAttribute>` to runtime attributes. This breaks ALL inference,
not just OCR.

**Fix**:
Downgrade to PaddlePaddle 3.2.2.

```bash
uv pip install --python .venv/Scripts/python.exe paddlepaddle==3.2.2
```

**Detection**: any `NotImplementedError` mentioning `pir::ArrayAttribute` or `onednn_instruction.cc`.

**Also note**: setting `FLAGS_use_mkldnn=0` does NOT fix this. The error is in
the model's static graph compilation, which happens at load time, not at runtime.

---

## 坑 #4: `gbk codec can't encode character`

**Symptom**:
```
UnicodeEncodeError: 'gbk' codec can't encode character '✓' in position 2: illegal multibyte sequence
```

**Root cause**:
Windows console defaults to GBK encoding. Python tries to print UTF-8 characters
(emoji, Chinese checkmarks, etc.) and fails.

**Fix**:
Two options:

A. Set env var (preferred):
```bash
export PYTHONIOENCODING=utf-8  # bash
$env:PYTHONIOENCODING = "utf-8"  # PowerShell
```

B. Force in script (when calling subprocess):
```python
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
```

**Detection**: any `UnicodeEncodeError` mentioning `gbk`.

---

## 坑 #5: No `cp314` wheel for `paddlepaddle`

**Symptom**:
```
ERROR: Could not find a version that satisfies the requirement paddlepaddle
(from versions: none)
```

**Root cause**:
PaddlePaddle lags Python releases by 3-6 months. As of 2026-07-01, only cp39-cp313
wheels are published. Python 3.14 has no paddlepaddle.

**Fix**:
Pin Python to 3.12 in any venv that will run PaddlePaddle. Do NOT use 3.13 unless
you've verified the wheel exists.

**Detection**: check PyPI for the latest paddlepaddle before assuming a Python version works:
```bash
curl -s https://pypi.org/pypi/paddlepaddle/json | python -c "import json,sys; d=json.load(sys.stdin); print('Latest:', d['info']['version']); print('Python classifiers:', [c for c in d['info']['classifiers'] if 'Python' in c])"
```

---

## 坑 #6: Tables get destroyed in PP-OCRv6_tiny output

**Symptom**:
Multi-column tables come out as vertically stacked cells, losing the
row/column structure.

**Example** (real output from page 71):
```
招标采购
★★★
一次报价
最低价法
综合评分法
★★★★
采购
3家以上
```
The original was an 8-column table. PP-OCRv6_tiny treats each cell as a separate
detection, and the line-merging logic in post-processing stacks them.

**Root cause**:
PP-OCRv6_tiny's text detection treats each cell as an isolated text region. The
detection model wasn't trained for tabular structure.

**Fix** (per the routing rule):
- ≤ 40 tables in the document → render at 4× DPI, read visually, transcribe
- > 40 tables → use `paddleocr pp_structurev3` instead

**pp_structurev3 install** (when needed):
```bash
uv pip install --python .venv/Scripts/python.exe "paddlex[ocr,genai-client]>=3.7.0,<3.8.0"
```

**Usage**:
```python
from paddleocr import PPStructure
engine = PPStructure(show_log=False, use_gpu=False)
result = engine("path/to/page.png")
for region in result:
    if region['type'] == 'table':
        html = region['res']['html']  # table as HTML
```

**Detection**: any tabular content with > 2 columns.

---

## 坑 #7: `medium` model takes 48s/image on laptop

**Symptom**:
PP-OCRv6_medium (34.5M params) takes 48-50 seconds per image on a 13th-gen
Intel i5-13500H, vs 0.81s for tiny. This is 60x slower per page.

**Root cause**:
1. Paddle 3.2.2's oneDNN backend doesn't have optimized AVX-VNNI kernels for
   the medium model's specific operations
2. 13th-gen Intel hybrid architecture (P-cores + E-cores) confuses the thread pool
3. The mobile CPU throttles under sustained load (45W TDP vs Xeon's 240W)

**Fix**:
**Don't use medium on laptops.** Always use tiny (0.81s/image) or small (2.6s/image).

If you need medium accuracy on real production data, the user explicitly forbade
cloud. Two options:
1. Accept tiny accuracy (96.6% is already high for printed Chinese)
2. Sample difficult pages and manually transcribe

**Detection**: any test showing `medium` model > 10s/image on laptop CPU.

---

## Bonus: Other minor issues

### `ccache not found` warning
Paddle prints a warning about ccache. This is harmless. To silence:
```bash
# Install ccache (Windows: choco install ccache)
```

### `pypdfium2` DLL error at import
Caused by missing VC++ runtime. Fix: install Microsoft Visual C++ Redistributable
or use the embeddable Python which has compatible runtime.

### Slow `pip install` of `paddlepaddle`
The wheel is 99 MB. First install takes 30-60s on average networks. Subsequent
installs from cache are instant.

---

## 坑 #8: Corporate firewall (Windows) — can't `git push` over HTTPS

**Symptom** (post-publishing, trying to push a new commit):
```powershell
git push origin main
# hangs forever — TCP handshake to github.com:443 times out
```

**Root cause**:
Company firewall blocks or deep-inspects outbound TCP 443 to `github.com`
specifically, but **SSH port 22 is allowed**. Some corporate environments also
have a Windows Root CA store that's mostly empty, causing `schannel`-based tools
(PowerShell `Invoke-WebRequest`, `git` with schannel backend, anything using
the Windows cert store) to fail cert validation even when HTTPS is reachable.

**Reproduce**:
```powershell
Test-NetConnection github.com -Port 443   # may time out
ssh -T git@github.com                     # works
```

**Fix (in order of preference):**

1. **Use SSH, not HTTPS, for git remotes.** Set the remote URL once:
   ```bash
   git remote set-url origin git@github.com:USER/REPO.git
   ```
   Make sure you have:
   - An SSH key in `~/.ssh/id_ed25519` (or RSA / ECDSA)
   - The matching public key added at https://github.com/settings/keys
   - An entry in `~/.ssh/config`:
     ```
     Host github.com
       IdentityFile ~/.ssh/id_ed25519
       IdentitiesOnly yes
       AddKeysToAgent yes
     ```

2. **For REST API / release tooling** (e.g. `gh` CLI):
   - Download via SSH-clone + build (slow), OR
   - Bypass Windows Root CA by pointing `SSL_CERT_FILE` and `CURL_CA_BUNDLE`
     at Git for Windows' built-in Mozilla bundle:
     ```powershell
     $env:SSL_CERT_FILE  = "C:\Program Files\Git\mingw64\etc\ssl\certs\ca-bundle.crt"
     $env:CURL_CA_BUNDLE = $env:SSL_CERT_FILE
     ```
   - Install `gh` via direct download from
     `https://github.com/cli/cli/releases/download/vX.Y.Z/gh_X.Y.Z_windows_amd64.zip`
     using Python `urllib` (respects `SSL_CERT_FILE`):
     ```python
     import ssl, urllib.request
     ctx = ssl.create_default_context(
         cafile=r"C:\Program Files\Git\mingw64\etc\ssl\certs\ca-bundle.crt")
     urllib.request.urlopen(URL, context=ctx).read()  # out to a file
     ```
   - Then `Expand-Archive` and add to user PATH. `winget install` and `choco
     install gh` both fail in corp networks because their CDNs are also on 443.

3. **One-shot `gh` auth with a Fine-grained PAT** (expiration 90 days, scope
   Administration + Contents + Metadata on all your repos):
   ```powershell
   $env:GH_TOKEN = "github_pat_xx..."
   gh auth login --with-token -h github.com    # stdin or env
   ```
   Note: `gh` reads `$env:GH_TOKEN` directly without storing. When the session
   ends, the token is gone from env and not in any file.

**Pitfall within a pitfall — `certutil -addstore -user Root` for each missing
CA**: this pops a UAC dialog per certificate (≈ 150 moderoot certs in Git's
bundle), and never finishes unattended. **Do not** try this from a script. Use
`Import-Certificate` PowerShell cmdlet or a `.NET X509Store.Add()` snippet
instead — those do NOT prompt.

**Detection script** (run once when first trying to publish):
```powershell
Test-NetConnection github.com  -Port 443
Test-NetConnection github.com  -Port 22   # almost always OK in corp
Test-NetConnection api.github.com -Port 443
certutil -store -user Root      # how many certs do you trust?
```

If only 22 is reachable: SSH-only workflow. If 443 is reachable too: SSH for
git, HTTPS for REST through `gh`.
