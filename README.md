> 서비스 추천 중심으로 파일을 정리했습니다. 현재 남긴 코드·입력·재생성 순서 및 제거 파일 전체 목록은 [SERVICE_CLEANUP.md](SERVICE_CLEANUP.md)를 참고하세요. 아래 문서는 과거 연구 파이프라인 설명이며 일부 명령·경로는 현재 정리된 구조와 다릅니다. 원본 README는 외부 복구 보관함에 보존했습니다.

# GA + PPR 추천 파이프라인

유저·책·게시글 등을 노드로 하는 이종 그래프에서 Personalized PageRank(PPR)로 책을 추천하고, relation별 엣지 가중치를 유전 알고리즘(GA)으로 학습합니다.
ECIR 2023 논문 *Graph-Based Recommendation for Sparse and Heterogeneous User Interactions*의 재현 코드를 우리 서비스(책 추천) 데이터에 맞게 확장한 것입니다.

모든 명령은 이 폴더(`ga_ppr_pipeline/`)에서 실행합니다.

## 논문 코드에서 바꾼 것

| 변경 | 이유 | 위치 |
|---|---|---|
| config 기반으로 일반화 | 데이터마다 하드코딩하던 컬럼·relation 이름을 JSON으로 분리 | `graph_lib.py`, `*_config.json` |
| 정답을 5개 채널로 확대 (`user_book`) | 저장만 쓰면 val 11개 / test 19개뿐 | `prepare_our_data.py --channels` |
| 순차 val (`sequential_val`) | 유저의 정답을 하나씩 떼어 val을 여러 번 만듦 (val 42개 → 574개) | config, `graph_lib.py` |
| 책 코드 노드 | 정답 책이 train 그래프에서 사라져 PPR이 맞힐 수 없는 문제를 완화 | `embed_books.py`, `make_book_codes.py` |
| 임베딩은 제목+설명만 | bge-m3 사용. 저자·출판사는 임베딩에 넣지 않고 별도 relation으로 유지 | `embed_books.py` |
| 가중치 고정 (`fixed_weights`) | 지정한 가중치를 GA가 학습하지 않고 고정 | `graph_lib.py` |

## 전체 흐름

```
책 제목+설명 ─embed_books─▶ 임베딩 ─make_book_codes─▶ 책별 코드 CSV ──┐
DB export ──prepare_our_data──▶ processed CSV ────────────────────────┤
                                                                      ▼
                  config ─▶ 1 split ─▶ 2 α 탐색 ─▶ 3 GA 가중치 학습 ─▶ 4 test 평가
```

## 용어 (이 코드에서만 쓰는 것)

- **순차 val:** 유저의 정답을 하나씩 떼어 가며 만드는 val. fold마다 그래프를 다시 만듭니다.
- **코드 노드:** 같은 코드를 가진 책끼리 이어 주는 노드(접두어 `k`). 길이 = 레벨 수, K = 레벨당 코드 수.
- **유전자:** 서로 다른 `weight_key` 하나. 정·역방향 키가 다르면 directed, 같으면 undirected.
- **`strict_time_split`:** 정답 시점 이후의 기록을 모두 제외합니다.
- **`fixed_weights`:** 지정한 가중치를 GA가 학습하지 않고 값을 고정합니다.

## 빠른 실행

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

## 저장소 구성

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

## 코드 구조

| 파일 | 역할 |
|---|---|
| `graph_lib.py` | 공용 라이브러리. `prepare_and_split`(split), `build_graph`(그래프 생성), `RecommendationEngine`(PPR 추천), `validation_mrr`(GA 적합도), `_gene_keys`(유전자 목록) |
| `1`~`4_*.py` | 위 단계별 실행 스크립트 (config 경로를 첫 인자로 받음) |
| `prepare_our_data.py` | DB export → `processed/` CSV |
| `embed_books.py`, `make_book_codes.py` | 책 임베딩, 코드 생성 (K-means / RQ-VAE) |
| `5_code_val_compare.py` | 코드 후보별 val 비교 (GA·test 없음) |
| `check_our_data.py` | 가짜 DB 자체 점검 |
| `viz/build_viz.py` | PPR 추천 경로와 GA 가중치 변화를 보는 HTML 생성 |

## config 설명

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

**우리 데이터의 relation (14개 + 코드)**

`user_follow`, `user_alias`, `user_book`(정답), `user_post`, `post_book`, `post_room`, `room_book`, `user_room`, `user_comment`, `comment_post`, `user_post_like`, `user_saved_feed`, `book_author`, `book_publisher` (+ `code_*`)

**`label_relation` 선택**
- `saved_books`: 책 저장만 정답
- `user_book`: 5개 채널(저장, 독서방 참여, 피드 작성, 피드 좋아요, 피드 저장)의 가장 이른 접촉이 정답. `prepare_our_data.py --channels`로 채널을 고릅니다.

## 코드 만들기

```bash
python embed_books.py                                          # BAAI/bge-m3, 제목+설명
python make_book_codes.py --method kmeans --k 8 --levels 1     # residual K-means
python make_book_codes.py --method rqvae  --k 16 --levels 1    # DNN residual quantization
python 5_code_val_compare.py our_data_union_code_rqvae16_seq_config.json
```

만든 코드 CSV를 쓰려면 config의 `relations`에 코드 relation을 추가하고 `id_prefixes`에 `"code": "k"`를 넣습니다.

## 환경

```bash
# 1~4단계
conda create -n ga_ppr python=3.11 -y && conda activate ga_ppr
pip install pandas numpy networkx scikit-learn joblib scipy pygad statsmodels matplotlib

# 임베딩·코드 생성 (별도 환경 권장, 버전은 고정하지 않음)
pip install sentence-transformers torch torchvision transformers vector-quantize-pytorch tqdm scikit-learn
```
