# -*- coding: utf-8 -*-
"""Q-142 — 인용의 들여쓰기 갈래를 지우면 무엇이 바뀌는가. **측정 전용**이다.

    # 사본마다 한 번 — 변환하며 받은 것을 디렉터리에 적는다
    python3 -I -B 05_external/tools/q142_quotes.py dump \\
        --src <사본의 03_src> --tree <묶음 해시> <경로 목록> <적을 디렉터리>

    # 둘을 견주어 결과를 쓴다 — 제품을 import 하지 않는다
    python3 -I -B 05_external/tools/q142_quotes.py report \\
        <A 디렉터리> <B 디렉터리> <결과 .txt> [--again D] [--patch F] \\
        [--hashes-a F] [--hashes-b F] [--hashes-wt F] \\
        [--harness DA DB] [--golden LA LB] [--also <다른 경로 목록>]

`--also` 는 분모를 둘로 적을 때 쓴다 — 그 목록의 지문과, 이 측정 목록에만
있는 경로 가운데 출력이 바뀐 문서 수를 함께 적는다.

제품 · 검사기를 바꾸지 않는다. 끝값은 언제나 0 이다 — 판정은 결과 파일에
쓰고 종료 코드로 내지 않는다.

A 는 기준 커밋 그대로의 사본이고 B 는 `dla/quotes.py` 의 `label` 에서
**들여쓰기 갈래**(`here > best` → `source="indent"`)만 지운 사본이다. 선언
갈래(`style.key == "quote"`)는 그대로다.

## 제품은 git archive 사본으로 읽는다

`dump` 의 `--src` 는 `git archive <커밋> 03_src` 로 꺼낸 사본의 `03_src` 다.
`--src` · `--tree` 는 제품을 import 하기 전에 `sys.argv` 에서 꺼낸다. 다음
가운데 하나면 스스로 멈춘다 (`q135_cases.py` 와 같은 규칙).

    ㉠ `--src` 가 이 저장소 안이다 — 작업 트리를 겨눴다
    ㉡ `--src` 를 git 의 tree 객체 규칙으로 다시 센 해시가 `--tree` 와 다르다
    ㉢ import 된 `word2md` 가 `--src` 밖에서 왔다

적는 것에는 사본의 자리를 넣지 않고 다시 센 묶음 해시를 넣는다. 목록의 상대
경로는 저장소 뿌리에서 연다. 결과의 문서 이름은 NFC 경로이고, 받은 코퍼스의
해시 이름은 앞 16 글자다 (`q135_cases._short`).

`dump` 가 문서마다 적는 것 — 변환 출력(`md/`), DLA 덤프(`pipeline.dump` ·
`dla/`), IR₂ 블록 표(`ir2/` — 종류 · `src` · 깊이), 그리고 `docs.jsonl` 의 한
줄(출력 해시 · DQ 라벨 · 아래 참고 갈래의 문단). 변환은 `__main__.convert`
그대로이고 `pipeline.run` · `lower.lower` 를 감싸 그 결과를 받기만 한다.

## 세는 것

    라벨    DQ 의 `QuoteLabel` — 원천(`declared` · `indent`)별
    태그    DR 의 정제 노드 가운데 태그가 `quote` 인 것 — 같은 문단에 캡션 ·
            표 · 제목 라벨이 있으면 그쪽이 덮는다 (`refined.build`)
    IR₂     ℓ 이 낸 `ir2.BlockQuote` — 모든 깊이
    출력    Markdown 의 `>` 블록 — 줄 머리(들여쓰기 · 목록 표지 뒤)가 `>`
            와 공백(또는 줄 끝)인 줄이 이어진 묶음. 목록 표지가 있는 줄은 새
            묶음을 연다

라벨 하나가 IR₂ 에 놓인 횟수를 세 갈래(0번 · 1번 · 2번 이상)로 센다 (AGENTS
§6.6) — 그 라벨의 문단 경로를 `src` 로 가진 `BlockQuote` 의 수다. 0번이면
DR 태그와 같은 `src` 의 IR₂ 블록 종류를 함께 적는다.

## 바뀐 줄의 갈래

줄 수가 같으면 같은 번째 줄끼리, 다르면 `difflib` 의 맞춤으로 짝짓는다.

    표지          A 줄 = 인용 표지(`> `) + B 줄
    표지 + 강조   표지를 걷은 A 줄과 B 줄이 `*` 와 막음 `\\` 를 지우면 같다 —
                  인용 줄은 줄 전체를 감싼 강조를 벗기므로(`lower._unmark`)
                  B 에서 그 강조와 줄 머리 막음이 되살아난다
    그 밖         위 둘이 아니다 — 다른 판정이 따라 바뀐 것

DLA 덤프도 견준다 — `DQ` 줄 말고 바뀐 줄이 A 의 들여쓰기 라벨 경로의 `DR`
줄뿐인가.

## 글자 보존

바뀐 문서마다 두 눈으로 본다.

    낱말    A 의 인용 표지를 걷고 공백으로 자른 낱말의 다중집합 = B 의 것
    글자    `*` 와 막음 `\\` 를 지우고 공백을 뺀 글자의 다중집합이 같다

## 참고 — 선언 갈래가 보지 않는 인용 스타일

선언 갈래는 문단 스타일의 `key`(`w:name` — 스타일에 이름이 없으면 사슬에서
물려받은 이름)만 본다. `word/styles.xml` 을 `zipfile` · `xml.etree` 로 따로
읽어 문단의 `pStyle`(없거나 styles.xml 에 없으면 기본 문단 스타일)에서
`basedOn` 사슬을 걷고 두 갈래를 센다. 본문과 표 칸의 문단을 본다.

    intensequote   문단 스타일 자신의 이름이 `Intense Quote`
    사슬에 quote   사슬의 조상(자신 제외) 가운데 이름이 `Quote` 인 것이 있다
"""

from __future__ import annotations

import argparse
import collections
import difflib
import hashlib
import json
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = ("사용법: q142_quotes.py dump --src <사본의 03_src> --tree <묶음 해시> "
         "<경로 목록> <적을 디렉터리>\n"
         "       q142_quotes.py report <A> <B> <결과 .txt> [선택 …]")
CASES = ("L1_naive_spec", "L1_spec02", "L2_complex_spec", "L2_math_spec")
MARKED = "표지"
EMPHASIS = "표지 + 강조 · 막음"
OTHER = "그 밖"


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q135_cases.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라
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

    `q135_cases._print_of` 와 같다 — 목록 파일의 자리 · 차례 · NFC/NFD 에
    기대지 않는다.
    """
    joined = "\n".join(sorted(_nfc(p) for p in paths))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def _paths(listfile: str):
    with open(listfile, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip()]


def _key(name: str) -> str:
    """`ir0.StyleRef.key` 와 같은 정규형 — 소문자로 모으고 공백을 없앤다."""
    return "".join(name.lower().split())


# ── 참고 갈래 — styles.xml 을 따로 읽는다 ───────────────────────────────


def _styles(path: str):
    """`styleId → (w:name, basedOn)` 과 기본 문단 스타일의 `styleId`."""
    try:
        with zipfile.ZipFile(path) as archive:
            data = archive.read("word/styles.xml")
        root = ET.fromstring(data)
    except (KeyError, OSError, zipfile.BadZipFile, ET.ParseError):
        return {}, ""
    space = root.tag[:root.tag.index("}") + 1] if root.tag[:1] == "{" else ""
    table, default = {}, ""
    for node in root.findall(space + "style"):
        ident = node.get(space + "styleId") or ""
        name = node.find(space + "name")
        based = node.find(space + "basedOn")
        table[ident] = (name.get(space + "val", "") if name is not None else "",
                        based.get(space + "val", "") if based is not None
                        else "")
        flag = node.get(space + "default")
        if (not default and (node.get(space + "type") or "paragraph")
                == "paragraph" and flag not in (None, "0", "false", "off")):
            default = ident
    return table, default


def _chain(table, default: str, ident: str):
    """문단 스타일에서 `basedOn` 을 따라 걷은 `styleId` 열 (자신부터)."""
    chain, seen = [], set()
    current = ident if ident in table else default
    while current and current in table and current not in seen:
        chain.append(current)
        seen.add(current)
        current = table[current][1]
    return chain


def _reference(table, default: str, sites):
    """참고 갈래의 문단 — `[경로, 컨테이너, 갈래, 사슬 이름]` 의 열."""
    out = []
    for site in sites:
        chain = _chain(table, default, site.para.style.ident)
        if not chain:
            continue
        names = [table[ident][0] for ident in chain]
        kinds = []
        if _key(names[0]) == "intensequote":
            kinds.append("intensequote")
        if "quote" in [_key(name) for name in names[1:]]:
            kinds.append("chain")
        if kinds:
            out.append([site.path, site.container, "+".join(kinds),
                        " > ".join(names)])
    return out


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
    if (not src or not tree or len(rest) != 2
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
    return src, got, rest


def _ir2_rows(nodes, depth: int, out: list) -> None:
    """IR₂ 블록 노드를 `(종류, src, 깊이)` 로. 인라인으로는 내려가지 않는다."""
    for node in nodes:
        out.append((type(node).__name__, getattr(node, "src", ""), depth))
        for field in ("blocks", "items"):
            inner = getattr(node, field, None)
            if inner:
                _ir2_rows(inner, depth + 1, out)
        inner = getattr(node, "inner", None)
        if inner is not None:
            _ir2_rows((inner,), depth + 1, out)


def dump(argv) -> int:
    """사본 하나로 목록을 변환하며 받은 것을 적는다."""
    src, tree, (listfile, target) = _take(argv)
    import word2md                                       # noqa: E402
    where = os.path.realpath(list(word2md.__path__)[0])
    if not where.startswith(src + os.sep):
        raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % where)
    sys.stderr.write("word2md <- %s\n" % where)
    from word2md import lower                            # noqa: E402
    from word2md.__main__ import convert                 # noqa: E402
    from word2md.dla import pipeline, walk               # noqa: E402

    seen = {}
    run, low = pipeline.run, lower.lower

    def run_spy(doc, *args, **kwargs):
        labels = run(doc, *args, **kwargs)
        seen["doc"], seen["labels"] = doc, labels
        return labels

    def low_spy(doc, result, pen):
        made = low(doc, result, pen)
        seen["ir2"] = made
        return made

    pipeline.run = run_spy
    lower.lower = low_spy

    names = _paths(listfile)
    for sub in ("md", "dla", "ir2"):
        os.makedirs(os.path.join(target, sub), exist_ok=True)
    failed = 0
    with open(os.path.join(target, "docs.jsonl"), "w",
              encoding="utf-8") as rows:
        for index, name in enumerate(names):
            full = name if os.path.isabs(name) else os.path.join(ROOT, name)
            seen.clear()
            row = {"i": index, "path": _nfc(name)}
            try:
                markdown, blobs = convert(full)
            except Exception as exc:                     # noqa: BLE001
                failed += 1
                row["error"] = type(exc).__name__
                rows.write(json.dumps(row, ensure_ascii=False) + "\n")
                continue
            doc, labels = seen["doc"], seen["labels"]
            row["sha"] = hashlib.sha256(markdown.encode("utf-8")).hexdigest()
            row["media"] = hashlib.sha256(
                b"".join(k.encode("utf-8") + v
                         for k, v in sorted(blobs.items()))).hexdigest()[:16]
            sites = walk.paragraphs(doc)
            paras = {site.path: site.para for site in sites}
            row["dq"] = [[item.path, item.source, item.indent,
                          paras[item.path].style.name
                          if item.path in paras else "",
                          paras[item.path].style.ident
                          if item.path in paras else ""]
                         for item in labels.quotes]
            table, default = _styles(full)
            row["ref"] = _reference(table, default, sites)
            made = []
            _ir2_rows(seen["ir2"].blocks, 0, made)
            stem = "%04d" % index
            with open(os.path.join(target, "md", stem + ".md"), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write(markdown)
            with open(os.path.join(target, "dla", stem + ".txt"), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write(pipeline.dump(labels))
            with open(os.path.join(target, "ir2", stem + ".tsv"), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write("".join("%s\t%s\t%d\n" % one for one in made))
            rows.write(json.dumps(row, ensure_ascii=False) + "\n")
            if (index + 1) % 50 == 0:
                sys.stderr.write("  … %d/%d\n" % (index + 1, len(names)))
    meta = {"tree": tree, "paths": len(names), "failed": failed,
            "print": _print_of(names)}
    with open(os.path.join(target, "meta.json"), "w",
              encoding="utf-8") as handle:
        json.dump(meta, handle, ensure_ascii=False)
    print("문서 %d · 실패 %d · 03_src %s → %s"
          % (len(names), failed, tree, target))
    return 0


# ── report — 제품을 import 하지 않는다 ─────────────────────────────────────

_QLINE = re.compile(r"^(?P<lead>[ ]*(?:(?:[-*+]|\d{1,9}[.)])[ ]+)?)>(?: |$)")
_ITEM = re.compile(r"^[ ]*(?:[-*+]|\d{1,9}[.)])[ ]+")
_ESC = re.compile(r"\\([!-/:-@\[-`{-~])")


def _quote_blocks(text: str) -> int:
    """출력의 `>` 블록 수 — 이어진 인용 줄의 묶음. 목록 표지 줄은 새 묶음."""
    count, inside = 0, False
    for line in text.split("\n"):
        hit = _QLINE.match(line)
        if hit and (not inside or _ITEM.match(line)):
            count += 1
        inside = bool(hit)
    return count


def _unquote(line: str):
    """인용 표지를 걷은 줄. 인용 줄이 아니면 `None`."""
    hit = _QLINE.match(line)
    if not hit:
        return None
    return hit.group("lead") + line[hit.end():]


def _bare(lines) -> str:
    """줄마다 인용 표지를 걷은 글."""
    return "\n".join(line if _unquote(line) is None else _unquote(line)
                     for line in lines)


def _flat(text: str) -> str:
    """막음 `\\` 를 풀고 `*` 를 지운다 — 강조 · 막음 표지를 보지 않는 눈."""
    return _ESC.sub(r"\1", text).replace("*", "")


def _kind(a: str, b: str):
    """바뀐 줄 한 쌍의 갈래와 (강조가 다른가, 막음이 다른가)."""
    bare = _unquote(a)
    if bare is not None and bare == b:
        return MARKED, (False, False)
    if bare is not None and _flat(bare) == _flat(b):
        return EMPHASIS, (bare.count("*") != b.count("*"),
                          bare.count("\\") != b.count("\\"))
    return OTHER, (False, False)


def _pairs(a_lines, b_lines):
    """바뀐 줄의 짝과 짝짓지 못한 줄 수."""
    if len(a_lines) == len(b_lines):
        return [(n, x, y) for n, (x, y) in enumerate(zip(a_lines, b_lines), 1)
                if x != y], 0
    pairs, odd = [], 0
    matcher = difflib.SequenceMatcher(None, a_lines, b_lines, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace" and i2 - i1 == j2 - j1:
            pairs.extend((i1 + k + 1, a_lines[i1 + k], b_lines[j1 + k])
                         for k in range(i2 - i1))
        else:
            odd += max(i2 - i1, j2 - j1)
    return pairs, odd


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


def _ir2(folder: str, index: int):
    rows = []
    for line in _read(folder, "ir2", index, ".tsv").splitlines():
        kind, src, depth = line.split("\t")
        rows.append((kind, src, int(depth)))
    return rows


def _dla(folder: str, index: int):
    """DLA 덤프를 `DQ` 줄과 그 밖의 줄로."""
    quotes, rest = [], []
    for line in _read(folder, "dla", index, ".txt").splitlines():
        (quotes if line.startswith("DQ ") else rest).append(line)
    return quotes, rest


def _dr(line: str):
    """`DR` 줄 → (경로, 태그, 속성). `pipeline.dump` 의 열 차례다."""
    parts = line.split()
    return parts[1], parts[2], parts[5]


def _tags(rest):
    """DLA 덤프의 `DR` 줄 → `{경로: 태그}`."""
    out = {}
    for line in rest:
        if line.startswith("DR "):
            parts = line.split()
            out[parts[1]] = parts[2]
    return out


def _hashes(path: str):
    """`convert_hashes.py` 출력 → `(NFC 파일 이름, 출력 해시 32, 미디어 16)` 의 다중집합."""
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
        (_nfc(os.path.basename(d["path"])),
         d["sha"][:32] if "sha" in d else "ERROR " + d["error"],
         d.get("media", "")) for d in docs)


def _distinct(paths) -> int:
    """경로 묶음의 **고유 바이트** 문서 수 — 목록에 같은 바이트의 경로가 있다."""
    seen = set()
    for path in paths:
        with open(os.path.join(ROOT, path), "rb") as handle:
            seen.add(hashlib.sha256(handle.read()).hexdigest())
    return len(seen)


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
            hit = re.match(r"^   절 경로 정확도\s+(\d+)/(\d+) = ([0-9.]+)$", line)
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
    """하네스 JSON → 케이스마다 지표."""
    out = {}
    for case in CASES:
        with open(os.path.join(folder, case, "report.json"),
                  encoding="utf-8") as handle:
            got = json.load(handle)
        engine = [e for e in got["engines"] if e["engine"] == "word2md"][0]
        score = engine["scores"]
        assets = engine["stats"].get("assets") or {}
        status = {f["id"]: f["status"] for f in engine["features"]}
        count = collections.Counter(status.values())
        recovered = assets.get("recovered")
        expected = assets.get("expected")
        blocks = engine["stats"].get("blocks") or {}
        out[case] = {
            "quotes": "%s · %s" % (blocks.get("golden", {}).get("quotes"),
                                   blocks.get("actual", {}).get("quotes")),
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


def _count(docs, pick):
    """`pick(doc)` 의 합과 그것이 0 이 아닌 문서 수."""
    values = [pick(d) for d in docs if "sha" in d]
    return sum(values), sum(1 for v in values if v)


def report(argv) -> int:
    ap = argparse.ArgumentParser(prog="q142_quotes.py report")
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("out")
    ap.add_argument("--again")
    ap.add_argument("--patch")
    ap.add_argument("--hashes-a")
    ap.add_argument("--hashes-b")
    ap.add_argument("--hashes-wt")
    ap.add_argument("--harness", nargs=2)
    ap.add_argument("--golden", nargs=2)
    ap.add_argument("--also")
    args = ap.parse_args(argv)

    meta_a, docs_a = _load(args.a)
    meta_b, docs_b = _load(args.b)
    if [d["path"] for d in docs_a] != [d["path"] for d in docs_b]:
        raise SystemExit("A 와 B 의 목록이 다르다")
    lines = []
    w = lines.append

    w("# Q-142 — 인용: 들여쓰기 추론을 없애고 선언만 인용으로 낼 때 바뀌는 것 "
      "(측정 전용)")
    w("")
    w("A 03_src 묶음 해시 %s (기준 그대로) · B 03_src 묶음 해시 %s "
      "(A + 아래 diff)" % (meta_a["tree"], meta_b["tree"]))
    w("목록 — 경로 %d · 지문 %s · 실패 A %d / B %d"
      % (meta_a["paths"], meta_a["print"], meta_a["failed"],
         meta_b["failed"]))
    w("도구 05_external/tools/q142_quotes.py · 문서 차례는 NFC 경로 차례")
    w("")
    if args.patch:
        with open(args.patch, encoding="utf-8") as handle:
            patch = handle.read().splitlines()
        body = [line for line in patch
                if not line.startswith(("---", "+++"))]
        w("## B 의 수정 — `03_src/word2md/dla/quotes.py`")
        w("")
        w("지운 줄 %d · 더한 줄 %d"
          % (sum(1 for x in body if x.startswith("-")),
             sum(1 for x in body if x.startswith("+"))))
        w("")
        w("    --- a/03_src/word2md/dla/quotes.py")
        w("    +++ b/03_src/word2md/dla/quotes.py")
        for line in body:
            w("    " + line)
        w("")

    pairs = list(zip(docs_a, docs_b))
    good = [(a, b) for a, b in pairs if "sha" in a and "sha" in b]
    changed = [(a, b) for a, b in good if a["sha"] != b["sha"]]
    media = [(a, b) for a, b in good if a["media"] != b["media"]]

    # ── 문서마다 견준다 ───────────────────────────────────────────────
    per = {}
    shape = collections.Counter()
    shape_docs = collections.defaultdict(set)
    sub = collections.Counter()
    odd_docs, odd_lines, examples = set(), 0, []
    same_count = 0
    words_same = glyph_same = 0
    glyph_diff = []
    label_out = {"A": collections.Counter(), "B": collections.Counter()}
    zero_why = {"A": collections.Counter(), "B": collections.Counter()}
    zero_rows = {"A": [], "B": []}
    many_rows = {"A": [], "B": []}
    became = collections.Counter()
    non_text = []
    stray = {"A": 0, "B": 0}
    bq_top = {"A": [0, set()], "B": [0, set()]}
    bq_in = {"A": [0, set()], "B": [0, set()]}
    tagged = {"A": [0, set()], "B": [0, set()]}
    out_blocks = {"A": [0, set()], "B": [0, set()]}
    out_vs_ir2 = {"A": [], "B": []}
    dla_extra, dla_quote_rows, dla_only_docs = [], collections.Counter(), []
    dq_extra = []
    ref_rows = []
    indent_styles = collections.Counter()
    for a, b in good:
        index, path = a["i"], a["path"]
        info = {"A": {}, "B": {}}
        for side, folder, d in (("A", args.a, a), ("B", args.b, b)):
            ir2 = _ir2(folder, index)
            quotes_dla, rest = _dla(folder, index)
            tags = _tags(rest)
            text = _read(folder, "md", index, ".md")
            blocks = collections.Counter(src for kind, src, _ in ir2
                                         if kind == "BlockQuote")
            kinds = collections.defaultdict(list)
            for kind, src, _ in ir2:
                kinds[src].append(kind)
            labelled = {row[0] for row in d["dq"]}
            for row in d["dq"]:
                n = blocks.get(row[0], 0)
                label_out[side][(row[1], min(n, 2))] += 1
                if not n:
                    tag = tags.get(row[0], "")
                    made = ",".join(sorted(set(kinds.get(row[0], [])))) or "없음"
                    zero_why[side][(row[1], tag, made)] += 1
                    zero_rows[side].append((path, row[0], row[1], tag, made))
                if n > 1:
                    many_rows[side].append((path, row[0], row[1], n))
            stray[side] += sum(n for src, n in blocks.items()
                               if src not in labelled)
            top = sum(1 for kind, _, depth in ir2
                      if kind == "BlockQuote" and depth == 0)
            inner = sum(1 for kind, _, depth in ir2
                        if kind == "BlockQuote" and depth > 0)
            for box, value in ((bq_top, top), (bq_in, inner)):
                box[side][0] += value
                if value:
                    box[side][1].add(path)
            quote_tags = sum(1 for tag in tags.values() if tag == "quote")
            tagged[side][0] += quote_tags
            if quote_tags:
                tagged[side][1].add(path)
            seen_blocks = _quote_blocks(text)
            out_blocks[side][0] += seen_blocks
            if seen_blocks:
                out_blocks[side][1].add(path)
            if seen_blocks != top + inner:
                out_vs_ir2[side].append((path, seen_blocks, top + inner))
            info[side] = {"text": text, "tags": tags, "dq": quotes_dla,
                          "rest": rest, "kinds": kinds, "blocks": blocks,
                          "quote_blocks": seen_blocks, "ir2": top + inner}
        indent_paths = {row[0] for row in a["dq"] if row[1] == "indent"}
        for one in sorted(indent_paths):
            became[(",".join(sorted(set(info["A"]["kinds"].get(one, []))))
                    or "없음",
                    ",".join(sorted(set(info["B"]["kinds"].get(one, []))))
                    or "없음")] += 1
        for row in a["dq"]:
            if row[1] == "indent":
                indent_styles[row[3] if row[3] else
                              "(이름 없음 · pStyle %s)" % (row[4] or "없음")] += 1

        # DLA 덤프 — DQ 줄과 그 밖의 줄
        only_a = sorted(set(info["A"]["dq"]) - set(info["B"]["dq"]))
        only_b = sorted(set(info["B"]["dq"]) - set(info["A"]["dq"]))
        for line in only_a:
            if line.split()[2] != "indent":
                dq_extra.append((path, "A 에만", line))
        for line in only_b:
            dq_extra.append((path, "B 에만", line))
        rest_a, rest_b = info["A"]["rest"], info["B"]["rest"]
        moved = False
        if len(rest_a) != len(rest_b):
            dla_extra.append((path, "DQ 밖 줄 수 %d → %d"
                              % (len(rest_a), len(rest_b))))
            moved = True
        else:
            for x, y in zip(rest_a, rest_b):
                if x == y:
                    continue
                moved = True
                head = x.split()
                if (x.startswith("DR ") and y.startswith("DR ")
                        and head[1] in indent_paths
                        and y.split()[1] == head[1]):
                    dla_quote_rows[(head[2], y.split()[2])] += 1
                    after = _dr(y)
                    if after[1] != "text":
                        non_text.append((path, after[0], head[2], after[1],
                                         after[2]))
                else:
                    dla_extra.append((path, "%s ⇒ %s" % (x[:90], y[:90])))
        if moved and a["sha"] == b["sha"]:
            dla_only_docs.append(path)

        # 참고 갈래
        dq_a = {row[0]: row[1] for row in a["dq"]}
        dq_b = {row[0]: row[1] for row in b["dq"]}
        for row in a["ref"]:
            ref_rows.append((path, row[0], row[1], row[2], row[3],
                             dq_a.get(row[0], "없음"), dq_b.get(row[0], "없음"),
                             info["A"]["tags"].get(row[0], ""),
                             info["B"]["tags"].get(row[0], ""),
                             info["A"]["blocks"].get(row[0], 0),
                             info["B"]["blocks"].get(row[0], 0)))

        if a["sha"] == b["sha"]:
            continue
        a_lines = info["A"]["text"].split("\n")
        b_lines = info["B"]["text"].split("\n")
        if len(a_lines) == len(b_lines):
            same_count += 1
        found, odd = _pairs(a_lines, b_lines)
        if odd:
            odd_docs.add(path)
            odd_lines += odd
        kinds_here = collections.Counter()
        for number, x, y in found:
            kind, (star, esc) = _kind(x, y)
            kinds_here[kind] += 1
            shape[kind] += 1
            shape_docs[kind].add(path)
            if kind == EMPHASIS:
                sub[("강조" if star else "") + ("막음" if esc else "")] += 1
            if kind == OTHER and len(examples) < 12:
                examples.append((path, number, x, y))
        # 글자 보존 — 인용 표지는 양쪽에서 걷는다 (B 에도 선언 인용이 남는다)
        bare_a, bare_b = _bare(a_lines), _bare(b_lines)
        if collections.Counter(bare_a.split()) == collections.Counter(
                bare_b.split()):
            words_same += 1
        else:
            ga = collections.Counter(c for c in _flat(bare_a)
                                     if not c.isspace())
            gb = collections.Counter(c for c in _flat(bare_b)
                                     if not c.isspace())
            if ga == gb:
                glyph_same += 1
            else:
                glyph_diff.append((path, dict(ga - gb), dict(gb - ga)))
        per[path] = {
            "a": collections.Counter(row[1] for row in a["dq"]),
            "b": collections.Counter(row[1] for row in b["dq"]),
            "ir2": (info["A"]["ir2"], info["B"]["ir2"]),
            "out": (info["A"]["quote_blocks"], info["B"]["quote_blocks"]),
            "kinds": kinds_here, "odd": odd,
        }

    # ── 1. 바뀌는 문서 ─────────────────────────────────────────────────
    w("## 1. 바뀌는 문서")
    w("")
    w("출력 .md 바이트가 바뀐 문서 %d / %d (고유 바이트 %d) · 미디어가 바뀐 문서 %d"
      % (len(changed), len(good), _distinct([a["path"] for a, _ in changed]),
         len(media)))
    with_indent = {a["path"] for a, _ in good
                   if any(row[1] == "indent" for row in a["dq"])}
    moved_paths = {a["path"] for a, _ in changed}
    w("A 에 indent 라벨이 있는 문서 %d · 그 가운데 출력이 바뀐 문서 %d · "
      "indent 라벨이 없는데 출력이 바뀐 문서 %d"
      % (len(with_indent), len(with_indent & moved_paths),
         len(moved_paths - with_indent)))
    for path in sorted(with_indent - moved_paths,
                       key=lambda p: _nfc(p).encode("utf-8")):
        w("    indent 라벨이 있는데 출력이 같다 %s" % _short(path))
    for path in sorted(moved_paths - with_indent,
                       key=lambda p: _nfc(p).encode("utf-8")):
        w("    indent 라벨이 없는데 출력이 바뀌었다 %s" % _short(path))
    if args.also:
        other = {_nfc(p) for p in _paths(args.also)}
        mine = {a["path"] for a, _ in good}
        extra = sorted(mine - other, key=lambda p: p.encode("utf-8"))
        w("견준 목록 — 경로 %d · 지문 %s · 이 측정 목록에만 있는 경로 %d "
          "(그 가운데 출력이 바뀐 문서 %d) · 견준 목록에만 있는 경로 %d"
          % (len(other), _print_of(other), len(extra),
             len(set(extra) & moved_paths), len(other - mine)))
        for path in extra:
            w("    이 측정 목록에만 %s" % _short(path))
        w("견준 목록을 분모로 하면 바뀐 문서 %d / %d"
          % (len(moved_paths & other), len(other)))
    w("DLA 덤프만 바뀌고 출력은 같은 문서 %d" % len(dla_only_docs))
    for path in sorted(dla_only_docs):
        w("    %s" % _short(path))
    for name, path, ours in (("A", args.hashes_a, docs_a),
                             ("B", args.hashes_b, docs_b)):
        if path:
            theirs = _hashes(path)
            w("convert_hashes.py (사본 %s · 따로 돈 변환) 와 이 도구의 출력 해시 · "
              "미디어 해시: %s (문서 %d)"
              % (name, "같다" if theirs == _ours(ours) else "**다르다**",
                 sum(theirs.values())))
    if args.hashes_a and args.hashes_b:
        ha, hb = _hashes(args.hashes_a), _hashes(args.hashes_b)
        moved = sum((ha - hb).values())
        w("convert_hashes.py 로 센 바뀐 문서 (A 에만 있는 (이름, 해시) 짝) %d"
          % moved)
    if args.hashes_wt and args.hashes_a:
        same = _hashes(args.hashes_wt) == _hashes(args.hashes_a)
        w("작업 트리(같은 03_src 묶음 해시)로 돈 convert_hashes.py 와 사본 A: %s"
          % ("같다" if same else "**다르다**"))
    w("")

    # ── 2. 인용 수 ────────────────────────────────────────────────────
    w("## 2. 인용 수")
    w("")
    w("| 셈 | A | A 문서 | B | B 문서 |")
    w("|---|---:|---:|---:|---:|")
    for name, source in (("라벨 declared", "declared"),
                         ("라벨 indent", "indent")):
        av, ad = _count(docs_a, lambda d, s=source: sum(
            1 for row in d["dq"] if row[1] == s))
        bv, bd = _count(docs_b, lambda d, s=source: sum(
            1 for row in d["dq"] if row[1] == s))
        w("| %s | %d | %d | %d | %d |" % (name, av, ad, bv, bd))
    av, ad = _count(docs_a, lambda d: len(d["dq"]))
    bv, bd = _count(docs_b, lambda d: len(d["dq"]))
    w("| 라벨 합 | %d | %d | %d | %d |" % (av, ad, bv, bd))
    for name, box in (("DR 태그 quote", tagged),
                      ("IR₂ BlockQuote 깊이 0", bq_top),
                      ("IR₂ BlockQuote 깊이 1 이상", bq_in),
                      ("출력 `>` 블록", out_blocks)):
        w("| %s | %d | %d | %d | %d |"
          % (name, box["A"][0], len(box["A"][1]), box["B"][0],
             len(box["B"][1])))
    w("")
    w("라벨 하나가 IR₂ 에 놓인 횟수 (같은 src 의 BlockQuote 수 · AGENTS §6.6):")
    w("")
    w("| 사본 | 원천 | 라벨 | 0번 | 1번 | 2번 이상 |")
    w("|---|---|---:|---:|---:|---:|")
    for side in ("A", "B"):
        for source in ("declared", "indent"):
            row = [label_out[side][(source, k)] for k in (0, 1, 2)]
            w("| %s | %s | %d | %d | %d | %d |"
              % (side, source, sum(row), row[0], row[1], row[2]))
    w("")
    for side in ("A", "B"):
        w("%s — 0번 라벨의 DR 태그 · 같은 src 의 IR₂ 블록 종류:" % side)
        if not zero_why[side]:
            w("    없음")
        for (source, tag, made), n in sorted(zero_why[side].items()):
            w("    %-8s 태그 %-10s IR₂ %-28s %d" % (source, tag or "(없음)",
                                                   made, n))
    w("")
    for side in ("A", "B"):
        for path, one, source, tag, made in sorted(zero_rows[side]):
            w("    %s 0번 %s %s %s · 태그 %s · IR₂ %s"
              % (side, _short(path), one, source, tag, made))
        for path, one, source, n in sorted(many_rows[side]):
            w("    %s %d번 %s %s %s" % (side, n, _short(path), one, source))
    w("")
    w("A 의 indent 라벨 문단이 놓인 IR₂ 블록 종류 (같은 src · A → B):")
    for (before, after), n in sorted(became.items(),
                                     key=lambda kv: (-kv[1], kv[0])):
        w("    %s → %s %d" % (before, after, n))
    w("")
    w("라벨 경로가 아닌 src 의 BlockQuote — A %d · B %d"
      % (stray["A"], stray["B"]))
    for side in ("A", "B"):
        w("출력 `>` 블록 수 ≠ IR₂ BlockQuote 수 인 문서 (%s) %d"
          % (side, len(out_vs_ir2[side])))
        for path, seen_blocks, made in sorted(out_vs_ir2[side])[:10]:
            w("    %s 출력 %d · IR₂ %d" % (_short(path), seen_blocks, made))
    w("")

    # ── 3. 바뀐 모양 ──────────────────────────────────────────────────
    w("## 3. 바뀐 모양")
    w("")
    w("바뀐 문서 %d 가운데 줄 수가 A · B 같은 문서 %d · 짝짓지 못한 줄 %d (문서 %d)"
      % (len(changed), same_count, odd_lines, len(odd_docs)))
    w("")
    w("| 줄 갈래 | 줄 | 문서 |")
    w("|---|---:|---:|")
    for kind in (MARKED, EMPHASIS, OTHER):
        w("| %s | %d | %d |" % (kind, shape[kind], len(shape_docs[kind])))
    w("")
    w("'%s' 의 속갈래 — 강조만 %d · 막음만 %d · 둘 다 %d"
      % (EMPHASIS, sub["강조"], sub["막음"], sub["강조막음"]))
    w("")
    w("글자 보존 (바뀐 문서 %d): 낱말 다중집합이 같다 %d · 낱말은 다르고 글자 "
      "다중집합이 같다 %d · 글자도 다르다 %d"
      % (len(changed), words_same, glyph_same, len(glyph_diff)))
    for path, lost, gained in glyph_diff[:10]:
        w("    %s A 에만 %r · B 에만 %r" % (_short(path), lost, gained))
    w("")
    w("DLA 덤프 (변환된 %d 문서 전부): DQ 줄 가운데 indent 말고 A · B 가 다른 "
      "줄 %d · DQ 밖에서 바뀐 줄 — A 의 indent 라벨 경로의 DR 줄 %d · 그 밖 %d"
      % (len(good), len(dq_extra), sum(dla_quote_rows.values()),
         len(dla_extra)))
    for (before, after), n in sorted(dla_quote_rows.items()):
        w("    DR 태그 %s → %s %d" % (before, after, n))
    w("DR 태그가 text 밖으로 바뀐 경로 (전부 · B 의 속성 · 그 문서의 출력이 "
      "바뀌었나):")
    moved_set = {a["path"] for a, _ in changed}
    for path, one, before, after, attrs in sorted(non_text):
        w("    %s %s %s → %s 속성 %s · 출력 %s"
          % (_short(path), one, before, after, attrs,
             "바뀜" if path in moved_set else "같음"))
    for path, side, line in dq_extra[:10]:
        w("    DQ %s %s %s" % (_short(path), side, line))
    for path, what in dla_extra[:10]:
        w("    그 밖 %s %s" % (_short(path), what))
    w("")
    if examples:
        w("'%s' 줄의 예 (앞 %d):" % (OTHER, len(examples)))
        for path, number, x, y in examples:
            w("    %s 줄 %d" % (_short(path), number))
            w("        A %r" % x[:160])
            w("        B %r" % y[:160])
        w("")

    # ── 4. 참고 ──────────────────────────────────────────────────────
    w("## 4. 참고 — 선언 갈래가 보지 않는 인용 스타일")
    w("")
    w("| 갈래 | 컨테이너 | 문단 | 문서 | A 라벨 declared · indent · 없음 | "
      "B 라벨 declared · 없음 | A 태그 → B 태그 | BlockQuote A → B |")
    w("|---|---|---:|---:|---|---|---|---|")
    groups = collections.defaultdict(list)
    for row in ref_rows:
        groups[(row[3], row[2])].append(row)
    for (kind, container), rows in sorted(groups.items()):
        la = collections.Counter(r[5] for r in rows)
        lb = collections.Counter(r[6] for r in rows)
        moves = collections.Counter("%s→%s" % (r[7] or "-", r[8] or "-")
                                    for r in rows)
        quotes = collections.Counter("%d→%d" % (r[9], r[10]) for r in rows)
        w("| %s | %s | %d | %d | %d · %d · %d | %d · %d | %s | %s |"
          % (kind, container, len(rows), len({r[0] for r in rows}),
             la["declared"], la["indent"], la["없음"], lb["declared"],
             lb["없음"],
             " · ".join("%s %d" % kv for kv in sorted(moves.items())),
             " · ".join("%s %d" % kv for kv in sorted(quotes.items()))))
    if not groups:
        w("| (없음) | | 0 | 0 | | | | |")
    w("")
    intense_docs, chain_docs, chain_styles = 0, 0, 0
    for a, _ in good:
        table, _ = _styles(os.path.join(ROOT, a["path"]))
        keys = {ident: _key(name) for ident, (name, _) in table.items()}
        if "intensequote" in keys.values():
            intense_docs += 1
        found = 0
        for ident in table:
            chain = _chain(table, "", ident)
            if "quote" in [keys[x] for x in chain[1:]]:
                found += 1
        chain_styles += found
        chain_docs += 1 if found else 0
    w("styles.xml 의 정의 (쓰였는지와 무관) — 이름이 Intense Quote 인 스타일이 "
      "있는 문서 %d · 조상에 Quote 가 있는 스타일 %d (문서 %d)"
      % (intense_docs, chain_styles, chain_docs))
    w("")
    names = collections.Counter(row[4] for row in ref_rows)
    for name, n in sorted(names.items(), key=lambda kv: (-kv[1], kv[0]))[:10]:
        w("    사슬 %s — 문단 %d" % (name, n))
    w("")
    w("A 의 indent 라벨 문단의 스타일 이름 (`w:name` · 많은 차례 · 앞 15):")
    for name, n in sorted(indent_styles.items(),
                          key=lambda kv: (-kv[1], kv[0]))[:15]:
        w("    %-36s %d" % (name, n))
    w("")

    # ── 5. 하네스 ─────────────────────────────────────────────────────
    if args.harness:
        ha, hb = _harness(args.harness[0]), _harness(args.harness[1])
        w("## 5. 하네스 네 문서 (A → B · 케이스마다 출력 디렉터리를 새로 두고 "
          "단독 실행)")
        w("")
        w("| 케이스 | 종합 | 3층 | 구조 | 블록 | 텍스트 | 이미지 | 기능 항목 | "
          "인용 수 (정답지 · 출력) |")
        w("|---|---|---|---|---|---|---|---|---|")
        for case in CASES:
            x, y = ha[case], hb[case]
            w("| %s | %s |" % (case, " | ".join(
                "%s → %s" % (x[k], y[k]) for k in
                ("overall", "three", "structure", "block", "text", "assets",
                 "features", "quotes"))))
        w("")
        w("블록 점수는 표 · 그림 · 목록 · 인용 수 · 코드 수 다섯 갈래의 평균이고 "
          "인용 수 갈래는 정답지와 수가 같을 때만 1 이다 "
          "(`harness/compare.py` `compare_blocks`).")
        w("")
        for case in CASES:
            moved = [(fid, ha[case]["status"].get(fid),
                      hb[case]["status"].get(fid))
                     for fid in sorted(set(ha[case]["status"])
                                       | set(hb[case]["status"]))
                     if ha[case]["status"].get(fid)
                     != hb[case]["status"].get(fid)]
            w("%s 기능 항목이 바뀐 것: %s" % (case, " · ".join(
                "%s %s → %s" % one for one in moved) or "없음"))
        w("")
    if args.golden:
        ga, tail_a = _parse_golden(args.golden[0])
        gb, tail_b = _parse_golden(args.golden[1])
        w("`04_check/golden.py` (사본 안에서) — 유사도 · 절 경로 정확도 (분모):")
        w("")
        w("| 케이스 | 유사도 A → B | 절 경로 A | 절 경로 B |")
        w("|---|---|---|---|")
        for case in CASES:
            w("| %s | %s → %s | %s | %s |"
              % (case, ga.get(case, {}).get("ratio"),
                 gb.get(case, {}).get("ratio"),
                 ga.get(case, {}).get("path"), gb.get(case, {}).get("path")))
        w("")
        w("A: %s" % tail_a)
        w("B: %s" % tail_b)
        for case in CASES:
            ra = ga.get(case, {}).get("rows", [])
            rb = gb.get(case, {}).get("rows", [])
            if ra != rb:
                w("%s 차이 분류 A: %s" % (case, " · ".join(
                    "%s %s줄 %s" % r for r in ra)))
                w("%s 차이 분류 B: %s" % (case, " · ".join(
                    "%s %s줄 %s" % r for r in rb)))
        w("")

    # ── 6. 골든 네 문서 ───────────────────────────────────────────────
    w("## 6. 골든 네 문서에서 A → B 로 달라지는 줄")
    w("")
    for case in CASES:
        target = "00_test/%s.docx" % case
        match = [(a, b) for a, b in good if a["path"] == target]
        if not match:
            w("%s 목록에 없다" % case)
            continue
        a, b = match[0]
        with open(os.path.join(ROOT, "00_test", case + ".golden.md"),
                  encoding="utf-8") as handle:
            gold = handle.read().split("\n")
        gold_set = {line.strip() for line in gold}
        gold_flat = {_flat(line).strip() for line in gold}
        text_a = _read(args.a, "md", a["i"], ".md").split("\n")
        text_b = _read(args.b, "md", b["i"], ".md").split("\n")
        found, odd = _pairs(text_a, text_b)
        w("%s — 바뀐 줄 %d · 짝짓지 못한 줄 %d" % (case, len(found), odd))
        for number, x, y in found:
            w("    줄 %d  A %r" % (number, x[:120]))
            w("           B %r" % y[:120])
            w("           정답지에 같은 줄 — A %s · B %s (`*` · 막음을 지우고 견주면 "
              "A %s · B %s)"
              % ("있다" if x.strip() in gold_set else "없다",
                 "있다" if y.strip() in gold_set else "없다",
                 "있다" if _flat(x).strip() in gold_flat else "없다",
                 "있다" if _flat(y).strip() in gold_flat else "없다"))
    w("")

    # ── 7. 결정성 ─────────────────────────────────────────────────────
    if args.again:
        meta_c, docs_c = _load(args.again)
        by_path = {d["path"]: d for d in docs_a}
        same = sum(1 for d in docs_c
                   if "sha" in d and by_path[d["path"]].get("sha") == d["sha"]
                   and by_path[d["path"]].get("media") == d["media"])
        w("## 7. 결정성")
        w("")
        w("A 를 다시 돈 %d 문서 (03_src %s) — 출력 · 미디어 해시가 같다 %d / %d"
          % (len(docs_c), meta_c["tree"], same, len(docs_c)))
        w("")

    # ── 8. 바뀐 문서 목록 ─────────────────────────────────────────────
    w("## 8. 바뀐 문서 목록 (%d)" % len(per))
    w("")
    w("문서 · 라벨 A declared+indent → B declared · IR₂ BlockQuote A → B · "
      "출력 `>` 블록 A → B · 바뀐 줄 (%s / %s / %s) · 짝짓지 못한 줄"
      % (MARKED, EMPHASIS, OTHER))
    w("")
    for path in sorted(per, key=lambda p: _nfc(p).encode("utf-8")):
        one = per[path]
        w("    %s  %d+%d → %d  %d → %d  %d → %d  %d / %d / %d  %d"
          % (_short(path), one["a"]["declared"], one["a"]["indent"],
             one["b"]["declared"], one["ir2"][0], one["ir2"][1],
             one["out"][0], one["out"][1], one["kinds"][MARKED],
             one["kinds"][EMPHASIS], one["kinds"][OTHER], one["odd"]))
    w("")
    with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))
    print("→ %s" % args.out)
    return 0


def main(argv) -> int:
    if len(argv) > 1 and argv[1] == "dump":
        return dump(argv)
    if len(argv) > 1 and argv[1] == "report":
        return report(argv[2:])
    raise SystemExit(USAGE)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
