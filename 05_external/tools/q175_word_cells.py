# -*- coding: utf-8 -*-
"""Q-175 — Word 가 표 칸 안의 `w:br page` 를 따르는가 (측정 전용).

    git archive <커밋> 03_src | tar -x -C <사본 자리>
    python3 -I -B 05_external/tools/q175_word_cells.py \\
        --src <사본의 03_src> --tree <묶음 해시> \\
        --root <저장소 뿌리> --work <모래상자> [--no-word] [--extra] > <결과>

제품 · 검사기 · 저장소의 문서를 바꾸지 않는다. 결과는 표준출력에, 진행은
표준오류에 쓴다. 끝값 0 은 끝까지 읽었고 관문이 모두 섰다는 뜻이다. 1 은
아래 "멈춘다" 의 자리이거나 관문이 하나라도 서지 않은 것이다.

## 묻는 것 — F-160 의 "아직 모르는 것"

Q-173 은 원본 사본에서 나눔을 뺀 변형으로 쟀다. 표 칸 첫 글자 앞 같은 자리의
둘째 나눔부터는 Word 가 쪽을 더하지 않음을 보였지만, 그 자리의 **첫**(하나뿐인)
나눔이 쪽을 넘기는지는 가르지 못했다 — 그 나눔을 빼면 뒤의 흐름이 함께
바뀐다. 그래서 나눔 말고는 아무것도 없는 작은 문서를 지어 Word 의 쪽 수를
읽는다.

## 시험 문서 — 표준 라이브러리로 짓는다

이 도구가 `zipfile` 로 짓는다. 묶음 항목은 다섯이다 — `[Content_Types].xml` ·
`_rels/.rels` · `word/document.xml` · `word/_rels/document.xml.rels` ·
`word/settings.xml`. 날짜는 고정(`DATE`)이고 압축하지 않는다(`ZIP_STORED` —
zlib 판에 따라 바이트가 달라질 길을 막는다). 문서마다 두 번 지어 바이트가
같은지 본다.

본문은 세 블록이다. 글자는 영문 대문자 하나씩뿐이다.

    body[0]  문단 — 런 A · 런 B
    body[1]  표 (테두리 single · 열 하나)
               행 0 칸 — 문단 (런 X · 런 Y) · 문단 (런 Z)
                         [중첩 표 (칸: 문단 (런 N)) · 빈 문단]   ← 1×1 중첩 꼴만
               행 1 칸 — 문단 (런 W)                     ← 2×1 꼴만
    body[2]  문단 — 런 C

나눔은 `<w:r><w:br w:type="page"/></w:r>` 이다 — 나눔 하나에 런 하나(Q-173
원본의 꼴). 갈래끼리는 이 나눔 런의 자리와 수만 다르다.

    자리        넣는 곳
    본문        body[0] 의 A 와 B 사이
    칸 머리     행 0 칸 첫 문단의 X 앞
    칸 가운데   행 0 칸 첫 문단의 X 와 Y 사이
    칸 둘째     행 0 칸 둘째 문단의 Z 앞
    행 1 머리   행 1 칸 문단의 W 앞 (2×1 꼴만)
    본문 끝     body[0] 의 B 뒤 — 뒤에 글자가 없다
    칸 첫 문단 끝   행 0 칸 첫 문단의 Y 뒤 — 같은 칸에 둘째 문단이 이어진다
    칸 끝       행 0 칸 둘째 문단의 Z 뒤 — 뒤에 글자가 없다
    중첩 칸 머리    중첩 표 칸 문단의 N 앞 (1×1 중첩 꼴만)

나눔 수가 0 인 자리는 빈 글자다 — 자리를 더해도 앞에 지은 문서의 바이트는
그대로다.

1×1 · 2×1 · 1×1 중첩 꼴은 짜임이 다르므로 **꼴마다 나눔 없는 기준**을 둔다.
⑤′ 는 2×1 꼴의 행 0 칸 머리다 — ⑤(행 1)와 ①(1×1 의 행 0)이 갈리면 그것이
행 자리 때문인지 표 꼴 때문인지 가른다.

짓는 쪽과 따로, 원 XML 에서 자리마다 `w:br page` 를 다시 세어(`placed`) 계획과
견준다 — 다르면 묻는 꼴이 아니므로 멈춘다.

## 보탬 — `--extra` (호환 15 한 벌)

앞 측정이 재지 않은 자리 가운데 F-160 의 고칠 범위에 바로 닿는 것을 같은
방법으로 더 잰다 — 칸 문단 끝의 나눔(뒤에 글자가 없다 — P₀ 는 이 나눔을 표
다음 블록 머리의 경계로 센다) · 같은 칸에 다음 문단이 이어지는 칸 첫 문단 끝의
나눔 · 중첩 표 칸 첫 글자 앞의 나눔. 본문 문단 끝 나눔(대조 ⓒ)은 끝 나눔 꼴의
방법 확인이다. 갈래는 `EXTRA_CASES` 이고 호환 15 한 벌만 짓는다 — Word 열기를
줄인다.

`--extra` 는

    · 앞 측정의 문서(`MODES` × `CASES`)를 다시 지어 결과 파일(`RESULT`) 앞
      부분 — 보탬 절(`EXTRA_HEAD`) 앞 — 의 "시험 문서" 줄과 sha256 · 바이트를
      견준다
    · 보탬 문서와 1×1 기준(호환 15 — 앞 측정의 그 문서)만 Word 로 읽는다 —
      대조 ⓒ · ⑥ · ⑦ 의 따른 나눔을 같은 Word 세션의 기준으로 잰다
    · 결과 파일 끝에 덧붙일 절을 쓴다 — 빈 줄로 시작한다

## 호환 모드 두 벌

`word/settings.xml` 에 `w:compat/w:compatSetting`(이름 `compatibilityMode` ·
값 15)이 있는 벌(호환 15)과, 빈 `w:settings` 인 벌(호환 없음). 두 벌은
settings 파트만 다르다. Word 가 호환 없음 벌을 어느 모드로 여는지는 읽지
않는다 — 쪽 수만 읽는다.

## 원본 셋의 호환 모드 — zip 에서 읽기만

Q-173 이 Word 로 잰 원본 셋(`ORIGINALS`)의 `compatibilityMode` 를 원문 zip
에서 읽는다 — 본문 파트를 뿌리 관계(`officeDocument`)로, settings 파트를 본문
파트의 관계로 찾는다. 그 원본은 Word 로 열지 않는다. 시작과 끝의 sha256 을
견준다.

## Word 로 읽기 (Q-173 의 길을 옮겼다)

`open -g -a "Microsoft Word" <문서>` 로 열고, 열릴 때까지 `exists document`
를 묻고, `compute statistics … statistic pages` 로 쪽 수를 **두 번** 읽고,
`close … saving no` 로 **저장하지 않고 닫은 뒤** 닫혔는지 다시 묻는다. Word 의
설정은 건드리지 않고 Word 를 끝내지 않는다.

이것을 **두 바퀴** 한다 — 모든 문서를 한 번씩 연 뒤 다시 처음부터 연다. 한
번 연 문서에서 잇달아 읽은 두 값은 함께 틀릴 수 있다(조판이 끝나기 전의
값이 두 번 나온다). 그래서 따로 연 두 바퀴의 네 읽기가 모두 같을 때만 판정에
쓴다.

문서는 **이 도구의 이름(`q175_…`)으로만** 가리킨다. Word 에 이미 열린 다른
문서는 수도 이름도 묻지 않는다 — 사람이 연 문서를 읽지도 건드리지도 않기
위해서다. 그래서 끝 관문은 "열린 문서 0" 이 아니라 **"이 도구의 문서가
하나도 열려 있지 않다"** 이다. 열기 전에 이 도구의 이름이 하나라도 이미 열려
있으면 아무것도 열지 않고 멈춘다.

## 우리 셈

문서마다 사본의 제품으로 `parse` → `pipeline.run` 을 돌려 P₀ 의 쪽 수(마지막
블록 범위의 끝) · P₁ 의 쪽 수(`verdict.pages`) · P₀ 경계가 든 자리(블록과
머리 · 안)를 읽는다.

## 판정 — 한 곳(`judge`)에서만

같은 꼴 기준의 Word 쪽 수가 1 이면 갈래의 "Word 쪽 수 − 1" 이 Word 가 따른
나눔 수 k 다. 넣은 나눔 수를 n 이라 하면

    k = n                     따른다
    k = 0                     따르지 않는다
    0 < k < n                 n 가운데 k 만 따른다
    그 밖 · 기준이 1쪽이 아님 · 네 읽기가 다름     가를 수 없음

우리 셈은 쪽 수를 Word 와 견준다 — 같음 / 다름.

## 관문 — 하나라도 서지 않으면 끝값 1

    원본 sha256 이 시작과 끝에 같다
    문서마다 두 번 지은 바이트가 같다
    (Word 를 읽을 때) 이 도구의 문서가 끝에 Word 에 열려 있지 않다 · 두 바퀴 ×
      두 번 읽기가 모두 같다 · 꼴마다 기준이 1쪽 · 대조 ⓐ 가 2쪽
    (`--extra`) 앞 측정의 문서가 결과 파일 앞 부분의 줄과 모두 같고 그 줄의
      수가 앞 측정의 문서 수와 같다 · 대조 ⓐ 대신 대조 ⓒ 가 2쪽

## 멈춘다

    · `--src` 의 묶음 해시가 `--tree` 로 시작하지 않는다 · `word2md` 가 사본
      밖에서 왔다
    · 지은 문서의 짜임(본문 블록 차례 · 표 행 수 · 자리마다 `w:br page` 수 ·
      compatSetting 유무)이 계획과 다르다 · 제품이 읽은 본문 블록이 셋이 아니다
    · 열기 전에 이 도구의 문서와 같은 이름이 Word 에 이미 열려 있다
    · Word 가 문서를 열지 못했다(복구를 묻는 창일 수 있다) · 쪽 수를 읽지
      못했다 · 닫은 문서가 남아 있다(저장을 묻는 창일 수 있다) — 창을
      건드리지 않고 그 자리에서 끝낸다
"""

from __future__ import annotations

import hashlib
import io
import os
import plistlib
import posixpath
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile

USAGE = ("사용법: q175_word_cells.py --src <사본의 03_src> --tree <묶음 해시> "
         "--root <저장소 뿌리> --work <모래상자> [--no-word] [--extra]")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q173_word_breaks.py` 의 것과 같다. `__pycache__` 는 import 가 만드는
    것이라 뺀다.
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
    extra = False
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
        if one == "--extra":
            extra = True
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
            os.path.realpath(want["--work"]), use_word, extra)


SRC, TREE, ROOT, WORK, USE_WORD, EXTRA = _take(sys.argv)

import word2md  # noqa: E402

_WHERE = os.path.realpath(list(word2md.__path__)[0])
if not _WHERE.startswith(SRC + os.sep):
    raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)

from word2md import parse  # noqa: E402
from word2md.dla import pipeline  # noqa: E402

if not os.path.realpath(parse.__file__).startswith(SRC + os.sep):
    raise SystemExit("word2md.parse 가 사본이 아닌 곳에서 왔다")
sys.stderr.write("03_src 묶음 해시 %s · 사본 %s\n" % (TREE, SRC))
sys.stderr.write("word2md.__path__ %s · word2md.parse.__file__ %s\n"
                 % (list(word2md.__path__), parse.__file__))

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = "{%s}" % W_NS
REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
XML_HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
WORD_PLIST = "/Applications/Microsoft Word.app/Contents/Info.plist"
OPEN_WAIT = 120
READ_WAIT = 120
CLOSE_WAIT = 60
READS = 2
PASSES = 2

# ── 시험 문서의 짜임 ─────────────────────────────────────────────────────

DATE = (1980, 1, 1, 0, 0, 0)
CELL_W = 4000
NESTED_W = 3000
BREAK = '<w:r><w:br w:type="page"/></w:r>'
SIDES = ("top", "left", "bottom", "right", "insideH", "insideV")
SECT = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" '
        'w:right="1440" w:bottom="1440" w:left="1440" w:header="708" '
        'w:footer="708" w:gutter="0"/></w:sectPr>')
COMPAT = ('<w:compat><w:compatSetting w:name="compatibilityMode" '
          'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/>'
          '</w:compat>')
SLOTS = ("본문", "칸 머리", "칸 가운데", "칸 둘째", "행 1 머리", "본문 끝",
         "칸 첫 문단 끝", "칸 끝", "중첩 칸 머리")
SHAPES = ("1×1", "2×1", "1×1 중첩")
# (열쇠, 표지, compat 을 넣는가)
MODES = (("cm15", "호환 15", True), ("cmno", "호환 없음", False))
# (열쇠, 물음, 꼴, ((자리, 수), …), 묻는 것). 나눔이 없는 것이 그 꼴의 기준
CASES = (
    ("k0", "기준", "1×1", (), "나눔 없음 — 1쪽이어야 한다"),
    ("ka", "대조 ⓐ", "1×1", (("본문", 1),),
     "본문 문단 글자 가운데 w:br page 하나 — 2쪽이어야 한다(방법의 확인)"),
    ("kb", "대조 ⓑ", "1×1", (("본문", 2),),
     "본문 문단 같은 자리 w:br page 둘 — 본문에서는 둘을 따로 넘기는가"),
    ("c1", "①", "1×1", (("칸 머리", 1),),
     "표 칸 첫 글자 앞 w:br page 하나 — 쪽을 넘기는가"),
    ("c2", "②", "1×1", (("칸 가운데", 1),),
     "표 칸 글자 가운데 w:br page 하나 — 쪽을 넘기는가"),
    ("c3", "③", "1×1", (("칸 둘째", 1),),
     "표 칸 둘째 문단 머리 w:br page 하나 — 쪽을 넘기는가"),
    ("c4", "④", "1×1", (("칸 머리", 2),),
     "표 칸 첫 글자 앞 같은 자리 w:br page 둘 — 몇 쪽을 더하는가"),
    ("k2", "기준′", "2×1", (), "2×1 꼴 나눔 없음 — 1쪽이어야 한다"),
    ("c5", "⑤", "2×1", (("행 1 머리", 1),),
     "둘째 행 칸의 첫 글자 앞 w:br page 하나 — 행 자리에 따라 다른가"),
    ("c6", "⑤′", "2×1", (("칸 머리", 1),),
     "2×1 꼴 첫 행 칸의 첫 글자 앞 w:br page 하나 — ⑤ 의 대조(같은 표 꼴)"),
)

# 보탬 — 호환 15 한 벌만 짓는다. 머리말 "보탬"
EXTRA_CASES = (
    ("kc", "대조 ⓒ", "1×1", (("본문 끝", 1),),
     "본문 문단(A · B) 끝 w:br page 하나 · 뒤에 글자 없음 — 2쪽이어야 한다"
     "(끝 나눔 꼴의 방법 확인)"),
    ("x6", "⑥", "1×1", (("칸 끝", 1),),
     "칸 마지막 문단(Z) 끝 w:br page 하나 — 쪽을 넘기는가"),
    ("x7", "⑦", "1×1", (("칸 첫 문단 끝", 1),),
     "칸 첫 문단(X · Y) 끝 w:br page 하나 · 같은 칸에 둘째 문단(Z)이 이어진다 "
     "— 쪽을 넘기는가"),
    ("k3", "기준″", "1×1 중첩", (),
     "칸 안에 1×1 중첩 표 · 나눔 없음 — 1쪽이어야 한다"),
    ("x8", "⑧", "1×1 중첩", (("중첩 칸 머리", 1),),
     "중첩 표 칸 첫 글자 앞 w:br page 하나 — 쪽을 넘기는가"),
)
RESULT = "05_external/results/Q175_word_cells.txt"
EXTRA_HEAD = "## 보탬"
DOC_LINE = re.compile(r"(q175_[a-z0-9_]+\.docx) · sha256 ([0-9a-f]{64}) · "
                      r"바이트 (\d+)$")

DATA = "05_external/data/"
# Q-173 이 Word 로 잰 원본 셋 — 호환 모드를 zip 에서 읽기만 한다
ORIGINALS = (
    ("A", DATA + "au_gov/dtf_model_report_p1.docx"),
    ("B", DATA + "docx-corpus/files/387919cfe04f114abb0972f0018607b2"
     "1d7b1e1f9fc2c59b5810fe4fb57c3867.docx"),
    ("C", DATA + "docx-corpus/files/a93b5d624f59136580c85ebab662297e"
     "7f9b04c4aba3954de6365e9a93716c74.docx"),
)


class Stop(Exception):
    """그 자리에서 끝낸다 — 까닭을 결과에 적는다."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256(path: str) -> str:
    with open(path, "rb") as handle:
        return sha256_bytes(handle.read())


# ── 시험 문서 짓기 ───────────────────────────────────────────────────────


def _run(text: str) -> str:
    return "<w:r><w:t>%s</w:t></w:r>" % text


def _para(inner: str) -> str:
    return "<w:p>%s</w:p>" % inner


def _row(paras, width=CELL_W) -> str:
    return ('<w:tr><w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/></w:tcPr>'
            "%s</w:tc></w:tr>" % (width, "".join(paras)))


def _table(rows, width=CELL_W) -> str:
    borders = "".join('<w:%s w:val="single" w:sz="4" w:space="0" '
                      'w:color="000000"/>' % side for side in SIDES)
    return ('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/>'
            "<w:tblBorders>%s</w:tblBorders></w:tblPr>"
            '<w:tblGrid><w:gridCol w:w="%d"/></w:tblGrid>%s</w:tbl>'
            % (borders, width, "".join(rows)))


def document_xml(shape: str, breaks) -> bytes:
    """본문 세 블록 — 머리말 "시험 문서" 의 짜임."""
    at = dict(breaks)
    unknown = set(at) - set(SLOTS)
    if (unknown or shape not in SHAPES
            or (shape != "2×1" and "행 1 머리" in at)
            or (shape != "1×1 중첩" and "중첩 칸 머리" in at)):
        raise Stop("놓을 수 없는 자리: %s · %s"
                   % (shape, " · ".join(sorted(at))))

    def cut(slot):
        return BREAK * at.get(slot, 0)

    cell = [_para(cut("칸 머리") + _run("X") + cut("칸 가운데") + _run("Y")
                  + cut("칸 첫 문단 끝")),
            _para(cut("칸 둘째") + _run("Z") + cut("칸 끝"))]
    if shape == "1×1 중첩":
        inner = _row([_para(cut("중첩 칸 머리") + _run("N"))], NESTED_W)
        cell += [_table([inner], NESTED_W), "<w:p/>"]
    table_rows = [_row(cell)]
    if shape == "2×1":
        table_rows.append(_row([_para(cut("행 1 머리") + _run("W"))]))
    body = (_para(_run("A") + cut("본문") + _run("B") + cut("본문 끝"))
            + _table(table_rows) + _para(_run("C")) + SECT)
    return (XML_HEAD + '<w:document xmlns:w="%s"><w:body>%s</w:body>'
            "</w:document>" % (W_NS, body)).encode("utf-8")


def settings_xml(compat: bool) -> bytes:
    return (XML_HEAD + '<w:settings xmlns:w="%s">%s</w:settings>'
            % (W_NS, COMPAT if compat else "")).encode("utf-8")


CONTENT_TYPES = (
    XML_HEAD + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
    'content-types"><Default Extension="rels" ContentType="application/'
    'vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" '
    'ContentType="application/xml"/><Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.'
    'wordprocessingml.document.main+xml"/><Override PartName="/word/'
    'settings.xml" ContentType="application/vnd.openxmlformats-'
    'officedocument.wordprocessingml.settings+xml"/></Types>').encode("utf-8")
ROOT_RELS = (
    XML_HEAD + '<Relationships xmlns="http://schemas.openxmlformats.org/'
    'package/2006/relationships"><Relationship Id="rId1" Type="%s'
    'officeDocument" Target="word/document.xml"/></Relationships>'
    % OFFICE).encode("utf-8")
DOC_RELS = (
    XML_HEAD + '<Relationships xmlns="http://schemas.openxmlformats.org/'
    'package/2006/relationships"><Relationship Id="rId1" Type="%ssettings" '
    'Target="settings.xml"/></Relationships>' % OFFICE).encode("utf-8")
PARTS = ("[Content_Types].xml", "_rels/.rels", "word/document.xml",
         "word/_rels/document.xml.rels", "word/settings.xml")


def package(shape: str, breaks, compat: bool) -> bytes:
    """묶음 항목 다섯을 고정 날짜 · 무압축으로 묶는다."""
    data = dict(zip(PARTS, (CONTENT_TYPES, ROOT_RELS,
                            document_xml(shape, breaks), DOC_RELS,
                            settings_xml(compat))))
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as out:
        for name in PARTS:
            info = zipfile.ZipInfo(name, date_time=DATE)
            info.compress_type = zipfile.ZIP_STORED
            info.create_system = 0
            out.writestr(info, data[name])
    return buffer.getvalue()


def _gaps(para, letters: str):
    """글자 사이 틈마다 `w:br page` 수 — 길이는 글자 수 + 1.

    0 번째는 첫 글자 앞, 끝은 마지막 글자 뒤다. 글자가 `letters` 와 다르면
    멈춘다.
    """
    gaps, seen = [0], []
    for node in para.iter():
        if node.tag == W + "t" and (node.text or "").strip():
            seen.append(node.text)
            gaps.append(0)
        elif node.tag == W + "br" and node.get(W + "type") == "page":
            gaps[-1] += 1
    if seen != list(letters):
        raise Stop("문단 글자 %s 가 계획 %s 와 다르다" % ("".join(seen), letters))
    return gaps


def placed(blob: bytes):
    """(꼴, 자리 → `w:br page` 수, compatSetting 유무) — 짓는 쪽과 따로.

    원 XML 을 다시 읽어 센다. 자리 밖(본문 첫 문단의 A 앞 · 마지막 문단 ·
    중첩 표 뒤 빈 문단 · 행 1 칸과 중첩 칸의 글자 뒤)에 나눔이 있거나 블록
    차례 · 칸 짜임이 계획과 다르면 멈춘다.
    """
    with zipfile.ZipFile(io.BytesIO(blob)) as handle:
        if handle.namelist() != list(PARTS):
            raise Stop("묶음 항목이 계획과 다르다")
        root = ET.fromstring(handle.read("word/document.xml"))
        settings = ET.fromstring(handle.read("word/settings.xml"))
        for name in PARTS:
            if name != "word/document.xml" and name != "word/settings.xml":
                ET.fromstring(handle.read(name))
    kids = list(root.find(W + "body"))
    if [kid.tag for kid in kids] != [W + "p", W + "tbl", W + "p",
                                     W + "sectPr"]:
        raise Stop("본문 블록 차례가 계획과 다르다")
    rows = kids[1].findall(W + "tr")
    count = dict.fromkeys(SLOTS, 0)
    lead, count["본문"], count["본문 끝"] = _gaps(kids[0], "AB")
    stray = lead + sum(_gaps(kids[2], "C"))
    cell = rows[0].find(W + "tc")
    inside = [kid.tag for kid in cell]
    paras = cell.findall(W + "p")
    (count["칸 머리"], count["칸 가운데"],
     count["칸 첫 문단 끝"]) = _gaps(paras[0], "XY")
    count["칸 둘째"], count["칸 끝"] = _gaps(paras[1], "Z")
    nested = inside == [W + "tcPr", W + "p", W + "p", W + "tbl", W + "p"]
    if not nested and inside != [W + "tcPr", W + "p", W + "p"]:
        raise Stop("행 0 칸의 짜임이 계획과 다르다")
    if nested:
        stray += sum(_gaps(paras[2], ""))
        inner = cell.find(W + "tbl").findall(W + "tr")
        if len(inner) != 1:
            raise Stop("중첩 표의 행 수가 1 이 아니다")
        count["중첩 칸 머리"], tail = _gaps(
            inner[0].find(W + "tc").find(W + "p"), "N")
        stray += tail
    if len(rows) > 1:
        count["행 1 머리"], tail = _gaps(
            rows[1].find(W + "tc").find(W + "p"), "W")
        stray += tail
    total = sum(1 for node in root.iter(W + "br")
                if node.get(W + "type") == "page")
    if stray or total != sum(count.values()):
        raise Stop("자리 밖에 w:br page 가 있다")
    has = any(node.get(W + "name") == "compatibilityMode"
              for node in settings.iter(W + "compatSetting"))
    shape = "%d×1%s" % (len(rows), " 중첩" if nested else "")
    return shape, count, has


# ── 원본 셋의 호환 모드 ──────────────────────────────────────────────────


def _target(handle, rels: str, owner_dir: str, kind: str):
    """관계 파트 `rels` 에서 종류가 `kind` 로 끝나는 첫 대상의 묶음 이름."""
    if rels not in handle.namelist():
        return None
    for node in ET.fromstring(handle.read(rels)).iter(REL_NS + "Relationship"):
        if node.get("Type", "").endswith("/" + kind):
            target = node.get("Target", "")
            if target.startswith("/"):
                return target.lstrip("/")
            return posixpath.normpath(posixpath.join(owner_dir, target))
    return None


def compat_mode(path: str) -> str:
    """원문의 `compatibilityMode` 값. 없으면 그렇게 적는다."""
    with zipfile.ZipFile(path) as handle:
        main = _target(handle, "_rels/.rels", "", "officeDocument")
        if main is None:
            return "본문 파트를 관계로 찾지 못했다"
        folder = posixpath.dirname(main)
        rels = posixpath.join(folder, "_rels", posixpath.basename(main)
                              + ".rels")
        settings = _target(handle, rels, folder, "settings")
        if settings is None or settings not in handle.namelist():
            return "settings 파트 없음"
        root = ET.fromstring(handle.read(settings))
    for node in root.iter(W + "compatSetting"):
        if node.get(W + "name") == "compatibilityMode":
            return "compatibilityMode %s · 파트 %s" % (node.get(W + "val"),
                                                       settings)
    return "compatibilityMode 없음 · 파트 %s" % settings


# ── 우리 셈 ──────────────────────────────────────────────────────────────


def ours(path: str):
    """(본문 블록 수, P₀ 쪽 수, P₁ 쪽 수, P₀ 경계 자리 글자)."""
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    p0 = max(label.span[1] for label in labels.pages0)
    where = {}
    for bound in labels.bounds0:
        key = "%s %s" % (bound.block, "머리" if bound.inside == 0 else "안")
        where[key] = where.get(key, 0) + 1
    text = " · ".join("%s %d" % (key, where[key]) for key in sorted(where))
    return len(doc.body), p0, labels.verdict.pages, text or "없음"


def build(plan):
    """(호환, 갈래) 마다 문서를 두 번 지어 쓰고 우리 셈을 붙인다.

    Word 는 아직 읽지 않는다.
    """
    rows = []
    for (mode_key, mode_label, compat), case in plan:
        key, mark, shape, breaks, asked = case
        first = package(shape, breaks, compat)
        again = package(shape, breaks, compat)
        got_shape, count, has = placed(first)
        want = dict.fromkeys(SLOTS, 0)
        want.update(dict(breaks))
        if (got_shape, count, has) != (shape, want, compat):
            raise Stop("%s %s 의 짜임이 계획과 다르다" % (mode_key, key))
        name = "q175_%s_%s.docx" % (mode_key, key)
        path = os.path.join(WORK, name)
        with open(path, "wb") as handle:
            handle.write(first)
        if sha256(path) != sha256_bytes(first):
            raise Stop("쓴 문서가 지은 바이트와 다르다: %s" % name)
        blocks, p0, p1, where = ours(path)
        if blocks != 3:
            raise Stop("제품이 읽은 본문 블록 %d 가 3 이 아니다: %s"
                       % (blocks, name))
        rows.append(dict(
            name=name, path=path, mode=mode_label, key=key, mark=mark,
            shape=shape, breaks=breaks, asked=asked,
            n=sum(number for _, number in breaks),
            sha=sha256_bytes(first), size=len(first),
            same=(first == again), p0=p0, p1=p1, where=where, word=[]))
    return rows


def earlier_docs():
    """결과 파일 앞 부분(보탬 절 앞)의 시험 문서 줄 — 이름 → (sha256, 바이트)."""
    path = os.path.join(ROOT, RESULT)
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith(EXTRA_HEAD):
                break
            got = DOC_LINE.match(line.rstrip("\n"))
            if got:
                out[got.group(1)] = (got.group(2), int(got.group(3)))
    return out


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
    """문서를 열어 쪽 수를 두 번 읽고 저장하지 않고 닫는다."""
    name = os.path.basename(path)
    if word_has(name) is not False:
        raise Stop("같은 이름의 문서가 이미 열려 있거나 Word 가 답하지 않는다: "
                   "%s" % name)
    began = time.time()
    if subprocess.run(["open", "-g", "-a", "Microsoft Word", path]).returncode:
        raise Stop("open 이 실패했다: %s" % name)
    while word_has(name) is not True:
        if time.time() - began > OPEN_WAIT:
            raise Stop("열리지 않음 — 복구를 묻는 창일 수 있다: %s" % name)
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


def read_word(rows) -> None:
    """모든 문서를 한 바퀴씩 `PASSES` 바퀴 연다."""
    for number in range(1, PASSES + 1):
        sys.stderr.write("바퀴 %d\n" % number)
        for row in rows:
            row["word"].extend(word_pages(row["path"]))


# ── 판정 — 한 곳 ─────────────────────────────────────────────────────────


def _steady(row) -> bool:
    return len(row["word"]) == READS * PASSES and len(set(row["word"])) == 1


def base_of(row, rows):
    """같은 호환 · 같은 꼴의 나눔 없는 문서."""
    return next(r for r in rows if r["mode"] == row["mode"]
                and r["shape"] == row["shape"] and not r["breaks"])


def judge(row, rows):
    """(따른 나눔 수 또는 None, 결론 글자). 머리말 "판정" 의 규칙."""
    base = base_of(row, rows)
    if not row["word"]:
        return None, "-"
    if not _steady(row) or not _steady(base):
        return None, "가를 수 없음 (읽기가 다르다)"
    if base["word"][0] != 1:
        return None, "가를 수 없음 (기준이 1쪽이 아니다)"
    if row is base:
        return 0, "기준"
    found = row["word"][0] - 1
    if found == row["n"]:
        return found, "따른다"
    if found == 0:
        return found, "따르지 않는다"
    if 0 < found < row["n"]:
        return found, "%d 가운데 %d 만 따른다" % (row["n"], found)
    return None, "가를 수 없음 (Word 가 더한 쪽 %d)" % found


def versus(row) -> str:
    """우리 P₀ · P₁ 쪽 수를 Word 와 견준 글자."""
    if not _steady(row):
        return "-"
    pages = row["word"][0]
    return " · ".join("같음" if mine == pages else "다름"
                      for mine in (row["p0"], row["p1"]))


# ── 결과 ─────────────────────────────────────────────────────────────────


def _breaks_text(row) -> str:
    return " · ".join("%s %d" % pair for pair in row["breaks"]) or "없음"


def _reads_text(row) -> str:
    return " / ".join(",".join(str(n) for n in row["word"][at:at + READS])
                      for at in range(0, len(row["word"]), READS)) or "-"


def _word_version() -> str:
    version = "-"
    if os.path.exists(WORD_PLIST):
        with open(WORD_PLIST, "rb") as handle:
            version = plistlib.load(handle).get("CFBundleShortVersionString",
                                                "-")
    return version


def _table_lines(rows):
    """갈래별 쪽 수 표 — 머리 두 줄과 문서마다 한 줄."""
    out = ["| 갈래 | 호환 | 꼴 | 넣은 나눔 | n | Word 읽기 | 따른 나눔 | "
           "결론 | 우리 P₀ · P₁ | 우리 P₀ 경계 | Word 와 우리 P₀ · P₁ |",
           "|---|---|---|---|---:|---|---|---|---|---|---|"]
    for row in rows:
        found, text = judge(row, rows)
        shown = "-" if found is None else "%d/%d" % (found, row["n"])
        out.append("| %s | %s | %s | %s | %d | %s | %s | %s | %d · %d | %s "
                   "| %s |" % (row["mark"], row["mode"], row["shape"],
                               _breaks_text(row), row["n"], _reads_text(row),
                               shown, text, row["p0"], row["p1"],
                               row["where"], versus(row)))
    return out


def _answer_lines(rows, cases):
    """물음별 결론 — 갈래마다 한 줄, 호환 벌은 | 로 가른다."""
    out = []
    for key, _, shape, _, asked in cases:
        picked = [r for r in rows if r["key"] == key]
        parts = []
        for row in picked:
            found, text = judge(row, rows)
            pages = row["word"][0] if _steady(row) else "-"
            parts.append("%s: Word %s쪽 · 따른 나눔 %s · %s · 우리 P₀ %d "
                         "· P₁ %d (%s)" % (
                             row["mode"], pages,
                             "-" if found is None
                             else "%d/%d" % (found, row["n"]),
                             text, row["p0"], row["p1"], versus(row)))
        out.append("- %s (%s · %s) — %s" % (picked[0]["mark"], shape, asked,
                                             " | ".join(parts)))
    return out


def report(rows, starts, ends, compat, gates, stop):
    out = ["# Q-175 — 표 칸 안의 w:br page · 합성 시험 문서의 Word 쪽 수 "
           "(측정 전용)", ""]
    out.append("03_src 묶음 해시 %s · 도구 05_external/tools/"
               "q175_word_cells.py · Word %s (Info.plist) · Word 읽기 %s"
               % (TREE, _word_version(), "켬" if USE_WORD
                  else "끔 (--no-word)"))
    out.append("Word 읽기 — 모든 문서를 한 바퀴씩 %d 바퀴 열고 열 때마다 %d 번 "
               "읽는다 · 바퀴는 / 로 가른다" % (PASSES, READS))
    out.append("따른 나눔 = Word 쪽 수 − 1 (같은 호환 · 같은 꼴 기준이 Word "
               "1쪽일 때만) · n = 넣은 나눔 수")
    out.append("")
    out.append("## 원본 셋의 호환 모드 (zip 에서 읽기만 · Word 로 열지 않았다)")
    out.append("")
    for label, rel in ORIGINALS:
        out.append("%s %s · sha256 시작 %s · %s"
                   % (label, rel, starts[label], compat[label]))
    out.append("")
    out.append("## 시험 문서의 짜임")
    out.append("")
    out.append("body[0] 문단 (A · B) | body[1] 표 테두리 single · 열 하나 — "
               "행 0 칸: 문단 (X · Y) · 문단 (Z) · 2×1 꼴만 행 1 칸: 문단 (W) "
               "| body[2] 문단 (C)")
    out.append("나눔 런 <w:r><w:br w:type=\"page\"/></w:r> · 자리 — 본문 A|B · "
               "칸 머리 |X · 칸 가운데 X|Y · 칸 둘째 |Z · 행 1 머리 |W")
    out.append("쪽 pgSz 11906 × 16838 · 여백 1440 · 칸 폭 %d · 묶음 항목 %d · "
               "날짜 %04d-%02d-%02d · ZIP_STORED" % ((CELL_W, len(PARTS))
                                                    + DATE[:3]))
    out.append("호환 15 — settings 에 compatSetting compatibilityMode 15 · "
               "호환 없음 — 빈 w:settings (그 밖의 바이트는 같다)")
    out.append("")
    out.append("## 시험 문서 (모래상자에만 둔다 · 이 도구가 다시 짓는다)")
    out.append("")
    for row in rows:
        out.append("%s · sha256 %s · 바이트 %d" % (row["name"], row["sha"],
                                                  row["size"]))
    out.append("")
    out.append("## 갈래별 쪽 수")
    out.append("")
    out.extend(_table_lines(rows))
    out.append("")
    out.append("## 물음별 결론")
    out.append("")
    if USE_WORD and not stop:
        out.extend(_answer_lines(rows, CASES))
    else:
        out.append("- Word 를 읽지 않았다")
    out.append("")
    out.append("## 관문")
    out.append("")
    same = sum(1 for label in starts if ends.get(label) == starts[label])
    out.append("원본 sha256 — 시작과 끝이 같은 문서 %d/%d" % (same, len(starts)))
    out.append("시험 문서 — 두 번 지어 바이트가 같은 문서 %d/%d · 짜임이 계획과 "
               "같고 제품이 읽은 본문 블록이 3 인 문서 %d/%d (다르면 멈춘다)"
               % (sum(1 for r in rows if r["same"]), len(rows), len(rows),
                  len(rows)))
    out.extend(gates)
    if stop:
        out.append("멈춤 — %s" % stop)
    return "\n".join(out) + "\n"


def report_extra(rows, old, earlier, gates, stop):
    """결과 파일 끝에 덧붙일 보탬 절. 빈 줄로 시작한다."""
    same_old = sum(1 for row in old
                   if earlier.get(row["name"]) == (row["sha"], row["size"]))
    out = ["", "## 보탬 — 칸 문단 끝의 나눔 · 중첩 표 칸 (호환 15 한 벌 · "
           "--extra)", ""]
    out.append("03_src 묶음 해시 %s · 도구 05_external/tools/"
               "q175_word_cells.py --extra · Word %s (Info.plist) · Word 읽기 "
               "%s" % (TREE, _word_version(), "켬" if USE_WORD
                       else "끔 (--no-word)"))
    out.append("Word 읽기 — 아래 문서만 한 바퀴씩 %d 바퀴 열고 열 때마다 %d 번 "
               "읽는다 · 기준 (다시 읽음)은 앞 측정의 1×1 기준(호환 15) 문서다 "
               "— 대조 ⓒ · ⑥ · ⑦ 의 따른 나눔은 이 읽기로 잰다"
               % (PASSES, READS))
    out.append("짜임 보탬 — 1×1 중첩 꼴: 행 0 칸이 문단 (X · Y) · 문단 (Z) · "
               "중첩 표 (테두리 single · 열 하나 · 칸 폭 %d — 칸: 문단 (N)) · "
               "빈 문단" % NESTED_W)
    out.append("자리 보탬 — 본문 끝 B| · 칸 첫 문단 끝 Y| (같은 칸에 문단 Z 가 "
               "이어진다) · 칸 끝 Z| · 중첩 칸 머리 |N")
    out.append("")
    out.append("### 시험 문서 (보탬 — 모래상자에만 둔다)")
    out.append("")
    for row in rows:
        out.append("%s · sha256 %s · 바이트 %d%s" % (
            row["name"], row["sha"], row["size"],
            " · 앞 측정과 같은 문서" if row["name"] in earlier else ""))
    out.append("")
    out.append("### 갈래별 쪽 수 (보탬)")
    out.append("")
    out.extend(_table_lines(rows))
    out.append("")
    out.append("### 물음별 결론 (보탬)")
    out.append("")
    if USE_WORD and not stop:
        out.extend(_answer_lines(rows, CASES[:1] + EXTRA_CASES))
    else:
        out.append("- Word 를 읽지 않았다")
    out.append("")
    out.append("### 관문 (보탬)")
    out.append("")
    out.append("앞 측정 문서 — 이 파일 앞 부분(보탬 절 앞)의 시험 문서 줄 %d 개 · "
               "다시 지은 문서 %d 개 가운데 sha256 · 바이트가 그 줄과 같은 것 %d"
               % (len(earlier), len(old), same_old))
    out.append("보탬 문서 — 두 번 지어 바이트가 같은 문서 %d/%d · 짜임이 계획과 "
               "같고 제품이 읽은 본문 블록이 3 인 문서 %d/%d (다르면 멈춘다)"
               % (sum(1 for r in rows if r["same"]), len(rows), len(rows),
                  len(rows)))
    out.extend(gates)
    if stop:
        out.append("멈춤 — %s" % stop)
    return "\n".join(out) + "\n"


def main() -> int:
    if EXTRA:
        return main_extra()
    gates, stop, ok = [], "", True
    starts = {label: sha256(os.path.join(ROOT, rel))
              for label, rel in ORIGINALS}
    compat = {label: compat_mode(os.path.join(ROOT, rel))
              for label, rel in ORIGINALS}
    rows = build([(mode, case) for mode in MODES for case in CASES])
    ok = ok and all(row["same"] for row in rows)
    if USE_WORD:
        names = [row["name"] for row in rows]
        try:
            opened = [name for name in names if word_has(name) is not False]
            if opened:
                raise Stop("열기 전에 이 도구의 이름이 이미 열려 있다: %s"
                           % " ".join(opened))
            read_word(rows)
            left = sum(1 for name in names if word_has(name) is not False)
            gates.append("Word — 이 도구의 문서 %d 개 가운데 시작 때 열려 있던 "
                         "것 0 · 끝에 열려 있는 것 %d (다른 문서는 묻지 않는다)"
                         % (len(names), left))
            steady = sum(1 for row in rows if _steady(row))
            gates.append("결정성 — %d 바퀴 × %d 번, 읽기가 모두 같은 문서 "
                         "%d/%d" % (PASSES, READS, steady, len(rows)))
            bases = [row for row in rows if not row["breaks"]]
            good = sum(1 for row in bases
                       if _steady(row) and row["word"][0] == 1)
            checks = [row for row in rows if row["key"] == "ka"]
            two = sum(1 for row in checks
                      if _steady(row) and row["word"][0] == 2)
            gates.append("기준 1쪽 — 호환 × 꼴 %d/%d · 대조 ⓐ 2쪽 — 호환 %d/%d"
                         % (good, len(bases), two, len(checks)))
            ok = (ok and left == 0 and steady == len(rows)
                  and good == len(bases) and two == len(checks))
        except Stop as error:
            stop = str(error)
    ends = {label: sha256(os.path.join(ROOT, rel))
            for label, rel in ORIGINALS}
    sys.stdout.write(report(rows, starts, ends, compat, gates, stop))
    if stop or ends != starts or not ok:
        return 1
    return 0


def main_extra() -> int:
    """보탬 — 머리말 "보탬" 의 셋."""
    gates, stop = [], ""
    earlier = earlier_docs()
    old = build([(mode, case) for mode in MODES for case in CASES])
    base = next(row for row in old
                if row["mode"] == MODES[0][1] and row["key"] == CASES[0][0])
    added = build([(MODES[0], case) for case in EXTRA_CASES])
    rows = [dict(base, mark=base["mark"] + " (다시 읽음)")] + added
    ok = (len(earlier) == len(old)
          and all(earlier.get(row["name"]) == (row["sha"], row["size"])
                  for row in old)
          and all(row["same"] for row in rows))
    if USE_WORD:
        names = [row["name"] for row in old + added]
        try:
            opened = [name for name in names if word_has(name) is not False]
            if opened:
                raise Stop("열기 전에 이 도구의 이름이 이미 열려 있다: %s"
                           % " ".join(opened))
            read_word(rows)
            left = sum(1 for name in names if word_has(name) is not False)
            gates.append("Word — 이 도구의 문서 %d 개 가운데 시작 때 열려 있던 "
                         "것 0 · 끝에 열려 있는 것 %d · 이번에 연 문서 %d "
                         "(다른 문서는 묻지 않는다)"
                         % (len(names), left, len(rows)))
            steady = sum(1 for row in rows if _steady(row))
            gates.append("결정성 — %d 바퀴 × %d 번, 읽기가 모두 같은 문서 "
                         "%d/%d" % (PASSES, READS, steady, len(rows)))
            bases = [row for row in rows if not row["breaks"]]
            good = sum(1 for row in bases
                       if _steady(row) and row["word"][0] == 1)
            checks = [row for row in rows if row["key"] == "kc"]
            two = sum(1 for row in checks
                      if _steady(row) and row["word"][0] == 2)
            gates.append("기준 1쪽 — 기준 (다시 읽음) · 기준″ %d/%d · 대조 ⓒ "
                         "2쪽 — %d/%d" % (good, len(bases), two, len(checks)))
            ok = (ok and left == 0 and steady == len(rows)
                  and good == len(bases) and two == len(checks))
        except Stop as error:
            stop = str(error)
    sys.stdout.write(report_extra(rows, old, earlier, gates, stop))
    return 1 if stop or not ok else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as error:
        sys.stdout.write("멈춤 — %s\n" % error)
        sys.exit(1)
