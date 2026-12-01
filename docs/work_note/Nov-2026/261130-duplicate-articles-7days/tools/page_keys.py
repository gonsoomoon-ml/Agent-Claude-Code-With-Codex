#!/usr/bin/env python3
"""옛 재생 JSON 에서 B 제목 조각으로 주소를 찾아 지금 다시 받고, 본문 인용 키 수를 본다 — 읽기 전용.

    python page_keys.py <옛.json> <B 제목 조각> [...]
"""
import json
import sys

from briefing.core.retrieval.sources import _cited_keys, _http_get

rows = json.load(open(sys.argv[1]))
for sub in sys.argv[2:]:
    url = next(r["b_url"] for r in rows if sub in r["b_title"])
    html = _http_get(url)
    keys = _cited_keys(html, url) if html else ()
    print(f"{sub!r}: html {len(html) if html else None}자 · 인용 키 {len(keys)}\n    {url}\n    {list(keys)[:8]}")
