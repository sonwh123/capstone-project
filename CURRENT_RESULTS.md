# 현재 발표용 결과

정리된 파일 위치와 실행법은 [PRESENTATION.md](PRESENTATION.md)를 참고하세요.

1. Hybrid ablation test: `outputs/current_run/presentation/experiment_results_test.csv`
2. PPR only Top3: `outputs/current_run/experiments/10_ppr_only/ppr_top3_profiles_test.csv`
3. Hybrid09 Top3: `outputs/current_run/experiments/09_union_rrf_80_20/hybrid_top3_profiles_test.csv`
4. 최근 생성된 Hybrid09 이유: `outputs/current_run/reasons_generation_only/09_union_rrf_80_20/top3_reasons_cards_test.csv`

새 프롬프트 방식은 코드만 반영된 상태이며 출력 예정 위치는
`outputs/current_run/reasons_by_source/09_union_rrf_80_20/`입니다.
최근 생성 완료본과 혼동하지 마세요. 이번 파일 정리에서 API 호출·실험은 하지 않았습니다.

모든 00~10번 ablation의 `evaluation_all.json`, 해당 설정 및 비교표를 보존했습니다.
원문 검토 사례와 기존 발표용 분석 보고서는 `outputs/current_run/presentation/`에 있습니다.
해당 사례 설명은 수작업 검토본이며 새 프롬프트의 전체 생성 결과를 의미하지 않습니다.

검증 기준 선택은04, 테스트 종합 수치를 보고 고른 발표 비교안은09입니다.
테스트로 고른09의 성능을 독립적인 최종 검증 결과로 표현하지 않습니다.

이동·복구 내역: `outputs/current_run/cleanup_manifest.json`
