"""후보 매체 1차 실측(읽기 전용) — 피드가 살아 있나 · robots 허용 · 최근 발행 빈도 · 본문 추출 길이.

저장소의 수집 코드(robots.allowed · _http_get · _extract_body)를 그대로 써서 운영과 같은 결과를 본다.
사용: uv run python probe_feeds.py <out.json>
"""
from __future__ import annotations

import calendar
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import feedparser

from briefing.core.retrieval import robots
from briefing.core.retrieval import sources as s
from briefing.core.retrieval.relevance import is_ai_relevant

CANDS = [
    # 요청한 회사
    ("naver-d2", ["https://d2.naver.com/d2.atom"]),
    ("naver-place(medium)", ["https://medium.com/feed/naver-place-dev"]),
    ("naver-cloud(medium)", ["https://medium.com/feed/naver-cloud-platform"]),
    ("kakao-tech", ["https://tech.kakao.com/feed/", "https://tech.kakao.com/rss", "https://tech.kakao.com/blog/feed"]),
    ("kakaopay", ["https://tech.kakaopay.com/rss", "https://tech.kakaopay.com/rss.xml"]),
    ("kakaoenterprise", ["https://tech.kakaoenterprise.com/feed", "https://tech.kakaoenterprise.com/rss"]),
    ("kakaobank", ["https://tech.kakaobank.com/index.xml", "https://tech.kakaobank.com/feed.xml", "https://tech.kakaobank.com/rss.xml"]),
    ("kakaostyle", ["https://devblog.kakaostyle.com/ko/index.xml"]),
    ("woowahan", ["https://techblog.woowahan.com/feed/"]),
    ("daangn", ["https://medium.com/feed/daangn"]),
    ("musinsa", ["https://medium.com/feed/musinsa-tech", "https://techblog.musinsa.com/feed"]),
    ("29cm", ["https://medium.com/feed/29cm"]),
    ("samsung-sds", ["https://www.samsungsds.com/kr/insights/rss.xml", "https://www.samsungsds.com/kr/rss/insights.xml"]),
    ("samsung-techblog", ["https://techblog.samsung.com/rss.xml", "https://techblog.samsung.com/feed", "https://techblog.samsung.com/rss"]),
    ("lgcns", ["https://www.lgcns.com/blog/feed/", "https://www.lgcns.com/feed/"]),
    # 추가 후보
    ("toss", ["https://toss.tech/rss.xml"]),
    ("lycorp(LINE)", ["https://techblog.lycorp.co.jp/ko/feed/index.xml"]),
    ("nhncloud", ["https://meetup.nhncloud.com/rss", "https://meetup.toast.com/rss"]),
    ("coupang", ["https://medium.com/feed/coupang-engineering"]),
    ("skt-devocean", ["https://devocean.sk.com/blog/rss.do"]),
    ("hyperconnect", ["https://hyperconnect.github.io/feed.xml"]),
    ("kurly", ["https://helloworld.kurly.com/feed.xml"]),
    ("socar", ["https://tech.socarcorp.kr/feed", "https://tech.socarcorp.kr/feed.xml"]),
    ("banksalad", ["https://blog.banksalad.com/rss.xml"]),
    ("devsisters", ["https://tech.devsisters.com/rss.xml"]),
    ("oliveyoung", ["https://oliveyoung.tech/rss.xml"]),
    ("gangnamunni", ["https://blog.gangnamunni.com/feed.xml"]),
    ("hwahae", ["https://blog.hwahae.co.kr/category/all/tech/feed"]),
    ("buzzvil", ["https://tech.buzzvil.com/index.xml"]),
    ("yogiyo", ["https://techblog.yogiyo.co.kr/feed"]),
    ("ridi", ["https://ridicorp.com/story-category/tech-blog/feed/"]),
    ("upstage", ["https://www.upstage.ai/blog/rss.xml", "https://www.upstage.ai/rss.xml", "https://www.upstage.ai/feed.xml"]),
    ("squeezebits", ["https://blog.squeezebits.com/rss.xml", "https://blog.squeezebits.com/rss"]),
    ("backend.ai", ["https://www.backend.ai/ko/blog/rss.xml", "https://www.backend.ai/rss.xml"]),
    ("tving", ["https://medium.com/feed/tving-team"]),
    ("wrtn", ["https://medium.com/feed/wrtn"]),
    ("myrealtrip", ["https://medium.com/feed/myrealtrip-product"]),
    ("inflab", ["https://tech.inflab.com/rss.xml"]),
    ("daou", ["https://tech.daou.com/rss.xml", "https://tech.daou.co.kr/feed"]),
    ("gccompany(여기어때)", ["https://techblog.gccompany.co.kr/feed"]),
]


def probe(item):
    name, urls = item
    rec = {"name": name, "tried": []}
    for u in urls:
        if not robots.allowed(u, robots.FEED_TOKEN):
            rec["tried"].append([u, "ROBOTS_BLOCK"])
            continue
        try:
            f = s._with_deadline(lambda: feedparser.parse(u), 25, u)
        except Exception as e:  # noqa: BLE001
            rec["tried"].append([u, f"ERR {type(e).__name__}"])
            continue
        if f is None:
            rec["tried"].append([u, "TIMEOUT"])
            continue
        st = f.get("status")
        rec["tried"].append([u, f"{st} n={len(f.entries)}"])
        if not f.entries:
            continue
        now = time.time()
        ents = []
        for e in f.entries:
            p = e.get("published_parsed") or e.get("updated_parsed")
            ts = calendar.timegm(p) if p else 0
            raw = e.get("summary") or ""
            if e.get("content"):
                raw = max([raw] + [c.get("value", "") for c in e["content"]], key=len)
            feed_len = len(s._clean_text(raw))
            ents.append({"ts": ts, "date": datetime.fromtimestamp(ts, tz=timezone.utc).isoformat() if ts else "",
                         "age_d": round((now - ts) / 86400, 1) if ts else None,
                         "title": (e.get("title") or "").strip(), "link": e.get("link") or "", "feed_len": feed_len,
                         "ai_kw": is_ai_relevant(e.get("title") or "", s._clean_text(raw)[:1500])})
        ents.sort(key=lambda x: -x["ts"])
        rec.update(url=u, n=len(ents), entries=ents)
        # 최신 3건 본문 추출
        bodies = []
        for e in ents[:3]:
            if not e["link"]:
                continue
            ok = robots.allowed(e["link"])
            page = s._http_get(e["link"]) if ok else ""
            ln, d = 0, ""
            if page:
                _t, body, d, _c = s._extract_body(page)
                ln = len(body)
            bodies.append({"robots": ok, "page": bool(page), "len": ln, "page_date": d})
            time.sleep(0.5)
        rec["bodies"] = bodies
        break
    return rec


if __name__ == "__main__":
    # medium.com 은 한 줄로(예의), 나머지는 병렬 — 호스트가 서로 달라 호스트당 동시 1
    med = [c for c in CANDS if "medium.com" in c[1][0]]
    rest = [c for c in CANDS if c not in med]
    with ThreadPoolExecutor(8) as ex:
        fut = ex.submit(lambda: [probe(c) for c in med])
        out = list(ex.map(probe, rest)) + fut.result()
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    for r in out:
        if "entries" not in r:
            print(f"✗ {r['name']:22} {r['tried']}")
            continue
        E = [e for e in r["entries"] if e["age_d"] is not None]
        c30 = [e for e in E if e["age_d"] <= 30]
        c90 = [e for e in E if e["age_d"] <= 90]
        ai90 = [e for e in c90 if e["ai_kw"]]
        print(f"✓ {r['name']:22} n={r['n']:3} last={E[0]['date'][:10] if E else '?'} 30d={len(c30):2} 90d={len(c90):2} "
              f"ai_kw90={len(ai90):2} oldest={E[-1]['date'][:10] if E else '?'} feed_len={[e['feed_len'] for e in r['entries'][:3]]} "
              f"page={[(b['len'] if b['robots'] else 'ROBOTS') for b in r['bodies']]} {r['url']}")
