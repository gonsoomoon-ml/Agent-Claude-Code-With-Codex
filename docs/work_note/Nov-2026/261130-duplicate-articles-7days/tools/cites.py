#!/usr/bin/env python3
"""새어 나간 후보의 본문 링크 보기 — 읽기 전용. 기사 페이지를 다시 받아 운영과 같은 함수(_cited_keys)로 인용 키를 뽑는다.

    uv run python <이 파일>

묶음마다: 각 글이 본문에서 링크한 바깥 주소(인용 키) · 원문 글의 cite_key 가 그 안에 있는지 · 두 재보도가 같은 주소를 링크하는지.
"""
from __future__ import annotations

from briefing.core.article_identity import cite_host, cite_key
from briefing.core.retrieval.sources import _cited_keys, _http_get

GROUPS = {
    "Claude artifacts → 데스크톱 앱 (원문 11-24 발송 → 재보도 11-25 발송)": [
        ("원문 Claude Blog", "https://claude.com/resources/articles/install-as-app"),
        ("재보도 The Decoder", "https://the-decoder.com/anthropic-turns-claude-artifacts-into-standalone-desktop-apps-for-macos-and-windows/"),
    ],
    "Z.ai GLM-5.4 (재보도 둘, 원문 미수집)": [
        ("The Decoder 11-23", "https://the-decoder.com/z-ai-follows-openai-into-loop-transformer-territory-with-its-new-750b-flagship-model/"),
        ("PyTorch Korea 11-24", "https://discuss.pytorch.kr/t/z-ai-750b-28-glm-5-4-coding-plan/12632"),
    ],
    "PrismML Ternary Bonsai 2.5 (재보도 둘, 원문 미수집)": [
        ("The Decoder 11-25", "https://the-decoder.com/prismml-squeezes-an-agent-based-coding-model-with-27-billion-parameters-into-5-9-gb/"),
        ("PyTorch Korea 11-26", "https://discuss.pytorch.kr/t/prismml-fp16-90-5-93gb-ternary-bonsai-2-5-27b/12653"),
    ],
    "Claude Ship (재보도 11-24 → 공식 안내서 11-25)": [
        ("The Decoder 11-24", "https://the-decoder.com/anthropics-claude-ship-lets-ai-agents-review-fix-and-approve-pull-requests-on-their-own/"),
        ("Claude Developer Blog 11-25", "https://claude.dev/blog/the-work-after-you-open-a-pr/"),
    ],
}

for name, items in GROUPS.items():
    print(f"\n================ {name}")
    cited = {}
    for label, url in items:
        try:
            html = _http_get(url)
            keys = tuple(_cited_keys(html, url))
        except Exception as e:  # noqa: BLE001
            print(f"  {label}: 받기 실패 {type(e).__name__}: {e}")
            continue
        cited[label] = keys
        hosts = sorted({cite_host(k) for k in keys})
        print(f"  {label}: 자기 키 = {cite_key(url)}")
        print(f"     인용 키 {len(keys)}개 · 호스트 {hosts}")
        for k in keys:
            print(f"       - {k}")
    labels = list(cited)
    if len(labels) == 2:
        a, b = labels
        ka, kb = cite_key(items[0][1]), cite_key(items[1][1])
        print(f"  → '{b}' 가 '{a}' 를 정확히 링크: {ka in cited[b]} · 같은 사이트 링크: {cite_host(ka) in {cite_host(k) for k in cited[b]}}")
        print(f"  → '{a}' 가 '{b}' 를 정확히 링크: {kb in cited[a]}")
        print(f"  → 두 글이 함께 링크한 주소: {sorted(set(cited[a]) & set(cited[b]))}")
        print(f"  → 두 글이 함께 링크한 사이트: {sorted({cite_host(k) for k in cited[a]} & {cite_host(k) for k in cited[b]})}")
