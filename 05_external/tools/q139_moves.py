# -*- coding: utf-8 -*-
"""Q-139 — Materialize 의 이동 기록과 "캡션이 아닌 문단의 이동". 측정 전용.

    python3 -I -B 05_external/tools/q139_moves.py --src <사본의 03_src> \\
        --tree <묶음 해시> --report <결과 .txt> --tsv <결과 .tsv> \\
        [--paths <경로 목록 파일>] [<.docx> ...]

제품 · 검사기를 바꾸지 않는다. 문서마다 사본의 제품으로 CLI 의 `convert` 와
같은 길(`parse.parse` → `pipeline.run` → `materialize.apply` → `emit.render`)을
돌리고 `materialize.Result` 의 기록(`moves` · `reshapes`)을 읽는다. 변환이 끝까지
가야 "변환 실패 0" 을 말할 수 있으므로 `emit.render` 까지 부르고 출력은 버린다.

끝값   0  모든 문서가 변환됐다
       1  변환 실패가 있다 — 결과 파일의 "변환 실패" 에 경로와 예외 종류를 적는다
       2  사용법 · 사본 확인 · 자기 확인 · 머리 꼴 확인이 어긋났다 — 결과를 쓰지
          않는다

변환 실패로 세는 것은 제품을 부르는 네 단계의 예외뿐이다. 기록을 읽는 이
도구의 예외는 실패로 세지 않고 그대로 터진다 (결과를 쓰지 않는다).

## 원문 글자를 찍지 않는다

찍는 것은 경로 · 블록 경로 · 색인 · 사유 · 라벨 · 근거 문구(제품이 짓는 글) ·
스타일 이름 · 머리 꼴(아래)뿐이다. 변환 실패는 예외의 **종류**만 적는다 —
메시지에 원문이 섞일 수 있어 추적은 표준오류로만 낸다. 쓰기 전에 머리 꼴마다
허용 글자만 쓰는지 확인하고, 어기면 끝값 2 로 멈춘다.

## 제품은 git archive 사본으로 읽는다

`--src` 는 `git archive <커밋> 03_src` 로 꺼낸 사본의 `03_src` 다. `--src` ·
`--tree` 는 import 보다 먼저 `sys.argv` 에서 꺼낸다(뒤에서 넣으면 다른 자리의
`word2md` 가 앞에 올 수 있다). `--src` 를 git 의 tree 객체 규칙으로 다시 센
해시(blob · tree 의 SHA-1 · 모드 100644/100755 · `__pycache__` 는 뺀다)가
`--tree` 로 시작하지 않거나, import 된 `word2md` 가 `--src` 밖에서 왔으면
멈춘다. 해시가 같으면 작업 트리를 겨눠도 같은 바이트를 읽는다. 결과에는 다시
센 해시를 적고 사본의 자리는 적지 않는다.

경로는 인자와 `--paths` 목록(한 줄에 경로 하나 — 공백이 든 이름이 쪼개지지
않는다)에서 받는다. 상대 경로는 지금 디렉터리에서 연다. 결과의 문서 차례는
**NFC 로 고친 경로의 차례**이고 경로도 NFC 로 적는다 — 목록의 차례와 NFC/NFD
에 결과가 기대지 않는다. NFC 로 같은 경로는 한 번만 잰다.

## 기록 하나의 칸 (`--tsv` 의 `move` 줄)

    블록          `Move.id` — IR₀ 경로
    사유          `Move.reason`
    before after  `Move.before` · `Move.after` — 원문 열 · 최종 열의 색인
    바뀜          before ≠ after 면 `바뀜`, 같으면 `제자리`
    태그 깊이     원문 열(`labels.refined`)의 그 노드
    최상위        건너뛴 **최상위 블록** 수 (카드의 정의) — 원문 열에서 깊이 0 인
                  노드(표 칸 밖 · 표는 뿌리 하나로 센다) 가운데 원문 열과 최종
                  열에서 이 노드와의 앞뒤가 뒤집힌 것의 수. 이 노드 · 그 자손 ·
                  짝 대상(캡션의 `target`) · 그 자손은 뺀다
    최상위종류    곁 칸(카드 밖) — 그 건넌 노드의 라벨 종류 `태그/갈래×수`
    짝건넘        곁 셈(카드 밖) · 캡션 노드만 — 같은 셈을 짝 대상 쪽에서 한다
                  (짝 대상과 앞뒤가 뒤집힌 최상위 블록 · 이 노드와 그 자손은
                  뺀다). 캡션이 제자리이고 짝 대상이 캡션 쪽으로 옮겨 온 자리는
                  최상위 셈이 0 이라 이 칸이 보인다. 뒤 칸이 그 종류
    모든노드      곁 셈(카드 밖) — 최상위 셈을 깊이를 가리지 않고 모든 노드에서
                  한다. 표 칸 안에서 일어난 이동은 최상위 셈에 늘 0 으로 나오므로
                  이 칸이 그 자리를 보인다. 뒤 칸이 그 종류
    원천 근거 대상 대상종류
                  캡션 노드만. `refined.build` 는 캡션 노드의 `why` · `target` ·
                  `detail` 을 그 노드를 놓은 라벨에서 그대로 옮긴다 — 그 셋이 모두
                  같은 라벨을 `labels.captions`(D7a · D7b) · `labels.over`(D-153)
                  에서 찾는다. 원천은 그 라벨의 `source` 다 — declared = D7a 선언
                  · pattern = D7b 글자 패턴 · over = D-153 캡션 꼴. 맞는 라벨이
                  하나가 아니면 `?`
    캡션스타일    문단만 — `직접` · `물려받음` · `아님`. 문단 스타일(`pStyle`. 없거나
                  선언에 없으면 기본 문단 스타일 — Word 가 그 문단에 거는
                  스타일이다)이나 그 `basedOn` 사슬에 `w:name` 이 `caption`
                  (대소문자 무시)인 스타일이 있는가. 문단 스타일 자신이면 직접,
                  사슬 위면 물려받음. `word/styles.xml` 의 선언을 직접 읽는다
                  (이름공간은 가리지 않는다) — **DLA 의 캡션 라벨로 판정하지
                  않는다.** 그것이 재려는 대상이다
    스타일이름    그 문단 스타일의 `w:name`. 기본 문단 스타일로 떨어졌으면 뒤에
                  ` (기본)` 을 붙인다
    사용자꼴      `USER` — `예` · `아니오`
    영문꼴        `ENGLISH` — `예` · `아니오`. 두 꼴은 카드에 글자로 적힌 것이고
                  제품의 꼴 상수를 읽지 않는다 (AGENTS §6.5). 문단 글자 전체에 건다
    머리꼴        문단 글자(앞뒤 공백을 깎은 것)의 앞 16자를 아래처럼 바꾼 것.
                  글자가 비었으면 `(빈)`

문단이 아닌 노드(꺼낸 중첩 표)의 문단 칸과 캡션이 아닌 노드의 캡션 칸은 `-` 다.
구조 변형 기록(`Result.reshapes` — 순서를 바꾸지 않는다)은 `reshape` 줄로 따로
적는다 — 경로 · 종류 · 까닭 · 행(없으면 `-`).

## 머리 꼴

    숫자(Unicode 범주 N*) 연속                           N
    낱말 표 · 그림 · Table · Figure · Fig — 원문에서       그대로
      바로 뒤 글자가 한글 음절이나 라틴 글자가 아닐 때만
      (16자 밖의 글자도 본다 · 대소문자를 가린다)
    그 밖의 한글 음절(U+AC00–U+D7A3) 연속                 가
    그 밖의 라틴 글자(이름에 LATIN 이 든 L*) 연속          a
    그 밖의 글자(L* · 사용자 정의 영역 Co · 미할당 Cn) 연속  x
    공백(`str.isspace` · Z*) 연속                         공백 하나
    문장부호 · 기호(P* · S*)                              그대로
    결합 부호(M*)                                         앞 글자에 붙는다(머리면 x)
    제어 · 서식 문자(Cc · Cf · Cs)                         버린다 — 보이지 않는다

허용 글자는 `N 가 a x` · 다섯 낱말 · 공백 · P* · S* 다 (`allowed`).

## 자기 확인

머리 꼴 · 허용 글자 · 캡션 스타일 사슬 · 두 꼴 · 건너뜀 셈을 글자로 적은
기댓값(`SHAPES` · `ALLOWED` · `STYLE_CASES` · `PATTERN_CASES` · `SKIP_CASES`)과
견준다. 하나라도 다르면 끝값 2 로 멈춘다.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import io
import os
import platform
import re
import sys
import traceback
import unicodedata
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True

USAGE = ("사용법: q139_moves.py --src <사본의 03_src> --tree <묶음 해시> "
         "--report <결과 .txt> --tsv <결과 .tsv> [--paths <경로 목록 파일>] "
         "[<.docx> ...]")


def _stop(message: str) -> None:
    sys.stderr.write(message + "\n")
    raise SystemExit(2)


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    파일은 `blob <길이>\\0<바이트>` 의 SHA-1 이고, 디렉터리는 항목
    `<모드> <이름>\\0<해시 20바이트>` 를 이름 차례(디렉터리 이름은 끝에 `/` 를
    붙여 견준다)로 이은 것의 SHA-1 이다. 실행 비트가 있으면 모드 100755 다.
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
    """`--src` · `--tree` 를 꺼내 사본인지 확인하고 `sys.path[0]` 에 넣는다."""
    found = {"--src": None, "--tree": None}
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
    if not src or not tree or not os.path.isdir(os.path.join(src, "word2md")):
        _stop(USAGE)
    src = os.path.realpath(src)
    got = tree_hash(src)
    if len(tree) < 7 or not got.startswith(tree.lower()):
        _stop("--src 의 묶음 해시 %s 가 --tree %s 와 다르다" % (got, tree))
    sys.path.insert(0, src)
    return src, got, rest


SRC, TREE, ARGV = _take(sys.argv)

import word2md  # noqa: E402

_WHERE = os.path.realpath(list(word2md.__path__)[0])
if not _WHERE.startswith(SRC + os.sep):
    _stop("word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)

from word2md import emit, materialize, parse  # noqa: E402
from word2md.dla import pipeline, walk  # noqa: E402

# 카드에 글자로 적힌 두 꼴 (제품의 꼴 상수를 읽지 않는다)
USER = re.compile(r"^\s*(표|그림)\s*\d+(?:[-.]\d+)*\s*[.·:]")
ENGLISH = re.compile(r"^\s*(Table|Figure|Fig\.?)\s*\d+(?:[-.]\d+)*\s*[.:]",
                     re.IGNORECASE)

KEEP = 16
# 머리 꼴에 그대로 두는 낱말. `Figure` 가 `Fig` 보다 먼저 맞아야 한다
WORDS = ("Figure", "Table", "Fig", "그림", "표")
# 연속을 하나로 줄이는 갈래
_RUNS = ("N", "가", "a", "x", " ")

# 라벨 원천의 이름 — `CaptionLabel.source` 의 값과 그 뜻
SOURCES = (("declared", "D7a 선언"), ("pattern", "D7b 글자 패턴"),
           ("over", "D-153 캡션 꼴"), ("?", "정해지지 않음"))


def _kind(char: str) -> str:
    """글자 한 자의 갈래 — 연속 갈래 · 그대로 둘 글자 · `+`(붙음) · ``(버림)."""
    category = unicodedata.category(char)
    if char.isspace() or category.startswith("Z"):
        return " "
    if category.startswith("N"):
        return "N"
    if "\uac00" <= char <= "\ud7a3":
        return "가"
    if category.startswith("L"):
        return "a" if "LATIN" in unicodedata.name(char, "") else "x"
    if category in ("Co", "Cn"):
        return "x"
    if category.startswith("M"):
        return "+"
    if category.startswith(("P", "S")):
        return char
    return ""


def _letter_after(text: str, end: int) -> bool:
    """`text[end]` 가 한글 음절이나 라틴 글자인가. 글 끝이면 아니다."""
    return end < len(text) and _kind(text[end]) in ("가", "a")


def shape(text: str) -> str:
    """문단 글자의 머리 꼴 (머리말의 표). 낱말의 뒤 글자는 원문 전체에서 본다."""
    window = text[:KEEP]
    out = []
    last = ""
    index = 0
    while index < len(window):
        word = next((one for one in WORDS if window.startswith(one, index)
                     and not _letter_after(text, index + len(one))), "")
        if word:
            out.append(word)
            last = word
            index += len(word)
            continue
        kind = _kind(window[index])
        index += 1
        if kind == "+":
            if last:
                continue
            kind = "x"
        if not kind or (kind in _RUNS and kind == last):
            continue
        out.append(kind)
        last = kind
    return "".join(out)


def allowed(text: str) -> bool:
    """머리 꼴이 허용 글자(`N 가 a x` · 다섯 낱말 · 공백 · P* · S*)만 쓰는가."""
    index = 0
    while index < len(text):
        word = next((one for one in WORDS if text.startswith(one, index)), "")
        if word:
            index += len(word)
            continue
        char = text[index]
        if char not in _RUNS \
                and not unicodedata.category(char).startswith(("P", "S")):
            return False
        index += 1
    return True


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _attr(node, name: str) -> str:
    """이름공간을 가리지 않는 속성 하나 — transitional · strict 를 함께 받는다."""
    for key, value in node.attrib.items():
        if _local(key) == name:
            return value
    return ""


def declarations(data):
    """`styles.xml` → (`{styleId: (w:name, w:basedOn)}`, 기본 문단 스타일 ID).

    같은 `styleId` 가 둘이면 뒤 선언이 남는다. 기본 문단 스타일은 `w:type` 이
    paragraph(없으면 paragraph)이고 `w:default` 가 켜진 **첫** 스타일이다.
    """
    found, default = {}, ""
    if not data:
        return found, default
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return found, default
    for node in root:
        ident = _attr(node, "styleId")
        if _local(node.tag) != "style" or not ident:
            continue
        name = based = ""
        for child in node:
            if _local(child.tag) == "name":
                name = _attr(child, "val")
            elif _local(child.tag) == "basedOn":
                based = _attr(child, "val")
        found[ident] = (name, based)
        if (not default
                and (_attr(node, "type") or "paragraph") == "paragraph"
                and _attr(node, "default").lower() in ("1", "true", "on")):
            default = ident
    return found, default


def caption_style(ident: str, found, default: str):
    """(`직접` · `물려받음` · `아님`, 문단 스타일 이름). 사슬이 돌면 멈춘다."""
    start, note = ident, ""
    if start not in found:
        start, note = default, " (기본)"
    if start not in found:
        return "아님", "-"
    current, seen, depth = start, set(), 0
    verdict = "아님"
    while current in found and current not in seen:
        name, based = found[current]
        if name.casefold() == "caption":
            verdict = "직접" if depth == 0 else "물려받음"
            break
        seen.add(current)
        current, depth = based, depth + 1
    return verdict, (found[start][0] or "-") + note


def _under(path: str, base: str) -> bool:
    """`path` 가 `base` 자신이거나 그 자손인가 (경로 접두어)."""
    return bool(base) and (path == base or path.startswith(base + "."))


def flipped(path: str, target: str, first, last, pool):
    """`pool` 가운데 원문 열과 최종 열에서 `path` 와의 앞뒤가 뒤집힌 경로.

    `path` · 그 자손 · 짝 `target` · 그 자손은 뺀다. 차례는 `pool` 의 차례다.
    """
    return [other for other in pool
            if not _under(other, path) and not _under(other, target)
            and (first[other] < first[path]) != (last[other] < last[path])]


# ── 자기 확인 — 기댓값은 글자로 적는다 ──────────────────────────────────

SHAPES = (
    ("<표 3> 연구 일정", "<표 N> 가 가"),            # 카드의 예
    ("표 1에서 보듯이", "표 N가 가"),                # 카드의 예
    ("Figure 2. Results", "Figure N. a"),           # 카드의 예
    ("표준 규격 1", "가 가 N"),                      # `표준` 은 낱말이 아니다
    ("그림1-2: 개요", "그림N-N: 가"),
    ("그림", "그림"),                                # 글 끝의 낱말
    ("Fig. 3 Схема 图", "Fig. N x x"),               # 키릴 · 한자
    ("Figures 4", "a N"),                            # 뒤가 라틴 글자
    ("TABLE 1.", "a N."),                            # 대소문자를 가린다
    ("표\u00a03\t.  가", "표 N . 가"),                # 공백 연속
    ("123456789012345표준", "N가"),                  # 16자 밖의 뒤 글자를 본다
    ("e\u0301clair 1", "a N"),                       # 결합 부호는 앞에 붙는다
    ("표\u200b1", "표N"),                            # 서식 문자는 버린다
    ("① 개요", "N 가"),                              # 숫자 범주 No
    ("\uf0b7 항목", "x 가"),                         # 사용자 정의 영역
    ("※ 주의", "※ 가"),                              # 기호는 그대로
    ("", ""),
)

ALLOWED = (
    ("<표 N> 가 가", True),
    ("Figure N. a", True),
    ("aTable N", True),
    ("x ※ ·", True),
    ("", True),
    ("표준", False),
    ("Tab", False),
    ("b", False),
    ("1", False),
    ("\u200b", False),
)

_TRANSITIONAL = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_STRICT = "http://purl.oclc.org/ooxml/wordprocessingml/main"
_STYLES = (
    '<w:styles xmlns:w="%s">'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
    '<w:name w:val="Normal"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Cap"><w:name w:val="Caption"/>'
    '<w:basedOn w:val="Normal"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Low"><w:name w:val="CAPTION"/>'
    '</w:style>'
    '<w:style w:type="paragraph" w:styleId="Mine"><w:name w:val="그림 설명"/>'
    '<w:basedOn w:val="Cap"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Deep"><w:name w:val="deep"/>'
    '<w:basedOn w:val="Mine"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Loop1"><w:name w:val="loop1"/>'
    '<w:basedOn w:val="Loop2"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Loop2"><w:name w:val="loop2"/>'
    '<w:basedOn w:val="Loop1"/></w:style>'
    '</w:styles>')
_DEFAULT_CAPTION = (
    '<w:styles xmlns:w="%s">'
    '<w:style w:type="paragraph" w:default="1" w:styleId="X">'
    '<w:name w:val="caption"/></w:style></w:styles>' % _TRANSITIONAL)

STYLE_CASES = (
    (_STYLES % _TRANSITIONAL, "Cap", ("직접", "Caption")),
    (_STYLES % _TRANSITIONAL, "Low", ("직접", "CAPTION")),
    (_STYLES % _TRANSITIONAL, "Mine", ("물려받음", "그림 설명")),
    (_STYLES % _TRANSITIONAL, "Deep", ("물려받음", "deep")),
    (_STYLES % _TRANSITIONAL, "Loop1", ("아님", "loop1")),
    (_STYLES % _TRANSITIONAL, "", ("아님", "Normal (기본)")),
    (_STYLES % _TRANSITIONAL, "Gone", ("아님", "Normal (기본)")),
    (_STYLES % _STRICT, "Mine", ("물려받음", "그림 설명")),
    (_DEFAULT_CAPTION, "", ("직접", "caption (기본)")),
    ("", "Cap", ("아님", "-")),
)

PATTERN_CASES = (            # (글자, 사용자 꼴, 영문 꼴)
    ("표 1. 개요", True, False),
    ("그림 2-1: 구성", True, False),
    (" 표3·", True, False),
    ("표 1 개요", False, False),
    ("<표 1> 개요", False, False),
    ("표 1에서", False, False),
    ("Table 1.", False, True),
    ("FIG. 2: x", False, True),
    ("figure 3.1.", False, True),
    ("Fig 4:", False, True),
    ("Table 1 shows", False, False),
)

# (원문 열, 최종 열, 이 노드, 뺄 짝, 셈 자리 — "top" 은 깊이 0 만, 뒤집힌 경로)
SKIP_CASES = (
    # 표 · 빈 문단 · 캡션 → 캡션 · 표 · 빈 문단 — 빈 문단 하나를 건넜다
    (("body[0]", "body[1]", "body[2]"), ("body[2]", "body[0]", "body[1]"),
     "body[2]", "body[0]", "all", ("body[1]",)),
    # 짝 대상의 자손(표 칸)은 세지 않는다
    (("body[0]", "body[0].r0c0[0]", "body[1]", "body[2]"),
     ("body[2]", "body[0]", "body[0].r0c0[0]", "body[1]"),
     "body[2]", "body[0]", "all", ("body[1]",)),
    # 격자 칸의 캡션 — 다른 칸의 그림을 건넜다. 최상위 셈에는 없다
    (("body[0]", "body[0].r0c0[0]", "body[0].r0c1[0]", "body[0].r1c0[0]",
      "body[0].r1c1[0]"),
     ("body[0]", "body[0].r0c0[0]", "body[0].r1c0[0]", "body[0].r0c1[0]",
      "body[0].r1c1[0]"),
     "body[0].r1c0[0]", "body[0].r0c0[0]", "all", ("body[0].r0c1[0]",)),
    (("body[0]", "body[0].r0c0[0]", "body[0].r0c1[0]", "body[0].r1c0[0]",
      "body[0].r1c1[0]"),
     ("body[0]", "body[0].r0c0[0]", "body[0].r1c0[0]", "body[0].r0c1[0]",
      "body[0].r1c1[0]"),
     "body[0].r1c0[0]", "body[0].r0c0[0]", "top", ()),
    # 꺼낸 중첩 표 — 바깥 표의 뒤 칸을 건넜다
    (("body[0]", "body[0].r0c0[0]", "body[0].r0c0[1]",
      "body[0].r0c0[1].r0c0[0]", "body[0].r0c1[0]", "body[1]"),
     ("body[0]", "body[0].r0c0[0]", "body[0].r0c1[0]", "body[0].r0c0[1]",
      "body[0].r0c0[1].r0c0[0]", "body[1]"),
     "body[0].r0c0[1]", "", "all", ("body[0].r0c1[0]",)),
    # 캡션 · 빈 문단 · 표 → 캡션 · 표 · 빈 문단 — 캡션은 제자리이고 짝 대상이
    # 빈 문단을 건넜다. 짝 대상 쪽 셈은 이 노드 자리에 짝 대상을 둔다
    (("body[0]", "body[1]", "body[2]"), ("body[0]", "body[2]", "body[1]"),
     "body[0]", "body[2]", "top", ()),
    (("body[0]", "body[1]", "body[2]"), ("body[0]", "body[2]", "body[1]"),
     "body[2]", "body[0]", "top", ("body[1]",)),
)


def _depth0(path: str) -> bool:
    return ".r" not in path


def selfcheck():
    """글자로 적은 기댓값과 견준다. 어긋난 것의 설명 목록."""
    broken = []
    for text, want in SHAPES:
        got = shape(text)
        if got != want:
            broken.append("머리 꼴 %r → %r (기댓값 %r)" % (text, got, want))
    for text, want in ALLOWED:
        if allowed(text) != want:
            broken.append("허용 글자 %r → %s" % (text, not want))
    for data, ident, want in STYLE_CASES:
        found, default = declarations(data.encode("utf-8") if data else b"")
        got = caption_style(ident, found, default)
        if got != want:
            broken.append("캡션 스타일 %r → %r (기댓값 %r)" % (ident, got, want))
    for text, user, english in PATTERN_CASES:
        if bool(USER.match(text)) != user \
                or bool(ENGLISH.match(text)) != english:
            broken.append("꼴 %r" % text)
    for first, last, path, target, where, want in SKIP_CASES:
        pool = [one for one in first if where == "all" or _depth0(one)]
        got = flipped(path, target,
                      {one: index for index, one in enumerate(first)},
                      {one: index for index, one in enumerate(last)}, pool)
        if tuple(got) != want:
            broken.append("건너뜀 %s %s → %r (기댓값 %r)"
                          % (path, where, got, want))
    return broken


# ── 측정 ──────────────────────────────────────────────────────────────

Record = collections.namedtuple(
    "Record", "doc block reason before after moved tag depth top top_kinds "
              "every every_kinds mate mate_kinds source evidence target kind "
              "style style_name user english head paragraph")
Shaped = collections.namedtuple("Shaped", "doc path kind why rows")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _yes(found) -> str:
    return "예" if found else "아니오"


def convert(path: str):
    """CLI 의 `convert` 와 같은 길 — (IR₀, 라벨, Materialize 결과)."""
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc), pages=labels.pages1)
    emit.render(doc, labels, result, prefix="media",
                read=lambda target: parse.part(path, target))
    return doc, labels, result


def _kinds(paths, node_of):
    """건넌 노드의 라벨 종류 — `(태그/갈래, 수)` 의 정렬된 짝."""
    counts = collections.Counter(
        node_of[path].tag + ("/" + node_of[path].detail
                             if node_of[path].detail else "")
        for path in paths)
    return tuple(sorted(counts.items()))


def _fmt(kinds) -> str:
    """`태그/갈래×수 · …`. 없으면 `-`."""
    return " · ".join("%s×%d" % item for item in kinds) or "-"


def records_of(path: str, doc_name: str, doc, labels, result):
    """한 문서의 (이동 기록, 구조 변형 기록)."""
    found, default = declarations(parse.part(path, "word/styles.xml"))
    paras = {site.path: site.para
             for site in walk.paragraphs(doc) + walk.parts(doc)}
    before = labels.refined
    node_of = {node.path: node for node in before}
    first = {node.path: index for index, node in enumerate(before)}
    last = {node.path: index for index, node in enumerate(result.nodes)}
    if sorted(first) != sorted(last):
        raise ValueError("원문 열과 최종 열의 경로가 다르다: %s" % doc_name)
    top = [node.path for node in before if node.depth == 0]
    every = [node.path for node in before]
    label_at = collections.defaultdict(list)
    for item in tuple(labels.captions) + tuple(labels.over):
        label_at[item.path].append(item)

    records = []
    for move in result.moves:
        node = before[move.before]
        if node.path != move.id:
            raise ValueError("기록의 before 가 원문 열의 자리와 다르다: %s %s"
                             % (doc_name, move.id))
        source = evidence = target = kind = "-"
        mate, mate_kinds = None, ()
        if node.tag == "caption":
            hits = [item.source for item in label_at[node.path]
                    if item.evidence == node.why
                    and item.target == node.target
                    and item.kind == node.detail]
            source = hits[0] if len(hits) == 1 else "?"
            evidence, target, kind = node.why, node.target, node.detail
            if node.target in first:
                crossed = flipped(node.target, node.path, first, last, top)
                mate, mate_kinds = len(crossed), _kinds(crossed, node_of)
        para = paras.get(node.path)
        style = style_name = user = english = head = "-"
        if para is not None:
            style, style_name = caption_style(para.style.ident, found,
                                              default)
            user = _yes(USER.match(para.text))
            english = _yes(ENGLISH.match(para.text))
            head = shape(para.text.strip())
        over_top = flipped(node.path, node.target, first, last, top)
        over_all = flipped(node.path, node.target, first, last, every)
        records.append(Record(
            doc=doc_name, block=move.id, reason=move.reason,
            before=move.before, after=move.after,
            moved="바뀜" if move.before != move.after else "제자리",
            tag=node.tag, depth=node.depth,
            top=len(over_top), top_kinds=_kinds(over_top, node_of),
            every=len(over_all), every_kinds=_kinds(over_all, node_of),
            mate=mate, mate_kinds=mate_kinds,
            source=source, evidence=evidence, target=target, kind=kind,
            style=style, style_name=style_name, user=user, english=english,
            head=head, paragraph=para is not None))
    shaped = [Shaped(doc=doc_name, path=item.path, kind=item.kind,
                     why=item.why,
                     rows=",".join(str(row) for row in item.rows) or "-")
              for item in result.reshapes]
    return records, shaped


# ── 쓰기 ──────────────────────────────────────────────────────────────

MOVE_COLUMNS = ("문서", "블록", "사유", "before", "after", "바뀜", "태그", "깊이",
                "최상위", "최상위종류", "모든노드", "모든노드종류", "짝건넘",
                "짝건넘종류", "원천", "근거", "대상", "대상종류", "캡션스타일",
                "스타일이름", "사용자꼴", "영문꼴", "머리꼴")
SHAPED_COLUMNS = ("문서", "경로", "종류", "까닭", "행")


def _show_head(record) -> str:
    if not record.paragraph:
        return "-"
    return record.head or "(빈)"


def _cell(value) -> str:
    text = str(value)
    for char in "\t\r\n":
        text = text.replace(char, " ")
    return text or "-"


def tsv_lines(records, shaped, total: int, failed: int):
    out = ["# Q-139 — Materialize 이동 기록 · 제품 03_src 묶음 %s · 문서 %d · "
           "변환 실패 %d · 칸의 뜻은 05_external/tools/q139_moves.py 머리말"
           % (TREE, total, failed),
           "#move\t" + "\t".join(MOVE_COLUMNS),
           "#reshape\t" + "\t".join(SHAPED_COLUMNS)]
    for one in records:
        out.append("\t".join(["move"] + [_cell(value) for value in (
            one.doc, one.block, one.reason, one.before, one.after, one.moved,
            one.tag, one.depth, one.top, _fmt(one.top_kinds), one.every,
            _fmt(one.every_kinds), "-" if one.mate is None else one.mate,
            _fmt(one.mate_kinds), one.source,
            one.evidence, one.target, one.kind, one.style, one.style_name,
            one.user, one.english, _show_head(one))]))
    for one in shaped:
        out.append("\t".join(["reshape"] + [_cell(value) for value in (
            one.doc, one.path, one.kind, one.why, one.rows)]))
    return out


def _count(items) -> str:
    """`기록 · 문서` — 0 이어도 칸을 비우지 않는다."""
    items = list(items)
    return "%d · %d문서" % (len(items), len({one.doc for one in items}))


def _md(value) -> str:
    return _cell(value).replace("|", "\\|")


def _table(head, rows):
    out = ["| " + " | ".join(head) + " |",
           "|" + "|".join("---" for _ in head) + "|"]
    out.extend("| " + " | ".join(_md(value) for value in row) + " |"
               for row in rows)
    return out


def _category(one) -> str:
    """caption_of 기록의 판별 갈래 — 겹치지 않는다. 앞 갈래가 먼저 가져간다."""
    if one.style == "직접":
        return "직접"
    if one.style == "물려받음":
        return "물려받음"
    if one.user == "예":
        return "사용자"
    if one.english == "예":
        return "영문"
    return "아님"


CATEGORIES = (("직접", "캡션 스타일 직접"), ("물려받음", "캡션 스타일 물려받음"),
              ("사용자", "사용자 꼴"), ("영문", "영문 꼴만"),
              ("아님", "어느 것도 아님"))


def _head_cell(one) -> str:
    return "`%s`" % _show_head(one)


def _with(count, kinds) -> str:
    """`수 (종류)` — 0 이면 `0`, 셈이 없으면 `-`."""
    if count is None:
        return "-"
    return "%d (%s)" % (count, _fmt(kinds)) if count else "0"


def _total(items, field: str) -> str:
    """기록들의 건넌 종류를 더한 것."""
    counts = collections.Counter()
    for one in items:
        for key, value in getattr(one, field):
            counts[key] += value
    return _fmt(tuple(sorted(counts.items())))


def _top(doc: str) -> str:
    """경로의 첫 디렉터리 — 없으면 `.` · 절대 경로면 `/`."""
    if "/" not in doc:
        return "."
    return doc.split("/", 1)[0] or "/"


def report_lines(records, shaped, docs, failed):
    total = len(docs)
    tops = collections.Counter(_top(doc) for doc in docs)
    out = ["Q-139 — Materialize 이동 기록과 캡션이 아닌 문단의 이동 (측정 전용)",
           "제품 03_src 묶음 %s · python %s" % (TREE, platform.python_version()),
           "문서 %d (%s) · 변환 실패 %d · 이동 기록 %d · 구조 변형 기록 %d"
           % (total, " · ".join("%s %d" % item for item in sorted(tops.items())),
              len(failed), len(records), len(shaped)),
           "칸의 뜻 · 머리 꼴 규칙 · 두 꼴 · 건너뜀 셈의 정의는 "
           "05_external/tools/q139_moves.py 머리말. 기록 전부는 같은 묶음의 TSV",
           "칸의 수는 `기록 · 문서` 다. 표 칸의 `|` 는 `\\|` 로 적었다", ""]

    out += ["## 1. 사유 × 자리 — 기록 · 문서", ""]
    rows = []
    for reason in materialize.REASONS:
        mine = [one for one in records if one.reason == reason]
        rows.append((reason, _count(one for one in mine
                                    if one.moved == "바뀜"),
                     _count(one for one in mine if one.moved == "제자리"),
                     _count(mine)))
    rows.append(("합", _count(one for one in records if one.moved == "바뀜"),
                 _count(one for one in records if one.moved == "제자리"),
                 _count(records)))
    out += _table(("사유", "바뀜", "제자리", "합"), rows) + [""]

    captions = [one for one in records if one.reason == "caption_of"]
    out += ["## 2. caption_of — 라벨 원천 × 판별", "",
            "판별 갈래는 겹치지 않는다 — 왼쪽 갈래가 먼저 가져간다(캡션 스타일 → "
            "사용자 꼴 → 영문 꼴). `영문 꼴만` 은 캡션 스타일도 사용자 꼴도 "
            "아니고 영문 꼴에 드는 것이다", ""]
    rows = []
    for source, meaning in SOURCES:
        mine = [one for one in captions if one.source == source]
        rows.append(("%s (%s)" % (source, meaning), _count(mine))
                    + tuple(_count(one for one in mine
                                   if _category(one) == key)
                            for key, _ in CATEGORIES))
    rows.append(("합", _count(captions))
                + tuple(_count(one for one in captions
                               if _category(one) == key)
                        for key, _ in CATEGORIES))
    out += _table(("원천", "기록") + tuple(name for _, name in CATEGORIES),
                  rows)
    out += ["",
            "겹침을 가리지 않은 수 — 사용자 꼴 %s · 영문 꼴 %s · 캡션 스타일 %s · "
            "캡션 스타일이면서 두 꼴 가운데 하나에 드는 것 %s"
            % (_count(one for one in captions if one.user == "예"),
               _count(one for one in captions if one.english == "예"),
               _count(one for one in captions if one.style != "아님"),
               _count(one for one in captions if one.style != "아님"
                      and "예" in (one.user, one.english))), ""]

    none = [one for one in captions if _category(one) == "아님"]
    out += ["## 3. 어느 것도 아님 — 기록 전부 (%s)" % _count(none), ""]
    out += _table(("문서", "블록", "자리", "원천", "근거", "머리 꼴",
                   "스타일 이름", "최상위", "짝 대상 건넘", "모든 노드"),
                  [(one.doc, one.block, one.moved, one.source, one.evidence,
                    _head_cell(one), one.style_name,
                    _with(one.top, one.top_kinds),
                    _with(one.mate, one.mate_kinds),
                    _with(one.every, one.every_kinds))
                   for one in none]) + [""]
    groups = collections.defaultdict(list)
    for one in none:
        groups[_show_head(one)].append(one)
    out += ["### 머리 꼴별", ""]
    out += _table(("머리 꼴", "기록", "문서"),
                  [("`%s`" % key, len(groups[key]),
                    len({one.doc for one in groups[key]}))
                   for key in sorted(groups,
                                     key=lambda key: (-len(groups[key]), key))])
    out += [""]

    columns = ("문서", "블록", "사유", "before→after", "최상위", "짝 대상 건넘",
               "모든 노드", "태그", "원천", "머리 꼴")

    def listed(items):
        return _table(columns, [(one.doc, one.block, one.reason,
                                 "%d→%d" % (one.before, one.after),
                                 _with(one.top, one.top_kinds),
                                 _with(one.mate, one.mate_kinds),
                                 _with(one.every, one.every_kinds), one.tag,
                                 one.source, _head_cell(one))
                                for one in items])

    jumped = [one for one in records if one.top > 0]
    out += ["## 4. 건너뛴 최상위 블록 수 > 0 — 기록 전부 · 사유를 가리지 않는다 "
            "(%s)" % _count(jumped), "",
            "칸은 `수 (건넌 노드의 라벨 종류 태그/갈래×수)` 다. 건넌 최상위 "
            "블록의 종류를 더하면 — %s" % _total(jumped, "top_kinds"), ""]
    out += listed(jumped) + [""]
    mates = [one for one in records if one.top == 0 and one.mate]
    out += ["### 곁 셈(카드 밖) ㉠ — 이 노드는 최상위 0 · 짝 대상이 최상위 "
            "블록을 건넜다 (%s)" % _count(mates), "",
            "짝 대상 쪽 셈은 이 노드와 짝을 맞바꿔 같은 셈을 한 것이다 — 캡션이 "
            "제자리이고 짝 대상이 캡션 쪽으로 옮겨 온 자리다. 종류를 더하면 — %s"
            % _total(mates, "mate_kinds"), ""] + listed(mates) + [""]
    inner = [one for one in records
             if one.top == 0 and not one.mate and one.every > 0]
    out += ["### 곁 셈(카드 밖) ㉡ — 최상위 0 · 짝 대상 0 · 모든 노드 > 0 (%s)"
            % _count(inner), "",
            "표 칸 안에서 일어난 이동이다. 종류를 더하면 — %s"
            % _total(inner, "every_kinds"), ""] + listed(inner) + [""]

    moved = [one for one in records if one.reason != "caption_of"
             and one.moved == "바뀜" and one.paragraph]
    tables = [one for one in records if one.reason != "caption_of"
              and one.moved == "바뀜" and not one.paragraph]
    out += ["## 5. caption_of 가 아닌 사유에서 자리가 바뀐 문단 (%s)"
            % _count(moved), "",
            "문단이 아닌 노드(꺼낸 중첩 표 등)는 넣지 않았다 — 그 수 %s"
            % _count(tables), ""] + listed(moved) + [""]

    out += ["## 6. 구조 변형 기록(순서를 바꾸지 않는다) — 종류 × 까닭", ""]
    rows = []
    for kind, whys in materialize.RESHAPES.items():
        for why in whys:
            rows.append((kind, why, _count(one for one in shaped
                                           if one.kind == kind
                                           and one.why == why)))
    out += _table(("종류", "까닭", "기록 · 문서"), rows) + [""]

    out += ["## 변환 실패 (%d)" % len(failed), ""]
    out += ["- %s · %s" % item for item in failed] or ["없음"]
    return out


def _write(path: str, lines) -> None:
    with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(prog="q139_moves.py", usage=USAGE)
    parser.add_argument("--report", required=True)
    parser.add_argument("--tsv", required=True)
    parser.add_argument("--paths")
    parser.add_argument("docs", nargs="*")
    args = parser.parse_args(ARGV[1:])
    broken = selfcheck()
    if broken:
        _stop("자기 확인이 어긋났다 (%d):\n  %s"
              % (len(broken), "\n  ".join(broken)))

    paths = list(args.docs)
    if args.paths:
        with io.open(args.paths, encoding="utf-8") as handle:
            paths.extend(line.rstrip("\r\n") for line in handle
                         if line.strip())
    if not paths:
        _stop(USAGE)
    chosen = {}
    for path in paths:
        chosen.setdefault(nfc(path), path)

    records, shaped, failed = [], [], []
    docs = sorted(chosen)
    for count, name in enumerate(docs, 1):
        try:
            doc, labels, result = convert(chosen[name])
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 세고 넘어간다
            traceback.print_exc(file=sys.stderr)
            failed.append((name, type(exc).__name__))
            continue
        got, made = records_of(chosen[name], name, doc, labels, result)
        records.extend(got)
        shaped.extend(made)
        if count % 50 == 0:
            sys.stderr.write("%d/%d\n" % (count, len(docs)))

    bad = [one for one in records if one.paragraph and not allowed(one.head)]
    if bad:
        _stop("머리 꼴이 허용 글자 밖이다: 기록 %d (첫 자리 %s · %s)"
              % (len(bad), bad[0].doc, bad[0].block))
    _write(args.tsv, tsv_lines(records, shaped, len(docs), len(failed)))
    _write(args.report, report_lines(records, shaped, docs, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
