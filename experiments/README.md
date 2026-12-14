# 현재 결합 추천 실험

입력은 모두 contents_config.json(독서방+구조화 프로필), 기존 RQ-VAE16 관계
가중치, PPR damping0.8이다. 출력은 outputs/current_run/experiments/<ID>/이다.
비율은 PPR:콘텐츠다. 이전 결과 폴더는 삭제했다.

| ID | 후보 | 순위 계산 |
|---|---|---|
| 00_minmax_80_20 | PPR30+콘텐츠10 합집합 | min-max80:20 |
| 01_minmax_50_50 | 동일 합집합 | min-max50:50 |
| 02_percentile_50_50 | 동일 합집합 | 동점 평균 순위 백분위50:50 |
| 03_ppr30_content_rerank | PPR30 | 콘텐츠100% |
| 04_ppr30_weighted_80_20 | PPR30 | min-max80:20 |
| 05_ppr30_weighted_50_50 | PPR30 | min-max50:50 |
| 06_full_weighted_80_20 | 전체 미관측 책 | min-max80:20 |
| 07_full_weighted_50_50 | 전체 미관측 책 | min-max50:50 |
| 08_union_rrf_50_50 | PPR30+콘텐츠10 합집합 | RRF50:50,c=60 |
| 09_union_rrf_80_20 | 동일 합집합 | RRF80:20,c=60 |
| 10_ppr_only | PPR30 | PPR100% |

```sh
python run_hybrid_experiment.py 09_union_rrf_80_20
python run_hybrid_experiment.py 04_ppr30_weighted_80_20 --stage val
python compare_hybrid_experiments.py
```

min-max·백분위는 전체 미관측 카탈로그를 기준으로 계산한다. 동점 백분위는
평균 순위를 사용하고 최소·최대 평균 순위를0~1로 맞춘다. RRF는 전체 목록의
경쟁 순위(동점1,1,3)를 사용한다. 그래프에 없는 책의 PPR 기여도는0이다.
프로필이 없으면 PPR로 대체하는 코드가 있으나 현재104건에는 빈 프로필이 없다.

각 폴더에는 evaluation_all.json, candidate_scores_all.csv,
recommendations_all.csv, 제목·소개·프로필을 포함한 Top3/Top10 CSV가 있다.
전체62명 추천 차이는 current_run/analysis, 발표용5개 사례는
current_run/presentation에 저장했다. 동일한 평가 대상·정답·PPR 기준 순위로
비교했으며 val42/test62명이다.

검증 종합 선택은04, 테스트 종합 결과의 발표용 비교는09다. 상세 수치는
CURRENT_RESULTS.md와 current_run/presentation/발표용_분석보고서.md를 참고한다.
테스트 기준으로 선택한 결과를 독립적인 최종 검증이라고 표현하지 않는다.
