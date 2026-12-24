"""1단계 — 새 6곳 최근 30일 글을 운영 함수로 모아 Haiku 관련성 판정(운영 배선: claude -p) + 선별. 결과·원문은 JSON 으로 남긴다."""
import dataclasses, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from briefing.core.config import load_settings
from briefing.core.retrieval import sources as s
from briefing.core.retrieval.curation import _default_fetch
from briefing.core.retrieval.relevance import is_ai_relevant
from briefing.core.retrieval.relevance_claude import make_claude_relevance, make_claude_select
st=load_settings(); rel=make_claude_relevance(st); sel=make_claude_select(st); t0=time.time()
print("judge:",st.judge_provider,st.relevance_model_id)
SRC=[x for x in s.CATALOG if x.category=="Korea Tech Blogs"]
with ThreadPoolExecutor(6) as ex: got=list(ex.map(lambda x:list(_default_fetch(dataclasses.replace(x,window_hours=24*30),24)),SRC))
arts=[(x,a) for x,l in zip(SRC,got) for a in l]; print(f"수집 {len(arts)}건 {time.time()-t0:.0f}s")
with ThreadPoolExecutor(10) as ex: v=list(ex.map(lambda p:rel(p[1].title,p[1].raw_text),arts))
print(f"판정 끝 {time.time()-t0:.0f}s"); out=[]
for x in SRC:
    r=[(a,ok) for (y,a),ok in zip(arts,v) if y.key==x.key]
    print(f"## {x.key}: {len(r)}건 중 AI {sum(ok for _,ok in r)}")
    for a,ok in r:
        kw=is_ai_relevant(a.title,a.raw_text); out.append({"key":x.key,"ai":ok,"kw":kw,**dataclasses.asdict(a)})
        print(f"   {'YES' if ok else 'no '} {'(키워드는 AI)' if kw and not ok else '(키워드는 아님)' if ok and not kw else ''} {a.published_at[5:10]} {a.title[:70]}")
json.dump(out,open(sys.argv[1],"w"),ensure_ascii=False)
def pick(x):
    p=[a for (y,a),ok in zip(arts,v) if y.key==x.key and ok]; return x.key,len(p),[a.title[:44] for a in sel(p,3)] if len(p)>3 else None
with ThreadPoolExecutor(6) as ex:
    for k,n,c in ex.map(pick,SRC):
        if c: print(f"선별 {k} {n}→3: {c}")
print(f"총 {time.time()-t0:.0f}s")
