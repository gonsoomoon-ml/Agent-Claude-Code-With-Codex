"""새 6곳을 운영 수집 경로(curate: 페치 → AI 필터(키워드) → 상한)로 실수집 — 창만 14일로 넓혀 본다(발행 없음)."""
import dataclasses, sys, time
from concurrent.futures import ThreadPoolExecutor
from briefing.core.retrieval import sources as s
from briefing.core.retrieval.curation import _default_fetch
from briefing.core.retrieval.relevance import is_ai_relevant
days=int(sys.argv[1]); SRC=[x for x in s.CATALOG if x.category=="Korea Tech Blogs"]
def one(x):
    t=time.time(); a=_default_fetch(dataclasses.replace(x,window_hours=24*days),24); return x,a,time.time()-t
with ThreadPoolExecutor(6) as ex:
    for x,a,dt in ex.map(one,SRC):
        ai=[y for y in a if is_ai_relevant(y.title,y.raw_text)]
        print(f"## {x.key} {dt:.1f}s 수집 {len(a)} · 키워드 AI {len(ai)}")
        for y in a: print(f"   {y.published_at[:16]} {len(y.raw_text):6} {'AI' if y in ai else '--'} {y.title[:46]} | {y.raw_text[:50]!r}")
