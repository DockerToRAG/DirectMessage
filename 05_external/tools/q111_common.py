# -*- coding: utf-8 -*-
"""Q-111 공용 — 사본 제품을 겨누는 import · 문서 목록 · 독립 쪽 신호.

측정 전용이다. 제품을 바꾸지 않는다.

## 사본만 겨눈다

`--src <03_src 자리>` 를 **반드시** 받고, `argparse` 보다 먼저 `sys.argv`
에서 꺼내 `sys.path[0]` 에 넣는다 (뒤에서 넣으면 다른 `03_src` 가 앞에 올 수
있다). 결과 파일에는 자리가 아니라 호출자가 준 **묶음 해시**(`--tree`)를
적는다.

## 독립 신호는 제품을 거치지 않는다

`<Pages>`·`<Characters>`(docProps/app.xml)와 머리말·꼬리말의 `NUMPAGES`
필드 결과는 `zipfile` + `xml.etree` 로 **원문에서** 읽는다. 쪽 신호가 제품의
읽기에 기대면 제품 결함이 오라클로 새어 든다.
"""

import io
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
EP = ("{http://schemas.openxmlformats.org/officeDocument/2006/"
      "extended-properties}")
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
RNS = ("{http://schemas.openxmlformats.org/officeDocument/2006/"
       "relationships}")


def take_src(argv):
    """`--src` 와 `--tree` 를 꺼내고 `sys.path[0]` 에 `--src` 를 넣는다."""
    src = tree = None
    rest = [argv[0]]
    i = 1
    while i < len(argv):
        if argv[i] == "--src" and i + 1 < len(argv):
            src = argv[i + 1]
            i += 2
        elif argv[i] == "--tree" and i + 1 < len(argv):
            tree = argv[i + 1]
            i += 2
        else:
            rest.append(argv[i])
            i += 1
    if not src or not os.path.isdir(os.path.join(src, "word2md")):
        raise SystemExit("--src <사본의 03_src> 가 필요하다")
    sys.path.insert(0, os.path.abspath(src))
    return os.path.abspath(src), tree or "(해시 미지정)", rest


def check_import(src):
    """import 된 `word2md` 가 정말 `src` 의 것인가. 아니면 멈춘다."""
    import word2md  # noqa: F401  (경로 확인용)
    where = list(word2md.__path__)[0]
    if not os.path.abspath(where).startswith(src):
        raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % where)


def read_paths(listfile):
    """목록 파일에서 경로를 읽는다 — 쉘 인자로 넘기지 않는다(공백 파일명)."""
    with io.open(listfile, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip()]


# ── app.xml ─────────────────────────────────────────────────────────────


def app_values(zf):
    """`<Pages>`·`<Characters>`·`<CharactersWithSpaces>`·`<Application>`."""
    out = {"Pages": None, "Characters": None, "CharactersWithSpaces": None,
           "Application": "", "AppVersion": ""}
    try:
        root = ET.fromstring(zf.read("docProps/app.xml"))
    except (KeyError, ET.ParseError):
        return out
    for key in ("Pages", "Characters", "CharactersWithSpaces"):
        node = root.find(EP + key)
        if node is not None and (node.text or "").strip().lstrip("-").isdigit():
            out[key] = int(node.text.strip())
    for key in ("Application", "AppVersion"):
        node = root.find(EP + key)
        if node is not None:
            out[key] = (node.text or "").strip()
    return out


# ── 머리말·꼬리말의 필드 결과 ─────────────────────────────────────────────


def _doc_rels(zf):
    """`word/document.xml` 의 관계. rId → (종류, 패키지 경로)."""
    out = {}
    try:
        root = ET.fromstring(zf.read("word/_rels/document.xml.rels"))
    except (KeyError, ET.ParseError):
        return out
    for node in root.findall(PR + "Relationship"):
        if (node.get("TargetMode") or "") == "External":
            continue
        raw = node.get("Target") or ""
        kind = (node.get("Type") or "").rsplit("/", 1)[-1]
        where = raw.lstrip("/") if raw.startswith("/") else "word/" + raw
        out[node.get("Id") or ""] = (kind, os.path.normpath(where))
    return out


def field_results(root):
    """파트 하나의 `(코드, 결과 글자)` 열. 단순 필드와 복합 필드를 다 본다.

    복합 필드는 `fldChar begin → instrText → separate → 결과 → end` 이고
    겹칠 수 있다. 결과 글자는 **가장 안쪽 필드에만** 붙인다 — `NUMPAGES` 를
    다른 필드가 감싸는 일은 드물고, 감싸면 바깥 결과는 쓰지 않는다.
    """
    out = []
    stack = []
    for node in root.iter():
        tag = node.tag
        if tag == W + "fldSimple":
            text = "".join(t.text or "" for t in node.iter(W + "t"))
            out.append(((node.get(W + "instr") or "").strip(), text))
        elif tag == W + "fldChar":
            kind = node.get(W + "fldCharType")
            if kind == "begin":
                stack.append({"code": [], "res": [], "phase": "code"})
            elif kind == "separate" and stack:
                stack[-1]["phase"] = "result"
            elif kind == "end" and stack:
                top = stack.pop()
                out.append(("".join(top["code"]).strip(),
                            "".join(top["res"])))
        elif tag == W + "instrText" and stack:
            if stack[-1]["phase"] == "code":
                stack[-1]["code"].append(node.text or "")
        elif tag == W + "t" and stack:
            if stack[-1]["phase"] == "result":
                stack[-1]["res"].append(node.text or "")
    return out


def numpages(zf):
    """머리말·꼬리말 파트의 `NUMPAGES` 결과 → `[(파트, 값)]`. 숫자만 받는다."""
    out = []
    rels = _doc_rels(zf)
    seen = set()
    for _, (kind, path) in sorted(rels.items(), key=lambda kv: kv[1][1]):
        if kind not in ("header", "footer") or path in seen:
            continue
        seen.add(path)
        try:
            root = ET.fromstring(zf.read(path))
        except (KeyError, ET.ParseError):
            continue
        for code, text in field_results(root):
            words = code.split()
            if not words or words[0].upper() != "NUMPAGES":
                continue
            digits = re.findall(r"\d+", text)
            if digits:
                out.append((path, int(digits[-1])))
    return out


def evenodd(zf):
    """`settings.xml` 의 `w:evenAndOddHeaders` (on/off 규약)."""
    try:
        root = ET.fromstring(zf.read("word/settings.xml"))
    except (KeyError, ET.ParseError):
        return False
    node = root.find(W + "evenAndOddHeaders")
    if node is None:
        return False
    return node.get(W + "val", "") not in ("0", "false", "off")


def title_pages(zf):
    """`w:sectPr` 의 `w:titlePg` 를 **`parse._sections` 와 같은 순서로**.

    IR₀ 의 `Section` 이 `titlePg` 를 담지 않아 원문에서 읽는다. 순서는
    `w:body` 직속을 차례로 보며 `w:p`·`w:tbl`·`w:sdt` 안의 `sectPr`, 그다음
    직속 `sectPr` — 제품의 `_sections` 와 같다. 그래야 색인이 맞는다.
    """
    root = ET.fromstring(zf.read("word/document.xml"))
    body = root.find(W + "body")
    out = []
    if body is None:
        return out
    for child in body:
        if child.tag in (W + "p", W + "tbl", W + "sdt"):
            for node in child.iter(W + "sectPr"):
                out.append(_on(node.find(W + "titlePg")))
        elif child.tag == W + "sectPr":
            out.append(_on(child.find(W + "titlePg")))
    return out


def _on(node):
    if node is None:
        return False
    return node.get(W + "val", "") not in ("0", "false", "off")


LRPB = re.compile(br"<w:lastRenderedPageBreak[ />]")


def raw_lrpb(zf):
    """`document.xml` 의 `w:lastRenderedPageBreak` 원문 개수 (대조용)."""
    try:
        return len(LRPB.findall(zf.read("word/document.xml")))
    except KeyError:
        return 0
