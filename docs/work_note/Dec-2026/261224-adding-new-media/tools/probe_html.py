"""삼성 SDS · LG CNS · CLOVA · LG AI연구원 — html 목록 경로로 최신 글 본문·날짜·고지문을 본다."""
import re, html, time
from concurrent.futures import ThreadPoolExecutor
from briefing.core.retrieval import sources as s, robots
L=[("sds-insights","https://www.samsungsds.com/kr/insights/index.html","/kr/insights"),
   ("sds-techreport","https://www.samsungsds.com/kr/techreport/index.html","/kr/techreport"),
   ("sds-research","https://www.samsungsds.com/kr/research-blog/index.html","/kr/research-blog"),
   ("lgcns-insight","https://www.lgcns.com/kr/moa/insight","/kr/moa/insight"),
   ("clova-tech","https://clova.ai/tech-blog","/tech-blog"),
   ("lgai-blog","https://www.lgresearch.ai/blog","/blog"),
   ("upstage-blog","https://www.upstage.ai/blog","/blog")]
RX=re.compile(r"무단 ?(?:전재|복제|배포)|2차 ?(?:가공|저작)|저작권법|저작물|AI ?학습|크롤링|영리적|사전 ?동의 ?없이")
def vis(p): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",re.sub(r"(?s)<(script|style).*?</\1>"," ",p))))
def run(x):
    k,u,ap=x; o=[]; pg=s._http_get(u)
    ln=s._article_links(pg,u,ap) if pg else []
    ln=[l for l in ln if not l.endswith("index.html")]
    o.append(f"## {k} listing={len(pg)}B links={len(ln)}")
    for l in ln[:5]:
        p=s._http_get(l)
        if not p: o.append(f"   (빈 응답) {l}"); continue
        t,b,d,c=s._extract_body(p); v=vis(p)
        nt=[v[max(0,m.start()-40):m.end()+60] for m in RX.finditer(v) if "전자우편" not in v[max(0,m.start()-120):m.end()+120]]
        o.append(f"   {d} body={len(b):6} type={s._declared_page_type(p) or '-':8} {t[:50]} | {l[-70:]}")
        if nt: o.append(f"        고지: {nt[0]}")
    return "\n".join(o)
with ThreadPoolExecutor(5) as ex:   # samsungsds 3개는 같은 호스트라 한 줄로
    sds=ex.submit(lambda:[run(x) for x in L[:3]]); rest=[ex.submit(run,x) for x in L[3:]]
    print("\n".join(sds.result()+[r.result() for r in rest]))
