# -*- coding: utf-8 -*-
"""Q-58 · 번호 **꼴**이 출력에 닿는가 — 여러 단계(`%1.%2.%3`)와 닫는 괄호(`%1)`).

## 무엇을 묻는가

회의가 말한 두 증상을 선언 꼴로 바꿔 놓고 센다.

    ㉮  여러 단계      `w:lvlText` 의 자리표시(`%n`)가 **둘 이상**
    ㉯  닫는 괄호      `w:lvlText` 에 `)` 가 들어 있다

갈래는 **선언으로만** 가른다 — 문서 이름도, 라벨 글자의 낱말 목록도 쓰지
않는다. `%n` 의 개수와 `)` 의 유무는 `numbering.xml` 이 적은 사실이다.

## 세 갈래를 **모두** 센다 (AGENTS.md §6.6)

라벨 글자의 **출력 횟수**를 세 갈래로 같은 표에 찍는다.

    0번       손실 — 라벨을 만들었는데 출력에 없다
    1번       정상
    2번 이상  중복 — 같은 라벨이 되풀이해 나간다

한 갈래가 0 이어도 칸을 비우지 않는다.

## 어떻게 세는가 — **표지를 바꿔 끼운다**

출력 글자를 찾아 견주는 방식(`n4_rest.ahead`)은 꼬리 조각이 10자 미만이면
자리를 못 찾아 **측정 불가**가 된다. 이 도구는 그 한계를 피한다 —
`DN` 라벨의 `text` 를 라벨마다 **서로 다른 표지**로 갈아 끼우고 다시
직렬화한 뒤, 출력에서 그 표지를 **센다**. 표지는 쪼개지지 않으므로

* 0번이면 그 라벨은 출력의 어디에도 닿지 않았다
* 2번 이상이면 같은 라벨이 그만큼 나갔다

표지 치환이 **다른 판정을 흔들지 않는다**는 근거: `NumberLabel.text` 를
읽는 자리는 `emit` 의 셋(`_Pen.number_of` · `_cell_mark` · `_list`)뿐이고
셋 다 **비었는지만** 보고 글자 내용으로 분기하지 않는다. 블록 종류 판정
(`dla/blocks.py`)은 `numbers.effective` 와 `lvlText` 를 따로 읽으므로
라벨 글자와 무관하다. 그래서 치환 전·후의 블록 수를 함께 찍어 확인한다.

## 꼴 보존 — 라벨이 선언의 뼈대를 지키는가

선언을 `%n` 으로 쪼개면 **글자 뼈대**(사이의 리터럴)가 남는다.
`'%1.%2.%3.'` → `['', '.', '.', '.']`. 라벨 글자가 그 뼈대를 **차례대로**
품고 있고 사이마다 **빈 칸이 아닌** 조각이 있으면 꼴이 보존된 것이다.
앞자리가 사라지면 이 대조가 깨진다. 제품의 렌더 함수를 쓰지 않고 선언만
읽어 센다.

## 앞자리 카운터가 **기본값**인 라벨

`%1` 이 가리키는 수준의 문단을 **그 전에 한 번도 보지 못했으면** 그 자리는
선언의 `w:start`(없으면 1)로 채워진다. 값이 Word 와 같은지는 오라클이
없으면 못 말하지만, **채워 넣었다는 사실**은 셀 수 있다. 문서 순서로
`(numId, ilvl)` 의 첫 등장을 따라가며 센다.

## 라벨이 줄의 **어디**에 있는가

글자가 출력에 있다는 것과 **읽는 쪽이 그 글자를 번호로 읽는다**는 것은
다른 말이다. `.md` 를 다시 읽는 쪽은 줄 머리의 숫자를 목록 표지로 먹는다
— CommonMark 0.30 §5.2 가 숫자 1~9 자 + `.` 또는 `)` + 공백을 표지로
정한다. 라벨이 줄 머리에 있을 때 그 규칙이 라벨 **전체**를 먹는지
**앞 조각만** 먹는지를 센다. 규칙은 명세가 적은 것이고 우리가 고른
수치가 아니다.

    python3 -I 05_external/tools/q58_numshape.py --paths <목록>
    python3 -I 05_external/tools/q58_numshape.py --paths <목록> --dump 0번
    python3 -I 05_external/tools/q58_numshape.py <문서...> --examples 5

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import io
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, materialize, parse                # noqa: E402
from word2md.dla import numbers as _numbers                 # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

_PLACE = re.compile(r"%(\d)")

# 표지. 라벨마다 번호가 달라 **쪼개져도 섞이지 않는다**. 출력 어디에도
# 자연히 나타나지 않는 글자를 고른다
MARK = "«Q58:%d»"
MARK_FIND = re.compile(r"«Q58:(\d+)»")

# 출력 횟수의 세 갈래. **이 차례로 찍는다** (AGENTS.md §6.6)
AXES = ("0번(손실)", "1번(정상)", "2번 이상(중복)")

# CommonMark 0.30 §5.2 의 번호 목록 표지 — 숫자 1~9 자 뒤에 `.` 또는 `)`,
# 그 뒤에 공백이나 줄 끝. 들여쓰기는 3칸까지 표지 앞에 올 수 있다.
# **명세가 적은 규칙이고 우리가 고른 수치가 아니다** — 읽는 쪽이 줄 머리를
# 어디까지 표지로 먹는지 보려고 쓴다
CM_MARK = re.compile(r"^ {0,3}(\d{1,9}[.)])(?=[ \t]|$)")


def shape(text):
    """선언 `lvlText` 의 글자 뼈대. `'%1.%2.'` → `('', '.', '.')`."""
    return tuple(_PLACE.split(text)[::2])


def places(text):
    """선언이 가리키는 수준 번호들 (0 부터). `'%1.%3'` → `(0, 2)`."""
    return tuple(int(x) - 1 for x in _PLACE.findall(text))


def keeps_shape(label_text, lvl_text):
    """라벨 글자가 선언의 뼈대를 차례대로, 사이를 비우지 않고 품는가."""
    bones = shape(lvl_text)
    if len(bones) < 2:
        return True                 # 자리표시가 없으면 물을 것이 없다
    rest = label_text
    if not rest.startswith(bones[0]):
        return False
    rest = rest[len(bones[0]):]
    for bone in bones[1:]:
        if bone == "":
            # 뼈대가 비면 경계를 알 수 없다 — 사이 조각만 요구한다
            if rest == "":
                return False
            continue
        at = rest.find(bone)
        if at <= 0:                 # 0 이면 사이 조각이 비었다
            return False
        rest = rest[at + len(bone):]
    return True


def classes(lvl_text):
    """그 선언이 속한 갈래들. 겹칠 수 있다."""
    out = []
    if len(places(lvl_text)) >= 2:
        out.append("ㄱ")
    if ")" in lvl_text:
        out.append("ㄴ")
    return tuple(out)


def _levels(doc):
    """`numId` → `ilvl` → `ir0.NumLevel`. **조회만 한다.**"""
    out = {}
    for one in doc.numbering_defs:
        out[one.num_id] = {lvl.ilvl: lvl for lvl in one.levels}
    return out


@dataclasses.dataclass
class Row:
    docx: str
    path: str
    text: str                  # DN 라벨 글자
    lvl_text: str              # 선언
    num_id: str
    ilvl: int
    fmt: str
    tag: str = ""              # IR₁ 노드 태그
    detail: str = ""
    part: str = ""             # body | cell | header | …
    seen: int = 0              # 출력 횟수 (표지로 센 값)
    kept: bool = True          # 꼴 보존
    defaulted: tuple = ()      # 기본값으로 채운 수준들
    line: str = ""             # 표지가 나간 출력 줄 (첫 자리)
    # 문단 자신의 글자가 비었는가. 번호를 붙일 몸이 없는 자리다
    blank: bool = False
    # 기본값으로 채운 수준을 **형제 `numId`**(같은 `abstractNumId` 를
    # 가리키는 다른 `numId`)가 그 전에 들고 있었던 수준들
    sibling: tuple = ()
    # 그 형제 묶음 안에 `w:lvlOverride` 를 선언한 `numId` 가 있는가
    overridden: bool = False
    # 형제가 하나라도 있는가 (카운터 키를 바꾸면 영향을 받는 자리다)
    has_kin: bool = False


def _part_of(path):
    at = path.find("[")
    head = path[:at] if at > 0 else path
    return head or "?"


def _container(nodes, path):
    one = nodes.get(path)
    if one is None:
        return "", ""
    return one.tag, one.detail


def _overrides(docx):
    """`w:lvlOverride` 를 선언한 `numId` 들. `numbering.xml` 선언만 읽는다.

    제품의 `Numbering` 은 덮어쓴 값을 수준에 **합쳐 넣어** 선언이 있었다는
    사실을 남기지 않는다. 그래서 여기서 원문을 직접 본다.
    """
    out = set()
    try:
        with zipfile.ZipFile(docx) as archive:
            if "word/numbering.xml" not in archive.namelist():
                return out
            root = ET.fromstring(archive.read("word/numbering.xml"))
    except (KeyError, OSError, zipfile.BadZipFile, ET.ParseError):
        return out
    for node in root.findall(W + "num"):
        if node.find(W + "lvlOverride") is not None:
            out.add(node.get(W + "numId", ""))
    return out


def measure(docx):
    """문서 하나. `(행 목록, 블록 수 전, 블록 수 후, 라벨 총수)`."""
    doc = parse.parse(docx)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    nodes = {n.path: n for n in result.nodes}
    decl = _levels(doc)
    # 같은 `abstractNumId` 를 가리키는 `numId` 묶음
    family = collections.defaultdict(set)
    for one in doc.numbering_defs:
        if one.abstract:
            family[one.abstract].add(one.num_id)
    kin = {}
    for one in doc.numbering_defs:
        kin[one.num_id] = frozenset(family.get(one.abstract, ())
                                    - {one.num_id})
    patched_ids = _overrides(docx)

    # 문서 순서로 `(numId, ilvl)` 의 첫 등장을 따라간다 — 앞자리 카운터가
    # 기본값으로 채워졌는지 보려면 **그 전에 봤는지**만 알면 된다
    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    before = {}
    met = set()
    body = {}
    for site in sites:
        body[site.path] = site.para.text or ""
        got = _numbers.effective(site.para)
        if got is None or got[0] in ("", "0"):
            continue
        before[site.path] = frozenset(met)
        met.add((got[0], got[1]))

    rows = []
    for index, one in enumerate(labels.numbers):
        if not one.text or one.fmt == "bullet":
            continue
        lvl = decl.get(one.num_id, {}).get(one.ilvl)
        lvl_text = lvl.text if lvl is not None else ""
        tag, detail = _container(nodes, one.path)
        past = before.get(one.path, frozenset())
        empty = tuple(sorted(w for w in places(lvl_text)
                             if (one.num_id, w) not in past
                             and w != one.ilvl))
        mine = kin.get(one.num_id, frozenset())
        held = tuple(w for w in empty
                     if any((other, w) in past for other in mine))
        rows.append(Row(docx=docx, path=one.path, text=one.text,
                        lvl_text=lvl_text, num_id=one.num_id, ilvl=one.ilvl,
                        fmt=one.fmt, tag=tag, detail=detail,
                        part=_part_of(one.path),
                        kept=keeps_shape(one.text, lvl_text),
                        defaulted=empty,
                        blank=not body.get(one.path, "").strip(),
                        sibling=held,
                        overridden=bool((mine | {one.num_id})
                                        & patched_ids),
                        has_kin=bool(mine)))

    plain = emit.render(doc, labels, result).markdown
    # 표지를 갈아 끼운다. 라벨 목록의 **차례**가 표지 번호다
    swap = {}
    patched = []
    for one in labels.numbers:
        if not one.text or one.fmt == "bullet":
            patched.append(one)
            continue
        token = MARK % len(swap)
        swap[token] = len(swap)
        patched.append(dataclasses.replace(one, text=token))
    marked = emit.render(doc, dataclasses.replace(labels,
                                                 numbers=tuple(patched)),
                         result).markdown

    hits = collections.Counter()
    where = {}
    for line in marked.split("\n"):
        for found in MARK_FIND.finditer(line):
            seat = int(found.group(1))
            hits[seat] += 1
            where.setdefault(seat, line)
    for seat, row in enumerate(rows):
        row.seen = hits.get(seat, 0)
        shown = where.get(seat, "")
        row.line = MARK_FIND.sub(lambda m: rows[int(m.group(1))].text, shown)

    return (rows, len(plain.split("\n")), len(marked.split("\n")),
            len(labels.numbers))


def _axis(count):
    if count == 0:
        return AXES[0]
    if count == 1:
        return AXES[1]
    return AXES[2]


def _table(out, title, rows):
    """세 갈래를 **같은 표에**. 한 갈래가 0 이어도 칸을 비우지 않는다."""
    seat = collections.Counter(_axis(r.seen) for r in rows)
    docs = collections.defaultdict(set)
    for r in rows:
        docs[_axis(r.seen)].add(r.docx)
    out.append("")
    out.append("%s — 분모 %d문단 · %d문서"
               % (title, len(rows), len({r.docx for r in rows})))
    out.append("| 출력 횟수 | 문단 | 문서 |")
    out.append("|---|---:|---:|")
    for axis in AXES:
        out.append("| %s | %d | %d | " % (axis, seat.get(axis, 0),
                                          len(docs.get(axis, ()))))


def run(paths, examples=3, dump=""):
    out = []
    rows = []
    broke = []
    read = 0
    total = 0
    drift = []
    for docx in paths:
        try:
            got, n0, n1, count = measure(docx)
        except Exception as exc:                      # noqa: BLE001
            broke.append((docx, "%s: %s" % (type(exc).__name__, exc)))
            continue
        read += 1
        total += count
        rows.extend(got)
        if n0 != n1:
            drift.append((docx, n0, n1))

    out.append("# Q-58 · 번호 꼴이 출력에 닿는가")
    out.append("")
    out.append("## 0. 분모")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 받은 경로 | %d |" % len(paths))
    out.append("| 읽은 문서 | %d |" % read)
    out.append("| 파싱 실패 | %d |" % len(broke))
    out.append("| `DN` 라벨 (전부) | %d |" % total)
    out.append("| 글자 있고 글머리표가 아닌 라벨 | %d |" % len(rows))
    out.append("| 표지 치환으로 줄 수가 달라진 문서 | %d |" % len(drift))
    if broke:
        out.append("")
        out.append("### 파싱 실패")
        for docx, why in broke:
            out.append("- `%s` — %s" % (docx, why))
    if drift:
        out.append("")
        out.append("### 표지 치환이 줄 수를 바꾼 문서")
        for docx, n0, n1 in drift:
            out.append("- `%s` %d → %d" % (docx, n0, n1))

    out.append("")
    out.append("## 1. 선언 꼴 — **문단** 기준")
    out.append("")
    out.append("| 자리표시 개수 | 문단 | 문서 |")
    out.append("|---:|---:|---:|")
    by_n = collections.Counter()
    docs_n = collections.defaultdict(set)
    for r in rows:
        by_n[len(places(r.lvl_text))] += 1
        docs_n[len(places(r.lvl_text))].add(r.docx)
    for n in sorted(by_n):
        out.append("| %d | %d | %d |" % (n, by_n[n], len(docs_n[n])))

    pick = {"ㄱ": [], "ㄴ": []}
    both = []
    for r in rows:
        got = classes(r.lvl_text)
        for key in got:
            pick[key].append(r)
        if len(got) == 2:
            both.append(r)

    out.append("")
    out.append("## 2. 두 갈래의 분모")
    out.append("")
    out.append("| 갈래 | 뜻 | 문단 | 문서 |")
    out.append("|---|---|---:|---:|")
    out.append("| ㉮ | 자리표시 2개 이상 | %d | %d |"
               % (len(pick["ㄱ"]), len({r.docx for r in pick["ㄱ"]})))
    out.append("| ㉯ | 선언에 `)` 가 있다 | %d | %d |"
               % (len(pick["ㄴ"]), len({r.docx for r in pick["ㄴ"]})))
    out.append("| 겹침 | 둘 다 | %d | %d |"
               % (len(both), len({r.docx for r in both})))

    out.append("")
    out.append("## 3. 출력 횟수 — 세 갈래 (§6.6)")
    _table(out, "### (전체) 글자 있는 라벨", rows)
    _table(out, "### ㉮ 여러 단계", pick["ㄱ"])
    _table(out, "### ㉯ 닫는 괄호", pick["ㄴ"])

    out.append("")
    out.append("## 4. 꼴 보존 — 라벨이 선언의 뼈대를 지키는가")
    out.append("")
    out.append("| 갈래 | 분모 | 꼴 보존 | 꼴 어긋남 | 어긋난 문서 |")
    out.append("|---|---:|---:|---:|---:|")
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        bad = [r for r in pick[key] if not r.kept]
        out.append("| %s | %d | %d | %d | %d |"
                   % (name, len(pick[key]), len(pick[key]) - len(bad),
                      len(bad), len({r.docx for r in bad})))
    out.append("")
    out.append("어긋난 줄 전수:")
    for r in rows:
        if not r.kept:
            out.append("- `%s` `%s` 선언 %r → 라벨 %r"
                       % (r.docx, r.path, r.lvl_text, r.text))

    out.append("")
    out.append("## 5. 0번(손실)의 자리")
    out.append("")
    lost = [r for r in rows if r.seen == 0]
    out.append("| 파트 | 노드 태그 | detail | 문단 글자 | 문단 | 문서 |")
    out.append("|---|---|---|---|---:|---:|")
    seat = collections.Counter()
    docs = collections.defaultdict(set)
    for r in lost:
        key = (r.part, r.tag or "(없음)", r.detail or "-",
               "비었다" if r.blank else "있다")
        seat[key] += 1
        docs[key].add(r.docx)
    for key in sorted(seat):
        out.append("| %s | %s | %s | %s | %d | %d |"
                   % (key[0], key[1], key[2], key[3], seat[key],
                      len(docs[key])))
    out.append("")
    out.append("갈래별 — ㉮ 와 ㉯ 안의 0번:")
    out.append("")
    out.append("| 갈래 | 0번 | 그 가운데 문단 글자가 비었다 |")
    out.append("|---|---:|---:|")
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        mine = [r for r in rows if r.seen == 0 and key in classes(r.lvl_text)]
        out.append("| %s | %d | %d |"
                   % (name, len(mine), sum(1 for r in mine if r.blank)))

    out.append("")
    out.append("## 6. 2번 이상(중복)의 자리")
    out.append("")
    dup = [r for r in rows if r.seen >= 2]
    out.append("| 파트 | 노드 태그 | detail | 문단 글자 | 문단 | 문서 | 최대 횟수 |")
    out.append("|---|---|---|---|---:|---:|---:|")
    seat = collections.Counter()
    docs = collections.defaultdict(set)
    most = collections.Counter()
    for r in dup:
        key = (r.part, r.tag or "(없음)", r.detail or "-",
               "비었다" if r.blank else "있다")
        seat[key] += 1
        docs[key].add(r.docx)
        most[key] = max(most[key], r.seen)
    for key in sorted(seat):
        out.append("| %s | %s | %s | %s | %d | %d | %d |"
                   % (key[0], key[1], key[2], key[3], seat[key],
                      len(docs[key]), most[key]))
    out.append("")
    out.append("갈래별 — ㉮ 와 ㉯ 안의 2번 이상:")
    out.append("")
    out.append("| 갈래 | 2번 이상 | 최대 횟수 |")
    out.append("|---|---:|---:|")
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        mine = [r for r in rows if r.seen >= 2 and key in classes(r.lvl_text)]
        out.append("| %s | %d | %d |"
                   % (name, len(mine), max([r.seen for r in mine] + [0])))

    out.append("")
    out.append("## 7. 앞자리 카운터를 기본값으로 채운 라벨")
    out.append("")
    out.append("앞 수준의 문단을 **그 전에 한 번도 보지 못한** 라벨이다.")
    out.append("")
    out.append("| 갈래 | 분모 | 기본값으로 채운 것 | 문서 |")
    out.append("|---|---:|---:|---:|")
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        fill = [r for r in pick[key] if r.defaulted]
        out.append("| %s | %d | %d | %d |"
                   % (name, len(pick[key]), len(fill),
                      len({r.docx for r in fill})))
    out.append("")
    out.append("### 7-1. 그 자리를 **형제 `numId`** 가 들고 있었나")
    out.append("")
    out.append("형제는 같은 `abstractNumId` 를 가리키는 다른 `numId` 다.")
    out.append("형제가 그 수준의 카운터를 이미 올려 두었는데 우리가 `numId`")
    out.append("마다 카운터를 두어 못 본 자리다.")
    out.append("")
    out.append("| 갈래 | 기본값으로 채운 것 | 형제가 들고 있었다 | 문서 "
               "| 그 묶음에 `w:lvlOverride` 가 있다 |")
    out.append("|---|---:|---:|---:|---:|")
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        fill = [r for r in pick[key] if r.defaulted]
        held = [r for r in fill if r.sibling]
        out.append("| %s | %d | %d | %d | %d |"
                   % (name, len(fill), len(held),
                      len({r.docx for r in held}),
                      sum(1 for r in held if r.overridden)))
    out.append("")
    out.append("카운터 키를 `numId` 에서 `abstractNumId` 로 바꾸면 영향을")
    out.append("받는 자리 — **형제가 하나라도 있는 문단 전부**다.")
    out.append("")
    out.append("| | 문단 | 문서 |")
    out.append("|---|---:|---:|")
    kinned = [r for r in rows if r.has_kin]
    patched = [r for r in kinned if r.overridden]
    out.append("| 형제가 있는 문단 | %d | %d |"
               % (len(kinned), len({r.docx for r in kinned})))
    out.append("| 그 가운데 묶음에 `w:lvlOverride` 가 있다 | %d | %d |"
               % (len(patched), len({r.docx for r in patched})))
    out.append("")
    out.append("형제가 들고 있던 줄 보기:")
    shown = 0
    for r in rows:
        if not r.sibling or shown >= examples:
            continue
        shown += 1
        out.append("- `%s` `%s` numId=%s ilvl=%d 선언 %r 라벨 %r "
                   "형제가 들고 있던 수준 %s"
                   % (os.path.basename(r.docx), r.path, r.num_id, r.ilvl,
                      r.lvl_text, r.text, list(r.sibling)))
        out.append("  출력: %r" % r.line)

    out.append("")
    out.append("## 8. 라벨이 출력 줄에서 **어디**에 있는가")
    out.append("")
    out.append("`줄 머리`는 라벨 앞에 공백만 있는 줄이다. 그 줄에 대해")
    out.append("CommonMark 0.30 §5.2 의 번호 표지 규칙(숫자 1~9자 + `.`")
    out.append("또는 `)` + 공백)이 라벨의 **어디까지** 먹는지 센다.")
    out.append("")
    out.append("| 갈래 | 분모 | 줄 머리 | 제목(`#`) 안 | 표(`\\|`) 안 | 그 밖 |")
    out.append("|---|---:|---:|---:|---:|---:|")
    head = {}
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        mine = [r for r in pick[key] if r.seen >= 1]
        seat = collections.Counter()
        head[key] = []
        for r in mine:
            at = r.line.find(r.text)
            if at >= 0 and r.line[:at].strip() == "":
                seat["줄 머리"] += 1
                head[key].append(r)
            elif r.line.lstrip().startswith("#"):
                seat["제목"] += 1
            elif r.line.lstrip().startswith("|"):
                seat["표"] += 1
            else:
                seat["그 밖"] += 1
        out.append("| %s | %d | %d | %d | %d | %d |"
                   % (name, len(mine), seat.get("줄 머리", 0),
                      seat.get("제목", 0), seat.get("표", 0),
                      seat.get("그 밖", 0)))
    out.append("")
    out.append("| 갈래 | 줄 머리 | 표지가 라벨 전체 | 표지가 라벨 앞 조각만 "
               "| 표지로 안 먹는다 | 줄 머리 가운데 들여쓰기 4칸 이상 |")
    out.append("|---|---:|---:|---:|---:|---:|")
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        whole = part = none = deep = 0
        for r in head[key]:
            found = CM_MARK.match(r.line)
            if found is None:
                none += 1
            elif found.group(1) == r.text:
                whole += 1
            else:
                part += 1
            if len(r.line) - len(r.line.lstrip(" ")) >= 4:
                deep += 1
        out.append("| %s | %d | %d | %d | %d | %d |"
                   % (name, len(head[key]), whole, part, none, deep))
    out.append("")
    out.append("앞 조각만 먹는 줄 보기:")
    shown = 0
    for key in ("ㄱ", "ㄴ"):
        for r in head[key]:
            found = CM_MARK.match(r.line)
            if found is None or found.group(1) == r.text or shown >= examples:
                continue
            shown += 1
            out.append("- `%s` `%s` 라벨 %r → 표지 %r 남는 글자 %r"
                       % (os.path.basename(r.docx), r.path, r.text,
                          found.group(1),
                          r.line.lstrip()[len(found.group(1)):].lstrip()[:60]))

    out.append("")
    out.append("## 9. 출력 줄 보기")
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        out.append("")
        out.append("### %s" % name)
        shown = collections.Counter()
        for r in pick[key]:
            if shown[r.docx] >= examples:
                continue
            shown[r.docx] += 1
            out.append("- `%s` `%s` 선언 %r 라벨 %r 횟수 %d"
                       % (os.path.basename(r.docx), r.path, r.lvl_text,
                          r.text, r.seen))
            out.append("  출력: %r" % r.line)
            if sum(shown.values()) >= examples * 4:
                break

    if dump:
        out.append("")
        out.append("## 10. `--dump %s` 전수" % dump)
        for r in rows:
            if _axis(r.seen) != dump and dump not in classes(r.lvl_text):
                continue
            out.append("- `%s` `%s` tag=%s/%s 선언 %r 라벨 %r 횟수 %d 줄 %r"
                       % (r.docx, r.path, r.tag, r.detail, r.lvl_text,
                          r.text, r.seen, r.line))

    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docx", nargs="*")
    ap.add_argument("--paths", help="경로 목록 파일. 공백 든 이름 때문에 있다")
    ap.add_argument("--examples", type=int, default=3)
    ap.add_argument("--dump", default="")
    args = ap.parse_args(argv)

    paths = list(args.docx)
    if args.paths:
        with io.open(args.paths, encoding="utf-8") as handle:
            paths += [x.rstrip("\n") for x in handle if x.strip()]
    if not paths:
        base = os.path.join(ROOT, "00_test")
        for here, _, names in os.walk(base):
            for name in sorted(names):
                if name.endswith(".docx") and not name.startswith("~$"):
                    paths.append(os.path.join(here, name))
        paths.sort()

    sys.stdout.write(run(paths, args.examples, args.dump))
    return 0


if __name__ == "__main__":
    sys.exit(main())
