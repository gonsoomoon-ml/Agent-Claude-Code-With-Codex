#!/usr/bin/env python3
"""목록에는 있는데 한 번도 수집되지 않은 글 찾기 — 읽기 전용(목록 · 글 페이지 다시 받기 + source-store 조회).

    uv run python <이 파일> [SINCE=2026-10-20]

대상 = 상한을 "목록 순서 앞에서부터" 세는 html 소스(선별 판정자 없음 · 날짜 창 48시간): anthropic · anthropic-eng ·
claude-blog · google-dev. 글마다: 목록 순서 · 글 날짜 · source-store 에 있는지. 없는 글은 그 글이 날짜 창 안에 있던
두 run(글 날짜 D 와 D+1)에서 "목록에서 그 글보다 앞에 있고 창 안에 든 글 수"를 센다 — 상한(cap) 이상이면 상한에 밀린 것.
★ 목록 순서는 지금 것이다(당시 순서 아님) — 앞선 글 수는 추정. google-dev 는 AI 관련성 필터도 있어 "없음"의 원인이 둘이다.
"""
from __future__ import annotations

import sys
from datetime import date, timedelta

import boto3

from briefing.core.article_identity import cite_key
from briefing.core.retrieval.sources import CATALOG, _article_links, _extract_article, _http_get

SINCE = sys.argv[1] if len(sys.argv) > 1 else "2026-10-20"
KEYS = ("anthropic", "anthropic-eng", "claude-blog", "google-dev")

t = boto3.resource("dynamodb", region_name="us-east-1").Table("briefing-source-store")
kw = dict(ProjectionExpression="#u", ExpressionAttributeNames={"#u": "url"})
r = t.scan(**kw)
urls = [i.get("url", "") for i in r["Items"]]
while "LastEvaluatedKey" in r:
    r = t.scan(ExclusiveStartKey=r["LastEvaluatedKey"], **kw)
    urls += [i.get("url", "") for i in r["Items"]]
stored = {cite_key(u) for u in urls if u}
print(f"source-store 주소 {len(stored)}개\n")

for key in KEYS:
    src = next(s for s in CATALOG if s.key == key)
    cap = src.max_items or 5
    listing = _http_get(src.url)
    links = _article_links(listing, src.url, src.article_path, src.exclude_paths, src.extra_article_prefixes)
    for extra in src.listing_urls:
        for u in _article_links(_http_get(extra) or "", src.url, src.article_path, src.exclude_paths, src.extra_article_prefixes):
            if u not in links:
                links.append(u)
    rows = []   # (순서, 날짜, 수집됨, 주소, 제목)
    for n, u in enumerate(links, 1):
        page = _http_get(u)
        art = _extract_article(page, u, src.key, src.url) if page else None
        if not art:
            continue
        rows.append((n, art.published_at[:10], cite_key(art.url) in stored or cite_key(u) in stored, u, art.title))
    recent = [x for x in rows if x[1] >= SINCE]
    miss = [x for x in recent if not x[2]]
    print(f"=== {src.name} ({key}) · 상한 {cap} · 목록 링크 {len(links)} · 날짜 {SINCE} 이후 글 {len(recent)} · 그중 미수집 {len(miss)}")
    for n, d, ok, u, title in recent:
        print(f"  {n:2d}. {d} {'수집' if ok else '미수집 ◀'} · {title[:70]}")
    for n, d, _ok, u, title in miss:
        try:
            d0 = date.fromisoformat(d)
        except ValueError:
            continue
        notes = []
        for run in (d0, d0 + timedelta(days=1)):
            win = {(run - timedelta(days=1)).isoformat(), run.isoformat()}
            ahead = [x for x in rows if x[0] < n and x[1] in win]
            notes.append(f"run {run.isoformat()[5:]}: 앞선 창 안 글 {len(ahead)}개(그중 이미 수집된 글 {sum(1 for x in ahead if x[2])})")
        print(f"     ↳ 미수집 '{title[:50]}' — " + " · ".join(notes))
    print()
