# -*- coding: utf-8 -*-
"""Q-180 — 쪽: 틈 추정(F-146) 재개 측정 — 지금 제품에서 다시 잰다. 측정 전용.

    python3 -I -B 05_external/tools/q180_resume.py \\
        --src <Q-177 제품 사본의 03_src> --tree <묶음 해시> \\
        --now-src <지금 제품 사본의 03_src> --now-tree <묶음 해시> \\
        -l <경로 목록 파일> --lo <LibreOffice 쪽 수 표> --word <Word 실측 표> \\
        --q177 <Q-177 문서별 표> [--tsv <문서별 표를 쓸 자리>] > <결과 .txt>

제품 · 검사기 · 정답지 · 기록 문서를 바꾸지 않는다. 결과는 표준출력에 쓰고
끝값은 0 이다. 끝값 1 은 아래 "스스로 멈춘다" 의 자리뿐이다.

## 원문 글자를 찍지 않는다

찍는 것은 경로 · 블록 번호 · 단위 번호 · 쪽 수 · 높이 비 · 경계 수 · 갈래
이름뿐이다. 문서 이름은 `q140_jumps.short` 를 따른다(받은 코퍼스는 해시 앞 16
글자). 출력이 표지 밖에서 바뀐 줄은 줄의 꼴과 수만 적는다.

## 사본 둘 — 셈은 Q-177 의 도구로, 대조는 지금 제품으로

`q177_excess.py` 를 **모듈로 불러 쓴다**(고치지 않는다). 그 도구의 셈(신호
복제 · 단위 · 틈 · 꼬리 채우기 · 끼우기 · 여유 규칙)은 Q-177 의 제품
(`--src` · `--tree`)에서만 돈다 — 지금 제품은 표 높이를 행으로 내지 않아 가른
표의 행 높이를 읽을 길이 없고, 그 도구의 추정기 복제에는 쓸 폭 바닥(Q-178)과
세로 병합(Q-179)이 갈래 (ㅇ) · (ㄴ) 으로만 있다. 그래서 그 사본 위에서 갈래
**{ㄴ, ㅇ} 만 켠 추정기**를 지금 제품의 추정기로 쓴다.

그것이 지금 제품과 같은지는 **지금 제품의 사본**(`--now-src` · `--now-tree`)을
자식 과정으로 따로 돌려 문서마다 본다 — 블록 높이 열 · P₁ (쪽 라벨 · 경계 ·
판정) · 출력 바이트 · 출력 쪽 수. 한 문서라도 다르면 멈춘다(카드 관문 "규칙
없는 값 = 지금 제품"). 자식 과정도 `q140_jumps.py` 로 사본을 확인한다(저장소
밖인가 · 다시 센 묶음 해시가 `--now-tree` 로 시작하는가 · `word2md` 가 사본에서
왔는가). 두 사본의 묶음 해시 · `word2md.__file__` · `word2md.__path__`(이름공간
꾸러미라 `__file__` 이 `None` 이다) · 자리는 표준오류로 찍고 결과 파일에는 묶음
해시만 적는다.

## 낱말 — `q170_margin.py` · `q177_excess.py` 와 같다

    경계 · 캐시 경계 · 단위 · 틈 · 한 쪽 구간 · 구역 (가)(나)(다)
                그 도구들의 머리말 그대로다. 경계 원천은 `Boundary.sources` 의
                조각으로만 가른다 (D-88)
    추정기 둘   갈래 {(ㄴ) 세로 병합, (ㅇ) 쓸 폭 바닥} — 지금 제품과 같다(위)
    추정기 넷   갈래 {(ㄴ), (ㅇ), (ㅈ) 문맥 간격, (ㅊ) 글상자 블록} — Q-177 §4 의
                "바로잡은 추정기". 둘 대 넷의 차이가 (ㅈ) · (ㅊ) 의 몫이다
    규칙        Q-170 의 (가) · (나) · (다)(가) · (다)(나) — `q177_excess.
                rule_extra` 그대로. R 은 그 추정기의 한 쪽 구간 r 의 최대(가) ·
                중위(나)이고, (다) 는 그 추정기의 판정이 `cached_low` 인 문서만
    앞          지금 출력의 쪽 수 — 출력 표지(두 꼴)가 보인 가장 큰 쪽
    깨짐        지금 우리 = 기준인데 규칙 뒤가 기준을 벗어난 문서
    표본 수     그 문서의 한 쪽 구간 수. 구간의 자리는 P₀ 만으로 정해지므로
                추정기와 무관하다 (`q177_excess` 자체 점검 ⑩)
    다단 문서   단 수가 2 이상인 절에 블록이 하나라도 든 문서(`q177_excess` 의
                `multi` 와 같은 눈). **다단 캐시 문서**는 그 가운데 단 수 2
                이상인 절의 단위에 캐시 경계가 실린 문서다 (F-145 의 자리)
    틈의 내용   틈의 단위를 넷으로 센다 — 가른 표의 행 · 통째 표 · 문단 · 그
                밖(블록 `Sdt`). 갈래는 `행만` · `통째 표만` · `문단만` · `섞임`
                (`Sdt` 만인 틈은 `섞임` 에 넣지 않고 `그 밖만`)
    틈의 다단   틈의 단위 가운데 하나라도 단 수 2 이상인 절의 블록이다

## 셈 — 카드 잴 것 1 ~ 4

    1  규칙마다 세 기준(`Pages` · LibreOffice · Word 실측) 양방향 — 추정기 둘
       과 넷. 같은 표에 Q-177 §4 의 넷 줄을 그 문서별 표(`--q177`)에서 다시
       센 값으로 옮긴다(앞 = 그 표의 `우리` · Q-177 의 제품)
    2  깨짐마다 그 문서에 규칙이 경계를 넣은 틈 전부 — 구역 · 연 것 · 닫은 것 ·
       한 쪽 구간인가 · r · R · 넣은 경계 수 · 내용 · 다단 — 와 그 문서의 표본
       (끝 경계에 선언이 함께인 수 · 그것을 뺀 R). 한 문서의 쪽 수는 넣은
       경계의 합이라 어느 틈이 깼는지는 가르지 않는다. 고정 수 없는 조건마다
       그 조건을 만족하는 틈이 깨짐 · 멀어짐 · 거리 같음 · 가까워짐의 (문서,
       기준) 에서 몇인지 센다 — **셈만 하고 규칙에 넣지 않는다**
    3  다단 문서 · 다단 캐시 문서를 뺀 세 기준과 그것만 · 표본 수 0 · 1 · 2
       이상 묶음마다 · 두 조건을 함께(다단 아님 · 표본 2 이상)와 그 밖
    4  규칙의 출력을 지금 출력과 견준다 — 표지 줄(두 꼴)을 빼고 이어진 빈 줄을
       하나로 접으면 같은가(`q177_excess.off_marker`)

## 자체 점검 (머리에 수를 적는다 — 하나라도 어긋나면 멈춘다)

    ⓐ `q177_excess.prepare` 의 ① ② ③ ⑤ ⑥ ⑧ — 그 도구의 사슬 · 신호 복제 ·
       꼬리 채우기 · 단위 · 끼운 추정기가 Q-177 의 제품과 같다
    ⓑ 추정기 둘 · 넷 마다 `q177_excess` 의 ⑨ ⑩ — 제품 `refine` 을 그
       추정기로 부른 값 = 이 셈이 같은 추정기의 단위로 꼬리만 채워 끼운 값 ·
       단위 자리는 그대로
    ⓒ 추정기 둘 = 지금 제품 — 블록 높이 열 · P₁ (쪽 라벨 · 경계 · 판정) ·
       출력 바이트 · 출력 쪽 수. 자식 과정은 이 도구를 `--side now` 로 다시
       부른 것이다(안에서만 쓴다)
    ⓓ 규칙이 틈마다 넣은 경계 수의 합 = `q177_excess.rule_extra` 의 수
    ⓔ Q-177 문서별 표와 같다 — 그 표의 `우리`(Q-177 의 제품 출력) · `원인
       갈래 모두`(넷의 규칙 없음) · 규칙마다 `바로잡음`(넷의 규칙) 쪽 수 · 기준
       세 열
    ⓕ `q140_jumps` 의 증인 셋
"""

from __future__ import annotations

import collections
import hashlib
import importlib.util
import os
import subprocess
import sys
import unicodedata

USAGE = ("사용법: q180_resume.py --src <사본의 03_src> --tree <묶음 해시> "
         "--now-src <지금 제품 사본의 03_src> --now-tree <묶음 해시> "
         "[-l <경로 목록 파일>]... [--lo <표>] [--word <표>] [--q177 <표>] "
         "[--tsv <자리>] [<.docx 경로>]...")

VALUED = ("--src", "--tree", "--now-src", "--now-tree", "--lo", "--word",
          "--q177", "--tsv", "--side")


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
    if not opts["--src"] or not opts["--tree"]:
        raise SystemExit(USAGE)
    if opts["--side"] is None and not (opts["--now-src"]
                                       and opts["--now-tree"]):
        raise SystemExit(USAGE)
    return opts, lists, paths


def _read_lists(lists, paths):
    out = list(paths)
    for name in lists:
        with open(name, encoding="utf-8") as handle:
            out.extend(line.rstrip("\n") for line in handle if line.strip())
    return out


def _load(name: str, argv):
    """같은 자리의 도구 `name` 을 모듈로 올린다 — 그 도구가 `argv` 를 읽는다."""
    here = os.path.dirname(os.path.realpath(__file__))
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(here, name + ".py"))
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


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


OPTS, LISTS, ARGS = _take(sys.argv)
PATHS = _read_lists(LISTS, ARGS)
ORDER = sorted(PATHS, key=lambda path: _nfc(path).encode("utf-8"))


# ── 자식 과정 — 지금 제품의 사본 (자체 점검 ⓒ 의 한쪽) ──────────────────────


def now_side() -> int:
    """지금 제품 사본에서 문서마다 (경로, 쪽 수, 출력 · 높이 · P₁ 의 해시, 판정)."""
    q140 = _load("q140_jumps", [sys.argv[0], "--src", OPTS["--src"],
                                "--tree", OPTS["--tree"]])
    import word2md                                           # noqa: E402
    from word2md import parse                                # noqa: E402
    from word2md.__main__ import convert                     # noqa: E402
    from word2md.dla import heights                          # noqa: E402
    sys.stderr.write("지금 제품 사본 03_src 묶음 해시 %s · 자리 %s · "
                     "word2md.__file__ %r · word2md.__path__ %s · "
                     "heights.__file__ %s\n"
                     % (q140.TREE, q140.SRC, word2md.__file__,
                        list(word2md.__path__), heights.__file__))
    lines = []
    for path in ORDER:
        doc = parse.parse(path)
        labels, markdown = q140.chain(
            doc, lambda target, src=path: parse.part(src, target))
        if convert(path)[0] != markdown:
            raise SystemExit("지금 제품 — 사슬이 convert 와 다르다: %s"
                             % q140.short(path))
        scale = heights.Scale(stat=labels.stats,
                              default_size=doc.default_size)
        tall = heights.heights(doc, scale)
        triple = (tuple(labels.pages1), tuple(labels.bounds1),
                  labels.verdict)
        marks, _ = q140.markers(markdown)
        top = max((last for _, last, _ in marks), default=1)
        lines.append("\t".join((_nfc(path), str(top), _sha(markdown),
                                _sha(repr(tall)), _sha(repr(triple)),
                                labels.verdict.provenance)))
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if OPTS["--side"] == "now":
    sys.exit(now_side())
if OPTS["--side"] is not None:
    raise SystemExit(USAGE)

M = _load("q177_excess", [sys.argv[0], "--src", OPTS["--src"],
                          "--tree", OPTS["--tree"]])
Q = M.Q

import word2md                                               # noqa: E402

TWO = ("ㄴ", "ㅇ")
FOUR = ("ㄴ", "ㅇ", "ㅈ", "ㅊ")
ESTIMATORS = (("둘", TWO), ("넷", FOUR))
RULES = tuple(M.RULES)
REFS = M.REFS
CONTENT = ("행", "표", "문단", "그 밖")
# 절 기하가 없는 블록의 틀 — `q177_excess.units_of` 와 같은 기본값
DEFAULT_FRAME = M.heights.Frame(height=1, width=1)


# ── 한 문서 ──────────────────────────────────────────────────────────────


def estimate(item, fixes):
    """갈래 묶음을 켠 추정기 — (단위 열, 블록 높이 열, refine 의 세 값).

    `q177_excess.corrected` 와 같은 점검(⑨ ⑩)을 하고 출력은 만들지 않는다.
    """
    units = M.units_with(item, fixes)
    with M.installed(fixes, item.flags):
        tall = M.heights.heights(item.doc, item.scale)
        triple = M.pages.refine(item.doc, item.labels.bounds0, item.scale)
    mine = M.assemble(item.doc, item.labels.bounds0, item.body, units,
                      M.fill(units, item.tail_at) if item.ok else [])
    M.check(mine == (triple[0], triple[1]), "⑨ 갈래를 켠 refine", item.path)
    return units, tall, triple


def text_of(item, labels1, known):
    """쪽 라벨 `labels1` 의 출력 — 이미 낸 것은 다시 내지 않는다."""
    for labels, text in known:
        if labels == labels1:
            return text
    text = M.emitted(item.doc, item.labels, labels1, item.read)
    known.append((labels1, text))
    return text


def content(item, units, gap) -> dict:
    """틈의 단위를 넷으로 센다 — 행 · 표 · 문단 · 그 밖."""
    out = collections.Counter()
    for unit in units[gap["first"]:gap["last"] + 1]:
        if unit.row is not None:
            out["행"] += 1
        elif unit.table:
            out["표"] += 1
        elif isinstance(item.doc.body[unit.block], M.ir0.Paragraph):
            out["문단"] += 1
        else:
            out["그 밖"] += 1
    return out


def content_kind(count) -> str:
    total = sum(count.values())
    for name, label in (("행", "행만"), ("표", "통째 표만"),
                        ("문단", "문단만"), ("그 밖", "그 밖만")):
        if count[name] == total:
            return label
    return "섞임"


def multi_gap(item, units, gap) -> bool:
    return any(item.box.get(unit.block, DEFAULT_FRAME).columns >= 2
               for unit in units[gap["first"]:gap["last"] + 1])


def rule_out(item, units, provenance, rule, known, base):
    """규칙 하나를 그 추정기 위에 — 쪽 수 · 넣은 경계 · 틈마다 · 표지 밖."""
    kind, only_low = M.RULES[rule]
    placed = []
    told = None
    if only_low and provenance != "cached_low":
        extra = M.fill(units, item.tail_at) if item.ok else []
        added = 0
    else:
        extra, added = M.rule_extra(item, units, kind)
        ratios = [M.ratio(units, gap) for gap in item.gaps if gap["one"]]
        if item.ok and ratios:
            told = max(ratios) if kind == "max" else M.median(ratios)
        if told is not None and told > 0:
            for number, gap in enumerate(item.gaps):
                if gap["region"] not in ("가", "나"):
                    continue
                height = M.ratio(units, gap)
                count = M.rule_count(kind, height, told)
                if count:
                    got = content(item, units, gap)
                    placed.append(dict(
                        number=number, first=gap["first"], last=gap["last"],
                        blocks=(units[gap["first"]].block,
                                units[gap["last"]].block),
                        region=gap["region"], start=gap["start"],
                        close=gap["close"], one=gap["one"], r=height,
                        count=count, content=got, kind=content_kind(got),
                        multi=multi_gap(item, units, gap)))
    M.check(added == sum(one["count"] for one in placed), "ⓓ 틈마다 넣은 수",
            item.path)
    labels1 = M.assemble(item.doc, item.labels.bounds0, item.body, units,
                         extra)[0]
    text = text_of(item, labels1, known)
    return dict(pages=M.top_page(text), added=added, told=told,
                placed=placed, changed=text != base,
                outside=(("같음", {}) if text == base
                         else M.off_marker(base, text)))


def measure(path: str, refs) -> dict:
    """한 문서의 셈. 원문 글자를 담지 않는다."""
    item = M.prepare(path)
    known = [(item.labels.pages1, item.markdown)]
    got = {}
    for label, fixes in ESTIMATORS:
        units, tall, triple = estimate(item, fixes)
        text = text_of(item, triple[0], known)
        got[label] = dict(units=units, tall=tall, triple=triple, text=text,
                          pages=M.top_page(text),
                          provenance=triple[2].provenance)
    base = got["둘"]["text"]
    ones = [gap for gap in item.gaps if gap["one"]]
    ratios = [M.ratio(got["둘"]["units"], gap) for gap in ones]
    multi_cache = any(
        (unit.cache or unit.cached_head)
        and item.box.get(unit.block, DEFAULT_FRAME).columns >= 2
        for unit in item.units)
    row = dict(
        path=path, name=Q.short(path), old=M.top_page(item.markdown),
        now=got["둘"]["pages"], four=got["넷"]["pages"],
        p1=got["둘"]["triple"][2].pages,
        prov=got["둘"]["provenance"], prov4=got["넷"]["provenance"],
        cached=M.pages._has_cache(item.labels.bounds0), ok=item.ok,
        multi=any(frame.columns >= 2 for frame in item.box.values()),
        multi_cache=multi_cache, samples=len(ones),
        r_max=max(ratios) if ratios else None,
        r_med=M.median(ratios) if ratios else None,
        ones=[(value, gap["close_decl"]) for value, gap in zip(ratios, ones)],
        blocks=len(item.doc.body),
        fingerprint=(got["둘"]["pages"], _sha(base),
                     _sha(repr(got["둘"]["tall"])),
                     _sha(repr((tuple(got["둘"]["triple"][0]),
                                tuple(got["둘"]["triple"][1]),
                                got["둘"]["triple"][2]))),
                     got["둘"]["provenance"]),
        four_changed=got["넷"]["text"] != base,
        four_outside=(("같음", {}) if got["넷"]["text"] == base
                      else M.off_marker(base, got["넷"]["text"])),
        rules={})
    for rule in RULES:
        for label, _ in ESTIMATORS:
            row["rules"][(rule, label)] = rule_out(
                item, got[label]["units"], got[label]["provenance"], rule,
                known, base)
    row["refs"] = {ref: refs[ref].get(path) for ref in REFS}
    return row


# ── 기준 · 셈 ────────────────────────────────────────────────────────────


def load_refs():
    """세 기준 — {기준: {경로: 쪽 수}} 와 머리에 적을 줄."""
    refs = {name: {} for name in REFS}
    reasons = collections.Counter()
    for path in ORDER:
        value, reason = Q.app_pages(path)
        reasons[reason] += 1
        if value is not None:
            refs["Pages"][path] = value
    notes = ["Pages — 값이 있는 문서 %d / %d (app 없음 %d · 원소 없음 %d · 읽을 수 "
             "없음 %d · 정수 아님 %d · 값이 0 인 문서 %d)"
             % (len(refs["Pages"]), len(ORDER), reasons["app 없음"],
                reasons["원소 없음"], reasons["읽을 수 없음"],
                reasons["정수 아님"],
                sum(1 for value in refs["Pages"].values() if not value))]
    if OPTS["--lo"]:
        refs["LibreOffice"], _, total, lost = M.load_lo(OPTS["--lo"], ORDER)
        notes.append("LibreOffice — 표 %s (지문 %s) · 줄 %d · 목록에 없는 줄 %d"
                     % (os.path.basename(OPTS["--lo"]),
                        M._digest(OPTS["--lo"]), total, lost))
    if OPTS["--word"]:
        refs["Word 실측"], _, total, odd, lost = M.load_word(OPTS["--word"],
                                                           ORDER)
        notes.append("Word 실측 — 표 %s (지문 %s) · 줄 %d · 목록에 없는 줄 %d · "
                     "정수가 아닌 줄 %d · 쓴 문서 %d"
                     % (os.path.basename(OPTS["--word"]),
                        M._digest(OPTS["--word"]), total, lost, odd,
                        len(refs["Word 실측"])))
    return refs, notes


def pairs(rows, ref, after, before=None):
    """(앞, 뒤, 기준) 열 — 앞을 주지 않으면 지금 출력이다."""
    return [(row["now"] if before is None else before(row), after(row),
             row["refs"][ref]) for row in rows
            if row["refs"][ref] is not None]


def summary(rows, after, before=None) -> str:
    """기준마다 가/멀 · 맞음 앞 → 뒤 · 깨짐 · 차이 합 앞 → 뒤."""
    cells = []
    for ref in REFS:
        _, moves, hit0, hit1, broke, _, _, sum0, sum1, _, _ = M.tally(
            pairs(rows, ref, after, before))
        cells.append("%d/%d | %d → %d | %d | %d → %d" % (
            moves["가까워짐"], moves["멀어짐"], hit0, hit1, broke, sum0,
            sum1))
    return " | ".join(cells)


def summary_head(rows, first: str, counted: bool = True) -> str:
    """요약 표의 머리. `counted` 면 기준마다 그 기준이 있는 문서 수를 붙인다."""
    return "| %s | %s |\n|%s%s" % (
        first, " | ".join("%s%s 가/멀 | 맞음 | 깨짐 | 차이 합" % (
            ref, " (%d)" % sum(1 for row in rows
                               if row["refs"][ref] is not None)
            if counted else "") for ref in REFS),
        "---|" * first.count("|") + "---|",
        "---|---|---:|---|" * len(REFS))


def rule_pages(rule, label):
    return lambda row: row["rules"][(rule, label)]["pages"]


def broken(rows, rule, label):
    """규칙이 깬 문서 — [(행, [(기준, 앞, 뒤, 기준값)])]."""
    out = []
    for row in rows:
        after = row["rules"][(rule, label)]["pages"]
        refs = [(ref, row["now"], after, row["refs"][ref]) for ref in REFS
                if row["refs"][ref] is not None
                and row["now"] == row["refs"][ref] != after]
        if refs:
            out.append((row, refs))
    return out


def _r(value) -> str:
    return "-" if value is None else "%.3f" % float(value)


def gap_line(item) -> str:
    """규칙이 경계를 넣은 틈 하나 — 원문 글자 없이."""
    count = item["content"]
    return ("틈 #%d · 구역 %s · 단위 %d–%d (body[%d]–body[%d]) · %s → %s · "
            "한 쪽 구간 %s · r %s · 넣은 경계 %d · 내용 %s (%s) · 다단 %s" % (
                item["number"], item["region"], item["first"], item["last"],
                item["blocks"][0], item["blocks"][1], item["start"],
                item["close"], "예" if item["one"] else "아니오",
                _r(item["r"]), item["count"],
                " · ".join("%s %d" % (name, count[name])
                           for name in CONTENT), item["kind"],
                "예" if item["multi"] else "아니오"))


# ── 결과 ─────────────────────────────────────────────────────────────────


def report_head(write, rows, witness, notes, checks) -> None:
    write("# Q-180 — 쪽: 틈 추정(F-146) 재개 측정 — 지금 제품(Q-178 · Q-179 "
          "뒤)에서 다시 잰다 (측정 전용)")
    write("")
    write("지금 제품 03_src 묶음 해시 %s · 셈의 사본 03_src 묶음 해시 %s "
          "(q177_excess.py 를 모듈로 불러 쓴다 — 고치지 않았다) · 도구 "
          "05_external/tools/q180_resume.py · 문서 차례는 NFC 경로 차례"
          % (checks["now_tree"], Q.TREE))
    parts = ["--src <사본/03_src>", "--tree %s" % OPTS["--tree"],
             "--now-src <사본/03_src>", "--now-tree %s" % OPTS["--now-tree"],
             "-l <경로 목록>"]
    for name in ("--lo", "--word", "--q177"):
        if OPTS[name]:
            parts.append("%s %s" % (name, _shown(OPTS[name])))
    if OPTS["--tsv"]:
        # 결과 자리는 카드가 정한다 — 쓴 자리에 따라 머리가 달라지지 않게
        parts.append("--tsv 05_external/results/Q180_report.tsv")
    write("명령 (저장소 뿌리에서): python3 -I -B 05_external/tools/"
          "q180_resume.py %s > 05_external/results/Q180_report.txt"
          % " ".join(parts))
    write("  사본 = 묶음 해시가 위와 같은 커밋의 `git archive <커밋> 03_src` "
          "(--src 는 Q-177 의 제품 · --now-src 는 지금 제품) · 경로 목록 = "
          "`find 05_external/data 00_test -name '*.docx' ! -name '~$*' | "
          "LC_ALL=C sort`")
    write("목록 — 경로 %d · 지문 %s · 변환 %d (지금 제품 %d · 셈의 사본 %d) · "
          "실패 0 (실패하면 멈춘다)" % (
              len(ORDER), Q._print_of(ORDER), len(rows), checks["now_docs"],
              len(rows)))
    write("자체 점검 (어긋나면 멈춘다 — 여기까지 왔으면 모두 맞았다) — ⓐ 문서 "
          "%d / %d (블록 %d) · ⓑ (추정기, 문서) %d · ⓒ 문서 %d / %d · ⓓ (규칙, "
          "추정기, 문서) %d · ⓔ Q-177 표의 문서 %d (열 %d)"
          % (len(rows), len(ORDER), sum(row["blocks"] for row in rows),
             len(rows) * len(ESTIMATORS), checks["same"], len(rows),
             len(rows) * len(ESTIMATORS) * len(RULES), checks["q177_docs"],
             checks["q177_cells"]))
    write("규칙 없는 값 = 지금 제품 — ⓒ: 셈의 사본에서 추정기 둘({(ㄴ) 세로 "
          "병합, (ㅇ) 쓸 폭 바닥})을 켠 블록 높이 열 · P₁ (쪽 라벨 · 경계 · 판정) "
          "· 출력 바이트 · 출력 쪽 수가 지금 제품 사본의 것과 문서마다 같다 — "
          "다른 문서 0")
    odd = [row for row in rows if row["p1"] != row["now"]]
    write("지금 출력의 가장 큰 쪽이 P₁ 쪽 수와 다른 문서 %d%s (멈추지 않는다 — "
          "쪽 수는 출력에서 읽는다 · q170_margin 머리말과 같다)" % (
              len(odd), "".join(" · %s (P₁ %d · 출력 %d · %s)" % (
                  row["name"], row["p1"], row["now"], row["prov"])
                  for row in odd)))
    write("Q-177 문서별 표 — %s (지문 %s) · 줄 %d · 이 목록에 없는 줄 %d — ⓔ: "
          "이 도구가 다시 낸 값(Q-177 의 제품 출력 쪽 수 · 넷의 규칙 없음 · 넷의 "
          "규칙 넷 · 기준 세 열)이 그 표와 문서마다 같다"
          % (_shown(OPTS["--q177"]), M._digest(OPTS["--q177"]),
             checks["q177_rows"], checks["q177_lost"]))
    for line in witness:
        write("ⓕ " + line)
    for line in notes:
        write("기준 " + line)
    write("")


def _shown(value: str) -> str:
    """명령 줄에 적는 자리 — 절대 경로면 파일 이름만 (D-26)."""
    return os.path.basename(value) if os.path.isabs(value) else value


def report_now(write, rows) -> None:
    write("## 0. 앞 — 지금 출력과 기준 (규칙 없음)")
    write("")
    write("| 기준 | 문서 | 우리 < 기준 | 같음 | 우리 > 기준 | ±1 안 | 차이 절댓값 합 |")
    write("|---|---:|---:|---:|---:|---:|---:|")
    for ref in REFS:
        got = pairs(rows, ref, lambda row: row["now"])
        write("| %s | %d | %d | %d | %d | %d | %d |" % (
            ref, len(got), sum(1 for b, _, r in got if b < r),
            sum(1 for b, _, r in got if b == r),
            sum(1 for b, _, r in got if b > r),
            sum(1 for b, _, r in got if abs(b - r) <= 1),
            sum(abs(b - r) for b, _, r in got)))
    write("")
    moved = [row for row in rows if row["now"] != row["old"]]
    write("지금 출력의 쪽 수가 Q-177 의 제품 출력과 다른 문서 %d%s" % (
        len(moved), "".join(" · %s (%d → %d)" % (row["name"], row["old"],
                                                 row["now"])
                            for row in moved)))
    write("")


def q177_pairs(table, rows, ref, column):
    """Q-177 표에서 (앞 = 그 표의 `우리`, 뒤 = `column`, 기준) 열."""
    named = {row["name"]: row for row in rows}
    out = []
    for name in sorted(table):
        cells = table[name]
        if name not in named or not cells.get(ref, "-").isdigit():
            continue
        out.append((int(cells["우리"]), int(cells[column]), int(cells[ref])))
    return out


def q177_summary(table, rows, column) -> str:
    cells = []
    for ref in REFS:
        _, moves, hit0, hit1, broke, _, _, sum0, sum1, _, _ = M.tally(
            q177_pairs(table, rows, ref, column))
        cells.append("%d/%d | %d → %d | %d | %d → %d" % (
            moves["가까워짐"], moves["멀어짐"], hit0, hit1, broke, sum0,
            sum1))
    return " | ".join(cells)


def report_rules(write, rows, table) -> None:
    write("## 1. 규칙마다 세 기준 — 추정기 둘(지금 제품) · 넷")
    write("")
    write("앞 = 지금 출력. `둘` 은 지금 제품의 추정기(위 ⓒ), `넷` 은 그 위에 "
          "(ㅈ) 문맥 간격 · (ㅊ) 글상자 블록을 더 켠 Q-177 §4 의 바로잡은 "
          "추정기다 — 규칙의 R · 꼬리 채우기 · (다) 의 판정을 그 추정기에서 "
          "읽는다. `넷 · Q-177 §4` 줄은 Q-177 의 문서별 표에서 다시 센 값이고 "
          "앞이 그 표의 `우리`(Q-177 의 제품 출력)다 — 그 줄의 차이 합 뒤는 이 "
          "도구의 `넷` 줄과 같은 값이어야 한다(ⓔ 가 문서마다 본다).")
    write("")
    write("### 1-0. 요약 — 가까워짐/멀어짐 · 맞음 앞 → 뒤 · 깨짐 · 차이 절댓값 합 "
          "앞 → 뒤")
    write("")
    write(summary_head(rows, "규칙 | 추정기"))
    write("| 규칙 없음 | 둘 (지금 제품) | %s |" % summary(
        rows, lambda row: row["now"]))
    write("| 규칙 없음 | 넷 | %s |" % summary(rows, lambda row: row["four"]))
    write("| 규칙 없음 | 넷 · Q-177 §4 (앞 = Q-177 의 출력) | %s |"
          % q177_summary(table, rows, "원인 갈래 모두"))
    for rule in RULES:
        write("| %s | 둘 (지금 제품) | %s |" % (rule, summary(
            rows, rule_pages(rule, "둘"))))
        write("| %s | 넷 | %s |" % (rule, summary(rows,
                                                   rule_pages(rule, "넷"))))
        write("| %s | 넷 · Q-177 §4 (앞 = Q-177 의 출력) | %s |" % (
            rule, q177_summary(table, rows, "%s 바로잡음" % rule)))
    write("")
    for number, ref in enumerate(REFS, 1):
        write("### 1-%d. %s" % (number, ref))
        write("")
        write("| 규칙 | 추정기 " + M.TALLY_HEAD)
        write("|---|---" + M.TALLY_RULE)
        write("| 규칙 없음 | 둘 (지금 제품) | %s |" % M.tally_cells(
            pairs(rows, ref, lambda row: row["now"])))
        write("| 규칙 없음 | 넷 | %s |" % M.tally_cells(
            pairs(rows, ref, lambda row: row["four"])))
        for rule in RULES:
            for label in ("둘", "넷"):
                write("| %s | %s | %s |" % (
                    rule, "둘 (지금 제품)" if label == "둘" else label,
                    M.tally_cells(pairs(rows, ref, rule_pages(rule, label)))))
        write("")
    write("### 1-4. 둘 대 넷 — (ㅈ) · (ㅊ) 의 몫")
    write("")
    write("같은 규칙의 차이 합 뒤와 깨짐을 `둘 → 넷` 으로 적는다. `쪽 수가 다른 "
          "문서` 는 둘과 넷의 쪽 수가 다른 문서다.")
    write("")
    write("| 규칙 | %s | 쪽 수가 다른 문서 |" % " | ".join(
        "%s 차이 합 둘 → 넷 | 깨짐 둘 → 넷" % ref for ref in REFS))
    write("|---|%s---:|" % ("---|---|" * len(REFS)))
    for rule in ("규칙 없음",) + RULES:
        cells = []
        for ref in REFS:
            got = {}
            for label in ("둘", "넷"):
                if rule == "규칙 없음":
                    after = ((lambda row: row["now"]) if label == "둘"
                             else (lambda row: row["four"]))
                else:
                    after = rule_pages(rule, label)
                got[label] = M.tally(pairs(rows, ref, after))
            cells.append("%d → %d | %d → %d" % (
                got["둘"][8], got["넷"][8], got["둘"][4], got["넷"][4]))
        if rule == "규칙 없음":
            apart = sum(1 for row in rows if row["now"] != row["four"])
        else:
            apart = sum(1 for row in rows
                        if row["rules"][(rule, "둘")]["pages"]
                        != row["rules"][(rule, "넷")]["pages"])
        write("| %s | %s | %d |" % (rule, " | ".join(cells), apart))
    write("")


def sample_line(row) -> str:
    """문서의 한 쪽 구간 표본 — 수 · 끝 경계에 선언이 함께인 수 · R 두 벌."""
    plain = [value for value, declared in row["ones"] if not declared]
    return ("표본 %d (끝 경계에 선언 %d) · R_max %s · R_med %s · 선언 끝을 뺀 "
            "R_max %s · R_med %s" % (
                row["samples"], row["samples"] - len(plain),
                _r(row["r_max"]), _r(row["r_med"]),
                _r(max(plain) if plain else None),
                _r(M.median(plain) if plain else None)))


# 깨짐을 막을 수 있는지 보는 조건 — 고정 수가 없다. `r ≤ 1` 의 1 은 r 의
# 단위(그 절의 쪽 높이)다. 규칙에 넣지 않고 셈만 한다 (카드 잴 것 2)
CONDITIONS = (
    ("r ≤ 1 (추정기로도 한 쪽 안)", lambda row, gap: gap["r"] <= 1),
    ("r ≤ 그 문서의 R_max", lambda row, gap: (row["r_max"] is not None
                                              and gap["r"] <= row["r_max"])),
    ("문서 처음에서 연 틈", lambda row, gap: gap["start"] == "문서 처음"),
    ("다단 구역의 틈", lambda row, gap: gap["multi"]),
    ("표본 1 인 문서", lambda row, gap: row["samples"] == 1),
    ("끝 경계에 선언이 함께인 표본이 R 에 든 문서",
     lambda row, gap: any(declared for _, declared in row["ones"])),
)
OUTCOMES = ("깨짐", "멀어짐", "거리 같음", "가까워짐")


def outcome_pairs(rows, rule, label):
    """쪽 수가 바뀐 (행, 기준, 갈래) — 갈래는 OUTCOMES. 깨짐은 멀어짐에도 든다."""
    out = []
    for row in rows:
        after = row["rules"][(rule, label)]["pages"]
        if after == row["now"]:
            continue
        for ref in REFS:
            value = row["refs"][ref]
            if value is None:
                continue
            move = M.direction(row["now"], after, value)
            out.append((row, ref, move))
            if move == "멀어짐" and row["now"] == value:
                out.append((row, ref, "깨짐"))
    return out


def report_broken(write, rows) -> None:
    write("## 2. 깨짐 — 지금 기준과 맞는 문서를 규칙이 깨는 자리 (추정기 둘)")
    write("")
    write("문서마다 규칙이 경계를 넣은 틈을 **모두** 적는다 — 쪽 수는 넣은 경계의 "
          "합이라 어느 틈이 깼는지는 가르지 않는다. `R` 은 규칙이 쓴 값(최대 또는 "
          "중위), `표본` 줄은 그 문서의 한 쪽 구간 수와 그 가운데 끝 경계에 선언이 "
          "함께인 수 · 그것을 뺀 R 이다(Q-170 의 (라) 의 눈 — 규칙에는 쓰지 "
          "않았다). 틈의 `연 것 → 닫은 것` 은 `q177_excess.gaps_of` 의 갈래다.")
    write("")
    for number, rule in enumerate(RULES, 1):
        found = broken(rows, rule, "둘")
        write("### 2-%d. %s — 깨진 문서 %d · (문서, 기준) %d" % (
            number, rule, len(found), sum(len(refs) for _, refs in found)))
        write("")
        if not found:
            write("없음")
            write("")
            continue
        for row, refs in found:
            got = row["rules"][(rule, "둘")]
            write("- %s — %s · 판정 %s · 다단 %s · R %s · 넣은 경계 %d (틈 %d)"
                  % (row["name"], " · ".join(
                      "%s %d → %d (기준 %d)" % (ref, before, after, value)
                      for ref, before, after, value in refs),
                     row["prov"], "예" if row["multi"] else "아니오",
                     _r(got["told"]), got["added"], len(got["placed"])))
            write("  - " + sample_line(row))
            for item in got["placed"]:
                write("  - " + gap_line(item))
        write("")
    write("### 2-5. 조건 — 깨짐을 막을 수 있는가 (셈만 · 규칙에 넣지 않았다)")
    write("")
    write("고정 수 없는 조건마다 — 규칙이 경계를 넣은 틈 가운데 조건을 만족하는 "
          "틈, 그리고 쪽 수가 바뀐 (문서, 기준) 을 갈래(깨짐 · 멀어짐 · 거리 같음 · "
          "가까워짐 — 깨짐은 멀어짐에도 든다)마다 `모두 · 일부 / 전부` 로 센다. "
          "`모두` 는 그 문서에서 규칙이 넣은 틈이 모두 조건을 만족한다 — 조건을 "
          "만족하는 틈에 넣지 않으면 그 문서는 지금 쪽 수로 돌아간다. `일부` 의 "
          "쪽 수는 이 표가 말하지 않는다(다시 재지 않았다). `r ≤ 1` 의 1 은 r 의 "
          "단위(그 절의 쪽 높이)이고, F-146 고칠 안의 글자 \"추정 높이가 한 쪽을 "
          "넘으면\" 이 그 조건의 부정이다.")
    write("")
    write("| 규칙 | 조건 | 넣은 틈 (조건 / 전부) | %s |" % " | ".join(
        "%s 모두 · 일부 / 전부" % name for name in OUTCOMES))
    write("|---|---|---|%s" % ("---|" * len(OUTCOMES)))
    for rule in RULES:
        placed = [(row, item) for row in rows
                  for item in row["rules"][(rule, "둘")]["placed"]]
        moved = outcome_pairs(rows, rule, "둘")
        for name, test in CONDITIONS:
            cells = []
            for kind in OUTCOMES:
                members = [row for row, _, move in moved if move == kind]
                marks = [[test(row, item) for item in
                          row["rules"][(rule, "둘")]["placed"]]
                         for row in members]
                cells.append("%d · %d / %d" % (
                    sum(1 for one in marks if one and all(one)),
                    sum(1 for one in marks if any(one) and not all(one)),
                    len(members)))
            write("| %s | %s | %d / %d | %s |" % (
                rule, name, sum(1 for row, item in placed if test(row, item)),
                len(placed), " | ".join(cells)))
    write("")


def subset_lines(write, rows, groups) -> None:
    """묶음마다 규칙의 세 기준. `문서` 칸은 묶음의 문서 수 · 그 가운데 기준
    (Pages · LibreOffice · Word 실측)이 있는 문서 수다."""
    write(summary_head(rows, "묶음 | 문서 | 규칙", counted=False))
    for name, members in groups:
        size = "%d · 기준 %s" % (len(members), " · ".join(
            str(sum(1 for row in members if row["refs"][ref] is not None))
            for ref in REFS))
        for rule in RULES:
            write("| %s | %s | %s | %s |" % (
                name, size, rule, summary(members, rule_pages(rule, "둘"))))
    write("")


def report_resume(write, rows) -> None:
    write("## 3. F-146 의 남은 재개 조건 둘 (추정기 둘)")
    write("")
    write("### 3-1. 다단 (F-145) — 다단 문서를 뺀 세 기준 · 다단 문서만")
    write("")
    write("`다단 문서` 는 단 수 2 이상인 절에 블록이 하나라도 든 문서, `다단 캐시 "
          "문서` 는 그런 절의 단위에 캐시 경계가 실린 문서다. `문서` 칸은 묶음의 "
          "문서 수 · 그 가운데 Pages · LibreOffice · Word 실측 기준이 있는 "
          "문서 수다.")
    write("")
    plain_rows = [row for row in rows if not row["multi"]]
    multi_rows = [row for row in rows if row["multi"]]
    plain_cache = [row for row in rows if not row["multi_cache"]]
    multi_cache = [row for row in rows if row["multi_cache"]]
    subset_lines(write, rows, (
        ("전부", rows), ("다단 문서를 뺌", plain_rows),
        ("다단 문서만", multi_rows), ("다단 캐시 문서를 뺌", plain_cache),
        ("다단 캐시 문서만", multi_cache)))
    write("규칙이 경계를 넣은 틈 가운데 다단 구역의 틈 — %s" % " · ".join(
        "%s %d / %d" % (rule, sum(
            1 for row in rows for item in row["rules"][(rule, "둘")]["placed"]
            if item["multi"]), sum(
            len(row["rules"][(rule, "둘")]["placed"]) for row in rows))
        for rule in RULES))
    write("")
    write("### 3-2. 한 쪽 구간 표본 수 — 0 · 1 · 2 이상")
    write("")
    write("표본이 0 이면 R 이 없어 규칙이 경계를 넣지 않는다. 표본이 1 이면 R_max = "
          "R_med 다.")
    write("")
    groups = (("표본 0", [row for row in rows if row["samples"] == 0]),
              ("표본 1", [row for row in rows if row["samples"] == 1]),
              ("표본 2 이상", [row for row in rows if row["samples"] >= 2]))
    subset_lines(write, rows, groups)
    write("| 묶음 | 문서 | 캐시 문서 | %s |" % " | ".join(
        "%s 넣은 경계 · 쪽 수가 바뀐 문서" % rule for rule in RULES))
    write("|---|---:|---:|%s" % ("---|" * len(RULES)))
    for name, members in groups:
        write("| %s | %d | %d | %s |" % (
            name, len(members), sum(1 for row in members if row["cached"]),
            " | ".join("%d · %d" % (
                sum(row["rules"][(rule, "둘")]["added"] for row in members),
                sum(1 for row in members
                    if row["rules"][(rule, "둘")]["pages"] != row["now"]))
                for rule in RULES)))
    write("")
    write("### 3-3. 두 조건을 함께 — 다단 문서가 아니고 표본 2 이상인 문서 · 그 밖")
    write("")
    subset_lines(write, rows, (
        ("다단 아님 · 표본 2 이상",
         [row for row in rows if not row["multi"] and row["samples"] >= 2]),
        ("다단 문서이거나 표본 2 미만",
         [row for row in rows if row["multi"] or row["samples"] < 2])))


def outside_cells(rows, get) -> str:
    kinds = collections.Counter()
    shapes = collections.Counter()
    changed = 0
    for row in rows:
        is_changed, (kind, shape) = get(row)
        if not is_changed:
            continue
        changed += 1
        kinds[kind] += 1
        shapes.update(shape)
    return "%d | %d | %d | %d | %s" % (
        changed, kinds["같음"], kinds["빈 줄"], kinds["줄"],
        " · ".join("%s %d" % (key, shapes[key]) for key in sorted(shapes))
        or "-")


def report_outside(write, rows) -> None:
    write("## 4. 표지 밖 출력 — 바뀌는 것은 쪽 표지 줄뿐이어야 한다")
    write("")
    write("규칙의 출력을 **지금 출력**과 견준다. `표지 줄뿐` 은 표지 두 꼴의 줄을 "
          "빼고 이어진 빈 줄을 하나로 접으면 같은 문서(`q177_excess.off_marker`), "
          "`표지 + 빈 줄` 은 그래도 빈 줄의 자리가 다른 문서다.")
    write("")
    write("| 규칙 | 추정기 | 꼬리 앞에 넣은 경계 | 쪽 수가 바뀐 문서 | 출력이 바뀐 "
          "문서 | 표지 줄뿐 | 표지 + 빈 줄 | 그 밖의 줄도 | 그 밖 줄의 꼴 |")
    write("|---|---|---:|---:|---:|---:|---:|---:|---|")
    write("| 규칙 없음 | 넷 | 0 | %d | %s |" % (
        sum(1 for row in rows if row["four"] != row["now"]),
        outside_cells(rows, lambda row: (row["four_changed"],
                                         row["four_outside"]))))
    odd = []
    for rule in RULES:
        for label in ("둘", "넷"):
            write("| %s | %s | %d | %d | %s |" % (
                rule, "둘 (지금 제품)" if label == "둘" else label,
                sum(row["rules"][(rule, label)]["added"] for row in rows),
                sum(1 for row in rows
                    if row["rules"][(rule, label)]["pages"] != row["now"]),
                outside_cells(rows, lambda row, rule=rule, label=label: (
                    row["rules"][(rule, label)]["changed"],
                    row["rules"][(rule, label)]["outside"]))))
            odd.extend("%s %s %s (%s)" % (
                row["name"], rule, label,
                row["rules"][(rule, label)]["outside"][0])
                for row in rows
                if row["rules"][(rule, label)]["changed"]
                and row["rules"][(rule, label)]["outside"][0] != "같음")
    odd.extend("%s 규칙 없음 넷 (%s)" % (row["name"], row["four_outside"][0])
               for row in rows
               if row["four_changed"] and row["four_outside"][0] != "같음")
    write("")
    write("표지 밖이 다른 (문서, 규칙, 추정기) %d%s" % (
        len(odd), "".join(" · " + one for one in odd)))
    write("")


def doc_cells(row):
    return ([row["name"], row["prov"], "예" if row["multi"] else "-",
             "예" if row["multi_cache"] else "-", str(row["samples"]),
             _r(row["r_max"]), _r(row["r_med"]), str(row["now"]),
             str(row["four"])]
            + [str(row["rules"][(rule, label)]["pages"])
               for label in ("둘", "넷") for rule in RULES]
            + [str(row["refs"][ref]) if row["refs"][ref] is not None
               else "-" for ref in REFS])


DOC_HEAD = (["문서", "판정", "다단", "다단 캐시", "표본", "R_max", "R_med",
             "우리", "넷"]
            + ["%s %s" % (rule, label) for label in ("둘", "넷")
               for rule in RULES] + list(REFS))


def report_docs(write, rows) -> None:
    moved = [row for row in rows if row["four"] != row["now"] or any(
        got["pages"] != row["now"] for got in row["rules"].values())]
    write("## 5. 규칙이나 넷이 쪽 수를 바꾸는 문서 — 전부 (%d)" % len(moved))
    write("")
    write("`우리` 는 지금 출력, R 은 추정기 둘의 한 쪽 구간 r 의 최대 · 중위다.")
    write("")
    write("| %s |" % " | ".join(DOC_HEAD))
    write("|---|---|---|---|---:|---:|---:|---:|---:|%s" % (
        "---:|" * (len(DOC_HEAD) - 9)))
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


def check_now(rows, text: str) -> int:
    """자체 점검 ⓒ — 자식 과정이 낸 지금 제품의 지문과 문서마다 견준다."""
    got = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        cells = line.split("\t")
        got[cells[0]] = (int(cells[1]), cells[2], cells[3], cells[4],
                         cells[5])
    if len(got) != len(rows):
        raise SystemExit("ⓒ 지금 제품의 문서 %d · 셈의 문서 %d"
                         % (len(got), len(rows)))
    names = ("출력 쪽 수", "출력 바이트", "블록 높이 열", "P₁", "판정")
    for row in rows:
        mine = row["fingerprint"]
        theirs = got.get(_nfc(row["path"]))
        if theirs is None:
            raise SystemExit("ⓒ 지금 제품에 없는 문서: %s" % row["name"])
        apart = [name for name, one, two in zip(names, mine, theirs)
                 if one != two]
        if apart:
            raise SystemExit("ⓒ 추정기 둘이 지금 제품과 다르다: %s (%s)"
                             % (row["name"], " · ".join(apart)))
    return len(got)


def check_q177(rows):
    """자체 점검 ⓔ — Q-177 문서별 표와 같다. (표, 줄, 없는 줄, 문서, 칸)."""
    table = M.load_q170(OPTS["--q177"])
    named = {row["name"]: row for row in rows}
    lost = sum(1 for name in table if name not in named)
    docs = cells = 0
    for name in sorted(table):
        if name not in named:
            continue
        row = named[name]
        want = ([("우리", row["old"]), ("원인 갈래 모두", row["four"])]
                + [("%s 바로잡음" % rule, row["rules"][(rule, "넷")]["pages"])
                   for rule in RULES]
                + [(ref, "-" if row["refs"][ref] is None else row["refs"][ref])
                   for ref in REFS])
        for column, value in want:
            if table[name].get(column) != str(value):
                raise SystemExit("ⓔ Q-177 표와 다르다: %s · %s (표 %s · 다시 "
                                 "낸 값 %s)" % (name, column,
                                              table[name].get(column), value))
            cells += 1
        docs += 1
    return table, len(table), lost, docs, cells


def main() -> int:
    if not ORDER:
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
    command = [sys.executable, "-I", "-B", os.path.realpath(__file__),
               "--side", "now", "--src", OPTS["--now-src"],
               "--tree", OPTS["--now-tree"]]
    for name in LISTS:
        command.extend(["-l", name])
    command.extend(ARGS)
    child = subprocess.Popen(command, stdout=subprocess.PIPE)
    try:
        witness = Q.witnesses()
        refs, notes = load_refs()
        rows = []
        for path in ORDER:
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
    same = check_now(rows, out.decode("utf-8"))
    table, total, lost, docs, cells = check_q177(rows)
    checks = dict(now_tree=now_tree, now_docs=same, same=same,
                  q177_rows=total, q177_lost=lost, q177_docs=docs,
                  q177_cells=cells)
    lines = []
    write = lines.append
    report_head(write, rows, witness, notes, checks)
    report_now(write, rows)
    report_rules(write, rows, table)
    report_broken(write, rows)
    report_resume(write, rows)
    report_outside(write, rows)
    report_docs(write, rows)
    if OPTS["--tsv"]:
        write_docs(OPTS["--tsv"], rows)
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
