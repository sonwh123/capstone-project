# 사용자 프로필과 콘텐츠 점수

현재 설정은 `contents_config.json`입니다. 원문은 `data/ours/raw_text/`, 관측 시점별
분할은 `outputs/current_run/split/`, 프로필·임베딩·콘텐츠 점수는
`outputs/current_run/contents/`에 보존했습니다.

- 책 임베딩: `data/ours/embeddings/books_bge-m3.npz`
- 사용자 프로필 벡터: `outputs/current_run/contents/user_profiles.npz`
- 사용자 자연어/구조화 프로필: `outputs/current_run/contents/profiles/`
- 프로필 생성에 쓴 관측 근거: `outputs/current_run/contents/requests.json`
- 관심 항목 임베딩: `outputs/current_run/contents/interest_vectors_*.npz`
- 전체 콘텐츠 점수: `outputs/current_run/contents/scores_all_ppr.csv`

위 값들은 Hybrid ablation·PPR/Hybrid Top3·추천 이유 생성에 필요해 보존했습니다.
기존 콘텐츠 단독 Top3 표시용 CSV와 완료된 프로필의 과거 실패 기록만 휴지통으로 옮겼습니다.

재생성이 필요한 경우의 단계는 6번 입력 준비 → 7번 LLM 프로필 생성 → 8번 임베딩 →
9번 콘텐츠 평가입니다. 현재 결과를 보는 데 다시 실행할 필요는 없습니다.
실행 전에는 파일이 이미 있는지 확인해 불필요한 API 사용이나 결과 덮어쓰기를 피하세요.
발표 자료와 이후 단계 명령은 [README.md](README.md), 추천 이유 작성 방식은
[RECOMMENDATION_REASONS.md](RECOMMENDATION_REASONS.md)를 참고하세요.
