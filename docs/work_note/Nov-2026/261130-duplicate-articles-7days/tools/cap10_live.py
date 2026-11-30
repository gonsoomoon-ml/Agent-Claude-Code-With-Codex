#!/usr/bin/env python3
"""상한 5 와 10 을 실제 Claude Blog 목록에 대 보기 — 읽기 전용(공개 페이지 받기만).

    uv run python <이 파일>

11-24 run 을 그대로 되돌릴 수는 없어서 날짜 창을 넓혀(오늘 기준 8일 = 11-23 글까지 포함) 같은 6건이 창 안에 들게 한 뒤,
운영 수집 함수(`fetch_generic_html`)를 상한 5 와 카탈로그 값(10)으로 각각 부른다.
"""
from __future__ import annotations

from briefing.core.retrieval.sources import CATALOG, fetch_generic_html

src = next(s for s in CATALOG if s.key == "claude-blog")
WIN = 8 * 24   # 11-30 기준 11-23 00:00Z 글이 창 안(약 7.6일)
for cap in (5, src.max_items):
    arts = fetch_generic_html(src, window_hours=WIN, max_items=cap)
    titles = [a.title for a in arts]
    print(f"상한 {cap}: {len(arts)}건 · 'Introducing Claude Ship' 포함 = {'Introducing Claude Ship' in titles}")
    for a in arts:
        print(f"   {a.published_at[:10]} · {a.title[:70]}")
