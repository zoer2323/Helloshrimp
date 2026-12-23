#!/usr/bin/env python3
"""lotto.csv의 과거 통계를 반영해 다음 회차용 10게임(1만원)을 만든다.

주의: 추첨은 매회 독립이므로 이 방식이 당첨 확률을 높이지는 않는다.
사용법: python3 recommend.py            (다음 회차 번호)
        python3 recommend.py backtest   (과거 회차에 적용한 성적)
"""
import csv
import random
import sys
from collections import Counter

GAMES = 10


def load():
    with open("lotto.csv", encoding="utf-8-sig") as f:
        return [(int(r["회차"]), [int(r[f"번호{i}"]) for i in range(1, 7)], int(r["보너스"]))
                for r in csv.DictReader(f)]


def weights(history):
    """전체 빈도 50% + 최근 50회 빈도 30% + 미출현 기간 20%"""
    total = Counter(n for _, nums, _ in history for n in nums)
    recent = Counter(n for _, nums, _ in history[-50:] for n in nums)
    gap = {n: next((i for i, (_, nums, _) in enumerate(reversed(history)) if n in nums),
                   len(history)) for n in range(1, 46)}
    return [0.5 * total[n] / max(total.values())
            + 0.3 * recent[n] / max(recent.values())
            + 0.2 * gap[n] / max(1, max(gap.values()))
            for n in range(1, 46)]


def acceptable(c, past, chosen):
    odd = sum(n % 2 for n in c)
    run3 = any(c[i + 2] - c[i] == 2 for i in range(4))
    return (100 <= sum(c) <= 180              # 당첨번호가 가장 많이 몰리는 합계 구간
            and 2 <= odd <= 4                 # 홀짝 균형
            and not run3                      # 3연속 번호 제외
            and sum(n > 31 for n in c) >= 2   # 생일 번호 쏠림 회피(당첨금 분할 감소)
            and tuple(c) not in past          # 과거 1등 조합 제외
            and all(len(set(c) & set(o)) <= 2 for o in chosen))  # 게임끼리 분산


def pick(history):
    next_round = history[-1][0] + 1
    rng = random.Random(next_round)  # 같은 회차는 항상 같은 번호
    w = weights(history)
    past = {tuple(sorted(nums)) for _, nums, _ in history}
    chosen = []
    while len(chosen) < GAMES:
        pool, pw, c = list(range(1, 46)), w[:], []
        for _ in range(6):
            i = rng.choices(range(len(pool)), pw)[0]
            c.append(pool.pop(i))
            pw.pop(i)
        c.sort()
        if acceptable(c, past, chosen):
            chosen.append(c)
    return next_round, chosen


def rank(c, nums, bonus):
    m = len(set(c) & set(nums))
    if m == 6:
        return 1
    if m == 5:
        return 2 if bonus in c else 3
    return {4: 4, 3: 5}.get(m)


def backtest(data):
    result, matched, games = Counter(), 0, 0
    for i in range(100, len(data)):
        _, nums, bonus = data[i]
        for c in pick(data[:i])[1]:
            games += 1
            matched += len(set(c) & set(nums))
            result[rank(c, nums, bonus)] += 1
    print(f"{data[100][0]}~{data[-1][0]}회, 총 {games:,}게임")
    print(f"게임당 평균 적중 {matched / games:.3f}개 (무작위 기대값 {36 / 45:.3f}개)")
    for r, p in zip(range(1, 6), [1, 6, 228, 11115, 182780]):
        print(f"{r}등: {result[r]}회 (무작위 기대 {games * p / 8145060:.3f}회)")


if __name__ == "__main__":
    data = load()
    if "backtest" in sys.argv:
        backtest(data)
    else:
        rnd, games = pick(data)
        print(f"{rnd}회 추천 번호 ({GAMES}게임)")
        for label, c in zip("ABCDEFGHIJ", games):
            print(label, " ".join(f"{n:2d}" for n in c))
