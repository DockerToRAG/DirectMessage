"""리포트 출력: 콘솔 / JSON / 마크다운."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .compare import Result
from .probes import FAIL, PARTIAL, PASS, ProbeResult

MARK = {PASS: "PASS", PARTIAL: "PART", FAIL: "FAIL"}
COLOR = {PASS: "\033[32m", PARTIAL: "\033[33m", FAIL: "\033[31m"}
RESET = "\033[0m"


def _c(text: str, status: str, use_color: bool) -> str:
    return "%s%s%s" % (COLOR[status], text, RESET) if use_color else text


def _width(s: str) -> int:
    """한글은 터미널에서 2칸을 먹는다."""
    import unicodedata
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def _pad(s: str, n: int) -> str:
    return s + " " * max(0, n - _width(s))


def probe_summary(probes: Sequence[ProbeResult]) -> Dict[str, int]:
    out = {PASS: 0, PARTIAL: 0, FAIL: 0}
    for p in probes:
        out[p.status] += 1
    return out


def console(case: str, entries: List[Tuple[Result, List[ProbeResult], float]],
            *, verbose: bool = False, use_color: bool = True) -> str:
    lines: List[str] = []
    w = lines.append
    w("")
    w("=" * 78)
    w("CASE  %s" % case)
    w("=" * 78)

    w("")
    w("%s %s %s %s %s %s %s %s %s" % (_pad("ENGINE", 22), _pad("OVERALL", 8), _pad("(3층)", 7),
                                      _pad("STRUCT", 7), _pad("BLOCK", 7), _pad("TEXT", 7),
                                      _pad("ASSETS", 7), _pad("FEATURES", 14), "TIME"))
    w("-" * 94)
    for res, probes, secs in entries:
        s = probe_summary(probes)
        total = len(probes) or 1
        feat = "%d/%d" % (s[PASS], total)
        if s[PARTIAL]:
            feat += " (+%d부분)" % s[PARTIAL]
        a = res.stats.get("assets")
        assets = "%d/%d" % (a["recovered"], a["expected"]) if a else "-"
        w("%s %s %s %s %s %s %s %s %s" % (
            _pad(res.engine, 22),
            _pad("%.3f" % res.overall, 8),
            _pad("%.3f" % res.overall_3layer, 7),
            _pad("%.3f" % res.structure_score, 7),
            _pad("%.3f" % res.block_score, 7),
            _pad("%.3f" % res.text_score, 7),
            _pad(assets, 7),
            _pad(feat, 14),
            "%.1fs" % secs,
        ))

    for res, probes, _ in entries:
        w("")
        w("-" * 78)
        w("피처 판정 — %s" % res.engine)
        w("-" * 78)
        for p in probes:
            if p.status == PASS and not verbose:
                continue
            w("  %s %s %s %s" % (
                _c(MARK[p.status], p.status, use_color),
                _pad(p.fid, 4),
                _pad("[%s] %s" % (p.difficulty, p.name), 30),
                p.detail,
            ))
        s = probe_summary(probes)
        w("  -> PASS %d / PARTIAL %d / FAIL %d" % (s[PASS], s[PARTIAL], s[FAIL]))
        a = res.stats.get("assets")
        if a:
            bits = ["원본 바이트 회수 %d/%d" % (a["recovered"], a["expected"])]
            if a["missing"]:
                bits.append("누락: " + ", ".join(a["missing"]))
            if a["reencoded"]:
                bits.append("원본과 다른 이미지 %d개 (재인코딩/크롭)" % a["reencoded"])
            if a["decorative_emitted"]:
                bits.append("제거했어야 할 장식 이미지 %d개 출력" % a["decorative_emitted"])
            w("  -> 자산: " + " | ".join(bits))

        if verbose and res.diffs:
            w("")
            w("  구조·블록·텍스트 차이 (상위 20건)")
            for d in res.diffs[:20]:
                w("    " + str(d).replace("\n", "\n    "))
            if len(res.diffs) > 20:
                w("    ... 외 %d건" % (len(res.diffs) - 20))
    w("")
    return "\n".join(lines)


def to_json(case: str, entries: List[Tuple[Result, List[ProbeResult], float]]) -> str:
    payload = {
        "case": case,
        "engines": [
            {
                "engine": res.engine,
                "scores": {
                    "overall": res.overall,
                    "overall_3layer": res.overall_3layer,
                    "assets": res.asset_score,
                    "structure": res.structure_score,
                    "block": res.block_score,
                    "text": res.text_score,
                    "frontmatter": res.frontmatter_score,
                },
                "seconds": round(secs, 3),
                "stats": res.stats,
                "features": [
                    {"id": p.fid, "name": p.name, "difficulty": p.difficulty,
                     "status": p.status, "detail": p.detail}
                    for p in probes
                ],
                "diffs": [
                    {"layer": d.layer, "kind": d.kind, "detail": d.detail,
                     "expected": d.expected, "actual": d.actual, "score": d.score}
                    for d in res.diffs
                ],
            }
            for res, probes, secs in entries
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def to_markdown(case: str, entries: List[Tuple[Result, List[ProbeResult], float]]) -> str:
    out: List[str] = ["# 변환 품질 리포트 — %s" % case, ""]
    out += ["| 엔진 | 종합 | 3층 | 구조 | 블록 | 텍스트 | 자산 | 피처 PASS | 시간 |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for res, probes, secs in entries:
        s = probe_summary(probes)
        a = res.stats.get("assets")
        out.append("| %s | %.3f | %.3f | %.3f | %.3f | %.3f | %s | %d/%d | %.1fs |" % (
            res.engine, res.overall, res.overall_3layer,
            res.structure_score, res.block_score, res.text_score,
            "%d/%d" % (a["recovered"], a["expected"]) if a else "-",
            s[PASS], len(probes), secs))

    if entries:
        out += ["", "## 피처별 판정", ""]
        names = [res.engine for res, _, _ in entries]
        out.append("| ID | 난이도 | 피처 | " + " | ".join(names) + " |")
        out.append("|---|:---:|---|" + "|".join([":---:"] * len(names)) + "|")
        base = entries[0][1]
        for i, probe in enumerate(base):
            cells = [MARK[e[1][i].status] for e in entries]
            out.append("| %s | %s | %s | %s |" % (probe.fid, probe.difficulty, probe.name, " | ".join(cells)))

        out += ["", "## 실패 상세", ""]
        for res, probes, _ in entries:
            bad = [p for p in probes if p.status != PASS]
            out += ["### %s" % res.engine, ""]
            if not bad:
                out += ["전 피처 통과.", ""]
                continue
            out += ["| ID | 상태 | 내용 |", "|---|:---:|---|"]
            out += ["| %s | %s | %s |" % (p.fid, MARK[p.status], p.detail.replace("|", "\\|")) for p in bad]
            out.append("")
    return "\n".join(out)
