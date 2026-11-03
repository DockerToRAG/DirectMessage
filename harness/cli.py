"""하네스 CLI.

    python3 -m harness --list
    python3 -m harness --self-test
    python3 -m harness --emit-tree          # 구조 선언 생성 (1회)
    python3 -m harness                      # 등록된 모든 엔진 x 모든 케이스
    python3 -m harness -e anydoc -e kordoc -v
    python3 -m harness --md report.md --json report.json

    # 픽스처/출력 디렉터리를 바꿔서 실행
    python3 -m harness --fixtures ./corpus/layer2 --out /tmp/w2m-run
"""

from __future__ import annotations

import argparse
import glob
import os
import sys
import time
from typing import List, Optional, Tuple

from . import engines as eng
from . import mdmodel, ooxml, probes, report, tree
from .compare import Result, compare

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = os.path.join(ROOT, "00_test")          # 기본 픽스처 디렉터리
OUTDIR = os.path.join(FIXTURES, "_out")          # 기본 출력 디렉터리


def ooxml_dir_for(outdir: str, case: str) -> str:
    return os.path.join(outdir, "_ooxml", case)


def discover_cases(pattern: Optional[str] = None, fixtures: str = FIXTURES) -> List[str]:
    """`<CASE>.docx` + `<CASE>.golden.md` 가 둘 다 있는 케이스만 유효하다."""
    cases = []
    for docx in sorted(glob.glob(os.path.join(fixtures, "*.docx"))):
        stem = os.path.splitext(os.path.basename(docx))[0]
        if not os.path.exists(os.path.join(fixtures, stem + ".golden.md")):
            continue
        if pattern and pattern not in stem:
            continue
        cases.append(stem)
    return cases


def paths(case: str, fixtures: str = FIXTURES) -> Tuple[str, str]:
    return (os.path.join(fixtures, case + ".docx"),
            os.path.join(fixtures, case + ".golden.md"))


def committed_ooxml(case: str, fixtures: str = FIXTURES) -> Optional[str]:
    """케이스에 딸린, 저장소에 커밋된 OOXML 디렉터리를 찾는다.

    `L1_naive_spec.docx` 의 짝이 `L1_naive/` 처럼 접미사가 빠진 이름일 수도 있어
    두 형태를 모두 본다.
    """
    for name in (case, case[: -len("_spec")] if case.endswith("_spec") else None):
        if not name:
            continue
        path = os.path.join(fixtures, name)
        if os.path.isdir(path) and os.path.exists(os.path.join(path, "word", "document.xml")):
            return path
    return None


def check_drift(case: str, docx: str, fixtures: str = FIXTURES) -> List[str]:
    """커밋된 OOXML 디렉터리가 docx 와 내용이 같은지 확인.

    둘이 어긋나면 분석(디렉터리를 읽음)과 채점(docx 를 변환기에 넘김)이 서로
    다른 문서를 보게 된다. 조용히 넘어가면 안 되는 종류의 사고다.
    """
    committed = committed_ooxml(case, fixtures)
    if committed is None:
        return []
    diffs = ooxml.drift(docx, committed)
    if diffs:
        return ["%s 와 %s 의 내용이 어긋납니다:" % (os.path.basename(docx),
                                                os.path.relpath(committed, ROOT))] + \
               ["    " + d for d in diffs]
    return []


def tree_path(case: str, fixtures: str = FIXTURES) -> str:
    return os.path.join(fixtures, case + ".tree.json")


def emit_trees(fixtures: str = FIXTURES, pattern: Optional[str] = None) -> int:
    """정답지에서 구조 선언을 생성한다. 부트스트랩 1회용.

    생성한 트리가 스스로의 검증(구간 + 대조)을 통과해야 파일을 쓴다. 통과하지
    못하면 생성기나 파서가 어긋난 것이므로 쓰지 않는 편이 낫다.
    """
    rc = 0
    for case in discover_cases(pattern, fixtures):
        _, golden = paths(case, fixtures)
        with open(golden, "r", encoding="utf-8") as fh:
            text = fh.read()
        doc = mdmodel.parse(text)
        declared = tree.emit(doc, os.path.basename(golden))
        problems = tree.verify_spans(declared, text) + tree.compare(declared, doc)
        if problems:
            print("[BAD] %s: 생성한 트리가 자기 검증을 통과하지 못했습니다" % case,
                  file=sys.stderr)
            for problem in problems[:10]:
                print("      " + problem, file=sys.stderr)
            rc = 1
            continue
        dest = tree_path(case, fixtures)
        tree.dump(declared, dest)
        print("[OK ] %s  ->  %s  (노드 %d개)"
              % (case, os.path.relpath(dest, ROOT), len(declared["nodes"])))
    return rc


def self_test(fixtures: str = FIXTURES) -> int:
    """정답지의 **선언된 구조**와 파서의 파싱 결과를 대조한다.

    예전에는 `compare(golden, golden)` 이었다. 정답지를 정답지와 비교하므로 거의
    항변이었고, `mdmodel` 이 조용히 달라져도 통과했다. 선언 트리를 기준으로
    삼으면 실제 검사가 된다 — 파서가 정답지를 다르게 파싱하는 경우와 정답지가
    바뀌었는데 트리를 안 고친 경우가 모두 잡힌다.

    트리가 없는 케이스는 예전 방식으로 되돌아가고 경고를 낸다.
    """
    rc = 0
    for case in discover_cases(fixtures=fixtures):
        _, golden = paths(case, fixtures)
        with open(golden, "r", encoding="utf-8") as fh:
            text = fh.read()
        gold = mdmodel.parse(text)
        declared = tree.load(tree_path(case, fixtures))

        problems: List[str] = []
        if declared is None:
            print("경고: %s.tree.json 이 없습니다 — 구조 선언 없이 "
                  "정답지 자기 비교로 되돌아갑니다." % case, file=sys.stderr)
            res = compare(gold, mdmodel.parse(text), case=case,
                          engine="golden(self)")
            problems.extend(str(d) for d in res.diffs)
            if res.overall != 1.0:
                problems.append("자기 비교가 만점이 아닙니다: %.4f" % res.overall)
        else:
            problems.extend(tree.verify_spans(declared, text))
            problems.extend(tree.compare(declared, gold))

        prs = probes.run(case, gold)
        bad = [p for p in prs if p.status != probes.PASS]
        ok = not problems and not bad
        print("[%s] %s  %s  features=%d/%d" % (
            "OK " if ok else "BAD", case,
            ("선언 %d노드 대조" % len(declared["nodes"])) if declared
            else "선언 없음",
            len(prs) - len(bad), len(prs)))
        for p in bad:
            print("      %s %s %s :: %s" % (p.status, p.fid, p.name, p.detail))
        for problem in problems[:10]:
            print("      %s" % problem.replace("\n", "\n      "))
        rc |= 0 if ok else 1
    return rc


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="harness", description="word2md 변환 품질 회귀 하네스")
    ap.add_argument("-f", "--fixtures", default=FIXTURES, metavar="DIR",
                    help="픽스처 디렉터리 (<CASE>.docx + <CASE>.golden.md). 기본 00_test/")
    ap.add_argument("-o", "--out", default=None, metavar="DIR",
                    help="출력 디렉터리 (변환 결과·리포트·_ooxml). 기본 <픽스처>/_out")
    ap.add_argument("-c", "--case", help="케이스 이름 부분 일치 필터")
    ap.add_argument("-e", "--engine", action="append", dest="engines_", metavar="NAME",
                    help="실행할 엔진 (여러 번 지정 가능). 생략 시 전부")
    ap.add_argument("-v", "--verbose", action="store_true", help="통과 피처와 블록 차이까지 출력")
    ap.add_argument("--list", action="store_true", help="케이스·엔진 목록만 출력")
    ap.add_argument("--self-test", action="store_true", help="정답 md로 하네스를 검증")
    ap.add_argument("--mutation-test", action="store_true",
                    help="정답을 고의로 망가뜨려 프로브가 실제로 잡는지 검증")
    ap.add_argument("--emit-tree", action="store_true",
                    help="정답지에서 <CASE>.tree.json 구조 선언을 생성 (부트스트랩 1회용)")
    ap.add_argument("--reuse", action="store_true", help="기존 _out/*.md 를 재사용 (변환기 재실행 안 함)")
    ap.add_argument("--allow-network", action="store_true", help="외부 API 어댑터 실행 허용")
    ap.add_argument("--check-fixtures", action="store_true",
                    help="docx 와 커밋된 OOXML 디렉터리의 내용 일치만 검사하고 종료")
    ap.add_argument("--config", default=eng.DEFAULT_CONFIG)
    ap.add_argument("--json", help="JSON 리포트 저장 경로")
    ap.add_argument("--md", help="마크다운 리포트 저장 경로")
    ap.add_argument("--fail-under", type=float, default=None,
                    help="종합 점수가 이 값 미만인 엔진이 있으면 비정상 종료")
    ap.add_argument("--no-color", action="store_true")
    args = ap.parse_args(argv)

    fixtures = os.path.abspath(os.path.expanduser(args.fixtures))
    outdir = os.path.abspath(os.path.expanduser(args.out)) if args.out \
        else os.path.join(fixtures, "_out")
    if not os.path.isdir(fixtures):
        print("픽스처 디렉터리가 없습니다: %s" % fixtures, file=sys.stderr)
        return 2

    registry = eng.load_engines(args.config)
    cases = discover_cases(args.case, fixtures)

    if args.list:
        print("케이스 (%s):" % fixtures)
        for c in cases:
            print("  - %s" % c)
        print("엔진:")
        for name, e in registry.items():
            flags = []
            if not e.enabled:
                flags.append("disabled")
            if e.requires_network:
                flags.append("network")
            print("  - %-24s %s%s" % (name, e.note, (" [%s]" % ",".join(flags)) if flags else ""))
        return 0

    if args.check_fixtures:
        rc = 0
        for case in cases:
            docx, _ = paths(case, fixtures)
            committed = committed_ooxml(case, fixtures)
            if committed is None:
                print("[--] %s: 커밋된 OOXML 디렉터리 없음 (검사 생략)" % case)
                continue
            diffs = ooxml.drift(docx, committed)
            print("[%s] %s  <->  %s" % ("OK " if not diffs else "BAD", case,
                                        os.path.relpath(committed, ROOT)))
            for d in diffs:
                print("      " + d)
            rc |= 1 if diffs else 0
        return rc

    if args.emit_tree:
        return emit_trees(fixtures, args.case)

    if args.self_test:
        return self_test(fixtures)

    if args.mutation_test:
        from . import mutations
        rc = 0
        for case in cases:
            print("=== %s ===" % case)
            rc |= mutations.run(case, paths(case, fixtures)[1])
        return rc

    if not cases:
        print("%s 에서 케이스를 찾지 못했습니다 (<CASE>.docx + <CASE>.golden.md 쌍 필요)."
              % fixtures, file=sys.stderr)
        return 2

    selected = args.engines_ or list(registry)
    unknown = [n for n in selected if n not in registry]
    if unknown:
        print("알 수 없는 엔진: %s" % ", ".join(unknown), file=sys.stderr)
        return 2

    rc = 0
    for case in cases:
        docx, golden = paths(case, fixtures)
        gold = mdmodel.load(golden)

        for line in check_drift(case, docx, fixtures):
            print("경고: " + line if not line.startswith(" ") else line, file=sys.stderr)

        ooxml_dir = ooxml.unzip(docx, ooxml_dir_for(outdir, case))
        assets = ooxml.images(docx, [os.path.basename(s_) for _, s_ in gold.all_images()])

        entries: List[Tuple[Result, List[probes.ProbeResult], float]] = []
        skipped: List[str] = []

        for name in selected:
            engine = registry[name]
            out_md = os.path.join(outdir, name, case + ".md")
            if args.reuse and os.path.exists(out_md):
                outcome = eng.RunOutcome(name, True, md_path=out_md, seconds=0.0)
            else:
                outcome = eng.run_engine(engine, docx, outdir,
                                         allow_network=args.allow_network, ooxml_dir=ooxml_dir)
            if not outcome.ok:
                skipped.append("%-24s %s" % (name, outcome.skipped or outcome.error))
                continue
            cand = mdmodel.load(outcome.md_path)
            warns = mdmodel.unsupported_constructs(cand.raw)
            if warns:
                # 조용히 낮은 점수를 내는 것보다, 채점을 못 믿을 이유를 밝히는 편이 낫다.
                print("경고: %s 출력에 하네스가 모델링하지 않는 구문이 있습니다 — 점수가 실제보다 낮을 수 있습니다:" % name,
                      file=sys.stderr)
                for w in warns:
                    print("    - " + w, file=sys.stderr)
            res = compare(gold, cand, case=case, engine=name)
            res.stats["unsupported_constructs"] = warns
            audit = ooxml.audit_media(os.path.join(outdir, name), assets)
            res.asset_score = audit.score
            res.has_assets = True
            res.stats["assets"] = {
                "expected": audit.expected, "recovered": audit.recovered,
                "missing": audit.missing, "reencoded": audit.reencoded,
                "decorative_emitted": audit.decorative_emitted,
                "files_found": audit.files_found, "score": audit.score,
            }
            entries.append((res, probes.run(case, cand), outcome.seconds))

        entries.sort(key=lambda t: -t[0].overall)
        print(report.console(case, entries, verbose=args.verbose, use_color=not args.no_color))
        if skipped:
            print("건너뛴 엔진")
            for s in skipped:
                print("  " + s)
            print("")

        # 리포트는 따로 지정하지 않으면 출력 디렉터리에 쓴다. 그래야 -o 로
        # 실행 위치를 바꿔도 결과가 한곳에 모인다.
        json_path = args.json or os.path.join(outdir, "report.json")
        md_path = args.md or os.path.join(outdir, "report.md")
        for path, body, label in ((json_path, report.to_json(case, entries), "JSON"),
                                  (md_path, report.to_markdown(case, entries), "MD  ")):
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
            print("%s 리포트 -> %s" % (label, path))

        if args.fail_under is not None:
            for res, _, _ in entries:
                if res.overall < args.fail_under:
                    rc = 1
    return rc
