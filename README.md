# 개인 맞춤형 도서 추천을 위한 GraphRAG 멀티 에이전트

> 커뮤니티형 독서 기록 플랫폼 **THIP(띱)** 의 개인화 도서 추천 시스템
> 이 저장소에는 그중 **GA + PPR 그래프 추천 파이프라인**의 소스코드가 들어 있습니다.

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
5. [GA + PPR 추천 파이프라인](#5-ga--ppr-추천-파이프라인)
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
- **멀티 에이전트 구조:** 사용자 프로필 분석 / 지식 그래프(KG) 탐색 및 도서 추천 / 추천 근거를 포함한 응답 생성 / 전체 중재 역할을 분리해 단일 모델보다 정확하고 신뢰할 수 있는 응답을 만듭니다.
- **대화형 챗봇:** 백그라운드 추천이 아니라 챗봇과 대화하며 추천을 받습니다.
  - "요즘 THIP에서 20대가 많이 읽는 책 뭐야?"
  - "내 독서 취향에 맞는 소설 추천해줘"

---

## 2. 주요 기능

| 기능 | 설명 |
|---|---|
| AI 추천 챗봇 | 메인 페이지의 FAB 버튼으로 챗봇 팝업을 열고, 원하는 추천을 자연어로 질문 |
| 개인화 도서·모임 추천 | 독서 기록, 칭호, 좋아요·저장 등 활동 데이터를 바탕으로 맞춤 도서·모임 추천 |
| 추천 근거 제시 | 추천한 도서에 대해 왜 추천했는지 근거를 함께 응답 |
| 실시간 스트리밍 응답 | SSE로 토큰 단위 응답을 실시간 표시 |
| 바로 행동으로 연결 | 추천 결과에서 도서 상세 페이지 이동 / 관심 도서 저장 |
| 그래프 추천 엔진 | 이종 그래프 + PPR + GA 가중치 학습 (이 저장소, [5장](#5-ga--ppr-추천-파이프라인)) |

**사용자 흐름:** 챗봇 팝업 열기 → 질문 입력 → 맞춤형 추천 결과 확인 → 도서 상세 페이지 이동 또는 관심 도서 저장

---

## 3. 시스템 구성 및 기술 스택

| 영역 | 기술 |
|---|---|
| Frontend | TypeScript, React, Vite, TanStack Query, Axios, SSE |
| Backend | Spring Boot 3.5.x (Java 17), FastAPI (Python 3.11+), Gradle, Poetry |
| Database | MySQL, Neo4j, Redis |
| AI | Neo4j, Graphiti (GraphRAG), Qwen2.5 + LoRA 파인튜닝, LangGraph (멀티 에이전트) |
| 추천 파이프라인 | Python 3.11, pandas, NetworkX, PyGAD, scikit-learn, sentence-transformers(BAAI/bge-m3), PyTorch |
| 인프라 | AWS, CI/CD |

---

## 4. 팀원 및 역할

| 이름 | 파트 | 담당 |
|---|---|---|
| 김예은 | AI | RDB의 KG화, 멀티 에이전트 기반 추천 시스템 개발 |
| 손원희 | AI | RDB의 KG화, 멀티 에이전트 기반 추천 시스템 개발 |
| 강희진 | 백엔드 | FastAPI AI 서버 구축 및 Spring 연동, WebSocket 실시간 통신, AWS 배포 환경 구성 등 백엔드 전반 |
| 김희용 | 프론트엔드 | AI 챗봇 UI/UX, SSE 기반 토큰 단위 실시간 응답 챗봇, 추천 결과 시각화 및 인터랙션 최적화 |

---

## 5. GA + PPR 추천 파이프라인

유저·책·게시글 등을 노드로 하는 이종 그래프에서 Personalized PageRank(PPR)로 책을 추천하고, relation별 엣지 가중치를 유전 알고리즘(GA)으로 학습합니다.
ECIR 2023 논문 *Graph-Based Recommendation for Sparse and Heterogeneous User Interactions*의 재현 코드를 우리 서비스(책 추천) 데이터에 맞게 확장한 것입니다.

모든 명령은 이 폴더(`ga_ppr_pipeline/`)에서 실행합니다.

### 5.1 논문 코드에서 바꾼 것

| 변경 | 이유 | 위치 |
|---|---|---|
| config 기반으로 일반화 | 데이터마다 하드코딩하던 컬럼·relation 이름을 JSON으로 분리 | `graph_lib.py`, `*_config.json` |
| 정답을 5개 채널로 확대 (`user_book`) | 저장만 쓰면 val 11개 / test 19개뿐 | `prepare_our_data.py --channels` |
| 순차 val (`sequential_val`) | 유저의 정답을 하나씩 떼어 val을 여러 번 만듦 (val 42개 → 574개) | config, `graph_lib.py` |
| 책 코드 노드 | 정답 책이 train 그래프에서 사라져 PPR이 맞힐 수 없는 문제를 완화 | `embed_books.py`, `make_book_codes.py` |
| 임베딩은 제목+설명만 | bge-m3 사용. 저자·출판사는 임베딩에 넣지 않고 별도 relation으로 유지 | `embed_books.py` |
| 가중치 고정 (`fixed_weights`) | 지정한 가중치를 GA가 학습하지 않고 고정 | `graph_lib.py` |

### 5.2 전체 흐름

```
책 제목+설명 ─embed_books─▶ 임베딩 ─make_book_codes─▶ 책별 코드 CSV ──┐
DB export ──prepare_our_data──▶ processed CSV ────────────────────────┤
                                                                      ▼
                  config ─▶ 1 split ─▶ 2 α 탐색 ─▶ 3 GA 가중치 학습 ─▶ 4 test 평가
```

### 5.3 용어 (이 코드에서만 쓰는 것)

- **순차 val:** 유저의 정답을 하나씩 떼어 가며 만드는 val. fold마다 그래프를 다시 만듭니다.
- **코드 노드:** 같은 코드를 가진 책끼리 이어 주는 노드(접두어 `k`). 길이 = 레벨 수, K = 레벨당 코드 수.
- **유전자:** 서로 다른 `weight_key` 하나. 정·역방향 키가 다르면 directed, 같으면 undirected.
- **`strict_time_split`:** 정답 시점 이후의 기록을 모두 제외합니다.
- **`fixed_weights`:** 지정한 가중치를 GA가 학습하지 않고 값을 고정합니다.

### 5.4 빠른 실행

```bash
conda activate ga_ppr

# 논문 데이터 (원본 재현)
python 1_data_split.py dataset_config.json
python 2_graph_based_model_tune.py dataset_config.json              # α별 val MRR@10, 가장 높은 값 선택
python 3_directed_graph_weight_optimization.py dataset_config.json 0.3
python 4_uniform_and_directed_graph_evaluation.py dataset_config.json 0.3

# 우리 데이터 (α=0.8)
python 1_data_split.py our_data_union_code_rqvae16_seq_config.json
python 3_directed_graph_weight_optimization.py our_data_union_code_rqvae16_seq_config.json 0.8
python 4_uniform_and_directed_graph_evaluation.py our_data_union_code_rqvae16_seq_config.json 0.8
```

| 단계 | 입력 | 출력 |
|---|---|---|
| 1 `1_data_split.py` | `dataset_dir`의 CSV | `split_dir`의 train/val/test pickle |
| 2 `2_graph_based_model_tune.py` | split | α별 val MRR@10 |
| 3 `3_directed_graph_weight_optimization.py` | split, α | `result_dir/genetic_directed.json` (가중치) |
| 4 `4_uniform_and_directed_graph_evaluation.py` | split, 가중치, α | test MRR/HR@3·5·10 (Uniform vs GA) |

### 5.5 저장소 구성

**들어 있는 것**
- `data/paper/` 논문 데이터, `data/ours/processed/` 우리 데이터(CSV 14개 + 코드 파일 4개), `data/ours/embeddings/books_bge-m3.npz`
- config 6개, 코드 GA 결과 4개(`outputs/`), `third_party/autograph/`(AutoGraph `quantization.py`, `utils.py` 원본 복사, 출처 `SOURCE.md`)

**없는 것:** `raw/`(DB export 원본), `raw_text/`, 나머지 코드 조합, `split` 폴더(1단계가 만듭니다).
`processed/`를 다시 만들 때만 `data/ours/raw/`에 DB export CSV 10개(`books`, `comments`, `followings`, `post_likes`, `posts`, `room_participants`, `rooms`, `saved_books`, `saved_feeds`, `users`)를 넣고 `python prepare_our_data.py`를 실행하세요.

| config | 데이터 | 정답 | relation | 유전자 | 설명 |
|---|---|---|---|---|---|
| `dataset_config.json` | `data/paper/dataset` | `courses_follow` | 10 | 20 | 논문 재현 (α=0.3) |
| `dataset_ablation_config.json` | `data/paper/dataset` | `courses_follow` | 8 | 16 | `general_sources` 계열 2개 제외 (α=0.4) |
| `our_data_union_code_rqvae16_seq_config.json` | `data/ours/processed` | `user_book` | 15 | 29 | RQ-VAE 코드, K=16, 길이 1 |
| `our_data_union_code_kmeans8_seq_config.json` | `data/ours/processed` | `user_book` | 15 | 29 | K-means 코드, K=8, 길이 1 |
| `our_data_union_code_rqvae16_l2_seq_config.json` | `data/ours/processed` | `user_book` | 16 | 30 | RQ-VAE 코드, K=16, 길이 2 |
| `our_data_union_code_kmeans8_l2_seq_config.json` | `data/ours/processed` | `user_book` | 16 | 30 | K-means 코드, K=8, 길이 2 |

우리 데이터 config 4개는 공통으로 순차 val, `strict_time_split`, 정·역방향 가중치 별도 학습이고 코드 가중치도 GA가 학습합니다. 코드 파일은 `book_code_bge-m3_<방식>_k<K>_l<길이>.csv`입니다. `split_dir`가 4개 모두 같으므로 한 번에 하나씩 실행하세요.

### 5.6 코드 구조

| 파일 | 역할 |
|---|---|
| `graph_lib.py` | 공용 라이브러리. `prepare_and_split`(split), `build_graph`(그래프 생성), `RecommendationEngine`(PPR 추천), `validation_mrr`(GA 적합도), `_gene_keys`(유전자 목록) |
| `1`~`4_*.py` | 위 단계별 실행 스크립트 (config 경로를 첫 인자로 받음) |
| `prepare_our_data.py` | DB export → `processed/` CSV |
| `embed_books.py`, `make_book_codes.py` | 책 임베딩, 코드 생성 (K-means / RQ-VAE) |
| `5_code_val_compare.py` | 코드 후보별 val 비교 (GA·test 없음) |
| `check_our_data.py` | 가짜 DB 자체 점검 |
| `viz/build_viz.py` | PPR 추천 경로와 GA 가중치 변화를 보는 HTML 생성 |

### 5.7 그래프 구조 (우리 데이터)

**노드 8종 (+ 코드):** `user`, `book`, `post`, `comment`, `room`, `author`, `publisher`, `alias`(칭호), `code`

**엣지 14종 (+ 코드)**

| # | relation | 의미 | 엣지 수 | 시간 컷 |
|---|---|---|---|---|
| 1 | `user_follow` | 유저가 유저를 팔로우 | 281 | O |
| 2 | `user_alias` | 유저의 칭호 | 327 | - |
| 3 | `user_book` | 유저가 책을 처음 접촉 (**정답 라벨**) | 392 | O |
| 4 | `user_post` | 유저가 포스트 작성 | 237 | O |
| 5 | `post_book` | 포스트가 다루는 책 | 128 | - |
| 6 | `post_room` | 포스트가 속한 독서방 | 109 | - |
| 7 | `room_book` | 독서방이 읽는 책 | 149 | - |
| 8 | `user_room` | 유저가 독서방 참여 (진행률 `progress` 가중치) | 252 | O |
| 9 | `user_comment` | 유저가 댓글 작성 | 148 | O |
| 10 | `comment_post` | 댓글이 달린 포스트 | 148 | - |
| 11 | `user_post_like` | 유저가 포스트에 좋아요 | 487 | O |
| 12 | `user_saved_feed` | 유저가 피드 저장 | 72 | O |
| 13 | `book_author` | 책의 저자 (공저는 `^`로 구분) | 266 | - |
| 14 | `book_publisher` | 책의 출판사 | 236 | - |
| + | `code_*` | 책 → 임베딩 코드 (K-means / RQ-VAE) | - | - |

**`label_relation` 선택**
- `saved_books`: 책 저장만 정답
- `user_book`: 5개 채널(저장, 독서방 참여, 피드 작성, 피드 좋아요, 피드 저장)의 가장 이른 접촉이 정답. `prepare_our_data.py --channels`로 채널을 고릅니다.

**train / val / test 분리:** 각 유저의 정답 타임라인에서 마지막을 test, 그 직전을 val, 나머지를 train으로 씁니다. 정답 시점 이후의 다른 행동(좋아요, 댓글 등)도 같은 기준으로 잘라냅니다. GA 학습 그래프는 train만으로 만들고, 최종 test 때는 val 기록까지 그래프에 넣습니다.

### 5.8 config 설명

최상위 필드:

| 필드 | 의미 |
|---|---|
| `dataset_name` | 식별용 이름 |
| `dataset_dir` / `split_dir` / `result_dir` | 입력 CSV 폴더 / split 출력 / GA·평가 출력. 실험마다 `split_dir`, `result_dir`를 분리하세요. |
| `id_prefixes` | 노드 타입 → ID 접두어. 새 타입을 쓰면 한 줄 추가해야 하고, 접두어끼리 겹치면 안 됩니다. 우리 데이터: `user:u, book:b, post:p, comment:m, room:r, author:a, publisher:h, alias:l`, 코드는 `code:k`. |
| `label_relation` | 추천 타겟 relation의 `name`. 이 relation만 val/test 정답으로 분리됩니다. |
| `excluded_users` | 그래프에서 뺄 유저 (접두어 포함 ID) |
| `keep_unlabeled_users` | `true`: 정답이 없는 유저의 기록도 그래프에 둡니다. |
| `strict_time_split` | `true`(권장): 정답 시점 이후의 기록을 제외합니다. |
| `sequential_val` | `true`: 유저의 정답을 하나씩 떼어 가며 val을 여러 번 만듭니다. `false`: 기존 방식. |
| `fixed_weights` | `{weight_key: 값}`: 해당 가중치를 GA 탐색에서 빼고 고정합니다. |
| `relations` | 엣지 타입 목록 (아래) |

`relations` 항목 하나 (코드 relation 예시):

```json
{
  "name": "code_rqvae_k16_l1_1",
  "file": "book_code_bge-m3_rqvae_k16_l1.csv",
  "source_col": "book_id",   "source_type": "book",
  "target_col": "code_l1",   "target_type": "code",
  "time_col": "created_at",
  "extra_weight_col": "rating",
  "weight_key": "W_CODE_RQVAE_K16_L1_1",
  "weight_key_back": "W_CODE_RQVAE_K16_L1_1"
}
```

| 필드 | 의미 |
|---|---|
| `name` | relation 식별자. split pickle 파일 이름과 `label_relation`이 이 값을 씁니다. |
| `file` | `dataset_dir` 안의 CSV |
| `source_col`/`source_type`, `target_col`/`target_type` | 엣지의 시작·끝 컬럼과 노드 타입(`id_prefixes`에 등록돼 있어야 함) |
| `time_col` (선택) | split 기준 시간 컬럼. 없으면 split 없이 모든 곳에 유지됩니다(코드 relation은 없음). |
| `extra_weight_col` (선택) | 있으면 "가중치 × 이 컬럼 값"으로 엣지 가중치를 계산합니다(예: 평점). |
| `weight_key` / `weight_key_back` | GA가 찾는 정방향 / 역방향 가중치 이름 |

**규칙**
- `label_relation`은 `relations` 안에 있는 `name`이어야 합니다.
- `source_type`/`target_type`은 `id_prefixes`에 등록돼 있어야 합니다.
- **GA 유전자 = 서로 다른 `weight_key` 하나.** `weight_key`와 `weight_key_back`이 다르면 정·역방향을 따로 학습(directed), 같으면 한 유전자로 묶습니다(undirected). 일부만 같으면 hybrid입니다. 같은 키를 쓰는 relation은 유전자를 공유합니다.
- 코드→책 방향 가중치는 PPR이 나가는 엣지를 정규화하므로 영향이 없습니다. 그래서 코드 relation은 `weight_key`와 `weight_key_back`을 같은 값으로 씁니다.
- 코드 relation을 하나 추가하면 유전자가 1개 늘어납니다(예: 28 → 29).

### 5.9 코드 만들기

```bash
python embed_books.py                                          # BAAI/bge-m3, 제목+설명
python make_book_codes.py --method kmeans --k 8 --levels 1     # residual K-means
python make_book_codes.py --method rqvae  --k 16 --levels 1    # DNN residual quantization
python 5_code_val_compare.py our_data_union_code_rqvae16_seq_config.json
```

만든 코드 CSV를 쓰려면 config의 `relations`에 코드 relation을 추가하고 `id_prefixes`에 `"code": "k"`를 넣습니다.

### 5.10 환경

```bash
# 1~4단계
conda create -n ga_ppr python=3.11 -y && conda activate ga_ppr
pip install pandas numpy networkx scikit-learn joblib scipy pygad statsmodels matplotlib

# 임베딩·코드 생성 (별도 환경 권장, 버전은 고정하지 않음)
pip install sentence-transformers torch torchvision transformers vector-quantize-pytorch tqdm scikit-learn
```

---

## 6. 실험 결과

### 평가 지표

- **MRR@N (Mean Reciprocal Rank):** 정답이 추천 상위 N개 중 몇 번째에 있는지의 역수(1위 = 1, 2위 = 0.5, …)를 유저 평균한 값. N개 안에 없으면 0. → *정답을 얼마나 위에 올렸는가*
- **HR@N (Hit Rate):** 정답이 추천 상위 N개 안에 들어 있는 유저의 비율. → *맞혔는가*
- **Uniform Graph:** 모든 relation의 엣지 가중치를 1로 두고 PPR을 돌린 기준선
- **GA-optimized:** GA로 relation별 정·역방향 가중치를 val MRR@10이 높아지도록 학습한 뒤 같은 PPR을 돌린 결과

### 결과

| 방법 | 설정 | MRR@3 | MRR@5 | MRR@10 | HR@3 | HR@5 | HR@10 |
|---|---|---|---|---|---|---|---|
| Uniform | 논문 성능 (참고) | - | 0.4600 | 0.4735 | - | 0.6300 | 0.7289 |
| Uniform | 재현 (α=0.3) | 0.4190 | 0.4413 | 0.4535 | 0.5266 | 0.6239 | 0.7156 |
| Uniform | 테이블 2개 제거 (α=0.4) | 0.4398 | 0.4568 | 0.4707 | 0.5394 | 0.6110 | 0.7156 |
| Uniform | 우리 데이터 A: 저장만 (α=0.8) | 0.2193 | 0.2298 | 0.2298 | 0.3158 | 0.3684 | 0.3684 |
| Uniform | 우리 데이터 B: 5개 채널 (α=0.8) | 0.0699 | 0.0772 | 0.0962 | 0.1452 | 0.1774 | 0.3226 |
| GA | 논문 성능 (참고) | - | 0.4907 | 0.5045 | - | 0.6505 | 0.7520 |
| GA | 재현 (α=0.3) | 0.4599 | 0.4769 | 0.4916 | 0.5596 | 0.6330 | 0.7395 |
| GA | 테이블 2개 제거 (α=0.4) | 0.4584 | 0.4768 | 0.4904 | 0.5596 | 0.6385 | 0.7376 |
| GA | 우리 데이터 A (유전자 28개) | 0.1667 | 0.1798 | 0.1932 | 0.2632 | 0.3158 | **0.4211** |
| GA | 우리 데이터 B (유전자 28개) | 0.1048 | 0.1306 | 0.1456 | 0.1452 | 0.2581 | **0.3871** |
| GA | 우리 데이터 A (유전자 14개, 대칭) | 0.1316 | 0.1711 | 0.1861 | 0.1579 | 0.3158 | 0.4211 |
| GA | 우리 데이터 A (유전자 19개, hybrid) | 0.1316 | 0.1553 | 0.1794 | 0.1579 | 0.2632 | 0.4211 |
| GA | 우리 데이터 B (유전자 14개, 대칭) | 0.1022 | 0.1215 | 0.1431 | 0.1613 | 0.2419 | 0.4032 |
| GA | 우리 데이터 B (유전자 19개, hybrid) | 0.1129 | 0.1202 | 0.1418 | 0.1613 | 0.1935 | 0.3710 |

### 평가셋 규모와 랜덤 기준

| 설정 | test 정답 수 | val 수 | 후보 노드 수 | 랜덤 HR@10 | 랜덤 HR@3 |
|---|---|---|---|---|---|
| 논문 재현 (원본 코스) | 545 | 413 | 330 | 0.031 | 0.009 |
| 우리 데이터 A (저장만) | 19 | 11 | 236 | 0.043 | 0.013 |
| 우리 데이터 B (5개 채널) | 62 | 42 | 236 | 0.045 | 0.013 |

### 분석

- 논문 데이터에서 **GA-optimized가 Uniform보다 모든 지표에서 높아**, relation별 가중치를 학습하는 효과를 재현했습니다. `general_sources` 계열 테이블 2개를 빼도 성능은 비슷했습니다.
- 우리 데이터에서도 GA 학습 후 HR@10이 A는 0.37 → 0.42, B는 0.32 → 0.39로 올랐고, 랜덤 기준(약 0.04)보다 9~10배 높습니다.
- 서비스 초기 데이터라 정답 수가 적어(A: test 19개) 지표가 흔들리기 쉽습니다. 이를 줄이기 위해 정답을 5개 채널로 넓히고(B), 순차 val(val 42개 → 574개)과 책 임베딩 코드 노드를 추가했습니다.

---

## 7. 참고 문헌

- *Graph-Based Recommendation for Sparse and Heterogeneous User Interactions*, ECIR 2023.
- AutoGraph — `third_party/autograph/` (`quantization.py`, `utils.py` 원본 복사, 출처는 `SOURCE.md`)
- BAAI/bge-m3 임베딩 모델
