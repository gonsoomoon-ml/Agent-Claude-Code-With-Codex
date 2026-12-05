"""areas — 메일 전체(헤드라인 칸·카드 밴드·라벨 프롬프트)가 공유하는 분야 6칸(2026-10-24 사용자 결정)."""
from briefing.core import areas


def test_areas_are_the_six_user_approved_names_in_mail_order():
    assert areas.AREAS == ("AI Agents", "Applied AI", "Models & Releases", "Inference & Hardware",
                           "Safety, Security & Policy", "Industry & Business")   # 2026-10-24 사용자 결정 — 메일 순서


def test_area_definitions_mention_every_area_and_the_five_rules():
    for a in areas.AREAS:
        assert a in areas.AREA_DEFINITIONS and a in areas.AREA_DEFINITIONS_HEADLINES
    assert "availability" in areas.AREA_DEFINITIONS          # 규칙 ② 플랫폼 제공 → Models & Releases
    assert "named" in areas.AREA_DEFINITIONS                 # 규칙 ⑤ named org 사례 → Applied AI


# ── 그리는 순서 · 큰 카드 칸 (2026-12-05 사용자 결정, 백로그 B-001) ─────────────────────────
def test_band_order_is_the_display_order_and_areas_stay_for_prompts():
    """큰 카드 칸(관심 분야)을 위로 모은다. 라벨 프롬프트가 읽는 이름 목록(`AREAS`)은 그대로 — 순서를 바꾸면 프롬프트 글자가 바뀐다."""
    assert areas.BAND_ORDER == ("AI Agents", "Applied AI", "Safety, Security & Policy", "Industry & Business",
                                "Models & Releases", "Inference & Hardware")
    assert set(areas.BAND_ORDER) == set(areas.AREAS) and len(areas.BAND_ORDER) == len(areas.AREAS)


def test_focus_areas_are_the_three_interest_bands_drawn_first():
    # 큰 카드 칸 = 위쪽 세 칸. Industry & Business 는 시험 메일을 본 뒤 작은 카드로(2026-12-05 사용자 지시) — 순서는 그대로 4번째
    assert areas.FOCUS_AREAS == frozenset({"AI Agents", "Applied AI", "Safety, Security & Policy"})
    assert areas.FOCUS_AREAS == frozenset(areas.BAND_ORDER[:3])   # 큰 카드 칸이 위에 모여 있다(구역 머리가 한 번씩만 나오게)
