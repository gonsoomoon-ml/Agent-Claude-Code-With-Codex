#!/usr/bin/env python3
"""주소 조각으로 기사를 찾아, 그 기사를 받은 사용자 수(발송일 · 결정별)를 센다 — 읽기 전용.

    uv run python <이 파일> <주소 조각> [...]
"""
from __future__ import annotations

import sys
from collections import Counter

import boto3
from boto3.dynamodb.conditions import Attr

ddb = boto3.resource("dynamodb", region_name="us-east-1")
store, ledger = ddb.Table("briefing-source-store"), ddb.Table("briefing-ledger")


def scan(t, **kw):
    r = t.scan(**kw)
    out = list(r["Items"])
    while "LastEvaluatedKey" in r:
        r = t.scan(ExclusiveStartKey=r["LastEvaluatedKey"], **kw)
        out += r["Items"]
    return out


for sub in sys.argv[1:]:
    for it in scan(store, FilterExpression=Attr("url").contains(sub),
                   ProjectionExpression="source_id, title, media, #u", ExpressionAttributeNames={"#u": "url"}):
        rows = scan(ledger, FilterExpression=Attr("source_id").eq(it["source_id"]),
                    ProjectionExpression="user_id, run_date, decision")
        c = Counter((r["run_date"], r.get("decision")) for r in rows)
        print(f"[{it.get('media')}] {str(it.get('title'))[:70]}")
        for (rd, dec), n in sorted(c.items()):
            print(f"    {rd} {dec}: 사용자 {n}명")
