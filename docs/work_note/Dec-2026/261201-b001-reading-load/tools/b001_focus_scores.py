"""B-001 — focus 모양의 구역별 중요도 점수(계산만). 입력 = `b001_measure.py` 의 JSON.

focus 규칙: 오늘의 핵심 · AI Agents · Applied AI = 큰 카드. 나머지 네 칸 = 작은 카드, 단 5대 기업 큰 발표(등급 1)는 큰 카드.
표기: 점수 뒤 `*` = 아래쪽 네 칸에서 예외로 큰 카드가 되는 5대 기업 큰 발표.
usage: python b001_focus_scores.py b001-measure.json
"""
from __future__ import annotations

import json
import statistics as st
import sys

AREAS = ("AI Agents", "Applied AI", "Models & Releases", "Inference & Hardware",
         "Safety, Security & Policy", "Industry & Business")
INTEREST = ("AI Agents", "Applied AI")
rep = json.load(open(sys.argv[1], encoding="utf-8"))
days = rep["days"]
SECTIONS = ("오늘의 핵심",) + AREAS


def section_of(r) -> str:
    return "오늘의 핵심" if r["top"] else r["area"]


def is_big(r) -> bool:
    return r["top"] or r["area"] in INTEREST or r["tier"] == 1


grid = {s: {} for s in SECTIONS}
big, small = [], []
for d, v in days.items():
    rows = sorted(v.get("labels", []), key=lambda r: r["pos"])
    for s in SECTIONS:
        cells = []
        for r in rows:
            if section_of(r) != s:
                continue
            star = "*" if (not r["top"] and r["area"] not in INTEREST and r["tier"] == 1) else ""
            cells.append(f"{r['imp']}{star}")
        grid[s][d] = " ".join(cells) if cells else "-"
    for r in rows:
        (big if is_big(r) else small).append((d, r))

dl = list(days)
print("구역".ljust(28), " | ".join(f"{d[5:]} {days[d]['weekday']}".ljust(11) for d in dl))
for s in SECTIONS:
    print(s.ljust(28), " | ".join(grid[s][d].ljust(11) for d in dl))

print("\n[요약] 7일 합계")
for s in SECTIONS:
    xs = [r["imp"] for v in days.values() for r in v.get("labels", []) if section_of(r) == s]
    if xs:
        print(f"  {s:<28} {len(xs):>3}장 · 평균 {st.mean(xs):.1f} · 4 이상 {sum(1 for x in xs if x >= 4):>2} · 2 이하 {sum(1 for x in xs if x <= 2):>2}")
print(f"  큰 카드  {len(big):>3}장 · 평균 {st.mean(r['imp'] for _, r in big):.1f} · 4 이상 {sum(1 for _, r in big if r['imp'] >= 4)} · 2 이하 {sum(1 for _, r in big if r['imp'] <= 2)}")
print(f"  작은 카드 {len(small):>3}장 · 평균 {st.mean(r['imp'] for _, r in small):.1f} · 4 이상 {sum(1 for _, r in small if r['imp'] >= 4)} · 2 이하 {sum(1 for _, r in small if r['imp'] <= 2)}")
per_day_big = [sum(1 for dd, _ in big if dd == d) for d in dl]
per_day_small = [sum(1 for dd, _ in small if dd == d) for d in dl]
print("  날짜별 큰/작은 카드 수:", ", ".join(f"{d[5:]} {b}/{s}" for d, b, s in zip(dl, per_day_big, per_day_small)))

print("\n[작은 카드가 되는 중요도 4 이상]")
for d, r in small:
    if r["imp"] >= 4:
        print(f"  {d[5:]} imp {r['imp']} [{r['area']}] {r['media']}: {r['title'][:64]}")
print("\n[큰 카드로 남는 중요도 2 이하]")
for d, r in big:
    if r["imp"] <= 2:
        where = "핵심" if r["top"] else r["area"]
        print(f"  {d[5:]} imp {r['imp']} [{where}] {r['media']}: {r['title'][:64]}")
print("\n[예외로 큰 카드가 되는 5대 기업 큰 발표(아래쪽 네 칸)]")
for d, r in big:
    if not r["top"] and r["area"] not in INTEREST:
        print(f"  {d[5:]} imp {r['imp']} [{r['area']}] {r['media']}: {r['title'][:64]}")
