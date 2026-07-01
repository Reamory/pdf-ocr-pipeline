# 版本锁定 (VERSIONS)

> **DO NOT upgrade any of these without re-running the full PITFALLS test suite.**
> The pipeline was tested on 2026-07-01 with these exact versions. Upgrading any
> single one can break the chain (see PITFALLS.md items 1, 3, 5, 6, 7).

## PaddlePaddle vs PaddleOCR 关系 (背景必读)

如果你是第一次接触这两个东西,务必先读完这段。两个包是**两层依赖关系**,锁版本时必须一起考虑。

### PaddlePaddle 3.2.2 — 底层深度学习框架

**PaddlePaddle**(飞桨) = 百度自研的深度学习框架,类似 PyTorch / TensorFlow,但起源于中国。

- 作用: 提供 CPU/GPU 张量计算、自动求导、预训练模型生态
- 它**不直接做 OCR**, 是个通用 ML 框架
- 我们装的 `paddlepaddle==3.2.2` 是这个底层框架的 **CPU 版**
- 99 MB wheel, 是整个 pipeline 最大的单一依赖

**为什么锁 3.2.2**:
- 3.3.0 / 3.3.1 在 Windows 上有 oneDNN bug (PITFALLS #3), 所有推理会崩
- 3.2.2 是最后一个**稳定能用的 Windows CPU 版本**

### PaddleOCR 3.7.0 — 上层 OCR 应用包

**PaddleOCR** = 百度基于 PaddlePaddle 做的 **OCR 工具包**, 70k+ stars 那个项目。

- 作用: 把 OCR 这件事打包成 `from paddleocr import PaddleOCR` 就能用
- 内置模型: PP-OCRv6 系列(检测 + 识别)、PP-StructureV3(表格/版面)
- 还提供 `PPStructure`(版面分析)、`PPStructureV3`(表格识别)
- 安装时会自动从 HuggingFace / ModelScope 下载预训练模型 (~170 MB, 缓存在 `~/.paddlex/official_models/`)

**为什么锁 3.7.0**:
- 2026-06-11 发布, 是目前最新稳定版
- 引入了 PP-OCRv6 模型(速度/准确率都比 v5 强很多)
- 与 PaddlePaddle 3.2.2 是经过测试的兼容组合
- 装的是 `paddleocr>=3.7.0,<3.8.0` 范围, 未来 3.7.x 小版本可升

### 两层架构图

```
┌─────────────────────────────────┐
│  你的代码 (scripts/ocr_pdf.py)  │  ← 你写的脚本
├─────────────────────────────────┤
│  PaddleOCR 3.7.0 (应用包)       │  ← OCR 工具包, 包含 PP-OCRv6 模型
│  ├─ PaddleOCR 类                │
│  ├─ PPStructure 类              │
│  └─ 预训练模型 (~170 MB)        │
├─────────────────────────────────┤
│  PaddlePaddle 3.2.2 (底层框架)  │  ← 深度学习计算引擎
│  ├─ CPU/GPU 张量计算            │
│  ├─ 算子库                      │
│  └─ oneDNN 加速                 │
├─────────────────────────────────┤
│  Python 3.12.7                  │  ← 解释器
└─────────────────────────────────┘
```

### 类比理解

把 PaddlePaddle 想成**显卡驱动**, PaddleOCR 想成**游戏**:
- 驱动要装对版本 → PaddlePaddle 3.2.2
- 游戏才能跑起来 → PaddleOCR 3.7.0
- 驱动有 bug (3.3.1), 游戏就跑不起来
- 驱动老 (2.6), 新版游戏不兼容

### 关键兼容关系表

| PaddlePaddle | PaddleOCR 兼容 | 我们用 | 备注 |
|---|---|---|---|
| 3.3.x | 3.7.x+ | ❌ | 3.3.1 在 Windows 有 oneDNN bug |
| **3.2.2** | **3.7.x** | ✅ | **当前组合** |
| 3.1.x | 3.6.x | ❌ | 太老, PP-OCRv6 不支持 |
| 2.6.x | 3.0-3.2 | ❌ | API 大改, paddleocr 装不上 |

**PaddlePaddle 决定 PaddleOCR 能跑哪些版本**。paddleocr 在安装时会自动拉匹配版本的 paddlepaddle, 但必须**手动锁住**到 3.2.2 才不会拉错。

### 升级时务必一起考虑

升级 PaddlePaddle → 必须同时验证 PaddleOCR 兼容性, 重新跑 PITFALLS #3 (oneDNN) 和 #7 (medium 慢)。
升级 PaddleOCR → 必须同时验证 PaddlePaddle 兼容性, 重新跑 PITFALLS #6 (表格) 和 #7。
**不要单独升其中一个**。

## Pinned versions (as of 2026-07-01)

| Package | Version | Why pinned | Upgrade risk |
|---|---|---|---|
| **Python** | 3.12.7+ (≤ 3.12.x) | PaddlePaddle lags; cp314 doesn't exist yet | HIGH — recheck item 5 |
| **paddlepaddle** | 3.2.2 | 3.3.x has oneDNN bug (item 3) | HIGH — recheck item 3 |
| **paddleocr** | 3.7.0 (and `<3.8.0`) | Tested against Paddle 3.2.x; newer may need Paddle 3.3+ | MEDIUM — recheck item 6 |
| **paddlex** | `>=3.7.0,<3.8.0` | Auto-pulled with paddleocr | MEDIUM |
| **PyMuPDF** | 1.28.x | Latest; has Chinese encoding support | LOW |
| **psutil** | ≥ 7.0 | For memory measurement in tests | NONE |
| **paddlex[ocr,genai-client]** | `>=3.7.0,<3.8.0` | Only needed for `pp_structurev3` | MEDIUM |
| **paddlex[ocr-core]** | `>=3.7.0,<3.8.0` | Core OCR deps; auto-pulled | LOW |

## How to verify current latest versions

```bash
# Latest paddlepaddle
curl -s https://pypi.org/pypi/paddlepaddle/json | python -c "import json,sys; d=json.load(sys.stdin); print('Latest:', d['info']['version']); print([c for c in d['info']['classifiers'] if 'Python' in c])"

# Latest paddleocr
curl -s https://pypi.org/pypi/paddleocr/json | python -c "import json,sys; d=json.load(sys.stdin); print('Latest:', d['info']['version'])"

# Available Python versions in paddlepaddle 3.2.2
curl -s https://pypi.org/pypi/paddlepaddle/3.2.2/json | python -c "import json,sys; d=json.load(sys.stdin); print(sorted({u['filename'].split('-')[1] for u in d['urls'] if 'cp3' in u['filename']}))"
```

## Upgrade procedure (when you decide to)

1. Pick the upgrade (e.g., paddlepaddle 3.3.x)
2. Read the changelog: `curl -s https://pypi.org/pypi/paddlepaddle/3.3.0/json | python -c "import json,sys; print(json.load(sys.stdin)['info']['summary'])"`
3. Re-test against PITFALLS items 1, 3, 5 — these are the most likely break points
4. Run a 1-page OCR test and visually verify the output
5. Run a full 132-page test and compare to baseline
6. If anything degrades, downgrade immediately

## Known incompatibilities (DO NOT mix)

- ❌ Python 3.13 + paddlepaddle 3.2.2 (works but not officially tested)
- ❌ Python 3.14 + any paddlepaddle (no wheel)
- ❌ Paddle 3.3.1 + Windows (oneDNN bug)
- ❌ uv-installed Python 3.12 + SSL (broken)
- ❌ PaddlePaddle + Python without pip (use uv pip, not python -m pip in embeddable)
