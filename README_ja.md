# PDF OCR Pipeline

> NVIDIA GPU 非搭載のノート PC でも [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)
> **PP-OCRv6_tiny** を 10 分で動かせるようにする、統合インストーラー。
> クラウド不要、GPU 不要、`git clone` から「PDF を OCR する」まで 10 分。

このリポジトリは、インストールスクリプト・3 種類のシェルラッパー・3 階層ルーティングルールと、
**NVIDIA GPU を持たない Windows / Linux ノート PC で PaddleOCR を動かす際に踏んだすべての落とし穴**
をまとめたものです。OCR エンジンとして「より速い」「より正確」という性格のものではなく、
**ノート PC ユーザー向け PaddleOCR の糊（のり）層**です。

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.14-blue)]()
[![PaddleOCR](https://img.shields.io/badge/PaddleOCR-PP--OCRv6__tiny-FFB300)]()

English: [README.md](README.md) | 中文（簡体）: [README_zh.md](README_zh.md) | 한국어: [README_ko.md](README_ko.md)

---

## 実例：英語論文 3 ページ

**入力**：`Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System`
—— 23 ページの arXiv 論文。図・数式・引用を多数含む、密度の高い学術組版。

**コマンド**：

```bash
python scripts/ocr_pdf.py path/to/paper.pdf --pages 1-3 --output out.md
```

**9.7 秒後**（初回モデルロード + 3 ページ OCR）：

```
[*] Model loaded: 1.0s
[*] OCR running...
    [1/3] p001  115 lines  conf=0.964  3.6s
    [2/3] p002  106 lines  conf=0.966  3.1s
    [3/3] p003   94 lines  conf=0.979  3.0s
[OK] OCR done: 9.7s (3.22s/page, 18.6 pages/min)
```

**精度**（PDF の埋め込みテキスト層を PyMuPDF で取得して比較。図主体の p.2 を除く）：

| Page | Lines | Avg conf. | Word recall | Word precision | F1 |
|---|---|---|---|---|---|
| 1 | 115 | 0.964 | 98.3% | 62.0% | 76.0% |
| 2 | 106 | 0.966 | N/A（図・数式主体のため計測不能） | — | — |
| 3 | 94 | 0.979 | 96.5% | 98.8% | 97.7% |

> 正直な注記：p.1 の precision が低く出るのは、PP-OCRv6_tiny が軸ラベル・目盛り数値・図注釈も
> OCR テキストに含める一方、PyMuPDF はこれらを空文字列で返すためです。信用できるのは
> **文字主体ページの 96–98% 単語再現率 (recall)** であって、precision ではありません。

Markdown 出力（p.1 抜粋）：

```markdown
# Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System

Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System
Deployment on Open-Ended Task Streams
Zewen Liu¹, Zhan Shi², Yisi Sang², Bing He², Minhua Lin³, Tianxin Wei⁴
…

Abstract
Auto-harness systems such as A-Evolve, GEPA, and Meta-Harness improve LLM agents
by optimizing prompts, skills, tools, memo-ries, and supporting infrastructure from exe-
cution feedback, but they are typically eval-uated on fixed offline benchmarks. Real de-
ployments instead present open-ended task streams…
```

---

## 10 分クイックスタート（実測）

```bash
# 1) クローン
git clone https://github.com/Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline

# 2) インストール（初回 3〜8 分）
bash install.sh          # Linux / macOS
# .\install.ps1         # Windows PowerShell

# 3) 有効化
source scripts/env.sh    # Linux / macOS
# .\scripts\env.ps1      # Windows PowerShell

# 4) 検証（"All checks passed" が出れば OK）
python scripts/test_environment.py

# 5) 実行
python scripts/ocr_pdf.py path/to/scanned.pdf --output out.md
```

`install.*` の処理内容：

1. Python 3.12.7 を採用（CPython 3.14 は現時点で PaddlePaddle と非互換な箇所あり）
2. `.venv-ocr` に venv を作成
3. **バージョン固定の** PaddlePaddle 3.2.2（**3.3.x は不可** — oneDNN クラッシュ）をインストール
4. PP-OCRv6_tiny + layout モデル（約 600 MB）を事前ダウンロード
5. HuggingFace モデルをローカルにミラー。再インストール時にオフライン対応
6. `env.[ps1|sh]` を scripts と同じ場所に生成

> オフライン / 社内プロキシ環境では [references/PITFALLS.md](references/PITFALLS.md) を参照。
> 環境変数 `SSL_CERT_FILE` と `CURL_CA_BUNDLE` を Git for Windows の
> `mingw64/etc/ssl/certs/ca-bundle.crt` に向けるのが著者の生命線でした。

---

## 3 階層ルーティング（常に適用）

| 文書中の表数 | 方法 | ツール |
|---|---|---|
| ≤ 40 | 高 DPI PNG をレンダリング → 目で読む → 書き起こし | `scripts/render_page.py` |
| > 40 | `paddleocr pp-structurev3` で書式保持、5–10% サンプリング | `scripts/ocr_pdf.py` |
| 手書き / 古典漢文 | 視覚 LLM（Claude vision 等）に委譲 | 外部 |

テキスト PDF（テキスト埋込層を持つもの）は OCR 不要。

---

## 想定ユーザー

- **スキャン PDF**（契約書・レポート・書籍・試験問題）を Markdown 化したい
- **RAG / ナレッジベース / 文書処理**パイプラインで OCR が必要
- **NVIDIA GPU 非搭載のノート PC** でローカル OCR が必要
- PaddlePaddle の wheel、HuggingFace ミラー、`pp_structurev3` の罠と戦い疲れた

強力な GPU デスクトップをお持ちなら、PaddleOCR を直接呼び出してください。

---

## インストール後の使い方

| やりたいこと | コマンド |
|---|---|
| 単一画像を OCR | `python scripts/ocr_image.py image.jpg` |
| PDF 全体を OCR → Markdown | `python scripts/ocr_pdf.py doc.pdf --output out.md` |
| 指定ページのみ OCR | `python scripts/ocr_pdf.py doc.pdf --pages 1-3 -o out.md` |
| 特定ページを PNG 化（表の手動書き起こし用） | `python scripts/render_page.py doc.pdf --page 71 --out p71.png` |
| OCR 済み Markdown を整形 | `python scripts/clean_ocr_md.py out.md -o out.clean.md` |
| 章単位サマリー | `python scripts/summarize_by_chapter.py out.md` |
| 環境チェック | `python scripts/test_environment.py` |

---

## ディレクトリ構成

```
pdf-ocr-pipeline/
├── README.md             # English
├── README_zh.md          # 简体中文
├── README_ja.md          # 日本語（本ファイル）
├── README_ko.md          # 한국어
├── SKILL.md              # Claude Code skill メタデータ
├── LICENSE               # Apache 2.0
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
    ├── PITFALLS.md       # 落とし穴と修正法
    ├── VERSIONS.md       # 固定バージョン一覧（気軽に上げるな）
    └── ROUTING.md        # 詳細決定木
```

---

## ベンチマーク

| 文書 | ページ | 時間 | スループット | 備考 |
|---|---|---|---|---|
| 英語学術論文（図混在） | 3 | 9.7 s | 3.22 s/ページ | i5-13500H、dGPU なし、Win11、Py3.12.7 — **本機実測** |
| 中国語 1 段組み PDF | 132 | ~120 s | 0.91 s/ページ | `CHANGELOG` 記載値、本機では未再測 |
| 表混在中国語 PDF（約 12 表） | 38 | ~55 s | 1.45 s/ページ | 同上 |

> 実機性能は CPU / RAM で変動。PP-OCRv6_tiny は CPU 専用ノート PC 向け：
> i5 / R5 クラスなら 2〜4 s/ページ、M シリーズ Mac で 1 s/ページ前後、
> デスクトップならサブ秒。

---

## クラウド OCR フォールバックを置かない理由

意図的です。**機密要件が厳しい / 回線が不安定**なユーザーを対象としているため、
Mistral OCR / 百度 OCR / Google Document AI へのフォールバックは**フラグも含め一切**
用意していません。クラウド OCR を許容できるなら、おそらく別のリポジトリが向きます。

---

## コントリビュート

[CONTRIBUTING.md](CONTRIBUTING.md) 参照。要点：issue を立てる前に
[references/PITFALLS.md](references/PITFALLS.md) を読んでください —
「バグ」の大半は既に記録済みです。

## ライセンス

Apache 2.0 — [LICENSE](LICENSE) を参照。PaddleOCR / PaddlePaddle
（いずれも Apache 2.0）の上に構築されています。

## メンテナー

[@Reamory](https://github.com/Reamory) — PaddlePaddle / 百度とは無関係です。
