# -*- coding: utf-8 -*-
"""데이터셋 C 결과를 층(유형 × 언어)별로 묶는다.

정답이 없으므로 **점수를 내지 않는다.** 과제가 지정한 다섯 가지만 센다.

    변환 성공 / 예외 / 타임아웃
    roundtrip 손실 (04_check/roundtrip.py)
    I8 잎 보존 (04_check/emitted.py)
    materialize.check 의 σ 재구성 일치
    그림 목록 ↔ 추출 바이트 수
"""

from __future__ import annotations

import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "05_external", "data", "docx-corpus")


def meta():
    out = {}
    with open(os.path.join(DATA, "sample.txt"), encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            ident, kind, lang, words, _ = line.rstrip("\n").split("\t")
            out[ident] = {"type": kind, "language": lang,
                          "word_count": int(words)}
    return out


def main(argv) -> int:
    sys.path.insert(0, HERE)
    import triage                                           # noqa: PLC0415
    book = meta()
    rows = [json.loads(l) for l in
            open(argv[0], encoding="utf-8") if l.strip()]
    broken = set()
    for row in rows:
        path = row.get("path") or ""
        if path and triage.triage(path) != "ok":
            broken.add(row["src"])

    good = [r for r in rows if r["src"] not in broken]
    print("디스크 파일 %d개 · 받기가 깨진 것 %d개 · 코퍼스 문서 %d개"
          % (len(rows), len(broken), len(good)))
    print()
    stage = collections.Counter(r["stage"] for r in good if not r["ok"])
    viol = collections.Counter()
    for row in good:
        for kind, _ in row.get("violations", []):
            viol[kind] += 1
    print("성공 %d · 예외 %d · 타임아웃 %d"
          % (sum(1 for r in good if r["ok"]),
             sum(1 for r in good if not r["ok"] and r["stage"] != "TIMEOUT"),
             stage.get("TIMEOUT", 0)))
    print("단계별 실패:", dict(stage) or "없음")
    print("위반:", dict(viol) or "없음")
    print()

    cell = collections.defaultdict(lambda: [0, 0, 0])   # 전체/성공/위반
    for row in good:
        ident = row["src"][: -len(".docx")]
        info = book.get(ident)
        if not info:
            continue
        key = (info["type"], info["language"])
        cell[key][0] += 1
        cell[key][1] += int(bool(row["ok"]))
        cell[key][2] += int(bool(row.get("violations")))
    langs = sorted({l for _, l in cell})
    print("%-16s %s" % ("유형", "  ".join("%-14s" % l for l in langs)))
    print("%-16s %s" % ("", "  ".join("%-14s" % "전체/성공/위반"
                                      for _ in langs)))
    for kind in sorted({k for k, _ in cell}):
        marks = []
        for lang in langs:
            total, ok, bad = cell[(kind, lang)]
            marks.append("%d/%d/%d" % (total, ok, bad))
        print("%-16s %s" % (kind, "  ".join("%-14s" % m for m in marks)))

    print()
    big = sorted(((r.get("wall", 0), r["src"]) for r in good), reverse=True)
    print("최장 변환 5건:", ["%s %.1fs" % (n[:14], w) for w, n in big[:5]])
    chars = [r["counts"]["md_chars"] for r in good if r["ok"]]
    if chars:
        chars.sort()
        print("출력 글자 수 — 중앙 %d · 최대 %d"
              % (chars[len(chars) // 2], chars[-1]))
    media = [(r["counts"]["media_listed"], r["counts"]["media_bytes_back"])
             for r in good if r["ok"]]
    print("그림 목록 합 %d · 회수 합 %d"
          % (sum(a for a, _ in media), sum(b for _, b in media)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
