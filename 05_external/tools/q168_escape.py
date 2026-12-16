# -*- coding: utf-8 -*-
r"""Q-168 ② — 본문 글자 `$` · `*` · `_` 의 막음 (D-170): 측정.

**측정 전용**이다. 제품 · 검사기 · 정답지 · 결정 기록을 바꾸지 않는다. 제품을
import 하지 않는다 — `q168_textmode.py run` 이 쓴 두 결과 디렉터리(사본 제품의
출력 `md/` · 수식에 표를 단 출력 `marked/` · `hashes.tsv`)만 읽는다.

    python3 -I -B 05_external/tools/q168_escape.py <앞 결과> <뒤 결과> \
        <적을 .txt> [<바뀐 문서의 새 출력을 쓸 디렉터리>]

끝값은 사용법이 틀렸을 때만 0 이 아니다.

## 무엇을 세는가

바뀐 문서(출력 해시가 다른 문서)의 줄을 차례로 맞대어 본다 — 줄 수가 같아야
한다. 바뀐 줄마다

    걷음 비교   두 줄에서 `$` · `*` · `_` 바로 앞의 `\` 하나씩을 걷으면 같은가
    막은 수     글자마다 `\$` · `\*` · `\_` 의 수가 앞보다 몇 늘었는가
    수식        수식 표(U+FDD1 · U+FDD2) 사이의 글자 열이 앞과 같은가

걷음 비교가 어긋나는 줄은 글자 그대로 적는다. 원문 `\` 가 세 글자 바로 앞에
오면(D-170 의 열린 물음) 앞 출력은 `\*` · 뒤 출력은 `\\*` 라 걷어도 다르다 —
그 자리는 **열린 물음 자리**로 따로 센다: 뒤 출력의 수식 밖에서 `\\` 바로 뒤에
세 글자가 오는 자리다.

그 밖에 뒤 출력 전체(바뀌지 않은 문서 포함)에서 — 링크 주소 안의 `\$` ·
`\*` · `\_`(0 이어야 한다) · 그림 이름(alt)에 막지 않은 세 글자가 든 그림 수
(D-170 이 정하지 않은 자리 — 그대로 둔다)를 센다.

열린 물음 자리는 원문에서도 따로 센다 — 뒤 결과의 경로마다 `.docx` 의
`word/*.xml` 파트를 열어 문단(`w:p`)마다 `w:t` 글을 이은 뒤 `\` 의 수와 그
가운데 세 글자 바로 앞의 수를 센다. 출력 쪽 셈과 갈래가 다르다 — 머리말 ·
꼬리말 · 메모 파트의 글자도 든다.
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

USAGE = ("사용법: q168_escape.py <앞 결과> <뒤 결과> <적을 .txt> "
         "[<바뀐 문서의 새 출력을 쓸 디렉터리>]")
OPEN, CLOSE = chr(0xFDD1), chr(0xFDD2)
_MATH = re.compile("%s(.*?)%s" % (OPEN, CLOSE), re.S)
_STRIP = re.compile(r"\\([$*_])")
_OPEN_QUESTION = re.compile(r"\\\\[$*_]")
# 링크 · 그림 — 주소 안의 막은 괄호는 주소다 (F-122)
_LINK = re.compile(r"(!?)\[((?:\\.|[^\]\\])*)\]\(((?:\\[()]|[^)\s])*)\)")
CHARS = ("$", "*", "_")


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _hashes(where: str):
    out = collections.OrderedDict()
    with open(os.path.join(where, "hashes.tsv"), encoding="utf-8") as handle:
        for line in handle:
            index, digest, path = line.rstrip("\n").split("\t")
            out[path] = (index, digest)
    return out


def _read(where: str, kind: str, index: str) -> str:
    with open(os.path.join(where, kind, index + ".md"),
              encoding="utf-8") as handle:
        return handle.read()


def _strip(text: str) -> str:
    return _STRIP.sub(r"\1", text)


def _source(paths):
    """원문 `w:t` 의 `\\` — (수, 문서 수, 세 글자 바로 앞의 수, 그 문서 수)."""
    total = before = 0
    docs, near = set(), set()
    for path in paths:
        full = path if os.path.isabs(path) else os.path.join(ROOT, path)
        with zipfile.ZipFile(full) as package:
            for name in package.namelist():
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
                    if count:
                        total += count
                        docs.add(path)
                    hits = len(re.findall(r"\\(?=[$*_])", text))
                    if hits:
                        before += hits
                        near.add(path)
    return total, len(docs), before, len(near)


def _short(path: str) -> str:
    name = os.path.basename(path)
    if re.fullmatch(r"[0-9a-f]{64}\.docx", name):
        return name[:16]
    prefix = "05_external/data/"
    return path[len(prefix):] if path.startswith(prefix) else path


def main(argv) -> int:
    if len(argv) not in (4, 5):
        raise SystemExit(USAGE)
    before, after, report = argv[1], argv[2], argv[3]
    keep = argv[4] if len(argv) == 5 else None
    old, new = _hashes(before), _hashes(after)
    lines = []
    add = lines.append
    add("Q-168 ② — 본문 글자 `$` · `*` · `_` 의 막음 (D-170)")
    add("")
    add("앞 %d경로 · 뒤 %d경로 · 경로 같음 %s"
        % (len(old), len(new), list(old) == list(new)))
    changed = [path for path in new
               if path in old and old[path][1] != new[path][1]]
    add("바뀐 문서 %d · 같은 문서 %d" % (len(changed),
                                       len(new) - len(changed)))

    added = collections.Counter()
    docs_by_char = collections.defaultdict(set)
    changed_lines = 0
    odd = []                      # (경로, 줄 번호, 앞, 뒤) — 걷어도 다른 줄
    uneven = []                   # 줄 수가 다른 문서
    math_moved = []               # 수식 열이 다른 문서
    negative = []                 # 막음 수가 준 줄
    written = []
    for path in changed:
        mine = _read(before, "md", old[path][0]).split("\n")
        theirs = _read(after, "md", new[path][0]).split("\n")
        if (_MATH.findall(_read(before, "marked", old[path][0]))
                != _MATH.findall(_read(after, "marked", new[path][0]))):
            math_moved.append(path)
        if len(mine) != len(theirs):
            uneven.append((path, len(mine), len(theirs)))
            continue
        for number, (a, b) in enumerate(zip(mine, theirs), 1):
            if a == b:
                continue
            changed_lines += 1
            if _strip(a) != _strip(b):
                odd.append((path, number, a, b))
            for char in CHARS:
                more = b.count("\\" + char) - a.count("\\" + char)
                if more < 0:
                    negative.append((path, number, char, more))
                elif more:
                    added[char] += more
                    docs_by_char[char].add(path)
        if keep:
            name = "%s_%s.md" % (new[path][0],
                                 re.sub(r"[^\w.-]+", "_",
                                        _short(_nfc(path)))[-80:])
            target = os.path.join(keep, name)
            os.makedirs(keep, exist_ok=True)
            with open(target, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(_read(after, "md", new[path][0]))
            written.append((path, name))

    add("바뀐 줄 %d · 줄 수가 다른 문서 %d · 수식 열이 다른 문서 %d"
        % (changed_lines, len(uneven), len(math_moved)))
    add("걷음 비교(세 글자 앞의 `\\` 하나씩을 걷으면 같다) — 어긋난 줄 %d"
        % len(odd))
    add("막은 수가 준 줄 %d" % len(negative))
    add("")
    add("막은 수 (앞보다 는 `\\` — 글자마다)")
    for char in CHARS:
        add("  `\\%s` %6d · 문서 %d" % (char, added[char],
                                      len(docs_by_char[char])))
    add("  합   %6d · 문서 %d" % (sum(added.values()),
                                 len(set().union(*docs_by_char.values()))
                                 if docs_by_char else 0))

    # 뒤 출력 전체 — 열린 물음 자리 · 링크 주소 · 그림 이름
    question = []
    url_escaped = []
    alt_marks = collections.Counter()
    alt_docs = set()
    links = 0
    for path, (index, _) in new.items():
        if not os.path.exists(os.path.join(after, "marked", index + ".md")):
            continue
        bare = _MATH.sub("", _read(after, "marked", index))
        for found in _OPEN_QUESTION.finditer(bare):
            start = max(0, found.start() - 30)
            question.append((path, bare[start:found.end() + 10]
                             .replace("\n", "⏎")))
        for found in _LINK.finditer(bare):
            image, text, url = found.groups()
            if image:
                hits = [char for char in CHARS
                        if re.search(r"(?<!\\)\%s" % char, text)]
                if hits:
                    alt_docs.add(path)
                    for char in hits:
                        alt_marks[char] += 1
                continue
            links += 1
            if re.search(r"\\[$*_]", url):
                url_escaped.append((path, url))
    add("")
    add("열린 물음 자리 (뒤 출력의 수식 밖 `\\\\` 바로 뒤 `$` · `*` · `_`) %d · "
        "문서 %d" % (len(question), len({p for p, _ in question})))
    for path, context in question:
        add("  %s · %s" % (_short(_nfc(path)), context))
    add("원문 `w:t` 의 `\\` %d자 · 문서 %d — 그 가운데 세 글자 바로 앞 %d · 문서 %d"
        % _source(list(new)))
    add("링크 %d · 주소 안의 `\\$` · `\\*` · `\\_` %d" % (links,
                                                       len(url_escaped)))
    for path, url in url_escaped[:20]:
        add("  %s · %s" % (_short(_nfc(path)), url))
    add("그림 이름(alt)에 막지 않은 세 글자가 든 그림 — `$` %d · `*` %d · `_` %d "
        "· 문서 %d" % (alt_marks["$"], alt_marks["*"], alt_marks["_"],
                       len(alt_docs)))
    add("")
    add("── 걷음 비교가 어긋난 줄 ──")
    for path, number, a, b in odd:
        add("  %s:%d" % (_short(_nfc(path)), number))
        add("    앞: %s" % a)
        add("    뒤: %s" % b)
    for path, a, b in uneven:
        add("  줄 수 다름 %s — %d → %d" % (_short(_nfc(path)), a, b))
    for path in math_moved:
        add("  수식 열 다름 %s" % _short(_nfc(path)))
    for path, number, char, more in negative:
        add("  막음 줄어듦 %s:%d `%s` %d" % (_short(_nfc(path)), number,
                                          char, more))
    add("")
    add("── 바뀐 문서 ──")
    for path in changed:
        add("  %s" % _short(_nfc(path)))
    if written:
        add("")
        add("── 바뀐 문서의 새 출력 (파일 이름 · 문서) ──")
        for path, name in written:
            add("  %s · %s" % (name, _short(_nfc(path))))
    text = "\n".join(lines) + "\n"
    with open(report, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
