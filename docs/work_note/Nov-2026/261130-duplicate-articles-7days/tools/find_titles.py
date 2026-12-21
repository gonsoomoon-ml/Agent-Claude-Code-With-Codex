#!/usr/bin/env python3
"""제목·주소 조각으로 source-store 를 찾고, 그 글이 관리자에게 발송됐는지(원장) 함께 본다 — 읽기 전용.

    uv run python <이 파일> "Claude Ship" "install-as-app" ...
"""
from __future__ import annotations

import sys

import boto3
from boto3.dynamodb.conditions import Attr, Key

REGION = "us-east-1"
ADMIN = "445814b8-5001-70a6-84a6-6c010ac347ba"
ddb = boto3.resource("dynamodb", region_name=REGION)
store, ledger = ddb.Table("briefing-source-store"), ddb.Table("briefing-ledger")

cond = None
for s in sys.argv[1:]:
    c = Attr("title").contains(s) | Attr("url").contains(s)
    cond = c if cond is None else cond | c
kw = dict(FilterExpression=cond, ProjectionExpression="source_id, title, media, #u, fetched_at, #t",
          ExpressionAttributeNames={"#u": "url", "#t": "text"})
r = store.scan(**kw)
items = list(r["Items"])
while "LastEvaluatedKey" in r:
    r = store.scan(ExclusiveStartKey=r["LastEvaluatedKey"], **kw)
    items += r["Items"]

q = ledger.query(KeyConditionExpression=Key("user_id").eq(ADMIN) & Key("sk").gte("2026-11-10"))
rows = list(q["Items"])
while "LastEvaluatedKey" in q:
    q = ledger.query(KeyConditionExpression=Key("user_id").eq(ADMIN) & Key("sk").gte("2026-11-10"),
                     ExclusiveStartKey=q["LastEvaluatedKey"])
    rows += q["Items"]
by_sid: dict[str, list[str]] = {}
for x in rows:
    by_sid.setdefault(x["source_id"], []).append(f"{x['run_date'][5:]}:{x.get('decision')}")

for i in sorted(items, key=lambda i: str(i.get("fetched_at", ""))):
    print(f"{str(i.get('fetched_at', ''))[:16]} [{i.get('media', '?')}] {len(str(i.get('text', '')))}자 · {str(i.get('title', ''))[:90]}")
    print(f"    {i.get('url', '')}")
    print(f"    관리자 원장: {by_sid.get(i['source_id'], '기록 없음')}")
