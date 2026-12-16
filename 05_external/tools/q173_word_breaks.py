# -*- coding: utf-8 -*-
"""Q-173 — Word 가 같은 자리의 쪽 나눔 여럿을 따로 넘기는가 (측정 전용).

    git archive <커밋> 03_src | tar -x -C <사본 자리>
    python3 -I -B 05_external/tools/q173_word_breaks.py \\
        --src <사본의 03_src> --tree <묶음 해시> \\
        --root <저장소 뿌리> --work <모래상자> [--no-word] > <결과>

제품 · 검사기 · 저장소의 원본 문서를 바꾸지 않는다. 결과는 표준출력에,
진행은 표준오류에 쓴다. 끝값 0 은 끝까지 읽었다는 뜻이고 1 은 아래
"멈춘다" 의 자리다.

## 묻는 것 — Q-169 가 "Word 로 가를 자리" 로 남긴 셋

    A  표 칸 첫 글자 앞의 `w:br page` 둘과 `w:br column` 하나 — 같은 자리의
       쪽 나눔 둘이 두 쪽인가 · 단이 하나인 절의 단 나눔이 쪽 넘김인가
    B  표 칸 첫 글자 앞의 `w:br page` 셋 — 세 쪽인가
    C  표 칸 머리의 캐시(`w:lastRenderedPageBreak`) 뒤 `w:br page` — 수동
       나눔이 쪽 하나를 더하는가

자리는 문서 경로와 본문 블록 번호(`body[N]` — 제품의 블록 차례)로 적는다.
그 블록 안에서 `w:br page` 가 든 첫 문단을 찾고, 그 문단의 첫 글자(공백 아닌
`w:t`) 앞에 놓인 `w:br` 와 캐시를 차례대로 읽은 것이 **머리 꼴**이다. 머리
꼴이 `CASES` 의 꼴과 다르면 멈춘다 — 다른 자리를 재는 것이다.

블록 차례는 제품의 것과 같게 원 XML 에서 따로 센다 — 본문 직속 `w:p`(그
문단에 앵커된 글상자의 블록이 바로 뒤에 온다 · `mc:Fallback` 쪽은 빼고 더
안쪽 문단의 상자는 그 문단 차례에) · `w:tbl` · `w:sdt`. 센 블록 수가 제품의
`len(doc.body)` 와 다르거나, 그 블록의 우리 선언 경계(`br type="page"`) 수가
머리 꼴의 `w:br page` 수와 다르면 멈춘다.

## 변형 — `word/document.xml` 의 그 `w:br` 요소만 뺀다

원본을 모래상자로 바이트 그대로 복사한 것이 **원본 사본**이다. 변형은 그
사본의 `word/document.xml` 에서 고른 `<w:br …/>` 태그 글자만 잘라 내고 나머지
묶음 항목은 바이트 그대로 다시 묶는다. XML 을 `ElementTree` 로 다시 쓰지
않는다 — 이름공간 접두어와 선언이 바뀌어 다른 문서가 된다. 자를 자리는 원
글자에서 `<w:br` 태그를 차례로 세어 찾고, 그 수와 각 태그의 `w:type` 이
`ElementTree` 로 센 `w:br` 요소 차례와 같은지 확인한다(다르면 멈춘다).

다시 묶는 일이 쪽 수를 바꾸지 않는지 보는 **재포장 대조**(아무 요소도 빼지
않고 같은 길로 다시 묶은 것)를 문서마다 하나 둔다.

변형의 이름과 뺄 것은 머리 꼴에서 정한다.

    pK    머리 꼴의 `w:br page` 가운데 **뒤에서부터** K 개
    c     `w:br column`
    all   머리 꼴의 `w:br` 전부 (`w:br column` 이 있을 때만 따로 둔다 —
          없으면 마지막 pK 가 전부다)

## Word 로 읽기 (Q-151 의 길)

`open -g -a "Microsoft Word" <사본>` 으로 열고, 문서가 열릴 때까지
`exists document` 를 묻고, `compute statistics … statistic pages` 로 쪽 수를
**두 번** 읽고, `close … saving no` 로 **저장하지 않고 닫은 뒤** 닫혔는지
다시 묻는다. Word 의 설정은 건드리지 않고 Word 를 끝내지 않는다.

이것을 **두 바퀴** 한다 — 모든 사본을 한 번씩 연 뒤 다시 처음부터 연다.
한 번 연 문서에서 잇달아 읽은 두 값은 **함께 틀릴 수 있다**(조판이 끝나기
전의 값이 두 번 나온다) — 같은 열기 안의 두 읽기는 서로의 증인이 되지
못한다. 그래서 따로 연 두 바퀴의 네 읽기가 모두 같을 때만 판정에 쓴다.

문서는 **사본의 이름(`q173_…`)으로만** 가리킨다. Word 에 이미 열린 다른
문서는 수도 이름도 묻지 않는다 — 사람이 연 문서를 읽지도 건드리지도 않기
위해서다. 그래서 끝 관문은 "열린 문서 0" 이 아니라 **"이 도구의 사본이
하나도 열려 있지 않다"** 이다. 열기 전에 사본의 이름이 하나라도 이미 열려
있으면 아무것도 열지 않고 멈춘다.

## 우리 셈

변형마다 사본의 제품으로 `parse` → `pipeline.run` 을 돌려 P₀ 의 쪽 수(마지막
블록 범위의 끝)와 P₁ 의 쪽 수(`verdict.pages`)를 읽는다.

## 판정 — 한 곳(`judge` · `conclude`)에서만

Δ 는 원본 사본의 쪽 수에서 변형의 쪽 수를 뺀 값이다 (Word · 우리 각각).

변형의 **갈래** — 뺀 뒤에도 그 자리에 `w:br page` 가 하나라도 남으면
**남김**이다. 남은 나눔이 그 자리의 넘김(Word 가 넘긴다면)을 그대로 지키므로
뒤의 조판 흐름이 그대로이고, Δ 는 뺀 나눔들이 더하던 쪽 수다 — Word 가 그
자리에서 아예 넘기지 않아도 Δ 0 은 "뺀 나눔이 쪽을 더하지 않는다" 로 맞다.
남는 것이 없으면 **흐름**이다 — 그 자리의 넘김 자체가 사라질 수 있어 뒤의
흐름이 바뀐다.

쪽 홀짝을 맞추는 절(`oddPage` · `evenPage`)이 문서에 있으면 쪽 하나가 빠질 때
Word 가 빈 쪽을 하나 넣어 Δ 가 가려질 수 있다. 그런 문서의 변형은 판정하지
않는다 — 결과의 "절" 줄이 문서마다 절 종류의 수를 적는다(본문의 `w:sectPr`
— 문단 속성 안 · 본문 끝. 종류가 없으면 `nextPage`).

    남김   Word Δ = 뺀 수  →  뺀 나눔마다 쪽 하나
           Word Δ = 0      →  뺀 나눔이 쪽을 더하지 않는다
           그 밖           →  가를 수 없음 (흐름이 다른 자리에서 바뀌었다)
           가른 것은 우리 P₀ Δ 와 견준다 — 같으면 정당 · 다르면 결함 후보
    흐름   판정에 쓰지 않는다. 다만 C 는 흐름 변형 하나뿐이라 따로 본다 —
           캐시 자리에 자연 넘김이 있고 수동 나눔이 그 위에 쪽을 더하는
           두 넘김이면 나눔을 뺀 뒤에도 자연 넘김이 남아 Word Δ 는 1 이어야
           한다. 그래서 Word Δ = 0 은 두 넘김을 배제한다(우리는 둘로 센다 →
           결함 후보). Word Δ = 1 은 두 넘김과 "나눔이 행을 민 한 넘김(뺀 뒤
           행이 앞 쪽으로 당겨진다)" 이 같은 수를 내므로 가를 수 없다.

네 읽기(두 바퀴 × 두 번)가 모두 같지 않은 변형은 판정하지 않는다.

## 원문 글자를 찍지 않는다

결과에는 경로(저장소 상대) · 블록 번호 · 행 · 칸 · 문단 차례 · 요소 차례 ·
요소 종류 · 수만 찍는다. 문단 차례는 `word/document.xml` 의 모든 `w:p` 를
문서 차례로 센 0 부터의 번호이고 요소 차례는 모든 `w:br` 를 같은 식으로 센
번호다(`mc:Fallback` 안 사본도 센다). 모래상자의 자리는 결과에 적지 않는다.

## 멈춘다

    · `--src` 의 묶음 해시가 `--tree` 로 시작하지 않는다 · `word2md` 가 사본
      밖에서 왔다
    · 머리 꼴 · 블록 수 · 선언 경계 수 · `<w:br` 글자 수가 위와 어긋난다
    · 열기 전에 사본과 같은 이름의 문서가 Word 에 이미 열려 있다
    · Word 가 문서를 열지 못했다 · 쪽 수를 읽지 못했다 · 닫은 문서가 남아
      있다(저장을 묻는 창일 수 있다) — 창을 건드리지 않고 그 자리에서 끝낸다
"""

from __future__ import annotations

import hashlib
import os
import plistlib
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile

USAGE = ("사용법: q173_word_breaks.py --src <사본의 03_src> --tree <묶음 해시> "
         "--root <저장소 뿌리> --work <모래상자> [--no-word]")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q169_pages.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라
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


def _take(argv):
    """인자를 꺼내고 사본의 묶음 해시를 확인한 뒤 사본을 경로 맨 앞에 둔다.

    import 보다 먼저 부른다 — 뒤에서 넣으면 다른 자리의 `word2md` 가 앞에 올
    수 있다.
    """
    want = {"--src": None, "--tree": None, "--root": None, "--work": None}
    use_word = True
    index = 1
    while index < len(argv):
        one = argv[index]
        if one in want and index + 1 < len(argv):
            want[one] = argv[index + 1]
            index += 2
            continue
        if one == "--no-word":
            use_word = False
            index += 1
            continue
        raise SystemExit(USAGE)
    if (not all(want.values())
            or not os.path.isdir(os.path.join(want["--src"], "word2md"))
            or not os.path.isdir(want["--work"])):
        raise SystemExit(USAGE)
    src = os.path.realpath(want["--src"])
    got = tree_hash(src)
    if len(want["--tree"]) < 7 or not got.startswith(want["--tree"].lower()):
        raise SystemExit("--src 의 묶음 해시 %s 가 --tree %s 와 다르다"
                         % (got, want["--tree"]))
    sys.path.insert(0, src)
    return (src, got, os.path.realpath(want["--root"]),
            os.path.realpath(want["--work"]), use_word)


SRC, TREE, ROOT, WORK, USE_WORD = _take(sys.argv)

import word2md  # noqa: E402

_WHERE = os.path.realpath(list(word2md.__path__)[0])
if not _WHERE.startswith(SRC + os.sep):
    raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)

from word2md import parse  # noqa: E402
from word2md.dla import pages as _pages  # noqa: E402
from word2md.dla import pipeline  # noqa: E402

if not os.path.realpath(parse.__file__).startswith(SRC + os.sep):
    raise SystemExit("word2md.parse 가 사본이 아닌 곳에서 왔다")
sys.stderr.write("03_src 묶음 해시 %s · 사본 %s\n" % (TREE, SRC))
sys.stderr.write("word2md.__path__ %s · word2md.parse.__file__ %s\n"
                 % (list(word2md.__path__), parse.__file__))

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
W_DECL = b'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
DOC_PART = "word/document.xml"
BR_TAG = re.compile(rb"<w:br\b[^>]*>")
BR_TYPE = re.compile(rb'\sw:type="([^"]*)"')
DECLARED = 'br type="page"'
WORD_PLIST = "/Applications/Microsoft Word.app/Contents/Info.plist"
Q151 = "05_external/results/Q151_word_pages.tsv"
OPEN_WAIT = 240
READ_WAIT = 300
CLOSE_WAIT = 60
READS = 2
PASSES = 2
# 쪽 홀짝을 맞추는 절 — 쪽 하나가 빠지면 Word 가 빈 쪽을 넣어 Δ 를 가린다
PARITY = ("oddPage", "evenPage")

DATA = "05_external/data/"
# (물음, 저장소 상대 경로, 표 블록 번호들, 머리 꼴) — 자리는 Q-169 결과의 것
CASES = (
    ("A", DATA + "au_gov/dtf_model_report_p1.docx", (350, 363, 378),
     ("page", "page", "column")),
    ("B", DATA + "docx-corpus/files/387919cfe04f114abb0972f0018607b2"
     "1d7b1e1f9fc2c59b5810fe4fb57c3867.docx", (329,),
     ("page", "page", "page")),
    ("C", DATA + "docx-corpus/files/a93b5d624f59136580c85ebab662297e"
     "7f9b04c4aba3954de6365e9a93716c74.docx", (15,),
     ("cache", "page")),
)


class Stop(Exception):
    """그 자리에서 끝낸다 — 까닭을 결과에 적는다."""


def sha256(path: str) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


# ── 원 XML — 블록 차례 · 머리 꼴 ─────────────────────────────────────────


def _textboxes(para):
    """그 문단에 앵커된 상자 — `mc:Fallback` 과 더 안쪽 문단의 상자는 뺀다."""
    parent = {kid: node for node in para.iter() for kid in node}
    out = []
    for box in para.iter(W + "txbxContent"):
        cursor = parent.get(box)
        skip = False
        while cursor is not None and cursor is not para:
            if cursor.tag in (MC + "Fallback", W + "txbxContent", W + "p"):
                skip = True
                break
            cursor = parent.get(cursor)
        if not skip:
            out.append(box)
    return out


def _blocks(owner):
    """본문 블록 차례 — 제품의 `body[N]` 과 같은 차례로 센다."""
    out = []
    for child in owner:
        if child.tag == W + "p":
            out.append(child)
            for box in _textboxes(child):
                out.extend(_blocks(box))
        elif child.tag in (W + "tbl", W + "sdt"):
            out.append(child)
    return out


def _kind(element) -> str:
    if element.tag == W + "lastRenderedPageBreak":
        return "cache"
    return element.get(W + "type", "textWrapping")


def _head(para, br_order):
    """첫 글자 앞의 (종류, `w:br` 요소 차례) 열. 캐시의 요소 차례는 -1."""
    out = []
    for element in para.iter():
        if element.tag == W + "t" and (element.text or "").strip():
            break
        if element.tag == W + "br":
            out.append((_kind(element), br_order[id(element)]))
        elif element.tag == W + "lastRenderedPageBreak":
            out.append(("cache", -1))
    return out


def _seat(table, para):
    """표 안 (행, 칸, 칸 안 문단) — 직속 자식으로 센다. 못 찾으면 None."""
    for row_no, row in enumerate(table.findall(W + "tr")):
        for cell_no, cell in enumerate(row.findall(W + "tc")):
            for para_no, inner in enumerate(cell.findall(W + "p")):
                if inner is para:
                    return row_no, cell_no, para_no
    return None


def _sections(root):
    """본문 `w:sectPr` 의 종류 열 — 문단 속성 안 · 본문 끝. 없으면 nextPage."""
    found = [p.find(W + "pPr/" + W + "sectPr") for p in root.iter(W + "p")]
    found.append(root.find(W + "body/" + W + "sectPr"))
    out = []
    for node in found:
        if node is None:
            continue
        kind = node.find(W + "type")
        out.append("nextPage" if kind is None
                   else kind.get(W + "val", "nextPage"))
    return out


def locate(raw: bytes, block_numbers, shape):
    """(블록 수, 자리 열, `w:br` 종류 열, 절 종류 열). 자리는 dict 다."""
    root = ET.fromstring(raw)
    blocks = _blocks(root.find(W + "body"))
    para_order = {id(p): n for n, p in enumerate(root.iter(W + "p"))}
    all_br = list(root.iter(W + "br"))
    br_order = {id(b): n for n, b in enumerate(all_br)}
    spots = []
    for number in block_numbers:
        table = blocks[number]
        if table.tag != W + "tbl":
            raise Stop("body[%d] 가 표가 아니다" % number)
        para = next((p for p in table.iter(W + "p")
                     if any(_kind(b) == "page" for b in p.iter(W + "br"))),
                    None)
        if para is None:
            raise Stop("body[%d] 에 w:br page 가 든 문단이 없다" % number)
        head = _head(para, br_order)
        if tuple(kind for kind, _ in head) != shape:
            raise Stop("body[%d] 머리 꼴 %s 가 기대한 꼴 %s 가 아니다"
                       % (number, " ".join(k for k, _ in head),
                          " ".join(shape)))
        spots.append({"block": number, "seat": _seat(table, para),
                      "para": para_order[id(para)], "head": head})
    return len(blocks), spots, [_kind(b) for b in all_br], _sections(root)


def _br_spans(raw: bytes, kinds):
    """원 글자에서 `<w:br …/>` 태그의 (시작, 끝) 열 — 요소 차례와 맞춘다."""
    if W_DECL not in raw:
        raise Stop("w 접두어가 WordprocessingML 이름공간이 아니다")
    spans = []
    for match in BR_TAG.finditer(raw):
        tag = match.group(0)
        if not tag.endswith(b"/>"):
            raise Stop("닫는 태그가 따로 있는 w:br 가 있다")
        got = BR_TYPE.search(tag)
        kind = got.group(1).decode("ascii") if got else "textWrapping"
        spans.append((match.start(), match.end(), kind))
    if [kind for _, _, kind in spans] != kinds:
        raise Stop("<w:br 글자 차례(%d)가 요소 차례(%d)와 어긋난다"
                   % (len(spans), len(kinds)))
    return spans


def write_variant(source: str, target: str, cuts, spans) -> None:
    """`cuts`(요소 차례)의 태그 글자만 잘라 다시 묶는다. 나머지는 바이트 그대로."""
    with zipfile.ZipFile(source) as zin, zipfile.ZipFile(target, "w") as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == DOC_PART:
                for order in sorted(cuts, reverse=True):
                    start, end, _ = spans[order]
                    data = data[:start] + data[end:]
            fresh = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            fresh.compress_type = info.compress_type
            fresh.external_attr = info.external_attr
            zout.writestr(fresh, data)


def plan(shape):
    """(변형 이름, 뺄 머리 꼴 자리들). 머리말 "변형" 의 규칙."""
    pages = [n for n, kind in enumerate(shape) if kind == "page"]
    columns = [n for n, kind in enumerate(shape) if kind == "column"]
    out = [("p%d" % k, tuple(pages[-k:])) for k in range(1, len(pages) + 1)]
    if columns:
        out.append(("c", tuple(columns)))
        out.append(("all", tuple(pages + columns)))
    return out


# ── 우리 셈 ──────────────────────────────────────────────────────────────


def ours(path: str, block_numbers):
    """(블록 수, P₀ 쪽 수, P₁ 쪽 수, {블록: (선언 경계, 캐시 경계)})."""
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    p0 = max(label.span[1] for label in labels.pages0)
    at = {}
    for number in block_numbers:
        here = [b for b in labels.bounds0 if b.block == "body[%d]" % number]
        declared = sum(1 for b in here if DECLARED in b.sources)
        cached = sum(1 for b in here if any(
            piece.startswith(_pages.CACHE_EVIDENCE + "[")
            for piece in b.sources))
        at[number] = (declared, cached)
    return len(doc.body), p0, labels.verdict.pages, at


# ── Word ─────────────────────────────────────────────────────────────────


def osa(lines, timeout):
    cmd = ["osascript"]
    for line in lines:
        cmd += ["-e", line]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout)
        return done.returncode, done.stdout.strip(), done.stderr.strip()
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


def word_has(name: str):
    """참 · 거짓 · 모름(None — Word 가 답하지 않았다)."""
    rc, got, _ = osa(['tell application "Microsoft Word" to exists document '
                      '"%s"' % name], 30)
    if rc != 0:
        return None
    return got == "true"


def word_close(name: str) -> None:
    osa(['tell application "Microsoft Word" to close document "%s" '
         'saving no' % name], 120)
    began = time.time()
    while word_has(name) is not False:
        if time.time() - began > CLOSE_WAIT:
            raise Stop("닫히지 않음 — 저장을 묻는 창일 수 있다: %s" % name)
        time.sleep(1)


def word_pages(path: str):
    """사본을 열어 쪽 수를 두 번 읽고 저장하지 않고 닫는다."""
    name = os.path.basename(path)
    if word_has(name) is not False:
        raise Stop("같은 이름의 문서가 이미 열려 있거나 Word 가 답하지 않는다: "
                   "%s" % name)
    began = time.time()
    if subprocess.run(["open", "-g", "-a", "Microsoft Word", path]).returncode:
        raise Stop("open 이 실패했다: %s" % name)
    while word_has(name) is not True:
        if time.time() - began > OPEN_WAIT:
            raise Stop("열리지 않음: %s" % name)
        time.sleep(1)
    reads = []
    for _ in range(READS):
        rc, got, err = osa(
            ["with timeout of %d seconds" % READ_WAIT,
             'tell application "Microsoft Word" to compute statistics '
             '(document "%s") statistic statistic pages' % name,
             "end timeout"], READ_WAIT + 30)
        if rc != 0 or not got.isdigit():
            reason = "쪽 수를 읽지 못했다: %s (%s)" % (name, err[:80])
            try:
                word_close(name)
            except Stop as error:
                reason += " · %s" % error
            raise Stop(reason)
        reads.append(int(got))
    word_close(name)
    sys.stderr.write("  %s %s %.0f초\n" % (name, reads, time.time() - began))
    return reads


# ── 판정 — 한 곳 ─────────────────────────────────────────────────────────


def judge(row):
    """변형 한 줄의 판정 글자. 머리말 "판정" 의 규칙."""
    if not row["word"]:
        return "-"
    if len(set(row["word"])) != 1:
        return "판정하지 않음 (읽기가 다르다)"
    if row["kind"] in ("원본", "대조") or row["dw"] is None:
        return "-"
    if row["kind"] == "흐름":
        return "흐름 변형 — 판정에 쓰지 않음"
    if row["parity"]:
        return "가를 수 없음 (홀짝 절이 있다)"
    removed, delta = len(row["cut"]), row["dw"]
    if delta == removed:
        found = "뺀 나눔마다 쪽 하나"
    elif delta == 0:
        found = "뺀 나눔이 쪽을 더하지 않는다"
    else:
        return "가를 수 없음 (Word Δ 가 0 도 뺀 수 %d 도 아니다)" % removed
    return "%s · %s" % (found, "정당" if delta == row["d0"] else "결함 후보")


def _agree(rows):
    """같은 물음의 판정 줄들이 한 답이면 그 답, 아니면 None."""
    answers = {judge(row) for row in rows}
    return answers.pop() if len(answers) == 1 else None


def conclude(rows):
    """물음별 결론 줄들."""
    by_name = {row["name"]: row for row in rows}
    out = []
    for title, names in (
            ("A-1 같은 자리의 w:br page 둘을 두 쪽으로 넘기는가 (pK=1 · 남김)",
             ("A350p1", "A363p1", "A378p1")),
            ("A-2 단이 하나인 절의 w:br column 을 쪽 넘김으로 따르는가 "
             "(c · 남김)", ("A350c", "A363c", "A378c")),
            ("B 같은 자리의 w:br page 셋을 세 쪽으로 넘기는가 (p1 · p2 · 남김)",
             ("B329p1", "B329p2"))):
        picked = [by_name[name] for name in names]
        answer = _agree(picked)
        out.append("%s — %s" % (title, answer if answer else
                                "가를 수 없음 (변형마다 답이 다르다: %s)"
                                % " / ".join(judge(r) for r in picked)))
    row = by_name["C15p1"]
    if row["word"] and len(set(row["word"])) != 1:
        answer = "판정하지 않음 (읽기가 다르다)"
    elif row["dw"] is None:
        answer = "-"
    elif row["parity"]:
        answer = "가를 수 없음 (홀짝 절이 있다)"
    elif row["dw"] == 0:
        answer = ("Word Δ 0 — 두 넘김(자연 + 수동)을 배제한다 · 우리는 그 자리를 "
                  "선언 · 캐시 둘로 센다 · 결함 후보")
    elif row["dw"] == 1:
        answer = ("Word Δ 1 — 가를 수 없음 (두 넘김과 나눔이 행을 민 한 넘김이 "
                  "같은 Δ 를 낸다)")
    else:
        answer = "가를 수 없음 (Word Δ %d)" % row["dw"]
    out.append("C 캐시 뒤 w:br page 가 쪽 하나를 더하는가 (p1 · 흐름) — %s"
               % answer)
    return out


# ── 한 벌 ────────────────────────────────────────────────────────────────


def _q151():
    """Q-151 이 읽은 원본의 Word 쪽 수 — 경로 → 값."""
    out = {}
    path = os.path.join(ROOT, Q151)
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            cells = line.rstrip("\n").split("\t")
            if len(cells) >= 6 and not line.startswith("#"):
                out[cells[1]] = cells[5]
    return out


def build():
    """사본 · 변형을 만들고 우리 셈을 붙인다. Word 는 아직 읽지 않는다."""
    rows, spots_out, starts = [], [], {}
    for label, rel, block_numbers, shape in CASES:
        original = os.path.join(ROOT, rel)
        starts[label] = sha256(original)
        copy = os.path.join(WORK, "q173_%s0.docx" % label)
        shutil.copyfile(original, copy)
        if sha256(copy) != starts[label]:
            raise Stop("사본이 원본과 다르다: %s" % label)
        with zipfile.ZipFile(copy) as handle:
            raw = handle.read(DOC_PART)
        count, spots, kinds, sections = locate(raw, block_numbers, shape)
        spans = _br_spans(raw, kinds)
        blocks0, p0, p1, at = ours(copy, block_numbers)
        if blocks0 != count:
            raise Stop("%s 블록 수 %d 가 제품의 %d 와 다르다"
                       % (label, count, blocks0))
        for spot in spots:
            pages = sum(1 for kind, _ in spot["head"] if kind == "page")
            if at[spot["block"]][0] != pages:
                raise Stop("%s body[%d] 의 우리 선언 경계 %d 가 머리 꼴의 "
                           "w:br page %d 와 다르다" % (label, spot["block"],
                                                       at[spot["block"]][0],
                                                       pages))
            spot["ours"] = at[spot["block"]]
        spots_out.append((label, rel, spots, sections))
        base = {"p0": p0, "p1": p1,
                "parity": any(kind in PARITY for kind in sections)}
        rows.append(dict(name=label + "0", label=label, block=None, cut=(),
                         kind="원본", path=copy, **base))
        control = os.path.join(WORK, "q173_%s0z.docx" % label)
        write_variant(copy, control, (), spans)
        rows.append(dict(name=label + "0z", label=label, block=None, cut=(),
                         kind="대조", path=control, parity=base["parity"],
                         **dict(zip(("p0", "p1"), ours(control, ())[1:3]))))
        for spot in spots:
            for suffix, picks in plan(shape):
                cut = tuple(spot["head"][n] for n in picks)
                kept = [kind for n, (kind, _) in enumerate(spot["head"])
                        if n not in picks]
                name = "%s%d%s" % (label, spot["block"], suffix)
                path = os.path.join(WORK, "q173_%s.docx" % name)
                write_variant(copy, path, [order for _, order in cut], spans)
                _, v0, v1, _ = ours(path, ())
                rows.append(dict(name=name, label=label, block=spot["block"],
                                 cut=cut, path=path, p0=v0, p1=v1,
                                 parity=base["parity"],
                                 kind="남김" if "page" in kept else "흐름"))
    for row in rows:
        first = next(r for r in rows if r["label"] == row["label"])
        row["d0"] = first["p0"] - row["p0"]
        row["d1"] = first["p1"] - row["p1"]
        row["word"] = []
        row["dw"] = None
    return rows, spots_out, starts


def read_word(rows):
    """변형마다 Word 쪽 수 — 모든 사본을 한 바퀴씩 `PASSES` 바퀴 연다.

    원본 사본이 먼저 온다 — Δ 의 기준이다. Δ 는 원본 사본과 그 변형의 읽기가
    저마다 모두 같을 때만 센다.
    """
    for number in range(1, PASSES + 1):
        sys.stderr.write("바퀴 %d\n" % number)
        for row in rows:
            row["word"].extend(word_pages(row["path"]))
    for row in rows:
        first = next(r for r in rows if r["label"] == row["label"])
        if len(set(first["word"])) == 1 and len(set(row["word"])) == 1:
            row["dw"] = first["word"][0] - row["word"][0]


def report(rows, spots, starts, ends, gates, stop):
    out = ["# Q-173 — 같은 자리의 쪽 나눔 여럿 · 사본 변형의 Word 쪽 수 "
           "(측정 전용)", ""]
    version = "-"
    if os.path.exists(WORD_PLIST):
        with open(WORD_PLIST, "rb") as handle:
            version = plistlib.load(handle).get("CFBundleShortVersionString",
                                                "-")
    out.append("03_src 묶음 해시 %s · 도구 05_external/tools/"
               "q173_word_breaks.py · Word %s (Info.plist) · Word 읽기 %s"
               % (TREE, version, "켬" if USE_WORD else "끔 (--no-word)"))
    out.append("Δ = 원본 사본의 쪽 수 − 변형의 쪽 수 · 갈래 — 남김(뺀 뒤에도 그 "
               "자리에 w:br page 가 남는다) · 흐름(남지 않는다)")
    out.append("Word 읽기 — 모든 사본을 한 바퀴씩 %d 바퀴 열고 열 때마다 %d 번 "
               "읽는다 · 바퀴는 / 로 가른다" % (PASSES, READS))
    out.append("")
    out.append("## 원본")
    out.append("")
    known = _q151()
    for label, rel, _, sections in spots:
        out.append("%s %s · sha256 시작 %s · Q-151 의 Word %s"
                   % (label, rel, starts[label], known.get(rel, "-")))
        out.append("%s 절 — %s" % (label, " · ".join(
            "%s %d" % (kind, sections.count(kind))
            for kind in sorted(set(sections)))))
    out.append("")
    out.append("## 자리 — 머리 꼴은 첫 글자 앞 요소 차례 (종류 · w:br 요소 "
               "차례 · 캐시는 -)")
    out.append("")
    for label, _, found, _ in spots:
        for spot in found:
            seat = ("r%d c%d 문단 %d" % spot["seat"]) if spot["seat"] else "-"
            head = " ".join("%s#%s" % (kind, order if order >= 0 else "-")
                            for kind, order in spot["head"])
            out.append("%s · body[%d] · 표 %s · 문단 차례 %d · 머리 꼴 %s · "
                       "우리 P₀ 블록 안 경계 — 선언 %d · 캐시 %d"
                       % (label, spot["block"], seat, spot["para"], head,
                          spot["ours"][0], spot["ours"][1]))
    out.append("")
    out.append("## 변형별 쪽 수")
    out.append("")
    out.append("| 변형 | 뺀 요소 (종류#w:br 요소 차례) | 갈래 | Word 읽기 | "
               "Word Δ | 우리 P₀ · P₁ | 우리 Δ P₀ · P₁ | 판정 |")
    out.append("|---|---|---|---|---:|---|---|---|")
    for row in rows:
        cut = " ".join("%s#%d" % piece for piece in row["cut"]) or (
            "없음 (바이트 그대로)" if row["kind"] == "원본" else
            "없음 (재포장)")
        reads = " / ".join(
            ",".join(str(n) for n in row["word"][at:at + READS])
            for at in range(0, len(row["word"]), READS)) or "-"
        delta = "-" if row["dw"] is None else "%d" % row["dw"]
        out.append("| %s | %s | %s | %s | %s | %d · %d | %d · %d | %s |"
                   % (row["name"], cut, row["kind"], reads, delta, row["p0"],
                      row["p1"], row["d0"], row["d1"], judge(row)))
    out.append("")
    out.append("## 물음별 결론")
    out.append("")
    if USE_WORD and not stop:
        out.extend("- " + line for line in conclude(rows))
    else:
        out.append("- Word 를 읽지 않았다")
    out.append("")
    out.append("## 관문")
    out.append("")
    same = sum(1 for label in starts if ends.get(label) == starts[label])
    out.append("원본 sha256 — 시작과 끝이 같은 문서 %d/%d" % (same, len(starts)))
    out.extend(gates)
    if stop:
        out.append("멈춤 — %s" % stop)
    return "\n".join(out) + "\n"


def main() -> int:
    gates, stop = [], ""
    rows, spots, starts = build()
    if USE_WORD:
        names = [os.path.basename(row["path"]) for row in rows]
        try:
            opened = [name for name in names if word_has(name) is not False]
            if opened:
                raise Stop("열기 전에 사본과 같은 이름이 이미 열려 있다: %s"
                           % " ".join(opened))
            read_word(rows)
            left = sum(1 for name in names if word_has(name) is not False)
            gates.append("Word — 이 도구의 사본 %d 개 가운데 시작 때 열려 있던 "
                         "것 0 · 끝에 열려 있는 것 %d (다른 문서는 묻지 않는다)"
                         % (len(names), left))
            steady = sum(1 for row in rows if len(set(row["word"])) == 1)
            gates.append("결정성 — %d 바퀴 × %d 번, 읽기가 모두 같은 사본 "
                         "%d/%d" % (PASSES, READS, steady, len(rows)))
        except Stop as error:
            stop = str(error)
    controls = [row for row in rows if row["kind"] == "대조"]
    gates.append("재포장 대조 — 우리 Δ P₀ · P₁ 이 0 인 문서 %d/%d · Word Δ 가 "
                 "0 인 문서 %s" % (
                     sum(1 for r in controls if r["d0"] == r["d1"] == 0),
                     len(controls),
                     "%d/%d" % (sum(1 for r in controls if r["dw"] == 0),
                                len(controls))
                     if USE_WORD and not stop else "-"))
    ends = {label: sha256(os.path.join(ROOT, rel))
            for label, rel, _, _ in CASES}
    sys.stdout.write(report(rows, spots, starts, ends, gates, stop))
    if stop or ends != starts:
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as error:
        sys.stdout.write("멈춤 — %s\n" % error)
        sys.exit(1)
