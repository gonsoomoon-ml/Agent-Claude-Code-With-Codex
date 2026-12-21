#!/usr/bin/env python3
"""문제 1(원문 사이트를 링크하지 않은 재보도) 고칠 방법 재기 — 읽기 전용(기사 다시 받기 + 판정 호출).

    uv run python <이 파일> build <후보.json>             # 1단계: 후보 쌍 만들기(판정 없음)
    uv run python <이 파일> judge <후보.json> <결과.json>   # 2단계: 후보 쌍을 운영 판정자에 2회씩 묻기
    uv run python <이 파일> report <결과.json>             # 3단계: 집계(회사별 · 날짜 차 · 같은 발표 목록)

대상 = 관리자 발송 카드, run_date 2026-10-28 ~ 11-29(재보도 제외 출시 뒤 33회). B = News & Media · Community 매체 글만
(운영의 같은 사이트 판정과 같은 범위). A = 최근 7일 안(같은 날 포함)에 보낸 다른 매체 글.
운영이 2026-11-30 까지 비교하던 쌍(B 가 A 주소를 정확히 링크 · B 가 A 와 같은 호스트를 링크)은 뺀다. 남은 쌍에 두 방법을 대 본다:
  F(회사 도메인 묶음): B 가 링크한 호스트와 A 의 호스트가 같은 회사 도메인(claude.ai ↔ claude.com 등)이지만 호스트는 다름.
  S(같은 주소 함께 링크): B 와 A 가 본문에서 같은 주소(경로가 있는 주소만)를 함께 링크.
FAMILIES 는 재 볼 후보 전체다 — 운영에 넣은 것은 `rereport_dedup.COMPANY_DOMAINS`(Anthropic · Google, youtube.com 제외)이고,
report 는 그 목록으로 걸리는 쌍("채택 범위")과, 그중 원문 당일 · 전날 쌍("운영 범위" — `COMPANY_SITE_WINDOW_DAYS`)을 따로 센다.
★ 기사 페이지는 지금 다시 받는다 — 발송 뒤 고쳐진 글은 당시와 링크가 다를 수 있다. 판정자는 temperature 를 고정할 수 없다.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

from briefing.core.article_identity import COMPANY_SITE_WINDOW_DAYS, cite_host, cite_key
from briefing.core.rereport_dedup import SAME_SITE_B_CATEGORIES, site_of

MODE = sys.argv[1]
ADMIN_PREFIX = "445814b8"
SINCE, UNTIL, WINDOW = "2026-10-28", "2026-11-29", 7
FAMILIES = {   # 회사 → 그 회사 도메인(끝이 일치하면 같은 회사). `google` 은 최상위 도메인 .google 을 뜻한다
    "anthropic": ("anthropic.com", "claude.com", "claude.ai", "claude.dev"),
    "google": ("google.com", "google", "googleblog.com", "withgoogle.com", "google.dev", "youtube.com"),
    "aws": ("amazon.com", "amazon.science", "aboutamazon.com", "amazonaws.com"),
    "meta": ("meta.com", "meta.ai", "fb.com", "facebook.com"),
    "huggingface": ("huggingface.co", "hf.co"),
}


def family(host: str) -> str:
    for name, doms in FAMILIES.items():
        if any(host == d or host.endswith("." + d) for d in doms):
            return name
    return ""


def adopted(c: dict) -> bool:
    """운영 목록(COMPANY_DOMAINS)으로 걸리는 쌍인가 — A 호스트가 회사 도메인이고 B 가 그 회사의 도메인을 링크."""
    site = site_of(cite_host(cite_key(c["a_url"])))
    return site.startswith("org:") and any(site_of(h) == site for h in c["via"])


def gap(c: dict) -> int:
    return (date.fromisoformat(c["run_date"]) - date.fromisoformat(c["a_run"])).days


if MODE == "report":
    data = json.load(open(sys.argv[2]))
    out, runs = data["cands"], len(data["per_day"])
    both = lambda cs: [c for c in cs if c["same"] == [True, True]]   # noqa: E731
    f = [c for c in out if "F" in c["hooks"]]
    ad = [c for c in f if adopted(c)]
    print(f"run {runs}회 · 운영이 이미 비교하던 쌍: 정확히 링크 {data['stats']['exact']} · 같은 호스트 {data['stats']['same_host']}")
    print(f"\nF(회사 도메인 묶음) 후보 {len(f)} · 회사별 {dict(Counter(c['family'] for c in f))} · 2회 모두 같은 발표 {len(both(f))}")
    print(f"  채택 범위(Anthropic · Google, youtube.com 제외) {len(ad)} · B 매체 {dict(Counter(c['b_media'] for c in ad))}")
    print(f"    2회 모두 같은 발표 {len(both(ad))} · 갈림 {sum(1 for c in ad if sorted(map(str, c['same'])) == ['False', 'True'])}"
          f" · 판정 실패 포함 {sum(1 for c in ad if None in c['same'])}"
          f" · 2회 모두 다름 {sum(1 for c in ad if c['same'] == [False, False])}")
    print(f"  채택 밖 {len(f) - len(ad)}(youtube.com 으로만 걸림 · 다른 회사) · 그중 같은 발표 {len(both([c for c in f if not adopted(c)]))}")
    print("  날짜 차(B run − A run)별 — 채택 범위:")
    for g in (0, 1, 2, 3, 7):
        sub = [c for c in ad if gap(c) <= g]
        per = Counter(c["run_date"] for c in sub)
        print(f"    ≤{g}일: 후보 {len(sub)} (run 당 {len(sub) / runs:.1f} · 하루 최대 {max(per.values(), default=0)})"
              f" · 같은 발표 {len(both(sub))}")
    op = [c for c in ad if gap(c) <= COMPANY_SITE_WINDOW_DAYS]   # 운영 범위 = 채택 범위 중 원문 당일 · 전날
    print(f"  운영 범위(채택 범위 + 날짜 차 ≤{COMPANY_SITE_WINDOW_DAYS}일) {len(op)} · B 매체 {dict(Counter(c['b_media'] for c in op))}"
          f" · 회사별 {dict(Counter(c['family'] for c in op))}")
    print(f"    2회 모두 같은 발표 {len(both(op))} · 갈림 {sum(1 for c in op if sorted(map(str, c['same'])) == ['False', 'True'])}"
          f" · 판정 실패 포함 {sum(1 for c in op if None in c['same'])}"
          f" · 2회 모두 다름 {sum(1 for c in op if c['same'] == [False, False])}")
    s = [c for c in out if "S" in c["hooks"]]
    print(f"\nS(같은 주소 함께 링크) 후보 {len(s)} · 2회 모두 같은 발표 {len(both(s))}"
          f" · A 매체 {dict(Counter(c['a_media'] for c in both(s)))} · B 매체 {dict(Counter(c['b_media'] for c in both(s)))}")
    print(f"  같은 발표의 날짜 차: {sorted(gap(c) for c in both(s))}")
    for c in sorted((c for c in out if True in c["same"] or None in c["same"]), key=lambda c: (c["run_date"], c["b_title"])):
        tag = "같음" if c["same"] == [True, True] else ("실패" if None in c["same"] else "갈림")
        hooks = "+".join(c["hooks"]) + ("(채택)" if "F" in c["hooks"] and adopted(c) else "")
        print(f"\n{c['run_date'][5:]} {tag} [{hooks}] B [{c['b_media'][:16]}] {c['b_title'][:66]}\n"
              f"        A [{c['a_media'][:20]}] ({c['a_run'][5:]} · {gap(c)}일 전) {c['a_title'][:62]}\n"
              f"        F 경유 호스트: {c['via'][:4]} · S 함께 링크: {c['shared'][:2]}\n        이유: {c['reason'][:160]}")
    sys.exit(0)

# ── build · judge 는 운영 저장소(읽기 전용)와 판정자를 쓴다 ──
import boto3   # noqa: E402

from briefing.core.config import load_settings   # noqa: E402
from briefing.core.retrieval.relevance_bedrock import make_bedrock_rereport   # noqa: E402
from briefing.core.retrieval.sources import CATALOG, _cited_keys, _http_get   # noqa: E402
from briefing.core.stores.dynamo import ledger_from_settings, source_store_from_settings   # noqa: E402

CAT = {s.name: s.category for s in CATALOG}
s = load_settings()
store = source_store_from_settings(s)
src_cache: dict[str, object] = {}


def src(sid):
    if sid not in src_cache:
        try:
            src_cache[sid] = store.get_source(sid)
        except KeyError:
            src_cache[sid] = None
    return src_cache[sid]


def admin_id() -> str:
    t = boto3.resource("dynamodb", region_name=s.region).Table("briefing-users")
    resp = t.scan(ProjectionExpression="user_id")
    ids = [i["user_id"] for i in resp["Items"]]
    while "LastEvaluatedKey" in resp:
        resp = t.scan(ProjectionExpression="user_id", ExclusiveStartKey=resp["LastEvaluatedKey"])
        ids += [i["user_id"] for i in resp["Items"]]
    (hit,) = [i for i in ids if i.startswith(ADMIN_PREFIX)]
    return hit


if MODE == "build":
    ledger = ledger_from_settings(s)
    rows = [r for r in ledger.query(admin_id()) if r.get("decision") in ("PUBLISH", "QUARANTINE")]
    first_run: dict[str, str] = {}
    for r in sorted(rows, key=lambda r: r["run_date"]):
        first_run.setdefault(r["source_id"], r["run_date"])
    lo0 = (date.fromisoformat(SINCE) - timedelta(days=WINDOW)).isoformat()
    pool = sorted(sid for sid, fr in first_run.items() if lo0 <= fr <= UNTIL and src(sid))

    def cited_of(sid):
        fs = src(sid)
        html = _http_get(fs.url)
        return tuple(_cited_keys(html, fs.url)) if html else ()

    with ThreadPoolExecutor(8) as ex:
        cited = dict(zip(pool, ex.map(cited_of, pool)))
    print(f"기사 {len(pool)}편 다시 받음 · 인용 키 있는 글 {sum(1 for v in cited.values() if v)}편", flush=True)
    key_of = {sid: cite_key(src(sid).url) for sid in pool}

    cands: dict[tuple[str, str], dict] = {}
    stats = dict(exact=0, same_host=0)
    per_day: dict[str, dict] = {}
    d, end = date.fromisoformat(SINCE), date.fromisoformat(UNTIL)
    while d <= end:
        rd, lo = d.isoformat(), (d - timedelta(days=WINDOW)).isoformat()
        d += timedelta(days=1)
        today = [sid for sid in pool if first_run[sid] == rd]
        recent = [sid for sid in pool if lo <= first_run[sid] <= rd]
        day = dict(F=0, S=0, B=0)
        for b in today:
            fb = src(b)
            if CAT.get(fb.media) not in SAME_SITE_B_CATEGORIES:
                continue
            day["B"] += 1
            bk = cited.get(b, ())
            b_hosts = {cite_host(k) for k in bk}
            b_spec = {k for k in bk if "/" in k}
            for a in recent:
                fa = src(a)
                if a == b or fa.media == fb.media:
                    continue
                if first_run[a] == rd and CAT.get(fa.media) in SAME_SITE_B_CATEGORIES and a > b:
                    continue   # 같은 날 · 둘 다 2차 매체 → 한 방향만 센다
                ak = key_of[a]
                if not ak:
                    continue
                if ak in bk:                       # 운영 (a)(b): 정확히 링크
                    stats["exact"] += 1
                    continue
                ah = cite_host(ak)
                if ah in b_hosts:                  # 운영 (c): 같은 호스트의 다른 페이지
                    stats["same_host"] += 1
                    continue
                hooks = []
                fam = family(ah)
                via = sorted(h for h in b_hosts if fam and family(h) == fam)
                if via:
                    hooks.append("F")
                shared = sorted(b_spec & {k for k in cited.get(a, ()) if "/" in k})
                if shared:
                    hooks.append("S")
                if not hooks or (a, b) in cands:
                    continue
                for h in hooks:
                    day[h] += 1
                cands[(a, b)] = dict(run_date=rd, a_run=first_run[a], hooks=hooks, family=fam, via=via, shared=shared[:4],
                                     a_sid=a, b_sid=b, a_title=fa.title, b_title=fb.title, a_media=fa.media,
                                     b_media=fb.media, a_url=fa.url, b_url=fb.url)
        per_day[rd] = day
        print(f"{rd}: 2차 매체 글 {day['B']} · 새 후보 F {day['F']} · S {day['S']}", flush=True)
    out = list(cands.values())
    json.dump(dict(stats=stats, per_day=per_day, cands=out), open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    n = len(per_day)
    f = [c for c in out if "F" in c["hooks"]]
    sh = [c for c in out if "S" in c["hooks"]]
    print(f"\nrun {n}회 · 운영이 이미 비교하던 쌍: 정확히 링크 {stats['exact']} · 같은 호스트 {stats['same_host']}")
    print(f"새 후보: F {len(f)}쌍(run 당 {len(f) / n:.1f} · 하루 최대 {max(v['F'] for v in per_day.values())}) · "
          f"S {len(sh)}쌍(run 당 {len(sh) / n:.1f} · 하루 최대 {max(v['S'] for v in per_day.values())}) · "
          f"둘 다 {len([c for c in out if len(c['hooks']) == 2])} · 합 {len(out)}")
    print("F 의 회사별:", dict(Counter(c["family"] for c in f)))
    print("S 가 함께 링크한 주소 상위:", Counter(k for c in sh for k in c["shared"]).most_common(12))

elif MODE == "judge":
    data = json.load(open(sys.argv[2]))
    judge = make_bedrock_rereport(s)

    def run(c):
        a, b = src(c["a_sid"]), src(c["b_sid"])
        vs = [judge(a.text, b.text) for _ in range(2)]
        return dict(c, same=[v.same for v in vs], reason=vs[0].reason)

    with ThreadPoolExecutor(6) as ex:
        out = list(ex.map(run, data["cands"]))
    json.dump(dict(data, cands=out), open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
    print(f"판정 끝 — 쌍 {len(out)} · 호출 {2 * len(out)}. 집계는 report 로.")
