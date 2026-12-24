"""B-016 운영 변경 — 수신자의 소스 목록에 새 소스 6곳을 더하거나 뺀다(`briefing-users` 표) + 시험 발송용 임시 수신자.

- add / remove : 실제 수신자 행. 기본은 미리보기이고 `--apply` 를 줘야 쓴다. 되돌리기 = `remove --apply`(6곳만 빼고 나머지 순서는 그대로).
- tmp-create / tmp-delete : 수신자 행을 복제한 임시 행. 임시 user_id 는 발송 기록·원장이 따로 쌓여 정기 발송에 영향이 없다.
  순서: tmp-create → `invoke_runtime --mode scheduled --users <임시 id> --now-utc <오늘>T20:00:00+00:00` → accepted 뒤 tmp-delete.
수신자가 정확히 1명일 때만 동작한다. 식별자·이메일은 화면에 찍지 않는다.
usage: uv run python b016_recipient.py add|remove [--apply]  ·  tmp-create|tmp-delete [--id tmp-…]
"""
from __future__ import annotations

import argparse

import boto3

from briefing.core.retrieval.sources import resolve_sources

TABLE = "briefing-users"
KEYS = ("naver-d2", "kakao-tech", "kakaopay-tech", "woowahan-tech", "toss-tech", "lycorp-tech")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=("add", "remove", "tmp-create", "tmp-delete"))
    ap.add_argument("--apply", action="store_true", help="add/remove 를 실제로 쓴다(없으면 미리보기)")
    ap.add_argument("--id", default="tmp-b016-korea-test", help="임시 user_id — 같은 날 두 번째 시험은 새 이름으로")
    a = ap.parse_args(argv)
    assert a.id.startswith("tmp-"), "임시 user_id 는 tmp- 로 시작해야 한다(실제 수신자 행을 건드리지 않게)"
    table = boto3.resource("dynamodb", region_name="us-east-1").Table(TABLE)

    if a.action == "tmp-delete":
        table.delete_item(Key={"user_id": a.id}, ConditionExpression="attribute_exists(user_id)")
        print(f"지움: {a.id}")
        return 0

    real = [i for i in table.scan(ConsistentRead=True)["Items"] if not i["user_id"].startswith("tmp-")]
    assert len(real) == 1, f"수신자가 1명이어야 한다(지금 {len(real)}명)"
    row = real[0]
    if a.action == "tmp-create":
        table.put_item(Item={**row, "user_id": a.id}, ConditionExpression="attribute_not_exists(user_id)")
        print(f"만듦: {a.id} · 소스 {len(row['sources'])}개 · depth={row.get('depth')} · send_hour={row.get('send_hour')}")
        return 0

    old = list(row["sources"])
    new = old + [k for k in KEYS if k not in old] if a.action == "add" else [k for k in old if k not in KEYS]
    assert [s.key for s in resolve_sources(new)], "카탈로그에서 소스를 찾지 못했다"
    print(f"소스 {len(old)} → {len(new)}개 · 더함 {[k for k in new if k not in old]} · 뺌 {[k for k in old if k not in new]}")
    if not a.apply:
        print("미리보기 — 쓰지 않음(--apply)")
        return 0
    table.update_item(Key={"user_id": row["user_id"]}, UpdateExpression="SET #s = :n", ConditionExpression="#s = :o",
                      ExpressionAttributeNames={"#s": "sources"}, ExpressionAttributeValues={":n": new, ":o": old})
    now = table.get_item(Key={"user_id": row["user_id"]}, ConsistentRead=True)["Item"]
    same = {k: v for k, v in now.items() if k != "sources"} == {k: v for k, v in row.items() if k != "sources"}
    print(f"씀 — 다시 읽음: {len(now['sources'])}개 · 목록 일치 {now['sources'] == new} · 다른 항목 그대로 {same}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
