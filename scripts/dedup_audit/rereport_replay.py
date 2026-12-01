#!/usr/bin/env python3
"""재보도 dedup 재생 게이트 — 프로덕션 이력(읽기 전용) + 실제 판정자(Haiku)로 drop_rereports 를 다시 돌린다.

run_date 마다: 그 사용자가 실제로 받은 기사(PUBLISH·QUARANTINE)를 생존자로 두고, 기사 페이지를 다시 받아
본문 인용 키(_cited_keys)를 뽑고, 그 run 이전 발송 기록으로 published_keys(url_index=) 를 만든 뒤
drop_rereports(파이프라인과 같은 코드)를 돌려 판정한 쌍·제외 목록을 출력한다. 기대값과 다르면 종료코드 1.

    uv run python scripts/dedup_audit/rereport_replay.py --user-prefix 445814b8 \\
        --since 2026-10-21 --until 2026-10-27 --expect-dropped 9 \\
        --expect-kept-title gitai --expect-kept-title "AAIF에 Agent Skills"

★ 기대값은 페이지가 바뀌면 달라진다 — 기사 페이지를 매번 다시 받기 때문이다. 2026-10-28 에는 판정 13·제외 10 이었고,
  2026-11-14 부터는 판정 12·제외 9 다(10-25 The Decoder 기사가 수정돼 본문에 원문 링크가 없어졌다 — 코드와 무관).
  수가 어긋나면 날짜별 "판정 N" 줄에서 어느 날 쌍이 사라졌는지부터 본다.
★ 2026-11-14 부터 같은 사이트 다른 페이지 쌍(rereport_dedup (c))도 판정한다 — 위 수(12·9)는 `--exact-only`(정확히 링크한
  쌍만)일 때의 값이고, 기본 실행은 같은 주에서 판정 222(같은 사이트 210)·제외 10(같은 사이트 1 = 위에서 링크가 사라진
  10-25 The Decoder 기사가 다시 잡힌다)이다. 출력의 LINK = 원문 주소를 정확히 링크한 쌍, SITE = 같은 사이트의 다른 페이지로 걸린 쌍.
  SITE 쌍은 수가 많아(run당 ~22) 제외·실패만 나열한다 — 유지된 쌍까지 보려면 `--show-site-keeps`.
  `--json-out` 은 판정한 쌍 전부를 파일로 남긴다(측정 결과와 기계적으로 대조할 때).
★ 2026-12-01 부터 회사 도메인 묶음 쌍도 판정한다(rereport_dedup.COMPANY_DOMAINS) — 출력의 ORG = 호스트는 다르고 같은 회사의
  다른 도메인을 링크해 걸린 쌍(claude.ai 를 링크한 글 ↔ claude.com 원문, 원문은 당일·전날 기사만). SITE 처럼 제외·실패만
  나열하고, `--show-site-keeps` 는 SITE·ORG 의 유지된 쌍을 함께 보인다. 같은 주(10-21~10-27)의 기본 실행은 판정 212(같은 사이트
  173 · 회사 도메인 27)·**제외 9** 다 — 10-25 The Decoder 기사 페이지가 이제 본문 링크 없이 내려와 같은 사이트로도 잡히지
  않는다(위 "제외 10"은 2026-11-15 까지의 값). 회사 도메인 27쌍은 모두 "다름". `--exact-only` 는 SITE·ORG 를 함께 끈다.
판정자는 temperature 를 고정할 수 없다(Haiku 5.5 거부) — 1건 차이는 1회 재실행, 같은 쌍이 또 갈리면 프롬프트를 의심.
설계: docs/superpowers/specs/2026-10-28-cited-rereport-dedup-design.md §7
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import boto3

from briefing.core.article_identity import published_keys
from briefing.core.config import DEFAULT_DEDUP_LOOKBACK_DAYS, load_settings
from briefing.core.rereport_dedup import drop_rereports, hook_kind
from briefing.core.retrieval.relevance_bedrock import make_bedrock_rereport
from briefing.core.retrieval.sources import CATALOG, _cited_keys, _http_get
from briefing.core.stores.dynamo import ledger_from_settings, source_store_from_settings


_HOW = {"link": "LINK", "site": "SITE", "company": "ORG"}   # rereport_dedup.hook_kind → 출력 표기


def _user_id(settings, prefix: str) -> str:
    t = boto3.resource("dynamodb", region_name=settings.region).Table("briefing-users")
    resp = t.scan(ProjectionExpression="user_id")
    ids = [i["user_id"] for i in resp["Items"]]
    while "LastEvaluatedKey" in resp:
        resp = t.scan(ProjectionExpression="user_id", ExclusiveStartKey=resp["LastEvaluatedKey"])
        ids += [i["user_id"] for i in resp["Items"]]
    hits = [i for i in ids if i.startswith(prefix)]
    if len(hits) != 1:
        sys.exit(f"--user-prefix {prefix!r} 가 사용자 {len(hits)}명과 일치 — 정확히 1명이어야 한다")
    return hits[0]


def _days(since: str, until: str) -> list[str]:
    d, end = date.fromisoformat(since), date.fromisoformat(until)
    out = []
    while d <= end:
        out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _cited(fs) -> tuple[str, ...]:
    html = _http_get(fs.url)
    return _cited_keys(html, fs.url) if html else ()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--user-prefix", required=True)
    ap.add_argument("--since", required=True)
    ap.add_argument("--until", required=True)
    ap.add_argument("--expect-dropped", type=int)
    ap.add_argument("--expect-kept-title", action="append", default=[],
                    help="판정은 받았지만 남아야 하는 B 제목의 부분 문자열(여러 번 가능)")
    ap.add_argument("--exact-only", action="store_true",
                    help="정확히 링크한 쌍만 — 같은 사이트 다른 페이지 · 같은 회사 도메인 판정을 끈다")
    ap.add_argument("--show-site-keeps", action="store_true",
                    help="같은 사이트(SITE)·같은 회사 도메인(ORG)으로 걸렸지만 유지된 쌍도 나열한다")
    ap.add_argument("--json-out", help="판정한 쌍 전부(날짜·A·B·경로·판정)를 이 파일에 JSON 으로 남긴다")
    args = ap.parse_args()

    settings = load_settings()
    uid = _user_id(settings, args.user_prefix)
    ledger, store = ledger_from_settings(settings), source_store_from_settings(settings)
    judge = make_bedrock_rereport(settings)
    category = {s.name: s.category for s in CATALOG}
    rows = ledger.query(uid)
    print(f"user={uid[:8]}… model={settings.relevance_model_id} rows={len(rows)}")

    meta_memo: dict = {}
    judged: list[tuple[str, object, object, object, str]] = []   # (run_date, A, B, 판정, 경로 LINK|SITE|ORG)
    dropped: set[tuple[str, str]] = set()                         # (run_date, B source_id)
    for d in _days(args.since, args.until):
        sids = sorted({r["source_id"] for r in rows
                       if r.get("run_date") == d and r.get("decision") in ("PUBLISH", "QUARANTINE")})
        survivors = []
        for sid in sids:
            try:
                fs = store.get_source(sid)
            except KeyError:
                continue
            survivors.append((fs, category.get(fs.media, "")))
        if not survivors:
            continue
        with ThreadPoolExecutor(8) as ex:
            cited = {fs.source_id: c for (fs, _), c in zip(survivors, ex.map(lambda x: _cited(x[0]), survivors)) if c}
        sent_index: dict[str, str] = {}
        recent_hosts: dict[str, list[str]] = {}
        company_hosts: dict[str, list[str]] = {}
        published_keys(ledger, store, uid, d, DEFAULT_DEDUP_LOOKBACK_DAYS, meta_memo, url_index=sent_index,
                       recent_hosts=recent_hosts, company_hosts=company_hosts)
        memo: dict = {}   # run 단위 메모(프로덕션과 같음)
        drops = drop_rereports(survivors, cited=cited, sent_index=sent_index, get_source=store.get_source,
                               judge=judge, memo=memo, recent_hosts=None if args.exact_only else recent_hosts,
                               company_hosts=None if args.exact_only else company_hosts)
        by_sid = {fs.source_id: fs for fs, _ in survivors}
        n_site = n_org = 0
        for (a_sid, b_sid), v in memo.items():
            a = by_sid.get(a_sid) or store.get_source(a_sid)   # 같은 날 A 는 생존자, 과거 A 는 source-store
            how = _HOW[hook_kind(a, cited.get(b_sid, ()))]
            n_site += how == "SITE"
            n_org += how == "ORG"
            judged.append((d, a, by_sid[b_sid], v, how))
        dropped |= {(d, b) for b in drops}
        print(f"{d}: 생존자 {len(survivors)} · 인용 키 있는 기사 {len(cited)} · 판정 {len(memo)}"
              f"(같은 사이트 {n_site} · 회사 도메인 {n_org}) · 제외 {len(drops)}", flush=True)

    def tag_of(d, b, v) -> str:
        # 한 B 가 여러 A 와 판정받으면 "같다"고 나온 쌍만 DROP — 나머지 쌍은 그 B 가 빠졌더라도 KEEP(다름)으로 적는다
        return "DROP" if (d, b.source_id) in dropped and v.same is True else ("FAIL" if v.same is None else "KEEP")

    print()
    for d, a, b, v, how in judged:
        tag = tag_of(d, b, v)
        if how != "LINK" and tag == "KEEP" and not args.show_site_keeps:
            continue
        print(f"{d} {tag:4} {how} {b.media[:16]:16} {b.title[:60]!r}\n{'':16}← {a.media[:16]} {a.title[:56]!r}\n"
              f"{'':16}  {v.reason[:140]}")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump([dict(run_date=d, how=how, tag=tag_of(d, b, v), same=v.same, reason=v.reason,
                            a_sid=a.source_id, b_sid=b.source_id, a_media=a.media, b_media=b.media,
                            a_title=a.title, b_title=b.title, a_url=a.url, b_url=b.url)
                       for d, a, b, v, how in judged], f, ensure_ascii=False, indent=1)

    ok = True
    n_judged = {h: sum(1 for x in judged if x[4] == h) for h in _HOW.values()}
    # 제외 경로 = 그 B 를 "같다"고 한 쌍의 경로. drop_rereports 는 첫 "같다"에서 멈추므로 B 하나에 경로는 하나다
    drop_how = {(d, b.source_id): how for d, _a, b, v, how in judged if v.same is True}
    n_dropped = {h: sum(1 for x in dropped if drop_how.get(x) == h) for h in _HOW.values()}
    print(f"\n판정한 쌍 {len(judged)}(정확히 링크 {n_judged['LINK']} · 같은 사이트 {n_judged['SITE']} · "
          f"회사 도메인 {n_judged['ORG']}) · 제외 {len(dropped)}(정확히 링크 {n_dropped['LINK']} · "
          f"같은 사이트 {n_dropped['SITE']} · 회사 도메인 {n_dropped['ORG']})")
    if args.expect_dropped is not None and len(dropped) != args.expect_dropped:
        print(f"FAIL: 제외 {len(dropped)} ≠ 기대 {args.expect_dropped}")
        ok = False
    for sub in args.expect_kept_title:
        hits = [(d, b) for d, _a, b, _v, _how in judged if sub in b.title]
        if not hits:
            print(f"FAIL: '{sub}' 를 포함한 B 가 판정 쌍에 없다(유지 확인 불가)")
            ok = False
        elif any((d, b.source_id) in dropped for d, b in hits):
            print(f"FAIL: '{sub}' 가 제외됐다(유지돼야 함)")
            ok = False
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
