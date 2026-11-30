#!/usr/bin/env python3
"""같은 발표로 보이는 카드 묶음 살펴보기 — 읽기 전용.

    uv run python <이 파일> <cards.tsv>

묶음마다 카드의 발송일 · 매체 · 제목 · 길이 · 본문 앞 600자 · source-store 본문에 남은 바깥 링크 호스트를 보인다.
(본문 인용 키는 수집 시점 HTML 에서 뽑으므로 여기서는 본문 글자에 남은 주소만 참고로 본다 — 정확한 쌍은 rereport_replay 가 본다.)
"""
from __future__ import annotations

import re
import sys

import boto3

REGION = "us-east-1"
cards = [ln.rstrip("\n").split("\t") for ln in open(sys.argv[1])]
# (run_date, decision, media, fetched, title, headline, url, sid12)

CLUSTERS = {
    "Z.ai GLM-5.4": ["Z.ai follows OpenAI into loop transformer", "Z.ai, 750B"],
    "PrismML Ternary Bonsai": ["PrismML shrinks a 54 GB", "PrismML, FP16"],
    "Claude artifacts → desktop apps": ["Turn artifacts into Mac and Windows apps", "Anthropic turns Claude Artifacts"],
    "Claude Ship": ["Anthropic's Claude Ship lets AI agents", "A practical guide to shipping with Claude Code"],
    "Enterprise Frontier Safeguards": ["Zero data retention with Enterprise Frontier", "Introducing the Amazon Bedrock Trusted Access API"],
}

t = boto3.resource("dynamodb", region_name=REGION).Table("briefing-source-store")
full = {}
resp = t.scan(ProjectionExpression="source_id")
ids = [i["source_id"] for i in resp["Items"]]
while "LastEvaluatedKey" in resp:
    resp = t.scan(ProjectionExpression="source_id", ExclusiveStartKey=resp["LastEvaluatedKey"])
    ids += [i["source_id"] for i in resp["Items"]]


def get(sid12: str) -> dict:
    sid = next(i for i in ids if i.startswith(sid12))
    return t.get_item(Key={"source_id": sid})["Item"]


for name, subs in CLUSTERS.items():
    print(f"\n================ {name} ================")
    for sub in subs:
        hit = next((c for c in cards if sub in c[4]), None)
        if not hit:
            print(f"  (못 찾음: {sub})")
            continue
        it = get(hit[7])
        text = str(it.get("text", ""))
        urls = sorted({m.group(0)[:90] for m in re.finditer(r"https?://[^\s)\]>\"']+", text)})
        print(f"\n--- 발송 {hit[0]} · {hit[2]} · {len(text)}자 · 수집 {str(it.get('fetched_at', ''))[:16]}")
        print(f"    제목: {hit[4]}")
        print(f"    주소: {hit[6]}")
        print(f"    본문 속 주소 {len(urls)}개: {urls[:8]}")
        print("    본문 앞: " + " ".join(text[:600].split()))
