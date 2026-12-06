# -*- coding: utf-8 -*-
"""Q-79 · 오라클 ① Word 평문 · ② pandoc `.native` · ④ 작성자 상호참조.

**제품을 import 하지 않는다** — `zipfile` + `xml.etree` + 글자뿐이다.
오라클 ③⑤ 는 `q79_toclevel.py` 가 맡는다.

블록을 **가리키는 주소**(`body[N]`)는 이 도구가 만들지 않는다. 주소는
`q79_join.py` 가 제품에서 얻어 **글자로** 건네고, 이 도구는 글자만 본다.
`body[N]` 색인은 `parse._blocks` 가 `w:p` 뒤에 **글상자 블록을 끼워
넣으므로**(D-53) XML 자식 차례로는 다시 낼 수 없다 — 베껴 쓰면 자리가
어긋난다.

## ① Word "일반 텍스트" 평문

평문 정답은 **줄의 글자**만 담는다. 스타일도 `outlineLvl` 도 목차 수준도
담지 않으므로, 평문은 "이 블록이 **몇 단 제목인가**" 를 못 박지 못한다.
평문이 말할 수 있는 최선은 줄 앞에 Word 가 적어 둔 **번호 글자**이고, 그
번호에서 수준을 읽는 것은 ③ 과 **같은 가정**(번호 깊이 = 제목 깊이)이다.

그래서 이 도구는 ① 에 대해 **정답 파일이 있는가**만 센다. 짝은 `.docx` 와
**같은 자리·같은 줄기**의 `.txt` 다 (`pc_productivity_vol3 copy.docx` ↔
`pc_productivity_vol3 copy.txt`).

## ② pandoc `.native`

`Header N [인라인…]` 이 **수준을 못 박는다.** 짝은 `.docx` 와 같은
자리·같은 줄기의 `.native` 다.

- 꼭대기 블록은 **칼럼 0 에서 `[` 또는 `,` 로 시작하는 줄**로 가른다
  (pandoc 의 `writeNative` 가 그렇게 찍는다). 들여쓴 줄은 이어지는 줄이다
- 블록의 글자는 `Str "…"` · `Space` · `SoftBreak` · `LineBreak` 만 모은다.
  글자를 담는 다른 생성자(`Code`·`Math`·`RawInline`)가 나오면 **세어 찍는다**
  — 0 이 아니면 이 셈법이 글자를 잃고 있다는 뜻이다
- 하스켈 글자 escape(`\\1086` · `\\8217`)를 푼다
- **`Meta` 의 `title` 은 본문 블록이 아니다.** 따로 내고 `Header N` 과
  섞지 않는다 — pandoc 이 그 글자를 **문서 제목 메타데이터**로 옮긴 것이고
  "본문 수준 N" 이라는 말이 아니다

## ④ 작성자 상호참조

작성자가 본문에 **번호와 제목을 짝지어** 적은 자리다 (Q-65 검증이
`'… and note 9.3 Remuneration of executives …'` 를 찾았다). 규칙:

1. 본문 `w:p` 의 글자를 문서 순서로 모은다
2. 겨누는 블록의 글자 `T` 가 **다른 문단의 글자 안에** 있고
3. 그 자리 **바로 앞**이 점으로 이은 숫자(`9.3` · `2.1.4`)이면
4. 그 번호의 **성분 수**가 ④ 가 말하는 수준이다

**낱말 목록을 쓰지 않는다** — `note` 같은 말을 조건에 넣지 않는다. 쓰는
것은 번호의 **꼴**과 글자의 **인접**뿐이다. 자기 문단은 뺀다 (제목 자신이
번호를 글자로 들고 있으면 자기를 가리키게 된다).

**번호 깊이 = 제목 깊이는 가정이다** — ③ 과 같은 가정이고, ⑤ 와 어긋나는
자리를 `q79_join.py` 가 수로 찍는다.

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

묻는 것은 **값**(오라클이 수준을 못 박는가)이고 글자가 몇 번 나갔는가
(0번 손실 · 1번 · 2번 이상 중복)를 세지 않는다. 다만 ② 와 ④ 는 글자로
맞추므로 **맞은 자리 수**를 함께 찍는다 — 0 자리·1 자리·2 자리 이상이다.

    python3 -I 05_external/tools/q79_oracle.py --paths <목록 파일>

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import io
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# 점으로 이은 숫자가 **글자 바로 앞**에 붙어 있는가. 꼬리 점·빈칸을 허용한다
_LEAD_NUM = re.compile(r"(\d+(?:\.\d+)*)\.?\s*$")

# 글자를 담지만 이 셈법이 **모으지 않는** 인라인 생성자
_UNHANDLED = ("Code", "Math", "RawInline")

_META_TITLE = re.compile(r'\("title"\s*,\s*MetaInlines\s*\[(.*?)\]\s*\)',
                         re.DOTALL)


def tight(text):
    """공백을 전부 없앤 꼴. 캐시·`.native` 와 원문의 빈칸 셈법이 다르다."""
    return "".join((text or "").split())


# ── ① Word 평문 ──────────────────────────────────────────────────────

def plain_truth(docx):
    """`.docx` 와 같은 자리·같은 줄기의 `.txt`. 없으면 `None`."""
    stem = os.path.splitext(docx)[0] + ".txt"
    return stem if os.path.exists(stem) else None


# ── ② pandoc `.native` ──────────────────────────────────────────────

def native_path(docx):
    """`.docx` 와 같은 자리·같은 줄기의 `.native`. 없으면 `None`."""
    stem = os.path.splitext(docx)[0] + ".native"
    return stem if os.path.exists(stem) else None


def _unescape(raw):
    """하스켈 글자 literal 의 escape 를 푼다."""
    out = []
    index = 0
    size = len(raw)
    while index < size:
        char = raw[index]
        if char != "\\":
            out.append(char)
            index += 1
            continue
        index += 1
        if index >= size:
            break
        char = raw[index]
        if char.isdigit():
            start = index
            while index < size and raw[index].isdigit():
                index += 1
            out.append(chr(int(raw[start:index])))
            continue
        simple = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\",
                  '"': '"', "'": "'", "&": ""}
        out.append(simple.get(char, char))
        index += 1
    return "".join(out)


def _tokens(chunk):
    """`(종류, 값)` 토큰 열. 종류는 `이름` 또는 `글자`."""
    out = []
    index = 0
    size = len(chunk)
    while index < size:
        char = chunk[index]
        if char == '"':
            index += 1
            start = index
            while index < size:
                if chunk[index] == "\\":
                    index += 2
                    continue
                if chunk[index] == '"':
                    break
                index += 1
            out.append(("글자", _unescape(chunk[start:index])))
            index += 1
            continue
        if char.isalpha():
            start = index
            while index < size and (chunk[index].isalnum()
                                    or chunk[index] == "_"):
                index += 1
            out.append(("이름", chunk[start:index]))
            continue
        index += 1
    return out


def _inline_text(chunk, missed):
    """블록 조각의 글자. `Str` · `Space` · `SoftBreak` · `LineBreak` 만."""
    out = []
    toks = _tokens(chunk)
    for index, (kind, value) in enumerate(toks):
        if kind != "이름":
            continue
        if value == "Str":
            for kind2, value2 in toks[index + 1:index + 2]:
                if kind2 == "글자":
                    out.append(value2)
            continue
        if value in ("Space", "SoftBreak", "LineBreak"):
            out.append(" ")
            continue
        if value in _UNHANDLED:
            missed[value] = missed.get(value, 0) + 1
    return "".join(out)


def native_blocks(path):
    """`.native` 의 꼭대기 블록. `[(종류, 수준, 글자)]` 와 덧붙임."""
    with io.open(path, encoding="utf-8") as handle:
        text = handle.read()
    lines = text.split("\n")
    start = None
    for index, line in enumerate(lines):
        if line[:1] == "[":
            start = index
            break
    missed = {}
    meta = []
    head = "\n".join(lines[:start]) if start else ""
    for one in _META_TITLE.finditer(head or text):
        meta.append(_inline_text(one.group(1), missed))
    if start is None:
        return [], {"meta": meta, "missed": missed, "blocks": 0}
    chunks = []
    cur = []
    for line in lines[start:]:
        if line[:1] in ("[", ",") and cur:
            chunks.append("\n".join(cur))
            cur = [line]
        else:
            cur.append(line)
    if cur:
        chunks.append("\n".join(cur))
    out = []
    for chunk in chunks:
        body = chunk.lstrip("[, ")
        got = re.match(r"Header\s+(\d+)", body)
        if got:
            rest = body[got.end():]
            out.append(("Header", int(got.group(1)),
                        _inline_text(rest, missed)))
            continue
        name = re.match(r"([A-Za-z]+)", body)
        out.append((name.group(1) if name else "?", 0,
                    _inline_text(body, missed)))
    return out, {"meta": meta, "missed": missed, "blocks": len(out)}


def native_map(path):
    """`공백 없앤 글자 → [(종류, 수준)]`. 같은 글자가 여러 블록일 수 있다."""
    blocks, extra = native_blocks(path)
    out = {}
    for kind, level, text in blocks:
        key = tight(text)
        if key:
            out.setdefault(key, []).append((kind, level))
    extra["meta_keys"] = {tight(x) for x in extra["meta"] if tight(x)}
    return out, extra


# ── ④ 작성자 상호참조 ───────────────────────────────────────────────

def body_texts(docx):
    """본문 `w:p` 의 글자를 문서 순서로. 표 안·상자 안을 모두 담는다."""
    with zipfile.ZipFile(docx) as archive:
        if "word/document.xml" not in archive.namelist():
            raise ValueError("word/document.xml 이 없다")
        root = ET.fromstring(archive.read("word/document.xml"))
    body = root.find(W + "body")
    out = []
    for para in (body if body is not None else root).iter(W + "p"):
        out.append("".join(node.text or ""
                           for node in para.iter(W + "t")))
    return out


def xref_levels(texts, needle):
    """④. `needle` 바로 앞에 번호를 적은 **다른 문단**을 찾는다.

    `[(문단 색인, 번호, 수준)]`. 자리 수가 0·1·2 이상인지는 길이로 본다.
    """
    target = (needle or "").strip()
    out = []
    if not target:
        return out
    for index, text in enumerate(texts):
        if text.strip() == target:
            continue                 # 제목 자신 — 자기를 가리키지 않는다
        at = text.find(target)
        while at != -1:
            got = _LEAD_NUM.search(text[:at])
            if got:
                out.append((index, got.group(1),
                            len(got.group(1).split("."))))
            at = text.find(target, at + 1)
    return out


# ── 홀로 돌릴 때 — 무엇이 있는가만 찍는다 ────────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(prog="q79_oracle")
    ap.add_argument("--paths", required=True)
    args = ap.parse_args(argv)

    with io.open(args.paths, encoding="utf-8") as handle:
        paths = [x.rstrip("\n") for x in handle if x.strip()]

    out = ["# Q-79 · 오라클 ①②④ 의 **짝이 있는가**", "",
           "| 문서 | ① 평문 `.txt` | ② `.native` | ② `Header` 블록 | "
           "② `Meta` 제목 | ② 미처리 생성자 | ④ 본문 문단 |",
           "|---|---|---|---:|---:|---|---:|"]
    for path in paths:
        plain = plain_truth(path)
        native = native_path(path)
        heads = metas = 0
        missed = "-"
        if native:
            mapped, extra = native_map(native)
            heads = sum(1 for key in mapped
                        for kind, _lvl in mapped[key] if kind == "Header")
            metas = len(extra["meta_keys"])
            missed = ("없다" if not extra["missed"]
                      else ", ".join("%s %d" % (k, v)
                                     for k, v in sorted(
                                         extra["missed"].items())))
        try:
            paras = len(body_texts(path))
        except Exception as exc:                            # noqa: BLE001
            paras = -1
            missed = "%s: %s" % (type(exc).__name__, exc)
        out.append("| `%s` | %s | %s | %d | %d | %s | %d |"
                   % (path,
                      "있다" if plain else "**없다**",
                      "있다" if native else "**없다**",
                      heads, metas, missed, paras))
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
