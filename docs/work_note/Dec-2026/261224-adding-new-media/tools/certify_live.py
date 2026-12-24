"""3단계 — 저장한 초안 7건을 운영 게이트로 검증(codex 구독 경로, 카드별 병렬). 막힌 claim 은 운영과 같이 1회 다시 쓰고 재검증."""
import pickle, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from briefing.core.config import load_settings
from briefing.core.gate import produce_card
from briefing.core.pipeline import _FACT_USER
from briefing.core.stores.source_store import SourceStore
OUT=Path(sys.argv[1]); st=load_settings(); store=SourceStore(str(OUT/"store")); D=pickle.load(open(OUT/"drafts.pkl","rb"))
def one(d):
    k,fs,c=d; t=time.time(); return k,c,produce_card(fs,_FACT_USER,st,store,draft_fn=lambda *a,**kw:c),time.time()-t
with ThreadPoolExecutor(7) as ex:
    for k,c,g,dt in ex.map(one,D):
        n={x:sum(v.verdict==x for v in g.verdicts) for x in ("VERIFIED","DEMOTED","BLOCKED")}
        print(f"\n== {k} {g.decision} · 시도 {g.attempts} · {n} · {dt:.0f}s · {c.headline[:44]}")
        T={x.id:x for x in g.card.claims}
        for v in g.verdicts:
            if v.verdict!="VERIFIED": print(f"   {v.verdict} [{T[v.claim_id].claim_type}] {T[v.claim_id].text[:120]} | {v.evidence[:200]}")
