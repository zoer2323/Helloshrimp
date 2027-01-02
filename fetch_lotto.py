#!/usr/bin/env python3
"""동행복권 사이트에서 로또 6/45 전 회차 당첨번호를 받아 lotto.csv로 저장한다."""
import csv
import json
import time
import urllib.request

BASE = "https://www.dhlottery.co.kr/lt645/"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "lotto-fetch"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                return json.load(res)["data"]["list"]
        except OSError:  # 일시적인 접속 끊김은 잠시 후 다시 시도
            if attempt == 3:
                raise
            time.sleep(15 * (attempt + 1))


def main():
    # 끝 회차를 넉넉히 주면 지금까지 추첨된 회차만 돌아온다
    rows = get("selectPstLt645Info.do?srchStrLtEpsd=1&srchEndLtEpsd=9999")
    rows.sort(key=lambda r: r["ltEpsd"])
    latest = rows[-1]["ltEpsd"]

    # 누락/중복 회차나 잘못된 번호가 있으면 저장하지 않는다
    if [r["ltEpsd"] for r in rows] != list(range(1, latest + 1)):
        raise SystemExit("회차 누락 또는 중복")
    for r in rows:
        nums = [r[f"tm{i}WnNo"] for i in range(1, 7)] + [r["bnsWnNo"]]
        if len(set(nums)) != 7 or not all(1 <= n <= 45 for n in nums):
            raise SystemExit(f"{r['ltEpsd']}회 번호 오류: {nums}")

    with open("lotto.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["회차", "추첨일", "번호1", "번호2", "번호3", "번호4", "번호5", "번호6",
                    "보너스", "1등 당첨자수", "1등 1인당 당첨금"])
        for r in rows:
            d = r["ltRflYmd"]
            w.writerow([r["ltEpsd"], f"{d[:4]}-{d[4:6]}-{d[6:]}",
                        *[r[f"tm{i}WnNo"] for i in range(1, 7)],
                        r["bnsWnNo"], r["rnk1WnNope"], r["rnk1WnAmt"]])
    print(f"1~{latest}회 저장 완료: lotto.csv")


if __name__ == "__main__":
    main()
