# 그래프 기반 설명 가능한 개인 맞춤형 도서 추천 시스템

> 커뮤니티형 독서 기록 플랫폼 **THIP(띱)** 의 개인화 도서 추천 시스템
> 이 저장소에는 그중 **그래프 기반 도서 추천과 추천 이유 생성 파이프라인**의 소스코드가 들어 있습니다.

| 항목 | 내용 |
|---|---|
| 교과목명 | 졸업프로젝트2(종합설계) |
| 연도 및 학기 | 2026년 2학기 (2026-2) |
| 팀명 | 알파카 |
| 팀원 | 김예은, 손원희, 강희진, 김희용 |
| 시연 영상 | https://youtube.com/shorts/X4IPLZ6ZVio |
| 서비스 도메인 | https://thip.co.kr |
| 수상 | FUTURE X CAPSTONE DESIGN CHALLENGE 2026 최우수상 |

[![시연 영상](https://img.youtube.com/vi/X4IPLZ6ZVio/0.jpg)](https://youtube.com/shorts/X4IPLZ6ZVio)

---

## 목차

1. [프로젝트 소개](#1-프로젝트-소개)
2. [주요 기능](#2-주요-기능)
3. [시스템 구성 및 기술 스택](#3-시스템-구성-및-기술-스택)
4. [팀원 및 역할](#4-팀원-및-역할)
5. [추천 파이프라인](#5-추천-파이프라인)
6. [실험 결과](#6-실험-결과)
7. [참고 문헌](#7-참고-문헌)

---

## 1. 프로젝트 소개

### 배경

THIP(띱)은 독서를 결과물이 아닌 **읽는 과정 자체**를 기록하고 공유하는 커뮤니티형 독서 기록 플랫폼입니다.
사용자는 책을 다 읽지 않아도 페이지 단위로 감상을 남길 수 있고, 피드와 모임방(독서방)에서 다른 사용자와 소통합니다.

### 문제 정의

- **실제 운영 데이터(GA, 출시 후 1개월)** 를 보면 사용자는 피드·모임 탭을 둘러보지만, 도서 선택이나 모임 참여 같은 구체적인 행동으로 잘 이어지지 않습니다. 검색 기능 사용 비율이 낮고 메인 페이지 체류 시간도 짧습니다.
- 즉, 초기 사용자가 **무엇을 골라야 할지 정하지 못한 채 탐색 단계에 머무르거나 이탈**합니다.
- 기존 독서 플랫폼의 추천은 인기 도서·카테고리 중심이어서, 읽는 흐름·감상·취향 변화 같은 **독서 맥락**을 반영하지 못합니다.

| 기존 추천의 한계 | 내용 |
|---|---|
| 개인화 추천 부재 | 인기·카테고리 중심 추천으로 사용자 맥락 반영 부족 |
| 탐색 중심 UX | 사용자가 책·모임을 직접 골라야 해 초기 진입장벽 발생 |
| 데이터 활용 단절 | 쌓인 활동 데이터가 추천으로 이어지지 않음 |
| 정적인 추천 | 리스트 기반, 실시간 상호작용 없음 (예: 클릭 수 기반 일일 랭킹, 칭호 기반 추천 글) |

### 해결 방법

사용자의 독서 기록, 감상, 취향(칭호), 활동 데이터(피드 좋아요·저장 등)를 **하나의 그래프로 묶어** 맥락 기반으로 추천합니다.

- **그래프 기반 추천:** 단순 Matrix Factorization이 아니라 유저·책·게시글·독서방 사이의 관계를 따라가며 추천합니다. 데이터가 적고 관계 종류가 많은(sparse & heterogeneous) 서비스 환경에 맞춰, Personalized PageRank(PPR)에 유전 알고리즘(GA)으로 relation별 가중치를 학습하는 방식을 적용했습니다.
- **콘텐츠 기반 보완:** 사용자의 게시글·댓글·독서방 활동 원문으로 LLM이 취향 프로필을 만들고, 이를 책 소개와 비교한 점수를 그래프 추천과 결합(Hybrid)합니다.
- **설명 가능한 추천:** 추천에 이른 그래프 경로와 사용자 프로필을 근거로, 왜 이 책을 추천하는지 이유를 함께 생성합니다.

---

## 2. 주요 기능

| 기능 | 설명 |
|---|---|
| 개인화 도서 추천 | 독서 기록, 칭호, 좋아요·저장 등 활동 데이터를 바탕으로 맞춤 도서 추천 |
| 추천 근거 제시 | 추천한 도서에 대해 왜 추천했는지 근거를 함께 제시 |
| 바로 행동으로 연결 | 추천 결과에서 도서 상세 페이지 이동 / 관심 도서 저장 |
| 그래프 추천 엔진 | 이종 그래프 + PPR + GA 가중치 학습 (이 저장소, [5장](#5-추천-파이프라인)) |

**사용자 흐름:** 맞춤형 추천 결과 확인 → 추천 이유 확인 → 도서 상세 페이지 이동 또는 관심 도서 저장

---

## 3. 시스템 구성 및 기술 스택

| 영역 | 기술 |
|---|---|
| Frontend | TypeScript, React, Vite, TanStack Query, Axios, SSE |
| Backend | Spring Boot 3.5.x (Java 17), FastAPI (Python 3.11+), Gradle, Poetry |
| Database | MySQL, Neo4j, Redis |
| AI | OpenAI GPT-4.1 mini (사용자 프로필·추천 이유 생성), BAAI/bge-m3 (책·프로필 임베딩), RQ-VAE (책 코드북) |
| 추천 파이프라인 | Python 3.11, pandas, NetworkX, PyGAD, scikit-learn, sentence-transformers, PyTorch |
| 인프라 | AWS, CI/CD |

---

## 4. 팀원 및 역할

| 이름 | 파트 | 담당 |
|---|---|---|
| 김예은 | AI | RDB 데이터의 그래프(KG) 변환, LLM 기반 사용자 프로필 생성, PPR·콘텐츠 하이브리드 추천 실험 및 구현, 그래프 경로·프로필 기반 추천 이유 생성 |
| 손원희 | AI | RDB 데이터의 그래프(KG) 변환, GA + PPR 논문(ECIR 2023) 코드 확장, 순차 validation 구현, RQ-VAE 기반 책 코드북 생성 |
| 강희진 | 백엔드 | FastAPI AI 서버 구축 및 Spring 연동, WebSocket 실시간 통신, AWS 배포 환경 구성 등 백엔드 전반 |
| 김희용 | 프론트엔드 | AI 챗봇 UI/UX, SSE 기반 토큰 단위 실시간 응답 챗봇, 추천 결과 시각화 및 인터랙션 최적화 |

---

## 5. 추천 파이프라인

이 저장소는 THIP 추천 시스템 중 **도서 추천 엔진**의 코드입니다. 네 단계로 구성됩니다.

| 단계 | 하는 일 | 핵심 기술 |
|---|---|---|
| ① 그래프 추천 | 유저·책·게시글·독서방 이종 그래프에서 Personalized PageRank(PPR)로 후보를 뽑고, relation별 가중치를 유전 알고리즘(GA)으로 학습 | NetworkX, PyGAD |
| ② 코드북 | 책 제목·소개를 임베딩하고 RQ-VAE로 코드화해, 비슷한 책끼리 코드 노드로 연결 | bge-m3, RQ-VAE |
| ③ 콘텐츠 추천 | 사용자 활동 원문으로 LLM 프로필을 만들고, 프로필과 책 임베딩의 유사도로 점수 계산 | GPT-4.1 mini, bge-m3 |
| ④ 하이브리드 + 추천 이유 | ①과 ③의 순위를 RRF로 결합하고, 그래프 경로·프로필을 근거로 추천 이유 생성 | RRF, GPT-4.1 mini |

### 5.1 전체 흐름

```
DB export ──prepare_our_data──▶ 관계 CSV ─────────────────────────────┐
                                                                      ▼
books.csv ──embed_books──▶ 책 임베딩 ──make_book_codes──▶ 책 코드 ──▶ ① PPR + GA ──┐
                               │                                                  ├─▶ ④ Hybrid (RRF) ─▶ 추천 이유
raw_text/ ──6 → 7 → 8──▶ 프로필 임베딩 ──(책 임베딩과 비교)──▶ ③ 콘텐츠 점수 ─────┘
```

### 5.2 저장소 구조

```
.
├── data/
│   ├── paper/                  # 논문 공개 데이터
│   └── ours/
│       ├── processed/          # 그래프 입력 CSV (관계 14종)
│       └── raw_text/           # 책 소개·게시글·댓글·독서방 원문
├── models/ppr/                 # 학습된 PPR relation 가중치
├── experiments/                # 하이브리드 실험 설정
├── prompts/                    # LLM 프롬프트 (프로필, 추천 이유)
├── third_party/autograph/      # AutoGraph RQ-VAE 코드 (원본 복사)
├── prepare_our_data.py         # DB export → 관계 CSV
├── embed_books.py              # ② 책 임베딩
├── make_book_codes.py          # ② 책 코드 (K-means / RQ-VAE)
├── 1~4_*.py                    # ① 그래프 추천
├── 5_code_val_compare.py       # ② 코드 후보 비교
├── 6~9_*.py                    # ③ 콘텐츠 추천
├── 11~18_*.py                  # ④ 하이브리드, 추천 이유
├── *_lib.py                    # 공통 모듈
└── *_config.json               # 단계별 설정
```

실행 중 생기는 split, 프로필, 점수, 추천 결과는 모두 `outputs/`에 저장되며 저장소에는 포함하지 않습니다.

### 5.3 시작하기

**요구 사항:** Python 3.11, (③·④ 단계) OpenAI API 키

```bash
git clone -b develop/our_data https://github.com/sonwh123/capstone-project.git
cd capstone-project

conda create -n thip-rec python=3.11 -y
conda activate thip-rec
pip install pandas numpy networkx scikit-learn scipy pygad statsmodels tqdm python-dotenv openai \
            sentence-transformers torch torchvision transformers vector-quantize-pytorch

cp .env.example .env          # OPENAI_API_KEY 입력
```

이후 모든 명령은 저장소 루트에서 실행합니다.

**저장소에 없는 입력 만들기** (용량 때문에 제외, 처음 한 번만)

```bash
python embed_books.py                                    # → data/ours/embeddings/books_bge-m3.npz
python make_book_codes.py --method rqvae --k 16 --levels 1   # → data/ours/processed/book_code_bge-m3_rqvae_k16_l1.csv
```

`data/ours/processed/`를 DB에서 새로 만들려면 DB export CSV 10개(`books`, `comments`, `followings`, `post_likes`, `posts`, `room_participants`, `rooms`, `saved_books`, `saved_feeds`, `users`)를 `data/ours/raw/`에 넣고 `python prepare_our_data.py`를 실행합니다.

### 5.4 실행

모든 스크립트는 첫 인자로 config 경로를 받습니다. ③·④ 스크립트는 생략하면 표의 기본 config를 쓰고, ①·② 스크립트는 config 경로를 꼭 넘겨야 합니다.

| 단계 | 스크립트 | config | 출력 |
|---|---|---|---|
| ① split | `1_data_split.py` | 필수 | train / val / test 분할 |
| ① α 탐색 | `2_graph_based_model_tune.py` | 필수 | α별 val MRR@10 |
| ① GA 학습 | `3_directed_graph_weight_optimization.py` | 필수 (+ 두 번째 인자 α) | `genetic_directed.json` |
| ① 평가 | `4_uniform_and_directed_graph_evaluation.py` | 필수 (+ 두 번째 인자 α) | test MRR / HR (Uniform vs GA) |
| ② 코드 비교 | `5_code_val_compare.py` | 필수 | 코드 후보별 val MRR@10 (후보 코드 CSV 6개 필요) |
| ③ 입력 준비 | `6_prepare_contents.py` | `contents_config.json` | split, 시점별 활동 근거, LLM 요청 |
| ③ 프로필 생성 | `7_generate_user_profiles.py` (병렬: `7b_…`) | `contents_config.json` | 사용자 프로필 **(API 사용)** |
| ③ 프로필 임베딩 | `8_embed_user_profiles.py` | `contents_config.json` | 프로필 벡터 |
| ③ 콘텐츠 평가 | `9_contents_evaluation.py` | `contents_config.json` | 콘텐츠 점수, MRR / HR |
| ④ 하이브리드 평가 | `11_hybrid_evaluation.py` | `hybrid_config.json` | 결합 점수, MRR / HR |
| ④ Top-N 출력 | `12_export_hybrid_profiles.py` | `hybrid_config.json` | 제목·소개·프로필 포함 Top-N |
| ④ 이유 근거 준비 | `14_prepare_recommendation_reasons.py` | `recommendation_reasons_config.json` | 경로·프로필·책 정보 |
| ④ 이유 생성 | `15_generate_recommendation_reasons.py` (병렬: `15b_…`) | `recommendation_reasons_config.json` | 추천 이유 **(API 사용)** |
| ④ 점수 표시 | `18_export_recommendation_scores.py` | `recommendation_reasons_config.json` | 0~100 표시 점수 |

```bash
# ③ 콘텐츠 추천
python 6_prepare_contents.py
python 7_generate_user_profiles.py
python 8_embed_user_profiles.py
python 9_contents_evaluation.py --stage test

# ④ 하이브리드 + 추천 이유
python 11_hybrid_evaluation.py experiments/09_union_rrf_80_20.json --stage all
python 12_export_hybrid_profiles.py experiments/09_union_rrf_80_20.json --stage test --top-n 3
python 14_prepare_recommendation_reasons.py --stage test
python 15_generate_recommendation_reasons.py --stage test
```

> ③·④는 이미 학습된 PPR 가중치(`models/ppr/union_code_rqvae16/genetic_directed.json`)를 사용하므로 ①을 다시 돌릴 필요가 없습니다.
> 7·15번은 OpenAI API를 호출합니다. 결과 파일이 이미 있으면 다시 실행하기 전에 확인하세요.

### 5.5 설정 파일

| 파일 | 용도 |
|---|---|
| `contents_config.json` | 그래프 정의(노드 접두어, relation 15종)와 ③ 콘텐츠 설정(LLM, 임베딩 모델, 원문 경로) |
| `hybrid_config.json`, `experiments/*.json` | ④ 결합 방식: PPR·콘텐츠 후보 수, 결합 비율, `rrf` / `minmax` |
| `recommendation_reasons_config.json` | ④ 추천 이유: LLM, 경로 탐색 한도, 문체(해요체, 3개, 20~30자) |

그래프 config의 주요 필드:

| 필드 | 의미 |
|---|---|
| `dataset_dir` / `split_dir` / `result_dir` | 입력 CSV / split 출력 / 결과 출력 폴더 |
| `id_prefixes` | 노드 타입별 ID 접두어 (`user:u`, `book:b`, `code:k` …). 서로 겹치면 안 됨 |
| `label_relation` | 정답으로 쓸 relation (`user_book`: 저장·독서방·피드 작성·좋아요·피드 저장 중 첫 접촉) |
| `sequential_val` | 유저 정답을 하나씩 떼어 val을 여러 번 만듦 (val 42 → 574) |
| `strict_time_split` | 정답 시점 이후의 유저 기록을 그래프에서 제외 |
| `fixed_weights` | 지정한 가중치를 GA 학습에서 빼고 고정 |
| `relations[]` | 엣지 정의: `file`, `source_col`/`source_type`, `target_col`/`target_type`, `time_col`, `weight_key`/`weight_key_back` |

`weight_key`와 `weight_key_back`이 다르면 정·역방향 가중치를 따로 학습합니다. 서로 다른 `weight_key` 하나가 GA 유전자 하나입니다. 코드 relation은 PPR이 나가는 엣지를 정규화하므로 두 키를 같게 둡니다.

---

## 6. 실험 결과

**평가 지표:** MRR@N(정답 순위의 역수 평균), HR@N(상위 N개 안에 정답이 있는 비율). 우리 데이터는 test 정답 62개, 후보 책 236권(랜덤 HR@10 ≈ 0.045)입니다.

### 6.1 논문 재현

| 방법 | MRR@5 | MRR@10 | HR@5 | HR@10 |
|---|---|---|---|---|
| Uniform (논문) | 0.4600 | 0.4735 | 0.6300 | 0.7289 |
| Uniform (재현, α=0.3) | 0.4413 | 0.4535 | 0.6239 | 0.7156 |
| GA (논문) | 0.4907 | 0.5045 | 0.6505 | 0.7520 |
| GA (재현, α=0.3) | 0.4769 | 0.4916 | 0.6330 | 0.7395 |

### 6.2 우리 데이터 (PPR, α=0.8, test 62개)

| 설정 | MRR@3 | MRR@5 | MRR@10 | HR@3 | HR@5 | HR@10 |
|---|---|---|---|---|---|---|
| Uniform | 0.0699 | 0.0772 | 0.0962 | 0.1452 | 0.1774 | 0.3226 |
| GA (val 42개) | 0.1048 | 0.1306 | 0.1456 | 0.1452 | 0.2581 | 0.3871 |
| GA + 순차 val (val 574개) | 0.1344 | 0.1497 | 0.1679 | 0.1935 | 0.2581 | 0.4032 |
| GA + 순차 val + 코드북 (RQ-VAE K=16) | 0.0968 | 0.1226 | 0.1367 | 0.1613 | 0.2742 | 0.3871 |

> test 정답이 62개라 HR 0.016 차이가 한 문제입니다.

---

## 7. 참고 문헌

1. S. B. Bruun et al., "Graph-Based Recommendation for Sparse and Heterogeneous User Interactions," *ECIR*, 2023.
2. AutoGraph, *KDD*, 2025. arXiv:2412.18241 · [코드](https://github.com/LaVieEnRose365/AutoGraph) (`third_party/autograph/`에 원본 복사, [SOURCE.md](third_party/autograph/SOURCE.md))
3. J. Chen et al., "BGE M3-Embedding: Multi-Lingual, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation," 2024.
4. D. Lee et al., "Autoregressive Image Generation using Residual Quantization," *CVPR*, 2022. (RQ-VAE)
5. G. V. Cormack et al., "Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods," *SIGIR*, 2009. (RRF)
