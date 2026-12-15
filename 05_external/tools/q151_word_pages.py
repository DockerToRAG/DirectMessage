# -*- coding: utf-8 -*-
"""쪽 수 불일치 문서를 이 맥의 Word 로 열어 실제 쪽 수를 읽는다 (측정 전용 · 사본을 열고 저장하지 않는다)."""
import os, shutil, subprocess, sys, time

ROOT, LIST, OUT, SCRATCH = sys.argv[1:5]


def osa(lines, timeout):
    cmd = ["osascript"]
    for line in lines:
        cmd += ["-e", line]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


rows = [l.rstrip("\n").split("\t") for l in open(LIST, encoding="utf-8") if l.strip()]
done = set()
if os.path.exists(OUT):
    done = {l.split("\t")[1] for l in open(OUT, encoding="utf-8") if l.strip()}
misses = 0
with open(OUT, "a", encoding="utf-8") as out:
    for n, (grp, path, ours, pages, prov) in enumerate(rows, 1):
        if path in done:
            continue
        name = "w2m_p%03d.docx" % n
        copy = os.path.join(SCRATCH, name)
        shutil.copyfile(os.path.join(ROOT, path), copy)
        t0 = time.time()
        subprocess.run(["open", "-g", "-a", "Microsoft Word", copy])
        opened = False
        while time.time() - t0 < 240:
            rc, got, err = osa(['tell application "Microsoft Word" to exists document "%s"' % name], 30)
            if got == "true":
                opened = True
                break
            time.sleep(1)
        vals = []
        if opened:
            for _ in range(3):
                rc, got, err = osa(['with timeout of 900 seconds',
                                    'tell application "Microsoft Word" to compute statistics (document "%s") statistic statistic pages' % name,
                                    'end timeout'], 930)
                vals.append(got if rc == 0 and got else "ERR " + err[:80].replace("\t", " ").replace("\n", " "))
                if len(vals) >= 2 and vals[-1] == vals[-2]:
                    break
                time.sleep(2)
            osa(['tell application "Microsoft Word" to close document "%s" saving no' % name], 120)
        try:
            os.remove(copy)
        except OSError:
            pass
        word = vals[-1] if vals else "열리지 않음"
        out.write("\t".join([grp, path, ours, pages, prov, word, ",".join(vals), "%.0f" % (time.time() - t0)]) + "\n")
        out.flush()
        misses = 0 if (vals and not word.startswith("ERR")) else misses + 1
        if misses >= 2:
            out.write("# 멈춤 — 두 문서가 잇달아 읽히지 않았다 (Word 에 대화 상자가 떠 있을 수 있다)\n")
            break
print("끝", sum(1 for _ in open(OUT, encoding="utf-8")))
