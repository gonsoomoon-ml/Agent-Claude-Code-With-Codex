"""B-001 측정 — 최근 정기 발송의 카드 분량 · 중요도 분포 · 중요한 카드의 위치.

읽기 전용(DDB ledger · card-cache · source-store) + Bedrock 라벨 호출(운영 경로 `make_bedrock_labels`, 하루 1회).
usage: BACKEND=dynamo uv run python b001_measure.py --since 2026-11-17 --until 2026-11-30 [--dry] --out DIR
수신자 = 환경변수 B001_USER_ID, 없으면 WEEKLY_ADMIN_USER_ID(.env) — 식별자를 코드에 적지 않는다.

메일 순서 재구성(근사): 핵심 3(`assign_top`) → 분야 6칸(`AREAS` 순) → 칸 안은 카탈로그 순.
★ 라벨은 재생이라 운영 run 의 라벨과 다를 수 있다(run 간 변동) — 분포만 근거로 쓰고 카드 한 장의 점수로 결론 내지 않는다.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics as st
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from briefing.core import top_picks as tp
from briefing.core.areas import AREAS
from briefing.core.authoring.author import PROMPT_VERSION
from briefing.core.config import load_settings
from briefing.core.retrieval.sources import CATALOG
from briefing.core.stores.backends import make_stores
from briefing.core.stores.cache import fact_card_key

KNOWN_PROMPT_VERSIONS = ("represent-v3.3", "represent-v3.4", "represent-v3.4.1", "represent-v3.4.2")
KNOWN_MODELS = ("global.anthropic.claude-sonnet-5-5", "global.anthropic.claude-sonnet-5")
CHARS_PER_MIN = 500   # 가정(측정값 아님): 한국어 묵독 분당 약 500자 — 분 환산은 참고용


def load_day(ledger, cache, store, user: str, run_date: str, author_model: str):
    """그날 수신자가 받은 카드(PUBLISH + ⚠) — 독자가 본 해석(lens)까지. 해석 폴백 카드는 사실층 키로 재탐색."""
    rows = [r for r in ledger.query(user, run_date) if r["run_date"] == run_date]
    metas = store.get_meta([r["source_id"] for r in rows])
    cat_of = {s.name: s.category for s in CATALOG}
    order_of = {s.name: i for i, s in enumerate(CATALOG)}
    items, missing = [], []
    for r in rows:
        g = cache.get(r["card_key"])
        if g is None:
            for m in dict.fromkeys((author_model, *KNOWN_MODELS)):
                for v in dict.fromkeys((PROMPT_VERSION, *KNOWN_PROMPT_VERSIONS)):
                    g = cache.get(fact_card_key(r["source_id"], m, v))
                    if g is not None:
                        break
                if g is not None:
                    break
        if g is None:
            missing.append(r["headline"][:60])
            continue
        meta = metas.get(r["source_id"])
        media = getattr(meta, "media", "") if meta else ""
        title = getattr(meta, "title", "") or r["headline"]
        items.append({"g": g, "decision": r["decision"], "media": media, "cat": cat_of.get(media, ""),
                      "ord": order_of.get(media, 999), "title": title})
    items.sort(key=lambda i: (i["ord"], i["title"]))   # 파이프라인(카탈로그 순)에 가깝게
    return items, missing


def card_chars(item) -> dict:
    c = item["g"].card
    return {"title": len(item["title"]), "summary": len(c.summary), "why": len(c.why_it_matters or "")}


def mail_order(items, labels) -> tuple[list[int], list[int]]:
    """(핵심 3 의 n 목록, 메일 전체 순서의 n 목록). 핵심 3 은 밴드에서 빠진다고 본다."""
    secs = [i["cat"] for i in items]
    pub = [lb for lb in labels if items[lb["n"]]["decision"] == "PUBLISH"]
    top = tp.assign_top(pub, secs, tp.TOP_K)
    top = list(top) if len(top) >= tp.TOP_K else []
    area_of = {lb["n"]: lb.get("area", "") for lb in labels}
    rest = [n for n in range(len(items)) if n not in top]
    rank = {a: k for k, a in enumerate(AREAS)}
    rest.sort(key=lambda n: (rank.get(area_of.get(n, ""), len(AREAS)), n))
    return top, top + rest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", required=True)
    ap.add_argument("--until", required=True)
    ap.add_argument("--dry", action="store_true", help="데이터 로드만(Bedrock 호출 없음)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    settings = load_settings()
    user = os.environ.get("B001_USER_ID") or os.environ.get("WEEKLY_ADMIN_USER_ID", "")
    assert user, "B001_USER_ID 또는 WEEKLY_ADMIN_USER_ID 가 필요하다"
    store, cache, ledger = make_stores(settings)
    d0, d1 = date.fromisoformat(a.since), date.fromisoformat(a.until)
    days = [(d0 + timedelta(days=k)).isoformat() for k in range((d1 - d0).days + 1)]

    label_fn = None
    if not a.dry:
        from briefing.core.retrieval.relevance_bedrock import _label_model, make_bedrock_labels
        label_fn = make_bedrock_labels(settings)
        print("label model =", _label_model(settings))

    report = {"since": a.since, "until": a.until, "chars_per_min_assumed": CHARS_PER_MIN, "days": {}}
    for rd in days:
        items, missing = load_day(ledger, cache, store, user, rd, settings.author_model_id)
        wd = date.fromisoformat(rd).strftime("%a")
        chars = [card_chars(i) for i in items]
        total = sum(sum(c.values()) for c in chars)
        day = {"weekday": wd, "cards": len(items), "missing": len(missing),
               "quarantined": sum(1 for i in items if i["decision"] != "PUBLISH"),
               "chars_total": total, "chars_title": sum(c["title"] for c in chars),
               "chars_summary": sum(c["summary"] for c in chars), "chars_why": sum(c["why"] for c in chars)}
        line = f"{rd} {wd} cards={len(items):>2} missing={len(missing)} chars={total:>6}"
        if label_fn is not None and sum(1 for i in items if i["decision"] == "PUBLISH") >= tp.TOP_MIN_CARDS:
            try:
                labels = sorted(label_fn([i["g"] for i in items], [i["cat"] for i in items]), key=lambda lb: lb["n"])
                top, order = mail_order(items, labels)
                pos = {n: p for p, n in enumerate(order, 1)}
                rows = []
                for lb in labels:
                    n = lb["n"]
                    rows.append({"n": n, "pos": pos[n], "top": n in top, "imp": tp._importance(lb), "tier": tp.tier(lb),
                                 "area": lb.get("area", ""), "type": lb.get("type", ""), "media": items[n]["media"],
                                 "chars": sum(chars[n].values()), "title": items[n]["title"][:70]})
                day["labels"] = rows
                hist = Counter(r["imp"] for r in rows)
                day["imp_hist"] = {str(k): hist.get(k, 0) for k in range(1, 6)}
                line += " imp " + " ".join(f"{k}:{hist.get(k, 0)}" for k in range(1, 6))
            except Exception as err:  # noqa: BLE001 — 하루 실패가 전체를 막지 않게
                day["label_error"] = f"{type(err).__name__}: {err}"
                line += f" 라벨 실패 {type(err).__name__}"
        report["days"][rd] = day
        print(line, flush=True)

    (out / "b001-measure.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    wk = [d for d in report["days"].values() if d["weekday"] not in ("Sat", "Sun") and d["cards"]]
    if wk:
        print(f"평일 {len(wk)}회: 카드 중앙 {st.median(d['cards'] for d in wk)} · 글자 중앙 {st.median(d['chars_total'] for d in wk)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
