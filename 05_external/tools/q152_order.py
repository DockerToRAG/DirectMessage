# -*- coding: utf-8 -*-
"""Q-152 — 캡션을 옮기지 않을 때 · 떠 있는 그림의 자리를 바꿀 때 무엇이 바뀌는가.

**측정 전용**이다. 제품 · 검사기 · 정답지를 바꾸지 않는다. 변형의 수정은
`git archive` 로 꺼낸 사본 안에서만 한다.

    # 변형을 사본에 넣는다 — 넣은 뒤의 묶음 해시를 찍는다
    python3 -I -B 05_external/tools/q152_order.py patch <변형> <사본의 03_src>

    # 사본마다 한 번 — 변환하며 받은 것을 디렉터리에 적는다
    python3 -I -B 05_external/tools/q152_order.py dump \\
        --src <사본의 03_src> --tree <묶음 해시> <경로 목록> <적을 디렉터리>

    # 견주어 결과를 쓴다 — 제품을 import 하지 않는다
    python3 -I -B 05_external/tools/q152_order.py report <작업 디렉터리> <결과 .txt>

끝값은 사용법이 틀렸거나 사본 확인에 걸렸을 때만 0 이 아니다 — 판정은 결과
파일에 쓰고 종료 코드로 내지 않는다.

## 사본과 변형

    A      기준 커밋 그대로
    a1     ㉮-1  표 캡션을 옮기지 않는다 (그림 · 차트 캡션은 지금처럼)
    a2     ㉮-2  어떤 캡션도 옮기지 않는다
    b      ㉯    떠 있는 그림이 든 문단에서 글자보다 앞에 놓인 그림은 글자 앞에,
                 글자 뒤에 놓인 그림은 지금처럼 글자 뒤에
    a2b    ㉮-2 + ㉯

수정은 `PATCHES` 가 글자로 가진다 — 바꿀 자리가 사본에 **정확히 한 번** 있을
때만 바꾼다. `caption_of` 연결(라벨 · 트리의 짝)은 어느 변형도 건드리지 않는다.

    ㉮-1   `materialize._arrange` 의 표 계열 갈래 — 짝을 한 단위로 놓지 않고
           만난 블록을 제자리에 둔다. 짝의 다른 쪽이 이미 놓였으면(`mate in
           used`) 다시 짝짓지 않는다 — 이 조건이 없으면 짝의 두 구성원이 모두
           캡션 태그일 때 같은 노드가 두 번 놓인다 (`_arrange` 는 먼저 만난
           캡션 태그 노드를 그 짝의 캡션으로 삼는다)
    ㉮-2   `materialize.apply` 가 `_arrange` 를 부르지 않는다
    ㉯     M3 가 실은 `anchor = after_text` 를 읽는 ℓ(`lower.paragraph`)의 한
           자리 — **그림마다** 가른다: 첫 글자보다 앞에 놓인 그림 · 차트는 글자
           줄 앞에, 나머지는 글자 줄 뒤에 둔다. M 의 속성은 그대로다

㉯ 를 ℓ 에 둔 까닭: M 은 정제 노드만 받고 문단의 인라인 차례를 받지 않는다 —
"그림 앞에 글자가 있는가" 를 볼 수 있는 가장 가까운 자리가 ℓ 이다. 제목 ·
캡션 줄 뒤의 그림(`_after_line`)과 표 칸 규칙(`_cell_text`)은 그 속성을 읽지
않으므로 ㉯ 가 닿지 않는다.

## 제품은 git archive 사본으로 읽는다

`dump` 의 `--src` 는 사본의 `03_src` 다. `--src` · `--tree` 는 제품을 import
하기 전에 `sys.argv` 에서 꺼낸다. 다음 가운데 하나면 스스로 멈춘다
(`q142_quotes.py` 와 같은 규칙).

    ㉠ `--src` 가 이 저장소 안이다 — 작업 트리를 겨눴다
    ㉡ `--src` 를 git 의 tree 객체 규칙으로 다시 센 해시가 `--tree` 와 다르다
    ㉢ import 된 `word2md` 가 `--src` 밖에서 왔다

적는 것에는 사본의 자리를 넣지 않고 다시 센 묶음 해시를 넣는다. 목록의 상대
경로는 저장소 뿌리에서 연다. 결과의 문서 이름은 NFC 경로이고, 받은 코퍼스의
해시 이름은 앞 16 글자다.

## dump 가 문서마다 적는 것

변환은 `__main__.convert` 그대로다. `pipeline.run` · `materialize.apply` ·
`lower.lower` · `lower.paragraph` · `lower._chart` 를 감싸 그 결과를 받기만
한다.

    md/NNNN.md     변환 출력
    ir2/NNNN.tsv   IR₂ 의 잎 블록 — 문서 차례. 인용 · 목록 항목 안으로는
                   내려가고 표 칸 안으로는 내려가지 않는다 (칸은 인라인만
                   담는다). 열은 `LEAF` 다
    docs.jsonl     한 줄 — 출력 해시 · 미디어 해시 · 라벨 덤프 해시 · 캡션 짝 ·
                   이동 기록 · 트리의 짝 · 그림이 든 문단

잎의 줄 번호는 맨 위 블록을 E 의 블록 규칙(`emit._BLOCK`)으로 하나씩 찍어
센다. 그렇게 찍어 이은 글이 변환 출력과 같은지 문서마다 확인해 적는다
(`rebuilt`).

## 세는 것 (report)

**짝** — `materialize._pairs` 가 낸 `caption_of` 짝이다. 캡션의 갈래(`detail`)
로 표 · 그림 · 차트를 가른다. 사본마다 IR₂ 잎 열에서 캡션 줄과 대상을 찾는다.

    캡션 줄   `src` 가 캡션 경로이고 글자가 있는 잎
    대상      `src` 가 대상 경로인 표 잎 · 그림이 든 잎 · 차트 조각. 없으면
              `src` 가 대상 경로인 잎(그림 블록이 없는 대상 문단), 그것도
              없으면 `src` 가 대상 **안**인 잎(풀린 표의 내용)

캡션 줄과 가장 가까운 대상 잎 **사이의 잎**을 센다 — 찍히지 않는 빈 잎은
뺀다. 낀 잎의 갈래는 다음 차례로 가른다.

    쪽 표지       `[Page_N]`
    대상의 글자   `src` 가 대상 문단인데 그림 · 차트가 아닌 잎 — 대상 문단이
                  글자 줄과 그림 블록으로 나뉜 자리다 (`_anchor` 머리말의 Q4)
    대상의 조각   `src` 가 대상 표 안인 잎(표 밖으로 꺼낸 행) · 대상 표의 딸린
                  줄(중첩 표 라벨)
    캡션의 조각   `src` 가 캡션 문단인 잎(캡션 문단에 든 그림)
    남의 블록     위 어느 것도 아니다

짝 하나가 놓인 꼴은 세 갈래로 센다 (AGENTS §6.6) — 사이의 잎이 0 개(붙음) ·
1 개 이상(낌) · 잴 수 없음(캡션 줄이나 대상이 잎 열에 없다 — 표 칸 안이거나
나가지 않았다).

캡션 줄의 **이웃 잎**(쪽 표지와 캡션 문단 자신의 잎은 건너뛴다)도 본다. 이웃이
"표" 라는 것은 맨 위의 GFM 표(차트 캐시의 표도 그 꼴이다)이거나 표 노드가 낸
줄(중첩 표 라벨)이라는 뜻이다 (`_tabular`).

**그림이 든 문단** — 맨 위 인라인에 그림 · 차트가 있는 문단이다. 인라인 차례를
한 줄 꼴로 적는다.

    D · d    미디어가 있는 그림 (떠 있음 · 글 흐름 안)
    D0 · d0  미디어가 없는 도형 (떠 있음 · 글 흐름 안) — 출력에 나가지 않는다
    C · c    차트 (떠 있음 · 글 흐름 안)
    T · _    글자 · 공백뿐인 글자
    그 밖    인라인 종류 이름의 앞 두 글자 (br · ta …)

`lead` 는 첫 글자보다 앞에 놓인 그림 · 차트(미디어가 있는 것)의 수이고 `trail`
은 그 뒤의 수다. `via` 는 `lower.paragraph` 가 그 문단에서 낸 블록의 차례다 —
`T` 글자 줄 · `P` 그림 · 차트 블록 · `I` 그림과 글자가 한 줄. 그 함수를 지나지
않은 문단(표 칸 규칙 `_cell_text` · 나가지 않는 파트)은 `via` 가 없다.

**글자 보존** — 바뀐 문서마다 출력을 공백으로 자른 낱말의 다중집합이 같은지
본다. 쪽 표지 줄(`[Page_N]` · `[Page_A-B]`)을 뺀 낱말로도 한 번 더 본다 —
캡션과 표를 한 묶음으로 낼 때만 두 쪽 표지가 하나로 합쳐지므로(`_bundled`)
캡션이 표 뒤에 남으면 표지의 꼴이 갈린다.

## report 가 읽는 작업 디렉터리

    base.txt                기준 커밋의 해시 한 줄 (있으면 머리에 적는다)
    dump/<사본>/            dump 가 적은 것
    again/A/                A 를 다시 돈 dump (결정성 — 있으면)
    patch/<사본>.diff       `diff -u` (A 의 03_src 대 사본의 03_src)
    harness/<사본>/<케이스>/   하네스의 출력 자리 (케이스마다 새로) —
                            `report.json` 과 `word2md/<케이스>.md` 를 읽는다
    checks/<사본>/<검사기>.rc · <검사기>.out   사본 안에서 돈 검사기 28종.
                            `golden.out` 에서 유사도 · 절 경로도 읽는다
    hashes/A.txt · wt.txt · a2.txt   `convert_hashes.py` 의 출력 (사본 A ·
                            작업 트리 · 사본 ㉮-2 의 제품으로)
    <사본>/                 사본 자신 — 검사기 출력에서 그 자리를 지울 때만 쓴다

하네스 · 검사기 · 해시가 없으면 그 절을 건너뛰거나 "재지 않았다" 로 적는다.
결과의 끝 절이 이 디렉터리를 채우는 명령이다.
"""

from __future__ import annotations

import collections
import difflib
import hashlib
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = ("사용법: q152_order.py patch <변형> <사본의 03_src>\n"
         "       q152_order.py dump --src <사본의 03_src> --tree <묶음 해시> "
         "<경로 목록> <적을 디렉터리>\n"
         "       q152_order.py report <작업 디렉터리> <결과 .txt>")
CASES = ("L1_naive_spec", "L1_spec02", "L2_complex_spec", "L2_math_spec")
# 사본 이름 → 결과에 적는 이름. 차례가 결과의 열 차례다
COPIES = (("A", "기준"), ("a1", "㉮-1"), ("a2", "㉮-2"), ("b", "㉯"),
          ("a2b", "㉮-2 + ㉯"))
# AGENTS §7 의 상시 묶음 목록 — 검사기를 돈 차례다
CHECKS = ("roundtrip", "headings", "tables", "numbering", "rels", "order",
          "captions", "invariants", "snapshot", "labels", "ir1", "emitted",
          "output", "golden", "coarse", "robust", "pages", "once", "segs",
          "fields", "tocs", "borders", "canon", "fullrow", "numcount",
          "startover", "roster", "reparse")
# 예로 드는 캡션 글자는 줄 머리의 이만큼만 적는다
HEAD = 14
# `ir2/NNNN.tsv` 의 열
LEAF = ("n", "top", "topkind", "kind", "src", "depth", "img", "chart", "txt",
        "blank", "line0", "nlines", "tag")

_GUARD_OLD = "        if mate is None or mate not in where:\n"
_GUARD_NEW = ("        if mate is None or mate not in where "
              "or mate in used:\n")
_ARRANGE_OLD = (
    "        if caption[0].detail in _FIGURE:\n"
    "            first, second = target, caption\n"
    "        else:\n"
    "            first, second = caption, target\n")
_ARRANGE_NEW = (
    "        if caption[0].detail in _FIGURE:\n"
    "            first, second = target, caption\n"
    "        else:\n"
    "            out.append(block)\n"
    "            used.add(root.path)\n"
    "            continue\n")
_APPLY_OLD = "    final = _arrange(nodes, pairs, moved)\n"
_APPLY_NEW = "    final = list(nodes)\n"
_ANCHOR_OLD = (
    "        blocks = ([line] + pieces\n"
    "                  if _attr(node, \"anchor\") == \"after_text\"\n"
    "                  else pieces + [line])\n")
_ANCHOR_NEW = (
    "        lead = len(pieces)\n"
    "        if _attr(node, \"anchor\") == \"after_text\":\n"
    "            lead = 0\n"
    "            for item in para.inlines:\n"
    "                if ir0.text_of(item).strip():\n"
    "                    break\n"
    "                if item in shots:\n"
    "                    lead += 1\n"
    "        blocks = pieces[:lead] + [line] + pieces[lead:]\n")
# 변형 → (파일, 바꿀 글, 바꾼 글) 의 열
PATCHES = {
    "a1": (("word2md/materialize.py", _GUARD_OLD, _GUARD_NEW),
           ("word2md/materialize.py", _ARRANGE_OLD, _ARRANGE_NEW)),
    "a2": (("word2md/materialize.py", _APPLY_OLD, _APPLY_NEW),),
    "b": (("word2md/lower.py", _ANCHOR_OLD, _ANCHOR_NEW),),
}
PATCHES["a2b"] = PATCHES["a2"] + PATCHES["b"]


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q142_quotes.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라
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
    """결과에 적는 문서 이름 — NFC 경로. 받은 코퍼스는 해시 앞 16 글자."""
    path = _nfc(path)
    name = os.path.basename(path)
    if re.fullmatch(r"[0-9a-f]{64}\.docx", name):
        return name[:16]
    return path


def _print_of(paths) -> str:
    """목록의 지문 — NFC 경로를 차례로 이은 글의 sha256 앞 16 글자.

    `q142_quotes._print_of` 와 같다 — 목록 파일의 자리 · 차례 · NFC/NFD 에
    기대지 않는다.
    """
    joined = "\n".join(sorted(_nfc(p) for p in paths))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def _paths(listfile: str):
    with open(listfile, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip()]


def _outside(src: str) -> str:
    """사본의 `03_src` 인지 확인하고 실제 경로를 돌려준다."""
    if not os.path.isdir(os.path.join(src, "word2md")):
        raise SystemExit(USAGE)
    src = os.path.realpath(src)
    if src == ROOT or src.startswith(ROOT + os.sep):
        raise SystemExit("사본이 저장소 안이다 — git archive 사본을 겨눈다: "
                         + src)
    return src


# ── patch ────────────────────────────────────────────────────────────────


def patch(argv) -> int:
    """변형 하나를 사본에 넣는다. 바꿀 자리가 정확히 한 번 있어야 한다."""
    if len(argv) != 4 or argv[2] not in PATCHES:
        raise SystemExit(USAGE + "\n변형: " + " · ".join(sorted(PATCHES)))
    src = _outside(argv[3])
    for name, old, new in PATCHES[argv[2]]:
        full = os.path.join(src, name)
        with open(full, encoding="utf-8") as handle:
            text = handle.read()
        if text.count(old) != 1:
            raise SystemExit("%s 에 바꿀 자리가 %d 번 있다 — 한 번이어야 한다"
                             % (name, text.count(old)))
        with open(full, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text.replace(old, new))
    print("%s → 03_src 묶음 해시 %s" % (argv[2], tree_hash(src)))
    return 0


# ── dump ─────────────────────────────────────────────────────────────────


def _take(argv):
    """`--src` · `--tree` 를 꺼내고 사본인지 확인한 뒤 경로 항목에 넣는다."""
    found = {"--src": None, "--tree": None}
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
    if not src or not tree or len(rest) != 2:
        raise SystemExit(USAGE)
    src = _outside(src)
    got = tree_hash(src)
    if len(tree) < 7 or not got.startswith(tree.lower()):
        raise SystemExit("--src 의 묶음 해시 %s 가 --tree %s 와 다르다"
                         % (got, tree))
    sys.path.insert(0, src)
    return src, got, rest


def _tag(node) -> str:
    """정제 노드의 `태그/갈래`. 노드가 없으면 빈 값."""
    if node is None:
        return ""
    return "%s/%s" % (node.tag, node.detail) if node.detail else node.tag


def _attr_of(node, name: str) -> str:
    if node is None:
        return ""
    for key, value in node.attrs:
        if key == name:
            return value
    return ""


def _shape(para, ir0):
    """문단의 인라인 차례 — `(꼴, 그림 수, lead, lead 가운데 글 흐름 안, trail)`.

    그림 수는 미디어가 있는 그림과 차트만 센다 (`lower._pictures` 와 같다).
    이어진 같은 표지는 하나로 접는다.
    """
    marks = []
    shots = lead = lead_inline = trail = 0
    texted = False
    for item in para.inlines:
        shot = False
        if isinstance(item, ir0.Chart):
            mark, shot = ("C" if item.anchored else "c"), True
        elif isinstance(item, ir0.Drawing):
            mark = ("D" if item.anchored else "d") + ("" if item.target
                                                      else "0")
            shot = bool(item.target)
        else:
            text = ir0.text_of(item)
            if text.strip():
                mark, texted = "T", True
            elif text:
                mark = "_"
            else:
                mark = type(item).__name__[:2].lower()
        if shot:
            shots += 1
            if texted:
                trail += 1
            else:
                lead += 1
                lead_inline += 0 if item.anchored else 1
        if not marks or marks[-1] != mark:
            marks.append(mark)
    return " ".join(marks), shots, lead, lead_inline, trail


def _images(inlines, ir2) -> int:
    """인라인 열에 든 그림 수 — 강조 · 링크 안도 센다."""
    count = 0
    for item in inlines:
        if isinstance(item, ir2.Image):
            count += 1
        else:
            count += _images(getattr(item, "inlines", ()), ir2)
    return count


def _texted(inlines, ir2) -> bool:
    """인라인 열에 그림 말고 찍히는 것이 있는가 — 공백뿐인 글자는 아니다."""
    for item in inlines:
        if isinstance(item, ir2.Image):
            continue
        inner = getattr(item, "inlines", None)
        if inner is not None:
            if _texted(inner, ir2):
                return True
            continue
        if isinstance(item, (ir2.Text, ir2.UnloweredInline)) \
                and not item.text.strip():
            continue
        return True
    return False


def _leaves(blocks, depth: int, out: list, ir2) -> None:
    """IR₂ 블록을 잎으로 — 인용 · 목록 항목 · 이은 블록 안으로 내려간다."""
    for block in blocks:
        if isinstance(block, ir2.BlockQuote):
            _leaves(block.blocks, depth + 1, out, ir2)
        elif isinstance(block, ir2.List):
            for entry in block.items:
                if isinstance(entry, ir2.ListItem):
                    _leaves(entry.blocks, depth + 1, out, ir2)
                elif isinstance(entry, ir2.UnloweredNest):
                    _leaves((entry.inner,), depth + 1, out, ir2)
                else:
                    _leaves((entry,), depth + 1, out, ir2)
        elif isinstance(block, ir2.UnloweredGlue):
            _leaves(block.blocks, depth, out, ir2)
        else:
            out.append((block, depth))


def _piece(block, charts, ir2) -> str:
    """`lower.paragraph` 가 낸 블록 하나 — `T` 글자 줄 · `P` 그림 · 차트 ·
    `I` 그림과 글자가 한 줄."""
    if id(block) in charts or isinstance(block, ir2.UnloweredGlue):
        return "P"
    if isinstance(block, ir2.BlockQuote):
        return "".join(_piece(one, charts, ir2) for one in block.blocks)
    if isinstance(block, ir2.Paragraph):
        pictured = _images(block.inlines, ir2) > 0
        if pictured and _texted(block.inlines, ir2):
            return "I"
        return "P" if pictured else "T"
    return "T"


def _owners(nodes, owner: str, out: dict, materialize) -> None:
    """노드 경로 → `_arrange` 가 그 노드를 배치하는 레벨의 주인(블록 뿌리)."""
    for root, kids in materialize._blocks(nodes):
        out[root.path] = owner
        if kids:
            _owners(kids, root.path, out, materialize)


def _pair_rows(nodes, result, materialize):
    """캡션마다 한 줄 — 짝인 것과 짝이 아닌 것."""
    first = {node.path: index for index, node in enumerate(nodes)}
    last = {node.path: index for index, node in enumerate(result.nodes)}
    by = {node.path: node for node in nodes}
    pairs = materialize._pairs(nodes)
    owner: dict = {}
    _owners(nodes, "", owner, materialize)
    rows, lone = [], collections.Counter()
    for node in nodes:
        if node.tag != "caption":
            continue
        kind = node.detail or "-"
        if not node.target:
            lone["대상 없음 · " + kind] += 1
            continue
        if pairs.get(node.path) != node.target:
            lone["짝 못 지음 · " + kind] += 1
            continue
        target = by[node.target]
        low, high = sorted((first[node.path], first[node.target]))
        mid = [[one.path, _tag(one)] for one in nodes[low + 1:high]
               if not one.path.startswith(node.target + ".")]
        rows.append({
            "c": node.path, "kind": kind, "t": node.target,
            "ttag": _tag(target), "c0": first[node.path],
            "t0": first[node.target], "c1": last.get(node.path, -1),
            "t1": last.get(node.target, -1),
            "level": int(owner.get(node.path) == owner.get(node.target)),
            "mid": mid, "head": node.text.strip()[:HEAD]})
    return rows, dict(lone)


def dump(argv) -> int:
    """사본 하나로 목록을 변환하며 받은 것을 적는다."""
    src, tree, (listfile, target) = _take(argv)
    import word2md                                       # noqa: E402
    where = os.path.realpath(list(word2md.__path__)[0])
    if not where.startswith(src + os.sep):
        raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % where)
    sys.stderr.write("word2md <- %s\n" % where)
    from word2md import emit, ir0, ir2, lower, materialize  # noqa: E402
    from word2md.__main__ import convert                 # noqa: E402
    from word2md.dla import pipeline, walk               # noqa: E402
    from word2md.ir1 import tree as ir1                  # noqa: E402

    seen = {}
    inner = {"run": pipeline.run, "apply": materialize.apply,
             "lower": lower.lower, "paragraph": lower.paragraph,
             "chart": lower._chart}

    def run_spy(doc, *args, **kwargs):
        labels = inner["run"](doc, *args, **kwargs)
        seen["doc"], seen["labels"] = doc, labels
        return labels

    def apply_spy(*args, **kwargs):
        seen["result"] = inner["apply"](*args, **kwargs)
        return seen["result"]

    def lower_spy(doc, result, pen):
        seen["ir2"] = inner["lower"](doc, result, pen)
        return seen["ir2"]

    def paragraph_spy(node, pen):
        blocks = inner["paragraph"](node, pen)
        seen["via"][node.path] = list(blocks)
        return blocks

    def chart_spy(chart, quote, path):
        block = inner["chart"](chart, quote, path)
        seen["charts"].append(block)
        return block

    pipeline.run = run_spy
    materialize.apply = apply_spy
    lower.lower = lower_spy
    lower.paragraph = paragraph_spy
    lower._chart = chart_spy

    names = _paths(listfile)
    for sub in ("md", "ir2"):
        os.makedirs(os.path.join(target, sub), exist_ok=True)
    failed = unbuilt = 0
    with open(os.path.join(target, "docs.jsonl"), "w",
              encoding="utf-8") as rows:
        for index, name in enumerate(names):
            full = name if os.path.isabs(name) else os.path.join(ROOT, name)
            seen.clear()
            seen["via"], seen["charts"] = {}, []
            row = {"i": index, "path": _nfc(name)}
            with open(full, "rb") as handle:
                row["bytes"] = hashlib.sha256(handle.read()).hexdigest()[:16]
            try:
                markdown, blobs = convert(full)
            except Exception as exc:                     # noqa: BLE001
                failed += 1
                row["error"] = type(exc).__name__
                rows.write(json.dumps(row, ensure_ascii=False) + "\n")
                continue
            doc, labels, result = seen["doc"], seen["labels"], seen["result"]
            row["sha"] = hashlib.sha256(markdown.encode("utf-8")).hexdigest()
            row["media"] = hashlib.sha256(
                b"".join(k.encode("utf-8") + v
                         for k, v in sorted(blobs.items()))).hexdigest()[:16]
            row["dla"] = hashlib.sha256(
                pipeline.dump(labels).encode("utf-8")).hexdigest()[:16]
            nodes = list(labels.refined)
            row["pairs"], row["lone"] = _pair_rows(nodes, result, materialize)
            row["moves"] = [[move.id, move.before, move.after, move.reason]
                            for move in result.moves]
            # 최종 노드 열에 같은 경로가 두 번 든 수 — 0 이어야 한다
            row["twice"] = len(result.nodes) - len(
                {node.path for node in result.nodes})
            row["tree"] = sorted(
                [group.kind, group.head, member.path]
                for group in result.tree.walk() for member in group.members
                if not isinstance(member, ir1.Group)
                and member.tag == "caption")

            # 차트 조각 — `_chart` 가 낸 블록과 그것이 이은 블록
            charts = set()
            for block in seen["charts"]:
                charts.add(id(block))
                charts.update(id(one) for one in getattr(block, "blocks", ()))

            final = {node.path: node for node in result.nodes}
            paras = []
            for site in walk.paragraphs(doc) + walk.parts(doc):
                shape, shots, lead, lead_inline, trail = _shape(site.para, ir0)
                if not shots and not site.para.anchored:
                    continue
                node = final.get(site.path)
                made = seen["via"].get(site.path)
                paras.append({
                    "p": site.path, "in": site.container, "tag": _tag(node),
                    "anchored": int(site.para.anchored),
                    "text": int(bool(site.para.text.strip())),
                    "shots": shots, "lead": lead, "lead_inline": lead_inline,
                    "trail": trail, "shape": shape,
                    "attr": _attr_of(node, "anchor"),
                    "via": (None if made is None else
                            "".join(_piece(one, charts, ir2)
                                    for one in made))})
            row["paras"] = paras

            # IR₂ 잎 — 맨 위 블록을 하나씩 찍어 줄 번호를 센다
            table, rebuilt, line = [], [], 1
            for top, block in enumerate(seen["ir2"].blocks):
                text = emit._BLOCK[type(block)](block)
                lines = 0 if not text.strip() else text.count("\n") + 1
                found: list = []
                _leaves((block,), 0, found, ir2)
                for leaf, depth in found:
                    own = (text if leaf is block
                           else emit._BLOCK[type(leaf)](leaf))
                    inlines = getattr(leaf, "inlines", None)
                    table.append((
                        len(table), top, type(block).__name__,
                        type(leaf).__name__, leaf.src, depth,
                        _images(inlines, ir2) if inlines is not None else 0,
                        int(id(leaf) in charts),
                        int(_texted(inlines, ir2) if inlines is not None
                            else not isinstance(leaf, ir2.PageMark)),
                        int(not own.strip()), line,
                        lines if leaf is block else 0,
                        _tag(final.get(leaf.src))))
                if lines:
                    rebuilt.extend((text, ""))
                    line += lines + 1
            while rebuilt and not rebuilt[-1].strip():
                rebuilt.pop()
            row["rebuilt"] = int("\n".join(rebuilt) + "\n" == markdown)
            unbuilt += 1 - row["rebuilt"]

            stem = "%04d" % index
            with open(os.path.join(target, "md", stem + ".md"), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write(markdown)
            with open(os.path.join(target, "ir2", stem + ".tsv"), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write("".join(
                    "\t".join(str(value) for value in one) + "\n"
                    for one in table))
            rows.write(json.dumps(row, ensure_ascii=False) + "\n")
            if (index + 1) % 50 == 0:
                sys.stderr.write("  … %d/%d\n" % (index + 1, len(names)))
    meta = {"tree": tree, "paths": len(names), "failed": failed,
            "print": _print_of(names), "unbuilt": unbuilt}
    with open(os.path.join(target, "meta.json"), "w",
              encoding="utf-8") as handle:
        json.dump(meta, handle, ensure_ascii=False)
    print("문서 %d · 실패 %d · 블록으로 다시 잇지 못한 문서 %d · 03_src %s → %s"
          % (len(names), failed, unbuilt, tree, target))
    return 0


# ── report — 제품을 import 하지 않는다 ─────────────────────────────────────

PAGE = "쪽 표지"
OWN_TEXT = "대상의 글자"
OWN_PART = "대상의 조각"
CAP_PART = "캡션의 조각"
OTHER = "남의 블록"
CLASSES = (PAGE, OWN_TEXT, OWN_PART, CAP_PART, OTHER)
KINDS = (("table", "표"), ("figure", "그림"), ("chart", "차트"))
_MARK = re.compile(r"^\[Page_\d+(?:-\d+)?\]$")
_INTS = ("n", "top", "depth", "img", "chart", "txt", "blank", "line0",
         "nlines")


def _load(folder: str):
    with open(os.path.join(folder, "meta.json"), encoding="utf-8") as handle:
        meta = json.load(handle)
    with open(os.path.join(folder, "docs.jsonl"), encoding="utf-8") as handle:
        docs = [json.loads(line) for line in handle if line.strip()]
    return meta, docs


def _read(folder: str, sub: str, index: int, ext: str) -> str:
    with open(os.path.join(folder, sub, "%04d%s" % (index, ext)),
              encoding="utf-8") as handle:
        return handle.read()


def _leaf_rows(folder: str, index: int):
    """`ir2/NNNN.tsv` → 잎마다 사전 하나. 마지막 열(`tag`)은 비어 있을 수 있다."""
    rows = []
    for line in _read(folder, "ir2", index, ".tsv").split("\n"):
        if not line:
            continue
        row = dict(zip(LEAF, line.split("\t")))
        for name in _INTS:
            row[name] = int(row[name])
        rows.append(row)
    return rows


def _cut(text: str, width: int = HEAD) -> str:
    """예로 드는 글자는 머리의 `width` 글자까지만."""
    text = text.replace("\n", " ").replace("\t", " ")
    return text if len(text) <= width else text[:width] + "…"


def _class(leaf, pair) -> str:
    """캡션 줄과 대상 사이에 낀 잎의 갈래 (머리말의 차례)."""
    if leaf["kind"] == "PageMark":
        return PAGE
    if leaf["src"] == pair["t"]:
        return OWN_PART if pair["ttag"].startswith("table") else OWN_TEXT
    if leaf["src"].startswith(pair["t"] + "."):
        return OWN_PART
    if leaf["src"] == pair["c"]:
        return CAP_PART
    return OTHER


def _block_name(leaf) -> str:
    """잎이 든 맨 위 블록의 종류 — 그 잎이 맨 위면 자기 종류다."""
    name = leaf["topkind"] if leaf["depth"] else leaf["kind"]
    return "%s(%s)" % (name, leaf["tag"]) if leaf["tag"] else name


def _place(leaves, pair):
    """짝 하나가 잎 열에 놓인 꼴 — 머리말 "세는 것" 의 정의 그대로."""
    cap, target = pair["c"], pair["t"]
    live = [leaf for leaf in leaves if not leaf["blank"]]
    caps = [at for at, leaf in enumerate(live) if leaf["src"] == cap
            and leaf["kind"] != "PageMark" and leaf["txt"]]
    objs = [at for at, leaf in enumerate(live) if leaf["src"] == target
            and (leaf["kind"] == "Table" or leaf["img"] or leaf["chart"])]
    how = "대상 블록"
    if not objs:
        objs = [at for at, leaf in enumerate(live)
                if leaf["src"] == target and leaf["kind"] != "PageMark"]
        how = "그림 블록이 없는 대상 문단"
    if not objs:
        objs = [at for at, leaf in enumerate(live)
                if leaf["src"].startswith(target + ".")
                and leaf["src"] != cap]
        how = "풀린 표의 내용"
    if not caps or not objs:
        tables = [leaf["src"] for leaf in live if leaf["kind"] == "Table"]

        def where(path: str, found) -> str:
            if found:
                return "있음"
            return ("표 칸 안" if any(path.startswith(one + ".")
                                   for one in tables) else "나가지 않음")

        return {"ok": False, "why": "캡션 줄 %s · 대상 %s"
                % (where(cap, caps), where(target, objs))}
    at = caps[0]
    if at < objs[0]:
        side, low, high, near = "앞", at, objs[0], objs[0]
    elif at > objs[-1]:
        side, low, high, near = "뒤", objs[-1], at, objs[-1]
    else:
        side, low, high, near = "사이", at, at, at
    between = [(_class(leaf, pair), leaf) for leaf in live[low + 1:high]]
    rest = [leaf for leaf in live[at + 1:] if leaf["src"] != cap]
    solid = [leaf for leaf in rest if leaf["kind"] != "PageMark"]
    front = [leaf for leaf in reversed(live[:at])
             if leaf["src"] != cap and leaf["kind"] != "PageMark"]
    return {"ok": True, "side": side, "how": how, "between": between,
            "next": rest[0] if rest else None,
            "next_solid": solid[0] if solid else None,
            "prev_solid": front[0] if front else None,
            "lines": live[near]["nlines"]}


def _tabular(leaf) -> bool:
    """그 잎이 표인가 — 맨 위의 GFM 표이거나 표 노드가 낸 줄(중첩 표 라벨)."""
    return leaf is not None and (
        (leaf["kind"] == "Table" and not leaf["depth"])
        or leaf["tag"].startswith("table"))


def _moved_lines(a_lines, b_lines):
    """`(지운 줄 수, 더한 줄 수, 바뀐 토막)` — 토막은 `(꼴, A 줄들, B 줄들)`."""
    removed = added = 0
    hunks = []
    matcher = difflib.SequenceMatcher(None, a_lines, b_lines, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        removed += i2 - i1
        added += j2 - j1
        hunks.append((i1, a_lines[i1:i2], j1, b_lines[j1:j2]))
    return removed, added, hunks


def _unmarked(text: str) -> str:
    """쪽 표지 줄을 뺀 글."""
    return "\n".join(line for line in text.split("\n")
                     if not _MARK.match(line))


def _distinct(docs) -> int:
    """문서 묶음의 **고유 바이트** 수 — 목록에 같은 바이트의 경로가 있다."""
    return len({doc["bytes"] for doc in docs})


def _hashes(path: str):
    """`convert_hashes.py` 출력 → `(NFC 파일 이름, 출력 해시 32, 미디어 16)` 의
    다중집합."""
    out = collections.Counter()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            if " ERROR " in line:
                name, _, kind = line.rpartition(" ERROR ")
                out[(_nfc(name.strip()), "ERROR " + kind, "")] += 1
                continue
            name, digest, media, _ = line.rsplit(None, 3)
            out[(_nfc(name.strip()), digest, media)] += 1
    return out


def _ours(docs):
    """dump 의 해시를 `convert_hashes.py` 꼴의 다중집합으로."""
    return collections.Counter(
        (_nfc(os.path.basename(doc["path"])),
         doc["sha"][:32] if "sha" in doc else "ERROR " + doc["error"],
         doc.get("media", "")) for doc in docs)


def _parse_golden(path: str):
    """`04_check/golden.py` 출력 → 케이스마다 유사도 · 절 경로 · 차이 분류."""
    out, case = {}, None
    tail = ""
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            hit = re.match(r"^══ (\S+)$", line)
            if hit:
                case = hit.group(1)
                out[case] = {"rows": []}
                continue
            hit = re.match(r"^   유사도\s+([0-9.]+)$", line)
            if hit and case:
                out[case]["ratio"] = hit.group(1)
                continue
            hit = re.match(r"^   절 경로 정확도\s+(\d+)/(\d+) = ([0-9.]+)$",
                           line)
            if hit and case:
                out[case]["path"] = "%s/%s = %s" % hit.groups()
                continue
            hit = re.match(r"^      (\S+)\s+(\d+)줄  (.*)$", line)
            if hit and case in out:
                out[case]["rows"].append(hit.groups())
                continue
            if line.startswith("결함 "):
                tail = line
    return out, tail


def _harness(folder: str):
    """하네스 JSON → 케이스마다 지표. 없는 케이스는 뺀다."""
    out = {}
    for case in CASES:
        path = os.path.join(folder, case, "report.json")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as handle:
            got = json.load(handle)
        engine = [e for e in got["engines"] if e["engine"] == "word2md"][0]
        score = engine["scores"]
        assets = engine["stats"].get("assets") or {}
        status = {f["id"]: f["status"] for f in engine["features"]}
        count = collections.Counter(status.values())
        recovered = assets.get("recovered")
        expected = assets.get("expected")
        out[case] = {
            "overall": "%.3f" % score["overall"],
            "three": "%.3f" % score["overall_3layer"],
            "structure": "%.3f" % score["structure"],
            "block": "%.3f" % score["block"],
            "text": "%.3f" % score["text"],
            "assets": "%s/%s" % (
                len(recovered) if isinstance(recovered, list) else recovered,
                len(expected) if isinstance(expected, list) else expected),
            "features": ("%d/%d (+%d 부분)" % (count["PASS"], len(status),
                                             count["PARTIAL"])
                         if status else "없음"),
            "status": status,
        }
    return out


def _copies(work: str):
    """작업 디렉터리의 사본 dump 를 읽는다. 문서 차례가 A 와 같아야 한다."""
    data = {}
    for name, _ in COPIES:
        folder = os.path.join(work, "dump", name)
        meta, docs = _load(folder)
        data[name] = {"meta": meta, "docs": docs, "dir": folder}
    base = [doc["path"] for doc in data["A"]["docs"]]
    for name, _ in COPIES:
        if [doc["path"] for doc in data[name]["docs"]] != base:
            raise SystemExit("사본 %s 의 목록이 A 와 다르다" % name)
    return data


def _table(w, head, rows) -> None:
    """Markdown 표 하나."""
    w("| %s |" % " | ".join(head))
    w("|%s|" % "|".join("---" for _ in head))
    for row in rows:
        w("| %s |" % " | ".join(str(cell) for cell in row))
    w("")


class _Count:
    """열쇠마다 수와 문서 집합을 함께 센다."""

    def __init__(self) -> None:
        self.count = collections.Counter()
        self.docs = collections.defaultdict(set)

    def add(self, key, doc: str, amount: int = 1) -> None:
        self.count[key] += amount
        self.docs[key].add(doc)

    def cell(self, key) -> str:
        return "%d · %d문서" % (self.count[key], len(self.docs[key]))


def _via_moved(data, name: str):
    """A 와 견주어 `via`(문단이 낸 블록 차례)가 바뀐 `(문서, 문단)` 의 열."""
    after = {(doc["i"], para["p"]): para["via"]
             for doc in data[name]["docs"] for para in doc.get("paras", ())}
    return [(doc, para) for doc in data["A"]["docs"]
            for para in doc.get("paras", ())
            if after[(doc["i"], para["p"])] != para["via"]]


def _sec_patches(w, work: str) -> None:
    w("## 0. 변형의 수정 — 사본의 diff")
    w("")
    w("`diff -u` 의 머리 줄(사본 자리 · 시각)만 `a/` · `b/` 꼴로 바꿔 적었다.")
    w("")
    for name, label in COPIES[1:]:
        path = os.path.join(work, "patch", name + ".diff")
        if not os.path.exists(path):
            w("### %s — diff 가 없다" % label)
            w("")
            continue
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        body, removed, added = [], 0, 0
        for line in text.split("\n"):
            if line.startswith("diff "):
                continue
            if line.startswith(("--- ", "+++ ")):
                rest = line[4:].split("\t")[0].split("/", 1)[1]
                body.append("%s %s/%s" % (line[:3],
                                          "a" if line[0] == "-" else "b",
                                          rest))
                continue
            removed += line.startswith("-")
            added += line.startswith("+")
            body.append(line)
        while body and not body[-1]:
            body.pop()
        w("### %s — 지운 줄 %d · 더한 줄 %d" % (label, removed, added))
        w("")
        for line in body:
            w("    " + line)
        w("")


def _sec_links(w, data) -> None:
    """연결(라벨 · 짝 · 트리)이 그대로인지와 이동 기록."""
    w("## 1. 연결은 그대로인가 · 이동 기록")
    w("")
    base = data["A"]["docs"]
    rows = []
    for name, label in COPIES[1:]:
        docs = data[name]["docs"]
        rows.append((
            label,
            sum(1 for a, b in zip(base, docs) if a["dla"] != b["dla"]),
            sum(1 for a, b in zip(base, docs)
                if [(p["c"], p["t"], p["kind"]) for p in a["pairs"]]
                != [(p["c"], p["t"], p["kind"]) for p in b["pairs"]]),
            sum(1 for a, b in zip(base, docs) if a["tree"] != b["tree"])))
    _table(w, ("사본", "라벨 덤프(`pipeline.dump`)가 A 와 다른 문서",
               "`caption_of` 짝이 A 와 다른 문서",
               "IR₁ 트리에서 캡션이 든 묶음이 A 와 다른 문서"), rows)
    w("트리의 셈은 `(묶음 종류, 묶음 머리, 캡션 경로)` 의 열이다 — 묶음 안의 "
      "차례는 보지 않는다.")
    w("최종 노드 열(`Result.nodes`)에 같은 경로가 두 번 든 문서 — "
      + " · ".join("%s %d" % (label, sum(1 for doc in data[name]["docs"]
                                         if doc.get("twice")))
                   for name, label in COPIES))
    w("")
    reasons = (("caption_of", "바뀜"), ("caption_of", "제자리"),
               ("anchor", "제자리"), ("nested_table", "바뀜"))
    rows = []
    for name, label in COPIES:
        seen = _Count()
        for doc in data[name]["docs"]:
            for _, before, after, reason in doc["moves"]:
                seen.add((reason, "바뀜" if before != after else "제자리"),
                         doc["path"])
        extra = sum(count for key, count in seen.count.items()
                    if key not in reasons)
        rows.append([label] + [seen.cell(key) for key in reasons] + [extra])
    _table(w, ["사본 — 이동 기록(`Move`)"]
           + ["%s %s" % key for key in reasons] + ["그 밖"], rows)


def _sec_docs(w, data):
    """변형마다 바뀐 문서 · 줄 · 낱말. 뒤 절이 쓰도록 문서별 견줌을 돌려준다."""
    w("## 2. 바뀌는 문서 · 줄 · 낱말 (카드 1)")
    w("")
    base = data["A"]
    total = len(base["docs"])
    diffs = {}
    rows = []
    for name, label in COPIES[1:]:
        side = data[name]
        found = []
        for a, b in zip(base["docs"], side["docs"]):
            if a["sha"] == b["sha"]:
                continue
            text_a = _read(base["dir"], "md", a["i"], ".md")
            text_b = _read(side["dir"], "md", b["i"], ".md")
            lines_a, lines_b = text_a.split("\n"), text_b.split("\n")
            removed, added, hunks = _moved_lines(lines_a, lines_b)
            words_a = collections.Counter(text_a.split())
            words_b = collections.Counter(text_b.split())
            found.append({
                "doc": a, "removed": removed, "added": added, "hunks": hunks,
                "lines": collections.Counter(lines_a)
                == collections.Counter(lines_b),
                "words": words_a == words_b,
                "bare": collections.Counter(_unmarked(text_a).split())
                == collections.Counter(_unmarked(text_b).split()),
                "only_a": words_a - words_b, "only_b": words_b - words_a})
        diffs[name] = found
        ours = sum(1 for one in found
                   if one["doc"]["path"].startswith("00_test/"))
        rows.append((
            label, "%d / %d" % (len(found), total),
            _distinct([one["doc"] for one in found]),
            "%d · %d" % (ours, len(found) - ours),
            sum(one["removed"] for one in found),
            sum(one["added"] for one in found),
            "%d · %d" % (
                sum(1 for one in found for _, old, _, _ in one["hunks"]
                    for line in old if line.strip()),
                sum(1 for one in found for _, _, _, new in one["hunks"]
                    for line in new if line.strip())),
            sum(1 for one in found if one["lines"]),
            sum(1 for one in found if one["words"]),
            sum(1 for one in found if one["bare"]),
            sum(1 for a, b in zip(base["docs"], side["docs"])
                if a["media"] != b["media"])))
    _table(w, ("변형", "출력 .md 바이트가 바뀐 문서", "그 고유 바이트",
               "00_test · 05_external", "지운 줄", "더한 줄",
               "빈 줄을 뺀 지운 · 더한 줄",
               "줄 다중집합이 같은 문서", "낱말 다중집합이 같은 문서",
               "쪽 표지 줄을 빼면 낱말이 같은 문서", "미디어가 바뀐 문서"),
           rows)
    w("줄 수는 `difflib` 로 A 와 맞춘 뒤 한쪽에만 있는 줄이다 (빈 줄 포함). "
      "옮겨진 줄은 지운 줄 한 번 · 더한 줄 한 번으로 센다.")
    w("")
    for name, label in COPIES[1:]:
        odd = [one for one in diffs[name] if not one["words"]]
        w("%s — 낱말 다중집합이 다른 문서 %d" % (label, len(odd)))
        for one in odd:
            w("    %s  %s  A 에만 %s · 변형에만 %s"
              % (_short(one["doc"]["path"]),
                 "쪽 표지 줄을 빼면 같다" if one["bare"] else
                 "**쪽 표지 줄을 빼도 다르다**",
                 " ".join("%s×%d" % (_cut(word, 24), count)
                          for word, count in sorted(one["only_a"].items())),
                 " ".join("%s×%d" % (_cut(word, 24), count)
                          for word, count in sorted(one["only_b"].items()))))
    w("")

    # 바뀐 문서의 까닭 — 이동 기록 · 문단의 블록 차례로 미리 짚은 집합과 견준다
    kinds = {(doc["i"], pair["c"]): pair["kind"] for doc in base["docs"]
             for pair in doc.get("pairs", ())}
    shifted = {"table": set(), "any": set()}
    for doc in base["docs"]:
        for ident, before, after, reason in doc["moves"]:
            if reason != "caption_of" or before == after:
                continue
            shifted["any"].add(doc["path"])
            if kinds.get((doc["i"], ident)) == "table":
                shifted["table"].add(doc["path"])
    floated = {doc["path"] for doc, _ in _via_moved(data, "b")}
    guess = {"a1": shifted["table"], "a2": shifted["any"], "b": floated,
             "a2b": shifted["any"] | floated}
    notes = {"a1": "A 에서 표 캡션의 `caption_of` 기록이 자리를 바꾼 문서",
             "a2": "A 에서 `caption_of` 기록이 자리를 바꾼 문서",
             "b": "㉯ 에서 문단의 블록 차례(`via`)가 바뀐 문서",
             "a2b": "위 둘의 합집합"}
    w("바뀐 문서의 까닭 — 미리 짚은 집합과 실제로 바뀐 집합:")
    for name, label in COPIES[1:]:
        real = {one["doc"]["path"] for one in diffs[name]}
        w("    %s  %s %d · 출력이 바뀐 문서 %d · 두 집합이 %s"
          % (label, notes[name], len(guess[name]), len(real),
             "같다" if guess[name] == real else "**다르다** (한쪽에만 %d)"
             % len(guess[name] ^ real)))
    w("")
    return diffs


def _placed(data):
    """사본마다 짝이 놓인 꼴 — `{사본: {(문서 번호, 캡션 경로): 꼴}}`."""
    out = {}
    for name, _ in COPIES:
        here = {}
        for doc in data[name]["docs"]:
            if not doc.get("pairs"):
                continue
            leaves = _leaf_rows(data[name]["dir"], doc["i"])
            live = [leaf for leaf in leaves if not leaf["blank"]]
            for pair in doc["pairs"]:
                got = _place(leaves, pair)
                # 원문에서 둘 사이에 있던 노드가 낸 잎 — 출력에서도 사이인가
                mids = [path for path, _ in pair["mid"]]
                got["mid_live"] = any(
                    leaf["src"] == path or leaf["src"].startswith(path + ".")
                    for leaf in live for path in mids)
                got["mid_kept"] = got["ok"] and any(
                    leaf["src"] == path or leaf["src"].startswith(path + ".")
                    for _, leaf in got["between"] for path in mids)
                here[(doc["i"], pair["c"])] = got
        out[name] = here
    return out


_BRIEF = {PAGE: "쪽", OWN_TEXT: "글", OWN_PART: "조각", CAP_PART: "캡",
          OTHER: "남"}


def _brief(got) -> str:
    """짝 하나의 꼴을 한 칸 글자로 — `뒤 0` · `앞 쪽 1` · `–`(잴 수 없음)."""
    if not got["ok"]:
        return "–"
    seen = collections.Counter(kind for kind, _ in got["between"])
    if not seen:
        return got["side"] + " 0"
    return got["side"] + " " + " ".join(
        "%s %d" % (_BRIEF[kind], seen[kind]) for kind in CLASSES
        if seen[kind])


def _all_pairs(data):
    return [(doc, pair) for doc in data["A"]["docs"]
            for pair in doc.get("pairs", ())]


def _sec_pairs(w, data, placed) -> None:
    """캡션과 대상의 붙음."""
    w("## 3. 캡션과 대상의 붙음 (카드 2)")
    w("")
    base = data["A"]["docs"]
    pairs = _all_pairs(data)
    lone = collections.Counter()
    for doc in base:
        for key, count in doc.get("lone", {}).items():
            lone[key] += count
    first = {}
    for doc in base:
        first.setdefault(doc["bytes"], doc["i"])
    w("### 3-1. 짝 (모든 사본이 같다 — §1)")
    w("")
    w("`caption_of` 짝 %d (문서 %d · 고유 바이트로는 짝 %d · 문서 %d) · "
      "짝이 아닌 캡션 %d"
      % (len(pairs), len({doc["path"] for doc, _ in pairs}),
         sum(1 for doc, _ in pairs if first[doc["bytes"]] == doc["i"]),
         len({doc["bytes"] for doc, _ in pairs}), sum(lone.values())))
    for key in sorted(lone):
        w("    %s  %d" % (key, lone[key]))
    w("")
    rows = []
    for kind, label in KINDS:
        mine = [(doc, pair) for doc, pair in pairs if pair["kind"] == kind]
        gap = [(doc, pair) for doc, pair in mine if pair["mid"]]
        tags = collections.Counter(tag for _, pair in gap
                                   for _, tag in pair["mid"])
        sides = []
        for front in (True, False):
            here = [doc for doc, pair in mine
                    if (pair["c0"] < pair["t0"]) == front]
            ours = sum(1 for doc in here
                       if doc["path"].startswith("00_test/"))
            sides.append("%d (%d · %d)" % (len(here), ours,
                                           len(here) - ours))
        rows.append((
            label, "%d · %d문서" % (len(mine),
                                  len({doc["path"] for doc, _ in mine})),
            sides[0], sides[1],
            "%d (%s)" % (len(gap), " · ".join(
                "%s×%d" % item for item in sorted(tags.items())) or "-"),
            sum(1 for _, pair in mine if not pair["level"]),
            " · ".join("%s×%d" % item for item in sorted(
                collections.Counter(pair["ttag"]
                                    for _, pair in mine).items()))))
    _table(w, ("캡션 갈래", "짝",
               "원문에서 캡션이 대상 앞 (00_test · 05_external)",
               "원문에서 캡션이 대상 뒤 (00_test · 05_external)",
               "원문에서 둘 사이에 노드가 있는 짝 (그 노드의 태그)",
               "`_arrange` 가 같은 레벨로 보지 않는 짝", "대상의 태그"), rows)
    odd = [(doc, pair, sorted(cap for kind, head, cap in doc["tree"]
                              if kind in ("table", "figure")
                              and head == pair["t"] and cap != pair["c"]
                              and not cap.startswith(pair["t"] + ".")))
           for doc, pair in pairs]
    odd = [one for one in odd if one[2]]
    w("짝의 대상이 머리인 IR₁ 묶음(표 · 그림)에 **다른** 캡션이 든 짝 %d (대상 "
      "표의 칸 안 캡션은 세지 않는다) — `materialize._pairs` 는 그 대상을 먼저 "
      "가리킨 캡션을, `tree._pair` 는 나중 캡션을 짝으로 삼는다" % len(odd))
    for doc, pair, others in odd:
        w("    %s  짝 %s → %s · 묶음에 든 캡션 %s"
          % (_short(doc["path"]), pair["c"], pair["t"], " ".join(others)))
    w("")

    w("### 3-2. 출력에서 캡션 줄이 놓인 쪽")
    w("")
    rows = []
    for kind, label in KINDS:
        for name, copy in COPIES:
            seen = collections.Counter()
            for doc, pair in pairs:
                if pair["kind"] != kind:
                    continue
                got = placed[name][(doc["i"], pair["c"])]
                seen[got["side"] if got["ok"] else "잴 수 없음"] += 1
            rows.append((label, copy, seen["앞"], seen["뒤"], seen["사이"],
                         seen["잴 수 없음"]))
    _table(w, ("캡션 갈래", "사본", "대상 앞", "대상 뒤", "대상 조각들 사이",
               "잴 수 없음"), rows)
    w("잴 수 없음의 까닭 (사본 · 까닭 · 짝):")
    for name, copy in COPIES:
        why = collections.Counter(got["why"] for got in placed[name].values()
                                  if not got["ok"])
        for reason, count in sorted(why.items()):
            w("    %s · %s · %d" % (copy, reason, count))
    cross = []
    for name, copy in COPIES:
        odd = 0
        for doc in data[name]["docs"]:
            for pair in doc.get("pairs", ()):
                got = placed[name][(doc["i"], pair["c"])]
                odd += got["ok"] and got["side"] != (
                    "앞" if pair["c1"] < pair["t1"] else "뒤")
        cross.append("%s %d" % (copy, odd))
    w("노드 열(`Result.nodes`)에서 캡션이 놓인 쪽과 잎 열에서 놓인 쪽이 다른 짝 — "
      + " · ".join(cross))
    w("")
    rows = []
    for name, copy in COPIES:
        live = [got for got in placed[name].values() if got["mid_live"]]
        rows.append((copy, len(live),
                     sum(1 for got in live if got["mid_kept"]),
                     sum(1 for got in live if not got["mid_kept"])))
    _table(w, ("사본", "원문에서 둘 사이에 있던 노드가 잎을 낸 짝",
               "그 잎이 출력에서도 둘 사이에 있다", "사이에 없다"), rows)

    w("### 3-3. 캡션 줄과 대상 사이에 낀 잎 — 0 개 · 1 개 이상 · 잴 수 없음")
    w("")
    rows = []
    for kind, label in KINDS:
        for name, copy in COPIES:
            zero = some = lost = 0
            docs = set()
            by = collections.Counter()
            for doc, pair in pairs:
                if pair["kind"] != kind:
                    continue
                got = placed[name][(doc["i"], pair["c"])]
                if not got["ok"]:
                    lost += 1
                elif not got["between"]:
                    zero += 1
                else:
                    some += 1
                    docs.add(doc["path"])
                    for one in {kind_ for kind_, _ in got["between"]}:
                        by[one] += 1
            rows.append([label, copy, zero + some + lost, zero,
                         "%d · %d문서" % (some, len(docs)), lost]
                        + [by[one] for one in CLASSES])
    _table(w, ["캡션 갈래", "사본", "짝", "0 개 (붙음)", "1 개 이상 (낌)",
               "잴 수 없음"] + ["낀 짝 가운데 %s" % one for one in CLASSES],
           rows)
    w("뒤 다섯 칸은 그 갈래의 잎이 하나라도 낀 짝의 수다 — 한 짝이 두 칸에 "
      "들 수 있다.")
    w("")

    w("### 3-4. 그림과 그 캡션 사이에 대상 문단의 글자가 끼는 자리 "
      "(`_anchor` 머리말의 Q4)")
    w("")
    paras = {(doc["i"], para["p"]): para for doc in base
             for para in doc.get("paras", ())}
    split = lead = 0
    for doc, pair in pairs:
        para = paras.get((doc["i"], pair["t"]))
        if pair["kind"] == "table" or para is None:
            continue
        via = para["via"] or ""
        if "T" in via and "P" in via:
            split += 1
            lead += para["attr"] == "after_text" and para["lead"] > 0
    figures = [(doc, pair) for doc, pair in pairs if pair["kind"] != "table"]
    w("그림 · 차트 짝 %d 가운데 대상 문단이 글자 줄과 그림 블록으로 나뉘어 나가는 "
      "짝 %d (A) · 그 가운데 `anchor = after_text` 이고 그림이 글자보다 앞에 "
      "놓인 짝 %d" % (len(figures), split, lead))
    w("")
    rows = []
    for name, copy in COPIES:
        zero = some = lost = 0
        docs = set()
        for doc, pair in figures:
            got = placed[name][(doc["i"], pair["c"])]
            if not got["ok"]:
                lost += 1
            elif any(kind == OWN_TEXT for kind, _ in got["between"]):
                some += 1
                docs.add(doc["path"])
            else:
                zero += 1
        rows.append((copy, len(figures), zero,
                     "%d · %d문서" % (some, len(docs)), lost))
    _table(w, ("사본", "그림 · 차트 짝", "대상의 글자 0 줄", "1 줄 이상",
               "잴 수 없음"), rows)

    w("### 3-5. 그림 줄의 alt")
    w("")
    hit = miss = 0
    for doc, pair in pairs:
        if pair["kind"] != "figure":
            continue
        leaves = _leaf_rows(data["A"]["dir"], doc["i"])
        lines = _read(data["A"]["dir"], "md", doc["i"], ".md").split("\n")
        found = [leaf for leaf in leaves if leaf["src"] == pair["t"]
                 and leaf["img"] and not leaf["depth"] and not leaf["blank"]]
        if not found:
            continue
        if any(lines[leaf["line0"] - 1].startswith("![" + pair["head"])
               for leaf in found):
            hit += 1
        else:
            miss += 1
    w("그림 캡션 짝 가운데 대상의 그림 줄이 맨 위 블록으로 나간 짝 %d — 그 줄이 "
      "`![` + 캡션 글자로 시작하는 짝 %d · 아닌 짝 %d (A). 캡션 글자를 그림의 "
      "alt 로 싣는 것은 `materialize._serve` 이고 순서와 무관하다."
      % (hit + miss, hit, miss))
    w("")

    w("### 3-6. 어느 사본에서든 낀 잎이 있거나 잴 수 없는 짝 — 전부")
    w("")
    w("칸은 `캡션이 놓인 쪽` + 낀 잎의 갈래와 수다 — 쪽 = 쪽 표지 · 글 = 대상의 "
      "글자 · 조각 = 대상의 조각 · 캡 = 캡션의 조각 · 남 = 남의 블록 · `–` = 잴 "
      "수 없음. 끝 칸은 남의 블록의 `종류(태그)` 다.")
    w("")
    rows = []
    for doc, pair in pairs:
        gots = [placed[name][(doc["i"], pair["c"])] for name, _ in COPIES]
        if all(got["ok"] and not got["between"] for got in gots):
            continue
        others = sorted({_block_name(leaf) for got in gots if got["ok"]
                         for kind, leaf in got["between"] if kind == OTHER})
        rows.append([_short(doc["path"]), pair["c"], dict(KINDS)[pair["kind"]],
                     "`%s`" % _cut(pair["head"])]
                    + [_brief(got) for got in gots]
                    + [" / ".join(others) or "-"])
    _table(w, ["문서", "캡션", "갈래", "캡션 머리"]
           + [copy for _, copy in COPIES] + ["남의 블록"], rows)
    mixed = sum(1 for doc, pair in pairs
                if _brief(placed["a2b"][(doc["i"], pair["c"])]) not in (
                    _brief(placed["a2"][(doc["i"], pair["c"])]),
                    _brief(placed["b"][(doc["i"], pair["c"])])))
    w("㉮-2 + ㉯ 에서 놓인 꼴이 ㉮-2 의 꼴도 ㉯ 의 꼴도 아닌 짝 %d" % mixed)
    w("")


def _after(got) -> str:
    """캡션 다음 잎(쪽 표지는 건너뛴다)의 갈래."""
    leaf = got["next_solid"]
    if leaf is None:
        return "문서 끝"
    if _tabular(leaf):
        return "다른 표"
    if leaf["tag"].startswith("caption"):
        return "다른 캡션"
    if leaf["kind"] == "Heading":
        return "제목"
    return "그 밖"


def _sec_below(w, data, placed) -> None:
    """표 아래에 남는 표 캡션."""
    w("## 4. 표 캡션이 표 아래에 남는 자리 (카드 3)")
    w("")
    base = data["A"]["docs"]
    pairs = [(doc, pair) for doc, pair in _all_pairs(data)
             if pair["kind"] == "table"]
    kinds = ("다른 표", "다른 캡션", "제목", "그 밖", "문서 끝")
    rows = []
    for name, copy in COPIES:
        below = [(doc, pair, placed[name][(doc["i"], pair["c"])])
                 for doc, pair in pairs]
        below = [one for one in below if one[2]["ok"]
                 and one[2]["side"] == "뒤"]
        after = collections.Counter(_after(got) for _, _, got in below)
        docs = {doc["path"] for doc, _, _ in below}
        rows.append([
            copy, "%d · %d문서" % (len(below), len(docs)),
            _distinct([doc for doc in base if doc["path"] in docs]),
            sum(1 for doc, _, _ in below
                if doc["path"].startswith("00_test/")),
            sum(1 for _, _, got in below
                if any(kind == PAGE for kind, _ in got["between"]))]
            + [after[kind] for kind in kinds])
    _table(w, ["사본", "표 아래에 남는 표 캡션", "그 문서의 고유 바이트",
               "그 가운데 00_test", "표와 캡션 사이에 쪽 표지가 낀 자리"]
           + ["캡션 다음이 %s" % kind for kind in kinds], rows)
    w("'캡션 다음' 은 캡션 줄 뒤의 첫 잎이다 — 쪽 표지는 건너뛴다. '다른 표' 는 "
      "맨 위의 GFM 표이거나 표 노드가 낸 줄(중첩 표 라벨)이다.")
    w("")
    for name, copy in COPIES[1:3]:
        w("### %s — 자리 전부" % copy)
        w("")
        rows = []
        for doc, pair in pairs:
            got = placed[name][(doc["i"], pair["c"])]
            if not got["ok"] or got["side"] != "뒤":
                continue
            was = placed["A"][(doc["i"], pair["c"])]
            rows.append((
                _short(doc["path"]), pair["c"], "`%s`" % _cut(pair["head"]),
                "%d" % len(pair["mid"]), _brief(was), _brief(got),
                got["lines"],
                _block_name(got["next"]) if got["next"] else "문서 끝",
                _after(got)))
        _table(w, ("문서", "캡션", "캡션 머리", "원문에서 표와 캡션 사이의 노드",
                   "A", copy, "표의 줄 수", "캡션 다음 잎",
                   "쪽 표지를 건너뛴 다음 잎의 갈래"), rows)
    w("'표의 줄 수' 는 캡션에 가장 가까운 대상 잎이 출력에서 차지하는 줄 수다 "
      "(GFM 표는 머리 행 · 정렬 행을 더한 수).")
    w("")


def _sec_split(w, data, placed) -> None:
    """캡션과 대상이 다른 덩이로 갈릴 수 있는 꼴 — 사본별 수."""
    w("## 5. 캡션과 대상이 갈릴 수 있는 꼴 — 사본별 수")
    w("")
    w("판정이 아니라 셈이다. 칸은 `짝 · 문서` 다. 표 = 표 캡션 짝, 그림 = 그림 · "
      "차트 캡션 짝.")
    w("")
    pairs = _all_pairs(data)
    names = (
        "표 — 캡션과 표 사이에 쪽 표지",
        "표 — 캡션과 표 사이에 제목 잎",
        "표 — 캡션 줄의 앞뒤(쪽 표지는 건너뛴다)가 모두 표",
        "표 — 표 아래 캡션 다음이 다른 표",
        "표 — 한 문서에 표 앞 캡션과 표 뒤 캡션이 함께 있다 (문서)",
        "그림 — 캡션과 그림 사이에 쪽 표지",
        "그림 — 캡션과 그림 사이에 제목 잎",
        "그림 — 캡션과 그림 사이에 남의 블록",
        "그림 — 캡션과 그림 사이에 대상 문단의 글자",
        "그림 — 한 문서에 그림 앞 캡션과 그림 뒤 캡션이 함께 있다 (문서)")
    cells = {name: [] for name in names}
    both_ways = []
    for name, copy in COPIES:
        seen = _Count()
        sides = {"표": collections.defaultdict(set),
                 "그림": collections.defaultdict(set)}
        for doc, pair in pairs:
            got = placed[name][(doc["i"], pair["c"])]
            if not got["ok"]:
                continue
            group = "표" if pair["kind"] == "table" else "그림"
            sides[group][doc["path"]].add(got["side"])
            between = {kind for kind, _ in got["between"]}
            heads = any(leaf["kind"] == "Heading"
                        for _, leaf in got["between"])
            if group == "표":
                if PAGE in between:
                    seen.add(names[0], doc["path"])
                if heads:
                    seen.add(names[1], doc["path"])
                if _tabular(got["prev_solid"]) and _tabular(got["next_solid"]):
                    seen.add(names[2], doc["path"])
                if got["side"] == "뒤" and _after(got) == "다른 표":
                    seen.add(names[3], doc["path"])
            else:
                if PAGE in between:
                    seen.add(names[5], doc["path"])
                if heads:
                    seen.add(names[6], doc["path"])
                if OTHER in between:
                    seen.add(names[7], doc["path"])
                if OWN_TEXT in between:
                    seen.add(names[8], doc["path"])
        for index, name_ in enumerate(names):
            if index in (4, 9):
                group = "표" if index == 4 else "그림"
                both = sorted(path for path, got in sides[group].items()
                              if {"앞", "뒤"} <= got)
                cells[name_].append("%d문서" % len(both))
                if both:
                    both_ways.append((copy, group, both))
            else:
                cells[name_].append(seen.cell(name_))
    _table(w, ["꼴"] + [copy for _, copy in COPIES],
           [[name] + cells[name] for name in names])
    w("'표' 인 이웃은 맨 위의 GFM 표(차트 캐시의 표도 그 꼴이다)이거나 표 노드가 "
      "낸 줄(중첩 표 라벨)이다.")
    w("")
    w("앞 캡션과 뒤 캡션이 함께 있는 문서 (사본 · 갈래 · 문서):")
    for copy, group, both in both_ways:
        w("    %s · %s · %s" % (copy, group,
                                " / ".join(_short(path) for path in both)))
    w("")


_PARTS = ("header", "footer", "footnotes", "endnotes", "comments")


def _rule(para) -> str:
    """그 문단을 낸 규칙 — `via` 와 컨테이너로 가른다."""
    if para["via"] is not None:
        return "ℓ 문단 함수(`lower.paragraph`)"
    if para["in"] in _PARTS:
        return "파트 — 내보내지 않는다"
    if para["in"] == "cell":
        return "표 칸 규칙(`lower._cell_text`)"
    return "ℓ 문단 함수 밖"


def _sec_float(w, data) -> None:
    """그림이 든 글자 문단과 ㉯ 가 바꾼 문단."""
    w("## 6. 그림이 든 글자 문단 — ㉯ 가 닿는 자리와 닿지 않는 자리")
    w("")
    base = data["A"]["docs"]
    after = {(doc["i"], para["p"]): para["via"] for doc in data["b"]["docs"]
             for para in doc.get("paras", ())}
    targets = {(doc["i"], pair["t"]) for doc, pair in _all_pairs(data)}
    rows = collections.defaultdict(lambda: {
        "n": 0, "docs": set(), "attr": 0, "lead": 0, "trail": 0, "bare": 0,
        "via": collections.Counter(), "moved": 0})
    moved = []
    guess = mixed = 0
    for doc in base:
        for para in doc.get("paras", ()):
            if not para["text"]:
                continue
            key = ("떠 있음" if para["anchored"] else "글 흐름 안",
                   _rule(para), para["tag"].split("/")[0] or "-")
            row = rows[key]
            row["n"] += 1
            row["docs"].add(doc["path"])
            row["attr"] += para["attr"] == "after_text"
            row["lead"] += para["lead"] > 0
            row["trail"] += para["lead"] == 0 and para["trail"] > 0
            row["bare"] += para["shots"] == 0
            row["via"][para["via"] if para["via"] is not None else "-"] += 1
            via = para["via"] or ""
            want = (para["attr"] == "after_text" and para["lead"] > 0
                    and "T" in via and "P" in via)
            guess += want
            mixed += (para["attr"] == "after_text" and para["lead"] > 0
                      and para["trail"] > 0)
            now = after[(doc["i"], para["p"])]
            if now != para["via"]:
                row["moved"] += 1
                moved.append((doc, para, now, want))
    table = []
    for key in sorted(rows):
        row = rows[key]
        table.append(list(key) + [
            "%d · %d문서" % (row["n"], len(row["docs"])), row["attr"],
            row["lead"], row["trail"], row["bare"],
            " ".join("%s×%d" % (name or "(없음)", count) for name, count
                     in sorted(row["via"].items())), row["moved"]])
    w("맨 위 인라인에 그림 · 차트 · 도형이 있고 글자도 있는 문단이다 (A). "
      "'떠 있음' 은 그 가운데 `wp:anchor` 로 선언된 것이 하나라도 있다는 뜻이고 "
      "(`ir0.Paragraph.anchored`), `lead ≥ 1` 은 미디어가 있는 그림이 첫 "
      "글자보다 앞에 놓였다는 뜻이다.")
    w("")
    _table(w, ("그림", "그 문단을 낸 규칙", "태그", "문단",
               "`anchor = after_text`", "lead ≥ 1",
               "lead = 0 ∧ trail ≥ 1", "미디어 없음",
               "A 의 블록 차례(`via`)", "㉯ 에서 차례가 바뀜"), table)
    w("`via` — `T` 글자 줄 · `P` 그림 · 차트 블록 · `I` 그림과 글자가 한 줄 · "
      "`-` 는 ℓ 문단 함수를 지나지 않음 · `(없음)` 은 낸 블록이 없음.")
    w("")
    docs = {doc["path"] for doc, _, _, _ in moved}
    w("㉯ 에서 블록 차례가 바뀐 문단 %d · %d문서 (고유 바이트 %d)"
      % (len(moved), len(docs),
         _distinct([doc for doc in base if doc["path"] in docs])))
    w("    `anchor = after_text` ∧ lead ≥ 1 ∧ 글자 줄과 그림 블록이 함께 나가는 "
      "문단(A) %d — 그 가운데 바뀐 문단 %d · 그 밖에서 바뀐 문단 %d"
      % (guess, sum(1 for one in moved if one[3]),
         sum(1 for one in moved if not one[3])))
    w("    그림이 글자의 앞과 뒤에 모두 놓인 `after_text` 문단 %d — 그림마다 "
      "가르는 읽기와 문단 통째로 가르는 읽기가 갈리는 자리다" % mixed)
    w("    앞으로 간 그림 가운데 떠 있지 않은 것이 있는 문단 %d (미디어 없는 "
      "떠 있는 도형 뒤의 글 흐름 안 그림)"
      % sum(1 for _, para, _, _ in moved if para["lead_inline"]))
    w("    캡션 짝의 대상인 문단 %d"
      % sum(1 for doc, para, _, _ in moved
            if (doc["i"], para["p"]) in targets))
    shapes = collections.Counter(
        (para["tag"], para["in"], "%s → %s" % (para["via"], now))
        for _, para, now, _ in moved)
    for (tag, place, change), count in sorted(shapes.items()):
        w("    %-20s %-6s %-14s %d" % (tag, place, change, count))
    w("")
    w("바뀐 문단의 인라인 꼴 (꼴 · 문단):")
    for shape, count in sorted(collections.Counter(
            para["shape"] if len(para["shape"]) <= 24
            else para["shape"][:24] + " …"
            for _, para, _, _ in moved).items()):
        w("    %-28s %d" % (shape, count))
    w("")
    roles = [row for key, row in rows.items() if key[0] == "떠 있음"
             and key[2] in ("heading", "title", "caption", "quote")]
    w("곁 셈 — 떠 있는 그림이 든 글자 문단 가운데 태그가 제목 · 캡션 · 인용인 "
      "문단 %d · 그 가운데 `anchor = after_text` 가 실린 문단 %d (㉯ 는 그 "
      "속성을 읽는 자리만 바꿨다)"
      % (sum(row["n"] for row in roles), sum(row["attr"] for row in roles)))
    first = other = deep = 0
    for doc in base:
        late = [para for para in doc.get("paras", ())
                if para["text"] and not para["anchored"]
                and para["via"] == "I" and para["lead"] == 0]
        if not late:
            continue
        leaves = _leaf_rows(data["A"]["dir"], doc["i"])
        lines = _read(data["A"]["dir"], "md", doc["i"], ".md").split("\n")
        for para in late:
            found = [leaf for leaf in leaves if leaf["src"] == para["p"]
                     and leaf["img"] and not leaf["blank"]]
            if not found or found[0]["depth"]:
                deep += 1
            elif lines[found[0]["line0"] - 1].startswith("!["):
                first += 1
            else:
                other += 1
    w("곁 셈 — 글 흐름 안 그림이 글자 **뒤**에 놓였고 그림과 글자가 한 줄로 "
      "나가는 문단(`I` · lead = 0) %d — 그 출력 줄이 그림으로 시작 %d · 아님 "
      "%d · 맨 위 블록이 아니어서(목록 · 인용 · 행 한 줄 안) 줄을 짚지 못함 "
      "%d (A)"
      % (first + other + deep, first, other, deep))
    w("")


def _sec_harness(w, work: str) -> None:
    w("## 7. 하네스 네 문서 (카드 4 — 사본 안에서 · 케이스마다 새 출력 자리로 "
      "단독 실행)")
    w("")
    got = {name: _harness(os.path.join(work, "harness", name))
           for name, _ in COPIES}
    if not got["A"]:
        w("재지 않았다.")
        w("")
        return
    marks = {}
    for name, _ in COPIES:
        path = os.path.join(work, "checks", name, "golden.out")
        marks[name] = _parse_golden(path) if os.path.exists(path) else ({}, "")
    for case in CASES:
        rows = []
        for name, copy in COPIES:
            one = got[name].get(case)
            if one is None:
                rows.append((copy,) + ("-",) * 9)
                continue
            gold = marks[name][0].get(case, {})
            rows.append((copy, one["overall"], one["three"],
                         one["structure"], one["block"], one["text"],
                         one["assets"], one["features"],
                         gold.get("path", "-"), gold.get("ratio", "-")))
        w("### %s" % case)
        w("")
        _table(w, ("사본", "종합", "3층", "구조", "블록", "텍스트", "이미지",
                   "기능 항목", "절 경로 (`golden.py`)",
                   "유사도 (`golden.py`)"), rows)
        flipped = False
        for name, copy in COPIES[1:]:
            if case not in got[name] or case not in got["A"]:
                continue
            was, now = got["A"][case]["status"], got[name][case]["status"]
            flips = ["%s %s → %s" % (fid, was[fid], now.get(fid))
                     for fid in sorted(was) if now.get(fid) != was[fid]]
            if flips:
                flipped = True
                w("%s — 기능 항목이 바뀐 것: %s" % (copy, " · ".join(flips)))
        if flipped:
            w("")
    for name, copy in COPIES:
        w("%s `golden.py` 끝 줄: %s" % (copy, marks[name][1] or "-"))
    w("")
    w("`golden.py` 의 차이 분류 가운데 A 에 없는 줄 (케이스 · 분류 · 줄 수 · 머리 — "
      "그 줄이 나온 사본):")
    base = marks["A"][0]
    fresh = collections.defaultdict(list)
    for name, copy in COPIES[1:]:
        for case in CASES:
            old = set(base.get(case, {}).get("rows", ()))
            for row in marks[name][0].get(case, {}).get("rows", ()):
                if row not in old:
                    fresh[(case,) + tuple(row)].append(copy)
    for (case, kind, count, text), copies in sorted(fresh.items()):
        w("    %s  %s %s줄  %s — %s"
          % (case, kind, count,
             _cut(text) if kind == "결함" else _cut(text, 40),
             " · ".join(copies)))
    w("")


def _line_kind(line: str) -> str:
    """출력 줄의 꼴."""
    if not line.strip():
        return "빈 줄"
    if _MARK.match(line):
        return "쪽 표지 줄"
    if line.startswith("!["):
        return "그림 줄"
    if line.startswith("|"):
        return "표 줄"
    if line.startswith("**") and line.endswith("**"):
        return "굵은 줄(표 캡션 꼴)"
    if line.startswith("*") and line.endswith("*"):
        return "기울인 줄(그림 캡션 꼴)"
    return "글자 줄"


def _sec_golden(w, diffs) -> None:
    w("## 8. 골든 네 문서의 출력에서 달라지는 줄 (카드 5 — A → 변형)")
    w("")
    w("토막은 `difflib` 가 맞춘 한쪽에만 있는 줄 묶음이다. 빈 줄은 세되 적지 "
      "않는다. 줄 글자는 머리 %d 글자까지만 적는다." % HEAD)
    w("")
    for name, copy in COPIES[1:]:
        for case in CASES:
            one = next((item for item in diffs[name]
                        if item["doc"]["path"] == "00_test/%s.docx" % case),
                       None)
            if one is None:
                w("%s · %s — 바뀐 줄 0" % (copy, case))
                continue
            gone = collections.Counter(
                _line_kind(line) for _, old, _, _ in one["hunks"]
                for line in old)
            came = collections.Counter(
                _line_kind(line) for _, _, _, new in one["hunks"]
                for line in new)
            w("%s · %s — 지운 줄 %d · 더한 줄 %d · 토막 %d · 줄 다중집합 %s · "
              "낱말 다중집합 %s"
              % (copy, case, one["removed"], one["added"], len(one["hunks"]),
                 "같다" if one["lines"] else "다르다",
                 "같다" if one["words"] else "다르다"))
            w("    지운 줄의 꼴: %s"
              % (" · ".join("%s %d" % item for item in sorted(gone.items()))
                 or "-"))
            w("    더한 줄의 꼴: %s"
              % (" · ".join("%s %d" % item for item in sorted(came.items()))
                 or "-"))
            for at_a, old, at_b, new in one["hunks"]:
                for offset, line in enumerate(old):
                    if line.strip():
                        w("        - A %4d  %s" % (at_a + offset + 1,
                                                    _cut(line)))
                for offset, line in enumerate(new):
                    if line.strip():
                        w("        + 변형 %4d  %s" % (at_b + offset + 1,
                                                       _cut(line)))
        w("")


_SECONDS = re.compile(r"\b\d+\.\d+s\b")
# `golden.py` 의 결함 줄 — 뒤가 문서 글자다
_FLAW = re.compile(r"^(\s*결함\s+\d+줄\s+)(.*)$")


def _steady(lines, roots):
    """검사기 출력에서 실행마다 다른 것 — 사본의 자리 · 걸린 시간 — 을 지운다."""
    out = []
    for line in lines:
        for root in roots:
            line = line.replace(root, "<사본>")
        out.append(_SECONDS.sub("#s", line))
    return out


def _sec_checks(w, work: str) -> None:
    w("## 9. 검사기 28종 (카드 6 — 사본 안에서 · `00_test` 와 `08_output` 은 "
      "동결 사본)")
    w("")
    rcs, outs = {}, {}
    for name, _ in COPIES:
        folder = os.path.join(work, name)
        roots = sorted({os.path.realpath(folder), os.path.abspath(folder)},
                       key=len, reverse=True)
        for check in CHECKS:
            stem = os.path.join(work, "checks", name, check)
            if not os.path.exists(stem + ".rc"):
                continue
            with open(stem + ".rc", encoding="utf-8") as handle:
                rcs[(name, check)] = handle.read().strip()
            with open(stem + ".out", encoding="utf-8",
                      errors="replace") as handle:
                outs[(name, check)] = _steady(handle.read().split("\n"),
                                              roots)
    if not rcs:
        w("재지 않았다.")
        w("")
        return
    rows = []
    for name, copy in COPIES:
        red = [check for check in CHECKS if rcs.get((name, check)) != "0"]
        quiet = [check for check in CHECKS
                 if name != "A" and rcs.get((name, check)) == "0"
                 and outs.get((name, check)) != outs.get(("A", check))]
        rows.append((copy, sum(1 for check in CHECKS
                               if rcs.get((name, check)) == "0"),
                     len(red), " · ".join(
                         "%s(rc %s)" % (check, rcs.get((name, check), "없음"))
                         for check in red) or "-",
                     " · ".join(quiet) or "-"))
    _table(w, ("사본", "초록(rc 0)", "빨강", "빨간 검사기",
               "rc 0 인데 출력이 A 와 다른 검사기"), rows)
    w("출력은 사본의 자리와 걸린 시간(`N.NNs`)을 지우고 견줬다. A 에서도 빨간 "
      "`output` 은 `08_output/md/` 에 어느 문서의 산출물도 아닌 파일이 있어서다 "
      "(아래 A 의 줄).")
    w("")
    for name, copy in COPIES:
        for check in CHECKS:
            lines = outs.get((name, check))
            if lines is None:
                continue
            if name == "A":
                if rcs.get((name, check)) == "0":
                    continue
                fresh = [line for line in lines if line.strip()][-1:]
                stray = sum(1 for line in lines
                            if line.endswith("는 어느 문서의 산출물도 아니다"))
                w("%s · %s (rc %s) — 끝 줄 `%s` · '어느 문서의 산출물도 아니다' "
                  "%d줄" % (copy, check, rcs.get((name, check)),
                            fresh[0].strip() if fresh else "", stray))
                continue
            if lines == outs.get(("A", check)):
                continue
            old = collections.Counter(outs.get(("A", check), ()))
            fresh = []
            for line in lines:
                if old[line] > 0:
                    old[line] -= 1
                elif line.strip():
                    fresh.append(line)
            w("%s · %s (rc %s) — A 의 출력에 없는 줄 %d%s"
              % (copy, check, rcs.get((name, check)), len(fresh),
                 "" if len(fresh) <= 6 else " · 앞 6줄만 적는다"))
            for line in fresh[:6]:
                found = _FLAW.match(line)
                if found:
                    line = found.group(1) + _cut(found.group(2))
                w("    " + _cut(line.strip(), 118))
    w("")


def _sec_repeat(w, work: str, data) -> None:
    w("## 10. 결정성 · 사본과 작업 트리 · 변형이 실제로 들어갔는가")
    w("")
    base = data["A"]["docs"]
    again = os.path.join(work, "again", "A")
    if os.path.exists(os.path.join(again, "docs.jsonl")):
        meta, docs = _load(again)
        same = sum(1 for a, b in zip(base, docs)
                   if a.get("sha") == b.get("sha")
                   and a.get("media") == b.get("media"))
        w("A 를 한 번 더 돈 dump (03_src %s) — 출력 · 미디어 해시가 같은 문서 "
          "%d / %d" % (meta["tree"], same, len(base)))
    for name, label in (("A", "사본 A"), ("wt", "작업 트리"),
                        ("a2", "사본 ㉮-2")):
        path = os.path.join(work, "hashes", name + ".txt")
        if not os.path.exists(path):
            continue
        theirs = _hashes(path)
        ours = _ours(data["a2" if name == "a2" else "A"]["docs"])
        w("`convert_hashes.py` 를 %s 의 제품으로 따로 돈 변환(문서 %d)과 dump "
          "%s 의 (이름, 출력 해시, 미디어 해시): %s"
          % (label, sum(theirs.values()), "㉮-2" if name == "a2" else "A",
             "같다" if theirs == ours else "**다르다** — 한쪽에만 %d"
             % sum(((theirs - ours) + (ours - theirs)).values())))
    hit = total = 0
    for name, _ in COPIES:
        by = {doc["path"]: doc for doc in data[name]["docs"]}
        for case in CASES:
            path = os.path.join(work, "harness", name, case, "word2md",
                                case + ".md")
            if not os.path.exists(path):
                continue
            total += 1
            with open(path, "rb") as handle:
                digest = hashlib.sha256(handle.read()).hexdigest()
            hit += digest == by["00_test/%s.docx" % case]["sha"]
    if total:
        w("하네스가 사본 안에서 낸 `.md` 와 그 사본의 dump 출력이 같은 것 "
          "%d / %d (사본 × 케이스)" % (hit, total))
    plain = os.path.join(work, "checks", "A", "output.out")
    for name, copy in COPIES[1:]:
        path = os.path.join(work, "checks", name, "output.out")
        if not os.path.exists(path) or not os.path.exists(plain):
            continue
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        with open(plain, encoding="utf-8") as handle:
            old = set(handle.read().split("\n"))
        stale = set()
        for line in text.split("\n"):
            found = re.match(
                r"^\s+md/([^/]+)/\1\.md 가 지금 코드의 출력과 다르다$", line)
            if found and line not in old:
                stale.add(found.group(1))
        ours = {os.path.basename(a["path"])[:-len(".docx")]
                for a, b in zip(base, data[name]["docs"])
                if a["sha"] != b["sha"] and a["path"].startswith("00_test/")}
        w("%s — `output` 검사기가 A 와 달리 낡았다고 한 `.md` %d · dump 에서 "
          "출력이 바뀐 00_test 문서 %d · 두 집합이 %s"
          % (copy, len(stale), len(ours),
             "같다" if stale == ours else "**다르다**"))
    w("")


def _sec_list(w, data, diffs) -> None:
    w("## 11. 바뀐 문서 목록")
    w("")
    w("문서 · 지운 줄 / 더한 줄 · 낱말 다중집합 · 짝 수 · ㉯ 에서 블록 차례가 "
      "바뀐 문단 수")
    w("")
    moved = collections.Counter(doc["i"] for doc, _ in _via_moved(data, "b"))
    for name, copy in COPIES[1:]:
        w("### %s (%d)" % (copy, len(diffs[name])))
        w("")
        for one in diffs[name]:
            doc = one["doc"]
            w("    %s  %d / %d  %s  짝 %d  문단 %d"
              % (_short(doc["path"]), one["removed"], one["added"],
                 "같다" if one["words"] else
                 ("쪽 표지 줄만 다르다" if one["bare"] else "**다르다**"),
                 len(doc.get("pairs", ())), moved[doc["i"]]))
        w("")


_REDO = """\
## 12. 다시 내는 법

`<W>` 는 저장소 밖의 빈 작업 디렉터리, `<C>` 는 기준 커밋이다. 목록은
`find 05_external/data 00_test -name '*.docx' ! -name '~$*' | LC_ALL=C sort`
에서 `00_test/자동번호_시험문서.docx` 를 뺀 것이다 (`<W>/paths.txt`).

    # 사본 다섯 — 03_src · 04_check 만 꺼내고 변형을 넣는다
    for v in A a1 a2 b a2b; do
      mkdir -p <W>/$v && git archive <C> 03_src 04_check | tar -x -C <W>/$v
      [ $v = A ] && continue
      python3 -I -B 05_external/tools/q152_order.py patch $v <W>/$v/03_src
      (cd <W> && diff -u -r A/03_src $v/03_src > patch/$v.diff)
    done
    # dump — --tree 는 `patch` 가 찍은 해시 (A 는 `git rev-parse <C>:03_src`)
    python3 -I -B 05_external/tools/q152_order.py dump --src <W>/$v/03_src \\
        --tree <해시> <W>/paths.txt <W>/dump/$v        # again/A 도 같은 명령
    # 하네스 · 검사기는 사본 안에서 — 사본에 AGENTS.md 를 복사하고 05_external ·
    # 02_docs · harness 는 작업 트리로, 00_test · 08_output 은 **동결 사본**으로
    # 심링크한다 (다른 작업자가 작업 트리의 00_test 에 문서를 넣는 중이었다).
    # 동결 사본은 `cp -R` 로 뜬 뒤 <C> 가 추적하지 않는 파일을 지우고 남은 파일의
    # blob 해시를 `git ls-tree -r <C> 00_test` 와 맞춘 것이다 (08_output 은
    # external/ 을 뺀 그 시각의 작업 트리)
    (cd <W>/$v && python3 -m harness -c <케이스> -e word2md --no-color \\
        --out <W>/harness/$v/<케이스>)
    (cd <W>/$v && PYTHONPATH=03_src python3 04_check/<검사기>.py \\
        > <W>/checks/$v/<검사기>.out 2>&1; echo $? > <W>/checks/$v/<검사기>.rc)
    # 사본과 작업 트리 — 도구가 제 자리에서 03_src 를 찾으므로 사본 안에서 돌리면
    # 사본의 제품을, 저장소에서 돌리면 작업 트리의 제품을 읽는다
    (cd <W>/A && tr '\\n' '\\0' < <W>/paths.txt | xargs -0 python3 \\
        05_external/tools/convert_hashes.py <W>/hashes/A.txt)      # a2 · wt 도
    python3 -I -B 05_external/tools/q152_order.py report <W> \\
        05_external/results/Q152_report.txt
"""


def report(argv) -> int:
    """작업 디렉터리의 dump · 하네스 · 검사기 출력을 견주어 결과를 쓴다."""
    if len(argv) != 4:
        raise SystemExit(USAGE)
    work, out = argv[2], argv[3]
    data = _copies(work)
    lines: list = []
    w = lines.append
    base = data["A"]
    w("# Q-152 — 순서: 캡션을 옮기지 않을 때 · 떠 있는 그림의 자리를 바꿀 때 "
      "바뀌는 것 (측정 전용)")
    w("")
    commit = os.path.join(work, "base.txt")
    if os.path.exists(commit):
        with open(commit, encoding="utf-8") as handle:
            w("기준 커밋 %s (`git rev-parse <커밋>:03_src` 가 아래 기준의 묶음 "
              "해시와 같은지는 사본을 뜰 때 확인했다)" % handle.read().strip())
    w("사본의 03_src 묶음 해시 — `git archive` 로 꺼낸 뒤 §0 의 수정만 넣었다")
    for name, copy in COPIES:
        w("    %-10s %s" % (copy, data[name]["meta"]["tree"]))
    w("목록 — 경로 %d (00_test %d · 05_external %d) · 지문 %s · 고유 바이트 %d"
      % (base["meta"]["paths"],
         sum(1 for doc in base["docs"] if doc["path"].startswith("00_test/")),
         sum(1 for doc in base["docs"]
             if doc["path"].startswith("05_external/")),
         base["meta"]["print"], _distinct(base["docs"])))
    w("변환 실패 — " + " · ".join(
        "%s %d" % (copy, data[name]["meta"]["failed"])
        for name, copy in COPIES))
    w("블록을 하나씩 찍어 이은 글이 출력과 다른 문서 — " + " · ".join(
        "%s %d" % (copy, data[name]["meta"]["unbuilt"])
        for name, copy in COPIES))
    w("도구 05_external/tools/q152_order.py — 칸의 뜻과 세는 법은 그 머리말. "
      "수는 모두 **경로** 기준이다")
    w("")
    _sec_patches(w, work)
    _sec_links(w, data)
    diffs = _sec_docs(w, data)
    placed = _placed(data)
    _sec_pairs(w, data, placed)
    _sec_below(w, data, placed)
    _sec_split(w, data, placed)
    _sec_float(w, data)
    _sec_harness(w, work)
    _sec_golden(w, diffs)
    _sec_checks(w, work)
    _sec_repeat(w, work, data)
    _sec_list(w, data, diffs)
    lines.extend(_REDO.rstrip("\n").split("\n"))
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines).rstrip("\n") + "\n")
    print("결과 %d줄 → %s" % (len(lines), out))
    return 0


def main(argv) -> int:
    if len(argv) < 2 or argv[1] not in ("patch", "dump", "report"):
        raise SystemExit(USAGE)
    if argv[1] == "patch":
        return patch(argv)
    if argv[1] == "dump":
        return dump(argv)
    return report(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
