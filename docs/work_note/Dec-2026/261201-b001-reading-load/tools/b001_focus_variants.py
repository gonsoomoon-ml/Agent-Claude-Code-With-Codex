"""B-001 — focus 규칙 변형 비교(계산만). 입력 = `b001_measure.py` 의 JSON 여러 개(같은 날짜는 뒤 파일이 이긴다).

변형:
  A  지금 합의안  : 큰 카드 = 핵심 3 ∪ {AI Agents, Applied AI} 칸 ∪ 5대 기업 큰 발표
  B  A + Safety   : 관심 칸에 Safety, Security & Policy 추가
  C  B + HF 작게  : Hugging Face 글은 핵심 3 밖에서는 항상 작은 카드
작은 카드 글자 수 = 200자로 근사(제목 약 77 + 요약 첫 문장 약 119 — 2026-12-01 실측 중앙값).
usage: python b001_focus_variants.py a.json [b.json ...]
"""
from __future__ import annotations

import json
import statistics as st
import sys

SHORT = 200
CPM = 500
days = {}
for p in sys.argv[1:]:
    days.update(json.load(open(p, encoding="utf-8"))["days"])
days = dict(sorted(days.items()))


def big_a(r):
    return r["top"] or r["area"] in ("AI Agents", "Applied AI") or r["tier"] == 1


def big_b(r):
    return big_a(r) or r["area"] == "Safety, Security & Policy"


def big_c(r):
    if r["top"]:
        return True
    if "hugging" in r["media"].lower():
        return False
    return big_b(r)


rows = [(d, r) for d, v in days.items() for r in v.get("labels", [])]
wk = {d: v for d, v in days.items() if v["weekday"] not in ("Sat", "Sun") and v.get("labels")}
print(f"기간 {min(days)}~{max(days)} · {len(days)}일(평일 {len(wk)}) · 카드 {len(rows)}장")
base = st.median(sum(r["chars"] for r in v["labels"]) for v in wk.values())
print(f"full: 평일 중앙 {base:.0f}자 · 약 {base / CPM:.0f}분\n")
def big_d(r):
    if r["top"]:
        return True
    if "hugging" in r["media"].lower():
        return False
    return big_b(r) or r["area"] == "Industry & Business"


for name, fn in (("A 지금 합의안", big_a), ("B A + Safety 칸", big_b), ("C B + Hugging Face 작게", big_c),
                 ("D C + Industry 칸", big_d)):
    big = [r for _, r in rows if fn(r)]
    small = [r for _, r in rows if not fn(r)]
    tot = [sum(r["chars"] if fn(r) else SHORT for r in v["labels"]) for v in wk.values()]
    nb = [sum(1 for r in v["labels"] if fn(r)) for v in wk.values()]
    ns = [sum(1 for r in v["labels"] if not fn(r)) for v in wk.values()]
    print(f"[{name}]")
    print(f"  큰 카드 {len(big)}장 · 평균 점수 {st.mean(r['imp'] for r in big):.2f} · 2 이하 {sum(1 for r in big if r['imp'] <= 2)}")
    print(f"  작은 카드 {len(small)}장 · 평균 점수 {st.mean(r['imp'] for r in small):.2f} · 4 이상 {sum(1 for r in small if r['imp'] >= 4)} (5점 {sum(1 for r in small if r['imp'] == 5)})")
    print(f"  평일 하루: 큰 {st.median(nb):g}장 + 작은 {st.median(ns):g}장 · 중앙 {st.median(tot):.0f}자 · 약 {st.median(tot) / CPM:.0f}분 (full 대비 -{1 - st.median(tot) / base:.0%})")
    by = {}
    for r in small:
        if r["imp"] >= 4:
            by[r["area"]] = by.get(r["area"], 0) + 1
    print("  작은 카드가 되는 4 이상의 분야:", dict(sorted(by.items(), key=lambda kv: -kv[1])))
    print()

print("[C 에서 작은 카드가 되는 중요도 4 이상 — 전부]")
for d, r in rows:
    if not big_c(r) and r["imp"] >= 4:
        print(f"  {d[5:]} imp {r['imp']} [{r['area']}] {r['media']}: {r['title'][:60]}")
print("\n[분야별 18일 합계] 장수 · 평균 · 4 이상 · 2 이하 · 핵심 3")
for a in ("AI Agents", "Applied AI", "Safety, Security & Policy", "Models & Releases", "Industry & Business", "Inference & Hardware"):
    sub = [r for _, r in rows if r["area"] == a]
    print(f"  {a:<28} {len(sub):>3}장 · 평균 {st.mean(r['imp'] for r in sub):.1f} · 4 이상 {sum(1 for r in sub if r['imp'] >= 4):>2} · 2 이하 {sum(1 for r in sub if r['imp'] <= 2):>2} · 핵심 {sum(1 for r in sub if r['top']):>2}")
