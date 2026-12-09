"""Q-80 검증 — 전후 출력의 **줄 단위** 대조. 독립 구현.

`difflib` 로 지운 줄과 더한 줄을 **따로** 센다 (AGENTS §6.6 — 한 방향만
세면 줄어든 쪽이 보이지 않는다). 쪽 표식이 아닌 변화는 전문을 찍는다.
"""
import difflib
import os
import re
import sys

OLD = re.compile(r"^\[Page_(\d+)\]$")
NEW = re.compile(r"^\[Page_(\d+)-(\d+)\]$")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().split("\n")


def main() -> int:
    before, after = sys.argv[1], sys.argv[2]
    names = sorted(n for n in os.listdir(before) if n.endswith(".md"))
    manifest = {}
    with open(os.path.join(before, "_manifest.txt"), encoding="utf-8") as fh:
        for line in fh:
            index, path = line.rstrip("\n").split("\t", 1)
            manifest[index + ".md"] = path

    docs_changed = []
    removed, added, other_removed, other_added = [], [], [], []
    widths, nontext = [], 0
    for name in names:
        old, new = read(os.path.join(before, name)), read(os.path.join(after, name))
        if old == new:
            continue
        docs_changed.append(name)
        sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            for line in old[i1:i2]:
                removed.append((name, line))
                if not OLD.match(line):
                    other_removed.append((name, line))
            for line in new[j1:j2]:
                added.append((name, line))
                m = NEW.match(line)
                if m:
                    widths.append((int(m.group(2)) - int(m.group(1)), name, line))
                else:
                    other_added.append((name, line))

    print("출력이 바뀐 문서       %d / %d" % (len(docs_changed), len(names)))
    print("지운 줄                %d" % len(removed))
    print("더한 줄                %d" % len(added))
    print("지운 줄이 `[Page_n]`   %d / %d" % (len(removed) - len(other_removed),
                                              len(removed)))
    print("더한 줄이 `[Page_a-b]` %d / %d" % (len(added) - len(other_added),
                                              len(added)))
    print("")
    print("── 지운 줄 가운데 쪽 표식이 **아닌** 것 (손실 후보) %d건"
          % len(other_removed))
    for name, line in other_removed:
        print("   %s  %s  %r" % (name, manifest.get(name, "?"), line))
    print("── 더한 줄 가운데 범위 표식이 **아닌** 것 %d건" % len(other_added))
    for name, line in other_added:
        print("   %s  %s  %r" % (name, manifest.get(name, "?"), line))
    print("")
    print("범위가 덮은 쪽 (b−a 합) %d" % sum(w for w, _, _ in widths))
    print("가장 큰 범위 폭")
    for width, name, line in sorted(widths, reverse=True)[:5]:
        print("   폭 %-4d %s  %s  %s"
              % (width, line, name, os.path.basename(manifest.get(name, "?"))))
    print("")
    print("── 바뀐 문서 목록")
    for name in docs_changed:
        print("   %s  %s" % (name, manifest.get(name, "?")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
