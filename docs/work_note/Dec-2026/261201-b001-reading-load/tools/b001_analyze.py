"""B-001 측정 집계 — `b001_measure.py` 의 JSON 을 읽어 평일 기준 요약을 낸다(계산만, 외부 호출 없음).

usage: python b001_analyze.py b001-measure.json
"""
from __future__ import annotations

import json
import statistics as st
import sys
from collections import Counter

rep = json.load(open(sys.argv[1], encoding="utf-8"))
cpm = rep["chars_per_min_assumed"]
days = rep["days"]
wk = {d: v for d, v in days.items() if v["weekday"] not in ("Sat", "Sun")}
we = {d: v for d, v in days.items() if v["weekday"] in ("Sat", "Sun")}


def rng(xs):
    xs = list(xs)
    return f"중앙 {st.median(xs):g} · 범위 {min(xs)}~{max(xs)}"


print(f"기간 {rep['since']}~{rep['until']} · 평일 {len(wk)}회 · 주말 {len(we)}회 · 읽기 속도 가정 분당 {cpm}자")
print("\n[1] 분량")
print("평일 카드 수  :", rng(v["cards"] for v in wk.values()))
print("평일 글자 수  :", rng(v["chars_total"] for v in wk.values()))
print("평일 읽는 시간:", rng(round(v["chars_total"] / cpm) for v in wk.values()), "분(가정)")
print("주말 카드 수  :", rng(v["cards"] for v in we.values()))
print("주말 글자 수  :", rng(v["chars_total"] for v in we.values()))
tot = sum(v["chars_total"] for v in wk.values())
print("글자 구성(평일): 제목 {:.0%} · 요약 {:.0%} · 해석 {:.0%}".format(
    sum(v["chars_title"] for v in wk.values()) / tot, sum(v["chars_summary"] for v in wk.values()) / tot,
    sum(v["chars_why"] for v in wk.values()) / tot))
rows = [r for v in wk.values() for r in v.get("labels", [])]
print("카드 한 장 글자:", rng(r["chars"] for r in rows))

print("\n[2] 중요도 분포(평일, 라벨 재생)")
hist = Counter(r["imp"] for r in rows)
n = len(rows)
for k in range(1, 6):
    ch = sum(r["chars"] for r in rows if r["imp"] == k)
    print(f"  중요도 {k}: {hist.get(k, 0):>3}장 {hist.get(k, 0) / n:>5.0%} · 글자 비중 {ch / sum(r['chars'] for r in rows):>5.0%}")
low = [r for r in rows if r["imp"] <= 2]
mid = [r for r in rows if r["imp"] == 3]
high = [r for r in rows if r["imp"] >= 4]
print(f"  묶음: 2 이하 {len(low) / n:.0%} · 3 {len(mid) / n:.0%} · 4 이상 {len(high) / n:.0%} (전체 {n}장)")
print("  하루 4 이상 카드 수:", rng(sum(1 for r in v.get("labels", []) if r["imp"] >= 4) for v in wk.values()))
print("  하루 2 이하 카드 수:", rng(sum(1 for r in v.get("labels", []) if r["imp"] <= 2) for v in wk.values()))

print("\n[3] 핵심 3 과 중요한 카드의 위치(평일, 메일 순서 재구성)")
top = [r for r in rows if r["top"]]
print("  핵심 3 의 중요도:", dict(sorted(Counter(r["imp"] for r in top).items())))
hi_out = [r for r in high if not r["top"]]
print(f"  4 이상 {len(high)}장 중 핵심 3 에 든 것 {len(high) - len(hi_out)}장 · 밖 {len(hi_out)}장")
rel, last_rel, back = [], [], 0
for v in wk.values():
    lb = v.get("labels", [])
    if not lb:
        continue
    m = len(lb)
    out_hi = [r for r in lb if r["imp"] >= 4 and not r["top"]]
    for r in out_hi:
        rel.append(r["pos"] / m)
        back += r["pos"] > m / 2
    if out_hi:
        last_rel.append(max(r["pos"] for r in out_hi) / m)
if rel:
    print(f"  핵심 3 밖 4 이상 카드의 위치(메일 길이 대비): 중앙 {st.median(rel):.0%} · 뒤쪽 절반에 있는 것 {back}/{len(rel)}장")
    print(f"  그날 마지막 4 이상 카드의 위치: 중앙 {st.median(last_rel):.0%}")
before = []
for v in wk.values():
    lb = sorted(v.get("labels", []), key=lambda r: r["pos"])
    out_hi = [r for r in lb if r["imp"] >= 4 and not r["top"]]
    for r in out_hi:
        before.append(sum(1 for x in lb if x["pos"] < r["pos"] and x["imp"] <= 3 and not x["top"]))
if before:
    print("  핵심 3 밖 4 이상 카드 앞에 놓인 3 이하 카드 수:", rng(before))

print("\n[4] 칸별(평일 합계)")
for area, cnt in Counter(r["area"] for r in rows).most_common():
    ar = [r for r in rows if r["area"] == area]
    print(f"  {area:<28} {cnt:>3}장 · 2 이하 {sum(1 for r in ar if r['imp'] <= 2):>2} · 4 이상 {sum(1 for r in ar if r['imp'] >= 4):>2}")

print("\n[5] 날짜별")
for d, v in days.items():
    lb = v.get("labels", [])
    h = v.get("imp_hist", {})
    tops = sorted((r for r in lb if r["top"]), key=lambda r: r["pos"])
    print(f"  {d} {v['weekday']} 카드 {v['cards']:>2} · 글자 {v['chars_total']:>6} · 약 {round(v['chars_total'] / cpm):>2}분 · "
          f"중요도 2이하/3/4이상 = {int(h.get('1', 0)) + int(h.get('2', 0))}/{h.get('3', 0)}/{int(h.get('4', 0)) + int(h.get('5', 0))} · "
          f"핵심 3 중요도 {[r['imp'] for r in tops]}")
