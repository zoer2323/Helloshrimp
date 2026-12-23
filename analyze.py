#!/usr/bin/env python3
"""recommend.py가 참고하는 통계 요약을 출력한다."""
from collections import Counter

from recommend import load

data = load()
total = Counter(n for _, nums, _ in data for n in nums)
recent = Counter(n for _, nums, _ in data[-50:] for n in nums)
gap = {n: next(i for i, (_, nums, _) in enumerate(reversed(data)) if n in nums)
       for n in range(1, 46)}

print(f"분석 대상: 1~{data[-1][0]}회")
print("전체 최다 출현:", ", ".join(f"{n}({c}회)" for n, c in total.most_common(7)))
print("최근 50회 최다:", ", ".join(f"{n}({c}회)" for n, c in recent.most_common(7)))
print("장기 미출현  :", ", ".join(f"{n}({g}회째)" for n, g in
                              sorted(gap.items(), key=lambda x: -x[1])[:7]))
