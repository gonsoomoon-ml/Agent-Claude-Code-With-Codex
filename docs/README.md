# docs/ — 실행 산출물 지도 (Execution artifacts map)

> **규칙 3줄:** ① docs/ 루트에는 이 지도만 존재 — 모든 문서는 역할 하위 폴더에 산다. ② `superpowers/` 의 스펙·플랜은 **불변 역사** — 이동·내용 재작성 금지(경로만 깨지면 링크 수선은 허용). ③ 살아남아야 할 결정은 위로 승격한다(truth flows up): CLAUDE.md → 폴더 README → `design/`. 명명: `YYYY-MM-DD-<feature>-….md`.

## 하위 폴더

| 폴더 | 내용 |
|---|---|
| `superpowers/specs/` · `plans/` | 기능별 설계 스펙·구현 플랜 스트림 (아래 색인) |
| `deliveries/` | 배포·검증 전달 기록 |
| `deck/` | 발표자료 작업장 — `make_slide.py`(생성기) · `prd.md`(덱 요구사항) · `*.pptx`(미커밋, 재생성 가능) |
| `assets/` | 스크린샷·이미지 |
| `backlog/` | **데일리 브리핑 백로그** — 열린 문제·아이디어(고정 번호 `B-NNN` · 상태 · 다음 행동)와 기각·보류 목록. `backlog/README.md` 한 파일이 목록의 진실 |

## 기능별 색인 (상태: LIVE=프로덕션 가동 · SHIPPED=구현·배포됨 · DRAFT=설계 중 · SUPERSEDED=대체됨)

### web-ui (④ 공개 퍼널) — LIVE (CloudFront dqizh0gi9cp2q)
| 문서 | 상태 |
|---|---|
| specs+plans `2026-06-28-web-ui-design` (v1.0 공개 슬라이스) | SHIPPED·LIVE |
| `…v1.1a-trial` (체험 double-opt-in) | SHIPPED — 쿨다운 규칙은 v1.1e 가 대체 |
| `…v1.1c-trial-progress` · `…v1.1d-progress-modal` | SHIPPED (v1.1c 진행 표시를 v1.1d 모달이 발전) |
| `…v1.1e-trial-cooldown-bypass` (TRIAL_TEST_EMAILS) | SHIPPED |
| `…v1.1f-cta-coral-pill` · `…v1.1g-sourcepicker-card-grid` | SHIPPED |
| `…v1.2-subscribe` (Cognito 가입 + PUT /profile) | SHIPPED — self-signup 차단 결정(2026-07-04): 사용자 생성은 운영자 `admin-create-user` 로만 |
| deliveries `web-ui-v1.0-delivery.md` | v1.0 전달 기록 |

### folder-restructure (저장소 구조 v3) — SHIPPED (2026-07-04 머지+재배포 완료)
| 문서 | 상태 |
|---|---|
| specs `2026-07-03-folder-restructure-design` | SHIPPED — 살아남은 결정은 CLAUDE.md·폴더 README 로 승격됨 |
| plans `2026-07-03-folder-restructure-v3` | SHIPPED (Task 7 재배포 사다리 포함 완료) |

### admin-roles (administrator 역할) — SHIPPED (2026-07-04 배포·실계정 인수 완료)
| 문서 | 상태 |
|---|---|
| specs `2026-07-04-admin-roles-design` | SHIPPED — Cognito 그룹(admins) + webapi policy seam |
| plans `2026-07-04-admin-roles` | SHIPPED — Task 7 인수: admin 계정 6/6 저장 성공, 비admin 5 상한 라이브 확인 |

### web-profile-manage (웹 프로필 관리 완성) — SHIPPED (2026-07-04)
| 문서 | 상태 |
|---|---|
| specs `2026-07-04-web-profile-manage-design` | SHIPPED — lens·depth 라디오 + 구독자 prefill(하드코딩 제거); gonsoo→admin(sub) 신원 이관·skill 오버레이 베이크·dry-run 검증 동반 |
| deliveries `2026-07-04-restructure-admin-delivery.md` | 하루 전달 기록 — 리팩토링 v3 + admin + 신원 통합 + 웹 관리 (검증 증거·최종 라이브 상태 포함) |

### source-homepage-links (출처 홈페이지 링크 + Claude Blog) — SHIPPED (2026-07-07)
| 문서 | 상태 |
|---|---|
| specs `2026-07-07-source-homepage-links-design` | SHIPPED — 카드에 클릭 가능 홈페이지 링크(호스트명 파생, RSS XML 미노출) + `claude-blog` 소스 |
| plans `2026-07-07-source-homepage-links` | SHIPPED — 배포·라이브 검증(링크 새 탭·클릭 토글 안 함, claude-blog 노출) |

### web-dark-theme (웹 다크 테마 — 웜 잉크) — SHIPPED·LIVE (2026-07-07)
| 문서 | 상태 |
|---|---|
| deliveries `2026-07-07-web-dark-theme-delivery.md` | SHIPPED·LIVE — 전 페이지 다크(웜 잉크 `#191410`) + `:root` 토큰 단일화. 결정: 토글 보류(deferred)·이메일 라이트 유지(프레이밍)·대안 뉴트럴/슬레이트 기각 |

### catalog-publisher-taxonomy (소스 분류 발행처 재편 + AWS KR 블로그) — SHIPPED·LIVE (2026-07-08)
| 문서 | 상태 |
|---|---|
| deliveries `2026-07-08-catalog-publisher-taxonomy-delivery.md` | SHIPPED·LIVE — 섹션을 발행처 기준으로(뉴스·미디어·AWS·Anthropic·OpenAI·Google) + AWS Korea Tech Blog(ko) 추가. API+런타임 재배포(스케줄러 ARN 불변·dry-run 보존). category=웹+이메일 공통 키 |

### web-form-two-stage (구독 폼 2단 재구성) — SHIPPED·LIVE (2026-07-08)
| 문서 | 상태 |
|---|---|
| deliveries `2026-07-08-form-two-stage-delivery.md` | SHIPPED·LIVE — `/setup` 을 "① 지금 체험 / ② 매일 구독"으로 분리(예약 시각을 구독 단계로). 프론트 전용. **미해결(deferred): 깊이 full==summary(죽은 옵션) → render+런타임 별건** |

### card-title-original (카드 제목 = 기사 원제목) — SHIPPED·LIVE (2026-07-08)
| 문서 | 상태 |
|---|---|
| deliveries `2026-07-08-card-title-original-delivery.md` | SHIPPED·LIVE — h2=기사 원제목(source.title)·author headline 폐지(PROMPT_VERSION v2·캐시무효화)·출처줄=provenance만. real/lens 재정렬 |

### admin-monitoring (admin 발송 모니터링 대시보드 — Phase 1) — SHIPPED·LIVE (2026-07-09 배포 · 첫 실발송 데이터 확인 대기)
| 문서 | 상태 |
|---|---|
| specs `2026-07-08-admin-monitoring-design` | SHIPPED — PRD `prd_admin.md` Phase 1. 발송 이메일 리스트(기사수·소요시간·발송시각·실비용). 조사: ~$1.10/이메일·9~13분, per-send 감사 레코드 부재 → "계측+UI". role-blind 계측 + `webapi/admin.py` admin-gated 읽기. Deep Insight=Phase 2 북극성 |
| plans `2026-07-08-admin-monitoring` | SHIPPED — 11 태스크 TDD(UsageRecorder→author 봉투비용→gate 배선→pipeline carrier→deliver 반환→sent_log 확장→dispatch audit→admin API→IAM→React /admin). Float→Decimal·authz 추출·certify 추정은 gate.verify_card(certifier 무수정). per-task+opus 최종리뷰 통과·232 py+41 web green |
| deliveries `2026-07-09-admin-monitoring-delivery.md` | SHIPPED·LIVE — 머지 `ee51d6a`(-X theirs, 병렬 card-title/Decoder 통합) + `deploy_api`(sent-log IAM)·`deploy_web`(CloudFront)·`deploy_runtime`(READY) 3종. 배선 확인: `briefing-hourly-tick` ENABLED·dispatch `BRIEFING_DRY_RUN=0`·ARN 일치·`/admin/emails` 401. **첫 실발송 데이터 확인 대기**(백필 불가·dry-run/trial 미기록). footgun: `deploy_scheduler` 금지 |

### summary-quality-certifier-timeout (요약 대표성 + 검증층 + 타임아웃) — SHIPPED·LIVE (2026-07-18 배포·trial 검증)
| 문서 | 상태 |
|---|---|
| specs `2026-07-17-represent-v3-prompt-design` | DRAFT→진화 — 병은 길이가 아니라 lead bias. 실제 결과는 v3.1 확정·v3.2 revert·v3.3(스펙은 불변 이력, 최종은 delivery/메모리) |
| deliveries `2026-07-18-summary-quality-certifier-timeout-delivery.md` | **SHIPPED·LIVE**(main ad2a8b1·deploy_runtime READY·deploy_api·trial SES Send=1) — ① certifier 문자열→값 대조(교차언어 위양성 243→6·catch 100%) + 적대 경화 ② SEO 스텁 게이트(MIN_SOURCE_CHARS·openai 비활성) ③ 요약 계약 v3→v3.1(확정)→v3.2(revert)→v3.3(claims=요약 커버리지) ④ author 타임아웃 근본수정(240→360·claims 35→10~22) ⑤ A/B+블라인드 심사 도구. OPEN: (b)잔여 certifier[**2026-07-27 실측**: `arithmetic/DEMOTED` 333건 중 수사(number word) 표현 49건(전체 claim의 0.35%) — 원문이 `the second`·`single-digit` 처럼 **낱말**로 쓴 수량을 값 대조가 못 맞춰 *참인 사실이 `(미확인)` 로 표기*. BLOCKED 아님 = 안전 무손상, 정밀도 손실. **기록만·미조치**: 고치려면 catch-rate 반토막 함정 방향이라 eval_set 확장이 선행]·silent통지·요약예산·독자계측 |

### card-content-quality (발송 카드 내용 품질 — 2026-07-27 실발송 감사에서 발단)
| 문서 | 상태 |
|---|---|
| (스펙 없음 — 직접 수정) 해석층 본문 claim id 유출 | **SHIPPED·LIVE** `c955825`·`deploy_runtime` READY — why 에 "역할 분리(C4, C5)가" 노출. 괄호형=결정론 살균, 인라인=lint 기각→사실층 why 폴백. `INTERP_PROMPT_VERSION` 신설(캐시 히트가 `interpret_card` 를 우회 → 손잡이 없으면 TTL 30일간 구 해석 재서빙). lint 실패 로그 `dprint`→`warn` |
| specs `2026-07-27-ai-relevance-axis-design` · plans `…-ai-relevance-axis` | 설계·플랜(불변 이력). 실제 결과는 delivery 참조 — fat 조항 폐기·lean 확정 등 진화가 있었다 |
| deliveries `2026-07-27-ai-relevance-axis-delivery.md` | **SHIPPED**(main `de81c8f`·`deploy_runtime` READY·ECR `20260727-205949-088`) — 요약 선택 규칙에 독자 관련성 축(represent-v3.4). **배포 근거 = 회귀 없이 특정 실패 유형 해소이지 AI 포함률 전반 개선 아님**(촉발 사례는 독립 2라운드 일관 개선, 전반은 검정력 부족으로 유보). 순차 지연 6/6 완주(max 219s/360s)·헤지·최심·filler 무회귀. ★재제안 금지: fat 조항("둘 다 담는다")은 지표가 훨씬 좋지만(29→75%) 장문 기사를 죽인다(400s·900s 실패) — §5. 잔존: 판정자 배경지식 누출 ~10%(보수적 방향)·gap 모집단 4건. 남은 검증=다음 아침 런 |
| deliveries `2026-07-28-interp-layer-quality-delivery.md` | **SHIPPED·LIVE**(main `1e3a6e5`·`deploy_runtime` READY·ECR `20260728-141922-788`) — 해석층 「나에게 왜 중요한가」→**「사실들을 엮으면」**. 진단: 문체가 아니라 **재료** 문제(도출가능성 92% = 요약만 읽고도 말할 수 있는 것). 해법=요약을 보여주고 "요약이 버린 것"을 쓰게 한다(interp-v1.2). **n=60 McNemar p=0.0000**(통찰 4→36%, 두 lens 각각 유의, 56쌍 중 역전 1). 동반: `based_on` 영속화(`498969c`)·라벨 변경(`09b9b0f`). ★재제안 금지 5종(3칸구조·침묵허가·반사실·**조건부**(없는 독자를 발명)·관계형) 전부 통찰 4% 정체 — §3. ★`(해석)`→`(통찰)` 기각(라벨은 종류, 가치는 독자가 판정) — §6. 계측 승격=`scripts/interp_audit/`. 잔존: 오추론 5% 자동 미감지·빈 why 는 침묵 아닌 폴백 |

### fetch-timeout (수집 페치 시간 상한) — SHIPPED·LIVE (2026-08-10 배포·스모크 검증)
| 문서 | 상태 |
|---|---|
| (스펙 없음 — 인시던트 대응) deliveries `2026-08-10-fetch-timeout-delivery.md` | **SHIPPED·LIVE**(main `f1ce301`·`deploy_runtime` READY v45→v46·ECR `20260810-004316-753`) — 2026-08-09 미발송(**무통보 실패 2번째**). 원인 = trafilatura 가 pycurl 없으면 urllib3 경로, `create_pool(timeout=30)` 은 `Timeout(connect,read)` 이고 **read 는 매 읽기 초기화 = 총 시간 상한 없음**(+backoff 15s). 직렬 파이프라인이라 한 URL 정지 = 브리핑 전체 정지. 수정 = 시간 상한 2층(요청 **20s**/소스 **180s**, `_with_deadline` 를 `_http_get`·`feedparser.parse`·`discover_feed` 에 + 링크 루프 예산; 초과는 `raise` 아닌 `break` = 카드별 격리와 동형). 20s 는 라이브러리 read 30s 보다 **낮아야** 우리가 먼저 이겨 결정론적. ★재제안 금지 4종(`DOWNLOAD_TIMEOUT` 만 축소·`socket.setdefaulttimeout`·소스 병렬화·전역 3층 예산) — §5. **★포렌식 기법 §3**: DDB `ttl` 역산=쓰기 시각(단 source-store 는 `305ed18` TTL 폐지로 이제 불가, card-cache 는 유효)·꼬리 404=소스 통과 마커·**메트릭 flush 는 생존 신호 아님**(오추론 철회 기록). OPEN: silent-failure 통지(증거 2건)·데몬 스레드 잔존·배포가 main 보다 12일 지연이었음 |

### article-identity-dedup (같은 기사 중복 발송 차단) — DRAFT (2026-10-16)
| 문서 | 상태 |
|---|---|
| specs `2026-10-16-article-identity-dedup-design` | **DRAFT** — 감사: 07-08~10-15 8기사·초과 45장. 원인 3층(문서 페이지 오인·본문 해시 신원·7일 lookback) → ① canonical 호스트 검사 ② URL·제목 신원 키 ③ lookback 90일+pagination. DB 스키마·일일 흐름 ASCII 수록. 결정: source-store join + 90일(2026-10-16) · **10-30 개정:** ① 은 경고 전용으로 완화(Meta ai.meta.com 미러 글 선제 방어) — 반복 차단은 ②③ 담당 |
| plans `2026-10-16-article-identity-dedup` | **DRAFT** — 7 Task(신원 키 → 스토어 get_meta·pagination → 설정 90일 → 파이프라인 → canonical 검사 → 재생 게이트(≤10-15 에서 45장·8기사·AI Times 0) → 출하) |

### claude-codex-upgrade (CLI·모델 업그레이드 + 전후 품질·비용 비교) — 실험 완료·main 병합·단계 배포 중 (2026-10-18)
| 문서 | 상태 |
|---|---|
| specs `2026-10-17-claude-codex-upgrade-design` | **승인·실험 완료(2026-10-17)** — 결과 = 작업 노트 `upgrade-comparison-report.md`(추천: 요약 Sonnet 5.5 + CLI 2.1.301, 검증 GPT-6 Luna + codex 0.163.0). 설계: Stage B(검증 AI: GPT-6 4종 + GPT-5.5 기준선) → Stage A(요약 AI 조건 A0–A5 × 12건 × 3회) → 판정 파이프라인(다섯 질문·결함 심기·사람 20분) → 비용 실측 → 리포트 → 단계 배포. 결정 D1–D6(2026-10-17). 작업 노트 = `docs/work_note/Oct-2026/261016-upgrade-claude-codex/` |
| plans `2026-10-17-claude-codex-upgrade` | **실행 완료(2026-10-17, Native)** — 브랜치 `upgrade-eval` → main 병합(2026-10-18). 13 Task: 작업 공간·프로브 → 공통·codex/author 러너 → 지표 → 기사 선정 → Stage B(+코드 리뷰·재승인 게이트) → Stage A → 판정자·채점(사람 확인 2회) → 비용 → 집계·결정 → 리포트. 배포: F3·F7 배선 + U8 ① CLI 2.1.301 = runtime v54(2026-10-18). 다음 = 아침 발송 관찰 뒤 ② 요약 모델 → F5 → ③ 검증 모델 |

### topic-grouping (메일 카드 밴드 — 발행처 → 주제 6칸) — SHIPPED (main `5fcf246` origin 동기화 · runtime **v61** 2026-10-25 03:24Z; v60 02:46Z 로 시험 발송) · 관리자 시험 발송 OK(03:01Z: Sonnet 5.5 라벨·분야 4밴드·핵심 3·폴백 없음) · 정기 첫 run 검증 대기(10-26 05:00 KST, 체크리스트 = `deliveries/2026-10-25-topic-grouping-delivery.md`)
| 문서 | 상태 |
|---|---|
| specs `2026-10-24-topic-grouping-design` | **IMPLEMENTED(브랜치 `topic-grouping`, 2026-10-24) · 미배포** — 사용자 PRD(`work_note/Oct-2026/261024-Reorder-Content/reorder-prd.md`) → 문제 7건 토론·결정. 머지 게이트 실측(Sonnet 5.5): 골든셋 정확 일치 87.0%(안정성 93.9%) → 규칙 ⑤ 우선 문구 뒤 91.6%, 헤드라인 50제목 미배정 0·일치 98%(`work_note/…/golden-eval-*.md`·`headline-check-*.md`·`impl-notes.md`). **배포 2026-10-25(사용자 재결정 'deploy' — 처음 'U8 ② 뒤'였으나 ② 미착수 확인 뒤 즉시)**: 브랜치 `topic-grouping` 13 커밋(구현 10 + 글자 크기 2 `f5d6ec6`·`0597a7c`: 헤드라인 글자 = 본문, 밴드·칸 머리 20px + 기록 1) → main `fa72db0` → `deploy_runtime`. 첫 run(10-26 05:00 KST) 검증 체크리스트 = `deliveries/2026-10-25-topic-grouping-delivery.md`. 밴드 = 기사 단위 주제 6칸(AI Agents → Applied AI → Models & Releases → Inference & Hardware → Safety, Security & Policy → Industry & Business), 핵심 3 라벨 호출에 `area` 추가(추가 호출 0·Sonnet 5.5 `LABEL_MODEL_ID`), 재시도 1회 → 평평 폴백, 출처 집계 줄, 골든셋 132편 ≥85% 머지 게이트. 근거 = `work_note/…/classify-7d.md` + `scripts/area_eval/golden_7d.json` |
| plans `2026-10-24-topic-grouping` | **실행 완료(Native, 2026-10-24)** — Task 0~8 커밋(areas 상수 → LABEL_MODEL_ID → top_picks LabelFn → render → pipeline → Bedrock 헬퍼+스모크 → 골든 평가 → 문서). Task 9 배포 = 사용자 확인 게이트 |
| work_note `261030-improve-today-briefing` | **SHIPPED·LIVE**(main `3a3c2b1` origin 동기화 · runtime **v68** 2026-11-01 03:33Z — v66 01:36Z(#4b·#5·+a) → v67 02:37Z(+b) → v68(+d), ARN 불변) · 첫 run 검증 체크리스트 = `deliveries/2026-11-01-hub-gate-delivery.md`(11-02 05:00 KST) · 이전 = `deliveries/2026-10-30-top-picks-priority-delivery.md` — 10-30 브리핑 리뷰 문제 9건. #1 offsite 차단→경고만(`2b28b1a`, 오진 정정 포함) · #2 핵심 3 `launch` 정의 좁힘(10일 재생: 1티어 후보 58→33장·플래그십 유지·골든 89.3→87.8% 잡음; importance 하한·연구→other 기각) · #2b→#2c 우선순위 확정 ① 큰 발표 → ② AI Agents → ③ Applied AI(엄격) + Arel(큰 발표 importance 상대 비교; 10일 시뮬 5일/1일 변화) · #3·#4 수용(무변경) · #4b PTK 캡 5→4 · #5 한정어 그림자 검사 오탐 수정 · **+a Anthropic 허브 페이지 카드 발행 → 목록 관문(`exclude_paths`·`page_type`, `edbe30f`)** · #6·#7 정의 기록(md) · #8 스텁 노이즈 = +a 로 사실상 해소 · **+b anthropic-eng 0건 → `/research/` 접두 + 관문 + 0링크 경고(`a3464a4`, v67)** · **+d research 목록 부분 노출(red-team 4편 누락) → `listing_urls` 팀 페이지 5개(`3863083`, v68)** · #9·+c(Meta 날짜) 대기 |

### field-experiment-1b (주간 Field Experiment 클라우드 자동 스케줄 — 토 06:00 build · 07:00 send KST) — **DEPLOYED · LIVE**(runtime v70 · scheduler 2026-11-07) + **(d) 그림 트랙 컨테이너화 DEPLOYED(runtime v72) · 11-07 호 그림 포함 발송(격리본) · 11-14 첫 자동 run 확인 대기**
| 문서 | 상태 |
|---|---|
| `field-experiment/delivery-plan.md` §4 · §7-4 · §8 | **계획(11-03 승인) → §7-4 를 11-07 로 당겨 구현** — 데일리 이음매 3곳(Lambda mode · 런타임 분기 · 스케줄/표) + `runtime_env` WEEKLY 전달 + IAM `ListInferenceProfiles`. 계획과 다른 점 4개(send_html 생략 · 표 IAM 불필요/ListInferenceProfiles 필수 · FIGURE 미전달 · `briefing-` 접두) |
| deliveries `2026-11-07-weekly-cloud-schedule-delivery` | **DEPLOYED · LIVE** — runtime v69→v70(작성자 상한 `timeout_s` · 호출별 turns/ms) · scheduler(스케줄 2 + 표 1) · 클라우드 build `ready` 9.6분 $2.58(write 12턴 346s 실측) · send dry-run ✅ · 01:00Z tick ✅ · **11-07 호는 보내지 않음((d) 전환)** |
| deliveries `2026-11-07-weekly-figure-container-delivery` | **DEPLOYED · LIVE(runtime v72 · 이미지 811→1,370MB · 컨테이너 Chromium 첫 실측 ✅ 11-07 강제 run, 그림 포함 발송 06:08Z)** — (d) 컨테이너에 playwright 1.58 + Chromium + Noto CJK, `WEEKLY_FIGURE` 전달, PNG 를 표 `figure_png_b64` 로 send 세션에(상한 300K자 · 경로 폴백), `make_figure(timeout_s)`. 호스트 `claude -p` 플러그인 오버헤드 실측(도구 81 · 75K 토큰 · Opus 회당 ≈+$0.25) · 11-14 첫 run 체크리스트 |
| `field-experiment/workflow.md` | 주간 기사 **ASCII 흐름도**(06:00 build → 그림 → 표 → 07:00 send, 세션 경계 · 상태 전이) — 사용자 요청(11-07) |

### cited-rereport-dedup (이미 보낸 원문을 옮긴 재보도 빼기) — SHIPPED · LIVE (main `c074f4c` · runtime **v64** 2026-10-28 14:12Z) · 첫 run 검증 대기(10-29 05:00 KST, 체크리스트 = `deliveries/2026-10-28-cited-rereport-dedup-delivery.md`) · **2026-11-14 판정 답 순서 정정**(이유 먼저·값 나중 — 브랜치 `worktree-rereport-reason-first` · 미병합·미배포, 전달 기록 §6) · **2026-11-14 같은 사이트의 다른 페이지를 링크한 재보도도 판정**(News & Media·Community 글만 — 같은 브랜치 `9fbf572` · 미병합·미배포, 전달 기록 §7) · **2026-11-15 Anthropic 모델 출시 글 수집**(원문이 수집되지 않아 재보도 둘만 나간 사례 — 같은 브랜치 `c452f05` · 미병합·미배포, 전달 기록 §8) · **2026-12-01 같은 회사의 다른 도메인을 링크한 재보도도 판정**(Anthropic · Google 도메인 묶음 · 원문 당일·전날 기사만 — main `0b5b024` · runtime **v75** 2026-12-01 06:50Z · 첫 run 검증 대기, 전달 기록 §9 · 백로그 B-014)
| 문서 | 상태 |
|---|---|
| specs `2026-10-28-cited-rereport-dedup-design` | **SHIPPED** — ★판정자 thinking 켬(끄면 게이트 실패 36/39 — 재생 게이트에서 정정) · ★2026-11-14: "켬"은 끄지 않는다는 뜻일 뿐(사고 블록은 호출의 ~30%)이고 응답 JSON 은 이유 먼저·값 나중으로 바뀌었다 — 스펙 §4.3 본문은 불변 역사, 현재 진실 = 전달 기록 §6 · 본문 안·다른 사이트 인용 링크가 이미 보냈거나 오늘 보낼 기사를 가리키는 쌍만 Haiku 가 "같은 발표인가" 판정 → 재보도 제외. 7 run 실측 20만 쌍→12쌍→10 제외·2 유지. "새 정보 판정"은 0/12 로 실패(재제안 금지) · ★2026-11-14: "링크가 가리키는 쌍만"이 넓어졌다 — News & Media·Community 매체 글은 최근 7일 안에 보냈거나 오늘 보낼 기사와 **같은 사이트의 다른 페이지**를 링크한 쌍도 판정한다(run 당 판정 약 2쌍 → 평균 약 23쌍). 스펙 본문은 불변 역사, 현재 진실 = 전달 기록 §7 |
| plans `2026-10-28-cited-rereport-dedup` | **실행 완료(Native, 2026-10-28)** — 게이트 실제: 판정 13·제외 10·유지 3 · 최종 리뷰 Important 2 수정. 7 Task(cite_key → 본문 인용 키 → curate 전달 → Haiku 판정자 → drop_rereports+파이프라인 → 재생 게이트(7 run: 판정 12·제외 10·gitai/AAIF 유지) → 출하) · ★현재 게이트(2026-11-14 같은 사이트 판정 추가 뒤) = 기본 실행 **판정 222·제외 10**, `--exact-only`(정확히 링크한 쌍만) 판정 12·제외 9·유지 3 — 10-25 The Decoder 기사가 수정돼 정확히 링크한 쌍 1개가 사라졌고(전달 기록 §6), 그 기사는 같은 사이트 쌍으로 다시 잡힌다(§7). 플랜의 `--expect-dropped 10` 은 그날 기록(수는 같지만 구성이 다르다) |

| deliveries `2026-10-28-cited-rereport-dedup-delivery` | **LIVE** — 배포 v64 · 원문 상한 20K(`37c6f22`, 다른 세션) 동반 배포 · 첫 run 체크리스트 · **§6 후속(2026-11-14)**: 이미 보낸 원문의 한국어 소개 글 2건을 놓침 → 판정 답 순서 정정(47쌍 실험 · 구현·검증 완료 · 미배포) · **§7 후속(2026-11-14)**: 같은 사이트의 다른 페이지를 링크한 재보도 7건을 놓침 → News & Media·Community 글에 한해 같은 사이트 쌍도 판정(627쌍 측정 · 재생 24회 · 구현·검증 완료 · 미배포) · **§8 후속(2026-11-15)**: Fable 5.2 출시가 원문 없이 재보도 둘로 나감 → Anthropic 모델 출시 글(`/claude-<model>`, `/news/` 밖)을 수집(카탈로그 `extra_article_prefixes` · 구현·검증 완료 · 미배포) · **§9 후속(2026-12-01)**: 재보도가 원문 사이트 대신 같은 회사의 다른 도메인(`claude.ai` · `aistudio.google.com`)을 링크한 3건을 놓침 → 회사 도메인 묶음(`COMPANY_DOMAINS` — Anthropic · Google)으로 같은 사이트 판정을 넓힘 · 이 경로는 원문 당일·전날 기사만(`COMPANY_SITE_WINDOW_DAYS` — 7일이면 후보 460쌍, 전날까지면 115쌍에 같은 3쌍 · 판정자 오답 1쌍 관측) · 재생 4구간 · 게이트 기대값 10 → 9 = 페이지 변화 · 배포 v75(2026-12-01) · 첫 run 검증 대기 · 남은 문제 ⑤(Gemini 4 Hydrogen — 본 발표 글이 형제 글의 재보도로 빠짐) · ⑥(판정 응답 JSON 깨짐)은 건너뜀(사용자 결정 2026-11-15 — 지금은 다루지 않는다) |
| work_note `Nov-2026/261114-duplicate-articles-7days` | 최근 7회 발송(11-07~11-13) 중복 점검 — 같은 기사 재발송 0 · 같은 발표를 다룬 다른 글 최소 4쌍 — 과 판정자 변형 실험, 같은 사이트 쌍 측정(17회 발송 627쌍)·재생, 원문이 수집되지 않은 사례(`case4_*`)의 도구·데이터. 결론은 전달 기록 §6·§7·§8 |

### focus-depth (메일 분량 — 깊이 focus · brief, 칸 순서, 관심 낮음 소스) — SHIPPED · LIVE (main `4ff0989` · runtime **v77** 2026-12-05 12:48Z — v76 12:33Z 에 Industry 칸 작은 카드 후속 · 수신자 7명 깊이 `focus`) · 시험 발송 OK(12:39Z: 발행 17 · 격리 0) · 첫 정기 run 확인 대기(12-06 05:00 KST) · 백로그 B-001
| 문서 | 상태 |
|---|---|
| (스펙 없음 — 백로그 B-001 을 대화로 설계) work_note `Dec-2026/261201-b001-reading-load` | 문제 정의(평일 메일 카드 18장 · 약 35분) → 조사(중요도 점수는 3번 라벨에 72% 만 일치 — 분야 칸이 더 안정적) → 사용자 결정 6건 → 설계 · 재생 검증. 측정 · 재생 도구와 데이터 |
| (스펙 없음 — 백로그 B-016 을 대화로 설계) work_note `Dec-2026/261224-adding-new-media` | **SHIPPED**(2026-12-24 · 개인 계정 runtime v6) — 국내 회사 기술 블로그 6곳(섹션 `Korea Tech Blogs`). 후보 40곳 실측 · 약관 확인 · 뺀 회사와 이유 · 카카오와 D2 의 본문 추출 문제. 실측 도구 |
| deliveries `2026-12-05-focus-depth-delivery` | **LIVE** — 깊이 `focus`(큰 카드 = 오늘의 핵심 · AI Agents · Applied AI · Safety · 5대 기업 큰 발표 / 작은 카드 = Industry & Business · Models & Releases · Inference & Hardware · Hugging Face 글) · `brief`(핵심만 큰 카드) · 칸 순서 변경(전 메일) · Hugging Face 핵심 후보 제외(전 메일). 재생: 평일 약 36분 → `focus` 약 28분. ★웹 폼은 아직 새 값을 모른다(2단계 — 사용자 결정 대기) · 되돌리기 = 깊이 값을 `full` 로 |

> 색인 갱신 시점: 스펙/플랜/전달 기록이 생기거나 상태가 바뀔 때, 해당 커밋에서 함께.
