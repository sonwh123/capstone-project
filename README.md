# GA + PPR 추천 파이프라인

유저·책·게시글 등을 노드로 하는 이종 그래프에서 Personalized PageRank(PPR)로 추천하고, 관계(relation)별 엣지 가중치를 유전 알고리즘(GA)으로 학습합니다. 원본은 ECIR 2023 *Graph-Based Recommendation for Sparse and Heterogeneous User Interactions*입니다. 책 코드 노드는 AutoGraph(arXiv 2412.18241) Stage 1을 차용했습니다.

모든 명령은 이 폴더(`ga_ppr_pipeline/`)에서 실행합니다.

## 1. 준비

**git에 없는 것 (따로 받아야 함)**

| 항목 | 설명 |
|---|---|
| `data/ours/` | 우리 서비스 DB export, 임베딩, 코드 파일. 팀 공유 경로에서 받아 넣으세요. |
| `our_data*_config.json`, `ucode_*_config.json` | 우리 데이터용 config. git에는 `dataset_config.json`, `dataset_ablation_config.json`(논문 데이터용)만 있습니다. |
| `outputs/` | 스크립트가 만드는 폴더입니다. |

**환경**

```bash
# 1~4단계 (PPR + GA)
conda create -n ga_ppr python=3.11 -y
conda activate ga_ppr
pip install pandas numpy networkx scikit-learn joblib scipy pygad statsmodels matplotlib

# 임베딩과 코드 생성(embed_books.py, make_book_codes.py)은 추가로
# sentence-transformers, torch 가 필요합니다. (버전은 고정해 두지 않았습니다.)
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
| `make_book_codes.py` | 임베딩 → 책별 코드 (K-means / RQ-VAE) |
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
python prepare_our_data.py          # data/ours/raw → data/ours/processed
python 1_data_split.py our_data_union_seq_config.json
python 2_graph_based_model_tune.py our_data_union_seq_config.json
python 3_directed_graph_weight_optimization.py our_data_union_seq_config.json 0.8
python 4_uniform_and_directed_graph_evaluation.py our_data_union_seq_config.json 0.8
```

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
python 5_code_val_compare.py our_data_union_seq_config.json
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
