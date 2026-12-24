"""2단계 — 운영 작성 함수(author.draft_card · general)로 카드 7건 초안 → 숫자 claim 은 결정론 코드로 검증. 초안은 저장(3단계 codex 용)."""
import json, pickle, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from briefing.core.authoring import author
from briefing.core.config import load_settings
from briefing.core.gate import _build_envelope, reroute_claim_types
from briefing.core.pipeline import _FACT_USER
from briefing.core.stores.source_store import SourceStore
from briefing.core.verification.certifier import _certify_arithmetic
A=json.load(open(sys.argv[1])); OUT=Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
st=load_settings(); store=SourceStore(str(OUT/"store")); print("author:",st.author_provider,st.author_model_id,st.author_effort)
W=["AI가 만든 결과를 그대로 믿고","에이전트, 개념부터 같이","Kanana-2-audio-encoder","멀티 에이전트로 신뢰와","에러 분석 AI 에이전트","LLM 게이트웨이","LINE AI Evangelist"]
pick=[next(a for a in A if w in a["title"]) for w in W]
def one(a):
    fs=store.freeze(url=a["url"],title=a["title"],raw_text=a["raw_text"],fetched_at=a["published_at"],media=a["key"]); t=time.time()
    try: c=reroute_claim_types(author.draft_card(fs,_FACT_USER,st))
    except Exception as e: return a,fs,None,f"{type(e).__name__}: {e}"[:300],time.time()-t
    return a,fs,c,"",time.time()-t
with ThreadPoolExecutor(7) as ex: res=list(ex.map(one,pick))
pickle.dump([(a["key"],fs,c) for a,fs,c,_,_ in res if c],open(OUT/"drafts.pkl","wb"))
for a,fs,c,err,dt in res:
    print(f"\n===== {a['key']} · 원문 {len(a['raw_text'])}자 · {dt:.0f}s · {a['title'][:60]}")
    if not c: print("실패:",err); continue
    print("제목:",c.headline); print("요약:",c.summary); print("의미:",c.why_it_matters)
    ar=[x for x in c.claims if x.claim_type=="arithmetic"]; v=[(x,_certify_arithmetic(x.id,_build_envelope(fs,x))) for x in ar]
    print(f"claim {len(c.claims)}개 · 숫자 {len(ar)}개 중 코드 통과 {sum(y.verdict=='VERIFIED' for _,y in v)}")
    for x,y in v:
        if y.verdict!="VERIFIED": print("   코드 미통과:",x.text,"|",y.evidence[:140])
