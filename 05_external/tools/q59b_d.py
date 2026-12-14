# -*- coding: utf-8 -*-
"""Q-59b D — 두 결함이 **지금 출력을 틀리게 내는가** (대기열 조건 (가)). 측정 전용.

    python3 -I -B 05_external/tools/q59b_d.py --src <git archive 사본의 03_src> \\
        --tree <그 묶음 해시> <경로 목록 파일> <결과 .txt>

제품을 바꾸지 않는다. 끝값은 언제나 0 이다 — 판정 줄은 결과 파일에 쓴다.

    D1  F-60  `w:numStyleLink` 를 `styles.xml` 로만 따라간다. ECMA-376 의 길은
              그 이름을 `w:styleLink` 로 선언한 `w:abstractNum` 이다
    D2  Q-40  `parse.parse` 가 관계 파일을 `"/_rels/" in name` 으로 모아 뿌리의
              `_rels/.rels` 를 넣지 않는다 (F-11 의 범위)

## 제품은 git archive 사본으로 읽는다

`--src` · `--tree` 는 import 보다 먼저 `sys.argv` 에서 꺼낸다(뒤에서 넣으면 작업
트리가 앞에 온다). `--src` 가 이 저장소 안이거나, git 의 tree 객체 규칙으로 다시
센 해시가 `--tree` 와 다르거나, import 된 `word2md` 가 `--src` 밖에서 왔으면
멈춘다. 결과에는 해시를 적고 자리는 적지 않는다. 목록의 상대 경로는 저장소
뿌리에서 연다. 문서는 목록의 차례로 적는다.

## D1 — 메모리에서만 ECMA 길을 더한 제품

사본의 `parse._num_defs` 소스에서 `NumDef` 를 만드는 줄 **앞**에 한 덩이를 넣어
그 모듈 안에서 다시 컴파일한다(파일은 고치지 않는다). 덩이가 하는 일은 하나다 —
지금 길(`styles.xml`)로도 수준이 비면, `w:numStyleLink` 의 이름을 `w:styleLink` 로
선언한 `w:abstractNum` 의 수준을 쓴다(그 정의도 `numStyleLink` 를 가지면 따라간다).
**지금 길로 닿는 자리는 건드리지 않는다** — 바뀌는 것은 지금 닿지 못하는 자리뿐이다.
`w:styleLink` 는 원문 `numbering.xml` 에서 따로 읽는다(제품의 `Numbering` 은 그
이름을 담지 않는다). 들여쓰기는 그 정의를 가리키는 `numId` 의 것을 쓴다.

모든 문서를 지금 제품으로 한 번, 덩이를 넣은 제품으로 한 번 변환해 Markdown 을
줄로 맞댄다(`difflib` · autojunk 끔). 셈은 **바뀐 줄**(지운 줄 · 더한 줄)이고 글자의
출력 횟수가 아니다 (§6.6 — 이 도구는 0번 · 1번 · 2번 이상을 세지 않는다).

## D2 — 뿌리 관계

`zipfile` 로 `_rels/.rels` 를 읽어(제품을 쓰지 않는다) 관계마다 종류와 대상을 센다.
제품은 본문을 `word/document.xml` 이라는 **이름**으로 읽고(F-11) 문서 속성을
`docProps/{core,app,custom}.xml` 이라는 이름으로 읽는다. 그래서 뿌리 관계가 출력에
닿는 길은 그 이름과 대상이 다른 자리뿐이다 — 그 자리를 센다. 문서 속성이 출력에
닿는지는 이 도구가 재지 않는다(그 판단은 보고가 한다).
"""

from __future__ import annotations

import difflib
import hashlib
import inspect
import os
import posixpath
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
USAGE = ("사용법: q59b_d.py --src <사본의 03_src> --tree <묶음 해시> "
         "<경로 목록 파일> <결과 .txt>")


def _take(argv):
    opts, rest, index = {}, [], 0
    while index < len(argv):
        if argv[index] in ("--src", "--tree") and index + 1 < len(argv):
            opts[argv[index]] = argv[index + 1]
            index += 2
            continue
        rest.append(argv[index])
        index += 1
    return opts, rest


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q135_cases.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라 뺀다.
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


_OPTS, _REST = _take(sys.argv[1:])
if "--src" not in _OPTS or "--tree" not in _OPTS or len(_REST) != 2:
    raise SystemExit(USAGE)
SRC = os.path.realpath(_OPTS["--src"])
if SRC == os.path.realpath(REPO) or SRC.startswith(
        os.path.realpath(REPO) + os.sep):
    raise SystemExit("--src 가 저장소 안이다 — 작업 트리를 겨눴다")
SRC_HASH = tree_hash(SRC)
if SRC_HASH != _OPTS["--tree"] and not SRC_HASH.startswith(_OPTS["--tree"]):
    raise SystemExit("--src 의 묶음 해시가 %s 다 (--tree %s)"
                     % (SRC_HASH, _OPTS["--tree"]))
sys.path.insert(0, SRC)

from word2md import parse                                   # noqa: E402
from word2md.__main__ import convert                        # noqa: E402

if not os.path.realpath(parse.__file__).startswith(SRC + os.sep):
    raise SystemExit("word2md 가 --src 밖에서 왔다: %s" % parse.__file__)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/package/2006/relationships}"
OFFICE = "officeDocument"
PROPS = {"core-properties": "docProps/core.xml",
         "extended-properties": "docProps/app.xml",
         "custom-properties": "docProps/custom.xml"}


# ── D1 ──────────────────────────────────────────────────────────────────

def _defines(data):
    """`w:styleLink` 의 이름 → 그것을 선언한 `abstractNumId`. 원문에서 읽는다."""
    out = {}
    if not data:
        return out
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return out
    for node in root.findall(W + "abstractNum"):
        link = node.find(W + "styleLink")
        if link is not None and link.get(W + "val"):
            out.setdefault(link.get(W + "val"), node.get(W + "abstractNumId",
                                                         ""))
    return out


ROUTES = []          # 문서 하나 동안 — (numId, 길) · 길은 styles · ecma · 없음

_HEAD = "    indents = _lvl_indents(data)\n"
_AFTER = "        levels = _NUMBERING.levels(num_id)\n"
_ANCHOR = "        out.append(ir0.NumDef(\n"
_BLOCK = """\
        if _q59b_empty:
            _q59b_route = "styles" if levels else "없음"
            _q59b_ecma, _q59b_at = {}, ""
            _hop, _seen = _NUMBERING.link_of(num_id), set()
            while _hop and _hop not in _seen:
                _seen.add(_hop)
                _target = _q59b_defines.get(_hop)
                if _target is None:
                    break
                _got = dict(_NUMBERING._abstract.get(_target, {}))
                if _got:
                    _q59b_ecma, _q59b_at = _got, _target
                    break
                _hop = _NUMBERING._link.get(_target, "")
            _Q59B_ROUTES.append((num_id, _q59b_route if levels or not
                                 _q59b_ecma else "ecma",
                                 _q59b_same(levels, _q59b_ecma)))
            if not levels and _q59b_ecma and _Q59B_PATCH:
                levels = _q59b_ecma
                source = next((one for one in sorted(
                    _NUMBERING.ids(), key=lambda s: (len(s), s))
                    if _NUMBERING.abstract(one) == _q59b_at), num_id)
"""


def _same(levels, ecma) -> str:
    """지금 길의 수준과 ECMA 길의 수준이 같은가 — 수준마다 `numFmt` · `lvlText` · 시작."""
    if not levels or not ecma:
        return "한쪽 없음"
    sign = lambda one: {index: (lvl.fmt, lvl.text, lvl.start)   # noqa: E731
                        for index, lvl in one.items()}
    return "같다" if sign(levels) == sign(ecma) else "다르다"


def _install():
    """`parse._num_defs` 를 덩이가 든 판으로 바꾼다. 켜고 끄는 것은 `_Q59B_PATCH`."""
    code = inspect.getsource(parse._num_defs)
    for piece in (_HEAD, _AFTER, _ANCHOR):
        if code.count(piece) != 1:
            raise SystemExit("사본의 `_num_defs` 에 바꿀 줄이 한 번 있지 않다: %r"
                             % piece)
    code = code.replace(_HEAD, _HEAD + "    _q59b_defines = _q59b_read(data)\n")
    code = code.replace(_AFTER, _AFTER + "        _q59b_empty = (not levels and "
                                         "bool(_NUMBERING.link_of(num_id)))\n")
    code = code.replace(_ANCHOR, _BLOCK + _ANCHOR)
    space = parse.__dict__
    space["_q59b_read"] = _defines
    space["_q59b_same"] = _same
    space["_Q59B_ROUTES"] = ROUTES
    space["_Q59B_PATCH"] = False
    exec(compile(code, parse.__file__, "exec"), space)       # noqa: S102


def _run(path, patch: bool):
    parse.__dict__["_Q59B_PATCH"] = patch
    del ROUTES[:]
    try:
        text, _ = convert(path)
    except Exception as exc:                                # noqa: BLE001
        return None, "%s: %s" % (type(exc).__name__, exc), list(ROUTES)
    return text, "", list(ROUTES)


def _changed(old: str, new: str):
    """`(지운 줄, 더한 줄)` — 줄로 맞댄다."""
    gone, came = [], []
    matcher = difflib.SequenceMatcher(None, old.split("\n"), new.split("\n"),
                                      autojunk=False)
    lines_a, lines_b = old.split("\n"), new.split("\n")
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag in ("replace", "delete"):
            gone.extend(lines_a[a0:a1])
        if tag in ("replace", "insert"):
            came.extend(lines_b[b0:b1])
    return gone, came


def _listy(line: str) -> str:
    body = line.lstrip(" ")
    if body[:2] in ("- ", "* ", "+ "):
        return "글머리 줄"
    head = body.split(" ", 1)[0]
    if head[:-1].isdigit() and head[-1:] in (".", ")") and " " in body:
        return "번호 줄"
    return "그 밖"


def _uses(path, nums, out) -> None:
    """그 `numId` 들을 실효로 쓰는 문단을 목록 갈래(`bullet` · `ordered`)로 센다."""
    from word2md.dla import numbers, pipeline, walk      # noqa: PLC0415
    parse.__dict__["_Q59B_PATCH"] = False
    doc = parse.parse(path)
    labels = {one.path: one for one in pipeline.run(doc).blocks}
    for site in walk.paragraphs(doc) + walk.parts(doc):
        got = numbers.effective(site.para)
        if got is None or got[0] not in nums:
            continue
        one = labels.get(site.path)
        key = one.detail if one is not None else "라벨 없음"
        out[key] = out.get(key, 0) + 1


# ── D2 ──────────────────────────────────────────────────────────────────

def _root_rels(path):
    """뿌리 관계 — `[(종류, 대상, 외부인가)]`. 관계 파일이 없으면 None."""
    try:
        with zipfile.ZipFile(path) as archive:
            if "_rels/.rels" not in archive.namelist():
                return None, set(archive.namelist())
            data = archive.read("_rels/.rels")
            names = set(archive.namelist())
    except (zipfile.BadZipFile, OSError):
        return None, set()
    out = []
    for node in ET.fromstring(data).findall(R + "Relationship"):
        kind = (node.get("Type") or "").rsplit("/", 1)[-1]
        raw = node.get("Target") or ""
        external = (node.get("TargetMode") or "") == "External"
        out.append((kind, posixpath.normpath(raw).lstrip("/"), external))
    return out, names


def main() -> int:
    listing, dest = _REST
    with open(listing, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle if line.strip()]
    with open(listing, "rb") as handle:
        list_sha = hashlib.sha256(handle.read()).hexdigest()
    _install()
    lines = ["# Q-59b D — F-60 · Q-40 이 지금 출력을 틀리게 내는가 (측정 전용)",
             "",
             "03_src 묶음 해시 %s" % SRC_HASH,
             "경로 목록 sha256 %s · %d줄" % (list_sha, len(paths)),
             "도구 05_external/tools/q59b_d.py", ""]

    # D1
    routes = {"styles": 0, "ecma": 0, "없음": 0}
    route_docs = {"styles": set(), "ecma": set(), "없음": set()}
    agree = {}
    uses = {}
    changed, failed = [], []
    gone_kind, came_kind = {}, {}
    for path in paths:
        base, why, seen = _run(path, False)
        if base is None:
            failed.append((path, why))
            continue
        for _num, route, same in seen:
            routes[route] += 1
            route_docs[route].add(path)
            agree[same] = agree.get(same, 0) + 1
        if seen:
            _uses(path, {num for num, _route, _same in seen}, uses)
        moved, _why, _seen = _run(path, True)
        if moved != base:
            gone, came = _changed(base, moved)
            changed.append((path, len(gone), len(came)))
            for one in gone:
                gone_kind[_listy(one)] = gone_kind.get(_listy(one), 0) + 1
            for one in came:
                came_kind[_listy(one)] = came_kind.get(_listy(one), 0) + 1
    lines.append("## D1 · F-60 — `w:numStyleLink` 의 ECMA 길 (`w:styleLink`)")
    lines.append("")
    lines.append("변환 %d · 실패 %d" % (len(paths) - len(failed), len(failed)))
    for path, why in failed:
        lines.append("   실패  %s  %s" % (path, why))
    lines.append("")
    lines.append("수준이 빈 `numId` 가운데 `w:numStyleLink` 를 가진 것 — 길마다 (num 정의 수 · 문서 수)")
    lines.append("")
    lines.append("| 길 | num 정의 | 문서 |")
    lines.append("|---|---:|---:|")
    for route, label in (("styles", "지금 길(`styles.xml`)로 닿는다"),
                         ("ecma", "지금 길로 못 닿고 ECMA 길로만 닿는다"),
                         ("없음", "어느 길로도 못 닿는다")):
        lines.append("| %s | %d | %d |" % (label, routes[route],
                                           len(route_docs[route])))
    lines.append("")
    lines.append("두 길이 함께 닿는 정의에서 수준(`numFmt` · `lvlText` · 시작)이 — %s"
                 % " · ".join("%s %d" % kv for kv in sorted(agree.items())))
    lines.append("그 `numId` 를 쓰는 문단 (본문 · 파트 · 목록 갈래) — %s"
                 % (" · ".join("%s %d" % kv for kv in sorted(uses.items()))
                    or "0"))
    lines.append("")
    lines.append("ECMA 길을 더한 제품 — 출력이 바뀐 문서 %d" % len(changed))
    for path, gone, came in changed:
        lines.append("   %s  지운 줄 %d · 더한 줄 %d" % (path, gone, came))
    lines.append("")
    lines.append("바뀐 줄의 꼴 — 지운 줄 %s · 더한 줄 %s"
                 % (" · ".join("%s %d" % kv for kv in sorted(gone_kind.items()))
                    or "0",
                    " · ".join("%s %d" % kv for kv in sorted(came_kind.items()))
                    or "0"))
    lines.append("")

    # D2
    docs = with_rels = 0
    office_same, office_other, office_none = [], [], []
    props_other = []
    kinds = {}
    for path in paths:
        docs += 1
        rels, names = _root_rels(path)
        if rels is None:
            office_none.append(path)
            continue
        with_rels += 1
        office = [target for kind, target, ext in rels
                  if kind == OFFICE and not ext]
        if office == ["word/document.xml"]:
            office_same.append(path)
        elif office:
            office_other.append((path, office,
                                 "word/document.xml" in names))
        else:
            office_none.append(path)
        for kind, target, ext in rels:
            kinds[kind] = kinds.get(kind, 0) + 1
            if kind in PROPS and not ext and target != PROPS[kind]:
                props_other.append((path, kind, target))
    lines.append("## D2 · Q-40 — 뿌리 관계 `_rels/.rels`")
    lines.append("")
    lines.append("경로 %d · 뿌리 관계가 있는 것 %d" % (docs, with_rels))
    lines.append("관계 종류 — %s" % " · ".join(
        "%s %d" % kv for kv in sorted(kinds.items())))
    lines.append("")
    lines.append("| 본문(`officeDocument`)의 대상 | 경로 |")
    lines.append("|---|---:|")
    lines.append("| `word/document.xml` — 제품이 이름으로 읽는 자리와 같다 | %d |"
                 % len(office_same))
    lines.append("| 다른 자리 — 제품이 본문을 못 찾는다 (F-11) | %d |"
                 % len(office_other))
    lines.append("| 관계가 없거나 본문 관계가 없다 | %d |" % len(office_none))
    for path, office, has_default in office_other:
        with open(path, "rb") as handle:
            digest = hashlib.sha256(handle.read()).hexdigest()
        lines.append("   %s  대상 %s · `word/document.xml` %s · sha256 %s"
                     % (path, office, "있다" if has_default else "없다",
                        digest[:16]))
    lines.append("")
    lines.append("문서 속성(`core` · `app` · `custom`)의 대상이 제품이 읽는 이름과 다른 관계 %d"
                 % len(props_other))
    for path, kind, target in props_other:
        lines.append("   %s  %s → %s" % (path, kind, target))
    lines.append("")
    with open(dest, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    sys.stderr.write("사본 %s\n" % SRC)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
