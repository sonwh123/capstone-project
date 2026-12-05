# 사용자 활동 콘텐츠 기반 추천

test/contents 브랜치의 독립 콘텐츠 추천 단계입니다. 기존 GA/PPR 실행 파일을 재사용합니다.
기본 설정은 통합 5채널 정답, 단일 val 및 test입니다. 순차 val 증강은 사용하지 않습니다.
평가 목표는 사용자–책 최초 접촉입니다.

## 실행

기존 실행 환경에 openai, sentence-transformers가 필요합니다. 프로젝트 루트에서 실행합니다.

    python 6_prepare_contents.py contents_config.json

OPENAI_API_KEY를 환경에 설정한 후 작은 단위로 생성·검토합니다.

    python 7_generate_user_profiles.py contents_config.json --limit 3

검토 후 아래 명령으로 나머지를 생성합니다. 완료된 프로필은 재호출하지 않습니다.

    python 7_generate_user_profiles.py contents_config.json
    python 8_embed_user_profiles.py contents_config.json
    python 9_contents_evaluation.py contents_config.json --stage val
    python 9_contents_evaluation.py contents_config.json --stage test

LLM 기본 모델은 gpt-4.1-mini입니다. config에서 변경할 수 있습니다.
API 호출은 step 7에서만 발생합니다. 모델·프롬프트·근거가 바뀌면 별도 캐시 키를 사용합니다.
step 8은 책 임베딩과 동일한 BAAI/bge-m3를 사용합니다.
기존 책 NPZ에는 모델 메타데이터가 없으므로 파일과 설정의 일치 여부를 확인해야 합니다.

## 입력과 시간 기준

- raw_text/books.csv — book_id,title,description
- raw_text/posts.csv — post_id,user_id,book_id,room_id,content,created_at
- raw_text/comments.csv — comment_id,post_id,user_id,post_type,content,created_at
- processed/saved_books.csv, saved_feeds.csv, post_likes.csv의 행동 시각과 연결합니다.
- 방 설명과 방 참여는 프로필 입력에서 제외합니다. 본인 글은 본문을 사용합니다.
- 댓글은 기존 범위와 동일하게 본인이 작성한 FEED 댓글만 사용합니다.
- 평가 사용자의 val/test 정답 시각보다 엄격히 이른 행동만 수집합니다.
- 게시글 생성 시각도 확인하고, 댓글 원글은 사용자 의견과 구분된 문맥으로 제공합니다.
- 동일 글의 저장/좋아요/작성은 본문 한 개와 여러 행동으로 묶습니다.
- 최신 60개 근거, 원문 최대 2000자입니다. 설정에서 조정 가능합니다.
- 통합 정답 user_book을 관심 근거로 복사하지 않고 실제 저장·피드 행동을 수집합니다.
- 현재 원문에는 수정 이력과 책 생성일이 없습니다. 과거 원문/당시 카탈로그를 완전히 복원할 수 없는 스냅샷 평가입니다.

## 프로필과 콘텐츠 점수

contents_lib.SYSTEM_PROMPT가 전체 프롬프트입니다.
LLM은 관심 주제, 명시적 긍정 선호와 독서 목적, 범위가 명시된 부정 의견을
근거 ID와 함께 생성합니다. 입력 외 ID는 거부합니다.
부정 의견은 프로필에 보존하고 긍정 유사도 임베딩에서는 제외합니다.
근거가 없는 사용자는 빈 프로필을 저장하고 평가 분모에서 제외하지 않고 0점 처리합니다.

관심·긍정 선호 문장을 동일 임베딩 모델로 변환하고 L2 정규화합니다.
기존 책 임베딩과 내적으로 코사인 점수를 구합니다. 동점은 책 ID로 정렬합니다.
추천 후보는 raw_text의 전체 책 목록이며 PPR 그래프에 없는 책도 포함됩니다.

기본 --cohort ppr은 기존 평가와 같이 그래프에 존재하는 사용자만 대상으로 합니다.
프로필이 없는 사용자는 선택한 집단의 분모에 유지합니다.
기존 PPR처럼 학습 그래프에서 사용자와 직접 연결된 책을 추천에서 제외합니다.
--cohort all로 그래프에 없는 사용자까지 별도 평가할 수 있습니다.
사용자별로 val 시점과 test 시점의 프로필을 생성하며, 동일 입력의 기존 캐시는 재사용합니다.

## 출력

outputs/contents_single_val_split과 outputs/contents_result를 사용합니다. 기존 프로필 캐시는 보존합니다.

- requests.json — 실제 LLM 메시지, 근거, 평가 시각, 정답, 추천 제외 목록
- manifest.json — 설정 스냅샷, 카탈로그와 fold별 정답 수
- profiles/<hash>.json — LLM 프로필, 임베딩 입력, 모델과 API 사용량
- user_profiles.npz — 프로필 키와 사용자 벡터
- embedding_manifest.json — 모델, 책 임베딩 해시, 프로필 입력 해시
- scores_<stage>_<cohort>.csv — 사용자–책 콘텐츠 점수와 순위
- evaluation_<stage>_<cohort>.json — MRR/HR@3,5,10, 사례별 순위와 누락 집계
- statistical_significans_contents_*.pickle — 기존 평가와 동일한 5개 배열 튜플

프로필을 수정하면 step 8을 다시 실행합니다. 검증 실패 응답은 별도 기록하고 다음 항목을 처리합니다.
검증 결과로 설정을 선택한 뒤 테스트를 평가합니다.

## 검증

    python -m unittest test_contents.py

인공 fixture로 미래 기록 제외, 중복 행동, 근거 ID 검증, 부정 의견 분리,
평가 분모와 지표 계산을 확인합니다. fixture 수치는 실제 모델 성능이 아닙니다.


## .env 설정과 자연어 프로필 검토

프로젝트 루트의 .env에 아래 형식으로 API 키를 설정합니다.

    OPENAI_API_KEY=발급받은_API_키

.env.example을 복사한 후 값을 바꿔도 됩니다. .env는 Git에서 제외됩니다.
실행 환경에 이미 OPENAI_API_KEY가 있으면 환경 값을 우선합니다.
추가 라이브러리 python-dotenv가 필요합니다.

먼저 테스트 대상 프로필 1개만 생성해 자연어를 검토합니다.

    python 7_generate_user_profiles.py contents_config.json --stage test --limit 1

프로필은 JSON과 사람이 읽을 수 있는 TXT로 저장되며 콘솔에도 출력됩니다.
이 명령은 임베딩을 수행하지 않습니다. 검토 후 전체 프로필을 생성하고
별도 8단계로 임베딩합니다. TXT는 검토용이며 수동 수정은 JSON의
profile 필드에서 해야 합니다.


## 검증 실패의 기록 및 선택적 수정

일반 생성 중 형식/근거 검증 실패가 발생하면 failed_profiles/<key>.json에
검증 사유, 원본 응답, 수정 가능한 profile, 허용 근거 ID와 시도 이력을 남기고
다음 사용자를 계속 처리합니다. 일반 재실행은 실패 기록과 성공 캐시를 건너뜁니다.

기록된 실패만 LLM으로 한 번씩 수정 요청합니다.

    python 7_generate_user_profiles.py contents_config.json --retry-failed

한 건만 선택할 수 있습니다.

    python 7_generate_user_profiles.py contents_config.json --retry-failed --profile-key 실패파일의키

수정 요청에는 기존 입력/실패 응답/구체적 검증 사유/허용 ID를 전달하며,
정상 항목을 유지하고 오류 항목만 수정하도록 지시합니다. 수정 후에도 동일 검증을 적용합니다.
실패하면 자동 반복하지 않고 갱신된 사유를 남깁니다. --limit은 성공 수가 아닌 요청 횟수입니다.

failed_profiles JSON의 최상위 profile을 직접 수정한 뒤 API 없이 재검증할 수도 있습니다.

    python 7_generate_user_profiles.py contents_config.json --accept-fixed --profile-key 실패파일의키

검증이 통과하면 profiles에 정상 파일을 저장하고 실패 기록은 resolved로 남깁니다.
attempts의 원본 응답은 보존되므로 이력과 수동 수정 내용을 구분할 수 있습니다.
이전 버전에서 저장 전에 중단된 응답은 복구할 수 없으며 일반 재실행 시 새로 생성합니다.


## 단일 val 구성

가장 마지막 사용자–책 접촉은 test, 그 이전 접촉은 val로 유지합니다.
추가 과거 시점(val2, val3 등)은 프로필 생성 및 평가에 사용하지 않습니다.
val 프로필은 val 정답 이전 활동, test 프로필은 test 정답 이전 활동으로 만듭니다.
기존 val1 및 test와 입력이 같은 프로필은 해시가 같아 재사용합니다.
이전 순차 val의 나머지 캐시와 실패 기록은 보존되지만 현재 requests에 없는 키는 처리하지 않습니다.
설정 변경 후 6단계를 다시 실행해야 합니다. 그 후 7단계 실행 및 프로필 확인을 마친 뒤
8단계를 다시 실행해 현재 요청에 해당하는 벡터를 생성합니다.
