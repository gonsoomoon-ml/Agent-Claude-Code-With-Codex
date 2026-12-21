"""rereport_dedup — 재보도 제외 순수 로직(2026-10-28): 인용 쌍 찾기·서로 인용·메모·fail-open.

판정자는 fake(호출 기록). A 는 언제나 유지되고, 빠지는 것은 인용한 쪽(B)뿐이다.
"""
from briefing.core.rereport_dedup import drop_rereports
from briefing.core.retrieval.rereport import RereportVerdict
from briefing.core.stores.source_store import FrozenSource


def _fs(sid, url, *, media="The Decoder", fetched="2026-10-25"):
    return FrozenSource(sid, url, f"title-{sid}", f"text-{sid}", fetched, media)


def _judge(same=True, reason="r"):
    calls = []

    def j(a_text, b_text):
        calls.append((a_text, b_text))
        return RereportVerdict(same, reason)
    j.calls = calls
    return j


def _run(survivors, cited, *, sent_index=None, past=(), judge=None, memo=None, **kw):
    by_sid = {fs.source_id: fs for fs in past}
    return drop_rereports(survivors, cited=cited, sent_index=sent_index or {},
                          get_source=lambda sid: by_sid[sid], judge=judge or _judge(),
                          memo={} if memo is None else memo, **kw)


_A1 = _fs("A1", "https://claude.com/a", media="Claude Blog")


def test_drop_rereports_past_pair_same():
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(b, "News & Media")], {"B": ("claude.com/a",)}, sent_index={"claude.com/a": "A1"}, past=[_A1])
    assert out == {"B": (_A1, RereportVerdict(True, "r"))}


def test_drop_rereports_past_pair_different_keeps_b():
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(b, "News & Media")], {"B": ("claude.com/a",)}, sent_index={"claude.com/a": "A1"}, past=[_A1],
               judge=_judge(False, "x"))
    assert out == {}


def test_drop_rereports_keeps_b_when_judge_fails():
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(b, "News & Media")], {"B": ("claude.com/a",)}, sent_index={"claude.com/a": "A1"}, past=[_A1],
               judge=_judge(None, "err"))
    assert out == {}


def test_drop_rereports_same_day_pair():
    a = _fs("A", "https://claude.com/a", media="Claude Blog")
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(a, "Anthropic"), (b, "News & Media")], {"B": ("claude.com/a",)})
    assert set(out) == {"B"} and out["B"][0] is a


def test_drop_rereports_mutual_prefers_big_tech():
    decoder = _fs("D", "https://the-decoder.com/x", media="The Decoder", fetched="2026-10-21")
    claude = _fs("C", "https://claude.com/y", media="Claude Blog", fetched="2026-10-22")
    cited = {"D": ("claude.com/y",), "C": ("the-decoder.com/x",)}
    out = _run([(decoder, "News & Media"), (claude, "Anthropic")], cited)
    assert set(out) == {"D"} and out["D"][0] is claude   # 더 이른 비빅테크가 아니라 빅테크 1차 글을 남긴다


def test_drop_rereports_mutual_both_big_earlier_wins():
    first = _fs("F", "https://claude.com/f", media="Claude Blog", fetched="2026-10-21")
    later = _fs("L", "https://anthropic.com/news/l", media="Anthropic News", fetched="2026-10-22")
    cited = {"F": ("anthropic.com/news/l",), "L": ("claude.com/f",)}
    out = _run([(later, "Anthropic"), (first, "Anthropic")], cited)
    assert set(out) == {"L"} and out["L"][0] is first


def test_drop_rereports_mutual_unknown_time_keeps_both():
    x = _fs("X", "https://the-decoder.com/x", fetched="")
    y = _fs("Y", "https://pytorch.kr/y", media="PyTorch Korea", fetched="")
    j = _judge()
    out = _run([(x, "News & Media"), (y, "Community")], {"X": ("pytorch.kr/y",), "Y": ("the-decoder.com/x",)}, judge=j)
    assert out == {} and j.calls == []


def test_drop_rereports_dropped_a_is_not_used():
    a = _fs("A", "https://the-decoder.com/a")             # (a) 과거 원문 A1 의 재보도 → 빠진다
    c = _fs("C", "https://pytorch.kr/c", media="PyTorch Korea")   # 오늘 A 를 인용 — 빠진 A 로는 판정하지 않는다
    j = _judge()
    out = _run([(a, "News & Media"), (c, "Community")], {"A": ("claude.com/a",), "C": ("the-decoder.com/a",)},
               sent_index={"claude.com/a": "A1"}, past=[_A1], judge=j)
    assert set(out) == {"A"} and len(j.calls) == 1


def test_drop_rereports_any_same_drops():
    a2 = _fs("A2", "https://openai.com/index/a2", media="OpenAI")
    b = _fs("B", "https://the-decoder.com/b")

    def j(a_text, _b_text):
        return RereportVerdict(a_text == "text-A2", "r")
    out = _run([(b, "News & Media")], {"B": ("claude.com/a", "openai.com/index/a2")},
               sent_index={"claude.com/a": "A1", "openai.com/index/a2": "A2"}, past=[_A1, a2], judge=j)
    assert set(out) == {"B"} and out["B"][0] is a2


def test_drop_rereports_memo_reused():
    b = _fs("B", "https://the-decoder.com/b")
    j, memo = _judge(), {}
    for _ in range(2):   # 두 사용자 — 같은 run 메모 공유
        _run([(b, "News & Media")], {"B": ("claude.com/a",)}, sent_index={"claude.com/a": "A1"}, past=[_A1],
             judge=j, memo=memo)
    assert len(j.calls) == 1


def test_drop_rereports_mutual_date_only_vs_timestamp_same_day_keeps_both():
    """날짜만 있는 발행일(html 소스)은 그날 몇 시인지 모른다 — 같은 날 시각 있는 글과는 순서를 정하지 않는다(§4.2 ③).
    자정으로 보면 원문(시각 있음)이 늘 늦은 쪽이 돼 원문이 빠진다(최종 리뷰 2026-10-28)."""
    kr = _fs("K", "https://discuss.pytorch.kr/t/k/1", media="PyTorch Korea", fetched="2026-10-22")
    hf = _fs("H", "https://huggingface.co/blog/h", media="Hugging Face Blog", fetched="2026-10-22T05:00:00+00:00")
    j = _judge()
    out = _run([(kr, "Community"), (hf, "Engineering Blogs")],
               {"K": ("huggingface.co/blog/h",), "H": ("discuss.pytorch.kr/t/k/1",)}, judge=j)
    assert out == {} and j.calls == []


# ── 같은 사이트 다른 페이지(2026-11-14) — 재보도가 원문 기사 대신 제품 페이지·기술 보고서를 링크한 경우 ──
# recent_hosts = {호스트: 최근 7일 안에 보낸 기사 source_id}. 통과한 글(B)이 News & Media·Community 매체일 때만 본다.
_PRODUCT_PAGE = "claude.com/solutions/manufacturing"   # 원문(_A1 = claude.com/a)과 같은 사이트의 다른 페이지


def test_drop_rereports_same_site_past_pair():
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(b, "News & Media")], {"B": (_PRODUCT_PAGE,)}, recent_hosts={"claude.com": ["A1"]}, past=[_A1])
    assert out == {"B": (_A1, RereportVerdict(True, "r"))}


def test_drop_rereports_same_site_is_off_without_recent_hosts():
    a = _fs("A", "https://deepmind.google/blog/carbon", media="Google DeepMind")
    b = _fs("B", "https://the-decoder.com/b")
    j = _judge()
    out = _run([(a, "Google"), (b, "News & Media")], {"B": ("deepmind.google/fairwind-program",)}, judge=j)
    assert out == {} and j.calls == []


def test_drop_rereports_same_site_same_day_pair():
    a = _fs("A", "https://deepmind.google/blog/carbon", media="Google DeepMind")
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(a, "Google"), (b, "News & Media")], {"B": ("deepmind.google/fairwind-program",)}, recent_hosts={})
    assert set(out) == {"B"} and out["B"][0] is a


def test_drop_rereports_same_site_community_b():
    kr = _fs("K", "https://discuss.pytorch.kr/t/k/1", media="PyTorch Korea")
    out = _run([(kr, "Community")], {"K": (_PRODUCT_PAGE,)}, recent_hosts={"claude.com": ["A1"]}, past=[_A1])
    assert set(out) == {"K"}


def test_drop_rereports_same_site_never_asks_about_first_party_b():
    """1차 매체 글은 넓힌 경로로 판정자에게 가지 않는다 — 실측 256쌍 중 같은 발표 0, 원 발표 글이 빠질 길만 생긴다."""
    j = _judge()
    for media, cat in [("Google DeepMind", "Google"), ("Anthropic News", "Anthropic"), ("AWS ML Blog", "Amazon (AWS)"),
                       ("Hugging Face Blog", "Engineering Blogs"), ("Simon Willison", "Independent Voices")]:
        b = _fs("B", "https://example.org/b", media=media)
        assert _run([(b, cat)], {"B": (_PRODUCT_PAGE,)}, recent_hosts={"claude.com": ["A1"]}, past=[_A1], judge=j) == {}
    assert j.calls == []


def test_drop_rereports_same_site_stops_at_first_same():
    a3 = _fs("A3", "https://claude.com/c", media="Claude Blog")
    b = _fs("B", "https://the-decoder.com/b")
    j = _judge()
    out = _run([(b, "News & Media")], {"B": (_PRODUCT_PAGE,)}, recent_hosts={"claude.com": ["A1", "A3"]},
               past=[_A1, a3], judge=j)
    assert out["B"][0] is _A1 and len(j.calls) == 1


def test_drop_rereports_same_site_tries_next_candidate_when_different():
    a3 = _fs("A3", "https://claude.com/c", media="Claude Blog")
    b = _fs("B", "https://the-decoder.com/b")

    def j(a_text, _b_text):
        return RereportVerdict(a_text == "text-A3", "r")
    out = _run([(b, "News & Media")], {"B": (_PRODUCT_PAGE,)}, recent_hosts={"claude.com": ["A1", "A3"]},
               past=[_A1, a3], judge=j)
    assert set(out) == {"B"} and out["B"][0] is a3


def test_drop_rereports_same_site_exact_link_adds_no_site_candidates():
    """정확히 걸린 링크는 그 쌍만 판정한다 — 그 링크의 사이트로 다른 기사까지 후보를 넓히지 않는다(실측한 규칙 그대로)."""
    a3 = _fs("A3", "https://claude.com/c", media="Claude Blog")
    b = _fs("B", "https://the-decoder.com/b")
    j = _judge(False, "x")
    out = _run([(b, "News & Media")], {"B": ("claude.com/a",)}, sent_index={"claude.com/a": "A1"},
               recent_hosts={"claude.com": ["A1", "A3"]}, past=[_A1, a3], judge=j)
    assert out == {} and j.calls == [("text-A1", "text-B")]


def test_drop_rereports_same_site_leaves_exactly_cited_pair_to_exact_rules():
    """서로 인용해 일부러 판정하지 않은 쌍을, 같은 사이트의 다른 링크를 핑계로 다시 묶지 않는다(정할 수 없으면 둘 다 유지)."""
    x = _fs("X", "https://the-decoder.com/x", fetched="")
    y = _fs("Y", "https://pytorch.kr/y", media="PyTorch Korea", fetched="")
    j = _judge()
    out = _run([(x, "News & Media"), (y, "Community")],
               {"X": ("pytorch.kr/other-page", "pytorch.kr/y"), "Y": ("the-decoder.com/x",)}, judge=j, recent_hosts={})
    assert out == {} and j.calls == []


def test_drop_rereports_mutual_unknown_time_keeps_both_with_same_site_on():
    x = _fs("X", "https://the-decoder.com/x", fetched="")
    y = _fs("Y", "https://pytorch.kr/y", media="PyTorch Korea", fetched="")
    j = _judge()
    out = _run([(x, "News & Media"), (y, "Community")], {"X": ("pytorch.kr/y",), "Y": ("the-decoder.com/x",)},
               judge=j, recent_hosts={})
    assert out == {} and j.calls == []


def test_drop_rereports_same_site_skips_same_media():
    older = _fs("P", "https://pytorch.kr/older", media="PyTorch Korea")
    kr = _fs("K", "https://discuss.pytorch.kr/t/k/1", media="PyTorch Korea")
    j = _judge()
    out = _run([(kr, "Community")], {"K": ("pytorch.kr/some-page",)}, recent_hosts={"pytorch.kr": ["P"]},
               past=[older], judge=j)
    assert out == {} and j.calls == []


def test_drop_rereports_same_site_dropped_a_is_not_used():
    a = _fs("A", "https://the-decoder.com/a")                      # (a) 과거 원문 A1 의 재보도 → 빠진다
    c = _fs("C", "https://discuss.pytorch.kr/t/c/1", media="PyTorch Korea")   # 오늘 A 와 같은 사이트의 다른 페이지를 링크
    j = _judge()
    out = _run([(a, "News & Media"), (c, "Community")], {"A": ("claude.com/a",), "C": ("the-decoder.com/tag/x",)},
               sent_index={"claude.com/a": "A1"}, recent_hosts={"claude.com": ["A1"]}, past=[_A1], judge=j)
    assert set(out) == {"A"} and len(j.calls) == 1


def test_drop_rereports_same_site_skips_candidate_without_source():
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(b, "News & Media")], {"B": (_PRODUCT_PAGE,)}, recent_hosts={"claude.com": ["GONE", "A1"]}, past=[_A1])
    assert set(out) == {"B"} and out["B"][0] is _A1


# ── 회사 도메인 묶음(2026-12-01, 백로그 B-014) — 재보도가 원문 사이트 대신 같은 회사의 다른 도메인을 링크한 경우 ──
# 회사는 도메인을 여러 개 쓴다(Claude Blog = claude.com · 데모 = claude.ai / deepmind.google · aistudio.google.com ·
# cloud.google.com). 같은 회사 도메인이면 같은 사이트로 보고 판정 후보에 올린다 — 단 원문 당일 · 전날 기사만.
# company_hosts = {호스트: 전날에 보낸 기사 source_id}(published_keys 의 company_hosts). 7일 색인(recent_hosts)은
# 같은 호스트 쌍에만 쓴다.
_DEMO_PAGE = "claude.ai/artifact/abc"   # 원문(_A1 = claude.com/a)과 호스트는 다르지만 같은 회사(Anthropic) 도메인


def test_site_of_groups_company_domains():
    from briefing.core.rereport_dedup import site_of
    assert site_of("claude.ai") == site_of("claude.com") == site_of("docs.anthropic.com") == site_of("claude.dev")
    assert site_of("deepmind.google") == site_of("aistudio.google.com") == site_of("developers.googleblog.com")
    assert site_of("claude.com") != site_of("deepmind.google")


def test_site_of_leaves_other_hosts_alone():
    """회사 도메인이 아니면 호스트 그대로 — 이름이 비슷한 호스트나 영상 사이트(youtube.com)를 회사로 묶지 않는다."""
    from briefing.core.rereport_dedup import site_of
    for host in ("the-decoder.com", "openai.com", "notclaude.com", "notgoogle.com", "claude.com.example.org",
                 "google.example.org", "youtube.com"):
        assert site_of(host) == host


def test_hook_kind_names_how_a_pair_was_linked():
    from briefing.core.rereport_dedup import hook_kind
    assert hook_kind(_A1, ("claude.com/a",)) == "link"                       # A 주소를 정확히 링크
    assert hook_kind(_A1, (_PRODUCT_PAGE, _DEMO_PAGE)) == "site"             # A 와 같은 호스트의 다른 페이지
    assert hook_kind(_A1, (_DEMO_PAGE, "x.com/someone/status/1")) == "company"   # 호스트는 다르고 같은 회사 도메인


def test_drop_rereports_company_domain_previous_day_pair():
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(b, "News & Media")], {"B": (_DEMO_PAGE,)}, recent_hosts={}, company_hosts={"claude.com": ["A1"]},
               past=[_A1])
    assert out == {"B": (_A1, RereportVerdict(True, "r"))}


def test_drop_rereports_company_domain_ignores_articles_older_than_the_previous_day():
    """이틀 넘게 지난 기사는 7일 색인에만 있다 — 같은 회사의 다른 도메인을 링크한 글과는 비교하지 않는다.
    실측: 7일로 두면 후보 460쌍에 같은 발표 3쌍, 당일 · 전날이면 115쌍에 같은 3쌍(판정자의 드문 오답에 노출되는 호출만 는다)."""
    b = _fs("B", "https://the-decoder.com/b")
    j = _judge()
    out = _run([(b, "News & Media")], {"B": (_DEMO_PAGE,)}, recent_hosts={"claude.com": ["A1"]}, company_hosts={},
               past=[_A1], judge=j)
    assert out == {} and j.calls == []


def test_drop_rereports_company_domain_same_day_pair():
    a = _fs("A", "https://deepmind.google/blog/neon", media="Google DeepMind")
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(a, "Google"), (b, "News & Media")], {"B": ("aistudio.google.com/prompts/new",)}, recent_hosts={},
               company_hosts={})
    assert set(out) == {"B"} and out["B"][0] is a


def test_drop_rereports_company_domain_is_off_without_company_hosts():
    a = _fs("A", "https://deepmind.google/blog/neon", media="Google DeepMind")
    b = _fs("B", "https://the-decoder.com/b")
    j = _judge()
    out = _run([(a, "Google"), (b, "News & Media")], {"B": ("aistudio.google.com/prompts/new",)}, recent_hosts={},
               judge=j)
    assert out == {} and j.calls == []


def test_drop_rereports_company_domain_asks_about_every_host_of_the_company():
    """한 회사의 여러 도메인에 흩어진 전날 기사가 모두 후보다 — 링크한 도메인과 원문 도메인이 달라도 찾는다."""
    news = _fs("A4", "https://www.anthropic.com/news/n", media="Anthropic News")
    b = _fs("B", "https://the-decoder.com/b")

    def j(a_text, _b_text):
        return RereportVerdict(a_text == "text-A4", "r")
    out = _run([(b, "News & Media")], {"B": (_DEMO_PAGE,)}, recent_hosts={},
               company_hosts={"claude.com": ["A1"], "anthropic.com": ["A4"]}, past=[_A1, news], judge=j)
    assert set(out) == {"B"} and out["B"][0] is news


def test_drop_rereports_same_host_pair_keeps_the_seven_day_window_on_company_sites():
    """회사 도메인이어도 같은 호스트의 다른 페이지를 링크한 쌍은 예전처럼 7일 색인으로 찾는다(전날 색인이 비어도)."""
    b = _fs("B", "https://the-decoder.com/b")
    out = _run([(b, "News & Media")], {"B": (_PRODUCT_PAGE, _DEMO_PAGE)}, recent_hosts={"claude.com": ["A1"]},
               company_hosts={}, past=[_A1])
    assert out == {"B": (_A1, RereportVerdict(True, "r"))}


def test_drop_rereports_company_domain_does_not_join_other_companies():
    """다른 회사 도메인 · 회사 도메인이 아닌 링크(youtube.com 포함)로는 후보가 생기지 않는다."""
    a = _fs("A", "https://deepmind.google/blog/neon", media="Google DeepMind")
    b = _fs("B", "https://the-decoder.com/b")
    j = _judge()
    out = _run([(a, "Google"), (b, "News & Media")],
               {"B": (_DEMO_PAGE, "openai.com/index/x", "youtube.com/watch?v=1")}, recent_hosts={}, company_hosts={},
               judge=j)
    assert out == {} and j.calls == []


def test_drop_rereports_company_domain_never_asks_about_first_party_b():
    """같은 회사의 다른 글(안내서 · 후속 글)은 이 경로로 판정자에게 가지 않는다 — 통과한 글이 2차 매체일 때만 본다."""
    guide = _fs("G", "https://claude.dev/blog/guide", media="Claude Developer Blog")
    j = _judge()
    out = _run([(guide, "Anthropic")], {"G": (_DEMO_PAGE,)}, recent_hosts={}, company_hosts={"claude.com": ["A1"]},
               past=[_A1], judge=j)
    assert out == {} and j.calls == []


def test_company_domains_cover_catalog_sources_of_those_companies():
    """Anthropic · Google 분야 소스의 수집 주소는 분야마다 한 묶음이어야 한다 — 새 도메인의 소스를 넣고 회사 도메인
    목록을 고치지 않으면 그 소스의 원문은 묶음 밖에 남는다(재보도가 다른 도메인을 링크하면 못 잡는다)."""
    from urllib.parse import urlparse

    from briefing.core.rereport_dedup import site_of
    from briefing.core.retrieval.sources import CATALOG
    sites = {cat: {site_of((urlparse(s.url).hostname or "").removeprefix("www.")) for s in CATALOG if s.category == cat}
             for cat in ("Anthropic", "Google")}
    assert all(len(v) == 1 for v in sites.values()), sites
    assert sites["Anthropic"] != sites["Google"]


def test_same_site_categories_are_catalog_categories():
    """분야 이름이 카탈로그에서 바뀌면 같은 사이트 판정이 조용히 꺼진다 — 이름이 어긋나면 여기서 잡는다."""
    from briefing.core.rereport_dedup import SAME_SITE_B_CATEGORIES
    from briefing.core.retrieval.sources import CATALOG
    assert SAME_SITE_B_CATEGORIES <= {s.category for s in CATALOG}
