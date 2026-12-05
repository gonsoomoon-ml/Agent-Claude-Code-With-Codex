"""B-001 운영 변경 — 수신자 전원의 깊이(depth)를 바꾼다(`briefing-users` 표). 기본은 미리보기, `--apply` 를 줘야 쓴다.

되돌리기 = `--depth full --apply`. 식별자·이메일은 화면에 찍지 않는다(앞 6글자만).
usage: uv run python b001_set_depth.py --depth focus [--apply]
"""
from __future__ import annotations

import argparse
from collections import Counter

import boto3

REGION = "us-east-1"
TABLE = "briefing-users"
ALLOWED = ("full", "focus", "brief")   # render 가 아는 값(2026-12-05). 웹 폼은 아직 focus·brief 를 모른다(2단계)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--depth", required=True, choices=ALLOWED)
    ap.add_argument("--apply", action="store_true", help="실제로 쓴다(없으면 미리보기)")
    ap.add_argument("--skip-prefix", default="tmp-", help="이 접두의 user_id 는 건드리지 않는다(시험용 임시 행)")
    a = ap.parse_args(argv)

    table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE)
    items, kw = [], {"ProjectionExpression": "user_id, #d", "ExpressionAttributeNames": {"#d": "depth"}}
    while True:
        r = table.scan(**kw)
        items += r["Items"]
        if "LastEvaluatedKey" not in r:
            break
        kw["ExclusiveStartKey"] = r["LastEvaluatedKey"]
    users = [i for i in items if not str(i["user_id"]).startswith(a.skip_prefix)]
    print(f"수신자 {len(users)}명 · 지금 깊이: {dict(Counter(i.get('depth', '(없음)') for i in users))}")
    todo = [i for i in users if i.get("depth") != a.depth]
    print(f"바꿀 행 {len(todo)}개 → depth = {a.depth}" + ("" if a.apply else "  (미리보기 — --apply 없음)"))
    if not a.apply:
        return 0
    for i in todo:
        table.update_item(
            Key={"user_id": i["user_id"]},
            UpdateExpression="SET #d = :v",
            ConditionExpression="attribute_exists(user_id)",   # 없는 행을 새로 만들지 않는다
            ExpressionAttributeNames={"#d": "depth"},
            ExpressionAttributeValues={":v": a.depth},
        )
        print(f"  {str(i['user_id'])[:6]}… {i.get('depth', '(없음)')} → {a.depth}")
    after = [x.get("depth") for x in table.scan(ProjectionExpression="user_id, #d",
                                                 ExpressionAttributeNames={"#d": "depth"})["Items"]
             if not str(x["user_id"]).startswith(a.skip_prefix)]
    print(f"확인: {dict(Counter(after))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
