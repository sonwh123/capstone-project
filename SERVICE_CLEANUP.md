# 서비스 추천 파이프라인 정리 기록

복구 보관함: `/Users/yeeunkim/Documents/capstone-project_archive_20261215_001203`

프로젝트에서 제거: 555개 파일 (20.96 MiB). 영구 삭제하지 않았습니다.

## 남긴 입력

- `data/ours/raw_text/`: 책·글·댓글·방 원문
- `data/ours/processed/`: 관계 입력. 원본 DB export가 없어 안전하게 재생성할 수 없으므로 보존
- `data/paper/`: 기존 데이터 보존
- `models/`: 현재 사용하는 PPR 가중치. 제거하면 동일 추천을 재현할 수 없어 보존
- `.env`, `.git`, 프롬프트, 공통 라이브러리 보존

## 남긴 실행 코드

- `prepare_our_data.py`, `embed_books.py`, `make_book_codes.py`, `third_party/`: 데이터 준비·책 임베딩·코드 재생성
- `6_prepare_contents.py`, `7_generate_user_profiles.py`, `7b_generate_user_profiles_batch.py`, `8_embed_user_profiles.py`: 프로필 수집·생성·벡터화
- `11_hybrid_evaluation.py`: 추천 점수 계산이 평가와 결합되어 있어 보존. 별도 서비스 API는 아직 없음
- `12_export_hybrid_profiles.py`: 추천 결과 출력
- `14_prepare_recommendation_reasons.py`, `15_generate_recommendation_reasons.py`, `15b_generate_recommendation_reasons_batch.py`: 추천 근거 준비·생성
- `18_export_recommendation_scores.py`: 점수·이유 전달 형식 출력
- `graph_lib.py`, `contents_lib.py`, `hybrid_lib.py`, `recommendation_reasons_lib.py`, `sentence_grounding.py`: 실행 의존성

## 실행 상태

생성 데이터를 제거했으므로 추천은 즉시 실행되지 않습니다. 책 임베딩 → 의미 코드 → 6번 입력 준비 → 7번 프로필 생성(API 비용 발생) → 8번 임베딩 → 11번 추천 → 14·15번 이유 → 18번 전달 파일 순서로 재생성해야 합니다. 이번 정리에서는 생성·API 호출을 실행하지 않았습니다. RQ-VAE 재학습으로 코드 배정이 달라지면 기존 가중치와의 동작이 달라질 수 있습니다.

기본 `hybrid_config.json`은 남긴 실험09 RRF80:20 설정과 일치시켰습니다. 기존 내용은 외부 보관함에 보존했습니다.

## 제거·복원 파일 전체 목록

사용자 요청으로 아래 9개는 원위치에 복원했습니다. 원본과 SHA-256이 일치합니다.

- `1_data_split.py`
- `2_graph_based_model_tune.py`
- `3_directed_graph_weight_optimization.py`
- `4_uniform_and_directed_graph_evaluation.py`
- `5_code_val_compare.py`
- `9_contents_evaluation.py`
- `CONTENTS.md`
- `CURRENT_RESULTS.md`
- `PRESENTATION.md`

나머지 파일은 정리 상태를 유지합니다. 다음 표에서 복원 파일은 별도로 표시했습니다.

| 파일 | 제거 이유 |
|---|---|
| `.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `13_export_ppr_top3.py` | 과거 학습·평가·비교·발표 전용: 현재 추천 경로에서 참조하지 않음 |
| `17_compare_current_recommendations.py` | 과거 학습·평가·비교·발표 전용: 현재 추천 경로에서 참조하지 않음 |
| `1_data_split.py` | **복원 완료 — 사용자 지정 보존** |
| `2_graph_based_model_tune.py` | **복원 완료 — 사용자 지정 보존** |
| `3_directed_graph_weight_optimization.py` | **복원 완료 — 사용자 지정 보존** |
| `4_uniform_and_directed_graph_evaluation.py` | **복원 완료 — 사용자 지정 보존** |
| `5_code_val_compare.py` | **복원 완료 — 사용자 지정 보존** |
| `9_contents_evaluation.py` | **복원 완료 — 사용자 지정 보존** |
| `CONTENTS.md` | **복원 완료 — 사용자 지정 보존** |
| `CURRENT_RESULTS.md` | **복원 완료 — 사용자 지정 보존** |
| `PRESENTATION.md` | **복원 완료 — 사용자 지정 보존** |
| `__pycache__/15_generate_recommendation_reasons.cpython-311.pyc` | 자동 생성 캐시 또는 OS 메타데이터 |
| `__pycache__/15b_generate_recommendation_reasons_batch.cpython-311.pyc` | 자동 생성 캐시 또는 OS 메타데이터 |
| `__pycache__/contents_lib.cpython-311.pyc` | 자동 생성 캐시 또는 OS 메타데이터 |
| `__pycache__/graph_lib.cpython-311.pyc` | 자동 생성 캐시 또는 OS 메타데이터 |
| `__pycache__/recommendation_reasons_lib.cpython-311.pyc` | 자동 생성 캐시 또는 OS 메타데이터 |
| `__pycache__/sentence_grounding.cpython-311.pyc` | 자동 생성 캐시 또는 OS 메타데이터 |
| `check_our_data.py` | 과거 학습·평가·비교·발표 전용: 현재 추천 경로에서 참조하지 않음 |
| `compare_hybrid_experiments.py` | 과거 학습·평가·비교·발표 전용: 현재 추천 경로에서 참조하지 않음 |
| `data/ours/embeddings/books_bge-m3.npz` | 책 소개에서 재생성하는 임베딩 |
| `data/ours/processed/book_code_bge-m3_kmeans_k8_l1.csv` | 임베딩에서 재생성하는 의미 코드 |
| `data/ours/processed/book_code_bge-m3_kmeans_k8_l2.csv` | 임베딩에서 재생성하는 의미 코드 |
| `data/ours/processed/book_code_bge-m3_rqvae_k16_l1.csv` | 임베딩에서 재생성하는 의미 코드 |
| `data/ours/processed/book_code_bge-m3_rqvae_k16_l2.csv` | 임베딩에서 재생성하는 의미 코드 |
| `dataset_ablation_config.json` | 과거 학습·평가·비교·발표 전용: 현재 추천 경로에서 참조하지 않음 |
| `dataset_config.json` | 과거 학습·평가·비교·발표 전용: 현재 추천 경로에서 참조하지 않음 |
| `experiments/00_minmax_80_20.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/01_minmax_50_50.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/02_percentile_50_50.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/03_ppr30_content_rerank.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/04_ppr30_weighted_80_20.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/05_ppr30_weighted_50_50.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/06_full_weighted_80_20.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/07_full_weighted_50_50.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/08_union_rrf_50_50.json` | 사용하지 않는 하이브리드 비교 설정 |
| `experiments/10_ppr_only.json` | 사용하지 않는 하이브리드 비교 설정 |
| `our_data_union_code_kmeans8_l2_seq_config.json` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `our_data_union_code_kmeans8_seq_config.json` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `our_data_union_code_rqvae16_l2_seq_config.json` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `our_data_union_code_rqvae16_seq_config.json` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `outputs/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/analysis/comparison_summary.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/analysis/ppr_vs_hybrid_top3_all.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/analysis/ppr_vs_hybrid_top3_changed.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/cleanup_manifest.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/embedding_manifest.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/evaluation_all_ppr.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/interest_vectors_579d26bb28076d3dc9638980a91e9c60759bae22cda9e3392c0412c00e723cb3.npz` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/manifest.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/018321fb5bae4231ac316f91905dba44981a31ba87d544820c96ea427f35ff09.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/018321fb5bae4231ac316f91905dba44981a31ba87d544820c96ea427f35ff09.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/01aea7fe5b2a93b423b8a1d3ca035b02af7e58213af36ee2f65e9af795addda5.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/01aea7fe5b2a93b423b8a1d3ca035b02af7e58213af36ee2f65e9af795addda5.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/056a7c7a8ab2adf33b21b1a4a60279f9e7dbd2571c0fbcc8fd59b1b87a4a8786.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/056a7c7a8ab2adf33b21b1a4a60279f9e7dbd2571c0fbcc8fd59b1b87a4a8786.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/0715940faed7a457c5f9867d79b3eb60d2b9f15db5342c23cc82f61a458923e8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/0715940faed7a457c5f9867d79b3eb60d2b9f15db5342c23cc82f61a458923e8.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/0ce4e2e879cb1addb0674eabb3d1dd791fb17270bbfa3fe65411a3e9cbadae30.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/0ce4e2e879cb1addb0674eabb3d1dd791fb17270bbfa3fe65411a3e9cbadae30.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/107618237e93c307103a71c53148d1f237c5ca9995a980ecf899f3099fce3fdb.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/107618237e93c307103a71c53148d1f237c5ca9995a980ecf899f3099fce3fdb.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/12ecf13e86ab6cd49d8f7d68e95176cc0e96096ea13a4aa99e703d09643d48b2.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/12ecf13e86ab6cd49d8f7d68e95176cc0e96096ea13a4aa99e703d09643d48b2.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/14d0db4dd656867c9016f03044f1b509592fb5ef0272150a1069dd46a0557962.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/14d0db4dd656867c9016f03044f1b509592fb5ef0272150a1069dd46a0557962.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/16d64af536aa87af1ae832c015d5c3bb033732b7e1edbddac51959ca8a65ac6c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/16d64af536aa87af1ae832c015d5c3bb033732b7e1edbddac51959ca8a65ac6c.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/17aab0c7f0c4f60a88bb32172ca1108928da6d1aaedbb9305be01b1c586b0691.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/17aab0c7f0c4f60a88bb32172ca1108928da6d1aaedbb9305be01b1c586b0691.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/17da5ba0184dbc05439114f647bccad52e6a29ffd86f042d846cfbbaa3dc3a0d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/17da5ba0184dbc05439114f647bccad52e6a29ffd86f042d846cfbbaa3dc3a0d.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/192fb81bf944c3ccafcb79ae0ada6ac4f12ea1554260b434bd50e74486d703ab.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/192fb81bf944c3ccafcb79ae0ada6ac4f12ea1554260b434bd50e74486d703ab.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/1a5fff5333fcdecc8d1c62e82ccb32238f0d31e9556baeae8eb7f190b683d1b1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/1a5fff5333fcdecc8d1c62e82ccb32238f0d31e9556baeae8eb7f190b683d1b1.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/1a7ddb9171ae10edd245212bb3dbd3bb457e4fc27a3bd1109cce63531628e9a1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/1a7ddb9171ae10edd245212bb3dbd3bb457e4fc27a3bd1109cce63531628e9a1.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/1c754d957dcd5815e36bf25bffefb650f2270846ec8ecbb16cb80cd6495a093d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/1c754d957dcd5815e36bf25bffefb650f2270846ec8ecbb16cb80cd6495a093d.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/1f1c3ce635cbd388adc388c462db1f4e39e112fbb36d650e1767dc37f88f7815.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/1f1c3ce635cbd388adc388c462db1f4e39e112fbb36d650e1767dc37f88f7815.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/23f785e542ec47d33fb2ab1653d162539db2028d6f870cebe6bd27d2c67f42d6.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/23f785e542ec47d33fb2ab1653d162539db2028d6f870cebe6bd27d2c67f42d6.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/24dd67a9541f634dda63cf906f1870b7c6846bd496e8e51ac59680b228fc5918.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/24dd67a9541f634dda63cf906f1870b7c6846bd496e8e51ac59680b228fc5918.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/24f13e916272415b4a4f5c59071ee02d45c8fac47751f29683e26bd6aeb86a93.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/24f13e916272415b4a4f5c59071ee02d45c8fac47751f29683e26bd6aeb86a93.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2551fb6e1fe0bdbbe5118d53091b41d632f883fe2406ea904aa2579f4e50c49b.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2551fb6e1fe0bdbbe5118d53091b41d632f883fe2406ea904aa2579f4e50c49b.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/271fdbdee1d0441edfb5a3bbacb98af1409dd9f995925a5a6240600f3ba99f0e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/271fdbdee1d0441edfb5a3bbacb98af1409dd9f995925a5a6240600f3ba99f0e.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/27503002ec4e90f847a20cc1c6c5475e0753a9bfbdfb6faeb44373112e96bf3d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/27503002ec4e90f847a20cc1c6c5475e0753a9bfbdfb6faeb44373112e96bf3d.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2b72ef6873ff63de60cdb682e45249282d0b75adc053feb6d7d0baaf078ac973.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2b72ef6873ff63de60cdb682e45249282d0b75adc053feb6d7d0baaf078ac973.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2d7b0251670061cc86891fcdb9799d72a6cab22d89aa829046d36b8515eaa278.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2d7b0251670061cc86891fcdb9799d72a6cab22d89aa829046d36b8515eaa278.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2ead5dbe66788227b97ca1f27c5db6f59c561f76a2bc477557a9e0f0e5d6691a.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2ead5dbe66788227b97ca1f27c5db6f59c561f76a2bc477557a9e0f0e5d6691a.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2f826c2768d6d89ef17827f1a7c9e8fe6b820fc5a24ec41201612f6993cc4325.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/2f826c2768d6d89ef17827f1a7c9e8fe6b820fc5a24ec41201612f6993cc4325.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/308566799f19c47a4b0e9a501e93af1a3798bd2304f23a16eee6717090566ba2.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/308566799f19c47a4b0e9a501e93af1a3798bd2304f23a16eee6717090566ba2.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/33b90578618d0362755799d8aa6223b7539150a24aee1b51a5a90c39c594513e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/33b90578618d0362755799d8aa6223b7539150a24aee1b51a5a90c39c594513e.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/33b9f505829c2b6a43266a055803613c3893f83c102e391526cada8297c90844.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/33b9f505829c2b6a43266a055803613c3893f83c102e391526cada8297c90844.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/33f3d1e4ea5501f5fb242d9f30069bfbdeef8ae074712ca77b9689caaad3d05d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/33f3d1e4ea5501f5fb242d9f30069bfbdeef8ae074712ca77b9689caaad3d05d.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/3eadaa8e3acc774e47df516639297e9ee5c6f6e8f8bd24c3155028ff28483b56.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/3eadaa8e3acc774e47df516639297e9ee5c6f6e8f8bd24c3155028ff28483b56.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/440d769b81b4f35da2de14075504548ec03447aea5f9e0d657abe2d662f67149.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/440d769b81b4f35da2de14075504548ec03447aea5f9e0d657abe2d662f67149.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/4763fae2a4994a170efda473e9beb79dbe6a632dd72f1b4e1729e3a0f61c75f9.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/4763fae2a4994a170efda473e9beb79dbe6a632dd72f1b4e1729e3a0f61c75f9.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/489aabd8b0a2f98f6c328f493ee95fa39afed0a87d16a5f8c4910cdff9364982.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/489aabd8b0a2f98f6c328f493ee95fa39afed0a87d16a5f8c4910cdff9364982.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/49a7596fb1f2dac5090e5c1e3c01549d9cba67a5b2500e55863edba4705d43c0.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/49a7596fb1f2dac5090e5c1e3c01549d9cba67a5b2500e55863edba4705d43c0.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/4c96b07d77a2aba6ff530edb352f78861d3858f75163549f83ed31dfb5718a56.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/4c96b07d77a2aba6ff530edb352f78861d3858f75163549f83ed31dfb5718a56.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/4e44a2ce8c0832964fa3557347eb8d457205c7fd72ae9144b5a15dfc2529aa93.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/4e44a2ce8c0832964fa3557347eb8d457205c7fd72ae9144b5a15dfc2529aa93.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/5a8e6dc151ddb4a0d9ced56d344d472c73101667f263ad64076139cde477403b.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/5a8e6dc151ddb4a0d9ced56d344d472c73101667f263ad64076139cde477403b.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/62f31c167535b49bd47eda5f022df8f5876064ab3de8d68c0246f94676176ba6.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/62f31c167535b49bd47eda5f022df8f5876064ab3de8d68c0246f94676176ba6.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/63529af6e06beefb688c16bd52b84af15f22b496326d6109a70284a6b140832d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/63529af6e06beefb688c16bd52b84af15f22b496326d6109a70284a6b140832d.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/665c76191bce815fa897f15295dc70bf03d1ea215c65019cefee0649ff945a99.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/665c76191bce815fa897f15295dc70bf03d1ea215c65019cefee0649ff945a99.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/6c71d8564bbb3bb6b87d3a4f579c10d917a3c2cfa293675030d46b5f416a1fed.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/6c71d8564bbb3bb6b87d3a4f579c10d917a3c2cfa293675030d46b5f416a1fed.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7007f46e3f707f64ee624e1ba33f36f9131a2c868f20450b636d4359726ff374.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7007f46e3f707f64ee624e1ba33f36f9131a2c868f20450b636d4359726ff374.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/708d171d83c3e583badd3f404c37fb7276a9a2b2031a5a58515c3435361bee73.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/708d171d83c3e583badd3f404c37fb7276a9a2b2031a5a58515c3435361bee73.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7756a53ffec4083c8ea7e9c0ef70e0424d8908b4acb019fd56f31a9abe0683c7.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7756a53ffec4083c8ea7e9c0ef70e0424d8908b4acb019fd56f31a9abe0683c7.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7cf6d4341087ab0b1d642f59e3fa04eb18b2bfbb52bb6e023fc1bab0b55e886e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7cf6d4341087ab0b1d642f59e3fa04eb18b2bfbb52bb6e023fc1bab0b55e886e.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7ed6096fcaf2ada533559f883faad768a6cb3b0c7deef47de0c9342f7fe3f269.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7ed6096fcaf2ada533559f883faad768a6cb3b0c7deef47de0c9342f7fe3f269.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7fda5f271700bc7f67f20438f647a8b077b40649d35be9bcf673268c38572d7a.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/7fda5f271700bc7f67f20438f647a8b077b40649d35be9bcf673268c38572d7a.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/80cd8f672f8fcf99d1b233f2968527bbb5224c73b93c7c251c53e4f85d1273e4.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/80cd8f672f8fcf99d1b233f2968527bbb5224c73b93c7c251c53e4f85d1273e4.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/8228f14581487fbc80806ccf40839bef966999bf6a423108db873e43550b0b19.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/8228f14581487fbc80806ccf40839bef966999bf6a423108db873e43550b0b19.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/84d8e5e7c00317a1afadf03010fbf21cfcef1344614a6d73531626af812be35b.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/84d8e5e7c00317a1afadf03010fbf21cfcef1344614a6d73531626af812be35b.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/87c62686872f471d7b077837d27d82b0d513227f8a70b2c48bbf62b5772412bc.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/87c62686872f471d7b077837d27d82b0d513227f8a70b2c48bbf62b5772412bc.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/87e6ecbd5f9762ef054c86044b12a0fcdab79eb6e74cd2711272e384e585be11.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/87e6ecbd5f9762ef054c86044b12a0fcdab79eb6e74cd2711272e384e585be11.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/8f51b633617bf343810dd927b3eb9b714e6cdede1d4c3d0a69d24aecbdc95481.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/8f51b633617bf343810dd927b3eb9b714e6cdede1d4c3d0a69d24aecbdc95481.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/8f82abbb922d725e9cffa29721a82983e0f8673437928270aeb0a85d586f3efb.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/8f82abbb922d725e9cffa29721a82983e0f8673437928270aeb0a85d586f3efb.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/9084ecacef9195d206876ee65918e607d40b59a037267d7ee1fd59ef3b3d4bcc.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/9084ecacef9195d206876ee65918e607d40b59a037267d7ee1fd59ef3b3d4bcc.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/90f0a93a8eb4fa5e70f8700cdb4d0d2d0d0711141e64d1f756ee91557258cb8c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/90f0a93a8eb4fa5e70f8700cdb4d0d2d0d0711141e64d1f756ee91557258cb8c.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/914bfe02b781b4e2882a1909c9065d4c6ba49a6801ac0a72b90129d6250cf226.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/914bfe02b781b4e2882a1909c9065d4c6ba49a6801ac0a72b90129d6250cf226.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/96d722576888b7dc681e55c7a754b17c8dc82af0ea5256741a5bdd1e4d40e63f.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/96d722576888b7dc681e55c7a754b17c8dc82af0ea5256741a5bdd1e4d40e63f.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/9812225f19f61dd0a07bdb46637822166a866ddb7a2adcc9969dd87ad8901be8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/9812225f19f61dd0a07bdb46637822166a866ddb7a2adcc9969dd87ad8901be8.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/983a10d4596cb29512e61c5d8d5fa53c6f32b9ab58a96a38932906a5f680e9d8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/983a10d4596cb29512e61c5d8d5fa53c6f32b9ab58a96a38932906a5f680e9d8.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/98a55e382553a1e34d437a51d26036143dae8d2d9cd6130b2ebca6b3bbef6867.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/98a55e382553a1e34d437a51d26036143dae8d2d9cd6130b2ebca6b3bbef6867.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/9f0794df86133e08e05856f18b45f3ce27bdf7f6b78c212ed02cbb692450d96d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/9f0794df86133e08e05856f18b45f3ce27bdf7f6b78c212ed02cbb692450d96d.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/a05404ea40c06dde6e567924bd1267ebe831fdd88757f4eabadedd95caa625ac.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/a05404ea40c06dde6e567924bd1267ebe831fdd88757f4eabadedd95caa625ac.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/a0f1df7f0ca58a2767863dd5eefe7eb659c71478baff0894904412795dfd5a6d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/a0f1df7f0ca58a2767863dd5eefe7eb659c71478baff0894904412795dfd5a6d.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/a7331952123cf6edf291a652f05db2badf85121b0e4f7886f88d2b1aa1509d77.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/a7331952123cf6edf291a652f05db2badf85121b0e4f7886f88d2b1aa1509d77.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/a9fcbb8ffdc5aa6198ce023fa5302cff19043957652ea545947b5b6edf8bb376.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/a9fcbb8ffdc5aa6198ce023fa5302cff19043957652ea545947b5b6edf8bb376.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/aa714d7e7d2d1b1a9b19cfbdeff987b2ec7c10d17fe2b96fb8efb5c878e1751f.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/aa714d7e7d2d1b1a9b19cfbdeff987b2ec7c10d17fe2b96fb8efb5c878e1751f.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ad03165a37e341390dd9a0db59d168e77792c939918089bb48e1f29b345bdff5.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ad03165a37e341390dd9a0db59d168e77792c939918089bb48e1f29b345bdff5.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ae047cda89f1f2f63241d44a8056c27b767f348bf6aead70c5b7ba563c1f9077.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ae047cda89f1f2f63241d44a8056c27b767f348bf6aead70c5b7ba563c1f9077.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/afa9fa845b8e32a713fe47de3291349bab7036dad1c46f3eb5b332bf67951171.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/afa9fa845b8e32a713fe47de3291349bab7036dad1c46f3eb5b332bf67951171.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/b654429ae62e88f33d8659ccd946a253ae9f8fbbcbe050c087843eef7f01b621.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/b654429ae62e88f33d8659ccd946a253ae9f8fbbcbe050c087843eef7f01b621.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/bcf2f7d279a98c599740f7d12d0898138a92f7b3f279dc357987df743bc382db.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/bcf2f7d279a98c599740f7d12d0898138a92f7b3f279dc357987df743bc382db.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/bd54e486d03710acefe6d2aec7c25919fe151171ea2993968f19c27ffa28bd5e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/bd54e486d03710acefe6d2aec7c25919fe151171ea2993968f19c27ffa28bd5e.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/bd6ba3f56fb2257405486c9f027136ab1139f1a3925cc26453b5baee0005a002.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/bd6ba3f56fb2257405486c9f027136ab1139f1a3925cc26453b5baee0005a002.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/bdb45954384f181f32fdce0c7085230a6adb5bb2633eaf7d2a133dda79476fde.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/bdb45954384f181f32fdce0c7085230a6adb5bb2633eaf7d2a133dda79476fde.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/c38d39453cf9a083575addee1ec5ef1b97ecc417b31c12d16dbcb3ddbadc56e1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/c38d39453cf9a083575addee1ec5ef1b97ecc417b31c12d16dbcb3ddbadc56e1.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/c5f15b964dd06b2541b390f4d3a2493c9aef2d51bf0aa57f833b310903a7dca5.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/c5f15b964dd06b2541b390f4d3a2493c9aef2d51bf0aa57f833b310903a7dca5.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/c6869b39ba916c4ce82ea22905624ef1a7d4258ddd48a29d672d732d3c806a16.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/c6869b39ba916c4ce82ea22905624ef1a7d4258ddd48a29d672d732d3c806a16.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ca6f373ea2603cea596600febedb6f21122816cc6f8e8e14f4c5d111ba701400.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ca6f373ea2603cea596600febedb6f21122816cc6f8e8e14f4c5d111ba701400.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/cc0c6b12951a8652d87e12a3807e8181c646132f4ae4e719f14b3d30bca451c3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/cc0c6b12951a8652d87e12a3807e8181c646132f4ae4e719f14b3d30bca451c3.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/d37e902bf365aca6415e0c30bf3ccd6fd213a9e18eb2ae7f9718b4d83fe2411f.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/d37e902bf365aca6415e0c30bf3ccd6fd213a9e18eb2ae7f9718b4d83fe2411f.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/d44d9e1fd43604401c19412e614bec12041d84b38b9740a495f7b4afc60b9e5e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/d44d9e1fd43604401c19412e614bec12041d84b38b9740a495f7b4afc60b9e5e.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/da24643b6b1469d552625dfc4cc04e6ee0888596c3da2c19e1d09d9e12b8bec9.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/da24643b6b1469d552625dfc4cc04e6ee0888596c3da2c19e1d09d9e12b8bec9.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/db4fcaa83c919792bf0f3b71f70f1adc4c66a78391be95bf95dca73738628668.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/db4fcaa83c919792bf0f3b71f70f1adc4c66a78391be95bf95dca73738628668.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/dbc94304cb1214b7912c7c50c367fffcfab3aea01e7181a20a32b652c407f42d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/dbc94304cb1214b7912c7c50c367fffcfab3aea01e7181a20a32b652c407f42d.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e018f80f1ecd70afe4473e0358138fc59ea552471208a8042bfba1c7c3482c6c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e018f80f1ecd70afe4473e0358138fc59ea552471208a8042bfba1c7c3482c6c.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e0204d041e21620f4b79b343bf9505b161ae61daeca4f26ca12e412bec568f8f.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e0204d041e21620f4b79b343bf9505b161ae61daeca4f26ca12e412bec568f8f.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e11e408c5cd66e030f01e56916c9379aa1fdda2e3e613372face03b13633c1cd.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e11e408c5cd66e030f01e56916c9379aa1fdda2e3e613372face03b13633c1cd.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e137846a51cc92e794ee4d97f0e2a59be48780b641bbfae82a1f1e6acaf15ca5.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e137846a51cc92e794ee4d97f0e2a59be48780b641bbfae82a1f1e6acaf15ca5.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e185335581ee82b8bffda050c0b44630db3bd07fd89f3fbffbeaf84b9fd7bcf2.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e185335581ee82b8bffda050c0b44630db3bd07fd89f3fbffbeaf84b9fd7bcf2.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e38051c174df4f15e7b7c00c7a8377ea437ab1dace037abb8eb2a2f50122f781.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e38051c174df4f15e7b7c00c7a8377ea437ab1dace037abb8eb2a2f50122f781.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e49bb520f4d13b5df869ab5b48169503896b00903da8edb1a03620041d6cfa55.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e49bb520f4d13b5df869ab5b48169503896b00903da8edb1a03620041d6cfa55.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e88d220df8f32a8b84f0c9d8a63d2630238438faa5c0e79a299d6b1dfe35372b.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e88d220df8f32a8b84f0c9d8a63d2630238438faa5c0e79a299d6b1dfe35372b.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e99fccd787408f602f8a3b583e9f06afb16b884e45d6fa432f6df6ce57160492.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/e99fccd787408f602f8a3b583e9f06afb16b884e45d6fa432f6df6ce57160492.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ea43d88c14b676b2b01df9ed0700d51563312dccda13fa3a3e5fb2a7cbfae7b8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ea43d88c14b676b2b01df9ed0700d51563312dccda13fa3a3e5fb2a7cbfae7b8.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ebe86e2fc5bfd3f12dee15040940bd814289fd932b8b5b0dc14d39f14c18da24.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ebe86e2fc5bfd3f12dee15040940bd814289fd932b8b5b0dc14d39f14c18da24.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ed5904d54127b81e391a19b592940a56dd1028b283aa64e782454a7dc87cb763.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ed5904d54127b81e391a19b592940a56dd1028b283aa64e782454a7dc87cb763.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ef0fdf4304185c9a3bc25c53fbc91a0debb549396ce23cbd935a2159bfad67fb.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/ef0fdf4304185c9a3bc25c53fbc91a0debb549396ce23cbd935a2159bfad67fb.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/f4009ee7e2d340905f745a987abfcca591566b98c85980ed73d77f6cefa02fca.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/f4009ee7e2d340905f745a987abfcca591566b98c85980ed73d77f6cefa02fca.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/f527a417d8040630a965b50d4538ee39d8e1a3bc233bcda6b83be278c52e73b1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/f527a417d8040630a965b50d4538ee39d8e1a3bc233bcda6b83be278c52e73b1.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/fa71ef26238f0be073c24910fe77f15b8219112a876702774c0f473bf9c4985a.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/fa71ef26238f0be073c24910fe77f15b8219112a876702774c0f473bf9c4985a.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/fb98e0a413b7b044fb6648a4cefd304671be1e45f72ff8f966ef8ae39e362388.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/fb98e0a413b7b044fb6648a4cefd304671be1e45f72ff8f966ef8ae39e362388.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/fc73b7a6502ab470f3185a8f8128be7ed254f4cf027130a5d59dc76d477a194e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/profiles/fc73b7a6502ab470f3185a8f8128be7ed254f4cf027130a5d59dc76d477a194e.txt` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/requests.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/scores_all_ppr.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/statistical_significans_contents_test_ppr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/statistical_significans_contents_val_ppr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/contents/user_profiles.npz` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/experiments/00_minmax_80_20/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/01_minmax_50_50/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/02_percentile_50_50/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/03_ppr30_content_rerank/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/04_ppr30_weighted_80_20/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/05_ppr30_weighted_50_50/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/06_full_weighted_80_20/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/07_full_weighted_50_50/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/08_union_rrf_50_50/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/09_union_rrf_80_20/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/experiments/09_union_rrf_80_20/candidate_scores_all.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/09_union_rrf_80_20/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/09_union_rrf_80_20/hybrid_top3_profiles_test.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/09_union_rrf_80_20/hybrid_top3_profiles_val.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/09_union_rrf_80_20/recommendations_all.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/10_ppr_only/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/experiments/10_ppr_only/candidate_scores_all.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/10_ppr_only/evaluation_all.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/10_ppr_only/hybrid_top3_profiles_test.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/10_ppr_only/hybrid_top3_profiles_val.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/10_ppr_only/ppr_top3_profiles_test.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/10_ppr_only/ppr_top3_profiles_val.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/10_ppr_only/recommendations_all.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/experiments/comparison.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/presentation/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/presentation/experiment_results_all.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/presentation/experiment_results_test.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/presentation/experiment_results_val.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/presentation/good_recommendations_5.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/presentation/new_target_hits_at3_5.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/presentation/ppr_vs_hybrid_5_detailed.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/presentation/run_manifest.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/presentation/발표용_분석보고서.md` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/evidence_test.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/generation_log_test.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/00c7752c34c5ce7aa6e15ede3b53a72a913200aa548d39ac5e343f73cda3a8ef.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/00c7fc5bed867633eb34175b4c1ee32da71b14602125c399412c83ceae9adcca.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/03211451ab1054f87c9494b4ada3cfb874dd1fa6b04a3658f311ad3f2f82dd5f.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/04b9031d994c2775e04acae2e5fbe43b03efe689070daae6e0e113c87dea3fb6.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/05e761adcd5c4a0dc10ffc1288a70479e7b111f69861b253c6a1e98b6b2a94f4.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/060f7f412bc6cb1d186a4ab1690309dc8fd605d23b6063f2d58fd8600ea7b8ea.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/06166314ef30f7a923b6fdf677155369775e6f4e0ceb5b6b64d85cc2df9236bc.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/0b19437e417d83ea4cd8ddc381ea68b7fbcdfab1ca1c31734a5916581752f493.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/0b1e08133ef89834dc171aa42a782b42a63d2f61ed39030296d8cca60382a7c1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/0b9f5c2ea98f23df3d29f5f4418f051cb67b9b17ee8be7949a4b64971ea2b709.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/0da566691a81de7664620df5074efa72e1b9fbce2afa316a2ec1e5ee463aa402.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/102fc6a5bee25b032674c04a122cf4412a366389d270e41fc346b52c73bc56b8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/118f6e8784554d8bff6f9dcc780e7022604c5ed3920dc99982b88def0e81e769.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/13be2c9ecdb4f2ff56fd1bf1f5442d0db00a5d1390cd5254b4d536abcfcfe71e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/1862a875b8ea533fddcfdc4c47a6ac2e305fa9f34f8a8ae56957dfc7d89152ee.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/186a2f7cd3231fb204a5a754cbca297189d9c94585e8df0fa1e60a9fd73ef0fb.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/1ab4ac7374e80681483399dc9f4693dbdecb4516c6b3dcddcbb99b325b6c07f3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/1b313312dc3fe83b7255cca39856efc9928872dc893c588b06750c63fbf9ee77.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/1beedbc79e40414b8b22d6f706e5fe87a88555adaf8c8aa57f2f5480fe21c4bf.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/1ca58f9348fa15768ef382e76122db8111d4b59ecad62891b71185e4bf770de3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/1d5ae69c7e445b11846a33530d6d64d312780cde5be6556e876d5804142f2f44.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/1e992195142b6a5806c91142d3881d1447760f25c59f1370dcc6984f106e5881.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/21909a2daceb66e6f0ede5f63bc0d8f039831395deeb932f19b6e7d2e40095b4.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/21e6866550840d8c4adeb770731ad6e1ad733de6fa29c4c3fa5f60123ef630f7.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/21e78586a8395f199127aa47f483bfa66890a52b3a9d79f03f4fb6008fe3a550.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/22264bda22490a400cd9d8d10da284a6550a6e096defd9566c7de777c6d73e6b.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/24e3ffb8e13fb6067e5b769441aa7de467e3158970de1dc43202d071baf43890.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/2571c94b0497434707ff99d72bf16f20c5781a62c5ee325f3761d5446790ba88.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/285c84f44309390d898a19778eb123b75cafa75c69130ef5795ed1d866c43e0c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/28bdeac4b920891806d8a8e0351d884e2fc7cd7e5f0c57e0fa4118b28836e104.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/294a29db34e9ef60dc47d8d518bbba5dd1156f35ed8bcb49892976af8ba8a9ee.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/2a9cb1811a2841f5cc3ea68d75d15330e1ffcf507a124520bef51480ea4feb6e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/2aee128e66eec498a89dc2c7ccf1880c21ed7e11da9222063866d545b2125df8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/2c3b4cda0cedd3ab3c10864d36d581863589113eb65c3a3b71fc4c2b6b800256.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/2ec253c694b91253e71b97c90661d842e99503771e2af98616adf331e663b8bc.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/2f835b23a8b980a1bcf249fba3642bb4bd3c2dd3985aeb080c2116e5180e9519.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/2f8d5b739cd95ac8d8f9ec048be2d422908d1ccb556d2a6e07d6149fcf71e002.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/304fbe6942dc125471d51b06a1669cc2ac86e93144199fd10a25d1de91591ceb.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/320f3af0144f8e6e2bf727d4d76b3a319c329332a1dabd41cc5bc1f0f59b2225.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/325366fc82693dedab3e5106d2714973e00bbf9b51fec5d699b5aea85f63fe89.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/34fbfe3bb01b9105c4e0928b19d78335ea97463335e9df4750a3d7832ce6218b.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/35271ee99a497630bdcedc80708d9e1258fd3896d1c7784815b6b81b506b94f1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/36f77bb19f63f1e240c02df393dde5d667078c93684833cfd99add9eefbe5ba5.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/373241101c1dabc161c9fa657583307fee88f4c1bcb9031fcb1099727fc9ed95.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/3844a4763397f5b6f3036b5f5cff26418d6006284c82a44e86aeab55569d1661.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/39e6f92177b87b0ee1837a936304a28e8fbdcac82565aed265b0f6bf1402ad99.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/3b435fcb5ab5ea32cef8c78618295b1d39b8dae7a79eb00acb4ac6013bb2ee21.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/3bb396a75e287b30841186be1d4a2621b3e8cf1c28d4f8a4a1c30c31455034af.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/40658869a179e46bf29ccf03fe226377c74958f483d480644db7de64f8ed37c8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/408396504f7e61cf458bb50a8e0031af8d5daa22918f4a72bd514d177b68091f.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/414589a73b1920f05864a221f1d8b5ecae07f4a7520a3516d9e634a3fb008af1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/42366270211a82a785fa10611a8ee8cd3d85b2ab489dc70372bc318df44bd2d1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/432930a1cccf47db8f020ae04c67ab76197e67574793209df416ed282707c035.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/437a58d42d9b162af8fa5f987abd6068c1b6e398c0e7aea2be6a34886467d3d5.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/44e178f542fa4f0213a8c14383f34a7a147f03426bd216bc53e41918a859ab34.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/45bef1aa6c72e04b88b53f35bd8a279521a5d5b9d696e1855b47f3f6c8b8ebaa.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/45e65bd8ac6e9fa4ebdba092ff1504d431fa455848db3e776923fd078b84a6c3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/4647b81a490cb2b68f517c197b2b9ba714b341b01979dc6037cb2ad2114a4298.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/4c100193f1c7eacdbde30593d05128d70c1c866a8bf1b1171c376509677dcd81.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/4cac19bd3d4e7082d7d287b87a0dc4f1872c2fe5fecd3ed73ccfddb5f11989d1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/4dabc64ec7779e15dd33a841f6c462ee79561f4c73a6fd989c80a6e358b8b935.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/4eacb4bed0e09475e0cdd0c7a33a4d9778d5d9429816bd590534ced1f94145a2.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/4f084d6726e44c23be56f44a4ff13e126c4f5cc000b610268d7ba620c409eb29.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/54e40f893e739f3bfb80a212660f9eebe3e68297896a77d3703e4b85af7da7d5.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/572a18b2dc9b079b71586b87d5e935ab556b9436d69f176adb8135102263fb0d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/5b09cd3c0032f96a38fc614eac117e1e09bdd875e62889c732a8354014eb3a5c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/5baf7068b37b9f94b6a832ae731d8245ade9369acf008a75e7d2423b025a9953.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6241657afeca6caf13ff4cf04557a51c29803726d70c4ae3dcdf1a28ccff3fb6.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/636e254319b1cd338dc185fef5d8eb0fd586847662d9a54bf57317bc6af2b15a.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/65839af66086cb87205ef6a32e2c9cc7013e723f2cb1db40c8c909f66369f1da.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/66f7f7ffbe9f5ee53356c9d04800fffc6105ed1cdee41085a30ed0e85d5c8fba.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6740e443f35a77661aca680dc1684c73a7cb9cbc244d4f4ac9b12cbcec168c00.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6756790393d2e813080933fcf0eff117303c0fbb71d9c1ca1b7b808b3f82b92b.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6764be18ef73458a8bbbba1dcf9173db994afa00da5f883d513d1539cb605d81.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6774026f9acaec4ff69f7703890ee1c829e17308526a770c8cc08e69b82b52e6.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/68b49f173850dd2925f5ba750e3ae7126f74f3bd48e236f4a22925d55dbc6a67.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6a6dcda18ec1d519867aea6502faf45b05ac5dcbd11a575f4197aa5828b68464.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6b02cf1cb708da070c6c380dba6446a0c9925b61c24af36eb807abf190c41c17.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6d56d797ee29cdbe1d52cb42c23d4fd43112c048a8b348c35a23892cf3ab2c16.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6d74bc15e6ddaed2146de4190f5fcf3fba0c1dd14435c89325a187552a632e7d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6e192c143363855effb18ef9c60a85edcbc4ffe31e894317bb9f01c19a74e7d7.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6e38fec12ce9afd089e8f22a4d432bbe8a9d3d4a3db0f37e0824a9d4a0cb44b8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/6f7f9b08bdbe72adb8e03fefa5a1b2c1e6ba5aa8a1165a113820429c535a545e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/71f324734335e8ae511f6dfb18482c15aaf632fef7281d06b149a85b9c8d3a48.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/72b75d30ebbc86285a5fb663004be81307efe0706152981039ed91b2b117691e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/72c80c3890befcee95fc5e0ab967d6cc01a3ecdf9b7b1d1701583da48962e7ec.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/73608154422e12dbc7ccc2e8bceb79ce87bc85f3d39191eaf4c99feed7fadc32.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/758816cd93557e1559e6bb8964039d1bc959987d141c10a59fa5d5e76d639ffb.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/75983903d2cace3a7093b2c78c2b36d9cefc57a2bb788eed9cb1413443290a45.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/75a5396ed64d285f59000574eddd80efdda297524c5f4ae24b23a499fe51f2a9.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/76976eb59e2133947fdb622543b58bd373092d456825a7dfb2375c672b8fd6de.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/76e199fc18fb3ce828d69e4613366312c30aa7215d3fc6dae705a16e5ac6e60a.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/76e9f157018bbaf5309f00a39ad7b415963367cad6df17d54f80558b6c1878be.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/775d119781ffe3d6aacc1be05eed3147385d638994644614a2bdf2313e6518da.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7762e900ae3a137204cc2ba5a69af4bd6f3862ef7f72a071bb702b74a8794373.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/77e7dd57d14023142c0580e11f51923ea932f4413535de95aea7c8b1d228f81f.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7a8153406b9b45cf61447b8ed972382e085ce510b11da6bad281a7fe0f44c730.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7a895ff4e5d462f22d0a53709721e5f57db8113852729d8406050156b68217c6.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7ae0d0d749a080af40cfa715b24088dc3811ed96efa0d374e4a4d2019d40af09.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7b0ab7189964a0667d9a248fa2b7fef3a8aa2b771f73c541e5879466ddd309d3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7b231fa8dbbefdd85b92acbe19b974c9b41a64acf486a7db50db3118c723b611.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7b3f0f63a0132c585a721d13e0e51297f87fcf6cc8993f036607729a00040747.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7ba32ee3286e81e312f5c6c3948cb3e4f82363809f750d189b5689d6f2a94fc2.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7f686c81b6ecc679b256632eab4a449941f92cb583b8a3361be175101d3bb7b3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/7fda0cca535a7620474a80b0861e1dafef1b1c09c08376f9df7642defd3f0d75.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/81c2e1390251a6f9b5b2c99e2507b2fe1768f549ee7581f154ea83bd4e0db353.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/834552e7c8e7ad096f3fdee500424ef9b8e5384fff756ad9fa0eb4db9b208674.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/844c589d3ee2a01ef7e2e0a169c43cc11445077963a5bf34c35c0e3c4160e026.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8532ca51d21d204d6e8bd300bee2ec5465b41b0c5b09fe27f49ac8293cd8988a.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/855c0a58013ca3ef23efdb68cfe53cee4088771ad0ab6402df0988a10ff191af.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/85c94991025b71b7ed1a1202a523da5e9d419433bcf317dc740d7ec6eaca7b92.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/85f61419c91cdaa0b3125e82d150efc6376dd60b26ef2bd0ab1c07497f94e9ad.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/86a45830c3737685265ec3f37e152d7daeb404ab31500fa2b9c7dd2ad2e7d661.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/87cadbdc7c34aa9c14cbfdcb97f1465b7573cf89924111fd40d3cee18a39f386.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/88cea9d2f38afd862b7a2fd00d20029099ca0df45fbace24da838591891bf791.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8904c79e1895c61fe998f0fed545c9edcaebd1925c73e0f771022067555544cd.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8a2058bd5b18586263f39d1c526b4a534565853493413df16f41154eb6d3f052.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8affa9092b8ad6aa67f6dcc208724f8d7a03b4d675c8a68eebf332e24eab41a0.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8be01468eac02dc10a68a104273287335780788a23e90d88594689009e8c4069.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8c5948c19cbd43a9ec680a12d7cc17c028cd9ef9ee50e74f231b8cde3c6cd7e8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8f8ca4f0b4198b2ee58d02bdbc9905ca5405c7a5bc247bcbb9bba8a589b701d4.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8fb4e8543a0ba192e663f0f1acb2209efa478c7428dfe5c8638139624cd4b69c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/8ff5c9513f28166378a7a0c99afc945d192f782034170fa92ad68f4701f43c9c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/9607c11fd51958cf11ba2011b6b925bcd4266dbeca328aa9b70ae0c7abdfa178.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/98b1caa1f8a7e4cdd87e601bacdd6ba136bd1eab856783e6a9eaa276c29193d4.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/9a069665ec5bcc5ce17b13eac44a9bd83afd29e9a572b728bea46a73e5730228.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/9b82b9647fe73823d46c985328db9cebe2730182f9bbacfd8a46356f5e736c5e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/9cbcdb666406150a70a4502f1fae8c158b456f9e7fec81edf16da7a3d4a06f0d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/9f9c5d14f604a15d267b80adda9f4958a8c2a84264b756fe95f14e18b25ef0a3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/a30b7c88ce9cc2ef54a890b7516e89f1ef1872a8949a1d65c7c4181d8e8c4965.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/a4985d684161870beabff350fcb5de2b630c7497bb6a6b49dada040e3685ed01.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/a62320d3883ba588c080024107afa132d6125dd2c831afda8fc5912280665da5.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/ad2eaf0456dbf3933cee0470afd051d9f138151e9e7ec6ade49786bc4e22c2dc.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b1b60b4f1237ddeaa04c121cef52bb00ded4b1cf99949053aaaf697839b2d038.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b2c10218b7b505271ea9b95a60944ea06c63f17a69568dd2e0977b85f737f364.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b4c732a347529e30997b8b57bcd8b67137ff633c8fa3c5e3906c7fc1d3cf2229.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b5dcc44251b2acb6e1dd682f216427c6799c9d200f8baf3dbe3ec276b7b68bff.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b6921db0eca940e7fb43a2cdcba638b3ec0d06c929b360fea8fcf55972f9ae30.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b73ee4491409401c824858b9c96b1158f060b36bb86135ecc76f041674980c9a.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b7a07ad6afcdee5caace2464efb6c410a04b6c366660a96e2d3e1690da40fdf1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b8b8a58c7cc32be569e4d65cae74e7a0b670e9d2aee49461c840bd57c8ac8a57.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/b9f7742fcdab309f21bd7e65d7b5a5f529190d040d07440bc4445586bbd7a1b6.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/ba2c1d32fc6b4920cbe02989dbd35de02d97fd316eb326544061f8bda941e847.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/bce7039870fe8d7bfb4e2a3f87b42747e75b69d3c2f12c9c3ff5deb99362e6e1.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/c12f98506dd0aaf10ef0f3c2a4c7e5046be4b9ca0fc9854ae626d17ecd09472b.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/c174b1d59bf9511dd3af9045837f05ad5cf8534afcbecb789893661291a2e051.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/c1bed75cceb7a3f8f15ec540213c480619be54803e91ba9f5c52df01e0800524.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/c341f63b7b0e2448d4abfce1430524c78358fffa8ac4deee99e4d8857f10b779.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/c48b775a401ef00205ca003762896aad8a47e01afc58ee188fdbfc180739c18d.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/c492e5aa3cd54f86c81a542c526c425b13bb77cbd4a54374a682c8031170715a.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/c5549ecbc820d57523b4be17d99545b099fd0b66841397f4f2031d65c5c16ce3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/c8f28bacfb773f15a5c36ad7eba329eca04ea7fff5be93abb70e2de4cfdf46af.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/cdc32ee58c1e636d8fc532a72f198dbcb5ce9f9fdcc4d72979097fe6416eeed8.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/d02443d9900e038409fb5d68382b09c3b1817d27fcbc1881cbdb9881d06b3304.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/d06a3a4ac4ac3efc9cf0aa63cede4f82c8b10f15f716ad9ec9774d7133a7b581.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/d0921f7fdc266781edf1d2abbc4364bad4e47d162d958fb75814fd3f5fa176cf.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/d10cb62edef049312c9435c105434e9455f54e9f16fd6a4738468e7527575d09.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/d5c3a19b58e8a7481c197060bae406b9e8fbf28ede54346c3374e964c78699ce.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/d5df417c106988d7acd7307726d0a73242a33217662e779d19af1f6ce279dfaf.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/d61d3f46a46eb91d42a815d4280180058c060ab22cd483fe321fa543490a88eb.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/d9dcbcee5f69d8fa5f60639d0be84e64bd6c1ccc81cf1031bdb39cff06aabc01.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/ddcebad946df543530f77a0dc54af00b3769c09458a8b04c00da8bc26f5aee37.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/dddee3371398f2fd87e1d800d564194c332f7a3b112ce5296a32b8b99999489c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/dec7e9ab7c2e295debb1dccd4107ec48b491f7d32ccda1be43aff4a4121d2934.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/e10ca67ef8e0f20732a3c1676ee77fb3e51864ca12c00032a5a8251bec5d25d3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/e205219c789c093aec68264905979620113781cf26abe5d1f237772c956a60b3.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/e573e4ae6358e327652ddffd9739434b87cd097f07943fec9ff2897915b73a22.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/e6001961265289822cbaaf87b2d519670145ec6ca298e3429be20065b4d58ac6.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/e80a7280983f7f2a7b1311ebc52cc7a424ef2ebaa874a6e531951106dc417a22.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/e8ed985a5947d93fa62f2a64c7943ce85fee93c7b69d4d4a657b2f5f71e4255e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/e9cd5c8e124d44947c570468e3fef3c165a2dd5e18476c31707065f0c0298095.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/e9d6b0f6605af53ddf744ec44b943d45a38ceb4d809abb1a5799bbc060c6ed35.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/ebd83b97de43c402a2cbbbfd101a6a86962d878b95ac846054fbeec67590ebee.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/ec583c03604e34155abcab5c7da9b487842835b026b7f9019eec6e0d821cd34e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/edd81f7122728124a29ad6e23da393efab946997cb89093e01338133a79fd6ea.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/f137b78b44a38e23a9535caae87e94d2abefc299bf907c5299f497ae4623e836.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/f6f00e123274a19d7537c10a1647a70b5af908c1f74d54e421d87992502e8bbb.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/f7ea88dba751c0a4a7cfa8476914930913dbbecaf8deeb8824424bdc53e97bee.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/f9f4a6b40309b2760af95bd986d42afc4060b7014e411117e379e078fbcadc6e.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/fb46dbd20aecf2e74e68da4db35ca213658c48637f9c5a5dcac4600a7b9869a9.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/fb5e630f0e1956a36556a64b8783153e89fd7e861a5c86e1e6298c2c1fbb65f9.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/fb6c90738a301e382577624b107339044c2c873237115031e586fbbd40c4b735.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/fd03602a98da0688840f1e0a540b6530545def78cabadfd9aacf213cc995f2d0.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/fe7953d3bd9c749c85a8da7895aa3332360edb0da4cf5406e14967a6b90d4c9c.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/ff48b634fbae5b0fb253692f20f78a28f6bc6c19bb1b1c3d4b0347350f4f0dba.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/reasons/ffe440594df3780e31080b66bf39fdf1865db725b3434084be051ce946802396.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/recommendations_100_test.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/score_scaling_test.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/top3_reasons_cards_test.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/top3_reasons_test.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_by_source/09_union_rrf_80_20/top3_scores_100_test.csv` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/reasons_generation_only/.DS_Store` | 자동 생성 캐시 또는 OS 메타데이터 |
| `outputs/current_run/selected_experiment.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/sonwh_restore_manifest.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/book_author_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/book_author_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/book_publisher_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/book_publisher_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/code_rqvae_k16_l1_1_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/code_rqvae_k16_l1_1_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/comment_post_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/comment_post_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/post_book_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/post_book_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/post_room_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/post_room_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/room_book_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/room_book_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_alias_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_alias_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_book_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_book_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_book_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_book_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_comment_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_comment_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_follow_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_follow_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_post_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_post_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_post_like_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_post_like_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_room_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_room_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_saved_feed_b_t.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/current_run/split/user_saved_feed_b_tr.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_kmeans8_l2_seq_result/ga_instance_directed.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_kmeans8_l2_seq_result/genetic_directed.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_kmeans8_l2_seq_result/statistical_significans_directed_graph_optimized.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_kmeans8_l2_seq_result/statistical_significans_graph-based_uniform.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_kmeans8_seq_result/ga_instance_directed.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_kmeans8_seq_result/genetic_directed.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_kmeans8_seq_result/statistical_significans_directed_graph_optimized.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_kmeans8_seq_result/statistical_significans_graph-based_uniform.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_rqvae16_l2_seq_result/ga_instance_directed.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_rqvae16_l2_seq_result/genetic_directed.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_rqvae16_l2_seq_result/statistical_significans_directed_graph_optimized.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_rqvae16_l2_seq_result/statistical_significans_graph-based_uniform.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_rqvae16_seq_result/ga_instance_directed.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_rqvae16_seq_result/genetic_directed.json` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_rqvae16_seq_result/statistical_significans_directed_graph_optimized.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `outputs/our_data_union_code_rqvae16_seq_result/statistical_significans_graph-based_uniform.pickle` | 생성된 프로필·추천·설명·분할·평가 및 이전 실험 결과 |
| `run_hybrid_experiment.py` | 과거 학습·평가·비교·발표 전용: 현재 추천 경로에서 참조하지 않음 |
| `test_contents.py` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `test_hybrid.py` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `test_reason_routing.py` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `test_recommendation_reasons.py` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `test_sentence_grounding.py` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `test_structured_profiles.py` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `test_transition_explanations.py` | 테스트 또는 과거 코드북 비교 실험용 파일 |
| `viz/build_viz.py` | 발표·분석용 시각화 코드 |
| `viz/ppr_viewer.html` | 발표·분석용 시각화 코드 |
| `viz/template.html` | 발표·분석용 시각화 코드 |
