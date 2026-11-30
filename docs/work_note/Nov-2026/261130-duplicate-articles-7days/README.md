# 최근 7회 발송 중복 점검 (2026-11-23 ~ 11-29) + 소스별 상한 5 → 10

> 2026-11-30 점검. 날짜는 run 날짜(UTC 20:00 에 도는 발송 — 메일은 다음 날 05:00 KST)다.
> 앞선 점검 = `../261114-duplicate-articles-7days/README.md`. 목록의 진실 = `docs/backlog/README.md`(B-013).

## 한 줄 결론

같은 기사가 두 번 나간 일은 없었다. 같은 발표를 다룬 글이 두 장 나간 묶음이 4개 있었고, 그중 하나는 **원문 자체가
수집되지 않은** 경우였다 — 원인은 소스별 상한(cap: 소스 하나에서 run 한 번에 받는 글 수 제한). Anthropic · Google
분야 소스의 상한을 5 에서 10 으로 올렸다(사용자 결정 2026-11-30).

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
- **1 · 3 · 4번은 관찰만 기록한다** — 문제 정의 전이고 사용자가 다루기로 정하지 않았다(백로그에 올리지 않음).
  3 · 4번은 2026-11-15 에 중복으로 판단한 Fable 5.2 건(The Decoder + PyTorch Korea)과 같은 모양이지만 원문 사이트가 수집 대상이 아니다.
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

- [ ] 첫 run 뒤: Anthropic · Google 분야 카드가 평소처럼 나갔는지(발송 기록 · `pipeline dedup` 로그).
- [ ] 이후 한 소스의 창 안 글이 6건 이상인 날: 6번째 글이 수집됐는지(`tools/cap_misses.py`).

**한계 · 알아 둘 점**
- 소급되지 않는다 — Claude Ship 원문은 이미 날짜 창 밖이다.
- 잘린 글이 로그에 남지 않는 점은 그대로다(이번 변경에 넣지 않았다). 하루 11건 이상 몰리면 같은 일이 조용히 다시 생긴다.
- 다른 분야(AWS 등)와 PyTorch Korea 의 상한은 그대로다.
- 원문이 들어오면 그 원문을 링크한 글은 재보도 판정을 받는다. 판정자는 (Claude Ship 원문, Claude Developer Blog 안내서)
  쌍에도 3회 중 3회 "같은 발표"라고 답했다(`whatif.txt`) — 같은 회사의 안내서가 재보도로 빠질 수 있다(B-011 과 같은 유형, 아직 가정).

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

재생은 `scripts/dedup_audit/rereport_replay.py --user-prefix <관리자 접두> --since 2026-11-23 --until 2026-11-29 --show-site-keeps` 로 돌렸다(`replay.txt`).
