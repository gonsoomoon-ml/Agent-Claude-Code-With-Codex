"""B-001 시험 발송용 임시 수신자 행 — 관리자 행을 복제해 만들고, 시험이 끝나면 지운다(`briefing-users` 표).

왜 임시 행인가: 관리자 본인 행으로 강제 발송하면 발송 기록(sent-log)과 원장(ledger)에 오늘 날짜가 남아 밤의 정기 발송이
"이미 보냄"으로 건너뛰거나 기사가 중복 제거된다. 임시 user_id 는 기록이 따로 쌓여 정기 발송에 영향이 없다.
순서: create → `invoke_runtime --mode scheduled --users <임시 id> --now-utc <오늘>T20:00:00+00:00` → accepted 뒤 delete.
관리자 id = 환경변수 WEEKLY_ADMIN_USER_ID(.env). 식별자·이메일은 화면에 찍지 않는다.
usage: uv run python b001_test_user.py create|delete|show [--depth focus]
"""
from __future__ import annotations

import argparse
import os

import boto3

from briefing.core.config import load_settings

REGION = "us-east-1"
TABLE = "briefing-users"
TMP_ID = "tmp-b001-focus-test"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=("create", "delete", "show"))
    ap.add_argument("--depth", default="focus")
    ap.add_argument("--id", default=TMP_ID, help="임시 user_id — 같은 날 두 번째 시험은 새 이름으로(발송 기록이 날짜별로 한 번만 보내게 막는다)")
    a = ap.parse_args(argv)
    assert a.id.startswith("tmp-"), "임시 user_id 는 tmp- 로 시작해야 한다(실제 수신자 행을 건드리지 않게)"
    load_settings()   # .env → os.environ
    admin = os.environ.get("WEEKLY_ADMIN_USER_ID", "")
    assert admin, "WEEKLY_ADMIN_USER_ID 가 필요하다"
    table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE)

    if a.action == "create":
        src = table.get_item(Key={"user_id": admin}).get("Item")
        assert src, "관리자 행을 찾지 못했다"
        item = {**src, "user_id": a.id, "depth": a.depth}
        table.put_item(Item=item, ConditionExpression="attribute_not_exists(user_id)")   # 이미 있으면 실패(덮어쓰지 않는다)
        print(f"만듦: {a.id} · depth={item['depth']} · lens={item.get('lens')} · send_hour={item.get('send_hour')} "
              f"· timezone={item.get('timezone')} · 소스 {len(item.get('sources', []))}개 · 수신 = 관리자 주소")
    elif a.action == "delete":
        table.delete_item(Key={"user_id": a.id}, ConditionExpression="attribute_exists(user_id)")
        print(f"지움: {a.id}")
    else:
        it = table.get_item(Key={"user_id": a.id}).get("Item")
        print(f"{a.id}: " + (f"있음 · depth={it.get('depth')}" if it else "없음"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
