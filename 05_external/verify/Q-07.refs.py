#!/usr/bin/env python3
"""Q-07 검증 — `PIPELINE_MAP.md` 의 `파일:줄` 참조를 전수 대조한다.

읽기 전용이다. HEAD 의 파일 내용을 기준으로 삼는다 (작업 트리에는 다른
작업자의 미커밋 변경이 있다).
"""
import re
import subprocess
import sys

ROOT = "/Users/minssu_kim/Desktop/word2md"
DOC = "02_docs/PIPELINE_MAP.md"
REV = "de2f237"  # 작업자의 마지막 커밋. HEAD 는 검증 중에 움직였다

# 백틱 안의 `경로:줄` 또는 `경로:줄-줄`
REF = re.compile(r"`([A-Za-z0-9_./\[\]-]+\.(?:py|md|txt|sh|json|xml))`?:(\d+)(?:-(\d+))?")


def head_text(path):
    try:
        return subprocess.run(
            ["git", "show", f"{REV}:{path}"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
    except subprocess.CalledProcessError:
        return None


def head_files():
    out = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", REV], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    return out


def main():
    tracked = head_files()
    by_base = {}
    for p in tracked:
        by_base.setdefault(p.rsplit("/", 1)[-1], []).append(p)

    doc = head_text(DOC).split(chr(10))

    # 문서가 쓰는 짧은 이름을 실제 경로로 푼다. 모호하면 후보 전부를 본다.
    cache = {}

    def resolve(name):
        if name in cache:
            return cache[name]
        cands = []
        if name in tracked:
            cands = [name]
        else:
            # 접미 일치
            cands = [p for p in tracked if p.endswith("/" + name) or p == name]
            if not cands:
                base = name.rsplit("/", 1)[-1]
                cands = by_base.get(base, [])
        cache[name] = cands
        return cands

    rows = []
    for ln, line in enumerate(doc, 1):
        for m in REF.finditer(line):
            name, a, b = m.group(1), int(m.group(2)), m.group(3)
            rows.append((ln, line.strip(), name, a, int(b) if b else a))

    print(f"{DOC} ({REV}): 참조 {len(rows)}개")
    bad = []
    unresolved = []
    for ln, ctx, name, a, b in rows:
        cands = resolve(name)
        if not cands:
            unresolved.append((ln, name, a, b, ctx))
            continue
        ok_any = False
        shown = []
        for p in cands:
            t = head_text(p)
            if t is None:
                continue
            lines = t.split(chr(10))
            if a < 1 or b > len(lines):
                shown.append((p, f"<범위 밖: 파일 {len(lines)}줄>"))
                continue
            ok_any = True
            shown.append((p, " ⏎ ".join(lines[a - 1 : b])))
        if not ok_any:
            bad.append((ln, name, a, b, shown, ctx))
        print(f"\n--- doc:{ln}  ref {name}:{a}" + (f"-{b}" if b != a else ""))
        print(f"    문맥: {ctx[:160]}")
        for p, body in shown:
            print(f"    {p}:{a}" + (f"-{b}" if b != a else "") + f"  →  {body[:300]}")

    print("\n" + "=" * 70)
    print(f"참조 총계 {len(rows)} · 해석 못한 이름 {len(unresolved)} · 범위 밖 {len(bad)}")
    for ln, name, a, b, ctx in unresolved:
        print(f"  해석 실패  doc:{ln}  {name}:{a}  | {ctx[:100]}")
    for ln, name, a, b, shown, ctx in bad:
        print(f"  범위 밖    doc:{ln}  {name}:{a}-{b}  | {ctx[:100]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
