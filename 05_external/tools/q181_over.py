# -*- coding: utf-8 -*-
"""Q-181 — 쪽: 틈 추정에 "추정 높이가 한 쪽을 넘는 틈에만" 을 붙여 다시 잰다.
측정 전용 (F-146).

    python3 -I -B 05_external/tools/q181_over.py \\
        --src <Q-177 제품 사본의 03_src> --tree <묶음 해시> \\
        --now-src <지금 제품 사본의 03_src> --now-tree <묶음 해시> \\
        -l <경로 목록 파일> --lo <LibreOffice 쪽 수 표> --word <Word 실측 표> \\
        --q180 <Q-180 문서별 표> [--tsv <문서별 표를 쓸 자리>] > <결과 .txt>

제품 · 검사기 · 정답지 · 기록 문서를 바꾸지 않는다. 결과는 표준출력에 쓰고
끝값은 0 이다. 끝값 1 은 자체 점검이 어긋나거나 변환이 실패한 자리뿐이다.

## 원문 글자를 찍지 않는다

찍는 것은 경로 · 블록 번호 · 단위 번호 · 쪽 수 · 높이 비 · 경계 수 · 갈래
이름뿐이다. 문서 이름은 `q140_jumps.short` 를 따른다(받은 코퍼스는 해시 앞 16
글자).

## 두 도구를 모듈로 불러 쓴다 — 고치지 않는다

`q180_resume.py` 를 모듈로 올린다. 그 모듈이 `q177_excess.py` 를 `--src` 의
사본(Q-177 의 제품)에 올린다. 셈은 그 사본 위에서 갈래 {(ㄴ) 세로 병합,
(ㅇ) 쓸 폭 바닥} 만 켠 추정기(`q180_resume` 의 추정기 둘)로 한다. 그것이 지금
제품과 같은지는 `q180_resume.py --side now` 를 `--now-src` 의 사본에 자식
과정으로 돌려 문서마다 본다 — 블록 높이 열 · P₁ (쪽 라벨 · 경계 · 판정) ·
출력 바이트 · 출력 쪽 수 (`q180_resume` 의 자체 점검 ⓒ 그대로). 한 문서라도
다르면 멈춘다. 두 사본의 묶음 해시 · `word2md.__file__` · `word2md.__path__` ·
자리는 표준오류로 찍고 결과 파일에는 묶음 해시만 적는다.

`q180_resume` 의 추정기 넷은 돌리지 않는다 — 이 도구가 묻는 것은 지금 제품에
조건을 붙인 규칙이다.

## 갈래 — 규칙 둘 × 조건 넷

    규칙      Q-180 의 (나) · (다)(나) — `q177_excess.rule_extra` 의 셈이다.
              R 은 추정기 둘의 한 쪽 구간 r 의 중위, 틈마다 넣는 경계 수는
              `q177_excess.rule_count`, 자리는 `q177_excess.place`. (다) 는
              추정기 둘의 판정이 `cached_low` 인 문서만. 구역 (가) · (나) 의
              틈에만 넣고 꼬리 채우기(D-156)는 그대로 더한다
    조건 없음 Q-180 의 값 — `q180_resume.rule_out` 이 낸 것을 그대로 쓴다
    (C)       틈의 r 이 한 쪽을 넘을 때만(r > 1) 그 틈에 규칙의 경계 수를
              넣는다. 1 은 r 의 단위(그 절의 쪽 높이)이고 F-146 고칠 안의
              글자 "두 경계 사이의 추정 높이가 한 쪽을 넘으면" 그대로다 —
              조절한 문턱이 아니다. 다른 고정 수를 더하지 않는다
    (D)       다단 문서가 아니고 한 쪽 구간 표본이 2 이상인 문서에만 규칙을
              건다. 다단 문서는 `q180_resume` 의 `multi` 와 같은 눈(단 수 2
              이상인 절에 블록이 하나라도 든 문서). 범위 밖 문서는 꼬리
              채우기만 — 지금 제품과 같다
    (C)+(D)   둘을 함께

경계 원천은 `Boundary.sources` 의 조각으로만 가른다 (D-88) — 이 도구는 경계를
새로 가르지 않고 `q177_excess` 의 틈(`gaps_of`)과 단위를 그대로 쓴다.

## 셈 — 카드 잴 것 1 ~ 5

    1  갈래마다 세 기준(`Pages` · LibreOffice · Word 실측) 양방향 — 가까워짐 ·
       그대로 · 거리 같음 · 멀어짐 · 맞음 · 깨짐 · ±1 · 차이 합. 앞 = 지금
       출력. 같은 표에 조건 없음(Q-180) 줄을 나란히
    2  (문서, 기준) 쌍의 갈래 셈과 갈래 사이의 옮김 — 조건 없음 → (C) ·
       조건 없음 → (D) · (C) → (C)+(D)
    3  어느 갈래에서든 멀어짐이 있는 문서마다 — 갈래별 쪽 수 · 기준 · 표본 ·
       R · 규칙이 경계를 넣은 틈 전부(구역 · 연 것 → 닫은 것 · r · 넣은 경계
       수 · 내용 갈래 · 다단)와 그 틈이 (C) 에 남는가
    4  갈래의 출력을 지금 출력과 견준다 — 표지 줄(두 꼴)을 빼고 이어진 빈 줄을
       하나로 접으면 같은가(`q177_excess.off_marker`)

`깨짐` 은 지금 우리 = 기준인데 갈래 뒤가 기준을 벗어난 문서다(멀어짐에도
든다). (문서, 기준) 쌍의 셈에서 `멀어짐 (깨짐 밖)` 은 깨짐을 뺀 멀어짐이다.

## 자체 점검 (머리에 수를 적는다 — 하나라도 어긋나면 멈춘다)

    ⓐ `q177_excess.prepare` 의 ① ② ③ ⑤ ⑥ ⑧
    ⓑ 추정기 둘의 `q177_excess` ⑨ ⑩ (`q180_resume.estimate`)
    ⓒ 추정기 둘 = 지금 제품 (`q180_resume.check_now` — 자식 과정)
    ⓓ 갈래마다 틈에 넣은 경계 수의 합 = 넣은 추정 경계의 수
    ⓔ 조건을 끈 이 도구의 셈 = `q180_resume.rule_out` — 쪽 수 · 넣은 경계 ·
       R · 틈마다 · 출력이 바뀌었나 · 표지 밖
    ⓕ `q140_jumps` 의 증인 셋
    ⓖ Q-180 문서별 표(`--q180`)와 같다 — 판정 · 다단 · 다단 캐시 · 표본 ·
       R_max · R_med · 우리 · (나) 둘 · (다)(나) 둘 · 기준 세 열
    ⓗ 경계를 하나도 넣지 않은 갈래의 출력 = 지금 출력 (규칙 없는 값 = 지금
       제품)
    ⓘ 갈래의 틈 = 조건 없음의 틈을 조건으로 거른 것 — (C) 는 r > 1 인 틈만 ·
       (D) 는 범위 안이면 그대로 · 밖이면 없음
"""

from __future__ import annotations

import collections
import importlib.util
import os
import subprocess
import sys

USAGE = ("사용법: q181_over.py --src <사본의 03_src> --tree <묶음 해시> "
         "--now-src <지금 제품 사본의 03_src> --now-tree <묶음 해시> "
         "--q180 <표> [-l <경로 목록 파일>]... [--lo <표>] [--word <표>] "
         "[--tsv <자리>] [<.docx 경로>]...")

VALUED = ("--src", "--tree", "--now-src", "--now-tree", "--lo", "--word",
          "--q180", "--tsv")
NEEDED = ("--src", "--tree", "--now-src", "--now-tree", "--q180")
HERE = os.path.dirname(os.path.realpath(__file__))


def _take(argv):
    """인자를 import 보다 먼저 꺼낸다 — ({옵션: 값}, 목록 파일 열, 경로 열)."""
    opts = {name: None for name in VALUED}
    lists, paths = [], []
    index = 1
    while index < len(argv):
        one = argv[index]
        if (one in opts or one == "-l") and index + 1 < len(argv):
            if one == "-l":
                lists.append(argv[index + 1])
            else:
                opts[one] = argv[index + 1]
            index += 2
            continue
        paths.append(one)
        index += 1
    if not all(opts[name] for name in NEEDED):
        raise SystemExit(USAGE)
    return opts, lists, paths


def _load(name: str, argv):
    """같은 자리의 도구 `name` 을 모듈로 올린다 — 그 도구가 `argv` 를 읽는다."""
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    # `dataclasses` 가 주석을 풀 때 `sys.modules` 에서 모듈을 찾는다
    sys.modules[name] = module
    saved = sys.argv
    sys.argv = argv
    try:
        spec.loader.exec_module(module)
    finally:
        sys.argv = saved
    return module


def _resume_argv(opts, lists, paths):
    """`q180_resume` 가 읽을 인자 — 그 도구가 모르는 옵션은 넘기지 않는다."""
    argv = [sys.argv[0]]
    for name in ("--src", "--tree", "--now-src", "--now-tree", "--lo",
                 "--word"):
        if opts[name]:
            argv.extend([name, opts[name]])
    for name in lists:
        argv.extend(["-l", name])
    return argv + list(paths)


OPTS, LISTS, ARGS = _take(sys.argv)
R = _load("q180_resume", _resume_argv(OPTS, LISTS, ARGS))
M = R.M
Q = R.Q

import word2md                                               # noqa: E402

REFS = M.REFS
RULES = ("(나)", "(다)(나)")
CONDS = ("조건 없음", "(C)", "(D)", "(C)+(D)")
COND_NAMES = {"조건 없음": "조건 없음 (Q-180)", "(C)": "(C) r > 1",
              "(D)": "(D) 다단 아님 · 표본 2 이상", "(C)+(D)": "(C)+(D)"}
# 조건 없음 갈래를 `q180_resume.rule_out` 과 견주는 열쇠 (자체 점검 ⓔ)
KEYS = ("pages", "added", "told", "placed", "changed", "outside")
# (문서, 기준) 쌍의 갈래 — 깨짐은 멀어짐에서 떼어 따로 센다
CATS = ("가까워짐", "그대로", "거리 같음", "멀어짐", "깨짐")
CAT_NAMES = {"가까워짐": "가까워짐", "그대로": "그대로", "거리 같음": "거리 같음",
             "멀어짐": "멀어짐 (깨짐 밖)", "깨짐": "깨짐"}
MOVES = (("조건 없음", "(C)"), ("조건 없음", "(D)"), ("(C)", "(C)+(D)"))
# 자체 점검마다 지난 수 — 머리에 적는다
PASSED = collections.Counter()


# ── 한 문서 ──────────────────────────────────────────────────────────────


def in_scope(row) -> bool:
    """적용 범위 (D) — 다단 문서가 아니고 한 쪽 구간 표본이 2 이상."""
    return not row["multi"] and row["samples"] >= 2


def variant_out(item, units, provenance, rule, cond, row, known, base):
    """갈래 하나 — 규칙 `rule` 에 조건 `cond` 를 붙여 추정기 둘 위에.

    `q180_resume.rule_out` 과 같은 셈에 (C) · (D) 만 더했다. 돌려주는 값의
    열쇠도 그것과 같다 (자체 점검 ⓔ).
    """
    kind, only_low = M.RULES[rule]
    over_only = cond in ("(C)", "(C)+(D)")
    scoped = cond in ("(D)", "(C)+(D)")
    tail = M.fill(units, item.tail_at) if item.ok else []
    extra, placed, told = [], [], None
    applies = (not (only_low and provenance != "cached_low")
               and not (scoped and not in_scope(row)))
    if applies:
        ratios = [M.ratio(units, gap) for gap in item.gaps if gap["one"]]
        if item.ok and ratios:
            told = max(ratios) if kind == "max" else M.median(ratios)
        if told is not None and told > 0:
            for number, gap in enumerate(item.gaps):
                if gap["region"] not in ("가", "나"):
                    continue
                height = M.ratio(units, gap)
                if over_only and not height > 1:
                    continue
                count = M.rule_count(kind, height, told)
                if not count:
                    continue
                extra.extend(M.place(units, dict(gap, height=height), count))
                got = R.content(item, units, gap)
                placed.append(dict(
                    number=number, first=gap["first"], last=gap["last"],
                    blocks=(units[gap["first"]].block,
                            units[gap["last"]].block),
                    region=gap["region"], start=gap["start"],
                    close=gap["close"], one=gap["one"], r=height,
                    count=count, content=got, kind=R.content_kind(got),
                    multi=R.multi_gap(item, units, gap)))
    added = len(extra)
    M.check(added == sum(one["count"] for one in placed),
            "ⓓ 틈마다 넣은 수 %s %s" % (rule, cond), item.path)
    PASSED["ⓓ"] += 1
    labels1 = M.assemble(item.doc, item.labels.bounds0, item.body, units,
                         extra + tail)[0]
    text = R.text_of(item, labels1, known)
    if not added:
        M.check(text == base, "ⓗ 넣지 않은 갈래 = 지금 출력 %s %s"
                % (rule, cond), item.path)
        PASSED["ⓗ"] += 1
    return dict(pages=M.top_page(text), added=added, told=told,
                placed=placed, changed=text != base,
                outside=(("같음", {}) if text == base
                         else M.off_marker(base, text)))


def check_filter(row, rule) -> None:
    """자체 점검 ⓘ — 갈래의 틈 = 조건 없음의 틈을 조건으로 거른 것."""
    whole = row["rules"][(rule, "조건 없음")]["placed"]
    over = [one for one in whole if one["r"] > 1]
    inside = in_scope(row)
    want = {"(C)": over, "(D)": whole if inside else [],
            "(C)+(D)": over if inside else []}
    for cond in CONDS[1:]:
        M.check(row["rules"][(rule, cond)]["placed"] == want[cond],
                "ⓘ %s %s 의 틈" % (rule, cond), row["path"])
        PASSED["ⓘ"] += 1


def measure(path: str, refs) -> dict:
    """한 문서의 셈. 원문 글자를 담지 않는다.

    추정기 둘의 값과 지문은 `q180_resume.measure` 와 같은 셈이다 — 자체 점검
    ⓒ 가 그 지문을 자식 과정의 것과 견준다.
    """
    item = M.prepare(path)
    known = [(item.labels.pages1, item.markdown)]
    units, tall, triple = R.estimate(item, R.TWO)
    PASSED["ⓑ"] += 1
    base = R.text_of(item, triple[0], known)
    provenance = triple[2].provenance
    ones = [gap for gap in item.gaps if gap["one"]]
    ratios = [M.ratio(units, gap) for gap in ones]
    region = [gap for gap in item.gaps if gap["region"] in ("가", "나")]
    row = dict(
        path=path, name=Q.short(path), old=M.top_page(item.markdown),
        now=M.top_page(base), p1=triple[2].pages, prov=provenance,
        ok=item.ok,
        multi=any(frame.columns >= 2 for frame in item.box.values()),
        multi_cache=any(
            (unit.cache or unit.cached_head)
            and item.box.get(unit.block, R.DEFAULT_FRAME).columns >= 2
            for unit in item.units),
        samples=len(ones),
        r_max=max(ratios) if ratios else None,
        r_med=M.median(ratios) if ratios else None,
        ones=[(value, gap["close_decl"]) for value, gap in zip(ratios, ones)],
        region_gaps=len(region),
        over=sum(1 for gap in region if M.ratio(units, gap) > 1),
        blocks=len(item.doc.body),
        fingerprint=(M.top_page(base), R._sha(base), R._sha(repr(tall)),
                     R._sha(repr((tuple(triple[0]), tuple(triple[1]),
                                  triple[2]))),
                     provenance),
        rules={})
    for rule in RULES:
        theirs = R.rule_out(item, units, provenance, rule, known, base)
        mine = variant_out(item, units, provenance, rule, "조건 없음", row,
                           known, base)
        M.check(all(theirs[key] == mine[key] for key in KEYS),
                "ⓔ 조건 없음 = q180_resume.rule_out %s" % rule, path)
        PASSED["ⓔ"] += 1
        row["rules"][(rule, "조건 없음")] = theirs
        for cond in CONDS[1:]:
            row["rules"][(rule, cond)] = variant_out(
                item, units, provenance, rule, cond, row, known, base)
        check_filter(row, rule)
    row["refs"] = {ref: refs[ref].get(path) for ref in REFS}
    return row


# ── 셈 ───────────────────────────────────────────────────────────────────


def pages_of(rule, cond):
    return lambda row: row["rules"][(rule, cond)]["pages"]


def category(before: int, after: int, value: int) -> str:
    """(문서, 기준) 쌍 하나의 갈래 — CATS 가운데 하나."""
    move = M.direction(before, after, value)
    if move == "멀어짐" and before == value:
        return "깨짐"
    return move


def far_pairs(rows, rule, cond):
    """갈래 하나에서 멀어진 (행, 기준, 뒤, 기준값, 깨짐인가)."""
    out = []
    for row in rows:
        after = row["rules"][(rule, cond)]["pages"]
        for ref in REFS:
            value = row["refs"][ref]
            if value is None:
                continue
            if M.direction(row["now"], after, value) == "멀어짐":
                out.append((row, ref, after, value, row["now"] == value))
    return out


def check_q180(rows):
    """자체 점검 ⓖ — Q-180 문서별 표와 같다. (줄, 없는 줄, 칸)."""
    table = M.load_q170(OPTS["--q180"])
    named = {row["name"]: row for row in rows}
    if len(named) != len(rows):
        raise SystemExit("ⓖ 이름이 겹치는 문서가 있다 — 이름 %d · 문서 %d"
                         % (len(named), len(rows)))
    lost = sum(1 for name in table if name not in named)
    cells = 0
    for row in rows:
        line = table.get(row["name"])
        if line is None:
            raise SystemExit("ⓖ Q-180 표에 없는 문서: %s" % row["name"])
        want = ([("판정", row["prov"]),
                 ("다단", "예" if row["multi"] else "-"),
                 ("다단 캐시", "예" if row["multi_cache"] else "-"),
                 ("표본", str(row["samples"])),
                 ("R_max", R._r(row["r_max"])),
                 ("R_med", R._r(row["r_med"])),
                 ("우리", str(row["now"]))]
                + [("%s 둘" % rule,
                    str(row["rules"][(rule, "조건 없음")]["pages"]))
                   for rule in RULES]
                + [(ref, "-" if row["refs"][ref] is None
                    else str(row["refs"][ref])) for ref in REFS])
        for column, value in want:
            if line.get(column) != value:
                raise SystemExit("ⓖ Q-180 표와 다르다: %s · %s (표 %s · 다시 "
                                 "낸 값 %s)" % (row["name"], column,
                                              line.get(column), value))
            cells += 1
    return len(table), lost, cells


# ── 결과 ─────────────────────────────────────────────────────────────────


def report_head(write, rows, witness, notes, info) -> None:
    write("# Q-181 — 쪽: 틈 추정에 \"추정 높이가 한 쪽을 넘는 틈에만\"(C) 을 "
          "붙여 다시 잰다 (측정 전용 · F-146)")
    write("")
    write("지금 제품 03_src 묶음 해시 %s · 셈의 사본 03_src 묶음 해시 %s "
          "(q180_resume.py · q177_excess.py 를 모듈로 불러 쓴다 — 고치지 "
          "않았다) · 도구 05_external/tools/q181_over.py · 문서 차례는 NFC "
          "경로 차례" % (info["now_tree"], Q.TREE))
    parts = ["--src <사본/03_src>", "--tree %s" % OPTS["--tree"],
             "--now-src <사본/03_src>", "--now-tree %s" % OPTS["--now-tree"],
             "-l <경로 목록>"]
    for name in ("--lo", "--word", "--q180"):
        if OPTS[name]:
            parts.append("%s %s" % (name, R._shown(OPTS[name])))
    if OPTS["--tsv"]:
        # 결과 자리는 카드가 정한다 — 쓴 자리에 따라 머리가 달라지지 않게
        parts.append("--tsv 05_external/results/Q181_report.tsv")
    write("명령 (저장소 뿌리에서): python3 -I -B 05_external/tools/"
          "q181_over.py %s > 05_external/results/Q181_report.txt"
          % " ".join(parts))
    write("  사본 = 묶음 해시가 위와 같은 커밋의 `git archive <커밋> 03_src` "
          "(--src 는 Q-177 의 제품 · --now-src 는 지금 제품) · 경로 목록 = "
          "`find 05_external/data 00_test -name '*.docx' ! -name '~$*' | "
          "LC_ALL=C sort`")
    write("목록 — 경로 %d · 지문 %s · 변환 %d (지금 제품 %d · 셈의 사본 %d) · "
          "실패 0 (실패하면 멈춘다)" % (
              len(R.ORDER), Q._print_of(R.ORDER), len(rows), info["same"],
              len(rows)))
    write("자체 점검 (어긋나면 멈춘다 — 여기까지 왔으면 모두 맞았다) — ⓐ 문서 "
          "%d / %d (블록 %d) · ⓑ (추정기 둘, 문서) %d · ⓒ 문서 %d / %d · "
          "ⓓ (갈래, 문서) %d · ⓔ (규칙, 문서) %d · ⓖ Q-180 표의 문서 %d (칸 "
          "%d) · ⓗ 경계를 넣지 않은 (갈래, 문서) %d · ⓘ (규칙, 조건, 문서) %d"
          % (len(rows), len(R.ORDER), sum(row["blocks"] for row in rows),
             PASSED["ⓑ"], info["same"], len(rows), PASSED["ⓓ"], PASSED["ⓔ"],
             len(rows), info["q180_cells"], PASSED["ⓗ"], PASSED["ⓘ"]))
    write("규칙 없는 값 = 지금 제품 — ⓒ: 셈의 사본에서 추정기 둘({(ㄴ) 세로 "
          "병합, (ㅇ) 쓸 폭 바닥})을 켠 블록 높이 열 · P₁ (쪽 라벨 · 경계 · 판정) "
          "· 출력 바이트 · 출력 쪽 수가 지금 제품 사본의 것과 문서마다 같다 — "
          "다른 문서 0 · ⓗ: 경계를 하나도 넣지 않은 갈래의 출력이 지금 출력과 "
          "바이트로 같다")
    write("ⓔ 조건 없음 = Q-180 의 규칙 — 이 도구의 셈에서 (C) · (D) 를 끈 값(쪽 "
          "수 · 넣은 경계 · R · 틈마다 · 출력이 바뀌었나 · 표지 밖)이 "
          "`q180_resume.rule_out` 의 값과 (규칙, 문서) 마다 같다")
    write("ⓖ Q-180 문서별 표 — %s (지문 %s) · 줄 %d · 이 목록에 없는 줄 %d — "
          "판정 · 다단 · 다단 캐시 · 표본 · R_max · R_med · 우리 · (나) 둘 · "
          "(다)(나) 둘 · 기준 세 열이 문서마다 같다"
          % (R._shown(OPTS["--q180"]), M._digest(OPTS["--q180"]),
             info["q180_rows"], info["q180_lost"]))
    odd = [row for row in rows if row["p1"] != row["now"]]
    write("지금 출력의 가장 큰 쪽이 P₁ 쪽 수와 다른 문서 %d%s (멈추지 않는다 — "
          "쪽 수는 출력에서 읽는다 · q180_resume 머리와 같다)" % (
              len(odd), "".join(" · %s (P₁ %d · 출력 %d · %s)" % (
                  row["name"], row["p1"], row["now"], row["prov"])
                  for row in odd)))
    for line in witness:
        write("ⓕ " + line)
    for line in notes:
        write("기준 " + line)
    write("")


def report_now(write, rows) -> None:
    write("## 0. 앞 — 지금 출력과 기준 (규칙 없음)")
    write("")
    write("| 기준 | 문서 | 우리 < 기준 | 같음 | 우리 > 기준 | ±1 안 | 차이 절댓값 합 |")
    write("|---|---:|---:|---:|---:|---:|---:|")
    for ref in REFS:
        got = R.pairs(rows, ref, lambda row: row["now"])
        write("| %s | %d | %d | %d | %d | %d | %d |" % (
            ref, len(got), sum(1 for b, _, r in got if b < r),
            sum(1 for b, _, r in got if b == r),
            sum(1 for b, _, r in got if b > r),
            sum(1 for b, _, r in got if abs(b - r) <= 1),
            sum(abs(b - r) for b, _, r in got)))
    write("")


def report_variants(write, rows) -> None:
    write("## 1. 갈래마다 세 기준 — 앞 = 지금 출력")
    write("")
    write("갈래 = 규칙 (나) · (다)(나) × 조건. `조건 없음 (Q-180)` 은 "
          "`q180_resume.rule_out` 의 값, `(C) r > 1` 은 추정 높이가 한 쪽을 "
          "넘는 틈에만, `(D) 다단 아님 · 표본 2 이상` 은 그런 문서에만, "
          "`(C)+(D)` 는 둘을 함께다. 추정기는 모두 추정기 둘(= 지금 제품 · "
          "ⓒ)이다.")
    write("")
    write("### 1-0. 요약 — 가까워짐/멀어짐 · 맞음 앞 → 뒤 · 깨짐 · 차이 절댓값 합 "
          "앞 → 뒤")
    write("")
    write(R.summary_head(rows, "규칙 | 조건"))
    write("| 규칙 없음 | - (지금 제품) | %s |" % R.summary(
        rows, lambda row: row["now"]))
    for rule in RULES:
        for cond in CONDS:
            write("| %s | %s | %s |" % (rule, COND_NAMES[cond], R.summary(
                rows, pages_of(rule, cond))))
    write("")
    for number, ref in enumerate(REFS, 1):
        write("### 1-%d. %s" % (number, ref))
        write("")
        write("| 규칙 | 조건 " + M.TALLY_HEAD)
        write("|---|---" + M.TALLY_RULE)
        write("| 규칙 없음 | - (지금 제품) | %s |" % M.tally_cells(
            R.pairs(rows, ref, lambda row: row["now"])))
        for rule in RULES:
            for cond in CONDS:
                write("| %s | %s | %s |" % (rule, COND_NAMES[cond],
                                            M.tally_cells(R.pairs(
                                                rows, ref,
                                                pages_of(rule, cond)))))
        write("")
    write("### 1-4. 갈래가 건 문서 · 넣은 경계")
    write("")
    inside = [row for row in rows if in_scope(row)]
    write("(D) 범위 안 문서 %d (기준 %s) · 범위 밖 %d (다단 문서 %d · 표본 2 "
          "미만 %d · 둘 다 %d)" % (
              len(inside), " · ".join(
                  "%s %d" % (ref, sum(1 for row in inside
                                      if row["refs"][ref] is not None))
                  for ref in REFS),
              len(rows) - len(inside), sum(1 for row in rows if row["multi"]),
              sum(1 for row in rows if row["samples"] < 2),
              sum(1 for row in rows if row["multi"] and row["samples"] < 2)))
    write("")
    write("`규칙이 걸린 문서` 는 R 이 있어 규칙이 틈을 본 문서((다) 는 "
          "`cached_low` 만 · (D) 는 범위 안만), `넣은 틈` 은 경계를 하나 이상 "
          "넣은 틈이다.")
    write("")
    write("| 규칙 | 조건 | 규칙이 걸린 문서 | 경계를 넣은 문서 | 넣은 틈 | 넣은 경계 | "
          "쪽 수가 바뀐 문서 |")
    write("|---|---|---:|---:|---:|---:|---:|")
    for rule in RULES:
        for cond in CONDS:
            got = [row["rules"][(rule, cond)] for row in rows]
            write("| %s | %s | %d | %d | %d | %d | %d |" % (
                rule, COND_NAMES[cond],
                sum(1 for one in got if one["told"] is not None),
                sum(1 for one in got if one["added"]),
                sum(len(one["placed"]) for one in got),
                sum(one["added"] for one in got),
                sum(1 for row in rows
                    if row["rules"][(rule, cond)]["pages"] != row["now"])))
    write("")


def report_pairs(write, rows) -> None:
    write("## 2. (문서, 기준) 쌍 — 갈래 셈 · 갈래 사이의 옮김")
    write("")
    write("쪽 수가 바뀐 문서의 (문서, 기준) 쌍을 갈래마다 센다(`q180_resume."
          "outcome_pairs` — Q-180 §2-5 의 분모와 같은 셈 · 깨짐은 멀어짐에도 "
          "든다).")
    write("")
    write("| 규칙 | 조건 | 깨짐 | 멀어짐 | 거리 같음 | 가까워짐 | 쪽 수가 바뀐 문서 |")
    write("|---|---|---:|---:|---:|---:|---:|")
    for rule in RULES:
        for cond in CONDS:
            moved = collections.Counter(
                move for _, _, move in R.outcome_pairs(rows, rule, cond))
            write("| %s | %s | %d | %d | %d | %d | %d |" % (
                rule, COND_NAMES[cond], moved["깨짐"], moved["멀어짐"],
                moved["거리 같음"], moved["가까워짐"],
                sum(1 for row in rows
                    if row["rules"][(rule, cond)]["pages"] != row["now"])))
    write("")
    write("갈래 사이의 옮김 — 기준이 있는 (문서, 기준) 쌍 전부를 앞 갈래의 "
          "갈래(줄) × 뒤 갈래의 갈래(칸)로 센다. 갈래는 지금 출력에 대한 것이다. "
          "`쪽 수 같음` 은 두 갈래의 쪽 수가 같은 쌍이다.")
    write("")
    for rule in RULES:
        for first, second in MOVES:
            table = collections.Counter()
            same = 0
            for row in rows:
                one_after = row["rules"][(rule, first)]["pages"]
                two_after = row["rules"][(rule, second)]["pages"]
                for ref in REFS:
                    value = row["refs"][ref]
                    if value is None:
                        continue
                    table[(category(row["now"], one_after, value),
                           category(row["now"], two_after, value))] += 1
                    same += one_after == two_after
            write("#### %s — %s → %s (쌍 %d · 쪽 수 같음 %d)" % (
                rule, COND_NAMES[first], COND_NAMES[second],
                sum(table.values()), same))
            write("")
            write("| 앞 \\ 뒤 | %s | 합 |" % " | ".join(
                CAT_NAMES[cat] for cat in CATS))
            write("|---|%s---:|" % ("---:|" * len(CATS)))
            for one in CATS:
                write("| %s | %s | %d |" % (
                    CAT_NAMES[one], " | ".join(
                        str(table[(one, two)]) for two in CATS),
                    sum(table[(one, two)] for two in CATS)))
            write("| 합 | %s | %d |" % (" | ".join(
                str(sum(table[(one, two)] for one in CATS)) for two in CATS),
                sum(table.values())))
            write("")


def _refs_line(row) -> str:
    return " · ".join("%s %s" % (ref, "-" if row["refs"][ref] is None
                                 else row["refs"][ref]) for ref in REFS)


def report_far(write, rows) -> None:
    write("## 3. 깨짐 · 멀어짐 — 갈래마다 목록과 문서마다 까닭")
    write("")
    write("### 3-1. 갈래마다 멀어진 (문서, 기준)")
    write("")
    write("`앞 → 뒤 (기준 n)` · 깨짐이면 `깨짐` 을 붙인다.")
    write("")
    for rule in RULES:
        for cond in CONDS:
            far = far_pairs(rows, rule, cond)
            write("- %s %s — 멀어짐 (문서, 기준) %d · 그 가운데 깨짐 %d · "
                  "문서 %d" % (rule, COND_NAMES[cond], len(far),
                              sum(1 for one in far if one[4]),
                              len({one[0]["name"] for one in far})))
            for row, ref, after, value, broke in far:
                write("  - %s — %s %d → %d (기준 %d)%s" % (
                    row["name"], ref, row["now"], after, value,
                    " · 깨짐" if broke else ""))
    write("")
    names = []
    for rule in RULES:
        for cond in CONDS:
            for row, _, _, _, _ in far_pairs(rows, rule, cond):
                if row["name"] not in names:
                    names.append(row["name"])
    docs = [row for row in rows if row["name"] in names]
    write("### 3-2. 문서마다 — 어느 갈래에서든 멀어진 문서 %d" % len(docs))
    write("")
    write("문서마다 규칙 (나) 가 조건 없이 경계를 넣은 틈을 **모두** 적고(R 은 "
          "추정기 둘의 한 쪽 구간 r 의 중위 · (다)(나) 는 `cached_low` 문서에서 "
          "같은 틈이다), 그 틈이 (C) 에 남는가를 붙인다. 쪽 수는 넣은 경계의 "
          "합이라 어느 틈이 멀게 했는지는 가르지 않는다. `갈래` 줄은 그 문서가 "
          "멀어진 갈래와 기준이다.")
    write("")
    for row in docs:
        write("- %s — 판정 %s · 다단 %s · 다단 캐시 %s · (D) 범위 %s · R_med %s"
              " · r > 1 인 틈 %d / 구역 (가)(나) 의 틈 %d" % (
                  row["name"], row["prov"], "예" if row["multi"] else "아니오",
                  "예" if row["multi_cache"] else "아니오",
                  "안" if in_scope(row) else "밖", R._r(row["r_med"]),
                  row["over"], row["region_gaps"]))
        write("  - " + R.sample_line(row))
        write("  - 쪽 수 — 우리 %d · %s · 기준 %s" % (
            row["now"], " · ".join(
                "%s %s" % (rule, " / ".join(
                    "%s %d" % (cond, row["rules"][(rule, cond)]["pages"])
                    for cond in CONDS)) for rule in RULES),
            _refs_line(row)))
        marks = []
        for rule in RULES:
            for cond in CONDS:
                for one, ref, _, _, broke in far_pairs([row], rule, cond):
                    marks.append("%s %s %s%s" % (rule, cond, ref,
                                                 " 깨짐" if broke else ""))
        write("  - 갈래 — " + " · ".join(marks))
        for item in row["rules"][("(나)", "조건 없음")]["placed"]:
            write("  - %s · (C) 에서 %s" % (
                R.gap_line(item),
                "남는다 (r > 1)" if item["r"] > 1 else "빠진다 (r ≤ 1)"))
    write("")


def report_outside(write, rows) -> None:
    write("## 4. 표지 밖 출력 — 바뀌는 것은 쪽 표지 줄뿐이어야 한다")
    write("")
    write("갈래의 출력을 **지금 출력**과 견준다. `표지 줄뿐` 은 표지 두 꼴의 줄을 "
          "빼고 이어진 빈 줄을 하나로 접으면 같은 문서(`q177_excess.off_marker`), "
          "`표지 + 빈 줄` 은 그래도 빈 줄의 자리가 다른 문서다.")
    write("")
    write("| 규칙 | 조건 | 꼬리 앞에 넣은 경계 | 쪽 수가 바뀐 문서 | 출력이 바뀐 "
          "문서 | 표지 줄뿐 | 표지 + 빈 줄 | 그 밖의 줄도 | 그 밖 줄의 꼴 |")
    write("|---|---|---:|---:|---:|---:|---:|---:|---|")
    odd = []
    for rule in RULES:
        for cond in CONDS:
            write("| %s | %s | %d | %d | %s |" % (
                rule, COND_NAMES[cond],
                sum(row["rules"][(rule, cond)]["added"] for row in rows),
                sum(1 for row in rows
                    if row["rules"][(rule, cond)]["pages"] != row["now"]),
                R.outside_cells(rows, lambda row, rule=rule, cond=cond: (
                    row["rules"][(rule, cond)]["changed"],
                    row["rules"][(rule, cond)]["outside"]))))
            odd.extend("%s %s %s (%s)" % (
                row["name"], rule, cond,
                row["rules"][(rule, cond)]["outside"][0])
                for row in rows
                if row["rules"][(rule, cond)]["changed"]
                and row["rules"][(rule, cond)]["outside"][0] != "같음")
    write("")
    write("표지 밖이 다른 (문서, 규칙, 조건) %d%s" % (
        len(odd), "".join(" · " + one for one in odd)))
    write("")


DOC_HEAD = (["문서", "판정", "다단", "다단 캐시", "표본", "R_med", "(D) 범위",
             "r > 1 인 틈", "구역 (가)(나) 의 틈", "우리"]
            + ["%s %s" % (rule, cond) for rule in RULES for cond in CONDS]
            + list(REFS))


def doc_cells(row):
    return ([row["name"], row["prov"], "예" if row["multi"] else "-",
             "예" if row["multi_cache"] else "-", str(row["samples"]),
             R._r(row["r_med"]), "안" if in_scope(row) else "밖",
             str(row["over"]), str(row["region_gaps"]), str(row["now"])]
            + [str(row["rules"][(rule, cond)]["pages"])
               for rule in RULES for cond in CONDS]
            + [str(row["refs"][ref]) if row["refs"][ref] is not None
               else "-" for ref in REFS])


def report_docs(write, rows) -> None:
    moved = [row for row in rows
             if any(got["pages"] != row["now"]
                    for got in row["rules"].values())]
    write("## 5. 갈래가 쪽 수를 바꾸는 문서 — 전부 (%d)" % len(moved))
    write("")
    write("`우리` 는 지금 출력, R_med 는 추정기 둘의 한 쪽 구간 r 의 중위, "
          "`r > 1 인 틈` 은 구역 (가) · (나) 의 틈 가운데 추정 높이가 한 쪽을 "
          "넘는 틈이다.")
    write("")
    write("| %s |" % " | ".join(DOC_HEAD))
    write("|---|---|---|---|---:|---:|---|---:|---:|---:|%s" % (
        "---:|" * (len(DOC_HEAD) - 10)))
    for row in moved:
        write("| %s |" % " | ".join(doc_cells(row)))
    write("")


def write_docs(name: str, rows) -> None:
    """문서별 표 — 모든 문서. 탭으로 가른다."""
    lines = ["\t".join(DOC_HEAD)]
    lines.extend("\t".join(doc_cells(row)) for row in rows)
    with open(name, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


# ── 차례 ─────────────────────────────────────────────────────────────────


def main() -> int:
    if not R.ORDER:
        raise SystemExit(USAGE)
    now_tree = Q.tree_hash(os.path.realpath(OPTS["--now-src"]))
    if not now_tree.startswith(OPTS["--now-tree"].lower()):
        raise SystemExit("--now-src 의 묶음 해시 %s 가 --now-tree %s 와 다르다"
                         % (now_tree, OPTS["--now-tree"]))
    sys.stderr.write("셈의 사본 03_src 묶음 해시 %s · 자리 %s · "
                     "word2md.__file__ %r · word2md.__path__ %s · "
                     "heights.__file__ %s\n"
                     % (Q.TREE, Q.SRC, word2md.__file__,
                        list(word2md.__path__), M.heights.__file__))
    command = [sys.executable, "-I", "-B",
               os.path.join(HERE, "q180_resume.py"), "--side", "now",
               "--src", OPTS["--now-src"], "--tree", OPTS["--now-tree"]]
    for name in LISTS:
        command.extend(["-l", name])
    command.extend(ARGS)
    child = subprocess.Popen(command, stdout=subprocess.PIPE)
    try:
        witness = Q.witnesses()
        refs, notes = R.load_refs()
        rows = []
        for path in R.ORDER:
            try:
                rows.append(measure(path, refs))
            except M.Mismatch as exc:
                raise SystemExit("자체 점검이 어긋났다: %s" % exc)
            except Exception:
                sys.stderr.write("멈춤 — %s 에서 예외\n" % Q.short(path))
                raise
        sys.stderr.write("셈 끝 · 문서 %d · 지금 제품 쪽을 기다린다\n"
                         % len(rows))
        out, _ = child.communicate()
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
    if child.returncode:
        raise SystemExit("지금 제품 쪽 자식 과정이 끝값 %d 로 멈췄다"
                         % child.returncode)
    same = R.check_now(rows, out.decode("utf-8"))
    total, lost, cells = check_q180(rows)
    info = dict(now_tree=now_tree, same=same, q180_rows=total,
                q180_lost=lost, q180_cells=cells)
    lines = []
    write = lines.append
    report_head(write, rows, witness, notes, info)
    report_now(write, rows)
    report_variants(write, rows)
    report_pairs(write, rows)
    report_far(write, rows)
    report_outside(write, rows)
    report_docs(write, rows)
    if OPTS["--tsv"]:
        write_docs(OPTS["--tsv"], rows)
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
