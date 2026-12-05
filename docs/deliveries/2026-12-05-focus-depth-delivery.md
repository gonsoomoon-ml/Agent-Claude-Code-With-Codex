# 전달 기록 — 메일 분량: 깊이 focus · brief + 칸 순서 + Hugging Face 관심 낮음 (2026-12-05, 백로그 B-001)

> `deploy_runtime` READY v75 → **v76**(2026-12-05 12:33Z, 컨테이너 `20261205-123121-404`) → **v77**(12:48Z, 컨테이너 `20261205-124653-247`, §7 후속), ARN 불변 `briefing_agent-b9uh7rDAqL`.
> main `ab547f9`(v76) → `4ff0989`(v77), origin 푸시 완료. 다른 컴포넌트(webapi · web · scheduler)는 무변경.
> 작업 노트(정의 · 조사 · 결정 · 설계 · 검증): `docs/work_note/Dec-2026/261201-b001-reading-load/README.md`.

## 1. 무엇이 실렸나

| 바뀐 것 | 내용 | 독자 영향 |
|---|---|---|
| 깊이 `focus` · `brief` | 카드에 두 크기 — 큰 카드(지금 카드 그대로) / 작은 카드(제목 + 요약 첫 문장 + 출처줄 + 검증줄 "첫 문장만 실음") | 깊이 값이 `focus` · `brief` 인 수신자만 |
| 칸 순서 | AI Agents → Applied AI → Safety, Security & Policy → Industry & Business → Models & Releases → Inference & Hardware | **모든 메일**(체험 메일 · 헤드라인 칸 포함) |
| 관심 낮음 소스 | 카탈로그 `low_interest: true`(`hf-blog`) — 오늘의 핵심 후보에서 제외 · `focus` 에서 어느 칸이든 작은 카드 | 핵심 후보 제외는 **모든 메일** |

`focus` 의 큰 카드 = 오늘의 핵심 · 위쪽 네 칸 · 5대 기업 큰 발표. 작은 카드 = Models & Releases · Inference & Hardware 의 그 밖 글 · Hugging Face 글.
(v76 기준 — Industry & Business 칸은 §7 의 후속 변경으로 작은 카드 칸이 된다.)
언제나 큰 카드 = ⚠ 카드 · 요약 첫 문장을 못 자른 카드. 분야 라벨이 없는 날과 핵심이 없는 날의 `brief` 는 줄이지 않는다.
기존 값(`full` · `summary` · `title-only`)의 카드 크기는 그대로다. 라벨 프롬프트는 한 글자도 바뀌지 않았다(`AREAS` 불변 · 그리는 순서는 `BAND_ORDER`).

## 2. 운영 데이터 변경

- **수신자 7명의 깊이 = `focus`**(2026-12-05 12:34Z, `briefing-users` 의 `depth` · 사용자 결정 "set all user to focus").
  도구 = 작업 노트 `tools/b001_set_depth.py`(기본 미리보기 · `--apply` 로 쓰기). 변경 전 값은 7명 모두 `full`.

## 3. 검증

- 테스트 전체 통과(새 테스트 18개는 구현 전 실패 확인) · `ruff` 통과.
- 운영 경로 재생(11-17~12-04, 18일 281장, 발송 없음): 평일 `full` 약 36분 → `focus` 약 28분 → `brief` 약 14분 ·
  핵심 3 이 바뀐 날 18일 중 1~3일 · 첫 문장을 못 자른 카드 1장(큰 카드로 실림). 상세 = 작업 노트 §10.
- 배포 뒤: DEFAULT 엔드포인트 `liveVersion=76` READY(12:33Z) · dispatch Lambda `BRIEFING_DRY_RUN=0` · `invoke_runtime --mode smoke` 7명 workflow_complete.
- **시험 발송**(12:34Z 접수 → 12:39Z 기록): 관리자 행을 복제한 임시 수신자 `tmp-b001-focus-test`(깊이 `focus` · 관리자 주소로만 발송 · 접수 직후 행 삭제).
  발송 기록 = sent · 발행 17 · 격리 0 · 134초 · $0.51. 로그 = `top picks 선정` 1줄(3장) · 분야 6칸(Agents 2 · Applied AI 1 · Models 6 ·
  Inference 2 · Safety 3 · Industry 3) · 카드 실패 0 · 백그라운드 오류 0 · 해석 폴백 2(B-005 의 기존 현상).
  메일 모양(구역 머리 · 작은 카드)은 받은편지함에서 확인한다 — 런타임은 메일 HTML 을 저장하지 않는다.

## 4. 첫 정기 run 확인 (2026-12-05 20:00Z = 12-06 05:00 KST)

```
aws logs filter-log-events --region us-east-1 --log-group-name /aws/bedrock-agentcore/runtimes/briefing_agent-b9uh7rDAqL-DEFAULT \
  --start-time <12-05 19:55Z epoch_ms> --filter-pattern '"top picks 선정"' --query 'events[].message' --output text
```

- 수신자 7명 모두 sent(`briefing-sent-log` run_date 2026-12-05).
- `top picks 선정` 줄에 Hugging Face 글이 없다.
- 메일: 칸 순서가 새 순서 · 구역 머리 「관심 분야」 · 「짧게 보는 소식」 · Models & Releases 와 Inference & Hardware 의 카드가 작은 카드.
- `pipeline card` · `scheduled bg` 경고 0.

## 5. 되돌리기

- **카드 크기만**: `uv run python docs/work_note/Dec-2026/261201-b001-reading-load/tools/b001_set_depth.py --depth full --apply` — 재배포 없이 다음 메일부터.
- **칸 순서 · Hugging Face 핵심 제외**: 코드 되돌림(`ab547f9`) + runtime 재배포.

## 6. 알아 둘 점 · 남은 일

- ★ **웹 폼은 아직 새 값을 모른다.** `focus` 인 수신자가 웹 폼으로 프로필을 저장하면 "알 수 없는 depth" 로 거부된다(폼에서 다른 깊이를 고르면
  `focus` 가 덮어써진다). 2단계 = 웹 폼과 프로필 검증(`webapi/catalog.py` 의 `DEPTHS`)을 `full` · `focus` · `brief` 로 교체, `summary`(체험 메일 ·
  웹 폼 기본값 — 지금 `full` 과 같은 동작) · `title-only`(쓰는 사람 없음) 정리. 사용자 결정 대기.
- 계획과 달라진 점 둘은 사용자에게 알린 뒤 그대로 배포했다: 구역 머리 이름 「업계 소식 · 짧게」 → 「짧게 보는 소식」 · 핵심이 없는 날의 `brief` 는 줄이지 않음.
- 임시 수신자의 발송 기록과 원장 줄(`tmp-b001-focus-test`, run_date 2026-12-05)은 남아 있다 — 실제 수신자의 기록과 섞이지 않는다.
- 시험 메일에는 관리자가 그날 아침에 이미 받은 기사도 들어 있다(임시 수신자는 지난 발송 기록이 없어서) — 정기 메일은 평소대로 새 기사만 싣는다.

## 7. 후속 — Industry & Business 칸을 작은 카드로 (2026-12-05, 배포됨 — runtime v77 12:48Z)

- 사용자가 시험 메일을 보고 지시: "make ◆ Industry & Business 3건 section small card".
- 변경 = `areas.FOCUS_AREAS` 를 위쪽 네 칸 → **세 칸**(AI Agents · Applied AI · Safety, Security & Policy). 그리는 순서는 그대로라
  Industry & Business 는 4번째 = 작은 카드 칸 중 맨 위(구역 머리 「짧게 보는 소식」 바로 아래). 5대 기업 큰 발표 예외는 이 칸에도 적용된다.
- 테스트 3개를 먼저 실패시킨 뒤 수정, 전체 통과. 어림 효과(작은 카드 200자 근사, 18일): 평일 큰 카드 12.5장 → 11.5장 · 읽는 시간 약 1분 감소.
- 사용자 지시("yes")로 main `4ff0989` 병합 · push → runtime **v77** READY(12:48Z) · dispatch Lambda `BRIEFING_DRY_RUN=0` · smoke 7명 통과 · 수신자 7명 깊이 `focus` 그대로.
- 병합된 코드로 12-03 발송분을 다시 그려 확인(발송 없음): Industry & Business 2건이 「짧게 보는 소식」 구역의 작은 카드 · 그날 큰 카드 12장 + 작은 카드 6장.
- **v77 시험 발송**(사용자 요청, 12:53Z 접수 → 12:55Z 기록): 임시 수신자 `tmp-b001-focus-test2`(관리자 주소로만 · 접수 직후 행 삭제) — sent · 발행 17 · 격리 0 · 47초 · $0.22. 로그 = 핵심 3 선정 1줄 · 분야 6칸(Agents 3 · Applied AI 1 · Models 6 · Inference 2 · Safety 2 · Industry 3) · 카드 실패 0 · 백그라운드 오류 0.
- 첫 정기 run(§4)의 확인 항목에 "Industry & Business 칸이 작은 카드"를 더한다.
