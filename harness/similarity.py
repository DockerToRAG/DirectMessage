"""문자 단위 편집거리 기반 유사도. 외부 의존성 없이 stdlib만 쓴다."""

from __future__ import annotations

from typing import List, Sequence


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def ratio(a: str, b: str) -> float:
    """1.0 = 동일. 빈 문자열 두 개도 1.0."""
    if not a and not b:
        return 1.0
    longest = max(len(a), len(b))
    return 1.0 - levenshtein(a, b) / longest if longest else 1.0


def seq_edit_distance(a: Sequence, b: Sequence) -> int:
    """시퀀스(헤딩 트리 등) 단위 편집거리."""
    if list(a) == list(b):
        return 0
    prev = list(range(len(b) + 1))
    for i, xa in enumerate(a, 1):
        cur = [i]
        for j, xb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (xa != xb)))
        prev = cur
    return prev[-1]


def seq_ratio(a: Sequence, b: Sequence) -> float:
    a, b = list(a), list(b)
    if not a and not b:
        return 1.0
    longest = max(len(a), len(b))
    return 1.0 - seq_edit_distance(a, b) / longest if longest else 1.0
