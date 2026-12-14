# -*- coding: utf-8 -*-
"""Q-51 — Q-50 뒤 남는 글자 보존(I8) 어긋남을 가른다. 측정 전용.

    python3 -I -B 05_external/tools/q51_i8split.py --root <git archive 사본> \\
        --src-tree <03_src 묶음 해시> --check-tree <04_check 묶음 해시> \\
        <경로 목록 파일> <결과 .txt>

제품과 검사기를 바꾸지 않는다. 끝값은 언제나 0 이다 — 판정은 결과 파일에 쓴다.

## 사본을 읽는다

`--root` 는 `git archive <커밋> 03_src 04_check` 를 푼 자리다. 두 묶음의 해시를
git 의 tree 객체 규칙으로 다시 세어 `--src-tree` · `--check-tree` 와 견주고,
다르면 멈춘다 — 작업 트리를 겨눠도 해시가 같으면 같은 바이트를 읽는 것이다.
`sys.path` 는 import 보다 먼저 `sys.argv` 에서 꺼내 넣는다. 결과에는 해시를
적고 자리는 적지 않는다. 목록의 상대 경로는 이 저장소 뿌리에서 연다.

## 셈은 `04_check/emitted.py` 의 것 그대로다

잎(`_leaves`) · 비교용 글(`_page` · `_marked`) · 잃은 잎(`_lost`) · 없음과
차례(`_split`)를 사본의 검사기에서 부른다 — 여기에 다시 쓰지 않는다.

## 잃은 잎을 가르는 시험 — **그 기제를 끄면 잎이 찾아지는가**

글자 모양이나 문서 이름으로 가르지 않는다. 잃은 잎마다 아래 시험을 차례로
해 보고 처음 맞는 갈래 하나에 넣는다. 시험마다 끄는 것은 하나뿐이다.

    링크 주소 · 짝 없는 괄호   E 가 낸 링크 가운데 주소에 짝 없는 괄호가 있는
                              것만 IR₂ 자리로 글자만 남기면 찾아진다.
                              CommonMark 도 그 `)` 에서 주소를 닫으므로 나머지
                              주소가 본문 글자로 읽힌다 → 제품
    링크 주소 · 그 밖          모든 링크를 IR₂ 자리로 글자만 남겨야 찾아진다 —
                              검사기의 `_LINK` 가 E 의 링크를 못 읽는다 → 계측기
    예약 각주                  잎이 `w:type` 이 separator · continuationSeparator
                              · continuationNotice 인 각주 · 미주 안에 있다 —
                              Word 의 조판 글이고 어디서도 참조되지 않는다 →
                              계측기(분모). 결정이 이 글을 말하지 않는다
    중첩 링크 글자              잎의 IR₀ 문단 글을 링크 · `Sdt` 안까지 다 세어
                              다시 만들고, 링크를 IR₂ 자리로 글자만 남긴 글에서
                              찾아진다 — `ir0.text_of(Hyperlink)` 가 직속 런만
                              세서 잎이 짧다(분모). 링크 안 링크면 출력의 꼴도
                              GFM 이 못 담는다(제품 꼴)
    가르지 못함                 위에서 찾아지지 않는다 — 줄을 찍는다

정책(의도한 손실 — D-140 머리말 · 꼬리말 · 메모)은 검사기가 이미 분모에서
뺀다. 남는 어긋남에서 정책 갈래가 나오면 이 시험표에 더해야 한다.

## 세는 갈래 — AGENTS.md §6.6

잎마다 비교용 글 안의 **출현 횟수**(`str.count` — 겹치지 않게)를 0번 · 1번 ·
2번 이상으로 같은 표에 찍는다. 출현 횟수는 차례를 보지 않는 부분 문자열
셈이라 짧은 잎은 우연히 여러 번 나온다 — 2번 이상 칸 옆에 **원문 잎 글을
이은 글에서도 그만큼 나오는 것**을 따로 찍어 그 몫을 가린다. 2번 이상은
중복 판정이 아니다 (F-48 — I8 은 중복에 눈이 없고 이 셈도 그것을 고치지
않는다). 0번은 I8 의 없음과 같은 셈이다.

## 곁 셈 — 갈래의 기제가 코퍼스 어디까지 닿는가

    예약 각주 · 미주           글이 있는 예약 노트를 가진 문서 · 그 가운데
                              본문이 각주를 쓰는 문서 · 출력의 첫 각주 번호가
                              1 이 아닌 문서 (보이는 번호를 먹는가)
    링크                       E 가 낸 링크 · 주소에 짝 없는 괄호 · 짝 있는
                              괄호 · 링크 안 링크 (IR₂ 노드로 센다)
    중첩 링크 글자              IR₀ 문단 가운데 링크 · `Sdt` 를 다 센 글이
                              `text` 보다 긴 문단
"""

from __future__ import annotations

import collections
import hashlib
import importlib.util
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
USAGE = ("사용법: q51_i8split.py --root <사본> --src-tree <해시> "
         "--check-tree <해시> <경로 목록 파일> <결과 .txt>")
OPTIONS = ("--root", "--src-tree", "--check-tree")


def _take(argv):
    opts, rest, index = {}, [], 0
    while index < len(argv):
        if argv[index] in OPTIONS and index + 1 < len(argv):
            opts[argv[index]] = argv[index + 1]
            index += 2
            continue
        rest.append(argv[index])
        index += 1
    return opts, rest


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q59b_d.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라 뺀다.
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


def _checked(path: str, want: str, what: str) -> str:
    got = tree_hash(path)
    if not got.startswith(want):
        raise SystemExit("%s 의 묶음 해시가 %s 다 (기대 %s)" % (what, got, want))
    return got


_OPTS, _REST = _take(sys.argv[1:])
if any(name not in _OPTS for name in OPTIONS) or len(_REST) != 2:
    raise SystemExit(USAGE)
ROOT = os.path.realpath(_OPTS["--root"])
SRC_HASH = _checked(os.path.join(ROOT, "03_src"), _OPTS["--src-tree"],
                    "03_src")
CHECK_HASH = _checked(os.path.join(ROOT, "04_check"), _OPTS["--check-tree"],
                      "04_check")
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, ir0, ir2, parse                    # noqa: E402
from word2md.dla import walk                                 # noqa: E402

if not os.path.realpath(parse.__file__).startswith(
        os.path.join(ROOT, "03_src") + os.sep):
    raise SystemExit("word2md 가 사본 밖에서 왔다: %s" % parse.__file__)


def _load_emitted():
    spec = importlib.util.spec_from_file_location(
        "q51_emitted", os.path.join(ROOT, "04_check", "emitted.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


EM = _load_emitted()

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
RESERVED = ("separator", "continuationSeparator", "continuationNotice")
NOTE_TAGS = {"footnotes": "footnote", "endnotes": "endnote"}

# 링크 표 — 이 도구가 E 의 링크 규칙에 다는 것 (검사기의 표와 겹치지 않는다)
_LINK_A = chr(0xFDE0)          # 링크 하나의 시작
_LINK_M = chr(0xFDE1)          # 링크 글자의 끝 — 그 뒤가 `](주소)`
_LINK_Z = chr(0xFDE2)          # 링크 하나의 끝
_LINK_BAD = chr(0xFDE3)        # 주소에 짝 없는 괄호가 있는 링크의 시작
_LINKS = (_LINK_A, _LINK_M, _LINK_Z, _LINK_BAD)
# 안쪽 링크부터 — 글자 안에 다른 링크의 시작이 없는 것
_INNER = {start: re.compile("%s\\[([^%s%s]*?)%s\\]\\((.*?)\\)%s"
                            % (start, _LINK_A, _LINK_BAD, _LINK_M, _LINK_Z),
                            re.S)
          for start in (_LINK_A, _LINK_BAD)}


def _balanced(url: str) -> bool:
    """주소의 괄호가 짝을 이루는가 — 닫는 괄호가 여는 것보다 먼저 오지 않는다."""
    depth = 0
    for char in url:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def _linked(run):
    """`run()` 을 E 의 링크 규칙에 표를 달고 부른다 — `(값, 링크 셈)`.

    원래 규칙이 낸 `[글자](주소)` 의 바깥과 글자 끝에 표만 더한다. 주소에 짝
    없는 괄호가 있으면 시작 표가 다르다.
    """
    plain = emit._INLINE[ir2.Link]
    tally = collections.Counter()

    def marked(node, cell):
        text = emit._inlines(node.inlines, cell)
        made = plain(node, cell)
        if made != "[%s](%s)" % (text, node.url):
            raise SystemExit("E 의 링크 꼴이 `[글자](주소)` 가 아니다: %r" % made)
        tally["링크"] += 1
        if any(isinstance(item, ir2.Link) for item in node.inlines):
            tally["링크 안 링크"] += 1
        good = _balanced(node.url)
        if "(" in node.url or ")" in node.url:
            tally["주소에 괄호 · 짝 있음" if good else "주소에 괄호 · 짝 없음"] += 1
        return "%s[%s%s](%s)%s" % (_LINK_A if good else _LINK_BAD, text,
                                   _LINK_M, node.url, _LINK_Z)

    emit._INLINE[ir2.Link] = marked
    try:
        return run(), tally
    finally:
        emit._INLINE[ir2.Link] = plain


def _unlink(text: str, starts) -> str:
    """`starts` 로 시작하는 링크를 글자만 남기고, 나머지 링크 표는 지운다."""
    for start in starts:
        while True:
            text, count = _INNER[start].subn(r"\1", text)
            if not count:
                break
    for mark in _LINKS:
        text = text.replace(mark, "")
    return text


def _found(leaves, page):
    """`_lost` 와 같은 셈으로 찾지 못한 잎의 경로 집합."""
    return {path for path, _ in EM._lost(leaves, page)}


def _page_of(marked: str) -> str:
    """수식 · 인용 표가 달린 글의 비교용 글 — 그 글이 낸 출력과 견주어 만든다.

    링크를 글자만 남긴 글은 실제 출력과 다르므로, 표를 지운 그 글 자신을
    출력으로 넘긴다. 표를 지우는 규칙은 검사기의 표 글자를 그대로 쓴다.
    """
    shown = (marked.replace(EM._QUOTE, "> ").replace(EM._MATH_OPEN, "")
             .replace(EM._MATH_CLOSE, ""))
    return EM._page(shown, marked)


def _deep_text(items) -> str:
    """인라인 글을 링크 · `Sdt` 안까지 다 센다 — `ir0.text_of` 와 다른 자리."""
    out = []
    for item in items:
        if isinstance(item, ir0.Run):
            out.append(item.text)
        elif isinstance(item, ir0.Hyperlink):
            out.append(_deep_text(item.children))
        elif isinstance(item, ir0.Sdt):
            for block in item.blocks:
                if isinstance(block, ir0.Paragraph):
                    out.append(_deep_text(block.inlines))
    return "".join(out)


def _reserved_notes(src: str):
    """`(파트 이름, w:id) → w:type` — 예약 노트만. 원문 XML 에서 읽는다."""
    out = {}
    with zipfile.ZipFile(src) as handle:
        names = set(handle.namelist())
        for name in sorted(names):
            stem = name.rsplit("/", 1)[-1]
            kind = next((key for key in NOTE_TAGS
                         if stem.startswith(key) and stem.endswith(".xml")),
                        None)
            if kind is None:
                continue
            root = ET.fromstring(handle.read(name))
            for note in root.iter(W + NOTE_TAGS[kind]):
                kind_value = note.get(W + "type", "")
                if kind_value in RESERVED:
                    text = "".join(t.text or "" for t in note.iter(W + "t"))
                    out[(name, note.get(W + "id", ""))] = (kind_value,
                                                           text.strip())
    return out


def _note_of(doc, path: str):
    """잎 경로 → `(파트 이름, 노트 w:id)` — 노트 파트 안의 잎일 때만."""
    head, _, rest = path.partition("[")
    part = next((one for one in doc.parts if one.name == head), None)
    if part is None or part.kind not in NOTE_TAGS:
        return None
    index = int(rest.split("]", 1)[0])
    seen = 0
    for note in part.notes:
        if index < seen + len(note.blocks):
            return head, note.ident
        seen += len(note.blocks)
    return None


def _first_label(markdown: str):
    found = re.findall(r"\[\^(\d+)\](?!:)", markdown)
    return min(int(x) for x in found) if found else None


def measure(src: str):
    """문서 하나 — 잎 셈 · 잃은 잎과 갈래 · 곁 셈."""
    markdown, _ = EM.convert(src)
    # 같은 출력을 수식 · 인용 표와 링크 표를 함께 달고 다시 찍는다. 링크 표를
    # 지운 글이 검사기의 표 글이고, `_page` 가 그것을 출력과 견준다
    both, links = _linked(lambda: EM._marked(lambda: EM.convert(src))[0])
    page = EM._page(markdown, _unlink(both, ()))
    doc, _, _, leaves = EM._leaves(parse.parse(src))
    lost = EM._lost(leaves, page)
    absent, moved = EM._split(lost, page)
    absent_paths = {path for path, _ in absent}
    source = "".join(body for _, _, body in leaves)
    counts = collections.Counter()
    for _, _, body in leaves:
        many = page.count(body)
        key = "0번" if not many else "1번" if many == 1 else "2번 이상"
        counts[key] += 1
        if many >= 2 and source.count(body) >= many:
            counts["2번 이상 · 원문 이음에서도"] += 1

    # 링크를 IR₂ 자리로 글자만 남긴 비교용 글 둘 — 짝 없는 괄호만 · 모두
    every = _page_of(_unlink(both, (_LINK_BAD, _LINK_A)))
    lost_bad = _found(leaves, _page_of(_unlink(both, (_LINK_BAD,))))
    lost_every = _found(leaves, every)

    reserved = _reserved_notes(src)
    sites = {site.path: site.para
             for site in walk.paragraphs(doc) + walk.parts(doc)}
    deep = sum(1 for para in sites.values()
               if len(_deep_text(para.inlines)) > len(para.text))

    rows = []
    for path, body in lost:
        state = "없음" if path in absent_paths else "차례"
        note = _note_of(doc, path)
        para = sites.get(path)
        if path not in lost_bad:
            kind = "링크 주소 · 짝 없는 괄호"
        elif path not in lost_every:
            kind = "링크 주소 · 그 밖"
        elif note is not None and note in reserved:
            kind = "예약 각주"
        elif para is not None and every.find(
                EM._flat(_deep_text(para.inlines).strip())) >= 0:
            kind = "중첩 링크 글자"
        else:
            kind = "가르지 못함"
        rows.append((kind, state, path, body))

    side = {
        "예약 노트 글": sum(1 for value in reserved.values() if value[1]),
        "본문 각주 참조": len(re.findall(r"\[\^\d+\](?!:)", markdown)),
        "첫 각주 번호": _first_label(markdown),
        "링크": links,
        "중첩 글 문단": deep,
    }
    return len(leaves), counts, rows, side


def main() -> int:
    listed, dest = _REST
    with open(listed, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle if line.strip()]
    total = 0
    counts = collections.Counter()
    rows = []
    links = collections.Counter()
    reserved_docs = used_docs = shifted_docs = deep_docs = deep_paras = 0
    broken = []
    for rel in paths:
        src = rel if os.path.isabs(rel) else os.path.join(REPO, rel)
        case = unicodedata.normalize("NFC", os.path.basename(rel))
        try:
            seen, tally, found, side = measure(src)
        except SystemExit:
            raise
        except Exception as exc:                         # noqa: BLE001
            broken.append("%s %s: %s" % (case, type(exc).__name__, exc))
            continue
        total += seen
        counts.update(tally)
        rows.extend((case,) + row for row in found)
        links.update(side["링크"])
        if side["예약 노트 글"]:
            reserved_docs += 1
            if side["본문 각주 참조"]:
                used_docs += 1
                if side["첫 각주 번호"] not in (None, 1):
                    shifted_docs += 1
        if side["중첩 글 문단"]:
            deep_docs += 1
            deep_paras += side["중첩 글 문단"]

    out = []
    out.append("Q-51 — Q-50 뒤 남는 I8 어긋남 가르기 (측정 전용)")
    out.append("제품 03_src 묶음 %s · 검사기 04_check 묶음 %s"
               % (SRC_HASH, CHECK_HASH))
    out.append("목록 %d경로 · 측정 실패 %d · python %s"
               % (len(paths), len(broken), sys.version.split()[0]))
    for line in broken:
        out.append("   측정 실패 %s" % line)
    out.append("")
    out.append("## 잎의 출현 횟수 — §6.6 세 갈래 (비교용 글 안 · 부분 문자열 셈)")
    out.append("")
    out.append("| 잎 | 0번 | 1번 | 2번 이상 | 2번 이상 가운데 원문 이음에서도 그만큼 |")
    out.append("|---:|---:|---:|---:|---:|")
    out.append("| %d | %d | %d | %d | %d |"
               % (total, counts["0번"], counts["1번"], counts["2번 이상"],
                  counts["2번 이상 · 원문 이음에서도"]))
    out.append("")
    lost_total = len(rows)
    absent_total = sum(1 for row in rows if row[2] == "없음")
    out.append("I8 어긋남 %d (없음 %d · 차례 %d) · 문서 %d"
               % (lost_total, absent_total, lost_total - absent_total,
                  len({row[0] for row in rows})))
    out.append("")
    out.append("## 갈래 — 끄면 찾아지는 기제 하나")
    out.append("")
    out.append("| 갈래 | 쪽 | 잎 | 없음 | 차례 | 문서 |")
    out.append("|---|---|---:|---:|---:|---:|")
    sides = {"링크 주소 · 짝 없는 괄호": "제품",
             "링크 주소 · 그 밖": "계측기",
             "예약 각주": "계측기(분모)",
             "중첩 링크 글자": "계측기(분모) · 제품(꼴)",
             "가르지 못함": "—"}
    for kind, where in sides.items():
        mine = [row for row in rows if row[1] == kind]
        out.append("| %s | %s | %d | %d | %d | %d |"
                   % (kind, where, len(mine),
                      sum(1 for row in mine if row[2] == "없음"),
                      sum(1 for row in mine if row[2] == "차례"),
                      len({row[0] for row in mine})))
    out.append("")
    out.append("## 갈래마다 대표 자리 (문서마다 앞의 것부터 · 셋)")
    for kind in sides:
        mine = [row for row in rows if row[1] == kind]
        if not mine:
            continue
        out.append("")
        out.append("### %s" % kind)
        shown, docs = [], []
        for row in mine:
            if row[0] not in docs:
                docs.append(row[0])
        for doc_name in docs:
            shown.extend([row for row in mine if row[0] == doc_name][:1])
        for row in mine:
            if len(shown) >= 3:
                break
            if row not in shown:
                shown.append(row)
        for case, _, state, path, body in shown[:3]:
            out.append("- %s · `%s` · %s · %s" % (case[:40], path, state,
                                                  body[:60]))
        if kind == "가르지 못함":
            for case, _, state, path, body in mine[3:]:
                out.append("- %s · `%s` · %s · %s" % (case[:40], path, state,
                                                      body[:60]))
    out.append("")
    out.append("## 곁 셈 — 기제가 목록 어디까지 닿는가")
    out.append("")
    out.append("| 기제 | 값 |")
    out.append("|---|---|")
    out.append("| 글이 있는 예약 노트를 가진 문서 | %d |" % reserved_docs)
    out.append("| 그 가운데 출력에 각주 참조가 있는 문서 | %d |" % used_docs)
    out.append("| 그 가운데 출력의 첫 각주 번호가 1 이 아닌 문서 | %d |"
               % shifted_docs)
    out.append("| E 가 낸 링크 | %d |" % links["링크"])
    out.append("| 주소에 괄호 · 짝 없음 | %d |" % links["주소에 괄호 · 짝 없음"])
    out.append("| 주소에 괄호 · 짝 있음 | %d |" % links["주소에 괄호 · 짝 있음"])
    out.append("| 링크 안 링크 | %d |" % links["링크 안 링크"])
    out.append("| 링크 · Sdt 안까지 센 글이 `text` 보다 긴 문단 | %d (문서 %d) |"
               % (deep_paras, deep_docs))
    out.append("")
    with open(dest, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(out))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
