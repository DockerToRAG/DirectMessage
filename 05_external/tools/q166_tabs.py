# -*- coding: utf-8 -*-
"""Q-166 — 번호 뒤가 아닌 자리에 탭이 있는 문단을 제목 후보에서 빼는 안 (F-157).

**측정 전용**이다. 제품 · 검사기 · 정답지 · 결정 기록을 바꾸지 않는다. 안은
**이 프로세스 안에서만** 넣는다 — 사본 제품의 `headings._signals` 를 감싸
반대 증거 이름 하나(`T4`)를 더하고 `headings._AGAINST` 에 그 이름을 더한다.
문서 하나를 안 없이 한 번 · 안을 넣고 한 번 변환한 뒤 곧바로 되돌린다.
파일은 하나도 고치지 않는다.

    # 454경로 — 안을 넣지 않은 값과 넣은 값을 견주어 결과를 쓴다
    python3 -I -B 05_external/tools/q166_tabs.py run \\
        --src <사본의 03_src> --tree <묶음 해시> \\
        [--ref <levels .tsv>] [--cli <CLI 해시 목록>] \\
        <경로 목록> <결과 .txt> <결과 .tsv> <사람 확인 목록 .md> <기준 해시 .txt>

    # 판정과 출력 해시만 적는다 — 다른 커밋의 사본으로 Q-164 사례를 뜬다
    python3 -I -B 05_external/tools/q166_tabs.py levels \\
        --src <사본의 03_src> --tree <묶음 해시> <경로 목록> <적을 .tsv>

끝값은 사용법이 틀렸거나 사본 확인 · 변환에 걸렸을 때만 0 이 아니다 — 판정은
결과 파일에 쓰고 종료 코드로 내지 않는다.

## 제품은 사본으로 읽는다

`--src` · `--tree` 는 제품을 import 하기 **전에** `sys.argv` 에서 꺼낸다.
`--src` 를 git 의 tree 객체 규칙으로 다시 센 해시가 `--tree` 로 시작하지
않으면 멈춘다. import 된 `word2md` 가 `--src` 밖에서 왔으면 멈춘다. 해시(처음
· 끝)와 적재 자리는 표준오류로 찍는다 — `word2md` 는 `__init__.py` 가 없는
이름공간 꾸러미라 `__file__` 이 없으므로 `__path__` 와 쓰는 모듈마다의
`__file__` 을 찍는다. 결과 파일에는 자리가 아니라 묶음 해시를 적는다. 목록의
상대 경로는 저장소 뿌리에서 연다.

## 판정 범위와 글자

판정 범위는 `pipeline.run` 의 `Labels.grades` 가 가진 문단이다 — 본문 · 표
칸 문단에서 글상자 문단을 뺀 것(`pipeline._outside_box`). 표 칸에는 파트
(머리말 · 꼬리말 · 메모 …) 안 표의 칸도 든다 — `walk` 가 표 안 문단을 `cell`
로 적는다. 문단 글자는 `_signals` 가 보는 `site.text.strip()` 이다.

## 탭 갈래

글자 안의 U+0009 하나하나를 자리로 가른다. **번호**는 `_own_number` 가 보는
줄 머리 번호다.

    T1a  줄 머리가 숫자(`_LEAD_DIGIT`)인 번호, 또는 머리 낱말(`_HEAD_WORD`) +
         숫자 마디의 번호 뒤의 공백 줄에 든 탭
    T1b  줄 머리가 숫자가 아닌 `_OTHER_NUMBER` 꼴(로마 숫자 · 글자 하나 ·
         괄호 · 한글 음절 · 둘레 문자) 뒤의 공백 줄에 든 탭
    T3   E8(`_TOC_TAIL`)의 걸린 자리 안의 탭
    T4   위가 아닌 탭

번호의 끝은 이렇게 정한다.

    숫자 머리     `_NUMBER_DIGIT` 의 끝 — 숫자 마디를 `.` · `-` 로 이은 것과
                  그 뒤 `.` · `)` 하나. `_SEGMENT` · `_DOTTED` 의 번호와
                  `_OTHER_NUMBER` 의 숫자 갈래를 덮는다
    머리 낱말     낱말 안에 숫자가 있으면(`제 N 장`) 낱말의 끝. 없으면 바로 뒤
                  `_HEAD_DIGITS` 의 끝과 그 뒤 `.` 하나. 숫자 마디가 없으면
                  번호가 아니다
    다른 번호 꼴  `_OTHER_NUMBER` 가 걸린 자리의 끝

"번호 뒤의 공백 줄" 은 번호의 끝부터 이어진 공백(`\\s`)이다 — 탭 사이의 공백을
허용하고 그 줄의 탭을 모두 번호 뒤로 본다. 번호 **안**의 탭(머리 낱말과 그 숫자
사이 · 괄호 안)도 그 번호의 갈래로 세고 따로 진단 수를 낸다. 한 탭이 번호 뒤와
T3 에 함께 걸리면 번호 뒤로 세고 겹친 수를 진단으로 낸다.

정의 밖이라 T4 로 세고 진단 수만 내는 자리가 둘 있다 — 숫자 없는 머리 낱말
(`Appendix`) 바로 뒤의 탭, 번호 끝 뒤 문장부호 한 글자(`SECTION 1:` 의 `:`)
다음 공백 줄의 탭.

## 안

선언 아닌 문단 가운데 **T4 탭이 하나라도 있는 것**에 반대 증거 `T4` 를 더한다
— E 신호처럼 문단 단위로 아님이고 꼴 통계에서 빠진다(`grade` 가 `_AGAINST` 를
보는 자리). 선언 제목은 `_signals` 를 거치지 않으므로 건드리지 않는다.

## 판정 · 상태

문단의 판정은 `(등급, 내림 사유, 묶음 앞 · 뒤, 제목 수준, 문서 제목, 정제
태그)` 다 — `Labels.grades` · `Labels.headings` · `Labels.refined` 에서
읽는다. 하나라도 다르면 "판정이 바뀐 문단" 이다. 상태 이름은 이렇다.

    선언 hN · 선언 빈 절 · 선언 아님    선언 문단 (`Grade.declared`)
    확정 hN · 약함 · 빈 절 · 아님       선언 아닌 문단
    묶음 앞 hN · 묶음 뒤                묶음(D-158)의 두 문단
    문서 제목                            `Label.title`

출력 줄의 세 갈래(양방향 표)는 **제목 줄**(제목 라벨 · 묶음 뒤) · **약함**
(약함 · 빈 절) · **그 밖**이다.

## 까닭 — 판정이 바뀐 문단마다 하나

    빠짐       선언 아님 · T4 있음 · 앞 등급이 확정이나 약함 — 안이 직접 뺀 것
    묶음       묶음 앞 · 뒤가 바뀜
    빈 절      내림 사유가 바뀜
    D1 연쇄    등급이 바뀌고 그 문단의 D1 이 바뀜
    D3 연쇄    등급이 바뀌고 그 문단의 D3 이 바뀜
    꼴 통계    등급이 바뀌고 D1 · D3 은 그대로인 꼴 구성원 — 꼴의 구성원이
               빠져 과반이 바뀐 몫
    등급 그 밖  위가 아닌 등급 변화
    수준만     제목 수준만 바뀜 — 선언 제목이 없는 문서(크기 서열 · D-134 ②)와
               있는 문서(눈금 기준)를 가른다
    태그만     정제 태그만 바뀜

차례가 우선이다 — 앞의 것에 걸리면 뒤의 것으로 세지 않는다. 한 문단이 함께
바꾼 것들은 `.tsv` 의 `aspects` 열에 모두 적는다.

## 출력 줄

출력이 바뀐 문서는 두 출력을 `SequenceMatcher(autojunk=False)` 로 줄 단위로
견준다. 바뀐 덩어리의 앞 · 뒤 줄 수가 같으면 줄끼리 짝지어 **꼴 전이**(줄 머리
표지로 가른 꼴 — hN · 굵은 줄 · 글 · 목록 · 인용 · 표 · 쪽 표지 · 빈 줄)와 표지를
걷은 글자가 같은지를 센다. 짝이 없는 줄은 `(없음)` 쪽에 센다. 쪽 표지 줄은
`[Page_N]` 꼴 줄의 차례로, 낱말은 쪽 표지 줄 · 줄 머리 인용 표지 · 막음 · `#` ·
`*` 를 뺀 다중집합으로 견준다. 사람 확인 목록의 전후 줄도 같은 덩어리를 찍는다.

## Q-164 사례

`levels` 가 다른 커밋의 사본으로 뜬 판정과 출력 해시(`--ref`)를 받으면, 사례
문서(`STUDY`)의 모든 판정 범위 문단을 그것과 견준다 — 지금 · 안 각각 Q-164
앞과 다른 문단과 출력 해시가 같은지.

## 출력

    결과 .txt   원문 글자 없음 — 경로 · 블록 · 수 · 해시만
    결과 .tsv   판정이 바뀐 문단과 탭이 든 선언 아닌 확정 · 약함 문단 — 원문
                글자 없음. 탭이 든 문단 전부의 수는 결과 .txt 의 1 절이 갖는다
    사람 확인   원문 글자(머리 60자 · 탭은 `⇥`)와 출력 줄 전후. 저장소 밖에
                둔다(커밋하지 않는다). 출력 줄 전후는 문서 30 까지
    기준 해시   안을 넣지 않은 변환 출력의 sha256 — `sha256  경로` 한 줄씩.
                `--cli` 는 같은 꼴의 파일(사본 제품 CLI 의 출력 해시)이고
                주면 둘을 견준 수를 결과에 적는다
"""

from __future__ import annotations

import collections
import difflib
import hashlib
import importlib
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = (
    "사용법: q166_tabs.py run --src <사본의 03_src> --tree <묶음 해시> "
    "[--ref <levels .tsv>] [--cli <CLI 해시 목록>] <경로 목록> <결과 .txt> "
    "<결과 .tsv> <사람 확인 목록 .md> <기준 해시 .txt>\n"
    "       q166_tabs.py levels --src <사본의 03_src> --tree <묶음 해시> "
    "<경로 목록> <적을 .tsv>")
# 안이 더하는 반대 증거의 이름 — 제품에 없는 이름이다
NAME = "T4"
KINDS = ("T1a", "T1b", "T3", "T4")
# 하네스 · 골든 네 문서 (`00_test/*.golden.md`)
CASES = ("L1_naive_spec", "L1_spec02", "L2_complex_spec", "L2_math_spec")
# Q-164 사례 — (문서 이름에 든 글자, 볼 블록)
STUDY = (("9b699ede", ("body[69]", "body[21]", "body[24]", "body[77]")),
         ("pandoc/fixtures/0_level_headers", ("body[9]", "body[12]")),
         ("pandoc/repo/test/docx/0_level_headers", ("body[9]", "body[12]")))
# 사람 확인 목록 — 출력 줄 전후를 싣는 문서 수 · 문단 머리 글자 수
DIFF_DOCS = 30
HEAD = 60
CAUSES = ("빠짐 · 확정→아님", "빠짐 · 묶음 앞→아님", "빠짐 · 묶음 뒤→아님",
          "빠짐 · 약함→아님", "빠짐 · 빈 절→아님", "묶음", "빈 절",
          "D1 연쇄", "D3 연쇄", "꼴 통계", "등급 그 밖",
          "수준만 · 크기 서열", "수준만 · 눈금 기준", "태그만")
ROWS3 = ("제목 줄", "약함", "그 밖")
PAGE_LINE = re.compile(r"^\[Page_\d+(?:-\d+)?\]$")
# 숫자 머리 번호의 끝 — 숫자 마디를 `.` · `-` 로 이은 것과 그 뒤 `.` · `)` 하나
_NUMBER_DIGIT = re.compile(r"\s*\d+(?:[.\-]\d+)*(?:[.)）]|\s*[)）])?")
_DOT = re.compile(r"\.?")
_GAP = re.compile(r"\s*")
_ESCAPE = re.compile(r"\\([!-/:-@\[-`{-~])")
_HEADING = re.compile(r"^(#{1,6}) ")
_PUNCT = re.compile(r"[^\w\s]")
_QUOTE = re.compile(r"^(?:>\s?)+")
_LIST = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q152_order.tree_hash` 와 같다. `__pycache__` 는 import 가 만드는 것이라
    뺀다.
    """
    entries = []
    for name in os.listdir(path):
        if name == "__pycache__":
            continue
        full = os.path.join(path, name)
        if os.path.isdir(full):
            entries.append((name + "/", b"40000", name,
                            bytes.fromhex(tree_hash(full))))
            continue
        with open(full, "rb") as handle:
            data = handle.read()
        mode = b"100755" if os.stat(full).st_mode & 0o100 else b"100644"
        entries.append((name, mode, name,
                        hashlib.sha1(b"blob %d\0" % len(data) + data).digest()))
    entries.sort(key=lambda entry: entry[0].encode("utf-8"))
    body = b"".join(mode + b" " + name.encode("utf-8") + b"\0" + digest
                    for _, mode, name, digest in entries)
    return hashlib.sha1(b"tree %d\0" % len(body) + body).hexdigest()


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _short(path: str) -> str:
    """결과에 적는 문서 이름 — NFC 경로에서 `05_external/data/` 를 뗀 것.
    받은 코퍼스의 해시 이름은 앞 16 글자다."""
    path = _nfc(path)
    name = os.path.basename(path)
    if re.fullmatch(r"[0-9a-f]{64}\.docx", name):
        return name[:16]
    prefix = "05_external/data/"
    return path[len(prefix):] if path.startswith(prefix) else path


def _print_of(paths) -> str:
    """목록의 지문 — NFC 경로를 정렬해 이은 글의 sha256 앞 16 글자."""
    joined = "\n".join(sorted(_nfc(p) for p in paths))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def _paths(listfile: str):
    with open(listfile, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip()]


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ── 사본 ─────────────────────────────────────────────────────────────────


def _take(argv):
    """`--src` · `--tree` · `--ref` · `--cli` 를 꺼내고 사본을 확인한 뒤
    경로 항목의 맨 앞에 넣는다. **제품 import 전에** 부른다."""
    found = {"--src": None, "--tree": None, "--ref": None, "--cli": None}
    rest = []
    index = 2
    while index < len(argv):
        if argv[index] in found and index + 1 < len(argv):
            found[argv[index]] = argv[index + 1]
            index += 2
            continue
        rest.append(argv[index])
        index += 1
    src, tree = found["--src"], found["--tree"]
    if not src or not tree or not os.path.isdir(os.path.join(src, "word2md")):
        raise SystemExit(USAGE)
    src = os.path.realpath(src)
    got = tree_hash(src)
    if len(tree) < 7 or not got.startswith(tree.lower()):
        raise SystemExit("--src 의 묶음 해시 %s 가 --tree %s 와 다르다"
                         % (got, tree))
    sys.path.insert(0, src)
    return src, got, found["--ref"], found["--cli"], rest


def _product(src: str):
    """사본 제품의 모듈들. 어느 모듈이든 `src` 밖에서 왔으면 멈춘다.

    `word2md` 는 `__init__.py` 가 없는 이름공간 꾸러미라 `__file__` 이
    `None` 이다 — `__path__` 와 쓰는 모듈마다의 `__file__` 을 찍고 본다.
    """
    word2md = importlib.import_module("word2md")
    mods = [importlib.import_module(name) for name in (
        "word2md.__main__", "word2md.dla.pipeline", "word2md.dla.headings",
        "word2md.dla.walk")]
    places = [os.path.realpath(where) for where in word2md.__path__]
    places += [os.path.realpath(mod.__file__) for mod in mods]
    for where in places:
        sys.stderr.write("적재: %s\n" % where)
        if not where.startswith(src + os.sep):
            raise SystemExit("word2md 가 사본 밖에서 왔다: " + where)
    return tuple(mods)


# ── 탭 갈래 ──────────────────────────────────────────────────────────────


def tab_kinds(text: str, h) -> dict:
    """`text` 안 탭의 갈래별 수와 진단 (모듈 머리말 "탭 갈래").

    `h` 는 사본의 `headings` 모듈이다 — 번호의 꼴은 제품의 정규식으로 본다.
    """
    tabs = [i for i, ch in enumerate(text) if ch == "\t"]
    out = {kind: 0 for kind in KINDS}
    out.update(total=len(tabs), inside=0, overlap=0, bare_head=0, punct=0,
               first=-1)
    if not tabs:
        return out
    start = end = None
    kind = ""
    if h._LEAD_DIGIT.match(text):
        start, end, kind = 0, _NUMBER_DIGIT.match(text).end(), "T1a"
    else:
        head = h._HEAD_WORD.match(text)
        if head is not None:
            if h._DIGITS.search(head.group(1)):
                start, end, kind = 0, head.end(), "T1a"
            else:
                after = h._HEAD_DIGITS.match(text, head.end())
                if after is not None:
                    start, kind = 0, "T1a"
                    end = _DOT.match(text, after.end()).end()
                else:
                    # 숫자 없는 머리 낱말 바로 뒤의 탭 — T4 로 세고 진단만
                    gap = _GAP.match(text, head.end()).end()
                    out["bare_head"] = sum(1 for i in tabs
                                           if head.end() <= i < gap)
        if end is None:
            other = h._OTHER_NUMBER.match(text)
            if other is not None:
                start, end, kind = 0, other.end(), "T1b"
    number = set()
    if end is not None:
        gap = _GAP.match(text, end).end()
        number = {i for i in tabs if start <= i < gap}
        out["inside"] = sum(1 for i in tabs if i < end)
        # 번호 끝 뒤에 문장부호 한 글자(`SECTION 1:` 의 `:`)가 오고 그 뒤 공백
        # 줄에 든 탭 — 정의대로 T4 로 세고 진단만 낸다
        if gap == end and _PUNCT.match(text, end):
            after = _GAP.match(text, end + 1).end()
            out["punct"] = sum(1 for i in tabs if end + 1 <= i < after)
    tail = h._TOC_TAIL.search(text)
    toc = ({i for i in tabs if tail.start() <= i < tail.end()}
           if tail is not None else set())
    out["overlap"] = len(number & toc)
    for i in tabs:
        if i in number:
            out[kind] += 1
        elif i in toc:
            out["T3"] += 1
        else:
            out["T4"] += 1
    # 첫 탭이 번호 뒤도 T3 도 아니고 그 앞이 공백 없는 한 덩어리인가 — 진단
    first = tabs[0]
    if first not in number and first not in toc:
        out["first"] = 1 if not re.search(r"\s", text[:first]) else 0
    return out


def _mark(counts: dict) -> str:
    """탭 갈래의 짧은 글자 — `T1a1 T4x2` 꼴. 진단은 뺀다."""
    return " ".join("%s×%d" % (kind, counts[kind])
                    for kind in KINDS if counts[kind]) or "-"


# ── 변환과 안 ────────────────────────────────────────────────────────────


class _Spy:
    """`pipeline.run` 을 감싸 마지막 문서와 라벨을 받는다 — 결과는 그대로."""

    def __init__(self, pipeline) -> None:
        self.real = pipeline.run
        self.doc = self.labels = None
        pipeline.run = self

    def __call__(self, doc, *args, **kwargs):
        labels = self.real(doc, *args, **kwargs)
        self.doc, self.labels = doc, labels
        return labels


class _Proposal:
    """안 — 선언 아닌 문단에 T4 탭이 있으면 반대 증거 `T4` 를 더한다."""

    def __init__(self, h) -> None:
        self.h = h
        self.signals = h._signals
        self.against = h._AGAINST

    def __enter__(self):
        h, real = self.h, self.signals

        def signals(site, stat, book, blocked, caption):
            found = real(site, stat, book, blocked, caption)
            if tab_kinds(site.text.strip(), h)["T4"]:
                found = list(found) + [NAME]
            return found

        h._signals = signals
        h._AGAINST = self.against + (NAME,)
        return self

    def __exit__(self, *exc) -> None:
        self.h._signals = self.signals
        self.h._AGAINST = self.against


def _state(grade, label, tag: str) -> tuple:
    """판정 — 모듈 머리말 "판정 · 상태" 의 튜플."""
    return (grade.grade, grade.why, grade.joins, grade.joined,
            label.level if label is not None else 0,
            bool(label is not None and label.title), tag)


def _name(grade, label) -> str:
    """상태 이름 (모듈 머리말)."""
    if label is not None and label.title:
        return "문서 제목"
    level = " h%d" % label.level if label is not None else ""
    if grade.joined:
        return "묶음 뒤"
    if grade.joins and label is not None:
        return "묶음 앞" + level
    if grade.declared:
        if label is not None:
            return "선언" + level
        return "선언 빈 절" if grade.why else "선언 아님"
    if grade.grade == "confirmed":
        return "확정" + level if label is not None else "확정(라벨 없음)"
    if grade.grade == "weak":
        return "빈 절" if grade.why else "약함"
    return "아님"


def _three(grade, label) -> str:
    """출력 줄의 세 갈래 — 제목 줄 · 약함 · 그 밖."""
    if label is not None or grade.joined:
        return "제목 줄"
    if grade.grade == "weak":
        return "약함"
    return "그 밖"


def _read(spy, walk, md: str) -> dict:
    """한 번의 변환에서 문단마다 판정을 읽는다."""
    doc, labels = spy.doc, spy.labels
    # 판정 범위에는 파트(머리말 · 메모 …) 안 표 칸 문단도 든다 — `walk` 가
    # 표 안 문단의 `container` 를 `cell` 로 적고 `_outside_box` 가 그것을 받는다
    sites = {site.path: site
             for site in walk.paragraphs(doc) + walk.parts(doc)}
    heads = {item.path: item for item in labels.headings}
    tags = {}
    for node in labels.refined:
        # 제목 노드의 `detail` 은 수준이다 — 수준은 판정의 다른 칸이 센다
        plain = node.tag in ("heading", "title") or not node.detail
        tags.setdefault(node.path, node.tag if plain
                        else "%s/%s" % (node.tag, node.detail))
    rows = collections.OrderedDict()
    for grade in labels.grades:
        label = heads.get(grade.path)
        rows[grade.path] = {
            "grade": grade, "label": label,
            "state": _state(grade, label, tags.get(grade.path, "")),
            "name": _name(grade, label), "three": _three(grade, label),
            "text": sites[grade.path].text.strip(),
            "signals": grade.signals, "cls": grade.cls}
    declared = any(item.source == "declared" for item in labels.headings)
    return {"rows": rows, "md": md, "declared": declared}


def _cause(before: dict, after: dict, kinds: dict, declared: bool) -> tuple:
    """판정이 바뀐 문단의 까닭과 함께 바뀐 것들 (모듈 머리말 "까닭")."""
    g0, g1 = before["grade"], after["grade"]
    s0, s1 = before["state"], after["state"]
    aspects = []
    if s0[0] != s1[0]:
        aspects.append("등급")
    if s0[1] != s1[1]:
        aspects.append("빈 절")
    if s0[2:4] != s1[2:4]:
        aspects.append("묶음")
    for name in ("D1", "D3"):
        if (name in before["signals"]) != (name in after["signals"]):
            aspects.append(name)
    if s0[4:6] != s1[4:6]:
        aspects.append("수준")
    if s0[6] != s1[6]:
        aspects.append("태그")
    if not g0.declared and kinds["T4"] and g0.grade in ("confirmed", "weak"):
        if g1.grade:
            # 안이 뺀 문단은 아님이어야 한다 — 아니면 까닭 표에 따로 드러난다
            return "빠짐인데 등급이 남음", aspects
        name = before["name"]
        for key in ("확정", "묶음 앞", "묶음 뒤", "약함", "빈 절"):
            if name.startswith(key):
                return "빠짐 · %s→아님" % key, aspects
        return "빠짐 · %s→아님" % name, aspects
    if "묶음" in aspects:
        return "묶음", aspects
    if "빈 절" in aspects:
        return "빈 절", aspects
    if "등급" in aspects:
        if "D1" in aspects:
            return "D1 연쇄", aspects
        if "D3" in aspects:
            return "D3 연쇄", aspects
        if before["cls"]:
            return "꼴 통계", aspects
        return "등급 그 밖", aspects
    if "수준" in aspects:
        return ("수준만 · 눈금 기준" if declared else "수준만 · 크기 서열"), \
            aspects
    return "태그만", aspects


def _line_kind(line: str) -> str:
    """출력 줄의 꼴 — 줄 머리 표지로만 가른다."""
    if not line.strip():
        return "빈 줄"
    if PAGE_LINE.match(line):
        return "쪽 표지"
    found = _HEADING.match(line)
    if found:
        return "h%d" % len(found.group(1))
    if line.startswith("|"):
        return "표"
    if line.startswith(">"):
        return "인용"
    if _LIST.match(line):
        return "목록"
    if (len(line.strip()) > 4 and line.startswith("**")
            and line.rstrip().endswith("**")):
        return "굵은 줄"
    return "글"


def _bare(line: str) -> str:
    """줄의 글자 — 제목 표지 · 막음 · `*` 를 걷고 공백을 하나로."""
    line = _ESCAPE.sub(r"\1", _HEADING.sub("", line)).replace("*", "")
    return " ".join(line.split())


def _opcodes(md0: str, md1: str):
    """두 출력의 줄 차이 — `SequenceMatcher(autojunk=False)` 의 바뀐 덩어리."""
    one, two = md0.split("\n"), md1.split("\n")
    matcher = difflib.SequenceMatcher(None, one, two, autojunk=False)
    return one, two, [code for code in matcher.get_opcodes()
                      if code[0] != "equal"]


def _forms(md0: str, md1: str) -> collections.Counter:
    """출력 줄의 꼴 전이 — `(앞 꼴 → 뒤 꼴, 글자 같음)` 의 수. 짝 없는 줄은
    `(없음)` 쪽에 세고 글자 칸은 `None` 이다."""
    one, two, codes = _opcodes(md0, md1)
    out = collections.Counter()
    for tag, i1, i2, j1, j2 in codes:
        if tag == "replace" and i2 - i1 == j2 - j1:
            for left, right in zip(one[i1:i2], two[j1:j2]):
                out[("%s → %s" % (_line_kind(left), _line_kind(right)),
                     _bare(left) == _bare(right))] += 1
            continue
        for left in one[i1:i2]:
            out[("%s → (없음)" % _line_kind(left), None)] += 1
        for right in two[j1:j2]:
            out[("(없음) → %s" % _line_kind(right), None)] += 1
    return out


def _words(md: str) -> collections.Counter:
    """출력의 낱말 다중집합 — 쪽 표지 줄을 빼고 줄 머리 인용 표지를 떼고
    막음(`\\`)을 풀고 `#` · `*` 를 지운 뒤 공백으로 자른다."""
    out = collections.Counter()
    for line in md.split("\n"):
        if PAGE_LINE.match(line):
            continue
        line = _ESCAPE.sub(r"\1", _QUOTE.sub("", line))
        out.update(line.replace("#", "").replace("*", "").split())
    return out


class _Failed(Exception):
    """제품의 변환이 예외를 냈다 — 이 도구의 결함과 가른다."""


def _convert(convert, full: str) -> str:
    """제품 변환 하나. 제품의 예외만 `_Failed` 로 바꾼다."""
    try:
        return convert(full)[0]
    except Exception as exc:                              # noqa: BLE001
        raise _Failed("%s: %r" % (type(exc).__name__, exc)) from exc


def _measure(path: str, convert, spy, walk, h) -> dict:
    """문서 하나 — 안 없이 · 안을 넣고 한 번씩 변환해 견준다."""
    full = os.path.join(ROOT, path)
    md0 = _convert(convert, full)
    base = _read(spy, walk, md0)
    proposal = _Proposal(h)
    with proposal:
        md1 = _convert(convert, full)
        test = _read(spy, walk, md1)
    if h._signals is not proposal.signals or NAME in h._AGAINST:
        raise SystemExit("안을 되돌리지 못했다: " + path)
    paras = []
    for where, before in base["rows"].items():
        after = test["rows"][where]
        kinds = tab_kinds(before["text"], h)
        changed = before["state"] != after["state"]
        if not kinds["total"] and not changed:
            continue
        cause, aspects = (_cause(before, after, kinds, base["declared"])
                          if changed else ("", []))
        paras.append({"path": where, "kinds": kinds, "before": before,
                      "after": after, "changed": changed, "cause": cause,
                      "aspects": aspects})
    if len(base["rows"]) != len(test["rows"]):
        raise SystemExit("판정 범위 문단 수가 다르다: " + path)
    pages0 = [line for line in md0.split("\n") if PAGE_LINE.match(line)]
    pages1 = [line for line in md1.split("\n") if PAGE_LINE.match(line)]
    same = md0 == md1
    # 출력이 그대로인 문서는 글을 들고 있지 않는다 — 전후 줄을 낼 일이 없다
    return {"path": path, "short": _short(path),
            "md0": "" if same else md0, "md1": "" if same else md1,
            "sha0": _sha(md0), "sha1": _sha(md1),
            "scope": len(base["rows"]), "declared": base["declared"],
            "paras": paras, "pages_same": pages0 == pages1,
            "words_same": _words(md0) == _words(md1),
            "forms": collections.Counter() if same else _forms(md0, md1),
            # Q-164 사례 문서는 모든 문단의 상태를 든다 — Q-164 앞과 견준다
            "names": ((_names(base), _names(test))
                      if any(needle in _nfc(path) for needle, _ in STUDY)
                      else None)}


def _names(got: dict) -> dict:
    """판정 범위 문단마다 상태 이름."""
    return {where: row["name"] for where, row in got["rows"].items()}


# ── 결과 ─────────────────────────────────────────────────────────────────


def _cell(rows) -> str:
    """`문단 / 문서` 칸."""
    rows = list(rows)
    return "%d / %d" % (len(rows), len({doc for doc, _ in rows}))


def _grade_col(para: dict) -> str:
    """측정 1 의 등급 칸 — 확정 · 약함 · 빈 절 · 아님 (선언은 선언 제목 ·
    선언 빈 절 · 선언 아님을 같은 칸에)."""
    grade = para["before"]["grade"]
    if grade.grade == "confirmed":
        return "확정"
    if grade.grade == "weak":
        return "빈 절" if grade.why else "약함"
    return "아님"


def _table(lines, head, rows) -> None:
    width = [max(len(str(row[i])) for row in [head] + rows)
             for i in range(len(head))]
    for row in [head] + rows:
        lines.append("  " + "  ".join(str(cell).ljust(width[i])
                                      if i == 0 else str(cell).rjust(width[i])
                                      for i, cell in enumerate(row)).rstrip())


def _load_ref(path: str):
    """`levels` 가 적은 .tsv — `(묶음 해시, {(문서, 블록): 상태 이름},
    {문서: 출력 sha256})`."""
    tree, out, mds = "", {}, {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if line.startswith("# tree "):
                tree = line[len("# tree "):]
                continue
            if line.startswith("# md\t"):
                _, doc, digest = line.split("\t")
                mds[doc] = digest
                continue
            if not line or line.startswith("#") or line.startswith("doc\t"):
                continue
            doc, where, name = line.split("\t")[:3]
            out[(doc, where)] = name
    return tree, out, mds


def _report(docs, tree: str, paths, failed, ref, cli, out_txt: str,
            out_tsv: str, out_md: str, out_hash: str) -> None:
    lines = []
    add = lines.append
    tabbed = [(doc, para) for doc in docs for para in doc["paras"]
              if para["kinds"]["total"]]
    changed = [(doc, para) for doc in docs for para in doc["paras"]
               if para["changed"]]
    moved = [doc for doc in docs if doc["sha0"] != doc["sha1"]]
    scope = sum(doc["scope"] for doc in docs)

    add("Q-166 — 번호 뒤가 아닌 자리에 탭이 있는 문단을 제목 후보에서 빼는 안 "
        "(측정만 · F-157)")
    add("")
    add("제품: 03_src 묶음 %s (git archive 사본 · 안은 도구 프로세스 안에서만 "
        "넣는다 — 파일은 그대로)" % tree)
    add("경로 목록: %d 경로 · 지문 %s · 변환 실패 %d"
        % (len(paths), _print_of(paths), len(failed)))
    for path in failed:
        add("  실패: %s" % _short(path))
    joined = "".join("%s  %s\n" % (doc["sha0"], _nfc(doc["path"]))
                     for doc in docs)
    add("안을 넣지 않은 출력의 해시 목록(기준 해시 파일) sha256: %s"
        % _sha(joined))
    if cli is not None:
        same = sum(1 for doc in docs if cli.get(_nfc(doc["path"]))
                   == doc["sha0"])
        differ = sum(1 for doc in docs if _nfc(doc["path"]) in cli
                     and cli[_nfc(doc["path"])] != doc["sha0"])
        absent = sum(1 for doc in docs if _nfc(doc["path"]) not in cli)
        add("안을 넣지 않은 값 = 지금 제품: 사본 제품 CLI 출력 해시와 같다 %d · "
            "다르다 %d · CLI 쪽 없음 %d (문서 %d)"
            % (same, differ, absent, len(docs)))
    add("")
    add("모든 수는 이 파일을 낸 명령(끝 절)의 출력이다. 원문 글자는 싣지 않는다 "
        "— 경로 · 블록 · 수 · 해시만. 원문은 사람 확인 목록(저장소 밖)에 있다.")
    add("")

    # ── 1 ──
    add("## 1. 탭이 든 문단 — 선언 · 선언 아님 × 갈래 × 지금 등급")
    add("")
    add("분모: 판정 범위(`Labels.grades`) 문단 %d · 문서 %d. 그 가운데 탭이 든 "
        "문단 %s(문단 / 문서). 칸은 `문단 / 문서` 다. 한 문단이 갈래 여럿을 "
        "가지면 그 갈래 줄마다 센다 — 갈래 줄의 합은 '탭 있음' 보다 크다."
        % (scope, len(docs), _cell((d["path"], 0) for d, _ in tabbed)))
    add("")
    for declared, title, cols in (
            (False, "선언 아닌 문단", ("확정", "약함", "빈 절", "아님")),
            (True, "선언 문단 — 확정 = 선언 제목 · 빈 절 = 선언 빈 절 · "
             "아님 = 선언 아님", ("확정", "약함", "빈 절", "아님"))):
        add("### %s" % title)
        add("")
        group = [(doc, para) for doc, para in tabbed
                 if para["before"]["grade"].declared == declared]
        body = []
        for kind in KINDS + ("탭 있음",):
            row = [kind]
            for col in cols + ("합",):
                pick = [(doc["path"], para["path"]) for doc, para in group
                        if (kind == "탭 있음" or para["kinds"][kind])
                        and (col == "합" or _grade_col(para) == col)]
                row.append(_cell(pick))
            body.append(row)
        _table(lines, ["갈래"] + list(cols) + ["합"], body)
        add("")
    add("### 갈래 조합 — 선언 아닌 문단 (겹침 없음)")
    add("")
    combo = collections.defaultdict(list)
    for doc, para in tabbed:
        if para["before"]["grade"].declared:
            continue
        key = "+".join(kind for kind in KINDS if para["kinds"][kind])
        combo[(key, _grade_col(para))].append((doc["path"], para["path"]))
    keys = sorted({key for key, _ in combo})
    body = [[key] + [_cell(combo.get((key, col), ()))
                     for col in ("확정", "약함", "빈 절", "아님")]
            for key in keys]
    _table(lines, ["조합", "확정", "약함", "빈 절", "아님"], body)
    add("")
    add("### 진단 — 정의의 가장자리 (탭 수 / 문단 수 / 문서 수)")
    add("")

    def diag(key: str, pick=lambda para: True):
        hit = [(doc["path"], para) for doc, para in tabbed
               if para["kinds"][key] > 0 and pick(para)]
        return "%d / %d / %d" % (sum(para["kinds"][key] for _, para in hit),
                                 len(hit), len({doc for doc, _ in hit}))

    undeclared = lambda para: not para["before"]["grade"].declared  # noqa
    add("  번호 안의 탭(머리 낱말과 그 숫자 사이 · 괄호 안) — 번호 갈래로 셈: "
        "%s" % diag("inside"))
    add("  번호 뒤이면서 T3 에도 걸린 탭 — 번호 뒤로 셈: %s" % diag("overlap"))
    add("  숫자 없는 머리 낱말 바로 뒤의 탭 — T4 로 셈: %s" % diag("bare_head"))
    candidate = lambda para: (undeclared(para)  # noqa: E731
                              and para["before"]["grade"].grade)
    add("    그 가운데 선언 아님 · 지금 확정이나 약함: %s"
        % diag("bare_head", candidate))
    add("  번호 끝 뒤 문장부호 한 글자(`SECTION 1:` 의 `:` 꼴) 다음 공백 줄의 탭 "
        "— T4 로 셈: %s" % diag("punct"))
    add("    그 가운데 선언 아님 · 지금 확정이나 약함: %s"
        % diag("punct", candidate))
    only = [(doc["path"], para) for doc, para in tabbed
            if candidate(para) and para["kinds"]["T4"]
            and para["kinds"]["T4"] == para["kinds"]["punct"]]
    add("    그 가운데 T4 가 모두 이 자리인 것(문장부호를 번호에 넣으면 안이 "
        "빼지 않는다) — 문단 / 문서: %d / %d"
        % (len(only), len({doc for doc, _ in only})))
    firsts = [(doc["path"], para) for doc, para in tabbed
              if para["kinds"]["first"] == 1]
    add("  첫 탭이 T4 이고 그 앞이 공백 없는 한 덩어리(번호로 읽지 못한 머리일 "
        "수 있다) — 문단 / 문서: %d / %d"
        % (len(firsts), len({doc for doc, _ in firsts})))
    firsts = [(doc, para) for doc, para in firsts if candidate(para)]
    add("    그 가운데 선언 아님 · 지금 확정이나 약함: %d / %d"
        % (len(firsts), len({doc for doc, _ in firsts})))
    t1b = [(doc, para) for doc, para in tabbed
           if para["kinds"]["T1b"] and candidate(para)]
    add("  T1b(안이 '번호 뒤' 로 보아 남긴다) 탭이 든 선언 아닌 확정 · 약함 문단 "
        "— 문단 / 문서: %d / %d (사람 확인 목록 ③)"
        % (len(t1b), len({doc["path"] for doc, _ in t1b})))
    t1b_t4 = [(doc, para) for doc, para in t1b if para["kinds"]["T4"]]
    add("    그 가운데 T4 도 있어 안이 빼는 것: %d" % len(t1b_t4))
    add("")

    # ── 2 ──
    add("## 2. 안을 넣은 값")
    add("")
    add("출력이 바뀐 문서: %d / %d" % (len(moved), len(docs)))
    add("  쪽 표지 줄(`[Page_N]` 꼴 줄의 차례)이 바뀐 문서: %d"
        % sum(1 for doc in moved if not doc["pages_same"]))
    add("  낱말 다중집합(쪽 표지 줄 · 줄 머리 `>` · 막음 · `#` · `*` 를 뺀 것)이 "
        "바뀐 문서: %d"
        % sum(1 for doc in moved if not doc["words_same"]))
    add("판정이 바뀐 문단: %s (문단 / 문서 · 분모 판정 범위 문단 %d)"
        % (_cell((doc["path"], 0) for doc, _ in changed), scope))
    nojudge = [doc for doc in moved
               if not any(para["changed"] for para in doc["paras"])]
    add("  출력이 바뀌었는데 판정이 바뀐 문단이 없는 문서: %d" % len(nojudge))
    nomove = [doc for doc in docs if doc["sha0"] == doc["sha1"]
              and any(para["changed"] for para in doc["paras"])]
    add("  판정이 바뀌었는데 출력이 그대로인 문서: %d" % len(nomove))
    add("")
    add("### 2-1 까닭 — 문단마다 하나 (차례가 우선 · 모듈 머리말)")
    add("")
    count = collections.Counter(para["cause"] for _, para in changed)
    body = [[cause, _cell((doc["path"], 0) for doc, para in changed
                          if para["cause"] == cause)] for cause in CAUSES]
    for cause in sorted(set(count) - set(CAUSES)):
        body.append([cause, _cell((doc["path"], 0) for doc, para in changed
                                  if para["cause"] == cause)])
    body.append(["합", _cell((doc["path"], 0) for doc, _ in changed)])
    _table(lines, ["까닭", "문단 / 문서"], body)
    add("")
    add("### 2-2 양방향 — 출력 줄의 세 갈래 앞 → 뒤 (직접 = 빠짐 · 연쇄 = 그 밖)")
    add("")
    body = []
    for one in ROWS3:
        for two in ROWS3:
            pick = [(doc, para) for doc, para in changed
                    if para["before"]["three"] == one
                    and para["after"]["three"] == two]
            direct = [(doc["path"], 0) for doc, para in pick
                      if para["cause"].startswith("빠짐")]
            chain = [(doc["path"], 0) for doc, para in pick
                     if not para["cause"].startswith("빠짐")]
            body.append(["%s → %s" % (one, two), _cell(direct),
                         _cell(chain)])
    _table(lines, ["앞 → 뒤", "직접", "연쇄"], body)
    # 제목 줄 → 제목 줄은 2-1 의 까닭으로 가른다 — 묶음 뒤 ↔ 제목 라벨의
    # 자리바꿈도 판정의 수준 칸(묶음 뒤는 0)을 바꾸므로 수준 칸으로 고르면
    # 수준만과 섞인다
    add("  요약 — 제목에서 빠지는 것(제목 줄 → 약함 · 그 밖) 직접 %s · 연쇄 %s / "
        "제목이 되는 것(약함 · 그 밖 → 제목 줄) 직접 %s · 연쇄 %s / 제목 줄 "
        "그대로 · 까닭 수준만 직접 %s · 연쇄 %s / 제목 줄 그대로 · 까닭 묶음 "
        "직접 %s · 연쇄 %s"
        % tuple(_cell((doc["path"], 0) for doc, para in changed
                      if sel(para) and (para["cause"].startswith("빠짐")
                                        == direct))
                for sel in (
                    lambda p: (p["before"]["three"] == "제목 줄"
                               and p["after"]["three"] != "제목 줄"),
                    lambda p: (p["before"]["three"] != "제목 줄"
                               and p["after"]["three"] == "제목 줄"),
                    lambda p: (p["before"]["three"] == "제목 줄"
                               and p["after"]["three"] == "제목 줄"
                               and p["cause"].startswith("수준만")),
                    lambda p: (p["before"]["three"] == "제목 줄"
                               and p["after"]["three"] == "제목 줄"
                               and p["cause"] == "묶음"))
                for direct in (True, False)))
    add("")
    add("### 2-3 상태 전이 — 앞 상태 → 뒤 상태 (문단 수 · 수준 글자는 뗀다)")
    add("")
    trans = collections.Counter()
    for _, para in changed:
        trans[(re.sub(r" h\d+$", "", para["before"]["name"]),
               re.sub(r" h\d+$", "", para["after"]["name"]),
               "직접" if para["cause"].startswith("빠짐") else "연쇄")] += 1
    body = [["%s → %s" % (one, two), kind, str(n)]
            for (one, two, kind), n in sorted(trans.items())]
    _table(lines, ["앞 → 뒤", "갈래", "문단"], body or [["(없음)", "-", "0"]])
    add("")
    add("### 2-4 출력 줄의 꼴 전이 — 바뀐 줄을 짝지어 앞 꼴 → 뒤 꼴 "
        "(`SequenceMatcher` · 줄 수가 같은 바뀐 덩어리만 짝짓는다)")
    add("")
    add("꼴은 줄 머리 표지로만 가른다 — hN 제목 · 굵은 줄(`**…**` 한 줄) · 글 · "
        "목록 · 인용 · 표 · 쪽 표지 · 빈 줄. '글자 같음' 은 제목 표지 · 막음 · "
        "`*` 를 걷은 글자가 같다는 뜻이다. 짝 없는 줄은 `(없음)` 쪽이다.")
    add("")
    forms = collections.Counter()
    where = collections.defaultdict(set)
    for doc in moved:
        for key, n in doc["forms"].items():
            forms[key] += n
            where[key].add(doc["path"])
    body = [[key, {True: "같음", False: "다름", None: "-"}[same], str(n),
             str(len(where[(key, same)]))]
            for (key, same), n in sorted(forms.items(),
                                         key=lambda kv: (kv[0][0],
                                                         str(kv[0][1])))]
    _table(lines, ["앞 꼴 → 뒤 꼴", "글자", "줄", "문서"],
           body or [["(없음)", "-", "0", "0"]])
    add("")
    add("### 2-5 출력이 바뀐 문서 — 판정이 바뀐 문단의 까닭 · 바뀐 줄 (-/+)")
    add("")
    body = []
    for doc in moved:
        _, _, codes = _opcodes(doc["md0"], doc["md1"])
        causes = collections.Counter(para["cause"] for para in doc["paras"]
                                     if para["changed"])
        body.append([doc["short"],
                     "선언 있음" if doc["declared"] else "선언 없음",
                     ", ".join("%s %d" % (cause, n)
                               for cause, n in sorted(causes.items())) or "-",
                     "%d/%d" % (sum(i2 - i1 for _, i1, i2, _, _ in codes),
                                sum(j2 - j1 for _, _, _, j1, j2 in codes)),
                     "그대로" if doc["pages_same"] else "바뀜"])
    _table(lines, ["문서", "선언", "까닭", "줄 -/+", "쪽 표지"],
           body or [["(없음)", "-", "-", "-", "-"]])
    add("")

    # ── 3 ──
    add("## 3. 빠지는 문단 가운데 목차가 가리키는 것 (A4a `_Toc` 책갈피 · A4b "
        "목차 항목 글자 · A5 손으로 친 목차 항목)")
    add("")
    gone = [(doc, para) for doc, para in changed
            if para["cause"].startswith("빠짐")]
    add("빠지는 문단(직접): %s" % _cell((doc["path"], 0) for doc, _ in gone))
    for name in ("A4a", "A4b", "A5"):
        pick = [(doc["path"], 0) for doc, para in gone
                if name in para["before"]["signals"]]
        add("  %s: %s" % (name, _cell(pick)))
    toc = [(doc, para) for doc, para in gone
           if set(para["before"]["signals"]) & {"A4a", "A4b", "A5"}]
    add("  셋 가운데 하나라도: %s" % _cell((doc["path"], 0) for doc, _ in toc))
    for doc, para in toc:
        add("    %s  %s  %s  %s" % (doc["short"], para["path"],
                                    para["before"]["name"],
                                    ",".join(name for name in ("A4a", "A4b",
                                                               "A5")
                                             if name in
                                             para["before"]["signals"])))
    add("  참고 — A6(제목 스타일에 걸린 자동 번호): %s"
        % _cell((doc["path"], 0) for doc, para in gone
                if "A6" in para["before"]["signals"]))
    numbered = [(doc, para) for doc, para in gone
                if set(para["before"]["signals"]) & {"C4", "D3"}]
    add("  참고 — C4(머리 낱말) · D3(번호 이어짐) 가운데 하나라도: %s"
        % _cell((doc["path"], 0) for doc, _ in numbered))
    for doc, para in numbered:
        add("    %s  %s  %s  %s  탭 %s · 문장부호 뒤 %d"
            % (doc["short"], para["path"], para["before"]["name"],
               ",".join(name for name in ("C4", "D3")
                        if name in para["before"]["signals"]),
               _mark(para["kinds"]), para["kinds"]["punct"]))
    add("")

    # ── 4 ──
    add("## 4. Q-164 사례 — 지금 → 안 (Q-164 앞)")
    add("")
    if ref is not None:
        add("Q-164 앞: 03_src 묶음 %s 의 판정과 출력(`levels` 로 뜬 것)"
            % ref[0])
    else:
        add("Q-164 앞: 재지 않았다 (`--ref` 없음)")
    add("")
    for needle, blocks in STUDY:
        found = [doc for doc in docs if needle in _nfc(doc["path"])]
        for doc in found:
            rows = {para["path"]: para for para in doc["paras"]}
            add("%s — 출력 %s · 판정이 바뀐 문단 %d"
                % (doc["short"], "바뀜" if doc["sha0"] != doc["sha1"]
                   else "그대로",
                   sum(1 for para in doc["paras"] if para["changed"])))
            others = [where for where in rows if rows[where]["changed"]
                      and where not in blocks]
            for where in list(blocks) + others:
                para = rows.get(where)
                if para is None:
                    add("  %-10s 판정 그대로 · 탭 없음" % where)
                    continue
                old = (ref[1].get((doc["short"], where), "?")
                       if ref is not None else "-")
                add("  %-10s %s → %s (Q-164 앞 %s) · 탭 %s · %s"
                    % (where, para["before"]["name"], para["after"]["name"],
                       old, _mark(para["kinds"]), para["cause"] or "그대로"))
            if ref is None or doc["names"] is None:
                continue
            before, after = doc["names"]
            prior = {where: ref[1].get((doc["short"], where), "?")
                     for where in before}
            add("  출력 sha256 앞 16: 지금 %s · 안 %s · Q-164 앞 %s — 안 = "
                "Q-164 앞: %s"
                % (doc["sha0"][:16], doc["sha1"][:16],
                   ref[2].get(doc["short"], "?")[:16],
                   "같다" if ref[2].get(doc["short"]) == doc["sha1"]
                   else "다르다"))
            for title, now in (("지금", before), ("안", after)):
                diff = [where for where in now if now[where] != prior[where]]
                add("  %s 판정이 Q-164 앞과 다른 문단: %d%s"
                    % (title, len(diff),
                       "".join(" · %s %s→%s" % (where, prior[where],
                                                now[where])
                               for where in diff)))
        if not found:
            add("%s — 목록에 없다" % needle)
    add("")

    # ── 5 ──
    add("## 5. 하네스 네 문서 · 골든 네 문서 (`00_test/*.golden.md`)")
    add("")
    for case in CASES:
        found = [doc for doc in docs
                 if _nfc(doc["path"]) == "00_test/%s.docx" % case]
        for doc in found:
            add("  %-18s 안 없이 %s · 안 %s · %s · 판정이 바뀐 문단 %d"
                % (case, doc["sha0"][:16], doc["sha1"][:16],
                   "같다" if doc["sha0"] == doc["sha1"] else "바뀜",
                   sum(1 for para in doc["paras"] if para["changed"])))
        if not found:
            add("  %-18s 목록에 없다" % case)
    add("")

    # ── 6 ──
    shown = moved[:DIFF_DOCS]
    add("## 6. 사람 확인 목록 (저장소 밖 · 커밋하지 않는다)")
    add("")
    add("  자리: 08_output/external/_Q166_제목전후.md")
    add("  ① 빠지는 문단 %d · ② 따라 바뀌는 문단 %d · ③ T1b 문단 %d · ④ 출력 줄 "
        "전후 — 문서 %d 가운데 %d 싣고 나머지 %d 은 수만"
        % (len(gone), len(changed) - len(gone), len(t1b), len(moved),
           len(shown), len(moved) - len(shown)))
    add("")

    # ── 7 ──
    add("## 7. 재현 — 저장소 뿌리에서")
    add("")
    add("  git archive <03_src 묶음이 %s 인 커밋> 03_src | tar -x -C <사본>"
        % tree[:8])
    if ref is not None:
        add("  git archive <03_src 묶음이 %s 인 커밋> 03_src | tar -x -C <사본 P>"
            % ref[0][:8])
    add("  find 05_external/data 00_test -name '*.docx' ! -name '~$*' "
        "| LC_ALL=C sort > <목록>")
    if ref is not None:
        add("  grep -E '9b699ede|0_level_headers' <목록> > <사례 목록>")
        add("  python3 -I -B 05_external/tools/q166_tabs.py levels --src "
            "<사본 P>/03_src --tree %s <사례 목록> <levels.tsv>" % ref[0][:8])
    if cli is not None:
        add("  while IFS= read -r p; do PYTHONPATH=<사본>/03_src python3 -B -m "
            "word2md \"$p\" -o <out.md> && printf '%s  %s\\n' \"$(shasum -a 256 "
            "<out.md> | cut -c1-64)\" \"$p\"; done < <목록> > <CLI 해시>")
    add("  python3 -I -B 05_external/tools/q166_tabs.py run --src <사본>/03_src "
        "--tree %s%s%s <목록> 05_external/results/Q166_report.txt "
        "05_external/results/Q166_report.tsv "
        "08_output/external/_Q166_제목전후.md <기준 해시>"
        % (tree[:8], " --ref <levels.tsv>" if ref is not None else "",
           " --cli <CLI 해시>" if cli is not None else ""))
    add("")

    with open(out_txt, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")

    # ── .tsv ──
    tsv = ["# Q-166 — 03_src 묶음 %s · 판정이 바뀐 문단과 탭이 든 선언 아닌 "
           "확정 · 약함 문단 · 원문 글자 없음" % tree,
           "\t".join(("doc", "path", "declared", "T1a", "T1b", "T3", "T4",
                      "inside", "overlap", "bare_head", "punct", "before",
                      "after", "changed", "cause", "aspects",
                      "signals_before"))]
    for doc in docs:
        for para in doc["paras"]:
            kinds = para["kinds"]
            grade = para["before"]["grade"]
            if not para["changed"] and (grade.declared or not grade.grade):
                continue
            tsv.append("\t".join((
                doc["short"], para["path"],
                "1" if para["before"]["grade"].declared else "0",
                *(str(kinds[key]) for key in KINDS + (
                    "inside", "overlap", "bare_head", "punct")),
                para["before"]["name"], para["after"]["name"],
                "1" if para["changed"] else "0", para["cause"] or "-",
                ",".join(para["aspects"]) or "-",
                ",".join(para["before"]["signals"]) or "-")))
    with open(out_tsv, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(tsv) + "\n")

    with open(out_hash, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(joined)

    _human(docs, tree, gone, changed, t1b, moved, out_md)


def _shown(text: str, size: int = HEAD) -> str:
    """사람 확인 목록의 글자 — 탭은 `⇥` · 줄 바꿈은 `↵` · 표 칸의 `|` 막음."""
    text = text.replace("\t", "⇥").replace("\n", "↵")
    if size:
        text = text[:size]
    text = text.replace("|", "\\|")
    return ("`` %s ``" % text) if "`" in text else "`%s`" % text


def _human(docs, tree: str, gone, changed, t1b, moved, out_md: str) -> None:
    lines = []
    add = lines.append
    add("# Q-166 제목 전후 목록 — 번호 뒤가 아닌 자리에 탭이 있는 문단을 제목 "
        "후보에서 빼는 안 (측정만 · F-157)")
    add("")
    add("- 제품: 03_src 묶음 `%s` (Q-164 뒤 · `846b823` 과 같다). 안은 측정 도구 "
        "안에서만 넣었다 — 제품은 그대로다" % tree[:8])
    add("- 안: 선언 아닌 문단 가운데 **번호 뒤도 목차 꼬리(탭 + 숫자로 끝남)도 "
        "아닌 자리의 탭(T4)** 이 하나라도 있으면 제목 후보가 아니다 (E 신호처럼 — "
        "꼴 통계에서도 빠진다)")
    add("- 454경로 가운데 **출력이 바뀐 문서 %d** · 판정이 바뀐 문단 **%d** "
        "(빠짐 %d · 따라 바뀜 %d)"
        % (len(moved), len(changed), len(gone), len(changed) - len(gone)))
    add("- 결과(수와 정의): `05_external/results/Q166_report.txt`")
    add("")
    add("**읽는 법** — 상태: **선언 hN** 문서가 스타일 · 수준으로 적은 제목 · "
        "**확정 hN** 추론 제목(`#`) · **약함** 절을 열지 않는 굵은 문단"
        "(`**…**`) · **빈 절** 빈 절이라 내린 제목(D-158) · **아님** 보통 문단 · "
        "**묶음 앞 / 묶음 뒤** 두 문단을 제목 한 줄로 이음(D-158). `hN` 은 "
        "판정의 수준이고 출력의 `#` 수는 절 깊이를 따른다. 탭 갈래: **T1a** 숫자 "
        "번호 뒤 · **T1b** 다른 번호 꼴 뒤 · **T3** 목차 꼬리(E8) · **T4** 그 밖. "
        "목차 신호: **A4a** `_Toc` 책갈피 · **A4b** 목차 필드 항목과 같은 글자 · "
        "**A5** 손으로 친 목차 항목과 같은 글자. 글자의 `⇥` 는 탭이다")
    add("")
    add("## ① 빠지는 문단 — %d" % len(gone))
    add("")
    add("| # | 문서 | 블록 | 지금 | 안 | 탭 갈래 | 목차 신호 | 신호 | 문단 머리 "
        "%d자 |" % HEAD)
    add("|---|---|---|---|---|---|---|---|---|")
    for index, (doc, para) in enumerate(gone, 1):
        toc = ",".join(name for name in ("A4a", "A4b", "A5")
                       if name in para["before"]["signals"]) or "-"
        add("| %d | %s | %s | %s | %s | %s | %s | %s | %s |"
            % (index, doc["short"], para["path"], para["before"]["name"],
               para["after"]["name"], _mark(para["kinds"]), toc,
               ",".join(para["before"]["signals"]) or "-",
               _shown(para["before"]["text"])))
    add("")
    rest = [(doc, para) for doc, para in changed
            if not para["cause"].startswith("빠짐")]
    add("## ② 따라 바뀌는 문단 — %d" % len(rest))
    add("")
    add("| # | 문서 | 블록 | 지금 | 안 | 까닭 | 함께 바뀐 것 | 문단 머리 %d자 |"
        % HEAD)
    add("|---|---|---|---|---|---|---|---|")
    for index, (doc, para) in enumerate(rest, 1):
        add("| %d | %s | %s | %s | %s | %s | %s | %s |"
            % (index, doc["short"], para["path"], para["before"]["name"],
               para["after"]["name"], para["cause"],
               ",".join(para["aspects"]) or "-",
               _shown(para["before"]["text"])))
    add("")
    add("## ③ T1b 탭이 든 선언 아닌 확정 · 약함 문단 — %d (안은 '번호 뒤' 로 "
        "보아 남긴다 · T4 도 있으면 뺀다)" % len(t1b))
    add("")
    add("| # | 문서 | 블록 | 지금 | 안 | 탭 갈래 | 문단 머리 %d자 |" % HEAD)
    add("|---|---|---|---|---|---|---|")
    for index, (doc, para) in enumerate(t1b, 1):
        add("| %d | %s | %s | %s | %s | %s | %s |"
            % (index, doc["short"], para["path"], para["before"]["name"],
               para["after"]["name"], _mark(para["kinds"]),
               _shown(para["before"]["text"])))
    add("")
    shown = moved[:DIFF_DOCS]
    add("## ④ 출력 줄 전후 — 문서 %d 가운데 %d (`-` 지금 · `+` 안)"
        % (len(moved), len(shown)))
    add("")
    for doc in shown:
        one, two, codes = _opcodes(doc["md0"], doc["md1"])
        add("### %s" % doc["short"])
        add("")
        add("````diff")
        for _, i1, i2, j1, j2 in codes:
            add("@@ -%d,%d +%d,%d @@" % (i1 + 1, i2 - i1, j1 + 1, j2 - j1))
            for line in one[i1:i2]:
                add("-" + line.replace("\t", "⇥"))
            for line in two[j1:j2]:
                add("+" + line.replace("\t", "⇥"))
        add("````")
        add("")
    if len(moved) > len(shown):
        add("나머지 %d 문서는 싣지 않았다 — 문서별 수는 결과 파일 2-5 에 있다"
            % (len(moved) - len(shown)))
        add("")
    with open(out_md, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


# ── 명령 ─────────────────────────────────────────────────────────────────


def run(argv) -> int:
    src, tree, ref_path, cli_path, rest = _take(argv)
    if len(rest) != 5:
        raise SystemExit(USAGE)
    listfile, out_txt, out_tsv, out_md, out_hash = rest
    sys.stderr.write("03_src 묶음 해시 (처음) = %s\n" % tree)
    main, pipeline, h, walk = _product(src)
    spy = _Spy(pipeline)
    paths = _paths(listfile)
    docs, failed = [], []
    for index, path in enumerate(paths, 1):
        try:
            docs.append(_measure(path, main.convert, spy, walk, h))
        except _Failed as exc:
            sys.stderr.write("변환 실패 %s: %s\n" % (path, exc))
            failed.append(path)
        if index % 50 == 0:
            sys.stderr.write("  … %d/%d\n" % (index, len(paths)))
    ref = _load_ref(ref_path) if ref_path else None
    cli = None
    if cli_path:
        cli = {}
        with open(cli_path, encoding="utf-8") as handle:
            for line in handle:
                digest, _, path = line.rstrip("\n").partition("  ")
                cli[_nfc(path)] = digest
    _report(docs, tree, paths, failed, ref, cli, out_txt, out_tsv, out_md,
            out_hash)
    again = tree_hash(src)
    sys.stderr.write("03_src 묶음 해시 (끝) = %s\n" % again)
    if again != tree:
        raise SystemExit("측정 중에 사본이 바뀌었다")
    return 1 if failed else 0


def levels(argv) -> int:
    src, tree, _, _, rest = _take(argv)
    if len(rest) != 2:
        raise SystemExit(USAGE)
    listfile, out_tsv = rest
    sys.stderr.write("03_src 묶음 해시 = %s\n" % tree)
    main, pipeline, _, walk = _product(src)
    spy = _Spy(pipeline)
    lines = ["# tree " + tree, "doc\tpath\tstate"]
    for path in _paths(listfile):
        md, _ = main.convert(os.path.join(ROOT, path))
        got = _read(spy, walk, md)
        lines.append("# md\t%s\t%s" % (_short(path), _sha(md)))
        for where, row in got["rows"].items():
            lines.append("%s\t%s\t%s" % (_short(path), where, row["name"]))
    with open(out_tsv, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    return 0


def main(argv) -> int:
    if len(argv) < 2 or argv[1] not in ("run", "levels"):
        raise SystemExit(USAGE)
    return run(argv) if argv[1] == "run" else levels(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
