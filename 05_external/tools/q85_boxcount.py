# -*- coding: utf-8 -*-
"""Q-85 분모 — 원문 `w:txbxContent` 를 자리와 포장으로 갈라 센다.

**이 도구는 원문만 센다 — 출력 횟수를 묻지 않는다** (AGENTS §6.6).
0번(손실) · 1번 · 2번 이상(중복) 세 갈래는 **출력을 읽는 도구**가 세야
하고, 이 도구로 낸 수는 **그 세 갈래의 분모**로만 쓸 수 있다.

제품을 import 하지 않는다 — `zipfile` + `xml.etree` 로 원문을 읽는다
(`startover.py`·`fullrow.py` 선례). 베끼면 제품과 자명하게 같아진다.

가르는 축 **셋**이고 서로 독립이다:

  자리   `body`(document.xml) · `footnotes` · `endnotes` · `part`(그 밖)
  사본   `Choice`(mc:Choice 안) · `Fallback`(mc:Fallback 안) · `단독`(둘 다 밖)
  언어   `DrawingML`(w:drawing 사슬) · `VML`(v:textbox 사슬)

**사본과 언어를 한 축으로 뭉치면 틀린다.** 감독의 1판이 `Fallback` →
`VML` → `DrawingML` 순으로 한 축에 넣었고, `mc:Choice` **안의 VML 상자**
하나가 Choice 쪽 셈에서 빠져 `Choice 150 : Fallback 151` 이라는 가짜
"짝 없는 사본" 이 나왔다. 두 축으로 가르면 `151 : 151` 로 맞는다.

`Fallback` 은 같은 상자의 사본이므로 **제품이 읽지 않는다** (D-53) —
읽으면 글자가 두 벌이 된다. `Choice` 와 `단독` 이 제품이 읽어야 하는
것이다.

쓰는 법
    python3 -I 05_external/tools/q85_boxcount.py <문서...>

**이름이 아니라 경로로 집계한다** — 같은 이름의 문서가 다섯 쌍 있다
(F-70).
"""
import collections
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
V = "{urn:schemas-microsoft-com:vml}"


def _parents(root):
    return {kid: node for node in root.iter() for kid in node}


def _where(name):
    if name == "word/document.xml":
        return "body"
    if "footnote" in name:
        return "footnotes"
    if "endnote" in name:
        return "endnotes"
    return "part"


def _copy(chain):
    if (MC + "Fallback") in chain:
        return "Fallback"
    if (MC + "Choice") in chain:
        return "Choice"
    return "단독"


def _lang(chain):
    return "VML" if (V + "textbox") in chain else "DrawingML"


def _boxes(z, name):
    """그 파트의 상자 — `(자리, 사본, 언어, 글자 수, 안긴 깊이)` 열."""
    try:
        root = ET.fromstring(z.read(name))
    except Exception:
        return []
    par = _parents(root)
    out = []
    for box in root.iter(W + "txbxContent"):
        chain, depth, cur = [], 0, par.get(box)
        while cur is not None:
            chain.append(cur.tag)
            if cur.tag == W + "txbxContent":
                depth += 1
            cur = par.get(cur)
        chars = sum(len(t.text or "") for t in box.iter(W + "t"))
        out.append((_where(name), _copy(chain), _lang(chain), chars, depth))
    return out


def main(argv):
    tally = collections.Counter()
    chars = collections.Counter()
    bydoc = collections.Counter()
    broken = []
    nested = []
    for path in argv:
        try:
            z = zipfile.ZipFile(path)
            names = sorted(n for n in z.namelist()
                           if n.startswith("word/") and n.endswith(".xml"))
        except Exception:
            broken.append(path)
            continue
        seen = 0
        for name in names:
            for where, copy, lang, size, depth in _boxes(z, name):
                tally[(where, copy, lang)] += 1
                chars[(where, copy, lang)] += size
                seen += 1
                if depth:
                    nested.append((path, name, where, copy, lang, depth, size))
        if seen:
            bydoc[path] = seen

    print("# Q-85 분모 — 원문 `w:txbxContent`")
    print()
    print("문서 %d · 상자 있는 문서 %d · 열지 못한 문서 %d"
          % (len(argv), len(bydoc), len(broken)))
    print()
    print("| 자리 | 사본 | 언어 | 상자 | 글자 |")
    print("|---|---|---|---:|---:|")
    places = ("body", "footnotes", "endnotes", "part")
    axes = [(w, c, g) for w in places
            for c in ("Choice", "단독", "Fallback")
            for g in ("DrawingML", "VML")]
    for key in axes:
        # **0 인 갈래도 칸을 비우지 않는다** (D-79 · §6.6)
        print("| %s | %s | %s | %d | %d |"
              % (key + (tally[key], chars[key])))
    print()
    print("## 제품이 읽어야 하는 것 (`Choice` + `단독`) 과 사본")
    print("| 자리 | 읽을 상자 | 읽을 글자 | 사본 상자 | 사본 글자 | 짝 |")
    print("|---|---:|---:|---:|---:|---:|")
    for where in places:
        live = sum(tally[(where, c, g)] for c in ("Choice", "단독")
                   for g in ("DrawingML", "VML"))
        live_c = sum(chars[(where, c, g)] for c in ("Choice", "단독")
                     for g in ("DrawingML", "VML"))
        copy = sum(tally[(where, "Fallback", g)]
                   for g in ("DrawingML", "VML"))
        copy_c = sum(chars[(where, "Fallback", g)]
                     for g in ("DrawingML", "VML"))
        pair = sum(tally[(where, "Choice", g)]
                   for g in ("DrawingML", "VML")) - copy
        print("| %s | %d | %d | %d | %d | %+d |"
              % (where, live, live_c, copy, copy_c, pair))
    print()
    print("`짝` 은 `Choice − Fallback` 이고 0 이 아니면 짝 없는 사본이다")
    print()
    print("안긴 상자(상자 안 상자) %d" % len(nested))
    for row in nested:
        print("   %s %s %s %s %s 깊이 %d 글자 %d" % row)
    print()
    print("## 상자가 있는 문서 (경로 · 상자 수)")
    for path in sorted(bydoc):
        print("   %-70s %4d" % (path, bydoc[path]))
    if broken:
        print()
        print("## 열지 못한 문서")
        for path in broken:
            print("   %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
