# -*- coding: utf-8 -*-
r"""Q-168 ① — 출력 수식의 `\text{…}` 안 글자를 센다 (D-171 · F-142): 측정.

**측정 전용**이다. 제품 · 검사기 · 정답지 · 결정 기록을 바꾸지 않는다.

    # 경로 목록의 문서를 사본 제품으로 변환해 출력 · 해시 · 셈을 쓴다
    python3 -I -B 05_external/tools/q168_textmode.py run \
        --src <사본의 03_src> --tree <묶음 해시> <경로 목록> <결과 디렉터리>

    # 두 결과 디렉터리를 견준다 — 바뀐 문서 · 바뀐 줄
    python3 -I -B 05_external/tools/q168_textmode.py diff <앞> <뒤> [<적을 .txt>]

끝값은 사용법이 틀렸거나 사본 확인에 걸렸을 때만 0 이 아니다 — 셈은 결과
파일에 쓰고 종료 코드로 내지 않는다.

## 제품은 사본으로 읽는다

`--src` · `--tree` 는 제품을 import 하기 **전에** `sys.argv` 에서 꺼낸다.
`--src` 를 git 의 tree 객체 규칙으로 다시 센 해시가 `--tree` 로 시작하지
않으면 멈춘다. import 된 `word2md` 가 `--src` 밖에서 왔으면 멈춘다. 결과
파일에는 자리가 아니라 묶음 해시를 적는다. 목록의 상대 경로는 저장소
뿌리에서 연다.

## 수식의 자리

E 의 수식 규칙 둘(`_INLINE[MathInline]` · `_BLOCK[MathBlock]`)에 표
글자(문자가 아닌 코드 포인트 U+FDD1 · U+FDD2)를 달고 한 번 더 찍어 그
사이를 수식으로 읽는다 — `04_check/emitted.py` 의 `_marked` 와 같은 꼴이다.
행 한 줄(`lower._printed`)도 E 의 규칙으로 찍으므로 그 안의 수식에도 표가
붙는다. 표를 지운 글이 표 없이 찍은 출력과 바이트로 같지 않으면 그 문서를
`표 어긋남` 으로 적고 세지 않는다. 수식 밖의 `\text{` 도 따로 센다.

## `\text{…}` 의 낱말

수식 안에서 명령 이름이 정확히 `text` 이고 바로 뒤가 `{` 인 자리부터 짝 `}`
까지를 글 모드로 읽는다. 앞 묶음 안에서 다시 나온 `\text{` 는 앞 묶음의 수식
명령으로만 센다.

    ① 수식 명령        `\` + 영문 낱말. 글 모드 막음 꼴(`\textbackslash{}` ·
                       `\textasciitilde{}` · `\textasciicircum{}`)은 뺀다
    ② 허용 밖 글자      아래 허용 글자가 아닌 글자. 기호 표(사본의
                       `omml.SYMBOL`)에 있는 것과 없는 것을 가른다
    막음               `\%` `\$` `\&` `\#` `\_` `\{` `\}` 와 위 막음 꼴 셋
    그 밖 제어 기호     `\` + 영문 아닌 글자 하나 가운데 막음이 아닌 것
    막지 않은 특수 글자  `% $ & # _ ~ ^` 그대로 · 막음 꼴 뒤가 아닌 `{` `}`
    빈 묶음 · 끝 공백   `\text{}` · 첫 글자나 끝 글자가 공백(U+0020)인 묶음

허용 글자(D-171 ①) — 문자(유니코드 범주 L) · 숫자(Nd) · 공백(U+0020) ·
ASCII 문장부호 `. , ; : ! ? ' " ( ) [ ] / - + =`. 결정이 "등" 으로 열어 둔 그
밖의 ASCII 문장부호는 허용으로 세지 않고 ② 목록에 글자 그대로 올린다 —
판정하지 않는다.
"""

from __future__ import annotations

import collections
import hashlib
import importlib
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = (
    "사용법: q168_textmode.py run --src <사본의 03_src> --tree <묶음 해시> "
    "<경로 목록> <결과 디렉터리>\n"
    "       q168_textmode.py diff <앞 결과 디렉터리> <뒤 결과 디렉터리> "
    "[<적을 .txt>]")
OPEN, CLOSE = chr(0xFDD1), chr(0xFDD2)
_MATH = re.compile("%s(.*?)%s" % (OPEN, CLOSE), re.S)
_TEXT = re.compile(r"\\text(?![A-Za-z])\{")
_WORD = re.compile(r"[A-Za-z]+")
ALLOWED_ASCII = frozenset(". , ; : ! ? ' \" ( ) [ ] / - + =".split())
TEXT_COMMANDS = ("textbackslash", "textasciitilde", "textasciicircum")
ESCAPES = frozenset("%$&#_{}")
SPECIAL = frozenset("%$&#_~^")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q166_tabs.tree_hash` 와 같다. `__pycache__` 는 import 가 만드는 것이라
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


def _paths(listfile: str):
    with open(listfile, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip()]


def _print_of(paths) -> str:
    """목록의 지문 — NFC 경로를 정렬해 이은 글의 sha256 앞 16 글자."""
    joined = "\n".join(sorted(_nfc(p) for p in paths))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ── 사본 ─────────────────────────────────────────────────────────────────


def _take(argv):
    """`--src` · `--tree` 를 꺼내고 사본을 확인한 뒤 경로 항목의 맨 앞에
    넣는다. **제품 import 전에** 부른다."""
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
    if not src or not tree or not os.path.isdir(os.path.join(src, "word2md")):
        raise SystemExit(USAGE)
    src = os.path.realpath(src)
    got = tree_hash(src)
    if len(tree) < 7 or not got.startswith(tree.lower()):
        raise SystemExit("--src 의 묶음 해시 %s 가 --tree %s 와 다르다"
                         % (got, tree))
    sys.path.insert(0, src)
    return src, got, rest


def _product(src: str):
    """사본 제품의 모듈들. 어느 모듈이든 `src` 밖에서 왔으면 멈춘다."""
    word2md = importlib.import_module("word2md")
    mods = [importlib.import_module(name) for name in (
        "word2md.__main__", "word2md.emit", "word2md.ir2", "word2md.omml")]
    places = [os.path.realpath(where) for where in word2md.__path__]
    places += [os.path.realpath(mod.__file__) for mod in mods]
    for where in places:
        sys.stderr.write("적재: %s\n" % where)
        if not where.startswith(src + os.sep):
            raise SystemExit("word2md 가 사본 밖에서 왔다: " + where)
    return tuple(mods)


def _marked(emit, ir2, run):
    """`run()` 을 **E 의 수식 규칙 둘에 표를 달고** 부른다 — 값 그대로."""
    inline = emit._INLINE[ir2.MathInline]
    block = emit._BLOCK[ir2.MathBlock]
    emit._INLINE[ir2.MathInline] = (
        lambda node, cell: OPEN + inline(node, cell) + CLOSE)
    emit._BLOCK[ir2.MathBlock] = lambda node: OPEN + block(node) + CLOSE
    try:
        return run()
    finally:
        emit._INLINE[ir2.MathInline] = inline
        emit._BLOCK[ir2.MathBlock] = block


# ── `\text{…}` ───────────────────────────────────────────────────────────


def _tokens(tex: str, start: int):
    """`start` 부터 짝 `}` 앞까지의 낱말 — (짝 `}` 의 자리, 낱말 열).

    짝이 없으면 자리는 None 이다.
    """
    tokens = []
    depth, k, n = 1, start, len(tex)
    while k < n:
        ch = tex[k]
        if ch == "\\":
            word = _WORD.match(tex, k + 1)
            if word:
                tokens.append(("cmd", word.group(0)))
                k = word.end()
            else:
                tokens.append(("ctl", tex[k + 1:k + 2]))
                k += 2
            continue
        if ch == "{":
            depth += 1
            tokens.append(("open", ch))
        elif ch == "}":
            depth -= 1
            if not depth:
                return k, tokens
            tokens.append(("close", ch))
        else:
            tokens.append(("char", ch))
        k += 1
    return None, tokens


def _allowed(ch: str) -> bool:
    if ch == " " or ch in ALLOWED_ASCII:
        return True
    kind = unicodedata.category(ch)
    return kind.startswith("L") or kind == "Nd"


def groups(tex: str):
    """수식 글자 하나의 `\\text{…}` 묶음들 — (묶음 글자, 낱말 열)."""
    out = []
    end = -1
    for found in _TEXT.finditer(tex):
        if found.start() < end:
            continue                    # 앞 묶음 안 — 그 묶음이 센다
        close, tokens = _tokens(tex, found.end())
        end = len(tex) if close is None else close + 1
        out.append((tex[found.start():end], tokens))
    return out


def judge(tokens, symbol) -> dict:
    """낱말 열 → 갈래별 글자 목록 (모듈 머리말 "`\\text{…}` 의 낱말")."""
    out = {"cmd": [], "sym": [], "other": [], "escape": [], "ctl": [],
           "raw": []}
    chars = [value for kind, value in tokens if kind == "char"]
    k = 0
    while k < len(tokens):
        kind, value = tokens[k]
        if kind == "cmd":
            if value in TEXT_COMMANDS:
                out["escape"].append("\\" + value)
                if (tokens[k + 1:k + 3]
                        == [("open", "{"), ("close", "}")]):
                    k += 2
            else:
                out["cmd"].append("\\" + value)
        elif kind == "ctl":
            (out["escape"] if value in ESCAPES else out["ctl"]).append(
                "\\" + value)
        elif kind in ("open", "close"):
            out["raw"].append(value)
        elif value in SPECIAL:
            out["raw"].append(value)
        elif not _allowed(value):
            out["sym" if value in symbol else "other"].append(value)
        k += 1
    out["empty"] = not tokens
    out["edge"] = bool(chars) and (tokens[0] == ("char", " ")
                                   or tokens[-1] == ("char", " "))
    return out


def _name(ch: str) -> str:
    return "%s U+%04X %s %s" % (ch, ord(ch), unicodedata.category(ch),
                                unicodedata.name(ch, "?"))


# ── run ──────────────────────────────────────────────────────────────────


def run(argv) -> int:
    src, tree, rest = _take(argv)
    if len(rest) != 2:
        raise SystemExit(USAGE)
    listfile, where = rest
    main_mod, emit, ir2, omml = _product(src)
    symbol = omml.SYMBOL
    paths = _paths(listfile)
    os.makedirs(os.path.join(where, "md"), exist_ok=True)
    os.makedirs(os.path.join(where, "marked"), exist_ok=True)
    sys.stderr.write("묶음 해시(처음) %s\n" % tree)

    rows = []
    found = []                   # (색인, 경로, 묶음 글자, 판정)
    outside = []                 # (색인, 경로, 수식 밖 `\text{` 수)
    unmarked = []
    failed = []
    math_docs = 0
    for index, path in enumerate(paths):
        full = path if os.path.isabs(path) else os.path.join(ROOT, path)
        try:
            text, _ = main_mod.convert(full)
            marked = _marked(emit, ir2,
                             lambda: main_mod.convert(full)[0])
        except Exception as error:        # noqa: BLE001 — 문서마다 적는다
            failed.append((index, path, type(error).__name__))
            rows.append((index, "FAIL:" + type(error).__name__, path))
            continue
        rows.append((index, _sha(text), path))
        name = "%04d.md" % index
        with open(os.path.join(where, "md", name), "w", encoding="utf-8",
                  newline="\n") as handle:
            handle.write(text)
        with open(os.path.join(where, "marked", name), "w",
                  encoding="utf-8", newline="\n") as handle:
            handle.write(marked)
        if marked.replace(OPEN, "").replace(CLOSE, "") != text:
            unmarked.append((index, path))
            continue
        maths = _MATH.findall(marked)
        if maths:
            math_docs += 1
        for tex in maths:
            for body, tokens in groups(tex):
                found.append((index, path, body, judge(tokens, symbol)))
        bare = _MATH.sub("", marked)
        if _TEXT.search(bare):
            outside.append((index, path, len(_TEXT.findall(bare))))

    with open(os.path.join(where, "hashes.tsv"), "w", encoding="utf-8",
              newline="\n") as handle:
        for index, digest, path in rows:
            handle.write("%04d\t%s\t%s\n" % (index, digest, _nfc(path)))
    report = _report(tree, paths, found, outside, unmarked, failed,
                     math_docs, symbol)
    with open(os.path.join(where, "textmode.txt"), "w", encoding="utf-8",
              newline="\n") as handle:
        handle.write(report)
    sys.stdout.write(report)
    sys.stderr.write("묶음 해시(끝) %s\n" % tree_hash(src))
    return 0


def _report(tree, paths, found, outside, unmarked, failed, math_docs,
            symbol) -> str:
    lines = []
    add = lines.append
    add("Q-168 ① — 출력 수식의 `\\text{…}` 안 글자 (D-171)")
    add("")
    add("제품 묶음 해시(03_src): %s" % tree)
    add("경로 %d · 목록 지문 %s · 변환 실패 %d · 표 어긋남 %d · 수식이 있는 "
        "문서 %d" % (len(paths), _print_of(paths), len(failed),
                    len(unmarked), math_docs))
    for index, path, kind in failed:
        add("  변환 실패 %04d %s — %s" % (index, _nfc(path), kind))
    for index, path in unmarked:
        add("  표 어긋남 %04d %s" % (index, _nfc(path)))
    docs = sorted({index for index, _, _, _ in found})
    add("`\\text{…}` 묶음 %d · 문서 %d" % (len(found), len(docs)))
    add("수식 밖의 `\\text{` %d · 문서 %d"
        % (sum(n for _, _, n in outside), len(outside)))
    for index, path, count in outside:
        add("  %04d %s — %d" % (index, _nfc(path), count))
    add("")

    def tally(key):
        count = collections.Counter()
        where = collections.defaultdict(set)
        for index, _, _, verdict in found:
            for value in verdict[key]:
                count[value] += 1
                where[value].add(index)
        return count, where

    titles = (("cmd", "① 수식 명령"),
              ("sym", "② 허용 밖 글자 — 기호 표(omml.SYMBOL)에 있다"),
              ("other", "② 허용 밖 글자 — 기호 표에 없다"),
              ("ctl", "그 밖 제어 기호"),
              ("raw", "막지 않은 특수 글자 · 중괄호"),
              ("escape", "막음 (허용)"))
    for key, title in titles:
        count, where = tally(key)
        add("%s — %d자리 · 문서 %d" % (title, sum(count.values()),
                                       len(set().union(*where.values()))
                                       if where else 0))
        for value, number in sorted(count.items(),
                                    key=lambda item: (-item[1], item[0])):
            shown = (_name(value) if len(value) == 1 and key in ("sym",
                                                                  "other",
                                                                  "raw")
                     else value)
            add("  %-48s %5d · 문서 %d" % (shown, number, len(where[value])))
    empty = sum(1 for _, _, _, verdict in found if verdict["empty"])
    edge = sum(1 for _, _, _, verdict in found if verdict["edge"])
    add("빈 묶음 %d · 끝 공백 묶음 %d" % (empty, edge))
    add("")
    add("── 걸린 묶음 (① · ② · 그 밖 제어 기호 · 막지 않은 글자 · 빈 · 끝 공백) ──")
    for index, path, body, verdict in found:
        if (verdict["cmd"] or verdict["sym"] or verdict["other"]
                or verdict["ctl"] or verdict["raw"] or verdict["empty"]
                or verdict["edge"]):
            add("  %04d %s · %s" % (index, os.path.basename(_nfc(path)),
                                    body))
    add("")
    add("기호 표 크기 %d" % len(symbol))
    return "\n".join(lines) + "\n"


# ── diff ─────────────────────────────────────────────────────────────────


def _hashes(where: str):
    out = collections.OrderedDict()
    with open(os.path.join(where, "hashes.tsv"), encoding="utf-8") as handle:
        for line in handle:
            index, digest, path = line.rstrip("\n").split("\t")
            out[path] = (index, digest)
    return out


def _read(where: str, index: str) -> str:
    path = os.path.join(where, "md", index + ".md")
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def diff(argv) -> int:
    if len(argv) not in (4, 5):
        raise SystemExit(USAGE)
    before, after = argv[2], argv[3]
    old, new = _hashes(before), _hashes(after)
    lines = []
    add = lines.append
    add("Q-168 — 두 결과의 출력 견주기")
    add("앞 %d경로 · 뒤 %d경로 · 경로 같음 %s"
        % (len(old), len(new), list(old) == list(new)))
    changed = [path for path in new if path in old and old[path][1]
               != new[path][1]]
    add("바뀐 문서 %d · 같은 문서 %d" % (len(changed), len(new) - len(changed)))
    total = 0
    for path in changed:
        mine, theirs = (_read(before, old[path][0]).split("\n"),
                        _read(after, new[path][0]).split("\n"))
        add("")
        add("## %s — 줄 %d → %d" % (path, len(mine), len(theirs)))
        if len(mine) != len(theirs):
            add("  줄 수가 다르다")
            continue
        for number, (a, b) in enumerate(zip(mine, theirs), 1):
            if a != b:
                total += 1
                add("  %d 앞: %s" % (number, a))
                add("  %d 뒤: %s" % (number, b))
    add("")
    add("바뀐 줄 %d" % total)
    text = "\n".join(lines) + "\n"
    if len(argv) == 5:
        with open(argv[4], "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    sys.stdout.write(text)
    return 0


def main(argv) -> int:
    if len(argv) < 2 or argv[1] not in ("run", "diff"):
        raise SystemExit(USAGE)
    return run(argv) if argv[1] == "run" else diff(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
