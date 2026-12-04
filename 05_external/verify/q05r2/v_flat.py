# -*- coding: utf-8 -*-
"""독립 구현: emitted._flat 의 명세를 내 코드로 다시 쓴다. 제품/검사기 import 없음."""
import re
import sys
import unicodedata

NORM = {"\u2212": "-", "\u201c": '"', "\u201d": '"',
        "\u2018": "'", "\u2019": "'", "\u00a0": " "}
MARK = re.compile(r"\*{1,3}|`|~~")
ESCAPED = re.compile(r"\\([|#>*+\-\[\]])")
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
NOTE = re.compile(r"\[\^[^\]]+\]")
MATH = re.compile(r"\$\$.*?\$\$|\$[^$\n]*\$", re.S)
TAG = re.compile(r"\\tag\{([^}]*)\}")


def flat(text):
    out = unicodedata.normalize("NFC", text)
    for old, new in NORM.items():
        out = out.replace(old, new)
    out = out.replace("<br>", "\n")
    out = MATH.sub(
        lambda m: " ".join(["(%s)" % x for x in TAG.findall(m.group(0))]), out)
    out = LINK.sub(r"\1", out)
    out = NOTE.sub("", out)
    out = ESCAPED.sub(r"\1", out)
    out = MARK.sub("", out)
    return "".join(out.split())


if __name__ == "__main__":
    md = open(sys.argv[1], encoding="utf-8").read()
    page = flat(md)
    print("정규형 길이 %d" % len(page))
    for needle in sys.argv[2:]:
        key = flat(needle)
        print("  %-40r idx=%d  (뒤에서부터 find(.,len-1)=%d)"
              % (needle[:38], page.find(key), page.find(key, len(page) - 1)))
