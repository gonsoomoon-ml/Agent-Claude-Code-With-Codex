"""B-001 검증 — 메일 HTML 한 장의 뼈대를 글자로 뽑는다: 칸 · 구역 머리 · 카드 제목과 크기(계산만).

큰 카드 = 제목 19px, 작은 카드 = 제목 16px (render `_card_html` · `_card_small_html`).
usage: python b001_outline.py preview-2026-12-03-focus.html
"""
from __future__ import annotations

import html
import re
import sys

mail = open(sys.argv[1], encoding="utf-8").read()
_TAG = re.compile(r"<[^>]+>")
pat = re.compile(
    r'<p style="font-weight:700;font-size:20px[^"]*">(?P<band>.*?)</p>'
    r'|letter-spacing:0\.06em[^>]*>(?P<zone>[^<]*)</p>'   # 구역 머리(style 안에 글꼴 이름의 따옴표가 있어 속성 전체로 잡지 않는다)
    r'|<h2 style="font-size:(?P<px>\d+)px[^"]*">(?P<title>.*?)</h2>', re.S)
big = small = 0
for m in pat.finditer(mail):
    if m.group("band"):
        print("\n" + " ".join(html.unescape(_TAG.sub(" ", m.group("band"))).split()))
    elif m.group("zone"):
        print(f"\n──── {html.unescape(m.group('zone'))} ────")
    else:
        is_big = m.group("px") == "19"
        big += is_big
        small += not is_big
        print(f"   [{'큰 ' if is_big else '작은'}] " + " ".join(html.unescape(_TAG.sub(" ", m.group("title"))).split())[:86])
print(f"\n합계: 큰 카드 {big}장 · 작은 카드 {small}장")
