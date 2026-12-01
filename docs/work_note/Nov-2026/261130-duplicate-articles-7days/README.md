# 최근 7회 발송 중복 점검 (2026-11-23 ~ 11-29) + 소스별 상한 5 → 10

> 2026-11-30 점검. 날짜는 run 날짜(UTC 20:00 에 도는 발송 — 메일은 다음 날 05:00 KST)다.
> 앞선 점검 = `../261114-duplicate-articles-7days/README.md`. 목록의 진실 = `docs/backlog/README.md`(B-013 ~ B-016).

## 한 줄 결론

같은 기사가 두 번 나간 일은 없었다. 같은 발표를 다룬 글이 두 장 나간 묶음이 4개 있었고, 그중 하나는 **원문 자체가
수집되지 않은** 경우였다 — 원인은 소스별 상한(cap: 소스 하나에서 run 한 번에 받는 글 수 제한). Anthropic · Google
분야 소스의 상한을 5 에서 10 으로 올렸다(사용자 결정 2026-11-30). 또 하나는 **재보도가 원문 사이트 대신 같은 회사의
다른 도메인을 링크한** 경우였다 — 그런 글도 원문 당일 · 전날 기사와 비교하도록 재보도 판정을 넓혔다(사용자 결정 2026-12-01, 문제 1).

## 점검 결과 (관리자 기준 카드 91장)

| 항목 | 결과 | 근거 |
|---|---|---|
| 같은 사용자에게 같은 기사가 두 번 | 0장 | `dup7d-out.txt` 2) · 2b) |
| 재보도(다른 매체가 원문 발표를 옮겨 쓴 글) 판정으로 뺀 글 | 6건(The Decoder 2 · PyTorch Korea 한국어 소개 4) | `dup7d-out.txt` 3) |
| 이미 보낸 글이 다시 수집돼 뺀 글 | 2건(KPMG 인터뷰 · CUGA 음성 에이전트) | `dup7d-out.txt` 3) |
| 판정 응답 읽기 실패(B-012) · 본 발표 글이 빠짐(B-011) | 0건 — 다시 보이지 않았다 | 같은 파일 · `replay.txt` |
| 발송된 카드끼리 다시 판정(재생) | 127쌍 판정 · "같은 발표" 0쌍 | `replay.txt` |

`dup7d-out.txt` 의 `x14` 는 같은 로그 줄이 두 형식으로 찍혀 사용자 7명 × 2 로 세어진 값이다.

## 새어 나간 4묶음

| # | 발표 | 나간 글 | 못 거른 이유 |
|---|---|---|---|
| 1 | Claude artifacts 를 Mac · Windows 앱으로 | Claude Blog 원문(11-24) → The Decoder 재보도(11-25) | 재보도가 원문 사이트(claude.com)를 링크하지 않고 데모 페이지(claude.ai)와 X 글만 링크 — 비교할 쌍이 만들어지지 않았다 |
| 2 | Claude Ship 출시 | The Decoder 재보도(11-24) + Claude Developer Blog 안내서(11-25) · **원문은 못 받음** | 원문 "Introducing Claude Ship" 이 수집되지 않았다(아래) |
| 3 | Z.ai GLM-5.4 | The Decoder(11-23) → PyTorch Korea 한국어 소개(11-24) | 원문(z.ai)이 수집 대상이 아니고, 두 글이 서로 링크하지 않는다 |
| 4 | PrismML Ternary Bonsai 2.5 | The Decoder(11-25) → PyTorch Korea 한국어 소개(11-26) | 3번과 같다 |

- 운영 판정자에게 직접 물으면 네 묶음 모두 3회 중 3회 "같은 발표"다(`whatif.txt`) — 쌍만 만들어졌다면 걸렀을 글이다.
- 본문 링크는 `cites.txt`, 본문 앞부분은 `clusters.txt`.
- 1번은 아래 **문제 1**(B-014)에서 고쳤다(2026-12-01).
- 3 · 4번은 아래 **문제 3**(B-015)으로 정의했고, 사용자 결정으로 건너뛰었다(2026-12-01).
  2026-11-15 에 중복으로 판단한 Fable 5.2 건(The Decoder + PyTorch Korea)과 같은 모양이지만 원문 사이트가 수집 대상이 아니다.
- 중복으로 보지 않은 것: 같은 주제의 다른 시각(리만 증명 후속 기사 · 칩 수출 규제 기사 3건 · AWS 의 Enterprise Frontier Safeguards 자체 발표).

## 문제 2 — 공식 출시 글이 상한에 밀려 수집되지 않았다 (B-013)

**관찰**
- Anthropic 이 11-23 에 올린 "Introducing Claude Ship"(7,186자)이 source-store 에 없다 — 7명 모두 받지 못했다.
- Claude Blog 는 run 한 번에 목록 순서대로 5건까지만 받았다. 11-24 run 에서 날짜 창(최근 48시간) 안의 글은 6건이었고 원문은 6번째였다.
- 앞의 5건 중 2건(KPMG 인터뷰 · Zero data retention)은 전날 이미 보낸 글이라 받자마자 중복으로 빠졌다 — 그날 Claude Blog
  카드는 3장뿐이었는데도 원문은 들어오지 못했다. 다음 날에는 날짜 창 밖이었다.
- 상한에서 잘린 글은 로그에 남지 않는다(`fetch_generic_html` 은 상한에 닿으면 기록 없이 멈춘다).
- 빈도: 같은 방식으로 상한을 세는 html 소스 4곳의 현재 목록 대조 — 10-20 이후 글 43건 중 상한에 밀린 것은 이 1건(`cap-misses.txt`).
  다른 미수집 3건은 원인이 다르다(Fable 5.2 출시 글 = 11-15 에 고친 건 · Google Developers Blog 2건 = 앞선 글이 1~2개뿐).
- "6번째" 는 11-30 에 받은 목록 순서로 추정한 값이다. 그날 카드 수(3장)와 KPMG 글의 중복 제외 기록이 이 추정과 맞는다(`claude-blog-live.txt`).

**결정 (사용자, 2026-11-30)** — Anthropic · Google 분야 소스의 상한을 10 으로.

| 분야 | 소스 | 전 | 후 |
|---|---|---|---|
| Anthropic | Anthropic News · Anthropic Engineering · Claude Blog · Claude Developer Blog | 5 | 10 |
| Anthropic | Anthropic Research | 10 | 그대로 |
| Google | Google DeepMind · Google Research · Google AI (The Keyword) · Google Developers Blog | 5 | 10 |
| Google | Google Cloud AI & ML(판정자가 고르는 소스 — 5 는 2026-10-18 결정이었다) | 5 | 10 |

**예상 영향** — 최근 30 run(10-31 ~ 11-29)에서 이 10개 소스가 하루 5건을 넘긴 날은 Claude Blog 의 11-24 하루뿐이다
(`cap10-sizing.txt`, 변경 전 값으로 찍은 출력). 메일 길이(관리자 하루 평균 15.8장)는 거의 그대로다.

**확인** — 운영 수집 함수를 11-30 의 실제 Claude Blog 목록에 돌렸다(그날 6건이 창에 들도록 창을 8일로 넓힘).
상한 5 → 5건 · 원문 빠짐, 상한 10 → 6건 · 원문 포함(`cap10-live.txt`). 테스트 = `tests/test_sources.py`
`test_catalog_anthropic_and_google_cap_is_10`.

**배포 (2026-11-30)** — main `60ce549` → 런타임 v73 → **v74**(13:33 UTC READY, 이미지 `20261130-133113-677`). 환경변수 27개는
v73 과 같고, 스케줄러는 실제 발송 설정 그대로다(`deploy_scheduler` 는 실행하지 않았다). 가짜 데이터 smoke 호출 7명 통과 ·
실제 메일 발송 없음. 첫 정기 run = 11-30 20:00 UTC(메일 12-01 05:00 KST).

- [x] 첫 run 뒤: Anthropic · Google 분야 카드가 평소처럼 나갔는지(발송 기록 · `pipeline dedup` 로그).
      → 11-30 run(2026-12-01 확인): 7명 발송 · 관리자 19장 · 같은 기사 두 번 0 · 두 분야 카드 6장(Google 4 · Anthropic 2) ·
      재보도 판정 32쌍 · 제외 0 · 이미 보낸 글 다시 수집돼 제외 1건(Google Cloud 글, 정상).
- [ ] 이후 한 소스의 창 안 글이 6건 이상인 날: 6번째 글이 수집됐는지(`tools/cap_misses.py`).

**한계 · 알아 둘 점**
- 소급되지 않는다 — Claude Ship 원문은 이미 날짜 창 밖이다.
- 잘린 글이 로그에 남지 않는 점은 그대로다(이번 변경에 넣지 않았다). 하루 11건 이상 몰리면 같은 일이 조용히 다시 생긴다.
- 다른 분야(AWS 등)와 PyTorch Korea 의 상한은 그대로다.
- 원문이 들어오면 그 원문을 링크한 글은 재보도 판정을 받는다. 판정자는 (Claude Ship 원문, Claude Developer Blog 안내서)
  쌍에도 3회 중 3회 "같은 발표"라고 답했다(`whatif.txt`) — 같은 회사의 안내서가 재보도로 빠질 수 있다(B-011 과 같은 유형, 아직 가정).

## 문제 1 — 재보도가 원문 사이트 대신 같은 회사의 다른 도메인을 링크했다 (B-014)

**관찰**
- 11-24 Claude Blog "Turn artifacts into Mac and Windows apps"(원문)와 11-25 The Decoder "Anthropic turns Claude Artifacts
  into standalone desktop apps…"(재보도)가 둘 다 나갔다.
- 재보도 판정은 뒤 글(B)이 앞 글(A)의 주소나 A 와 **같은 호스트**(주소의 사이트 이름 — `claude.com`)를 링크할 때만 두 글을
  판정자에게 보낸다. 이 재보도는 claude.com 이 아니라 데모 페이지 `claude.ai/artifact/…` 와 X 글만 링크해 비교 대상에 오르지 못했다.
- 회사는 도메인을 여러 개 쓴다 — Anthropic: claude.com(블로그) · claude.ai(제품 · 데모) · anthropic.com · claude.dev /
  Google: deepmind.google · aistudio.google.com · cloud.google.com · blog.google.

**측정** — 관리자 발송 33회(10-28 ~ 11-29), 기사 659편을 다시 받아 후보 쌍을 만들고 쌍마다 운영 판정자에 2회 물었다
(`tools/hooks_measure.py` → `hooks-build.txt` · `hooks-judged.json` · `hooks-report.txt`). 운영이 이미 비교하던 쌍(정확히 링크 6 ·
같은 호스트 593)은 뺐다.

| 방법 | 새 후보 쌍 | 2회 모두 "같은 발표" | 그 밖 |
|---|---|---|---|
| 회사 도메인 묶음(Anthropic · Google, youtube.com 제외) — 원문 7일 안 | 460 (run 당 13.9 · 하루 최대 48) | **3** | 2회 모두 다름 456 · 갈림 1 · 판정 실패 0 |
| **〃 — 원문 당일 · 전날(운영에 넣은 범위)** | **115 (run 당 3.5 · 하루 최대 23)** | **3** | 2회 모두 다름 112 · 갈림 0 · 판정 실패 0 |
| 회사 도메인 묶음 — 넣지 않은 것(youtube.com 으로만 걸림 · Meta) | 40 | 0 | |
| 두 글이 같은 주소를 함께 링크 | 21 (run 당 0.6) | 9 | 이 유형은 1건(artifacts 앱)뿐 — 나머지 8건은 3 · 4번 유형 |

- 같은 발표 3쌍(모두 The Decoder): 11-05 Gemini Omni 1.2 Flash ← Google Cloud AI & ML(같은 날, `aistudio.google.com` ·
  `deepmind.google` 링크) · 11-19 Gemini 4 Neon ← Google DeepMind(같은 날, `aistudio.google.com`) · 11-25 artifacts 앱 ←
  Claude Blog(하루 뒤, `claude.ai`).
- 원문과의 날짜 차별 후보 수: 같은 날 57쌍(같은 발표 2) · 하루 이내 115쌍(3) · 이틀 이내 176쌍(3) ·
  사흘 이내 247쌍(3) · 7일 이내 460쌍(3). 세 쌍 모두 하루 이내다.
- **갈림 1쌍은 판정자의 오답이다.** 관계없는 두 글 — 11-14 PyTorch Korea 의 Google A2UI 1.0 소개 ← 7일 전 Anthropic Engineering
  "The components of agent memory". 이 쌍을 30회 더 물으면 "같은 발표" 1회 · "다름" 29회(`pair-reps-a2ui.txt` — 측정 2회를
  더하면 32회 중 2회). 30회 중 틀린 1회는 JSON 을 먼저 쓰고 뒤에 "Wait — correction" 을 덧붙인 응답이었다(파서는 첫 JSON 만
  읽는다). 운영은 쌍마다 한 번만 묻고 그날 전원에게 같은 판정을 쓴다 — 틀리면 관계없는 2차 매체 글 1장이 빠진다.
- "두 글이 같은 주소를 함께 링크" 방법의 나머지 8건은 The Decoder(7) · Simon Willison(1)이 먼저 다룬 발표를 PyTorch Korea 가
  1~5일 뒤 한국어로 소개한 글이다 — 3 · 4번과 같은 유형이라 여기서 다루지 않았다. 이 방법은 글마다 본문 링크를
  source-store 에 저장해야 해서(지금은 run 동안만 들고 있다) 바꾸는 범위도 크다.

**결정 (사용자, 2026-12-01)**
1. 같은 회사의 다른 도메인을 링크한 재보도도 비교한다(회사 도메인 묶음). 범위는 Anthropic · Google.
2. 이 경로에서 비교할 원문은 **당일 · 전날 기사까지만**(선택지 B). 7일 그대로 두는 안(A)은 같은 3쌍을 잡으면서 후보가
   4배(460 대 115쌍)이고, 위 오답 쌍(7일 차)이 후보에 든다.

**고친 것**
- `src/briefing/core/rereport_dedup.py`: `COMPANY_DOMAINS`(Anthropic = anthropic.com · claude.com · claude.ai · claude.dev /
  Google = google.com · `.google` · googleblog.com · withgoogle.com · google.dev) · `site_of(호스트)`. 같은 사이트 규칙 (c) 가
  같은 호스트의 후보(오늘 + 최근 7일 — 예전 그대로)를 먼저 묻고, 그래도 남으면 같은 회사의 다른 도메인에 있는 후보(오늘 + 전날)를 묻는다.
- `src/briefing/core/article_identity.py`: `COMPANY_SITE_WINDOW_DAYS = 1` · `published_keys(company_hosts=)` — 전날 보낸 기사를
  `{호스트: [source_id]}` 로 채운다(7일 색인 `recent_hosts` 와 같은 모양). `pipeline.py` 가 사용자별로 연결한다.
- 그대로인 것: 통과한 글(B)이 News & Media · Community 매체일 때만 묻는다 · 같은 호스트 쌍의 후보 기간 7일 · 같은 매체끼리는
  묻지 않는다 · 판정자 · 프롬프트. 공식 글은 이 경로로 빠지지 않는다.
- 로그: 이 경로로 뺀 글은 `재보도 제외(같은 회사 도메인)` 으로 찍힌다(`pipeline.py` · `hook_kind`). 재생 도구는 `ORG` 로 표기한다.
- 테스트: `tests/test_rereport_dedup.py` · `tests/test_article_identity.py` · `tests/test_pipeline.py`(RED → GREEN).
  `uv run pytest` 전체 통과 · ruff clean.

**확인** (바꾼 코드 + 운영 판정자, `scripts/dedup_audit/rereport_replay.py`)

| 재생 범위 | 판정한 쌍 | 제외 | 파일 |
|---|---|---|---|
| 11-05 | 4 (정확히 링크 1 · 같은 사이트 1 · 회사 도메인 2) | 2 — Gemini Omni 1.2 Flash 가 회사 도메인 경로로 빠진다(다른 1건은 11-15 에 고친 한국어 소개 글) | `company-replay-1105.txt` |
| 11-19 | 16 (같은 사이트 11 · 회사 도메인 5) | 1 — Gemini 4 Neon | `company-replay-1119.txt` |
| 11-23 ~ 11-29 (최근 7회) | 133 (정확히 링크 3 · 같은 사이트 124 · 회사 도메인 6) | 1 — artifacts 앱 | `company-replay-1123-1129.txt` |
| 10-21 ~ 10-27 (병합 게이트) | 212 (정확히 링크 12 · 같은 사이트 173 · 회사 도메인 27) | 9 — 모두 정확히 링크 · 회사 도메인 27쌍은 모두 "다름" | `gate-20261201-expect9-PASS.txt` · `gate-20261201.json` |

- 최근 7회는 바꾸기 전에 127쌍 · 제외 0 이었다(`replay.txt`) — 늘어난 6쌍이 회사 도메인 경로다(후보 기간이 7일이면 37쌍이었다).
- **병합 게이트 기대값이 10 에서 9 로 바뀌었다 — 코드가 아니라 페이지가 바뀌어서다.**
  - 10-25 The Decoder "one AI agent beats many subagents" 페이지가 지금은 본문 링크 없이 내려온다(인용 키 0 —
    `page-keys-20261201.txt`). 11-14 에 같은 사이트 경로로 잡히던 쌍이 만들어지지 않는다.
  - 11-14 재생과 쌍별로 대조하면(`tools/gate_diff.py` → `gate-diff-20261201.txt`) 겹치는 185쌍은 경로 표기와 판정이 모두 같고,
    사라진 37쌍은 링크가 없어진 The Decoder 글 3편의 쌍이며, 새로 생긴 27쌍은 전부 회사 도메인 경로다.
  - `run_gate.sh` 기본값과 `rereport_replay.py` docstring 예시를 9 로 고쳤다.

**배포 (2026-12-01)** — main `0b5b024` → 런타임 v74 → **v75**(06:50 UTC READY, 이미지 `20261201-064810-402`). 환경변수 27개는
v74 와 같고, 스케줄러는 실제 발송 설정 그대로다(`deploy_scheduler` 는 실행하지 않았다). 가짜 데이터 smoke 호출 7명 통과 ·
실제 메일 발송 없음. 첫 정기 run = 12-01 20:00 UTC(메일 12-02 05:00 KST).

- [ ] 첫 run 뒤: `재보도 제외(같은 회사 도메인)` 줄이 있으면 B 가 정말 A 의 재보도인지.
- [ ] 첫 run 뒤: `새 판정 N쌍` 이 75 를 크게 넘지 않는지(같은 사이트 최대 50 + 회사 도메인 최대 23).

**알아 둘 점**
- 판정자의 드문 오답은 판정 호출 수만큼 노출된다(위 갈림 1쌍). 같은 호스트 경로(run 당 약 23쌍)에도 같은 위험이 있다 —
  `재보도 제외` 로그 줄에서 관계없는 글이 빠졌는지 본다.
- 이틀 넘게 지나 나오는 재보도가 원문 사이트 대신 같은 회사의 다른 도메인만 링크하면 놓친다(33회에서 관측 0건).
- 소급되지 않는다. 런타임 재배포 뒤부터 적용된다.
- 회사를 늘리려면 `COMPANY_DOMAINS` 에 넣기 전에 같은 방법으로 잰다 — 후보 수만큼 판정 호출이 는다.
- 판정자의 오답은 백로그 B-016(아이디어)으로 올렸다 — 문제 정의 전이다.

## 문제 3 — 원문을 수집하지 않는 발표를 2차 매체 둘이 차례로 다뤄 두 장이 나간다 (B-015 · 건너뜀)

**관찰**
- 같은 발표를 다룬 글 두 장이 하루 간격으로 7명 모두에게 나갔다(`tools/who_got.py`).

  | 발표 | 앞 글 | 뒤 글 | 두 글을 잇는 링크 |
  |---|---|---|---|
  | Z.ai GLM-5.4 | 11-23 The Decoder(6,273자 · 본문 링크 0개) | 11-24 PyTorch Korea 한국어 소개(10,278자) | 없음 — 뒤 글은 z.ai 쪽만 링크 |
  | PrismML Ternary Bonsai 2.5 | 11-25 The Decoder(1,636자) | 11-26 PyTorch Korea 한국어 소개(16,416자) | 없음 — 둘 다 huggingface.co 의 서로 다른 페이지를 링크 |

- 운영 판정자에게 직접 물으면 두 쌍 모두 3회 중 3회 "같은 발표"다(`whatif.txt`).
- 걸러지지 않은 이유: 재보도 판정은 뒤 글이 앞 글이나 그 사이트를 링크할 때만 두 글을 비교한다. 원문(z.ai · prismml.com)은
  수집 소스가 아니라 "이미 보낸 원문"이 없고, 2차 매체 두 글은 서로 링크하지 않는다(`cites.txt`).
- 같은 유형으로 확인된 것은 발송 33회(10-28 ~ 11-29)에서 8건이다 — 위 2건 + 문제 1 측정에서 "두 글이 같은 주소를 함께 링크"로
  찾은 6건(Weight-Space Programming · GPT-6 Cyber · Inkling 2 Small · METR 평가 · ChatGPT Wallet · Qwen4-Max — `hooks-report.txt`).
  8건 모두 뒤 글이 PyTorch Korea 한국어 소개다. 6건은 함께 링크한 주소가 있는 쌍만 센 것이라 실제는 더 많을 수 있다.
  (같은 측정의 나머지 2건 — Gemini 4 Carbon · Mistral Large 4 — 은 원문이 수집돼 지금 규칙으로 걸러진다.)

**왜 문제인가** — 2026-11-15 에 중복으로 판단한 Fable 5.2 건과 같은 모양이다. 독자는 같은 발표를 하루에서 닷새 간격으로 두 번 읽는다.

**문제가 아닌 것** — 같은 사건의 다른 시각(후속 분석 · 반응 기사) · 한국어 소개 글 자체(앞서 나간 글이 없으면 그대로 나가야 한다) ·
판정자의 판단력(물으면 맞힌다 — 물을 쌍이 만들어지지 않는다).

**결정 (사용자, 2026-12-01)** — 건너뜀. 원인 · 선택지는 다루지 않았다. 다음 중복 점검에서는 이 유형의 건수만 적는다.

## 도구 (`tools/`, 모두 읽기 전용)

| 파일 | 하는 일 |
|---|---|
| `dup7d.py <SINCE> <UNTIL> <OUT>` | 발송 기록 · 같은 기사 두 번 · 제외 로그 · 관리자 카드 목록(`cards.tsv`) |
| `clusters.py <cards.tsv>` | 같은 발표로 보이는 묶음의 본문 앞부분 |
| `cites.py` | 묶음의 글을 다시 받아 본문 링크(인용 키) 비교 |
| `find_titles.py <조각 ...>` | 제목 · 주소 조각으로 source-store 와 관리자 발송 기록 찾기 |
| `claude_blog_live.py` | Claude Blog 목록 순서 · 글 날짜 · 원문 추출 여부 |
| `whatif.py <cards.tsv> [N]` | 묶음의 쌍을 운영 판정자에 N회 묻기 |
| `cap_misses.py [SINCE]` | 목록에는 있는데 한 번도 수집되지 않은 글(html 소스 4곳) |
| `cap10_sizing.py [SINCE]` | 분야 소스별 나간 카드 수 · 피드의 날짜별 글 수 |
| `cap10_live.py` | 실제 목록에 상한 5 와 카탈로그 값(10)을 대 보기 |
| `hooks_measure.py build\|judge\|report` | 문제 1 측정 — 후보 쌍 만들기 · 쌍마다 판정 2회 · 집계(회사별 · 날짜 차) |
| `who_got.py <주소 조각 ...>` | 그 기사를 받은 사용자 수(발송일 · 결정별) |
| `gate_diff.py <옛.json> <새.json>` | 두 재생 결과를 쌍별로 대조(사라진 쌍 · 새 쌍 · 바뀐 판정) |
| `page_keys.py <옛.json> <B 제목 조각 ...>` | 기사 페이지를 지금 다시 받아 본문 링크(인용 키) 수 보기 |

재생은 `scripts/dedup_audit/rereport_replay.py --user-prefix <관리자 접두> --since 2026-11-23 --until 2026-11-29 --show-site-keeps` 로 돌렸다(`replay.txt`).
