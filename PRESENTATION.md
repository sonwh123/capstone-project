> sonwh 작업 파일은 Git 기록과 대조해 복구했습니다. 원본 README는 `README.md`, 발표 자료 안내는 이 문서입니다. 원본 데이터·코드북 실험 설정·기존 GA 결과를 앞으로의 정리 대상에서 제외합니다. 복구 목록은 `outputs/current_run/sonwh_restore_manifest.json`에 있습니다.

# Capstone — 발표용 결과와 재현 코드

발표에 사용할 결과와 이를 생성하는 입력·코드만 중심으로 정리했습니다.
이전 실험 파일은 영구 삭제하지 않고 macOS 휴지통으로 이동했습니다.

## 발표 자료 바로가기

| 자료 | 파일 |
|---|---|
| **Hybrid ablation test 성능표** | [experiment_results_test.csv](outputs/current_run/presentation/experiment_results_test.csv) |
| **PPR only Top3 — 사용자 프로필·책 제목·소개** | [ppr_top3_profiles_test.csv](outputs/current_run/experiments/10_ppr_only/ppr_top3_profiles_test.csv) |
| **Hybrid 실험09 — 후보 합집합·RRF 80:20 Top3** | [hybrid_top3_profiles_test.csv](outputs/current_run/experiments/09_union_rrf_80_20/hybrid_top3_profiles_test.csv) |
| **Hybrid09 추천 이유 — 최근 생성 완료본** | [top3_reasons_cards_test.csv](outputs/current_run/reasons_generation_only/09_union_rrf_80_20/top3_reasons_cards_test.csv) |

상세 추천 이유는 같은 폴더의 `top3_reasons_test.csv`와 `reasons/` JSON에 있습니다.
최근 생성 완료본은 이전 생성 방식의 결과입니다. 유형별 프롬프트를 분리한
최신 코드의 결과 위치는 `outputs/current_run/reasons_by_source/09_union_rrf_80_20/`이며,
아직 생성하지 않았습니다. 이번 정리에서는 추천 실험이나 API 호출을 실행하지 않았습니다.

## 보존한 결과

- `outputs/current_run/experiments/00...10/evaluation_all.json`: 모든 ablation의 요약·라벨별 평가
- `outputs/current_run/experiments/comparison.csv`: ablation 전체 비교표
- `outputs/current_run/experiments/09_union_rrf_80_20/`: Hybrid09 점수·추천·Top3
- `outputs/current_run/experiments/10_ppr_only/`: PPR 점수·추천·Top3
- `outputs/current_run/presentation/`: 성능표, 수작업 검토 사례, 발표용 분석 보고서
- `outputs/current_run/analysis/`: PPR와 Hybrid의 전체 Top3 비교

00~08번은 ablation 성능 확인용 평가 JSON과 재실행 설정을 남겼습니다.
이 방식들의 중복 Top3·Top10·후보별 점수 CSV는 휴지통으로 이동했습니다.
09·10번은 현재 결과를 다시 분석·출력하는 데 필요한 후보별 점수와 추천 CSV까지 보존했습니다.

## 보존한 입력과 모델

- `data/ours/raw_text/`: 책·포스트·댓글·독서방 원문
- `data/ours/processed/`: 실제 사용 중인 관계 데이터와 RQ-VAE K16·1단계 책 코드
- `data/ours/embeddings/books_bge-m3.npz`: 책 임베딩
- `outputs/current_run/contents/`: 관측 시점별 프로필, 요청 원문, 사용자·관심 임베딩, 콘텐츠 점수
- `outputs/current_run/split/`: 학습·검증·테스트 분할과 관계별 그래프 데이터
- `models/ppr/union_code_rqvae16/genetic_directed.json`: 사용 중인 PPR 관계 가중치
- `third_party/autograph/`, `embed_books.py`, `make_book_codes.py`: 임베딩·코드북 생성 지원 코드

## 주요 코드

| 파일 | 역할 |
|---|---|
| `6_prepare_contents.py` | 사용자 활동·원문과 프로필 입력 준비 |
| `7_generate_user_profiles.py`, `7b_generate_user_profiles_batch.py` | 사용자 프로필 생성 |
| `8_embed_user_profiles.py` | 프로필 임베딩 |
| `9_contents_evaluation.py` | 콘텐츠 점수 계산 |
| `11_hybrid_evaluation.py` | PPR·콘텐츠 결합 및 평가 |
| `12_export_hybrid_profiles.py` | 제목·소개·프로필을 포함한 Top3 출력 |
| `13_export_ppr_top3.py` | PPR only Top3 출력 |
| `14_prepare_recommendation_reasons.py` | Hybrid09 설명용 경로·전체 프로필·책 정보 준비 |
| `15_generate_recommendation_reasons.py`, `15b_generate_recommendation_reasons_batch.py` | 유형별 프롬프트로 추천 이유 생성 |
| `17_compare_current_recommendations.py` | PPR와 Hybrid 추천 비교 |
| `graph_lib.py`, `contents_lib.py`, `hybrid_lib.py`, `sentence_grounding.py` | 공통 처리 |
| `prompts/recommendation_reasons/` | both·path·프로필 비교·책 안내 프롬프트 |

`experiments/`의 00~10번 설정은 ablation 정의이므로 모두 보존했습니다.

## 재실행 명령

```bash
# Hybrid09 평가 / Top3
python 11_hybrid_evaluation.py experiments/09_union_rrf_80_20.json --stage all
python 12_export_hybrid_profiles.py experiments/09_union_rrf_80_20.json --stage test --top-n 3

# PPR only 평가 / Top3
python 11_hybrid_evaluation.py experiments/10_ppr_only.json --stage all
python 13_export_ppr_top3.py --stage test

# 기존 ablation 평가 결과를 모아 비교표 출력
python compare_hybrid_experiments.py

# 최신 방식 추천 이유 생성 — API 사용
python 14_prepare_recommendation_reasons.py recommendation_reasons_config.json --stage test
python 15_generate_recommendation_reasons.py recommendation_reasons_config.json --stage test
```

위 명령들은 정리 과정에서 실행하지 않았습니다. 현재 결과를 볼 때는 상단 표의 CSV를 열면 됩니다.
검증 기준 선택과 테스트 결과를 보고 고른 발표 비교안은 구분해야 합니다.
선택 기록은 `outputs/current_run/selected_experiment.json`에 보존했습니다.

## 휴지통과 복구 기록

이동 위치: `/Users/yeeunkim/.Trash/capstone-project_cleanup_20261207_230501/`

[cleanup_manifest.json](outputs/current_run/cleanup_manifest.json)에 원래 위치·휴지통 위치·파일 수·크기,
보존 파일의 SHA-256을 저장했습니다. 동일 기록은 휴지통 폴더의 `CLEANUP_MANIFEST.json`에도 있습니다.
복구하려면 해당 기록의 `trash_path` 항목을 `original` 위치로 옮기면 됩니다.
`.git`, `.env`, 원문, 사용 중인 임베딩·가중치는 보존했습니다.
