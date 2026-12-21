#!/usr/bin/env python3
"""상한 5 → 10 이 바꾸는 양 가늠 — 읽기 전용.

    uv run python <이 파일> [SINCE=2026-10-31]

Anthropic · Google 분야 소스마다:
 (1) 관리자에게 나간 카드 수(원장) — run 별 최대 · 5장 이상 나간 날 수.
 (2) RSS 소스는 지금 피드의 글 날짜로 "하루에 올라온 글 수" 분포 — 6건 이상 올라온 날이 상한 5 에서 잘린 날.
     (html 소스의 글 날짜는 `cap_misses.py` 출력 참조.)
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict

import boto3
import feedparser
from boto3.dynamodb.conditions import Key

from briefing.core.retrieval.sources import CATALOG

SINCE = sys.argv[1] if len(sys.argv) > 1 else "2026-10-31"
ADMIN = "445814b8-5001-70a6-84a6-6c010ac347ba"
ddb = boto3.resource("dynamodb", region_name="us-east-1")
ledger, store = ddb.Table("briefing-ledger"), ddb.Table("briefing-source-store")

q = dict(KeyConditionExpression=Key("user_id").eq(ADMIN) & Key("sk").gte(SINCE))
r = ledger.query(**q)
rows = list(r["Items"])
while "LastEvaluatedKey" in r:
    r = ledger.query(ExclusiveStartKey=r["LastEvaluatedKey"], **q)
    rows += r["Items"]
rows = [x for x in rows if x.get("decision") in ("PUBLISH", "QUARANTINE")]
kw = dict(ProjectionExpression="source_id, media")
r = store.scan(**kw)
media = {i["source_id"]: i.get("media", "?") for i in r["Items"]}
while "LastEvaluatedKey" in r:
    r = store.scan(ExclusiveStartKey=r["LastEvaluatedKey"], **kw)
    media.update({i["source_id"]: i.get("media", "?") for i in r["Items"]})

per = defaultdict(Counter)   # media → run_date → 장수
days = sorted({x["run_date"] for x in rows})
for x in rows:
    per[media.get(x["source_id"], "?")][x["run_date"]] += 1
total = Counter(x["run_date"] for x in rows)
print(f"기간 {days[0]} ~ {days[-1]} · run {len(days)}회 · 관리자 카드 하루 평균 {sum(total.values()) / len(days):.1f}장(최소 {min(total.values())} · 최대 {max(total.values())})\n")

print("== (1) 나간 카드 수(관리자)")
targets = [s for s in CATALOG if s.category in ("Anthropic", "Google")]
for s in targets:
    c = per.get(s.name, Counter())
    vals = [c.get(d, 0) for d in days]
    ge5 = [f"{d[5:]}={n}" for d, n in sorted(c.items()) if n >= 5]
    print(f"  {s.name:26s} 상한 {s.max_items or 5:2d}{'(선별)' if s.select else '      '} · 합 {sum(vals):3d}장 · 하루 최대 {max(vals) if vals else 0} · 5장 이상인 날 {len(ge5)}: {ge5}")

print("\n== (2) RSS 소스: 지금 피드의 날짜별 글 수")
for s in targets:
    if s.kind != "rss":
        continue
    f = feedparser.parse(s.url)
    c = Counter()
    for e in f.entries:
        t = e.get("published_parsed") or e.get("updated_parsed")
        if t:
            c[f"{t.tm_year:04d}-{t.tm_mon:02d}-{t.tm_mday:02d}"] += 1
    recent = {d: n for d, n in c.items() if d >= SINCE}
    over = {d[5:]: n for d, n in sorted(recent.items()) if n > 5}
    print(f"  {s.name:26s} 피드 글 {len(f.entries):3d}개(가장 옛 글 {min(c) if c else '-'}) · {SINCE} 이후 날 {len(recent)}일 · 하루 최대 {max(recent.values()) if recent else 0} · 6건 이상 올라온 날 {len(over)}: {over}")
