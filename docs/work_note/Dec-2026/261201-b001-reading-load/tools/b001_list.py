"""B-001 표본 목록 — 핵심 3 밖에 놓인 중요도 4 이상 카드와, 핵심 3 에 든 중요도 3 이하 카드(평일).

usage: python b001_list.py b001-measure.json
"""
from __future__ import annotations

import json
import sys
from collections import Counter

rep = json.load(open(sys.argv[1], encoding="utf-8"))
out_hi, top_low = [], []
for d, v in rep["days"].items():
    if v["weekday"] in ("Sat", "Sun"):
        continue
    lb = v.get("labels", [])
    for r in lb:
        row = (d[5:], f"{r['pos']}/{len(lb)}", r["imp"], f"t{r['tier']}", r["type"], r["area"], r["media"], r["title"][:62])
        if r["imp"] >= 4 and not r["top"]:
            out_hi.append(row)
        if r["top"] and r["imp"] <= 3:
            top_low.append(row)

print(f"[A] 핵심 3 밖의 중요도 4 이상 카드 {len(out_hi)}장 — 날짜 · 위치/전체 · 중요도 · 등급 · 종류 · 분야 · 소스 · 제목")
for row in out_hi:
    print("  " + " | ".join(str(x) for x in row))
print("  분야:", dict(Counter(r[5] for r in out_hi).most_common()))
print("  등급:", dict(Counter(r[3] for r in out_hi).most_common()), "· 종류:", dict(Counter(r[4] for r in out_hi).most_common()))
print(f"\n[B] 핵심 3 에 든 중요도 3 이하 카드 {len(top_low)}장")
for row in top_low:
    print("  " + " | ".join(str(x) for x in row))
print("  등급:", dict(Counter(r[3] for r in top_low).most_common()), "· 분야:", dict(Counter(r[5] for r in top_low).most_common()))
