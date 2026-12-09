"""Q-80 검증 — **표식 줄을 뺀 글자**가 전후로 같은가.

바뀐 문서마다 쪽 표식 줄(`[Page_n]`·`[Page_a-b]`)을 지운 뒤 나머지를
바이트로 견준다. 같으면 **줄어든 글자가 한 자도 없다**. 다르면 줄 단위로
**줄어든 쪽**과 **늘어난 쪽**을 따로 찍는다 (AGENTS §6.6).
"""
import difflib
import os
import re
import sys

MARK = re.compile(r"^\[Page_\d+(?:-\d+)?\]$")


def strip(path):
    with open(path, encoding="utf-8") as fh:
        return [l for l in fh.read().split("\n") if not MARK.match(l)]


def main() -> int:
    before, after = sys.argv[1], sys.argv[2]
    manifest = {}
    with open(os.path.join(before, "_manifest.txt"), encoding="utf-8") as fh:
        for line in fh:
            i, p = line.rstrip("\n").split("\t", 1)
            manifest[i + ".md"] = p
    names = sorted(n for n in os.listdir(before) if n.endswith(".md"))
    same, diff_docs, lost, gained = 0, [], [], []
    for name in names:
        old, new = strip(os.path.join(before, name)), strip(os.path.join(after, name))
        if old == new:
            same += 1
            continue
        diff_docs.append(name)
        sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            for line in old[i1:i2]:
                lost.append((name, line))
            for line in new[j1:j2]:
                gained.append((name, line))
    print("표식 줄을 뺀 뒤 바이트 동일한 문서 %d / %d" % (same, len(names)))
    print("표식 줄을 뺐는데도 다른 문서 %d" % len(diff_docs))
    print("── **줄어든 줄** %d건" % len(lost))
    for name, line in lost:
        print("   %s %s %r" % (name, manifest.get(name, "?"), line))
    print("── 늘어난 줄 %d건" % len(gained))
    for name, line in gained:
        print("   %s %s %r" % (name, manifest.get(name, "?"), line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
