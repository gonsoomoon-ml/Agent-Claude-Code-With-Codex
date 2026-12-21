#!/usr/bin/env python3
"""Claude Blog 목록을 지금 다시 받아, 운영과 같은 규칙으로 고른 링크와 각 글의 날짜를 본다 — 읽기 전용.

    uv run python <이 파일>

목적: "Introducing Claude Ship" 이 왜 수집되지 않았는지(목록에 없음 / 경로 규칙 / 추출 실패 / 날짜) 가르기.
"""
from __future__ import annotations

from briefing.core.retrieval.sources import CATALOG, _article_links, _declared_page_type, _extract_article, _http_get

src = next(s for s in CATALOG if s.key == "claude-blog")
print(f"source: {src.url} · window_hours={src.window_hours} · page_type={src.page_type!r} · article_path={src.article_path!r}")
listing = _http_get(src.url)
links = _article_links(listing, src.url, src.article_path, src.exclude_paths, src.extra_article_prefixes)
print(f"목록에서 고른 링크 {len(links)}개 · 'claude-ship' 포함 링크: {[u for u in links if 'claude-ship' in u]}")
print(f"목록 HTML 안 'introducing-claude-ship' 글자: {'introducing-claude-ship' in listing}")
for n, u in enumerate(links[:25], 1):
    page = _http_get(u)
    art = _extract_article(page, u, src.key, src.url) if page else None
    print(f"{n:2d}. {art.published_at[:10] if art else '추출 실패':10s} · {len(art.raw_text) if art else 0:5d}자 · {u.rsplit('/', 1)[-1][:70]}")

print("\n-- 원문 주소를 직접 받기")
u = "https://claude.com/resources/articles/introducing-claude-ship"
page = _http_get(u)
print(f"받은 HTML {len(page)}자 · 선언 유형 = {_declared_page_type(page)!r}")
art = _extract_article(page, u, src.key, src.url) if page else None
if art:
    print(f"추출: 날짜 {art.published_at} · {len(art.raw_text)}자 · 제목 {art.title[:80]} · url {art.url}")
else:
    print("추출 실패(None)")
