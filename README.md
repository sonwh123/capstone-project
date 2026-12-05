# GA + PPR 추천 파이프라인

유저·책·게시글 등을 노드로 하는 이종 그래프에서 Personalized PageRank(PPR)로 추천하고, 관계(relation)별 엣지 가중치를 유전 알고리즘(GA)으로 학습합니다. 원본은 ECIR 2023 *Graph-Based Recommendation for Sparse and Heterogeneous User Interactions*입니다. 책 코드 노드는 AutoGraph(arXiv 2412.18241) Stage 1을 차용했습니다.

모든 명령은 이 폴더(`ga_ppr_pipeline/`)에서 실행합니다.

## 1. 준비

**저장소에 들어 있는 것 (다시 만들지 않아도 바로 쓸 수 있음)**

| 항목 | 내용 |
|---|---|
| `data/ours/processed/` | `prepare_our_data.py`로 변환한 CSV 14개(모든 config가 공통으로 사용) + 책 코드 파일 4개 |
| `data/ours/embeddings/books_bge-m3.npz` | 책 제목+설명을 bge-m3로 임베딩한 것. 코드 4개가 모두 이 임베딩에서 나왔고, 코드를 다시 만들 때만 필요합니다. |
| `third_party/autograph/` | AutoGraph의 `quantization.py`, `utils.py`를 원본 그대로 복사한 것. `make_book_codes.py --method rqvae`가 사용합니다. 출처는 `SOURCE.md` 참고. |
| 코드 config 4개 | 아래 표 참고 |
| 코드 GA 결과 4개 | `outputs/<config의 result_dir>/` (가중치 `genetic_directed.json`, GA 기록, 통계 pickle) |
| 논문 데이터와 config | `data/paper/`, `dataset_config.json`, `dataset_ablation_config.json` |

**저장소에 있는 config 6개**

| config | 데이터 | 정답 (`label_relation`) | relation 수 | 유전자 수 | 설명 |
|---|---|---|---|---|---|
| `dataset_config.json` | `data/paper/dataset` | `courses_follow` | 10 | 20 | 논문 재현 (α=0.3) |
| `dataset_ablation_config.json` | `data/paper/dataset` | `courses_follow` | 8 | 16 | `general_sources` 계열 relation 2개를 뺀 ablation (α=0.4) |
| `our_data_union_code_rqvae16_seq_config.json` | `data/ours/processed` | `user_book` | 15 | 29 | 우리 데이터 + RQ-VAE 코드(K=16, 길이 1) |
| `our_data_union_code_kmeans8_seq_config.json` | `data/ours/processed` | `user_book` | 15 | 29 | 우리 데이터 + K-means 코드(K=8, 길이 1) |
| `our_data_union_code_rqvae16_l2_seq_config.json` | `data/ours/processed` | `user_book` | 16 | 30 | 우리 데이터 + RQ-VAE 코드(K=16, 길이 2) |
| `our_data_union_code_kmeans8_l2_seq_config.json` | `data/ours/processed` | `user_book` | 16 | 30 | 우리 데이터 + K-means 코드(K=8, 길이 2) |

- 우리 데이터 config 4개는 모두 `sequential_val: true`, `strict_time_split: true`, `keep_unlabeled_users: true`이고 정·역방향 가중치를 따로 학습(directed)합니다.
- relation에는 저자·출판사(`book_author`, `book_publisher`)와 코드가 모두 들어 있습니다. 코드 relation의 가중치는 GA가 학습합니다(`fixed_weights` 없음).
- `split_dir`는 우리 데이터 4개가 모두 `outputs/our_data_union_seq_codecmp_split`로 같고, `result_dir`만 config마다 다릅니다. 같은 split 폴더에 동시에 쓰지 않도록 한 번에 하나씩 실행하세요.
- 논문 데이터 config 2개의 α(0.3, 0.4)는 2단계 결과에서 고른 값이고, 우리 데이터는 α=0.8로 실행했습니다.

**코드 조합 4개** (모두 저자·출판사 relation + 코드 relation, 정답 `user_book`, 순차 val, α=0.8, 코드 가중치는 GA가 학습)

| config | 코드 파일 | 방식 / 코드북 크기 K / 길이 | 유전자 수 |
|---|---|---|---|
| `our_data_union_code_rqvae16_seq_config.json` | `book_code_bge-m3_rqvae_k16_l1.csv` | RQ-VAE / 16 / 1 | 29 |
| `our_data_union_code_kmeans8_seq_config.json` | `book_code_bge-m3_kmeans_k8_l1.csv` | residual K-means / 8 / 1 | 29 |
| `our_data_union_code_rqvae16_l2_seq_config.json` | `book_code_bge-m3_rqvae_k16_l2.csv` | RQ-VAE / 16 / 2 | 30 |
| `our_data_union_code_kmeans8_l2_seq_config.json` | `book_code_bge-m3_kmeans_k8_l2.csv` | residual K-means / 8 / 2 | 30 |

- 길이 2는 레벨마다 가중치(`..._L2_1`, `..._L2_2`)를 따로 둡니다.
- RQ-VAE는 길이를 바꾸면 처음부터 다시 학습되므로 `rqvae_k16_l2`의 첫 레벨 코드는 `rqvae_k16_l1`과 다릅니다. K-means는 첫 레벨이 같습니다.
- 위 외의 코드 조합(K=4/16/32 등), `ucode_*` 24개 조합, 코드 없는 기준선 config는 포함되지 않습니다. 필요하면 §4, §5를 보고 같은 방식으로 만들면 됩니다.
- `data/ours/raw_text/`(책 본문), 보강 설명 임베딩, `split` 폴더는 포함되지 않습니다. split은 1단계를 돌리면 만들어집니다.

**원본(`raw`) 데이터는 저장소에 없습니다.** `processed/`가 이미 들어 있어서 1~4단계를 돌리는 데는 필요 없습니다. `processed/`를 처음부터 다시 만들 때만 아래처럼 `raw`를 넣으세요.

1. 우리 서비스 DB export CSV 10개를 `data/ours/raw/`에 넣습니다 (원래 테이블·컬럼 이름 그대로).
   `books.csv`, `comments.csv`, `followings.csv`, `post_likes.csv`, `posts.csv`, `room_participants.csv`, `rooms.csv`, `saved_books.csv`, `saved_feeds.csv`, `users.csv`
2. `python prepare_our_data.py`를 실행하면 `data/ours/processed/`의 CSV가 만들어집니다(§3 참고). 코드 파일(`book_code_*.csv`)은 이 스크립트가 아니라 §4의 `make_book_codes.py`가 만듭니다.

**환경**

```bash
# 1~4단계 (PPR + GA)
conda create -n ga_ppr python=3.11 -y
conda activate ga_ppr
pip install pandas numpy networkx scikit-learn joblib scipy pygad statsmodels matplotlib

# 임베딩과 코드 생성(embed_books.py, make_book_codes.py)은 추가로 필요합니다.
#   embed_books.py              : sentence-transformers, torch
#   make_book_codes.py rqvae    : torch, torchvision, transformers, vector-quantize-pytorch, tqdm
#   make_book_codes.py kmeans   : scikit-learn
# (버전은 고정해 두지 않았습니다.)
```

## 2. 파일

| 파일 | 역할 |
|---|---|
| `graph_lib.py` | split, 그래프 생성, PPR, GA 적합도 (공용 라이브러리) |
| `1_data_split.py` | train/val/test 분리 |
| `2_graph_based_model_tune.py` | PPR α 탐색 (가중치 전부 1) |
| `3_directed_graph_weight_optimization.py` | GA로 가중치 학습 |
| `4_uniform_and_directed_graph_evaluation.py` | test 평가 (Uniform vs GA) |
| `5_code_val_compare.py` | 코드 후보 비교 (val만, GA·test 없음) |
| `prepare_our_data.py` | 우리 DB export → 파이프라인용 CSV |
| `embed_books.py` | 책 제목+설명 → 임베딩 |
| `make_book_codes.py` | 임베딩 → 책별 코드 (K-means / RQ-VAE). RQ-VAE는 `third_party/autograph/`를 사용 |
| `third_party/autograph/` | AutoGraph의 `quantization.py`, `utils.py` (원본 그대로, 출처는 `SOURCE.md`) |
| `check_our_data.py` | 가짜 데이터로 하는 자체 점검 |
| `viz/build_viz.py` | PPR 추천 경로와 GA 가중치 변화를 보는 HTML 생성 |

`data/paper/`는 논문 데이터, `data/ours/`는 우리 데이터(`raw/` DB export, `raw_text/` 본문 포함 버전, `processed/` 변환 결과와 코드 CSV, `embeddings/` 임베딩)입니다.

## 3. 실행

모든 단계는 **config JSON 하나**로 움직입니다. 새 데이터나 관계를 쓰려면 코드 수정 없이 config만 고칩니다.

```bash
python 1_data_split.py CONFIG                         # split_dir에 pickle 저장
python 2_graph_based_model_tune.py CONFIG             # α별 val MRR@10 출력 → 가장 높은 α 선택
python 3_directed_graph_weight_optimization.py CONFIG ALPHA   # result_dir에 가중치 저장
python 4_uniform_and_directed_graph_evaluation.py CONFIG ALPHA  # test MRR/HR 출력
```

`ALPHA` 생략 시 0.3입니다. 2단계에서 가장 높았던 값을 넣습니다.

**논문 데이터**

```bash
python 1_data_split.py dataset_config.json
python 2_graph_based_model_tune.py dataset_config.json
python 3_directed_graph_weight_optimization.py dataset_config.json 0.3
python 4_uniform_and_directed_graph_evaluation.py dataset_config.json 0.3
```

**우리 데이터**

```bash
# processed가 이미 들어 있으므로 prepare_our_data.py는 raw를 바꿨을 때만 다시 실행하면 됩니다.
# python prepare_our_data.py        # data/ours/raw → data/ours/processed
python 1_data_split.py our_data_union_code_rqvae16_seq_config.json
python 2_graph_based_model_tune.py our_data_union_code_rqvae16_seq_config.json
python 3_directed_graph_weight_optimization.py our_data_union_code_rqvae16_seq_config.json 0.8
python 4_uniform_and_directed_graph_evaluation.py our_data_union_code_rqvae16_seq_config.json 0.8
```

다른 조합은 config 이름만 바꿔서 같은 순서로 실행합니다. 결과는 config의 `result_dir`에 저장됩니다(같은 이름의 결과가 이미 들어 있으면 덮어씁니다).

`prepare_our_data.py` 옵션: `[raw_dir] [out_dir] --channels saved_books,rooms,feeds,likes,saved_feeds --drop-status inactive`. `--channels`로 정답에 쓸 채널을 고르며, 정답 파일 `user_book.csv`는 채널 전체에서 유저·책별 가장 이른 접촉으로 만들어집니다.

코드를 고친 뒤에는 `python check_our_data.py`로 가짜 DB 점검을 먼저 돌려 보세요.

## 4. 책 코드 만들기

```
책 제목+설명 → embed_books.py → 임베딩(.npz) → make_book_codes.py → 코드 CSV → config에 relation으로 추가
```

```bash
python embed_books.py                                   # BAAI/bge-m3, data/ours/raw_text/books.csv
python embed_books.py --model nlpai-lab/KURE-v1         # 다른 모델
python embed_books.py --input data/ours/raw_text/books_enriched.csv   # 다른 입력

python make_book_codes.py --method kmeans --k 8 --levels 1    # residual K-means
python make_book_codes.py --method rqvae  --k 16 --levels 1   # DNN residual quantization
```

- 임베딩에는 제목+설명만 넣습니다. 저자·출판사는 그래프의 별도 relation(`book_author`, `book_publisher`)입니다.
- 출력: `data/ours/processed/book_code_<임베딩>_<방법>_k<K>_l<길이>.csv` (`book_id, code_l1[, code_l2 ...]`, 값은 `"<레벨>_<코드>"`).
- `make_book_codes.py` 옵션: `--method`(kmeans, rqvae, 필수), `--k`(레벨당 코드 수, 기본 16), `--levels`(코드 길이, 기본 2), `--seed`(기본 42), `--epochs`(rqvae만, 기본 1000), `--embeddings`, `--out-dir`.
- 만든 CSV를 쓰려면 config의 `relations`에 아래 5절의 코드 relation을 추가하고, `id_prefixes`에 `"code": "k"`를 넣습니다.

**코드 후보 비교 (val만)**

```bash
python 5_code_val_compare.py our_data_union_code_rqvae16_seq_config.json   # 기준 config에서 코드 relation만 바꿔 가며 비교
```

코드 후보마다 "코드 없음 / 저자·출판사 / 코드만 / 저자·출판사+코드" 그래프를 만들어, 유저가 도달 가능한 val 정답 수와 MRR@10(uniform 가중치)을 출력합니다. 코드 relation은 메모리에서만 추가하고 split은 별도 폴더에 만들어서 원래 config의 결과를 건드리지 않습니다.

## 5. config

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

`time_col`(없으면 split 없이 유지; 코드 relation은 없음)과 `extra_weight_col`(가중치 × 이 컬럼 값)은 선택입니다.

**규칙**
- `label_relation`은 `relations` 안에 있는 `name`이어야 합니다.
- `source_type`/`target_type`은 `id_prefixes`에 등록돼 있어야 합니다.
- **GA 유전자 = 서로 다른 `weight_key` 하나.** `weight_key`와 `weight_key_back`이 다르면 정·역방향을 따로 학습(directed), 같으면 한 유전자로 묶습니다(undirected). 일부만 같으면 hybrid입니다. 같은 키를 쓰는 relation은 유전자를 공유합니다.
- 코드→책 방향 가중치는 PPR이 나가는 엣지를 정규화하므로 영향이 없습니다. 그래서 코드 relation은 `weight_key`와 `weight_key_back`을 같은 값으로 씁니다.
- 코드 relation을 하나 추가하면 유전자가 1개 늘어납니다 (예: 28 → 29).

**우리 데이터의 relation (14개)**

`user_follow`, `user_alias`, `user_book`(정답), `user_post`, `post_book`, `post_room`, `room_book`, `user_room`, `user_comment`, `comment_post`, `user_post_like`, `user_saved_feed`, `book_author`, `book_publisher`

**`label_relation` 선택**
- `saved_books`: 책 저장만 정답
- `user_book`: 5개 채널(저장, 독서방 참여, 피드 작성, 피드 좋아요, 피드 저장)의 가장 이른 접촉이 정답

**기존 config 이름**

| 이름 | 내용 |
|---|---|
| `our_data`, `_hybrid`, `_undirected` | 정답 `saved_books`, 가중치 28 / 19 / 14개 |
| `our_data_union`, `_hybrid`, `_undirected` | 정답 `user_book`, 가중치 28 / 19 / 14개 |
| 이름 끝 `_seq` | `sequential_val: true` |
| `ucode_{km8,rq16}_{ap,co}_{d28,u14}_{f03,f10,learn}` | 코드 실험 24개 조합. `km8`=K-means K=8, `rq16`=RQ-VAE K=16 / `ap`=저자·출판사+코드, `co`=코드만 / `d28`=directed, `u14`=undirected / `f03`=코드 가중치 0.3 고정, `f10`=1.0 고정, `learn`=GA 학습 |

## 6. 시각화

```bash
python viz/build_viz.py --config CONFIG [--max-users 60] [--topk 5] [--out viz/ppr_viewer.html]
```

GA 결과로 사용자별 PPR 추천 경로와 세대별 가중치 변화를 보여 주는 HTML 하나를 만듭니다. `--config` 기본값은 `dataset_config.json`입니다.
