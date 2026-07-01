# PDF OCR Pipeline

> NVIDIA GPU가 없는 노트북에서도 [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)
> **PP-OCRv6_tiny**를 10분 안에 설치·실행할 수 있도록 만든 올인원 인스톨러.
> 클라우드 불필요, GPU 불필요. `git clone`부터 "PDF 한 장 OCR"까지 10분.

이 저장소는 설치 스크립트, 셸 래퍼 3종, 3단계 라우팅 규칙, 그리고
**NVIDIA GPU가 없는 Windows / Linux 노트북에서 PaddleOCR을 굴리기 위해 부딪힌
모든 함정**을 묶어 둔 것입니다. 더 빠르거나 더 정확한 OCR 엔진이 아니라,
**PaddleOCR의 "노트북 친화" 접착층**입니다.

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.14-blue)]()
[![PaddleOCR](https://img.shields.io/badge/PaddleOCR-PP--OCRv6__tiny-FFB300)]()

English: [README.md](README.md) | 简体中文: [README_zh.md](README_zh.md) | 日本語: [README_ja.md](README_ja.md)

---

## 실측 사례: 영어 학술 논문 3페이지

**입력**: `Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System`
—— 23페이지 arXiv 논문. 학술 조판 + 내장 그림·수식·인용 다수.

**명령**:

```bash
python scripts/ocr_pdf.py path/to/paper.pdf --pages 1-3 --output out.md
```

**9.7초 후** (모델 1회 로딩 + 3페이지 OCR):

```
[*] Model loaded: 1.0s
[*] OCR running...
    [1/3] p001  115 lines  conf=0.964  3.6s
    [2/3] p002  106 lines  conf=0.966  3.1s
    [3/3] p003   94 lines  conf=0.979  3.0s
[OK] OCR done: 9.7s (3.22s/page, 18.6 pages/min)
```

**정확도** (PDF 내장 텍스트 레이어를 PyMuPDF로 추출하여 비교; 그림 위주 p.2 제외):

| Page | Lines | Avg conf. | Word recall | Word precision | F1 |
|---|---|---|---|---|---|
| 1 | 115 | 0.964 | 98.3% | 62.0% | 76.0% |
| 2 | 106 | 0.966 | N/A (그림·수식 위주) | — | — |
| 3 | 94 | 0.979 | 96.5% | 98.8% | 97.7% |

> 정직한 메모: p.1의 precision이 낮은 이유는 PP-OCRv6_tiny가 축 라벨·눈금 숫자·그림 주석도
> OCR 결과에 포함시키는 반면, PyMuPDF는 그것들을 빈 문자열로 반환하기 때문입니다.
> 신뢰할 만한 수치는 **텍스트 위주 페이지의 96–98% 단어 재현율 (recall)** 입니다.

Markdown 출력 (p.1 발췌):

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

## 10분 빠른 시작 (실측)

```bash
# 1) 클론
git clone https://github.com/Reamory/pdf-ocr-pipeline.git
cd pdf-ocr-pipeline

# 2) 설치 (1회, 3~8분)
bash install.sh          # Linux / macOS
# .\install.ps1         # Windows PowerShell

# 3) 활성화
source scripts/env.sh    # Linux / macOS
# .\scripts\env.ps1      # Windows PowerShell

# 4) 검증 ("All checks passed" 출력되면 OK)
python scripts/test_environment.py

# 5) 실행
python scripts/ocr_pdf.py path/to/scanned.pdf --output out.md
```

`install.*`이 하는 일:

1. Python 3.12.7을 채택 (CPython 3.14는 현재 PaddlePaddle과 호환성 이슈 있음)
2. `.venv-ocr`에 venv 생성
3. **버전 고정된** PaddlePaddle 3.2.2 설치 (**3.3.x는 금지** — oneDNN 크래시)
4. PP-OCRv6_tiny + layout 모델(약 600MB) 사전 다운로드
5. HuggingFace 모델을 로컬로 미러링 (재설치 시 오프라인 가능)
6. `env.[ps1|sh]`을 scripts 옆에 생성

> 오프라인 / 사내 프록시 환경은 [references/PITFALLS.md](references/PITFALLS.md) 참조.
> 환경변수 `SSL_CERT_FILE`과 `CURL_CA_BUNDLE`을 Git for Windows의
> `mingw64/etc/ssl/certs/ca-bundle.crt`로 가리키는 게 작성자의 살길이었습니다.

---

## 3단계 라우팅 (항상 적용)

| 문서 내 표 수 | 방법 | 도구 |
|---|---|---|
| ≤ 40 | 고해상 PNG 렌더 → 사람이 읽고 옮겨쓰기 | `scripts/render_page.py` |
| > 40 | `paddleocr pp-structurev3`로 서식 유지, 5–10% 샘플링 | `scripts/ocr_pdf.py` |
| 손글씨 / 고문(古典漢文) | 비전 LLM (Claude vision 등)에 위임 | 외부 |

텍스트 PDF(내장 텍스트 레이어) 는 OCR이 필요 없습니다.

---

## 대상 사용자

- **스캔 PDF** (계약서·보고서·책·시험지)를 Markdown으로 바꿔야 함
- **RAG / 지식베이스 / 문서 처리** 파이프라인에서 OCR이 필요
- **NVIDIA GPU가 없는 노트북**에서 로컬 OCR이 필요
- PaddlePaddle wheel, HuggingFace 미러, `pp_structurev3`의 함정과 지쳤음

GPU가 빵빵한 데스크톱이라면, PaddleOCR을 직접 호출하세요.

---

## 설치 후 사용법

| 하고 싶은 것 | 명령 |
|---|---|
| 단일 이미지 OCR | `python scripts/ocr_image.py image.jpg` |
| PDF 전체 OCR → Markdown | `python scripts/ocr_pdf.py doc.pdf --output out.md` |
| 특정 페이지만 OCR | `python scripts/ocr_pdf.py doc.pdf --pages 1-3 -o out.md` |
| 특정 페이지를 PNG로 렌더 (표 수동 옮김용) | `python scripts/render_page.py doc.pdf --page 71 --out p71.png` |
| OCR된 Markdown 정리 | `python scripts/clean_ocr_md.py out.md -o out.clean.md` |
| 챕터별 요약 | `python scripts/summarize_by_chapter.py out.md` |
| 환경 점검 | `python scripts/test_environment.py` |

---

## 디렉터리 구조

```
pdf-ocr-pipeline/
├── README.md             # English
├── README_zh.md          # 简体中文
├── README_ja.md          # 日本語
├── README_ko.md          # 한국어 (본 문서)
├── SKILL.md              # Claude Code skill 메타데이터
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
    ├── PITFALLS.md       # 모든 함정과 해결법
    ├── VERSIONS.md       # 고정 버전 (함부로 올리지 말 것)
    └── ROUTING.md        # 상세 결정 트리
```

---

## 벤치마크

| 문서 | 페이지 | 시간 | 처리량 | 비고 |
|---|---|---|---|---|
| 영어 학술 논문 (그림 혼재) | 3 | 9.7 s | 3.22 s/페이지 | i5-13500H, 외장 GPU 없음, Win11, Py3.12.7 — **본 기기 실측** |
| 중국어 1단 PDF | 132 | ~120 s | 0.91 s/페이지 | `CHANGELOG` 기재값, 본 기기 미재측 |
| 표 혼재 중국어 PDF (약 12개 표) | 38 | ~55 s | 1.45 s/페이지 | 동일 |

> 실측 성능은 CPU/RAM에 따라 다릅니다. PP-OCRv6_tiny는 CPU 전용 노트북용:
> i5 / R5 급은 페이지당 2~4초, M시리즈 Mac은 1초 전후, 데스크톱은 1초 미만.

---

## 클라우드 OCR 폴백을 두지 않는 이유

의도적입니다. **기밀 요구가 강하거나 회선이 불안정한** 사용자를 대상으로 하므로,
Mistral OCR / 바이두 OCR / Google Document AI로의 폴백은 플래그 포함해 일체 두지 않습니다.
클라우드 OCR을 허용한다면, 아마 다른 저장소가 더 맞습니다.

---

## 기여

[CONTRIBUTING.md](CONTRIBUTING.md) 참조. 핵심: 이슈를 열기 전에 먼저
[references/PITFALLS.md](references/PITFALLS.md)를 읽으세요 — "버그"의 대부분은 이미 적혀 있습니다.

## 라이선스

Apache 2.0 — [LICENSE](LICENSE) 참조. PaddleOCR / PaddlePaddle
(둘 다 Apache 2.0) 위에 구축되었습니다.

## 메인테이너

[@Reamory](https://github.com/Reamory) — PaddlePaddle / 바이두와 무관합니다.
