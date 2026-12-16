# -*- coding: utf-8 -*-
r"""Q-172 — 글자 `\` 의 막음(①) · 그림 대체 글자의 막음(②): 측정 (D-170 보탬).

**측정 전용**이다. 제품 · 검사기 · 정답지 · 결정 기록을 바꾸지 않는다. 제품을
import 하지 않는다 — `q168_textmode.py run` 이 쓴 두 결과 디렉터리(사본 제품의
출력 `md/` · 수식에 표를 단 출력 `marked/` · `hashes.tsv` · `textmode.txt`)만
읽는다.

    python3 -I -B 05_external/tools/q172_escape.py backslash <앞 결과> <뒤 결과> <적을 .txt>
    python3 -I -B 05_external/tools/q172_escape.py alt <앞 결과> <뒤 결과> <적을 .txt>

끝값은 사용법이 틀렸을 때만 0 이 아니다 — 셈은 결과 파일에 쓰고 종료 코드로
내지 않는다.

## 공통

바뀐 문서(출력 해시가 다른 문서)의 줄을 차례로 맞대어 본다 — 줄 수가 같아야
한다. 줄은 `marked/` 에서 읽는다. 수식 표(U+FDD1 · U+FDD2) 사이는 걷음에서
뺀다. 적는 줄에서는 표를 지운다.

## backslash (①)

**걷음 비교** — 바뀐 줄마다 뒤 줄의 수식 밖에서 `\\` 바로 뒤가 ASCII 문장부호인
자리(왼쪽부터 겹치지 않게)의 `\` 하나를 걷으면 앞 줄과 같은가. 걷은 자리를
바로 뒤 글자마다 센다.

**줄 끝의 `\`** — 앞 · 뒤 출력 전체(바뀌지 않은 문서 포함)의 수식 밖에서 `\`
바로 뒤가 줄바꿈이거나 글의 끝인 자리. 다음 줄이 빈 줄이 아니면 `문단 안`
(CommonMark 가 문단 안이면 줄바꿈 표지로 읽는 자리), 빈 줄이거나 글의 끝이면
`블록 끝` 으로 가른다. 막음 `\` 는 늘 막은 글자 앞이고 E 의 `\\` 는 문장부호
앞이므로 줄 끝의 `\` 는 글자다.

**원문** — 뒤 결과의 경로마다 `.docx` 의 `word/*.xml` 파트를 열어 문단(`w:p`)의
`w:t` 글을 이은 뒤 `\` 의 수와, 그 가운데 바로 뒤 글자가 ASCII 문장부호인 수를
센다. 출력 쪽 셈과 갈래가 다르다 — 머리말 · 꼬리말 · 메모의 글자도 들고, 런
경계 뒤에 E 가 찍는 표지(강조 닫기 …)는 보지 못한다.

## alt (②)

**걷음 비교** — 바뀐 줄마다 뒤 줄의 그림 `![…](` 대체 글자 안에서 `\$` `\*`
`\_` 의 `\` 와, `\\` 바로 뒤가 ASCII 문장부호(닫는 `]` 포함)인 자리의 `\` 하나를
걷으면 앞 줄과 같은가. 걷은 자리를 글자마다 센다. 그림 수(수식 밖 `![` 의
수)를 앞 · 뒤 출력 전체에서 센다.
"""

from __future__ import annotations

import collections
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

USAGE = ("사용법: q172_escape.py (backslash|alt) <앞 결과> <뒤 결과> "
         "<적을 .txt>")
OPEN, CLOSE = chr(0xFDD1), chr(0xFDD2)
_MATH = re.compile("%s.*?%s" % (OPEN, CLOSE), re.S)
PUNCT = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
# 뒤 출력에서 걷을 자리 — `\\` 바로 뒤가 ASCII 문장부호
_DOUBLED = re.compile(r"\\\\(?=[%s])" % re.escape(PUNCT))
# 그림의 대체 글자 — 막음 쌍(`\` + 글자)이나 `\` · `]` 가 아닌 글자의 열
_IMAGE = re.compile(r"!\[((?:\\.|[^\\\]])*)\]\(")
# 대체 글자 안의 막음 — 세 글자의 막음 · 문장부호 앞 `\\`
_ALT_MARK = re.compile(r"\\([$*_]|\\(?=[%s]))" % re.escape(PUNCT))


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _hashes(where: str):
    out = collections.OrderedDict()
    with open(os.path.join(where, "hashes.tsv"), encoding="utf-8") as handle:
        for line in handle:
            index, digest, path = line.rstrip("\n").split("\t")
            out[path] = (index, digest)
    return out


def _tree(where: str) -> str:
    """결과 디렉터리의 제품 묶음 해시 — `textmode.txt` 의 그 줄."""
    with open(os.path.join(where, "textmode.txt"), encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("제품 묶음 해시(03_src):"):
                return line.split(":", 1)[1].strip()
    return "?"


def _read(where: str, index: str) -> str:
    with open(os.path.join(where, "marked", index + ".md"),
              encoding="utf-8") as handle:
        return handle.read()


def _plain(text: str) -> str:
    return text.replace(OPEN, "").replace(CLOSE, "")


def _spans(doc: str):
    return [(found.start(), found.end()) for found in _MATH.finditer(doc)]


def _inside(spans, where: int) -> bool:
    return any(start <= where < end for start, end in spans)


def _lines(doc: str):
    """줄마다 (시작 자리, 끝 자리) — 끝 자리는 줄바꿈 앞."""
    out, start = [], 0
    for line in doc.split("\n"):
        out.append((start, start + len(line)))
        start += len(line) + 1
    return out


def _short(path: str) -> str:
    name = os.path.basename(path)
    if re.fullmatch(r"[0-9a-f]{64}\.docx", name):
        return name[:16]
    prefix = "05_external/data/"
    return path[len(prefix):] if path.startswith(prefix) else path


def _undo_line(doc: str, start: int, end: int, spans):
    """한 줄(`doc[start:end]`)의 수식 밖 `\\` + 문장부호에서 `\` 하나를 걷는다.

    돌려주는 것: (걷은 줄, 걷은 자리 바로 뒤 글자의 열).
    """
    out, after, k = [], [], start
    for found in _DOUBLED.finditer(doc, start, end):
        if _inside(spans, found.start()):
            continue
        out.append(doc[k:found.start()])
        out.append("\\")
        after.append(doc[found.end()])
        k = found.end()
    out.append(doc[k:end])
    return "".join(out), after


def _line_end(doc: str, spans):
    """수식 밖 줄 끝의 `\\` — (문단 안 자리 열, 블록 끝 자리 열)."""
    inner, last = [], []
    for found in re.finditer(r"\\(?=\n|\Z)", doc):
        if _inside(spans, found.start()):
            continue
        rest = doc[found.end() + 1:]
        following = rest.split("\n", 1)[0] if found.end() < len(doc) else ""
        start = doc.rfind("\n", 0, found.start()) + 1
        context = _plain(doc[max(start, found.start() - 40):found.end()])
        (inner if following.strip() else last).append(context)
    return inner, last


def _source(paths):
    """원문 `w:t` 의 `\\` — (수, 문서 수, 문장부호 앞 자리 열)."""
    total = 0
    docs = set()
    near = []
    for path in paths:
        full = path if os.path.isabs(path) else os.path.join(ROOT, path)
        with zipfile.ZipFile(full) as package:
            for name in sorted(package.namelist()):
                if not (name.startswith("word/") and name.endswith(".xml")):
                    continue
                try:
                    root = ET.fromstring(package.read(name))
                except ET.ParseError:
                    continue
                for para in root.iter(_W + "p"):
                    text = "".join(node.text or ""
                                   for node in para.iter(_W + "t"))
                    count = text.count("\\")
                    if not count:
                        continue
                    total += count
                    docs.add(path)
                    for found in re.finditer(r"\\(?=[%s])" % re.escape(PUNCT),
                                             text):
                        near.append((path, name, text[max(0, found.start()
                                                          - 30):
                                                      found.end() + 12]))
    return total, len(docs), near


def _alt_undo(line: str):
    """한 줄의 그림 대체 글자에서 막음을 걷는다 — (걷은 줄, 걷은 글자 열)."""
    taken = []

    def alt(found):
        text = found.group(1) + "]"            # 끝 글자의 바로 뒤는 `]`
        taken.extend(mark.group(1)[:1] for mark in _ALT_MARK.finditer(text))
        return "![%s](" % _ALT_MARK.sub(r"\1", text)[:-1]

    return _IMAGE.sub(alt, line), taken


def _images(doc: str) -> int:
    bare = _MATH.sub("", doc)
    return bare.count("![")


def main(argv) -> int:
    if len(argv) != 5 or argv[1] not in ("backslash", "alt"):
        raise SystemExit(USAGE)
    mode, before, after, report = argv[1:]
    old, new = _hashes(before), _hashes(after)
    lines = []
    add = lines.append
    add("Q-172 %s — %s (D-170 보탬)"
        % (("①", "본문 글자 `\\` 의 막음") if mode == "backslash"
           else ("②", "그림 대체 글자의 막음")))
    add("")
    add("앞 03_src 묶음 해시 %s" % _tree(before))
    add("뒤 03_src 묶음 해시 %s" % _tree(after))
    add("앞 %d경로 · 뒤 %d경로 · 경로 같음 %s"
        % (len(old), len(new), list(old) == list(new)))
    changed = [path for path in new
               if path in old and old[path][1] != new[path][1]]
    add("바뀐 문서 %d · 같은 문서 %d" % (len(changed),
                                       len(new) - len(changed)))

    shown = []                    # (경로, 줄 번호, 앞, 뒤)
    odd = []                      # 걷어도 앞과 다른 줄
    uneven = []
    taken = collections.Counter()
    taken_docs = collections.defaultdict(set)
    for path in changed:
        mine = _read(before, old[path][0])
        theirs = _read(after, new[path][0])
        if mine.count("\n") != theirs.count("\n"):
            uneven.append((path, mine.count("\n"), theirs.count("\n")))
            continue
        spans = _spans(theirs)
        for number, ((a0, a1), (b0, b1)) in enumerate(
                zip(_lines(mine), _lines(theirs)), 1):
            a, b = mine[a0:a1], theirs[b0:b1]
            if a == b:
                continue
            shown.append((path, number, _plain(a), _plain(b)))
            if mode == "backslash":
                undone, chars = _undo_line(theirs, b0, b1, spans)
            else:
                undone, chars = _alt_undo(b)
            if undone != a:
                odd.append((path, number, _plain(a), _plain(b)))
            for char in chars:
                taken[char] += 1
                taken_docs[char].add(path)

    add("바뀐 줄 %d · 줄 수가 다른 문서 %d" % (len(shown), len(uneven)))
    add("걷음 비교(%s) — 어긋난 줄 %d"
        % ("수식 밖 `\\\\` + ASCII 문장부호의 `\\` 하나를 걷으면 앞 줄과 같다"
           if mode == "backslash" else
           "대체 글자 안 막음의 `\\` 하나를 걷으면 앞 줄과 같다", len(odd)))
    add("")
    add("걷은 자리 — %s" % ("막은 `\\` 바로 뒤 글자마다" if mode == "backslash"
                          else "막은 글자마다 (`\\` 는 문장부호 앞의 글자 `\\`)"))
    for char in sorted(taken):
        add("  `%s` %6d · 문서 %d" % (char, taken[char], len(taken_docs[char])))
    add("  합   %6d · 문서 %d" % (sum(taken.values()),
                                 len(set().union(*taken_docs.values()))
                                 if taken_docs else 0))

    if mode == "backslash":
        add("")
        add("줄 끝의 `\\` (수식 밖 · 바로 뒤가 줄바꿈이거나 글의 끝)")
        for side, where, table in (("앞", before, old), ("뒤", after, new)):
            inner, last, docs = [], [], set()
            for path, (index, _) in table.items():
                doc = _read(where, index)
                one, two = _line_end(doc, _spans(doc))
                inner.extend((path, x) for x in one)
                last.extend((path, x) for x in two)
                if one or two:
                    docs.add(path)
            add("  %s: 문단 안 %d · 블록 끝 %d · 문서 %d"
                % (side, len(inner), len(last), len(docs)))
            if side == "뒤":
                for kind, rows in (("문단 안", inner), ("블록 끝", last)):
                    for path, context in rows:
                        add("    %s · %s · %r" % (kind, _short(_nfc(path)),
                                                  context))
        total, docs, near = _source(list(new))
        add("")
        add("원문 `w:t` 의 `\\` %d자 · 문서 %d — 그 가운데 바로 뒤가 ASCII "
            "문장부호 %d · 문서 %d" % (total, docs, len(near),
                                     len({p for p, _, _ in near})))
        for path, name, context in near:
            add("  %s · %s · %r" % (_short(_nfc(path)), name, context))
    else:
        add("")
        count_old = sum(_images(_read(before, index))
                        for index, _ in old.values())
        count_new = sum(_images(_read(after, index))
                        for index, _ in new.values())
        add("그림 수(수식 밖 `![`) — 앞 %d · 뒤 %d" % (count_old, count_new))

    add("")
    add("── 걷음 비교가 어긋난 줄 ──")
    for path, number, a, b in odd:
        add("  %s:%d" % (_short(_nfc(path)), number))
        add("    앞: %s" % a)
        add("    뒤: %s" % b)
    for path, a, b in uneven:
        add("  줄 수 다름 %s — %d → %d" % (_short(_nfc(path)), a, b))
    add("")
    add("── 바뀐 줄 ──")
    for path, number, a, b in shown:
        add("  %s:%d" % (_short(_nfc(path)), number))
        add("    앞: %s" % a)
        add("    뒤: %s" % b)
    add("")
    add("── 바뀐 문서 ──")
    for path in changed:
        add("  %s" % _short(_nfc(path)))
    text = "\n".join(lines) + "\n"
    with open(report, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
