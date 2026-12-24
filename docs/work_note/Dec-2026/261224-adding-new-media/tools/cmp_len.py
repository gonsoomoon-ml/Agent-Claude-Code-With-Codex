"""페이지 추출 길이 vs 피드 본문 길이 — 페이지가 일부만 뽑히는 글을 찾는다(새 소스 + 기존 RSS 소스)."""
import feedparser
from concurrent.futures import ThreadPoolExecutor
from briefing.core.retrieval import sources as s
NEW={"naver-d2":"https://d2.naver.com/d2.atom","woowahan":"https://techblog.woowahan.com/feed/","toss":"https://toss.tech/rss.xml",
     "kakaopay":"https://tech.kakaopay.com/rss","lycorp":"https://techblog.lycorp.co.jp/ko/feed/index.xml"}
OLD={x.key:x.url for x in s.CATALOG if x.kind=="rss" and not x.headlines_only and x.url not in NEW.values()}
def one(kv,n):
    k,u=kv; f=feedparser.parse(u); r=[]
    for e in f.entries[:n]:
        c=[e.get("summary") or ""]+[x.get("value","") for x in e.get("content",[])]
        fl=max(len(s._clean_text(x)) for x in c); p=s._http_get(e.link); pl=len(s._extract_body(p)[1]) if p else 0
        r.append((pl,fl,e.title[:40]))
    return k,r
with ThreadPoolExecutor(14) as ex:
    fs=[ex.submit(one,kv,20 if kv[0]=="naver-d2" else 8) for kv in NEW.items()]+[ex.submit(one,kv,6) for kv in OLD.items()]
    for f in fs:
        k,r=f.result(); bad=[x for x in r if x[1]>1.3*x[0] and x[1]>=500]
        print(f"{k:18} n={len(r):2} page<feed/1.3: {len(bad)}  page/feed={[(p,q) for p,q,_ in r][:6]}")
        for x in bad: print("      ",x)
