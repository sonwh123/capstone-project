# 근거 유형별 추천 이유 생성

현재 흐름은 **기존 근거 준비 → 유형별 LLM 생성 → JSON·CSV 저장**입니다.
PPR/Hybrid 점수와 추천 순위, 경로 추출 방식은 바꾸지 않습니다.
별도 LLM 검증·품질 탈락·자동 수정은 실행하지 않습니다.

## 유형 분기

- 입력 `both`: 실제 활동과 설명 경로, 활동 내용과 책 내용의 연결을 함께 사용합니다.
- 입력 `path`: 확인 가능한 활동·관계 경로 중심으로 설명하며 세부 취향을 단정하지 않습니다.
- 입력 `content`/`insufficient`: **전체 사용자 프로필과 추천 책 소개**를 비교합니다.
  유사도 필터를 통과하지 않은 프로필 관심도 전달됩니다. 설명할 연결이 있으면
  최종 `reason_source=content`로 저장합니다. 근거가 약하면 아래 대체 설명을 사용합니다.
- 최종 `book_info`: 개인화 연결 없이 책의 주제·내용·실제 저자/출판사 정보로 안내합니다.
- 최종 `default`: 책 정보도 없을 때 상세 정보 확인을 권하는 중립적인 안내입니다.

최종 결과의 `insufficient` 빈 이유는 사용하지 않습니다. LLM이 빈 결과를 반환하면
추가 호출 없이 코드가 책 안내/기본 안내로 대체합니다. API·JSON 오류는 기존처럼
실패 파일로 기록하므로 이 경우는 내용 연결 부족과 구분해야 합니다.

`book_info`/`default`는 `personalized=false`이며 개인화된 이유처럼 표시하지 않습니다.
`available_source`는 최초 수집 상태, `generation_route`는 사용한 생성 분기,
`reason_source`/`explanation_type`은 최종 설명 유형입니다.
`fallback_reason`은 개인화 대신 책 안내/기본 안내를 선택한 이유입니다.

## 입력과 문구

14번은 관측 시점에 맞춰 이미 만든 `user_profile`, `user_profile_text` 전체와
기존 경로·선별 콘텐츠를 준비합니다. 프로필은 원문 발언과 구분합니다.
책 소개와 제목·저자·출판사도 전달합니다. 현재 books.csv에는 인기·수상 검증 정보가
없으므로 '유명한 책이라 추천' 등의 문구를 만들지 않습니다. 추후 실제 best_seller
필드가 제공되면 등록된 사실을 활용할 수 있지만 판매량·유명세를 추가 추정하지 않습니다.

문구 목표는 해요체·개조식 3개·공백 포함20~30자입니다. 개인화 설명은
관심 → 책과의 연결 → 기대 도움, 책 안내는 내용 → 특징 → 읽어볼 포인트 순서입니다.
문장별 근거 ID·발췌·경로는 추적용이며 생성 이후 별도 검증하지 않습니다.

## 실행

```bash
cd /Users/yeeunkim/Documents/capstone-project
python 14_prepare_recommendation_reasons.py recommendation_reasons_config.json --stage test
python 15_generate_recommendation_reasons.py recommendation_reasons_config.json --stage test
```

변경 후에는 14번부터 실행해야 전체 프로필이 들어갑니다. test 사용자62명의 Top3
총186건이 대상이며, 이전 insufficient 항목도 프로필 비교를 위해 생성 대상에 포함합니다.
새 결과 폴더는 `outputs/current_run/reasons_by_source/09_union_rrf_80_20/`로 이전 결과와 분리합니다.

- `top3_reasons_cards_test.csv`: 사용자별 Top3 제목·문구·최종 유형·개인화 여부·대체 사유
- `top3_reasons_test.csv`: 위 정보와 책 소개·경로·문장별 참조를 포함한 상세 결과
- `reasons/`: 추천 건별 결과 JSON
- `failed_reasons/`: API·JSON 실행 오류

완료 항목은 건너뛰며 `--retry-failed`로 실행 오류 항목만 재시도합니다.
이번 변경에서는 실제 근거 준비·LLM 호출·추천 실험을 실행하지 않았습니다.


## 코드에서 프롬프트 분리

`sentence_grounding.generate_only`가 `available_source`로 초기 작업을 선택합니다.
`both`는 both.txt, `path`는 path.txt, content/insufficient는 profile_book.txt를 사용합니다.
LLM이 `connection_found=false`를 반환하면 코드가 다음 작업을 선택합니다.

- both/path → 연결이 없으면 profile_book → 연결이 없으면 book_info
- content/insufficient → profile_book → 연결이 없으면 book_info
- 프로필이 없으면 profile_book 호출을 생략합니다.
- 책 정보가 없으면 LLM 호출 없이 중립적인 default 안내를 만듭니다.

프롬프트 파일은 `prompts/recommendation_reasons/`의 common.txt, both.txt,
path.txt, profile_book.txt, book_info.txt입니다. common은 출력 형식과 공통
작성 원칙만 담고, 각 작업 파일은 그 작업만 지시합니다. 모델이 다른 설명
유형을 직접 골라 작성하지 않습니다. 연결 유무는 생성 응답이며 별도 검증 호출이 아닙니다.

전환이 있을 때만 생성 호출이 추가됩니다. 경로 작업부터 시작하면 최대3회,
프로필 작업부터 시작하면 최대2회입니다. 자동 품질 수정은 없습니다.
`generation_steps`에 실제 호출 경로·원문 응답·단계별 usage를 저장합니다.
모든 프롬프트 파일이 요청 키에 포함되므로 문구를 수정한 후에는 14번부터
다시 실행해야 합니다. 이번 변경에서는 실제 생성이나 추천 실험을 실행하지 않았습니다.

## 파이프라인이 기록하는 생성 이력

`generation_log_test.csv`는 추천 건당 한 행입니다. `top3_reasons_cards_test.csv`와
상세 CSV에도 주요 기록이 포함됩니다.

- `initial_source`: 14번의 최초 근거 분류
- `initial_route`: 코드가 선택한 최초 생성 작업
- `pipeline_path`: 실제 거친 작업 순서(건너뛴 작업도 기록)
- `final_route`: 실제 문구가 완성된 최종 작업
- `generation_method`: llm / template / failed
- `used_fallback`, `fallback_codes`, `fallback_events`: 코드상 전환 여부·사유·출발/도착 단계
- `llm_call_count`: 실제 API 호출 시도 횟수
- `pipeline_trace`: 단계별 generated / no_connection / skipped / error 등 상태

`reason_source`와 `explanation_type`도 코드의 최종 작업에서 결정합니다.
`profile_book` 작업은 content로 표시합니다. 모델의 자기 분류는 `llm_reason_source`에만
별도로 보관하며 최종 생성 방식의 판정에 사용하지 않습니다.

예: `path -> profile_book -> book_info`, final_route=book_info, used_fallback=true.
이는 path 작업과 프로필 비교에서 연결을 만들지 못해 실제 책 안내 작업으로 전환했다는 뜻입니다.
`model_reported_no_connection`은 모델이 연결 없음으로 응답해 코드가 전환했다는 기록이며,
별도 검증으로 연결 부재를 증명했다는 뜻은 아닙니다. API 오류는 `error`로 구분합니다.
모델의 자유 서술 사유는 단계별 llm_fallback_reason에 보관하고, 코드의 전환 사유와 섞지 않습니다.

원하는 경우 아래 명령으로 이전 이유 결과만 삭제하고 다시 생성할 수 있습니다.
원문·프로필·임베딩·PPR/Hybrid 추천 결과는 삭제하지 않습니다.

```bash
cd /Users/yeeunkim/Documents/capstone-project
rm -rf outputs/current_run/reasons_generation_only/09_union_rrf_80_20 \
       outputs/current_run/reasons_by_source/09_union_rrf_80_20
python 14_prepare_recommendation_reasons.py recommendation_reasons_config.json --stage test
python 15_generate_recommendation_reasons.py recommendation_reasons_config.json --stage test
```

이번 이력 기록 변경에서는 위 삭제·전체 생성 명령을 실행하지 않았습니다.


## 간단 Top3 CSV 형식

`top3_reasons_cards_test.csv`는 사용자당 한 행, 총10개 열로 출력합니다.

`user_id, top1_title, top1_reason, top1_method, top2_title, top2_reason, top2_method, top3_title, top3_reason, top3_method`

책마다 이유 세 문장은 reason 한 셀 안에 줄바꿈으로 묶습니다. method는 파이프라인의
실제 final_route(path, both, profile_book, book_info, default)이며 모델의 자기 분류를 쓰지 않습니다.
실행 실패는 failed, 아직 처리하지 않은 건 pending, 과거 결과에 실행 기록이 없으면 unrecorded로 표시합니다.
상세 이력은 기존 상세 CSV와 generation_log_test.csv에 유지합니다.
이번 형식 변경에서는 실제 추천 생성이나 기존 결과 재출력을 실행하지 않았습니다.

## 100점 표시 점수 — RRF 이론적 최고점 기준

사용자별 min–max 대신 이론적 최고값으로 환산합니다. 가중치 합이1인 RRF에서
최고값은 1/(c+1)이므로 `score = 100 * RRF * (c+1)`입니다.
현재 c=60일 때 score=6100*RRF이며, 두 신호가 모두 있을 때 각각1위인 책이100점입니다.
사용자별1위를 자동으로100점으로 만들지 않습니다. 추천 순위와 원점수는 유지합니다.
표시 점수는 추천 확률을 뜻하지 않습니다.

```bash
python 18_export_recommendation_scores.py recommendation_reasons_config.json --stage test
```

LLM·임베딩·그래프 재계산 없이 기존 RRF 점수와 생성된 이유를 읽습니다.
결과 폴더는 recommendation_reasons_config.json의 output_dir입니다.

- top3_scores_100_test.csv: user_id,rank,book_id,title,score,reason,method
- recommendations_100_test.json: 사용자별 Top3 {book_id,score,reasons}
- score_scaling_test.json: 내부 환산식과 입력 해시

전달용 CSV/JSON에는 원점수·최솟값·최댓값이 없습니다.
원래 RRF 점수는 원본 실험 파일에 그대로 남아 있습니다.
