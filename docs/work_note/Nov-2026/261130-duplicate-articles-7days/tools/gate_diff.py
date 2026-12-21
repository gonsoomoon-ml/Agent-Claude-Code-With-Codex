#!/usr/bin/env python3
"""두 재생 JSON(옛 · 새)의 판정 쌍을 대조 — 읽기 전용(파일만 읽음).

    python gate_diff.py <옛.json> <새.json>

쌍 = (run_date, A source_id, B source_id). 사라진 쌍 · 새 쌍 · 경로 표기가 바뀐 쌍 · 판정이 바뀐 쌍을 날짜별로 센다.
"""
import json
import sys
from collections import Counter

old = {(r["run_date"], r["a_sid"], r["b_sid"]): r for r in json.load(open(sys.argv[1]))}
new = {(r["run_date"], r["a_sid"], r["b_sid"]): r for r in json.load(open(sys.argv[2]))}
gone, added, both = old.keys() - new.keys(), new.keys() - old.keys(), old.keys() & new.keys()
print(f"옛 {len(old)} · 새 {len(new)} · 둘 다 {len(both)} · 사라짐 {len(gone)} · 새로 생김 {len(added)}")
print("사라진 쌍 날짜별:", dict(sorted(Counter(k[0] for k in gone).items())))
print("새 쌍 날짜별 · 경로:", dict(sorted(Counter((k[0], new[k]["how"]) for k in added).items())))
print("둘 다 있는 쌍의 경로(옛→새):", dict(Counter((old[k]["how"], new[k]["how"]) for k in both)))
print("둘 다 있는 쌍의 판정(옛→새):", dict(Counter((old[k]["same"], new[k]["same"]) for k in both)))
print("\n사라진 쌍의 B(날짜 · 매체 · 제목 · 쌍 수 · 옛 판정 같음 수):")
for (d, b), n in sorted(Counter((k[0], old[k]["b_title"][:60]) for k in gone).items()):
    same = sum(1 for k in gone if k[0] == d and old[k]["b_title"][:60] == b and old[k]["same"] is True)
    still = sum(1 for k in new if k[0] == d and new[k]["b_title"][:60] == b)
    print(f"  {d} {b!r} 사라진 쌍 {n} · 그중 옛 '같음' {same} · 새 실행에 남은 쌍 {still}")
print("\n판정이 바뀐 쌍:")
for k in sorted(both):
    if old[k]["same"] != new[k]["same"]:
        print(f"  {k[0]} {old[k]['same']}→{new[k]['same']} B {new[k]['b_title'][:50]!r} ← A {new[k]['a_title'][:50]!r}")
