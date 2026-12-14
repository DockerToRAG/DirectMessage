# -*- coding: utf-8 -*-
"""Q-135 — 쌓인 ④ · ⑤ 항목 다섯의 (가) 판정. **측정 전용**이다.

    python3 -I -B 05_external/tools/q135_cases.py --src <사본의 03_src> \\
        --tree <묶음 해시> <경로 목록> <결과 .txt> [--recount <경로 목록>]

제품 · 검사기를 바꾸지 않는다. 끝값은 언제나 0 이다 — 판정 줄은 결과 파일에
쓰고 종료 코드로 내지 않는다. 묻는 것은 하나다 — **지금 제품에서 출력이
틀리는가** (QUEUE §0 의 (가)).

    A  Q-43  "그 행의 첫 칸" 을 읽는 두 자리 — ℓ `_segment` 는 자리 격자에서
             처음 칸이 놓인 열을(격자 좌표), ℓ `_edge_row` 는 `row.cells[0]`
             을(선언 순서) 읽는다
    B  Q-49  F-23 가짜 병합 — `gridSpan > 1` 인데 논리 폭 ℓ = 1 인 칸
    C  Q-21  파트(머리말 · 꼬리말 · 메모 · 각주 · 미주) 안의 표
    D  Q-60  F-50 — `heights.table_height` 의 열 커서가 `gridBefore` 를 빼먹는다
    E  Q-28  F-41 — 대상 하나에 캡션이 둘 이상

## 제품은 git archive 사본으로 읽는다

`--src` 는 `git archive <커밋> 03_src 04_check` 로 꺼낸 사본의 `03_src` 다.
작업 트리의 `03_src` 는 다른 작업자가 고치는 중일 수 있다. `--src` · `--tree`
는 import 보다 먼저 `sys.argv` 에서 꺼낸다(뒤에서 넣으면 작업 트리가 앞에
온다). 다음 가운데 하나면 스스로 멈춘다 (`q127_classes.py` 와 같은 규칙).

    ㉠ `--src` 가 이 저장소 안이다 — 작업 트리를 겨눴다
    ㉡ `--src` 를 git 의 tree 객체 규칙으로 다시 센 해시가 `--tree` 와 다르다
    ㉢ import 된 `word2md` 가 `--src` 밖에서 왔다
    ㉣ 사본의 `04_check/invariants.py` 가 `--src` 와 다른 `03_src` 를 읽는다

결과 머리에는 다시 센 묶음 해시(`03_src` · `04_check`)를 적고 사본의 자리는
적지 않는다. 문서는 **NFC 로 고친 경로의 차례**로 적는다 — 목록 파일의 차례와
NFC/NFD 에 결과가 기대지 않는다. 목록의 상대 경로는 저장소 뿌리에서 연다.

## 출력 횟수 — 세 갈래 (AGENTS §6.6)

**구조 셈**이 본 값이다. ℓ 이 낸 IR₂ 를 받아(`lower.lower` 를 감싼다) 노드의
`src` 로 센다 — E 는 IR₂ 를 판단 없이 찍으므로 IR₂ 에 놓인 횟수가 찍힌 횟수다.

    표 칸      `ir2.Cell.src`(원점 칸 경로)가 그 칸이고 찍힌 글자가 비지 않은
               IR₂ 칸의 수
    문단       `src` 가 그 문단 경로이고 찍힌 글자가 비지 않은 IR₂ 블록
               (문단 · 제목 · 수식 · 각주 정의)의 수. 그릇 블록(목록 · 인용 ·
               표 · 쪽 표지)은 세지 않는다
    칸 하나    표 칸의 수 + 칸의 내용 문단 가운데 가장 많이 놓인 문단의 수

**글자 셈**은 맞대 보는 값이다 — 칸의 글자 있는 문단마다 `_flat`(아래)으로
고친 글자를, 쪽 표지 줄을 빼고 고친 Markdown 에서 부분 문자열로 센 수의 가장
작은 값이다(문단마다 세는 까닭은 `_text_count`). 짧은 글자는 다른 자리와 겹쳐
세므로 위쪽 한계다. 내용 = 직속 문단의 글자 또는 내보낼 그림 · 차트
(`04_check/emitted.py` 의 `_content` 와 같은 눈).

## A — 두 읽기

    선언 읽기   `row.cells[0]`
    격자 읽기   `canon.build_cells` 의 그 행 첫 살아 있는 열(`·` 가 아닌 열)을
                덮은 셀 (`canon.cell_at` — D-98 이 정한 잇는 자리)
    갈린다      두 읽기가 다른 셀 객체다

R1 계획(`materialize._plan`)의 행 전부를 본다 — `r1_keep`(ℓ `_segment` 가
격자로 읽는다) · `r1_cut` · `r1_split`(ℓ `_edge_row` 가 선언으로 읽는다) ·
`r1_drop`(어느 쪽도 글자를 내지 않는다). 어느 함수가 그 행을 실제로 받았는지는
두 함수를 감싸 적는다. `r1_keep` 행에서는 ℓ 이 글자를 남긴 칸의 `src` 도 받아
두 읽기와 맞대 본다.

## B — 가짜 병합의 정의 둘

    제품      ℓ = 그 칸이 원형(`Group.layout` · D-136)에서 덮는 논리 열 수.
              논리 열은 표 묶음이 내는 행 전부의 경계다(`grid.columns` —
              빈 행 · 전폭 행 포함)
    F-23      `TABLE_STAGE1_CRITERION.md` 정의 1-6 — 조각(전폭 행 **사이**의
              연속 행 · 전폭은 `canon.is_full`)마다 **빈 행이 아닌 행**의 경계만
              모은다 (빈 행은 `canon.is_blank`)

칸은 표 묶음이 내는 행(빈 행 · 전폭 행 제외)의 원점 칸(`vMerge=continue` 가
아니거나 내는 첫 행의 것) 가운데 `gridSpan > 1` 이고 내용이 있는 것이다.
되풀이는 **가로**만 센다 — 한 행에 같은 `src` 의 칸이 둘 이상이다. 세로 되풀이는
`vMerge` 의 병합이고 D-123 이 뜻한 것이다. 더해진 글자 = 행마다 (그 행의 칸
수 − 1) × 칸 글자 수(공백 뺌)의 합. 원인은 F-23 정의로 가짜인 칸의 제품 ℓ ≥ 2 를
둘로 가른다 — 같은 조각의 빈 행 경계를 넣으면 ℓ ≥ 2 · 조각 밖(다른 조각 ·
전폭 행)의 빈 행이 아닌 행 경계를 넣으면 ℓ ≥ 2.

## C — 파트 안의 표

`doc.parts` 의 블록을 걸어 표(중첩 포함)를 센다 — `walk.tables` 는 본문만
돈다. 세 갈래는 글자 셈이다(쪽 표지 줄과 `|` 는 양쪽에서 뺀다 — 출력의 `|`
는 표 문법이다). 글자 셈이 0 이 아니면 그 글자가 **본문 · 각주 · 미주의 IR₀
글자**(고친 꼴로 이은 것)에도 있는지 본다. 구조 셈은 `src` 의 파트 머리가
머리말 · 꼬리말 · 메모인 IR₂ 노드의 수다.

**빼기 실험이 판정을 정한다** — 글자 셈은 짧은 글자(쪽 번호 등)가 본문이나
제품이 더한 글자와 우연히 겹친다. 그래서 머리말 · 꼬리말 · 메모 파트에서 표를
뺀 IR₀(`parse.parse` 를 감싼다 · 메모리에서만)로 그 문서를 다시 변환해 처음
출력과 바이트로 맞댄다 — 같으면 그 표는 출력에 닿지 않는다. `--recount` 는
다른 목록으로 표 수만 다시 센다.

## D — 메모리에서만 바로잡은 사본

사본의 `heights.table_height` 소스에서 **한 줄**(`at = 0`)을
`at = <gridBefore>` 로 바꿔 그 모듈 안에서 다시 컴파일한다 — `gridBefore` 는
`grid._before` 로 읽는다(D-51 의 눈). 파일은 고치지 않는다. 바꾼 줄이 소스에
정확히 한 번 있어야 한다. 바로잡은 제품으로 모든 문서를 다시 변환해 처음
변환과 줄로 맞댄다(`difflib` · autojunk 끔). **대조 변이**로 표 높이를 10 배로
부풀린 변환도 함께 돌린다 — 쪽 표지 셈이 바뀐 것을 볼 수 있는지 보인다.

## E — 대상 하나에 캡션 둘 이상

`materialize.apply` 의 최종 열에서 `tag == "caption"` 이고 `target` 이 같은
노드를 모은다. 그 대상마다 원문 차례(DLA 정제 열) · 최종 열 · 트리 잎
(`Result.tree.nodes()`)의 상대 차례를 적는다. I1′ (c) 는 최종 열 ↔ 트리 잎이다
— 대상과 그 캡션이 걸친 구간에서 맞대 본다. 사본의 `04_check/invariants.py`
의 `_i1` · `known_as` 로 그 문서의 I1′ 이 알려진 실패로 가려지는지 본다.
출력 차례는 고친 Markdown(그림 `![…](…)` 을 뺀 것)에서 캡션 글자가 처음 나온
자리다. 그림의 alt 는 캡션의 복제(AGENTS §4)라 따로 센다.

## 판정 줄 — 카드의 규칙 그대로

    A  R1 계획 행의 내용 칸 가운데 1번이 아닌 칸이 있으면 (가) 다 — 두 읽기가
       갈린 행이든 아니든 (그 행들이 두 읽기가 쓰이는 자리다)
    B  제품 정의의 가짜 병합이 가로로 되풀이되면 (가) 다 · 제품 정의로 0 인데
       F-23 정의로 0 이 아니면 가를 수 없다(정의가 갈린다)
    C  파트 표를 빼면 출력이 바뀌는 문서 · 파트를 가리키는 IR₂ 노드 · 각주 ·
       미주 안 표 가운데 하나라도 있으면 (가) 다
    D  쪽 표지 줄이 바뀐 문서가 있으면 (가) 다
    E  I1′ (c) 가 깨진 대상 또는 출력 차례가 원문 차례와 다른 캡션 쌍이 있으면
       (가) 다
"""

from __future__ import annotations

import collections
import dataclasses
import difflib
import hashlib
import importlib.util
import inspect
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = ("사용법: q135_cases.py --src <사본의 03_src> --tree <묶음 해시> "
         "<경로 목록 파일> <결과 .txt> [--recount <경로 목록 파일>]")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q127_classes.py` 의 것과 같다. 파일은 `blob <길이>\\0<바이트>` 의
    SHA-1 이고 디렉터리는 항목 `<모드> <이름>\\0<해시 20바이트>` 를 이름
    차례(디렉터리 이름은 끝에 `/` 를 붙여 견준다)로 이은 것의 SHA-1 이다.
    `__pycache__` 는 import 가 만드는 것이라 뺀다.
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


def _take(argv):
    """`--src` · `--tree` · `--recount` 를 꺼내고 사본인지 확인한다."""
    found = {"--src": None, "--tree": None, "--recount": None}
    rest = [argv[0]]
    index = 1
    while index < len(argv):
        if argv[index] in found and index + 1 < len(argv):
            found[argv[index]] = argv[index + 1]
            index += 2
            continue
        rest.append(argv[index])
        index += 1
    src, tree = found["--src"], found["--tree"]
    if (not src or not tree or len(rest) != 3
            or not os.path.isdir(os.path.join(src, "word2md"))):
        raise SystemExit(USAGE)
    src = os.path.realpath(src)
    if src == ROOT or src.startswith(ROOT + os.sep):
        raise SystemExit("--src 가 저장소 안이다 — git archive 사본을 겨눈다: "
                         + src)
    got = tree_hash(src)
    if len(tree) < 7 or not got.startswith(tree.lower()):
        raise SystemExit("--src 의 묶음 해시 %s 가 --tree %s 와 다르다"
                         % (got, tree))
    sys.path.insert(0, src)
    return src, got, rest, found["--recount"]


SRC, TREE, ARGV, RECOUNT = _take(sys.argv)
CHECKS = os.path.join(os.path.dirname(SRC), "04_check")

import word2md  # noqa: E402

_WHERE = os.path.realpath(list(word2md.__path__)[0])
if not _WHERE.startswith(SRC + os.sep):
    raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)
sys.stderr.write("word2md <- %s\n" % _WHERE)

from word2md import canon, emit, grid, ir0, ir2, lower, parse  # noqa: E402
from word2md.__main__ import convert                         # noqa: E402
from word2md.dla import heights, pages, walk                 # noqa: E402

_SPEC = importlib.util.spec_from_file_location(
    "q135_invariants", os.path.join(CHECKS, "invariants.py"))
invariants = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(invariants)
if os.path.realpath(os.path.join(invariants.ROOT, "03_src")) != SRC:
    raise SystemExit("사본의 invariants 가 다른 03_src 를 읽는다")
CHECKS_TREE = tree_hash(CHECKS)


# ── 글자를 고치는 꼴 — `04_check/emitted.py` 의 `_flat` 과 같다 ─────────────

_MARK = re.compile(r"\*{1,3}|`|~~")
_ESCAPED = re.compile(r"\\([|#>*+\-\[\]])|(?<=\d)\\([.)])")
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_NOTE = re.compile(r"\[\^[^\]]+\]")
_MATH = re.compile(r"\$\$.*?\$\$|\$[^$\n]*\$", re.S)
_TAG = re.compile(r"\\tag\{([^}]*)\}")
_PAGE = re.compile(r"^\[Page_\d+(?:-\d+)?\]$")


def _flat(text: str) -> str:
    """비교용 정규형 — 표기 · 서식 · 공백을 지운다 (`emitted._flat`)."""
    out = unicodedata.normalize("NFC", text)
    for old, new in lower.NORMALIZE.items():
        out = out.replace(old, new)
    out = out.replace("<br>", "\n")
    out = _MATH.sub(lambda m: " ".join(_TAG.findall(m.group(0))
                                       and ["(%s)" % x for x in
                                            _TAG.findall(m.group(0))]
                                       or []), out)
    out = _LINK.sub(r"\1", out)
    out = _NOTE.sub("", out)
    out = _ESCAPED.sub(r"\1\2", out)
    out = _MARK.sub("", out)
    return "".join(out.split())


# ── 제품이 한 일을 받는다 ─────────────────────────────────────────────────

_SEEN = {"edge": [], "seg": [], "low": [], "labels": [], "tall": []}
_REAL = {"edge": lower._edge_row, "seg": lower._segment,
         "low": lower.lower, "render": emit.render,
         "heights": heights.heights, "table": heights.table_height}


def _edge_spy(group, owner, pen):
    got = _REAL["edge"](group, owner, pen)
    _SEEN["edge"].append((owner.path, int(group.head.rsplit(".r", 1)[1]),
                          got))
    return got


def _seg_spy(table, layout, once, pen, owner, head_src=""):
    made = _REAL["seg"](table, layout, once, pen, owner, head_src)
    _SEEN["seg"].append((owner, layout, frozenset(once), made))
    return made


def _low_spy(doc, result, pen):
    made = _REAL["low"](doc, result, pen)
    _SEEN["low"].append((doc, result, pen, made))
    return made


def _render_spy(doc, labels, result, prefix="media", read=None):
    _SEEN["labels"].append(labels)
    return _REAL["render"](doc, labels, result, prefix=prefix, read=read)


def _heights_spy(doc, scale):
    got = _REAL["heights"](doc, scale)
    _SEEN["tall"].append((scale, got))
    return got


lower._edge_row = _edge_spy
lower._segment = _seg_spy
lower.lower = _low_spy
emit.render = _render_spy
heights.heights = _heights_spy


def _fixed_table_height():
    """F-50 을 바로잡은 `table_height` — 사본 소스의 한 줄만 바꿔 컴파일한다."""
    source = inspect.getsource(_REAL["table"])
    old = "        at = 0\n"
    if source.count(old) != 1:
        raise SystemExit("heights.table_height 에 `at = 0` 이 한 번이 아니다")
    new = source.replace(old, "        at = _q135_before(row)\n")
    space = dict(heights.__dict__)
    space["_q135_before"] = grid._before
    exec(compile(new, heights.__file__, "exec"), space)  # noqa: S102
    return space["table_height"], old.strip(), "at = _q135_before(row)"


def _swelled_table_height(table, box, scale, decl):
    """대조 변이 — 표 높이를 10 배로. 쪽 표지 셈이 바뀐 것을 보는지 확인한다."""
    return 10 * _REAL["table"](table, box, scale, decl)


# ── 작은 도구 ─────────────────────────────────────────────────────────────


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _paras(cell):
    return [(k, b) for k, b in enumerate(cell.blocks)
            if isinstance(b, ir0.Paragraph)]


def _media(para) -> bool:
    return any(isinstance(item, ir0.Chart)
               or (isinstance(item, ir0.Drawing) and item.target)
               for item in para.inlines)


def _content_paras(cell):
    """내용 문단의 색인 — 글자가 있거나 내보낼 그림 · 차트가 있다."""
    return [k for k, b in _paras(cell) if b.text.strip() or _media(b)]


def _cell_text(cell) -> str:
    return _flat("\n".join(b.text for _, b in _paras(cell)))


def _page_free(markdown: str) -> str:
    """쪽 표지 줄을 뺀 Markdown — 표지는 제품이 더한 표기다."""
    return "\n".join(line for line in markdown.split("\n")
                     if not _PAGE.match(line))


def _text_count(page: str, cell) -> int:
    """칸 하나의 글자 셈 — 글자 있는 문단마다 센 수의 가장 작은 값.

    문단을 이어 한 번에 찾지 않는다 — 꺼낸 행처럼 문단마다 따로 나가면
    그 사이에 제품이 목록 표지를 더한다. 글자 있는 문단이 없으면 -1.
    """
    found = [page.count(_flat(b.text)) for _, b in _paras(cell)
             if _flat(b.text)]
    return min(found) if found else -1


def _before(row) -> int:
    prop = row.props.get("trPr/gridBefore")
    try:
        return max(int(prop.val or "0"), 0) if prop is not None else 0
    except (TypeError, ValueError):
        return 0


def _spans(table, r):
    """행 `r` 의 칸마다 `(시작, 끝, 칸 번호, 칸)` — `gridBefore` 에서 센다."""
    out = []
    cursor = _before(table.rows[r])
    for c, cell in enumerate(table.rows[r].cells):
        wide = max(cell.grid_span, 1)
        out.append((cursor, cursor + wide, c, cell))
        cursor += wide
    return out


def _width(bounds, start, end) -> int:
    """경계 열 `bounds`(정렬) 안에서 `[start, end)` 가 덮는 칸 수."""
    return sum(1 for b in bounds if start <= b < end)


def _ir2_blocks(blocks):
    for block in blocks:
        yield block
        if isinstance(block, (ir2.BlockQuote, ir2.UnloweredGlue,
                              ir2.ListItem)):
            yield from _ir2_blocks(block.blocks)
        elif isinstance(block, ir2.List):
            yield from _ir2_blocks(block.items)
        elif isinstance(block, ir2.UnloweredNest):
            yield from _ir2_blocks((block.inner,))


_LEAF = (ir2.Paragraph, ir2.Heading, ir2.MathBlock, ir2.FootnoteDef)


def _placed(made):
    """IR₂ 에 놓인 횟수 — `(표 칸 src 수, 블록 src 수)`."""
    cells = collections.Counter()
    blocks = collections.Counter()
    for block in _ir2_blocks(made.blocks):
        if isinstance(block, ir2.Table):
            for row in (block.head,) + tuple(block.rows):
                for cell in row.cells:
                    if (cell.inlines
                            and emit._inlines(cell.inlines, True).strip()):
                        cells[cell.src] += 1
        elif isinstance(block, _LEAF) and block.src:
            if emit._BLOCK[type(block)](block).strip():
                blocks[block.src] += 1
    return cells, blocks


def _three(count: int) -> str:
    return "0번" if count == 0 else "1번" if count == 1 else "2번 이상"


def _cell_index(table):
    """셀 객체의 정체 → `(행, 칸 번호)`."""
    return {id(cell): (r, c) for r, row in enumerate(table.rows)
            for c, cell in enumerate(row.cells)}


# ── 문서 하나 ─────────────────────────────────────────────────────────────


class Doc:
    """한 문서를 변환하며 받은 것. 판정하지 않는다."""

    def __init__(self, path: str, markdown: str):
        self.path = path
        self.markdown = markdown
        self.doc, self.result, self.pen, self.made = _SEEN["low"][-1]
        self.labels = _SEEN["labels"][-1]
        self.edge = list(_SEEN["edge"])
        self.seg = list(_SEEN["seg"])
        self.tall = _SEEN["tall"][-1] if _SEEN["tall"] else None
        self.cells, self.blocks = _placed(self.made)
        self.flat = _flat(_page_free(markdown))
        self.tables = {s.path: s.table for s in walk.tables(self.doc)}


def _run(path: str):
    for key in ("edge", "seg", "low", "labels", "tall"):
        _SEEN[key].clear()
    markdown, _ = convert(path)
    return Doc(path, markdown)


def _count_cell(d: Doc, path: str, cell) -> int:
    """칸 하나의 구조 셈 — 표 칸 + 가장 많이 놓인 내용 문단."""
    paras = _content_paras(cell)
    best = max((d.blocks["%s[%d]" % (path, k)] for k in paras), default=0)
    return d.cells[path] + best


# ── A ────────────────────────────────────────────────────────────────────

A_KINDS = ("r1_keep", "r1_cut", "r1_split", "r1_drop")


def measure_a(d: Doc, out: list) -> None:
    """R1 계획의 행마다 `(종류, 받은 함수, gridBefore, 갈림, 칸 셈 …)`."""
    took_edge = {(owner, r) for owner, r, _ in d.edge}
    took_seg = {}
    for owner, layout, once, made in d.seg:
        if not made:
            continue
        rows = [made[0].head] + list(made[0].rows)
        if len(rows) == len(layout.lines) + 1:
            rows = rows[1:]
        for place, r in enumerate(layout.lines):
            if r in once:
                took_seg[(owner, r)] = [c.src for c in rows[place].cells
                                        if c.inlines]
    for node in d.result.nodes:
        plan = lower._r1(node) if node.tag == "table" else {}
        table = d.tables.get(node.path)
        if not plan or table is None:
            continue
        mark, origin, width, _note, cells = canon.build_cells(table)
        where = _cell_index(table)
        for kind in A_KINDS:
            for r in lower._marks(plan, kind):
                row = table.rows[r]
                live = [c for c in range(width) if mark[r][c] != canon.OUT]
                gridded = (canon.cell_at(mark[r], origin[r], cells, live[0])
                           if live else None)
                declared = row.cells[0] if row.cells else None
                via = ("_segment" if (node.path, r) in took_seg
                       else "_edge_row" if (node.path, r) in took_edge
                       else "없음")
                chose = ""
                if via == "_segment" and took_seg[(node.path, r)]:
                    chose = took_seg[(node.path, r)][0]
                gpath = ("%s.r%dc%d" % ((node.path,) + where[id(gridded)])
                         if gridded is not None else "")
                content = []
                for c, cell in enumerate(row.cells):
                    if not _content_paras(cell):
                        continue
                    path = "%s.r%dc%d" % (node.path, r, c)
                    content.append((path, _count_cell(d, path, cell),
                                    _text_count(d.flat, cell)))
                gcount = None
                if gridded is not None and gridded is not declared:
                    gcount = _count_cell(d, gpath, gridded)
                out.append(dict(doc=d.path, table=node.path, row=r,
                                kind=kind, via=via,
                                before=_before(row),
                                differ=gridded is not declared,
                                declared=("%s.r%dc0" % (node.path, r)
                                          if declared is not None else ""),
                                gridded=gpath, chose=chose,
                                content=content, gcount=gcount,
                                marks="".join(mark[r])))


def report_a(rows, w) -> str:
    w("## A · Q-43 — \"그 행의 첫 칸\" 을 읽는 두 자리")
    w("")
    w("행 = R1 계획의 행 전부 · 칸 = 그 행의 내용 칸 · 셈 = 구조 셈(글자 셈은 "
      "맞대 보기)")
    w("")
    w("| 계획 | 행 | 문서 | gridBefore > 0 | 받은 함수 (_segment / "
      "_edge_row / 없음) | 갈린 행 | 갈린 행 중 내용 칸 있음 | 내용 칸 | "
      "0번 | 1번 | 2번 이상 |")
    w("|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|")
    total = collections.Counter()
    for kind in A_KINDS:
        mine = [r for r in rows if r["kind"] == kind]
        via = collections.Counter(r["via"] for r in mine)
        three = collections.Counter(_three(n) for r in mine
                                    for _, n, _t in r["content"])
        differ = [r for r in mine if r["differ"]]
        line = dict(rows=len(mine), docs=len({r["doc"] for r in mine}),
                    before=sum(1 for r in mine if r["before"]),
                    differ=len(differ),
                    differ_content=sum(1 for r in differ if r["content"]),
                    cells=sum(len(r["content"]) for r in mine),
                    zero=three["0번"], one=three["1번"], many=three["2번 이상"])
        total.update(line)
        w("| `%s` | %d | %d | %d | %d / %d / %d | %d | %d | %d | %d | %d | %d |"
          % (kind, line["rows"], line["docs"], line["before"],
             via["_segment"], via["_edge_row"], via["없음"], line["differ"],
             line["differ_content"], line["cells"], line["zero"], line["one"],
             line["many"]))
    w("| 합 | %d | %d | %d | — | %d | %d | %d | %d | %d | %d |"
      % (total["rows"], len({r["doc"] for r in rows}), total["before"],
         total["differ"], total["differ_content"], total["cells"],
         total["zero"], total["one"], total["many"]))
    w("")
    w("(문서 칸의 합은 계획 종류를 가로지른 고유 경로 수다 · 고유 바이트 %d)"
      % _distinct({r["doc"] for r in rows}))
    keep = [r for r in rows if r["kind"] == "r1_keep" and r["content"]]
    agree = sum(1 for r in keep if r["chose"] == r["gridded"])
    w("")
    w("내용 칸이 있는 `r1_keep` 행 %d 에서 ℓ 이 글자를 남긴 칸이 격자 읽기와 "
      "같다 %d · 선언 읽기와 같다 %d · 글자를 남기지 않았다 %d"
      % (len(keep), agree,
         sum(1 for r in keep if r["chose"] == r["declared"]),
         sum(1 for r in keep if not r["chose"])))
    mism = [(t, n) for r in rows for _, n, t in r["content"]
            if (n == 0) != (t == 0) and t >= 0]
    w("구조 셈 0 ↔ 글자 셈 0 이 어긋난 내용 칸: %d" % len(mism))
    w("")
    w("갈린 행 — 전부 (선언 읽기 · 격자 읽기 · 격자 읽기 칸의 구조 셈):")
    w("")
    for r in sorted((r for r in rows if r["differ"]),
                    key=lambda r: (_nfc(r["doc"]), r["table"], r["row"])):
        w("    %s %s r%d %s %s · 선언 %s · 격자 %s · 격자 칸 %s · 내용 칸 %d"
          % (_short(r["doc"]), r["table"], r["row"], r["kind"], r["marks"],
             r["declared"] or "-", r["gridded"] or "-",
             "-" if r["gcount"] is None else _three(r["gcount"]),
             len(r["content"])))
    w("")
    with_before = [r for r in rows if r["before"]]
    w("gridBefore > 0 인 행 %d 개 가운데 갈린 행 %d" % (
        len(with_before), sum(1 for r in with_before if r["differ"])))
    bad = total["zero"] + total["many"]
    differ_bad = sum(1 for r in rows if r["differ"]
                     for _, n, _t in r["content"] if n != 1)
    w("")
    if bad or differ_bad:
        verdict = ("(가) 다: 계획 행의 내용 칸 가운데 1번이 아닌 칸 %d (그 "
                   "가운데 두 읽기가 갈린 행 %d)" % (bad, differ_bad))
    else:
        verdict = ("(가) 아니다: 계획 행의 내용 칸 %d 이 모두 1번 · 두 읽기가 "
                   "갈린 행의 내용 칸 0 — Q-59 로 내린다" % total["cells"])
    w("판정 A — " + verdict)
    return verdict


# ── B ────────────────────────────────────────────────────────────────────


def measure_b(d: Doc, out: list) -> None:
    """표 묶음마다 `gridSpan > 1` 원점 칸의 ℓ 넷과 행마다 놓인 수."""
    for owner, layout, once, made in d.seg:
        if not made:
            continue
        table = d.pen.tables.get(owner)
        node = d.pen.node.get(owner)
        if table is None:
            continue
        split = bool(lower._marks(lower._r1(node), "r1_split"))
        lines = list(layout.lines)
        mark, origin, width, _note, _cells = canon.build_cells(table)
        full = {r for r in lines if canon.is_full(mark[r], origin[r], width)}
        blank = {r for r in lines if canon.is_blank(table, r)}
        pieces, here = [], []
        for r in lines:
            if r in full:
                if here:
                    pieces.append(here)
                here = []
            else:
                here.append(r)
        if here:
            pieces.append(here)
        piece_of = {r: k for k, rows in enumerate(pieces) for r in rows}

        def edges(rows, skip_blank):
            found = set()
            for r in rows:
                if skip_blank and r in blank:
                    continue
                for start, end, _c, _cell in _spans(table, r):
                    found.update((start, end))
            return sorted(found)

        seg_live = {k: edges(rows, True) for k, rows in enumerate(pieces)}
        seg_all = {k: edges(rows, False) for k, rows in enumerate(pieces)}
        outside = {k: edges([r for r in lines if piece_of.get(r) != k], True)
                   for k in range(len(pieces))}
        prod = {}
        for merge in layout.merges:
            top = int(re.search(r"\.r(\d+)c\d+$", merge.origin).group(1))
            if merge.rows[0] <= top <= merge.rows[1]:
                prod[merge.origin] = merge.cols[1] - merge.cols[0]
        rows2 = [made[0].head] + list(made[0].rows)
        if len(rows2) == len(lines) + 1:
            rows2 = rows2[1:]
        per_row = collections.defaultdict(collections.Counter)
        for place, row2 in enumerate(rows2):
            for cell2 in row2.cells:
                if (cell2.inlines
                        and emit._inlines(cell2.inlines, True).strip()):
                    per_row[cell2.src][lines[place]] += 1
        for r in lines:
            if r in full or r in blank:
                continue
            k = piece_of[r]
            for start, end, c, cell in _spans(table, r):
                if cell.v_merge == "continue" and r != lines[0]:
                    continue
                if max(cell.grid_span, 1) < 2 or not _content_paras(cell):
                    continue
                path = "%s.r%dc%d" % (owner, r, c)
                hits = per_row.get(path, {})
                live = seg_live[k]
                both = sorted(set(live) | set(outside[k]))
                out.append(dict(
                    doc=d.path, table=owner, path=path, split=split,
                    span=cell.grid_span, prod=prod.get(path, 0),
                    f23=_width(live, start, end),
                    blank=_width(seg_all[k], start, end),
                    far=_width(both, start, end),
                    total=sum(hits.values()),
                    wide=max(hits.values()) if hits else 0,
                    extra=sum(v - 1 for v in hits.values() if v > 1),
                    chars=len(_cell_text(cell)),
                    marks="".join(mark[r])))


def report_b(cells, w) -> str:
    w("## B · Q-49 — F-23 가짜 병합의 되풀이 (지금 제품 기준)")
    w("")
    w("칸 = 표로 내는 행의 `gridSpan > 1` 내용 원점 칸 · 셈 = 구조 셈(같은 "
      "`src` 의 비지 않은 IR₂ 칸) · 가로 되풀이 = 한 행에 2칸 이상")
    w("")
    w("| 표 | 정의 | 갈래 | 칸 | 0번 | 1번 | 2번 이상 | 그 가운데 가로 되풀이 | "
      "더해진 글자 | 문서 | 표 |")
    w("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    sums = {}
    for split, name in ((False, "나뉘지 않은 표"), (True, "나뉜 표 조각")):
        for rule, test in (("제품", lambda x: x["prod"] == 1),
                           ("F-23 1-6", lambda x: x["f23"] == 1)):
            for side, want in (("가짜 (ℓ = 1)", True),
                               ("진짜 (ℓ ≥ 2 · D-123 의도)", False)):
                mine = [x for x in cells if x["split"] == split
                        and test(x) == want]
                three = collections.Counter(_three(x["total"]) for x in mine)
                wide = [x for x in mine if x["wide"] >= 2]
                extra = sum(x["extra"] * x["chars"] for x in wide)
                sums[(split, rule, want)] = (len(wide), extra,
                                             len({x["doc"] for x in wide}))
                w("| %s | %s | %s | %d | %d | %d | %d | %d | %d | %d | %d |"
                  % (name, rule, side, len(mine), three["0번"], three["1번"],
                     three["2번 이상"], len(wide), extra,
                     len({x["doc"] for x in wide}),
                     len({(x["doc"], x["table"]) for x in wide})))
    w("")
    w("(문서 · 표 칸은 가로 되풀이가 있는 것만 센다)")
    w("")
    fake = [x for x in cells if x["f23"] == 1 and x["wide"] >= 2]
    cause = collections.Counter()
    for x in fake:
        cause[(x["blank"] >= 2, x["far"] >= 2)] += 1
    w("F-23 정의로 가짜인데 가로로 되풀이된 칸 %d 의 원인 (제품 ℓ ≥ 2 를 만든 "
      "경계) — 같은 조각의 빈 행만 %d · 조각 밖(다른 조각 · 전폭 행)의 빈 행이 "
      "아닌 행만 %d · 둘 다 %d · 둘 다 아님(조각 밖의 빈 행) %d"
      % (len(fake), cause[(True, False)], cause[(False, True)],
         cause[(True, True)], cause[(False, False)]))
    odd = sum(1 for x in cells if x["prod"] == 0)
    w("원형에서 제 행의 원형을 찾지 못한 칸 (있으면 셈이 틀렸다): %d" % odd)
    w("")
    w("F-23 정의로 가짜인데 가로로 되풀이된 칸이 있는 표 — 칸 수 차례 (칸 · "
      "더해진 글자 · 예):")
    w("")
    per = collections.defaultdict(list)
    for x in fake:
        per[(x["doc"], x["table"])].append(x)
    for (doc, table), mine in sorted(
            per.items(), key=lambda kv: (-len(kv[1]), _nfc(kv[0][0]),
                                         kv[0][1])):
        one = mine[0]
        w("    %s %s %s · 칸 %d · 글자 %d · 예 %s gridSpan %d 제품 ℓ %d %s"
          % (_short(doc), table, "조각" if one["split"] else "전체",
             len(mine), sum(x["extra"] * x["chars"] for x in mine),
             one["path"], one["span"], one["prod"], one["marks"]))
    w("")
    product = sums[(False, "제품", True)][0] + sums[(True, "제품", True)][0]
    f23 = sums[(False, "F-23 1-6", True)][0] + sums[(True, "F-23 1-6", True)][0]
    docs = len({x["doc"] for x in fake})
    w("F-23 정의로 가짜인데 가로로 되풀이된 칸의 문서 %d (고유 바이트 %d) · 표 %d"
      % (docs, _distinct({x["doc"] for x in fake}),
         len({(x["doc"], x["table"]) for x in fake})))
    w("")
    if product:
        verdict = "(가) 다: 제품 정의의 가짜 병합이 가로로 되풀이된 칸 %d" % product
    elif f23:
        verdict = ("가를 수 없다: 제품 정의(ℓ = 표 묶음의 논리 열)로는 0 · F-23 "
                   "정의(조각 · 빈 행 뺌)로는 %d 칸 · %d 문서가 가로로 "
                   "되풀이된다 — 무엇이 진짜 병합인가가 정의에 달렸다"
                   % (f23, docs))
    else:
        verdict = "(가) 아니다: 0 — Q-59 로 내린다"
    w("판정 B — " + verdict)
    return verdict


# ── C ────────────────────────────────────────────────────────────────────

C_KINDS = ("header", "footer", "comments", "footnotes", "endnotes")
C_DROPPED = ("header", "footer", "comments")


def _part_tables(blocks, path, nested=False):
    for index, block in enumerate(blocks):
        here = "%s[%d]" % (path, index)
        if isinstance(block, ir0.Table):
            yield here, block, nested
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row.cells):
                    yield from _part_tables(cell.blocks,
                                            "%s.r%dc%d" % (here, r, c), True)
        elif isinstance(block, ir0.Sdt):
            yield from _part_tables(block.blocks, here + "sdt", nested)


def census_c(doc):
    """파트 종류별 `(표, 중첩 표)`."""
    found = collections.Counter()
    for part in doc.parts:
        for _, _table, nested in _part_tables(part.blocks, part.name):
            found[(part.kind, nested)] += 1
    return found


def _no_tables(blocks):
    """블록 열에서 표를 뺀다 — 블록 `Sdt` 안도 (중첩 표는 표와 함께 빠진다)."""
    out = []
    for block in blocks:
        if isinstance(block, ir0.Table):
            continue
        if isinstance(block, ir0.Sdt):
            block = dataclasses.replace(block,
                                        blocks=tuple(_no_tables(block.blocks)))
        out.append(block)
    return out


def _without_part_tables(doc):
    """머리말 · 꼬리말 · 메모 파트에서 표를 뺀 IR₀ — 빼기 실험의 입력."""
    parts = tuple(dataclasses.replace(part,
                                      blocks=tuple(_no_tables(part.blocks)))
                  if part.kind in C_DROPPED else part for part in doc.parts)
    return dataclasses.replace(doc, parts=parts)


def measure_c(d: Doc, out: dict) -> None:
    """파트 표의 수 · 칸 글자 셈 · 파트를 가리키는 IR₂ 노드 수."""
    kinds = {part.name: part.kind for part in d.doc.parts}
    body = _flat("\n".join(
        [s.text for s in walk.paragraphs(d.doc)]
        + [b.text for part in d.doc.parts if part.kind in ("footnotes",
                                                           "endnotes")
           for note in part.notes for b in note.blocks
           if isinstance(b, ir0.Paragraph)])).replace("|", "")
    # `|` 는 양쪽에서 지운다 — 출력에서는 표 문법이라 칸 글자의 `|` 와 겹친다
    page = d.flat.replace("|", "")
    leaked = 0
    for block in _ir2_blocks(d.made.blocks):
        heads = [block.src] if getattr(block, "src", "") else []
        if isinstance(block, ir2.Table):
            heads += [cell.src for row in (block.head,) + tuple(block.rows)
                      for cell in row.cells if cell.src]
        leaked += sum(1 for src in heads
                      if kinds.get(src.split("[", 1)[0]) in C_DROPPED)
    out["src"] += leaked
    for part in d.doc.parts:
        for tpath, table, nested in _part_tables(part.blocks, part.name):
            out["tables"][(part.kind, nested)] += 1
            out["docs"][part.kind].add(d.path)
            if part.kind in C_DROPPED:
                out["ablate"].add(d.path)
            for r, row in enumerate(table.rows):
                for c, cell in enumerate(row.cells):
                    texts = [_flat(b.text).replace("|", "")
                             for _, b in _paras(cell)]
                    texts = [t for t in texts if t]
                    if not texts:
                        continue
                    count = min(page.count(t) for t in texts)
                    out["cells"][(part.kind, _three(count))] += 1
                    if count and all(t in body for t in texts):
                        out["cells"][(part.kind, "본문 글자와 겹침")] += 1
                    elif count:
                        out["leak"].append((d.path, "%s.r%dc%d"
                                            % (tpath, r, c), texts[0][:30]))


def measure_c_ablation(paths, base):
    """파트 표를 뺀 IR₀ 로 다시 변환해 처음 것과 맞댄다 — 바뀐 문서의 줄 셈.

    `(바뀐 문서 열, 다시 변환한 문서 수, ℓ 이 받은 IR₀ 에 남은 파트 표 수)`.
    남은 표가 0 이 아니면 빼기가 변환에 닿지 않은 것이다.
    """
    changed, done, left = [], 0, 0
    real = parse.parse
    parse.parse = lambda path: _without_part_tables(real(path))
    try:
        for path in paths:
            if path not in base:
                continue
            for key in _SEEN:
                _SEEN[key].clear()
            markdown, _ = convert(path)
            done += 1
            seen = _SEEN["low"][-1][0]
            left += sum(sum(1 for _ in _part_tables(part.blocks, part.name))
                        for part in seen.parts if part.kind in C_DROPPED)
            if markdown != base[path]:
                changed.append((path,) + _line_diff(base[path], markdown))
    finally:
        parse.parse = real
    return changed, done, left


def report_c(data, recount, ablated, w) -> str:
    w("## C · Q-21 — 파트 안의 표 (walk.tables 가 돌지 않는다)")
    w("")
    w("| 파트 | 표 (중첩 포함) | 그 가운데 중첩 | 문서 | 글자 있는 칸 | 0번 | "
      "1번 | 2번 이상 | 그 가운데 본문 글자와 겹침 |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    total = collections.Counter()
    for kind in C_KINDS:
        tables = data["tables"][(kind, False)] + data["tables"][(kind, True)]
        cells = [data["cells"][(kind, x)] for x in ("0번", "1번", "2번 이상")]
        row = (tables, data["tables"][(kind, True)],
               len(data["docs"][kind]), sum(cells)) + tuple(cells) + (
                   data["cells"][(kind, "본문 글자와 겹침")],)
        total.update(dict(enumerate(row)))
        w("| %s | %d | %d | %d | %d | %d | %d | %d | %d |" % ((kind,) + row))
    w("| 합 | %d | %d | %d | %d | %d | %d | %d | %d |"
      % (total[0], total[1], len(set().union(*data["docs"].values())),
         total[3], total[4], total[5], total[6], total[7]))
    w("")
    w("(셈 = 글자 셈 — 쪽 표지 줄과 `|` 를 양쪽에서 뺐다 · 문서 합은 고유 경로 "
      "수 · 고유 바이트 %d)" % _distinct(set().union(*data["docs"].values())))
    w("구조 셈 — `src` 가 머리말 · 꼬리말 · 메모 파트를 가리키는 IR₂ 노드: %d"
      % data["src"])
    w("글자 셈 ≥ 1 인데 본문 · 각주 · 미주 IR₀ 글자에 없는 칸: %d"
      % len(data["leak"]))
    for doc, path, text in sorted(data["leak"],
                                  key=lambda x: (_nfc(x[0]), x[1])):
        w("    %s %s %r" % (_short(doc), path, text))
    w("")
    ablated, done, left = ablated
    w("빼기 실험 — 머리말 · 꼬리말 · 메모의 표를 IR₀ 에서 빼고 다시 변환한 문서 "
      "%d (대상 %d) · ℓ 이 받은 IR₀ 에 남은 그 파트 표 %d · 출력이 바뀐 문서 %d · "
      "줄 (지운 쪽 표지 %d · 지운 그 밖 %d · 더한 쪽 표지 %d · 더한 그 밖 %d)"
      % ((done, len(data["ablate"]), left, len(ablated))
         + tuple(sum(c[k] for c in ablated) for k in range(1, 5))))
    for item in sorted(ablated, key=lambda x: _nfc(x[0])):
        w("    %s 줄 %s" % (_short(item[0]), item[1:]))
    if recount is not None:
        name, found, read, failed = recount
        w("")
        w("다시 센 목록 (%s) — 읽힌 %d · 실패 %d · 표 %s" % (
            name, read, failed, " · ".join(
                "%s %d(중첩 %d)" % (kind, found[(kind, False)]
                                   + found[(kind, True)], found[(kind, True)])
                for kind in C_KINDS)))
    notes = (data["tables"][("footnotes", False)]
             + data["tables"][("footnotes", True)]
             + data["tables"][("endnotes", False)]
             + data["tables"][("endnotes", True)])
    w("")
    if ablated or notes or data["src"] or left:
        verdict = ("(가) 다: 파트 표를 빼면 출력이 바뀌는 문서 %d · 파트를 "
                   "가리키는 IR₂ 노드 %d · 각주 · 미주 안 표 %d"
                   % (len(ablated), data["src"], notes))
    else:
        verdict = ("(가) 아니다: 0 — 머리말 · 꼬리말 · 메모 표는 출력에 닿지 "
                   "않고(빼도 바이트 동일 · D-140 이 뜻한 손실) 각주 · 미주 안 "
                   "표는 0 이다 — Q-59 로 내린다")
    w("판정 C — " + verdict)
    return verdict


# ── D ────────────────────────────────────────────────────────────────────


def _body_tables(blocks, path="body"):
    """`heights.block_height` 가 걷는 표 — 본문 블록 · 칸 안 · 블록 `Sdt`."""
    for index, block in enumerate(blocks):
        here = "%s[%d]" % (path, index)
        if isinstance(block, ir0.Table):
            yield here, index if path == "body" else None, block
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row.cells):
                    yield from _body_tables(cell.blocks,
                                            "%s.r%dc%d" % (here, r, c))
        elif isinstance(block, ir0.Sdt):
            yield from _body_tables(block.blocks, here + "sdt")


def measure_d_targets(d: Doc, fixed, out: dict) -> None:
    """F-50 이 걸리는 표 · 행 · 블록 높이."""
    hit_docs = False
    for tpath, _index, table in _body_tables(d.doc.body):
        widths = [length.value for length in table.grid]
        rows = [r for r, row in enumerate(table.rows) if _before(row)]
        if not rows:
            continue
        out["tables"] += 1
        out["docs"].add(d.path)
        if not widths:
            out["no grid"] += 1
            continue
        moved = 0
        for r in rows:
            row = table.rows[r]
            out["rows"] += 1
            prop = row.props.get("trPr/trHeight")
            if (heights._int(prop, "val", 0)
                    and heights._attr(prop, "hRule") == "exact"):
                out["exact"] += 1
                continue
            old = new = 0
            moves = False
            for cell in row.cells:
                span = max(cell.grid_span, 1)
                if (sum(widths[old:old + span])
                        != sum(widths[_before(row) + new:
                                      _before(row) + new + span])):
                    moves = True
                old += span
                new += span
            moved += moves
        out["rows moved"] += moved
        if moved:
            out["tables moved"] += 1
            out["moved docs"].add(d.path)
            hit_docs = True
    if not hit_docs or d.tall is None:
        return
    scale, before = d.tall
    heights.table_height = fixed
    try:
        after = _REAL["heights"](d.doc, scale)
    finally:
        heights.table_height = _REAL["table"]
    # 추정 경계는 꼬리(마지막 캐시 뒤)에서 · 기하가 있을 때만 더한다 (D-156 ·
    # `pages.refine`). 높이가 바뀐 블록이 그 자리에 있는지 함께 적는다
    tail = pages._tail_start(d.labels.bounds0)
    told = d.labels.verdict
    usable = bool(told is not None and told.geometry)
    for index, (a, b) in enumerate(zip(before, after)):
        if a != b:
            out["blocks"].append((d.path, index, a, b, tail, usable))


def _line_diff(old: str, new: str):
    """줄 대조 — `(지운 쪽 표지, 지운 그 밖, 더한 쪽 표지, 더한 그 밖)`."""
    a, b = old.split("\n"), new.split("\n")
    found = [0, 0, 0, 0]
    match = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in match.get_opcodes():
        if op == "equal":
            continue
        for line in a[i1:i2]:
            found[0 if _PAGE.match(line) else 1] += 1
        for line in b[j1:j2]:
            found[2 if _PAGE.match(line) else 3] += 1
    return tuple(found)


def measure_d_rerun(paths, base, patch):
    """`patch` 로 바꾼 `table_height` 로 다시 변환해 처음 것과 맞댄다."""
    changed = []
    heights.table_height = patch
    try:
        for path in paths:
            if path not in base:
                continue
            for key in _SEEN:
                _SEEN[key].clear()
            markdown, _ = convert(path)
            if markdown != base[path]:
                changed.append((path,) + _line_diff(base[path], markdown))
    finally:
        heights.table_height = _REAL["table"]
    return changed


def report_d(targets, fixed_changes, swell_changes, patch_line, read,
             w) -> str:
    w("## D · Q-60 — F-50 (heights 의 열 커서가 gridBefore 를 빼먹는다)")
    w("")
    w("바로잡은 줄 (메모리에서만 · 사본 소스에서 한 줄): `%s` → `%s`"
      % patch_line)
    w("")
    w("| 대상 | 수 |")
    w("|---|---:|")
    w("| `gridBefore > 0` 행이 있는 본문 표 (칸 안 · Sdt 포함) | %d |"
      % targets["tables"])
    w("| 그 표가 있는 문서 (고유 바이트) | %d (%d) |"
      % (len(targets["docs"]), _distinct(targets["docs"])))
    w("| 그 가운데 `tblGrid` 가 빈 표 | %d |" % targets["no grid"])
    w("| `gridBefore > 0` 행 | %d |" % targets["rows"])
    w("| 그 가운데 `hRule=exact` (열 폭을 읽지 않는다) | %d |"
      % targets["exact"])
    w("| 칸 폭이 바뀌는 행 | %d |" % targets["rows moved"])
    w("| 칸 폭이 바뀌는 표 | %d |" % targets["tables moved"])
    w("| 그 문서 (고유 바이트) | %d (%d) |"
      % (len(targets["moved docs"]), _distinct(targets["moved docs"])))
    w("| 높이가 바뀌는 최상위 블록 | %d |" % len(targets["blocks"]))
    w("")
    for path, index, a, b, tail, usable in sorted(
            targets["blocks"], key=lambda x: (_nfc(x[0]), x[1])):
        w("    %s body[%d] 높이 %d → %d twip · 꼬리 시작 body[%d] · %s · 기하 %s"
          % (_short(path), index, a, b, tail,
             "꼬리 안" if index >= tail else "꼬리 앞",
             "있음" if usable else "없음"))
    inside = sum(1 for x in targets["blocks"] if x[1] >= x[4] and x[5])
    w("")
    w("높이가 바뀐 블록 가운데 추정 경계를 더하는 자리(꼬리 안 · 기하 있음): %d"
      % inside)
    w("")
    for name, changes in (("바로잡은 제품", fixed_changes),
                          ("대조 변이 (표 높이 × 10)", swell_changes)):
        page = sum(1 for c in changes if c[1] or c[3])
        w("%s — 다시 변환한 문서 %d · 출력이 바뀐 문서 %d · 쪽 표지 줄이 바뀐 "
          "문서 %d · 줄 (지운 쪽 표지 %d · 지운 그 밖 %d · 더한 쪽 표지 %d · "
          "더한 그 밖 %d)"
          % ((name, read, len(changes), page)
             + tuple(sum(c[k] for c in changes) for k in range(1, 5))))
    w("")
    if any(c[1] or c[3] for c in fixed_changes):
        verdict = ("(가) 다: 쪽 표지 줄이 바뀐 문서 %d"
                   % sum(1 for c in fixed_changes if c[1] or c[3]))
    else:
        verdict = ("(가) 아니다: 바로잡아도 출력이 바뀐 문서 %d · 쪽 표지 줄 0 "
                   "— Q-59 로 내린다" % len(fixed_changes))
    w("판정 D — " + verdict)
    return verdict


# ── E ────────────────────────────────────────────────────────────────────


def measure_e(d: Doc, out: list) -> None:
    """캡션 둘 이상인 대상마다 네 차례 · I1′ (c) · 알려진 실패 · 셈."""
    caps = collections.defaultdict(list)
    for node in d.result.nodes:
        if node.tag == "caption" and node.target:
            caps[node.target].append(node)
    many = {t: c for t, c in caps.items() if len(c) >= 2}
    if not many:
        return
    source = [n.path for n in d.labels.refined]
    final = [n.path for n in d.result.nodes]
    leaves = [n.path for n in d.result.tree.nodes()]
    at_leaf = {path: k for k, path in enumerate(leaves)}

    def leaf(path):
        return at_leaf.get(path, len(leaves))

    note = invariants._i1(d.doc, d.labels)
    known = invariants.known_as("I1′", note) if note else ""
    plain = _flat(_IMAGE.sub("", d.markdown))
    alts = collections.Counter()
    for block in _ir2_blocks(d.made.blocks):
        for item in getattr(block, "inlines", ()) or ():
            if isinstance(item, ir2.Image):
                alts[_flat(item.alt)] += 1
    for target, nodes in sorted(many.items(),
                                key=lambda kv: final.index(kv[0])):
        involved = [n.path for n in nodes] + [target]
        low = min(final.index(p) for p in involved)
        high = max(final.index(p) for p in involved)
        window = final[low:high + 1]
        in_tree = sorted(window, key=leaf)
        texts = [_flat(n.text) for n in nodes]
        where = [plain.find(t) if t else -1 for t in texts]
        written = [n.path for n, at in sorted(zip(nodes, where),
                                              key=lambda x: x[1]) if at >= 0]
        written_source = sorted(written, key=source.index)
        out.append(dict(
            doc=d.path, target=target,
            tag=next(n.tag for n in d.result.nodes if n.path == target),
            captions=[n.path for n in nodes],
            source=sorted(involved, key=source.index),
            final=sorted(involved, key=final.index),
            tree=sorted(involved, key=leaf),
            window=window, in_tree=in_tree, local_c=window == in_tree,
            doc_c=final == leaves, note=note, known=known,
            counts=[d.blocks[n.path] for n in nodes],
            texts=[d.flat.count(t) if t else -1 for t in texts],
            plain=[plain.count(t) if t else -1 for t in texts],
            alts=[alts[t] if t else 0 for t in texts],
            empty=[not t for t in texts],
            written=written, written_ok=written == written_source))


def report_e(rows, w) -> str:
    w("## E · Q-28 — 대상 하나에 캡션 둘 이상 (F-41)")
    w("")
    w("대상 %d · 문서 %d (고유 바이트 %d) · 캡션 %d (글자 없는 캡션 %d)"
      % (len(rows), len({r["doc"] for r in rows}),
         _distinct({r["doc"] for r in rows}),
         sum(len(r["captions"]) for r in rows),
         sum(sum(r["empty"]) for r in rows)))
    w("")
    for r in sorted(rows, key=lambda r: (_nfc(r["doc"]), r["target"])):
        w("    %s %s (%s) 캡션 %s" % (_short(r["doc"]), r["target"], r["tag"],
                                    " · ".join(r["captions"])))
        w("        원문 차례   %s" % " → ".join(r["source"]))
        w("        최종 열     %s" % " → ".join(r["final"]))
        w("        트리 잎     %s" % " → ".join(r["tree"]))
        w("        구간(최종)  %s" % " → ".join(r["window"]))
        w("        구간(트리)  %s" % " → ".join(r["in_tree"]))
        w("        I1′ (c) 이 구간 %s · 문서 %s"
          % ("같다" if r["local_c"] else "**다르다**",
             "같다" if r["doc_c"] else "**다르다**"))
        w("        invariants._i1 — %s · 알려진 실패 %s"
          % (r["note"][:60] + ("…" if len(r["note"]) > 60 else "")
             if r["note"] else "위반 없음", r["known"] or "아님"))
        w("        캡션 구조 셈 %s · 글자 셈 %s · 그림 뺀 글자 셈 %s · alt %s"
          % (r["counts"], r["texts"], r["plain"], r["alts"]))
        w("        출력 차례(글자 있는 캡션) %s · 원문 차례와 %s"
          % (" → ".join(r["written"]) or "-",
             "같다" if r["written_ok"] else "**다르다**"))
    caps = [(n, e) for r in rows for n, e in zip(r["counts"], r["empty"])
            if not e]
    three = collections.Counter(_three(n) for n, _ in caps)
    w("")
    w("글자 있는 캡션 %d — 구조 셈 0번 %d · 1번 %d · 2번 이상 %d"
      % (len(caps), three["0번"], three["1번"], three["2번 이상"]))
    bad = [r for r in rows if not r["local_c"] or not r["written_ok"]]
    masked = [r for r in bad if r["known"]]
    w("I1′ (c) 가 깨지거나 출력 차례가 다른 대상 %d · 그 가운데 invariants 가 "
      "알려진 실패로 가린 것 %d" % (len(bad), len(masked)))
    w("")
    if bad:
        verdict = ("(가) 다: 출력 차례가 원문 차례와 다른 자리 %d (문서 %d)"
                   % (len(bad), len({r["doc"] for r in bad})))
    else:
        verdict = "(가) 아니다: 0 — Q-59 로 내린다"
    w("판정 E — " + verdict)
    return verdict


# ── 묶음 ─────────────────────────────────────────────────────────────────


def _short(path: str) -> str:
    """결과에 적는 문서 이름 — NFC 경로. 받은 코퍼스는 해시 앞 16 글자."""
    path = _nfc(path)
    name = os.path.basename(path)
    if re.fullmatch(r"[0-9a-f]{64}\.docx", name):
        return name[:16]
    return path


_BYTES: dict = {}


def _distinct(paths) -> int:
    """경로 묶음의 **고유 바이트** 문서 수 — 목록에 같은 바이트의 경로가 있다."""
    for path in paths:
        if path not in _BYTES:
            with open(path, "rb") as handle:
                _BYTES[path] = hashlib.sha256(handle.read()).hexdigest()
    return len({_BYTES[path] for path in paths})


def _paths(listfile: str):
    with open(listfile, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip()]


def _print_of(paths) -> str:
    """목록의 지문 — NFC 로 고친 경로를 차례로 이은 글의 sha256 앞 16 글자.

    목록 파일의 자리 · 차례 · NFC/NFD 에 기대지 않는다.
    """
    joined = "\n".join(sorted(_nfc(p) for p in paths))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def main() -> int:
    listfile, target = ARGV[1], ARGV[2]
    listfile = os.path.abspath(listfile)
    target = os.path.abspath(target)
    recount_file = os.path.abspath(RECOUNT) if RECOUNT else None
    os.chdir(ROOT)
    paths = _paths(listfile)
    order = sorted(paths, key=lambda p: _nfc(p).encode("utf-8"))
    fixed, *patch_line = _fixed_table_height()

    a_rows, b_cells, e_rows = [], [], []
    c_data = dict(tables=collections.Counter(), cells=collections.Counter(),
                  docs=collections.defaultdict(set), leak=[], src=0,
                  ablate=set())
    d_targets = dict(tables=0, rows=0, exact=0, docs=set(), blocks=[])
    d_targets.update({"no grid": 0, "rows moved": 0, "tables moved": 0,
                      "moved docs": set()})
    base, failed = {}, []
    for path in order:
        try:
            d = _run(path)
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 세고 넘어간다
            failed.append((path, type(exc).__name__))
            continue
        base[path] = d.markdown
        measure_a(d, a_rows)
        measure_b(d, b_cells)
        measure_c(d, c_data)
        measure_d_targets(d, fixed, d_targets)
        measure_e(d, e_rows)
    ablated = measure_c_ablation(
        [p for p in order if p in c_data["ablate"]], base)
    fixed_changes = measure_d_rerun(order, base, fixed)
    swell_changes = measure_d_rerun(order, base, _swelled_table_height)

    recount = None
    if recount_file:
        found, read, bad = collections.Counter(), 0, 0
        for path in _paths(recount_file):
            try:
                found.update(census_c(parse.parse(path)))
                read += 1
            except Exception:  # noqa: BLE001
                bad += 1
        listed = _paths(recount_file)
        recount = ("경로 %d · 지문 %s" % (len(listed), _print_of(listed)),
                   found, read, bad)

    lines: list = []
    w = lines.append
    w("# Q-135 — 쌓인 ④ · ⑤ 항목의 (가) 판정 (측정 전용)")
    w("")
    w("03_src 묶음 해시 %s · 04_check 묶음 해시 %s" % (TREE, CHECKS_TREE))
    w("목록 — 경로 %d · 지문 %s · 변환 %d · 실패 %d (%s)"
      % (len(paths), _print_of(paths), len(base), len(failed),
         " · ".join("%s %s" % (_short(p), e) for p, e in failed)))
    w("도구 05_external/tools/q135_cases.py · 문서 차례는 NFC 경로 차례")
    w("")
    verdicts = [report_a(a_rows, w)]
    w("")
    verdicts.append(report_b(b_cells, w))
    w("")
    verdicts.append(report_c(c_data, recount, ablated, w))
    w("")
    verdicts.append(report_d(d_targets, fixed_changes, swell_changes,
                             tuple(patch_line), len(base), w))
    w("")
    verdicts.append(report_e(e_rows, w))
    w("")
    w("## 판정 다섯")
    w("")
    for name, verdict in zip("ABCDE", verdicts):
        w("    %s  %s" % (name, verdict))
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    print("\n".join("%s  %s" % pair for pair in zip("ABCDE", verdicts)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
