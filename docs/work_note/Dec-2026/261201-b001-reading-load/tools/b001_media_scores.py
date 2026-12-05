"""B-001 — 소스(매체)별로 카드가 어느 구역에 들어가고 몇 점을 받는지(계산만). 입력 = `b001_measure.py` 의 JSON 여러 개.

같은 날짜가 여러 파일에 있으면 뒤 파일이 이긴다.
usage: python b001_media_scores.py <media 이름 일부> a.json [b.json ...]
"""
from __future__ import annotations

import json
import statistics as st
import sys
from collections import Counter

INTEREST = ("AI Agents", "Applied AI")
needle = sys.argv[1].lower()
days = {}
for p in sys.argv[2:]:
    days.update(json.load(open(p, encoding="utf-8"))["days"])
days = dict(sorted(days.items()))
rows = [(d, r) for d, v in days.items() for r in v.get("labels", [])]
print(f"기간 {min(days)}~{max(days)} · {len(days)}일 · 카드 {len(rows)}장")


def size(r) -> str:
    return "큰" if (r["top"] or r["area"] in INTEREST or r["tier"] == 1) else "작은"


print("\n[매체별] 장수 · 평균 점수 · 핵심 3 · focus 큰/작은")
by = Counter(r["media"] for _, r in rows)
for m, n in by.most_common():
    sub = [r for _, r in rows if r["media"] == m]
    print(f"  {m:<26} {n:>3}장 · 평균 {st.mean(r['imp'] for r in sub):.1f} · 핵심 {sum(1 for r in sub if r['top']):>2} · "
          f"큰 {sum(1 for r in sub if size(r) == '큰'):>2} / 작은 {sum(1 for r in sub if size(r) == '작은'):>2}")

print(f"\n['{sys.argv[1]}' 카드 목록]")
for d, r in rows:
    if needle in r["media"].lower():
        where = "오늘의 핵심" if r["top"] else r["area"]
        print(f"  {d[5:]} imp {r['imp']} · {size(r)} 카드 · [{where}] {r['title'][:66]}")
