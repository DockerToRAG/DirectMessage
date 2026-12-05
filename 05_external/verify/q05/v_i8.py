"""I8 6건이 **거짓 경보인가**를 가른다.

세 가지를 따로 묻는다.
  (1) 어긋난 노드가 머리말·꼬리말 **표 칸**인가 — 경로 · container · 원문 XML
  (2) 그 글자가 출력에 **없는가**, 그리고 **없는 것이 정책인가**
  (3) 본문 글자가 빠진 것은 없는가 (어긋남이 그 6건뿐인가)

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

본문 잎이 출력에 **없는** 것만 센다. 1번과 **2번 이상(중복)은 세지 않는다.**
"""
import os
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, materialize, parse        # noqa: E402
from word2md.dla import pipeline, walk              # noqa: E402
from word2md.ir1 import tree                        # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
SKIP = ("header", "footer")
NOTES = ("footnotes", "endnotes", "comments")
_MARK = re.compile(r"\*{1,3}|`|~~")
_ESCAPED = re.compile(r"\\([|#>*+\-\[\]])")
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_NOTE = re.compile(r"\[\^[^\]]+\]")
_MATH = re.compile(r"\$\$.*?\$\$|\$[^$\n]*\$", re.S)


def flat(text):
    out = unicodedata.normalize("NFC", text)
    for old, new in emit.NORMALIZE.items():
        out = out.replace(old, new)
    out = out.replace("<br>", "\n")
    out = _MATH.sub("", out)
    out = _LINK.sub(r"\1", out)
    out = _NOTE.sub("", out)
    out = _ESCAPED.sub(r"\1", out)
    out = _MARK.sub("", out)
    return "".join(out.split())


def raw_sites(src, needle):
    """원문 XML 에서 그 글자가 **어느 파트의 어느 자리**에 있나."""
    hits = []
    with zipfile.ZipFile(src) as zf:
        for name in sorted(zf.namelist()):
            if not name.endswith(".xml") or "/_rels/" in name:
                continue
            try:
                root = ET.fromstring(zf.read(name))
            except Exception:                        # noqa: BLE001
                continue
            up = {k: n for n in root.iter() for k in n}
            for para in root.iter(W + "p"):
                txt = "".join(t.text or "" for t in para.iter(W + "t"))
                if flat(txt) != needle:
                    continue
                chain = []
                cur = up.get(para)
                while cur is not None:
                    chain.append(cur.tag.split("}")[-1])
                    cur = up.get(cur)
                hits.append((name, root.tag.split("}")[-1], chain))
    return hits


def main():
    for src in sys.argv[2:]:
        case = os.path.basename(src)
        doc = parse.parse(src)
        labels = pipeline.run(doc)
        res = materialize.apply(labels.refined, labels.tables,
                                walk.tables(doc))
        nodes = list(tree.build(res.nodes).nodes())
        # 출력은 CLI 와 같은 길로 만든다
        import word2md.__main__ as main_mod
        page = flat(main_mod.convert(src)[0])

        print("=" * 70)
        print(case)
        shown = 0
        for node in nodes:
            if node.tag == "artifact":
                continue
            body = flat(node.text)
            if not body:
                continue
            head = node.parent.split("[", 1)[0]
            if head in ("", "body"):
                continue            # 본문은 아래에서 따로 본다
            if node.container in SKIP or node.container in NOTES:
                continue            # 분모에서 빠지는 것
            shown += 1
            print("  분모에 남은 파트 노드 %-38s container=%-7s cell경로=%s"
                  % (node.path, node.container, ".r" in node.path))
            print("     글자 %r" % node.text[:60])
            print("     출력에 있나: %s" % (body in page))
            for name, rootname, chain in raw_sites(src, body):
                print("     원문 %-24s 루트=%-6s 상위=%s"
                      % (name, rootname, chain[:6]))
        print("  → 분모에 남은 파트 노드 %d개" % shown)

        # 본문 잎이 전부 출력에 있는가 (순서 없이 유무만)
        gone = []
        for node in nodes:
            if node.tag == "artifact" or node.container in SKIP:
                continue
            head = node.parent.split("[", 1)[0]
            if head not in ("", "body"):
                continue
            body = flat(node.text)
            if body and body not in page:
                gone.append((node.path, node.text[:50]))
        print("  → 본문 잎 가운데 출력에 **없는** 것 %d개" % len(gone))
        for p, t in gone[:10]:
            print("     %s %r" % (p, t))


main()
