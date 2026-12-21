"""B-001 검증 — 구현한 규칙을 최근 발송분에 운영 경로로 다시 돌린다(발송 없음).

확인하는 것:
  ① 관심 낮음 소스(카탈로그 `low_interest`)를 오늘의 핵심 후보에서 빼면 핵심 3 이 어떻게 바뀌나
  ② 깊이 full / focus / brief 로 그린 메일의 글자 수 · 큰 카드와 작은 카드 수
  ③ 요약 첫 문장을 못 자르는 카드 수(그 카드는 큰 카드로 실린다)
읽기 전용(DDB ledger · card-cache · source-store) + Bedrock 라벨 호출(하루 1회 — 운영 `make_bedrock_labels`).
★ 라벨은 재생이라 운영 run 의 라벨과 다를 수 있다 — 날짜 하나의 결과로 결론 내지 않는다.

usage: BACKEND=dynamo uv run python b001_replay_focus.py --since 2026-11-17 --until 2026-12-04 --out DIR [--preview 2026-12-03]
수신자 = 환경변수 B001_USER_ID, 없으면 WEEKLY_ADMIN_USER_ID(.env) — 식별자를 코드에 적지 않는다.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import statistics as st
import sys
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
from b001_measure import load_day  # noqa: E402

from briefing.core import render, top_picks as tp  # noqa: E402
from briefing.core.config import load_settings  # noqa: E402
from briefing.core.retrieval.relevance_bedrock import make_bedrock_labels  # noqa: E402
from briefing.core.retrieval.sources import CATALOG  # noqa: E402
from briefing.core.stores.backends import make_stores  # noqa: E402

CPM = 500   # 가정: 분당 500자
DEPTHS = ("full", "focus", "brief")
LOW_NAMES = {s.name for s in CATALOG if s.low_interest}
_TAG = re.compile(r"<[^>]+>")


def visible_chars(mail: str) -> int:
    """메일 HTML 에서 눈에 보이는 글자 수(태그 제거 · 공백 정리)."""
    return len(" ".join(html.unescape(_TAG.sub(" ", mail)).split()))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", required=True)
    ap.add_argument("--until", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default="", help="이 날짜의 메일 HTML 세 장을 OUT 에 쓴다")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    settings = load_settings()
    user_id = os.environ.get("B001_USER_ID") or os.environ.get("WEEKLY_ADMIN_USER_ID", "")
    assert user_id, "B001_USER_ID 또는 WEEKLY_ADMIN_USER_ID 가 필요하다"
    store, cache, ledger = make_stores(settings)
    label_fn = make_bedrock_labels(settings)
    d0, d1 = date.fromisoformat(a.since), date.fromisoformat(a.until)
    days = [(d0 + timedelta(days=k)).isoformat() for k in range((d1 - d0).days + 1)]
    print("관심 낮음 소스:", sorted(LOW_NAMES))

    report = {}
    for rd in days:
        items, _ = load_day(ledger, cache, store, user_id, rd, settings.author_model_id)
        wd = date.fromisoformat(rd).strftime("%a")
        cards = [i["g"] for i in items]
        secs = [i["cat"] for i in items]
        if sum(1 for g in cards if g.decision == "PUBLISH") < tp.TOP_MIN_CARDS:
            print(f"{rd} {wd} 카드 {len(cards)}장 — 라벨 문턱 미만, 건너뜀", flush=True)
            continue
        try:
            labels = sorted(label_fn(cards, secs), key=lambda lb: lb["n"])
        except Exception as err:  # noqa: BLE001 — 하루 실패가 전체를 막지 않게
            print(f"{rd} {wd} 라벨 실패 {type(err).__name__}: {err}", flush=True)
            continue
        title = {i["g"].card.source_id: i["title"] for i in items}
        media = {i["g"].card.source_id: i["media"] for i in items}
        low_ids = {sid for sid, m in media.items() if m in LOW_NAMES}
        before = tp.pick_top(cards, labels, secs)
        after = tp.pick_top(cards, labels, secs, exclude=low_ids)
        areas = tp.areas_of(cards, labels)
        big = tp.big_launches_of(cards, labels)
        cats = {i["g"].card.source_id: i["cat"] for i in items}
        day = {"weekday": wd, "cards": len(cards), "low": len(low_ids), "top_before": [title[s] for s in before],
               "top_after": [title[s] for s in after], "top_changed": tuple(before) != tuple(after),
               "no_first_sentence": sum(1 for g in cards if not render._first_sentence(g.card.summary))}
        for depth in DEPTHS:
            user = SimpleNamespace(id="replay", depth=depth, lens="engineer", send_hour=5)
            with_store = store if rd == a.preview else None   # 출처줄(원문 링크)은 미리보기 날짜에만 — 통계는 본문 글자만
            mail = render.render_email(cards, user, settings, with_store, source_categories=cats,
                                       today=render.format_briefing_date(rd), top_picks=after, card_areas=areas,
                                       big_launches=big, low_interest=low_ids)
            small = mail.count(render._SMALL_NOTE)
            day[depth] = {"chars": visible_chars(mail), "small": small, "big": len(cards) - small}
            if rd == a.preview:
                (out / f"preview-{rd}-{depth}.html").write_text(mail, encoding="utf-8")
        report[rd] = day
        print(f"{rd} {wd} 카드 {len(cards):>2} · 관심 낮음 {len(low_ids)} · 핵심 {'바뀜' if day['top_changed'] else '같음'} · "
              + " · ".join(f"{d} {day[d]['chars']}자(큰 {day[d]['big']}/작은 {day[d]['small']})" for d in DEPTHS)
              + f" · 첫 문장 실패 {day['no_first_sentence']}", flush=True)

    (out / "replay.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    wk = [v for v in report.values() if v["weekday"] not in ("Sat", "Sun")]
    print(f"\n[요약] {len(report)}일(평일 {len(wk)})")
    for depth in DEPTHS:
        chars = st.median(v[depth]["chars"] for v in wk)
        print(f"  {depth:<5} 평일 중앙 {chars:.0f}자 · 약 {chars / CPM:.0f}분 · 큰 {st.median(v[depth]['big'] for v in wk):g}장 + "
              f"작은 {st.median(v[depth]['small'] for v in wk):g}장")
    changed = {d: v for d, v in report.items() if v["top_changed"]}
    print(f"  핵심 3 이 바뀐 날: {len(changed)}/{len(report)}")
    for d, v in changed.items():
        gone = [t for t in v["top_before"] if t not in v["top_after"]]
        new = [t for t in v["top_after"] if t not in v["top_before"]]
        print(f"    {d}: 빠짐 {[t[:50] for t in gone]} → 들어옴 {[t[:50] for t in new]}"
              + ("" if v["top_after"] else " (3장 미달 — 핵심 칸 생략)"))
    total = sum(v["cards"] for v in report.values())
    print(f"  요약 첫 문장을 못 자르는 카드: {sum(v['no_first_sentence'] for v in report.values())}/{total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
