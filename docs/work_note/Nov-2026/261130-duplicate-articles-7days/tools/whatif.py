#!/usr/bin/env python3
"""새어 나간 후보 쌍을 운영 판정자(재보도 판정 · Haiku)에 직접 묻기 — 읽기 전용(판정 호출만).

    uv run python <이 파일> <cards.tsv> [반복 수=3]

쌍이 운영에서 만들어지지 않은 이유(링크 없음 · 원문 미수집)는 따로 확인했다 — 여기서는 "쌍이 만들어졌다면 뺐을까"만 본다.
"""
from __future__ import annotations

import sys

import boto3

from briefing.core.config import load_settings
from briefing.core.retrieval.relevance_bedrock import make_bedrock_rereport
from briefing.core.retrieval.sources import _extract_article, _http_get

REPS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
cards = [ln.rstrip("\n").split("\t") for ln in open(sys.argv[1])]
t = boto3.resource("dynamodb", region_name="us-east-1").Table("briefing-source-store")
r = t.scan(ProjectionExpression="source_id")
ids = [i["source_id"] for i in r["Items"]]
while "LastEvaluatedKey" in r:
    r = t.scan(ProjectionExpression="source_id", ExclusiveStartKey=r["LastEvaluatedKey"])
    ids += [i["source_id"] for i in r["Items"]]


def stored(sub: str) -> str:
    c = next(c for c in cards if sub in c[4])
    sid = next(i for i in ids if i.startswith(c[7]))
    return str(t.get_item(Key={"source_id": sid})["Item"]["text"])


u = "https://claude.com/resources/articles/introducing-claude-ship"
ship = _extract_article(_http_get(u), u, "claude-blog", "https://claude.com/resources/articles").raw_text

PAIRS = [
    ("artifacts 앱: 원문(Claude Blog, 11-24 발송) ← The Decoder(11-25 발송)",
     stored("Turn artifacts into Mac and Windows apps"), stored("Anthropic turns Claude Artifacts")),
    ("Claude Ship: 원문(미수집, 지금 받은 본문) ← The Decoder(11-24 발송)",
     ship, stored("Anthropic's Claude Ship lets AI agents")),
    ("Claude Ship: 원문(미수집) ← Claude Developer Blog 안내서(11-25 발송)",
     ship, stored("A practical guide to shipping with Claude Code")),
    ("Z.ai GLM-5.4: The Decoder(11-23 발송) ← PyTorch Korea(11-24 발송)",
     stored("Z.ai follows OpenAI into loop transformer"), stored("Z.ai, 750B")),
    ("PrismML: The Decoder(11-25 발송) ← PyTorch Korea(11-26 발송)",
     stored("PrismML shrinks a 54 GB"), stored("PrismML, FP16")),
]
judge = make_bedrock_rereport(load_settings())
for name, a, b in PAIRS:
    vs = [judge(a, b) for _ in range(REPS)]
    same = sum(1 for v in vs if v.same is True)
    none = sum(1 for v in vs if v.same is None)
    print(f"\n{name}\n   A {len(a)}자 · B {len(b)}자 · '같은 발표' {same}/{REPS} · 읽기 실패 {none}")
    for v in vs:
        print(f"   - {v.same}: {v.reason[:200]}")
