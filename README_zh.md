# PDF OCR Pipeline（中文版）

> 一站式安装包：为**没有 NVIDIA GPU 的笔记本**装好 [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) **PP-OCRv6_tiny**
> ——不上云、不吃 GPU，从 `git clone` 到"OCR 一份 PDF" 10 分钟。

仓库里装的是：安装脚本、Shell 包装器、三档路由规则，和我们为了让 PaddleOCR
在没独显的 Windows / Linux 笔记本上跑起来 **踩过的每一个坑**。
**不是**更快或更好的 OCR 引擎，而是 PaddleOCR 缺失的"笔记本友好"那一层胶水。

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.14-blue)]()
[![PaddleOCR](https://img.shields.io/badge/PaddleOCR-PP--OCRv6__tiny-FFB300)]()

[English](README.md) | **简体中文** | [日本語](README_ja.md) | [한국어](README_ko.md)

---

## 真实样本：英文学术论文 3 页

**输入**：`Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System`
—— 23 页 arXiv 论文，密集学术排版 + 嵌入图表 / 公式 / 引用。

**命令**：

```bash
python scripts/ocr_pdf.py path/to/paper.pdf --pages 1-3 --output out.md
```

**9.7 秒后**（一次性加载模型 + 3 页 OCR）：

```
[*] Model loaded: 1.0s
[*] OCR running...
    [1/3] p001  115 行  conf=0.964  3.6s
    [2/3] p002  106 行  conf=0.966  3.1s
    [3/3] p003   94 行  conf=0.979  3.0s
[OK] OCR done: 9.7s (3.22s/页, 18.6 pages/min)
```

**真实质量数据**（与 PDF 内嵌文本层用 PyMuPDF 比对，剔除页面 2 的纯图表页）：

| 页面 | 行数 | 平均置信度 | 词召回率 | 词精度 | F1 |
|---|---|---|---|---|---|
| 1 | 115 | 0.964 | 98.3% | 62.0% | 76.0% |
| 2 | 106 | 0.966 | N/A | — | — （该页以图+公式为主，比对失真） |
| 3 | 94 | 0.979 | 96.5% | 98.8% | 97.7% |

> 老实说一句：第 1 页 precision 偏低是因为 PP-OCRv6_tiny 把坐标轴标签 / 刻度数字 / 图注
> 都识别进 OCR 文本了，而 PyMuPDF 取不到这些文字。所以**真正能信的是文字密集页的 96–98%
> 词召回率**，不是 precision。

第 1 页 Markdown 输出（节选）：

```markdown
# Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System

Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System
Deployment on Open-Ended Task Streams
Zewen Liu¹, Zhan Shi², Yisi Sang², Bing He², Minhua Lin³, Tianxin Wei⁴
...

Abstract
Auto-harness systems such as A-Evolve, GEPA, and Meta-Harness improve LLM agents
by optimizing prompts, skills, tools, memo-ries, and supporting infrastructure from exe-
cution feedback, but they are typically eval-uated on fixed offline benchmarks. Real de-
ployments instead present open-ended task streams…
```

---

## 10 分钟上手（真实测速）

```bash
# 1) 克隆
git clone https://github.com/Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline

# 2) 安装（一次性 3–8 分钟）
bash install.sh          # Linux / macOS
# .\install.ps1         # Windows PowerShell

# 3) 激活
source scripts/env.sh    # Linux / macOS
# .\scripts\env.ps1      # Windows PowerShell

# 4) 验证（应输出 "All checks passed"）
python scripts/test_environment.py

# 5) 跑
python scripts/ocr_pdf.py /path/to/scanned.pdf --output out.md
```

`install.*` 干的事：

1. 锁 Python 3.12.7（CPython 3.14 + PaddlePaddle 现在有兼容坑）
2. 在 `.venv-ocr` 建 venv
3. 装**锁版本** PaddlePaddle 3.2.2（**别装** 3.3.x —— 有 oneDNN 崩溃）+ PaddleOCR 3.7.x
4. 预下载 PP-OCRv6_tiny + layout 模型（约 600 MB）
5. 把 HuggingFace 模型镜像到本地 cache，重装时可离线
6. 写 `env.[ps1|sh]` 给脚本用

> 离线 / 公司代理？见 [references/PITFALLS.md](references/PITFALLS.md)，
> `SSL_CERT_FILE` + `CURL_CA_BUNDLE` 指向 Git for Windows 的
> `mingw64/etc/ssl/certs/ca-bundle.crt` 是救命一招。

---

## 三档路由（永远按这个来）

| 文档里的表格数 | 方案 | 工具 |
|---|---|---|
| ≤ 40 | 渲染高 DPI PNG → 人工视觉读 + 转写 | `scripts/render_page.py` |
| > 40 | `paddleocr pp-structurev3` 保格式，抽检 5–10% | `scripts/ocr_pdf.py` |
| 手写 / 古籍 | 交视觉大模型（Claude vision） | 外部 |

文本型 PDF（带可选文字层）直接抽，不用 OCR。

---

## 适用人群

- 有**扫描 PDF**（合同、报告、书籍、试卷）要转 Markdown
- 搭 **RAG / 知识库 / 文档处理**需要 OCR
- 在**没有 NVIDIA GPU 的笔记本**上要本地 OCR
- 已经在 PaddlePaddle wheel / HuggingFace 镜像 / `pp_structurev3` 上折腾够了

如果是有大显卡的台式机，直接调 PaddleOCR 就行。

---

## 装完怎么用

| 我想…… | 跑这条命令 |
|---|---|
| OCR 单张图 | `python scripts/ocr_image.py image.jpg` |
| OCR 整份 PDF 出 Markdown | `python scripts/ocr_pdf.py doc.pdf --output out.md` |
| 只 OCR 指定页 | `python scripts/ocr_pdf.py doc.pdf --pages 1-3 -o out.md` |
| 渲染单页成 PNG（视觉转写） | `python scripts/render_page.py doc.pdf --page 71 --out p71.png` |
| 清理 OCR 出来的 Markdown | `python scripts/clean_ocr_md.py out.md -o out.clean.md` |
| 按章节摘要 | `python scripts/summarize_by_chapter.py out.md` |
| 跑环境自检 | `python scripts/test_environment.py` |

---

## 文件结构

```
pdf-ocr-pipeline/
├── README.md             # 英文
├── README_zh.md          # 中文（本文件）
├── README_ja.md          # 日本語
├── SKILL.md              # Claude Code skill 元数据
├── LICENSE               # Apache 2.0
├── CONTRIBUTING.md
├── CHANGELOG.md
├── install.ps1           # Windows 安装
├── install.sh            # Linux / macOS 安装
├── scripts/
│   ├── ocr_pdf.py
│   ├── ocr_image.py
│   ├── render_page.py
│   ├── clean_ocr_md.py
│   ├── summarize_by_chapter.py
│   ├── test_environment.py
│   ├── env.ps1
│   └── env.sh
└── references/
    ├── PITFALLS.md       # 每个坑和修法
    ├── VERSIONS.md       # 锁定的版本，别随便升
    └── ROUTING.md        # 详细决策树
```

---

## 性能实测

| 文档 | 页数 | 用时 | 吞吐 | 备注 |
|---|---|---|---|---|
| 英文学术论文（含图表） | 3 | 9.7 s | 3.22 s/页 | i5-13500H，无独显，Win11，Py3.12.7 —— **本机实测** |
| 单栏中文 PDF | 132 | ~120 s | 0.91 s/页 | i5-13500H —— `CHANGELOG` 中数据，本机未复跑 |
| 含表格中文 PDF（约 12 表） | 38 | ~55 s | 1.45 s/页 | 同上 |

> 跑出来跟你硬件相关。PP-OCRv6_tiny 定位笔记本 CPU 跑，
> i5 / R5 级大概 2–4 s/页，M 系列 Mac 1 s/页级，台式机亚秒级。

---

## 为什么不接云 OCR

故意。本仓库目标是**保密要求高 / 网络不稳**的用户。
**没有** Mistral OCR / 百度 OCR / Google Document AI 的兜底，一个开关都没留。
如果你允许上云，这个仓库大概率用不上。

---

## 贡献

看 [CONTRIBUTING.md](CONTRIBUTING.md)。一句：开 issue 前先看
[references/PITFALLS.md](references/PITFALLS.md)，八成已经写过了。

## 协议

Apache 2.0 —— 见 [LICENSE](LICENSE)。基于 PaddleOCR / PaddlePaddle
（都 Apache 2.0）构建。

## 维护者

[@Reamory](https://github.com/Reamory)。**非** PaddlePaddle / 百度官方。
