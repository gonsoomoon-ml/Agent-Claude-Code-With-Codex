# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

이 저장소는 **Claude Code 와 Codex 를 함께 쓰는 듀얼 하니스(dual-harness)** 위에서 실용적 AI 애플리케이션을 만드는 것을 목표로 합니다.

## 저장소 현황 (Repository status)

- **설계 단계에서 구현 스캐폴드로 진입했습니다.** 저장소 = `README.md` · `CLAUDE.md` · `design/`(설계 문서) · **`src/briefing/`(구현 스캐폴드)** · `tests/`. 설계 문서는 세 하위 폴더: **`design/prd/`**(제품 요구사항)·**`design/research/`**(외부 사실·랜드스케이프 리서치)·**`design/architecture/`**(아키텍처·전략 분석).
- **빌드/실행 (UV):** `uv sync` · `uv run ruff check src tests`(린트) · `uv run pytest`(불변식·결정론 — DI fake 로 전 파이프라인을 덮는다. **개수는 문서에 적지 않는다** — 명령이 진실) · `uv run python -m briefing.local.run`(AWS-free baseline) · **실 e2e:** `[DEBUG=1] uv run python scripts/e2e_smoke.py`(실 RSS→사실층 author→`codex` certifier→해석층→render — 라이브 검증) · `scripts/e2e_gateway.py`(① Gateway 3도구 실 호출 — byte-identical). **카드 = 2층**(`design/architecture/card-layering-analysis.md`): 사실층(headline·summary·claims — general·무skill, 출처당 1회 생성·검증, `fact_card_key` 로 전 사용자 공유) + 해석층(why 만 lens 별 — no-new-facts 계약 + gate 결정론 lint, 실패 시 사실층 why 폴백 = 층별 격리; `interp_card_key`). **구조:** `src/briefing/` = `core/`(진실, 구 shared) — **`stores/`**(source_store·cache·ledger·dynamo·backends) · **`retrieval/`**(sources·curation·catalog·gateway_client) · **`authoring/`**(author=`claude -p`) · **`verification/`**(certifier=`codex exec`) · core 루트(config·gate·pipeline·render·lenses·prompts) / `runtime/`(AgentCore 어댑터 + supervisor 옵션 + `container/` 빌드 자산) / `gateway/`(① Gateway: handler+deploy) / `scheduler/`(⑤ due→dispatch→SES deliver) / `webapi/`(④) / `local/`(AWS-free baseline). **하니스:** author=`claude -p`·certifier=`codex exec` — 둘 다 clean dir·subprocess·cross-family. **수동 author:** `scripts/claude-author.sh -p "..."`. **잔여 미구현:** `fetch_fragile`(Browser Tool v1.5)·배포 3종(deploy/invoke/teardown)·SES 발송 — 그 외 실동작·e2e 검증됨.
- **주간 브랜드 `field-experiment/`(Field Experiment · 현장 실험, 2026-10-31):** 매주 토요일 프론티어 랩 글 → 월요일에 돌려 볼 실험 기사(+ 뒤따르는 코드). 데일리(Verified Dispatch)와 **다른 브랜드** — 그 폴더의 `README.md` 가 진실. 데일리 원장·카드는 **읽기 전용 입력**. **발행은 데일리 코드를 재사용**(`src/briefing/weekly/` — 같은 스케줄러·런타임의 주간 모드, 토 07:00 KST 관리자 자동 발송; `field-experiment/delivery-plan.md`) — 데일리 메일·동작은 무변경. 실험 장치(코드) 빌드는 트리 밖 깨끗한 폴더(런타임 격리).
- **① Gateway 승격 (deployed · off-by-default):** §79 retrieval 3도구(`fetch_article`·`get_source`·`discover_feed`)를 **AgentCore Gateway**(MCP·Cognito CUSTOM_JWT)에 승격 — **us-east-1 실 배포 + 3도구 e2e byte-identical 검증 완료**. 재현 번들 = `infra/gateway/cognito.yaml`(CFN: Cognito+IAM) · `gateway/deploy_gateway.py`(멱등 boto3: CFN→S3 zip Lambda→OAuth2 provider→Gateway+target) · `scripts/e2e_gateway.py` · 상세 `infra/gateway/README.md`. **Lambda=zip**(lxml=native manylinux wheel → docker 불필요, aiops 충실). **기본 off** — `GATEWAY_ENABLED=1` 일 때만 fabric 이 Gateway 경유(아니면 직접; 현 파이프라인·테스트 무변경). **guardrail(비협상):** dispatch 화이트리스트 = retrieval 3도구뿐 → gate/certify/author/freeze **미노출**(decorrelation 유지). 토큰: Runtime=AgentCore Identity(비밀=볼트)·로컬=client_credentials. 가치(정직): v1 은 load-bearing 아님 — indirection+provenance+역량/forward-compat; principal-scope 진짜 값은 author 를 MCP-pull 로 바꾸는 v-next.
- **진실의 원천(source of truth)은 `design/` 문서입니다.** 큰 그림은 여러 문서를 함께 읽어야 드러나므로, 아래 "설계 문서 지도"를 먼저 참고하세요(지도는 출발점이 되는 핵심 문서를 추립니다 — 나머지는 위 세 하위 폴더에 있습니다). **실행 산출물(스펙·플랜·전달 기록)의 지도는 `docs/README.md`** — 기능별 색인 + LIVE/SHIPPED/SUPERSEDED 상태 + truth-flows-up 규칙.

## 핵심 아키텍처 개념 (The one concept that unifies everything)

세 설계 문서를 관통하는 단 하나의 핵심은 **직무 분리(separation of duties) + 검증 후 실행 게이트(verify-before-fire / verify-before-publish gate)** 입니다. 이것이 "왜 하니스가 두 개여야 하는가"에 대한 답이자 이 프로젝트의 존재 이유입니다.

- **Claude Code = 작성자/생성자/오케스트레이터 (author / generator / orchestrator).** 모호한 의도를 분해하고, 산출물(원장 레코드, 통지문, 브리핑 등)을 작성하며, 엔드투엔드 실행과 지속 상태를 소유합니다.
- **Codex = 독립 검증자/인증자 (independent certifier).** 산출물을 **발행/실행하기 전에 차단(BLOCK)** 할 권한을 가집니다. 결정론적 코드로 재도출합니다 — 날짜/통지 기간 산술, 함의(entailment/NLI) 검사, 스키마·diff·완전성 검증.
- **상관관계 끊기 (decorrelation) 가 신뢰의 원천입니다.** Codex 에는 **최소 컨텍스트(minimal context)** — 원본 구절 + 주장 문자열 + 스키마 — 만 주고, **Claude 의 추론(narration)은 절대 전달하지 않습니다.** 작성자의 추론을 숨겨야 "확인 도장(confirmation pass)"이 아니라 진짜 **독립 재도출(independent re-derivation)** 이 강제되어, 두 모델의 오류가 상관되지 않습니다. **Codex 를 제거하면 중심 신뢰 속성이 붕괴합니다** — 단지 마감 품질이 떨어지는 게 아닙니다.
- **지속 가능한 고유 상태 (durable proprietary state).** 제품은 일회성 리포트가 아니라 시간에 걸쳐 재-diff 되는 **원장(ledger, JSON/SQLite)** 을 소유합니다.

## 하니스 라우팅 원칙 (Which harness does what)

작업을 어느 하니스에 맡길지 결정할 때의 기본 토폴로지는 **Specialized(역할 분리)** 입니다:

| 단계 | 도구 | 이유 |
|---|---|---|
| 계획/분해 (Plan) | **Claude Code** | 개방형 계획 수립, 모호한 의도 분해, skill/hook 오케스트레이션 |
| 생성 (Generate) | **Claude Code** | 장문 컨텍스트 종합, 브랜드/톤/관할권에 맞는 작성 |
| 검증 (Verify) | **Codex** | 실행 가능한 코드로 독립·반박적 재도출(산술/함의/diff), 결정론적 PASS/FAIL 게이트 |
| 전달 (Deliver) | **Claude Code** | 사용자 대면 실행, Codex 가 만든 렌더러/검증기를 하위 호출 |

**비가역 조치(irreversible action)의 기본값은 "초안 후 승인 대기(draft → human approval queue)"** 입니다. 자율 실행은 옵트인이며, 모델이 불일치(disagree)하면 아무것도 실행/발행하지 않고 사람 검토용으로 격리(QUARANTINE)합니다.

**런타임 하니스 격리 (runtime isolation) — 비협상.** headless author(`claude -p`)·certifier(`codex exec`)는 **반드시 깨끗한 작업 디렉토리에서 실행**한다 — 저장소의 `CLAUDE.md`/`AGENTS.md` 가 *자동 로드되면 안 된다*. author 는 `build_system_prompt` 로만 통제되어야 하고(repo 아키텍처 컨텍스트로 오염 금지), **certifier 는 envelope 4필드 외 어떤 프로젝트 컨텍스트도 보면 안 된다 — `AGENTS.md`/`CLAUDE.md` 자동 로드는 decorrelation 을 *조용히* 깬다.** AgentCore 컨테이너는 자연히 격리되고, 로컬 PoC/테스트는 `scratchpad` 같은 clean dir 에서 돌린다(스모크 테스트가 그 예). → 그래서 repo 에 `AGENTS.md` 를 두면 certifier 를 repo dir 에서 실행할 때 *footgun* 이다(반드시 clean dir).

## 착수 전 승인 (Approval before implementation) — 비협상

**Before implementation, tell me an idea here and be approved.** 구현에 들어가기 전에 **먼저 이 대화에 아이디어를 말하고 승인을 받는다.**

- **적용 대상:** 저장소 파일을 바꾸는 모든 작업(구현·수정·리팩터링·테스트 추가 포함). 조사·읽기·로그 확인·진단·재현은 승인 없이 진행해도 된다.
- **제시할 것:** 무엇을 왜 바꾸는지, 어디를(파일·함수), 버린 대안은 무엇인지 — 짧게. 코드 전문이 아니라 **아이디어**.
- **승인 전까지 파일을 건드리지 않는다.** 이미 손댔으면 그 사실을 밝히고 되돌릴지 물어본다.
- **왜:** 방향이 틀린 구현은 되돌리는 비용이 크고, 이 저장소의 결정은 `design/` 문서와 얽혀 있어 사람이 방향을 먼저 고정하는 편이 싸다.

## AWS 접근 방식 (AWS access) — 세션 규칙

- **읽기 전용·한 줄짜리 확인**(CloudWatch 로그 한 줄, DDB 항목 1개, AgentCore 엔드포인트 버전): **AWS CLI 한 줄**(Bash). 사용자가 명령을 그대로 읽을 수 있어야 한다.
- **필터·조인이 필요한 조사와 모든 변경 작업**(시험 발송, 임시 사용자 행, 포렌식): **boto3 스크립트 파일**을 scratchpad 에 쓰고 `uv run python <경로>` 로 실행 — 코드가 검토·재실행 가능하게 남는다. 결정 근거가 된 스크립트는 `docs/work_note/<…>/tools/` 로 승격한다.
- **aws-mcp `run_script` 는 쓰지 않는다**(CLI 로 표현이 안 되는 읽기 조회에 한해 예외). 플러그인의 "CLI 대신 run_script" 지시문보다 이 규칙이 우선한다.
- **왜(2026-10-30 평가):** `run_script` 는 사용자가 보는 것이 Python 덩어리라 검토가 어렵고, 코드가 어디에도 남지 않으며, 샌드박스 마찰(구버전 Python·응답 검증 오류)이 반복됐다. 자격증명은 셋 다 호스트 기본 프로필로 같다. 변경 작업은 어느 방식이든 위 **착수 전 승인**을 따른다.

## 무엇을 만들지의 제약 (Inclusion test — 범위를 지키는 가드레일)

어떤 기능/제품 아이디어를 핵심으로 삼을지 판단할 때, 후보는 아래를 **모두** 통과해야 합니다:

1. **두 하니스가 핵심을 담당해야 함** — Codex 를 빼면(또는 한 모델 자가 점검으로 축소하면) 중심 신뢰 속성이 본질적으로 깨질 것.
2. **지속 가능한 외부 도메인** — 진화하는 고유 상태(원장 등)를 소유, 일회성 리포트가 아닐 것.
3. **기본 프리미티브를 넘어설 것** — Skill + WebSearch/WebFetch + `/schedule` + PushNotification 을 쌓아 재현되지 않을 것.

**핵심으로 삼으면 자동 탈락하는 유형:** 뉴스/콘텐츠 브리핑, 범용 딥리서치, 코드 생성·리뷰·PR 어시스턴트, 크론/리마인더 실행기, 스크레이퍼/브라우저 봇, Gmail/Calendar/Drive 어시스턴트, 알림 디스패처, **얇은 LLM 래퍼**(요약/분류/추출/재작성). 이 제약은 협상 불가이며 모든 제품 결정을 지배합니다.

## 설계 문서 지도 (Design docs map) + 현재 결정 상태

| 문서 | 내용 |
|---|---|
| `design/prd/prd.md` | 프로젝트 목표·제약·참조 리소스의 원본 PRD(한국어). 듀얼 하니스로 무엇을 만들지, 어떤 조건을 제외하는지의 출발점. |
| `design/research/research-what-to-build.md` | 31개 에이전트 리서치 워크플로우의 종합 결과. 7개 후보를 3개 심사 관점으로 평가 → **Obligation Ledger(의무 원장)** 를 1위로 추천. 라우팅 전략·MVP 범위·위험 포함. |
| `design/architecture/news-agent-differentiation.md` | **뉴스 브리핑 에이전트** 각도를 별도로 심화한 차별화 보고서. Consequence Ledger / Diff-Since-Last / Prediction Ledger 등 6개 차별화 요소와 verify-before-publish 게이트 설계. |

**현재 결정 상태(읽어야 할 긴장점):** 리서치 문서는 뉴스 에이전트를 제외 집합으로 보고 **Obligation Ledger** 를 추천하지만, 별도 차별화 문서는 뉴스 에이전트가 검증 원장(verify-before-publish ledger)으로 재구성되면 살아날 수 있는 각도를 탐색합니다. **최종 제품은 아직 확정되지 않았습니다** — 작업 전에 사용자에게 현재 방향을 확인하세요.

## 언어 규칙 (Language / 언어)

- **모든 문서·docstring·코드 주석은 한국어 우선(한국어 friendly)** 으로 작성합니다 — 한국어 독자가 쉽게 따라올 수 있도록.
  - **적용 대상:** Markdown 문서(`*.md`), 설계 스펙, README, 모듈/함수/클래스 docstring, 인라인 주석.
  - **코드 자체는 영어 유지:** 식별자, 함수/변수/클래스명, API 명, CLI 플래그, 파일 경로, 로그 메시지는 이식성을 위해 영어로.
  - 정확한 영어 기술 용어가 도움이 될 때는 **이중 언어로** — 예: `검증 후 실행 게이트(verify-before-fire gate)`, `의무 원장(obligation ledger)` — 두 언어에서 의미가 분명해지도록.
- **초보자 눈높이로 쓰되 전문 용어는 쓴다 (write from a beginner's view, using professional terms).** 문서·게시글·응답 모두.
  - 전문 용어는 빼지 않는다 — 처음 나올 때 쉬운 말로 한 번 풀고(예: `렌더(코드를 그림으로 바꾸기)`), 그다음부터 그대로 쓴다.
  - 추상 동사 대신 **누가 무엇을 하는지** 쓴다 — "렌더를 붙이면" 이 아니라 "그린 결과를 그림 파일로 찍어 모델에게 다시 보여 주면".
  - **왜:** "렌더를 붙이면" 이 이해되지 않았다(2026-11-29, LinkedIn 글 초안). 용어를 지우면 전문성이 사라지고, 풀지 않으면 초보자가 따라오지 못한다.

## 응답 형식 (Response format) — 비협상

- **모든 응답은 요약 먼저:** 맨 위에 짧은 요약(결론·핵심 bullet)을 두고, 꼭 필요한 세부만 간결하게 덧붙인다.
- **상세 설명은 요청할 때만:** 사용자가 자세히 물으면 그때 세부를 보여준다.
- **왜:** 사용자는 장황한(verbose) 응답을 읽고 싶어하지 않는다. 출력 스타일의 Insight 블록보다 이 규칙이 우선한다.

## 하나씩 보여주기 (Show one at a time: code · list items) — 사용자 요청 시

- **"show me the code" 류 요청이면 하나씩:** 변경 단위(파일 또는 함수) 하나마다 **전체 경로(full path)** 를 적고, **그 바로 아래에 무엇이 어떻게 달라졌는지 요약(difference summary) 한두 줄**을 쓴 뒤, **변경 전(before) → 변경 후(after)** 코드를 나란히 보인다. 한 번에 하나만 보이고 멈춘다 — 사용자가 승인("ok" 등)하면 다음 코드로 넘어간다.
- **목록의 항목도 같은 규칙:** 문제 목록·해결책 목록·선택지 목록처럼 여러 항목을 제시한 뒤 사용자가 "show me the item(s)" 라고 하면, **항목 하나만** 자세히 보이고 멈춘다 — 승인하면 다음 항목. 전체 항목을 한 번에 펼치지 않는다.
- **왜:** 사용자는 전체 덤프가 아니라 하나씩 확인하며 승인하고 싶어한다(2026-10-30 "show me code with before and after per file with full path" · 2026-10-31 문제 목록 "show me one day after one" · 2026-11-01 명시).

## 백로그 (Backlog) — 열린 문제·아이디어는 한 파일에서

- **목록의 진실 = `docs/backlog/README.md`.** 데일리 브리핑의 열린 문제·아이디어와 기각·보류 목록이 여기 있다. "show me the list" 류 요청은 이 파일을 읽어 답한다.
- **사용자가 다루기로 한 새 문제·아이디어는 한 줄 추가**(고정 번호 `B-NNN`), **상태가 바뀌면 그 작업의 커밋에서 같은 줄을 고친다.** 상세는 근거 문서(work_note·전달 기록)에 두고 링크만 건다.
- **새 제안을 내기 전에 그 파일의 「기각·보류」 표를 먼저 본다** — 재제안 금지 항목을 다시 내지 않기 위해서.
- **왜:** 목록이 세션 폴더마다 흩어져 묻혔고, 항목 이름이 임시(`+a`·`잔여`·`4b`)라 다음 세션에서 통하지 않았다(2026-11-18).
