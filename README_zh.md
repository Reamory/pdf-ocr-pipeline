# PDF OCR Pipeline（中文版）

> 本项目是 **PaddleOCR 的笔记本友好启动器**，不是 PaddleOCR 的替代品。
> 如果你想在没有 NVIDIA GPU 的笔记本（i5 / R5 级）上跑 PaddleOCR PP-OCRv6_tiny，
> 10 分钟装好，用本项目。

基于 [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) **PP-OCRv6_tiny** 的本地 PDF /
图像 OCR 流水线。**纯 CPU、不上云、不吃 GPU**，笔记本（i5 级）够用。

简体中文用户从这里开始：[`README.md`](README.md) 是英文版。

---

## 这是什么

在**没有 NVIDIA GPU** 的笔记本上跑 PaddleOCR 是可行的，但开箱即用会被一堆坑挡住：

- oneDNN bug 冷启动崩溃
- HuggingFace 在大陆被墙
- PaddlePaddle 没有 cp314 的 PyPI 官方 wheel
- `pp_structurev3` 表格识别自己有 bug
- i5 笔记本虽然 1 秒/页跑得动，但**装环境就要一天**

`pdf-ocr-pipeline` 把安装脚本、Shell 包装器、三档路由规则和我们踩过的每一个坑都打包好，
新机器 **10 分钟**到 "OCR 一份 PDF"。

CPU 实测：i5-13500H（无独显），132 页中文 PDF **约 2 分钟**，**0.91 秒/页**。

## 适用人群

- 有**扫描 PDF**（合同、报告、书籍、试卷）需要转 Markdown
- 要做 **RAG / 知识库 / 文档处理**需要 OCR
- 在**没有 NVIDIA GPU 的笔记本**上需要本地 OCR
- 已经在 PaddlePaddle wheel / HuggingFace 镜像 / `pp_structurev3` 上被折腾过

如果你是有大显卡的台式机，请直接用 PaddleOCR。

## 三档路由（永远按这个来）

文档的表格数量 ⇒ 选这个方案：

| 表格数 | 方案 | 工具 |
|---|---|---|
| ≤ 40 | 渲染高 DPI PNG，**人工视觉读** + 转写 | `scripts/render_page.py` |
| > 40 | `paddleocr pp_structurev3`，**保格式**，抽检 5–10% | `scripts/ocr_pdf.py` |
| 手写 / 古籍 | 直接用**视觉大模型**（Claude vision / MiniMax-M3） | 外部 |

文本型 PDF（带可选文本层）直接抽取，不需要 OCR。

## 安装

### Windows（PowerShell）

```powershell
irm https://raw.githubusercontent.com/Reamory/pdf-ocr-pipeline/main/install.ps1 | iex
```

或本地：

```powershell
git clone git@github.com:Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline
.\install.ps1
.\scripts\env.ps1
python scripts\test_environment.py
```

### Linux / macOS

```bash
curl -fsSL https://raw.githubusercontent.com/Reamory/pdf-ocr-pipeline/main/install.sh | bash
```

或本地：

```bash
git clone git@github.com:Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline
bash install.sh
source scripts/env.sh
python scripts/test_environment.py
```

`install.*` 干的事：

1. 检查 Python 3.10–3.14（含 cp314）
2. 创建 `.venv-ocr`
3. 锁定 PaddlePaddle / PaddleOCR 版本（见 `references/VERSIONS.md`）
4. 把 HuggingFace 模型镜像到本地 HF 缓存
5. 预下载 PP-OCRv6_tiny + layout 模型
6. 写 `scripts/env.[ps1|sh]` 用于激活 venv

## 快速使用

```bash
# 单张图片 -> TXT + Markdown
python scripts/ocr_image.py path/to/image.jpg

# 整份 PDF -> Markdown（单栏、无表格）
python scripts/ocr_pdf.py path/to/doc.pdf --output out.md

# 渲染指定页（用于视觉转写）
python scripts/render_page.py path/to/doc.pdf --page 71 --out p71.png

# 视觉转写后清理 Markdown
python scripts/clean_ocr_md.py out.md -o out.clean.md
```

## 文件结构

```
pdf-ocr-pipeline/
├── README.md             # 英文（GitHub 入口）
├── README_zh.md          # 本文件
├── SKILL.md              # Claude Code skill 元数据
├── LICENSE
├── CONTRIBUTING.md
├── CHANGELOG.md
├── install.ps1
├── install.sh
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

## 性能实测

i5-13500H，无独显，Windows 11，Python 3.14：

| 文档 | 页数 | 用时 | 吞吐 |
|---|---|---|---|
| 单栏中文 PDF | 132 | ~120 s | 0.91 s/页 |
| 含表格 PDF（约 12 表） | 38 | ~55 s | 1.45 s/页 |
| 单张扫描图 | — | ~0.8 s | — |

## 为什么不接云 OCR

作者本人明确禁止本流程走云 OCR。本仓库**故意**没有 Mistral OCR / 百度 OCR /
Google Document AI 的兜底。如果你允许云，可能本项目不适合你。

## 贡献

看 [`CONTRIBUTING.md`](CONTRIBUTING.md)。一句：开 issue 前先看 `references/PITFALLS.md`，八成已经写过了。

## 协议

Apache 2.0 — 见 [`LICENSE`](LICENSE)。基于 PaddleOCR / PaddlePaddle（Apache 2.0）构建。

## 维护者

[@Reamory](https://github.com/Reamory)。**非** PaddlePaddle / 百度官方。
