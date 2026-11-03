"""정답(golden) 대비 3층 비교.

features.md §3의 권고를 그대로 구현한다.

    L1 구조 일치  헤딩 트리(레벨·순서·텍스트)
    L2 블록 일치  표 개수/행렬/헤더, 이미지 개수/순서, 목록 항목 수
    L3 텍스트 유사도  블록별 정규화 후 문자 단위 Levenshtein >= 0.98

완전 문자열 일치는 취약하므로 쓰지 않는다. 대신 어느 층에서 깨졌는지를
분리해 보여주는 것이 이 모듈의 목적이다.
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from .mdmodel import Block, Doc, norm_text
from .similarity import ratio, seq_ratio

TEXT_THRESHOLD = 0.98


@dataclass
class Diff:
    layer: str          # structure | block | text | frontmatter
    kind: str           # missing | extra | changed
    detail: str
    expected: str = ""
    actual: str = ""
    score: Optional[float] = None

    def __str__(self) -> str:
        head = "[%s/%s] %s" % (self.layer, self.kind, self.detail)
        if self.expected or self.actual:
            head += "\n      expected: %s\n      actual:   %s" % (self.expected or "-", self.actual or "-")
        return head


@dataclass
class Result:
    case: str = ""
    engine: str = ""
    structure_score: float = 0.0
    block_score: float = 0.0
    text_score: float = 0.0
    frontmatter_score: float = 0.0
    diffs: List[Diff] = field(default_factory=list)
    stats: Dict[str, Any] = field(default_factory=dict)

    asset_score: float = 1.0
    has_assets: bool = False

    @property
    def overall_3layer(self) -> float:
        """features.md §3 이 정의한 원래 3층 점수 (자산 제외)."""
        return round(
            0.35 * self.structure_score
            + 0.35 * self.block_score
            + 0.25 * self.text_score
            + 0.05 * self.frontmatter_score,
            4,
        )

    @property
    def overall(self) -> float:
        """자산까지 포함한 종합.

        features.md §3 은 3층만 정의하지만, 이미지 파일을 못 내놓는 변환기와
        원본 바이트를 지키는 변환기가 같은 점수를 받는 건 실사용 판단을
        왜곡한다. 자산을 5번째 층으로 넣되 원래 점수도 `overall_3layer` 로
        함께 노출한다 (명세 개정 제안 FIX-11).
        """
        if not self.has_assets:
            return self.overall_3layer
        return round(
            0.30 * self.structure_score
            + 0.30 * self.block_score
            + 0.20 * self.text_score
            + 0.15 * self.asset_score
            + 0.05 * self.frontmatter_score,
            4,
        )

    def layer_diffs(self, layer: str) -> List[Diff]:
        return [d for d in self.diffs if d.layer == layer]


def _heading_tree(doc: Doc) -> List[Tuple[int, str]]:
    return [(b.level, norm_text(b.text)) for b in doc.headings]


def compare_structure(gold: Doc, cand: Doc, res: Result) -> None:
    g, c = _heading_tree(gold), _heading_tree(cand)
    res.structure_score = round(seq_ratio(g, c), 4)
    res.stats["headings"] = {"golden": len(g), "actual": len(c)}

    # 레벨이 일정하게 밀린 것과 헤딩 트리가 실제로 깨진 것은 원인도 수정 비용도
    # 다르다. 텍스트·순서가 그대로면 "일괄 오프셋"으로 따로 지목한다.
    gt, ct = [t for _, t in g], [t for _, t in c]
    if gt and gt == ct:
        deltas = {cl - gl for (gl, _), (cl, _) in zip(g, c)}
        if len(deltas) == 1 and deltas != {0}:
            res.diffs.append(Diff(
                "structure", "changed",
                "헤딩 텍스트·순서는 전부 일치하나 레벨이 일괄 %+d 만큼 밀림" % deltas.pop(),
                "h%d %s" % g[0], "h%d %s" % c[0]))
            res.stats["heading_level_offset"] = True
            return

    sm = difflib.SequenceMatcher(a=g, b=c, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if tag in ("delete", "replace"):
            for k in range(i1, i2):
                partner = c[j1 + (k - i1)] if tag == "replace" and j1 + (k - i1) < j2 else None
                if partner:
                    res.diffs.append(
                        Diff("structure", "changed", "헤딩 불일치",
                             "h%d %s" % g[k], "h%d %s" % partner)
                    )
                else:
                    res.diffs.append(Diff("structure", "missing", "헤딩 누락", "h%d %s" % g[k]))
        if tag == "insert" or (tag == "replace" and (j2 - j1) > (i2 - i1)):
            for k in range(j1 + (i2 - i1 if tag == "replace" else 0), j2):
                res.diffs.append(Diff("structure", "extra", "정답에 없는 헤딩", "", "h%d %s" % c[k]))


def _block_profile(doc: Doc) -> Dict[str, Any]:
    return {
        "tables": [{"shape": b.shape, "aligns": b.aligns, "header_blank": b.header_blank} for b in doc.tables],
        "images": [norm_text(a) for a, _ in doc.all_images()],
        "lists": [(b.ordered, len(b.items)) for b in doc.lists],
        "quotes": len(doc.of("quote")),
        "code": len(doc.of("code")),
        "kinds": [b.kind for b in doc.blocks],
    }


def compare_blocks(gold: Doc, cand: Doc, res: Result) -> None:
    gp, cp = _block_profile(gold), _block_profile(cand)
    res.stats["blocks"] = {
        "golden": {k: (len(v) if isinstance(v, list) else v) for k, v in gp.items()},
        "actual": {k: (len(v) if isinstance(v, list) else v) for k, v in cp.items()},
    }

    scores: List[float] = []

    # --- 표 -------------------------------------------------------------
    gt, ct = gp["tables"], cp["tables"]
    tbl_hits = 0
    for idx in range(max(len(gt), len(ct))):
        g = gt[idx] if idx < len(gt) else None
        c = ct[idx] if idx < len(ct) else None
        if g is None:
            res.diffs.append(Diff("block", "extra", "정답에 없는 표 #%d" % (idx + 1), "", "%dx%d" % c["shape"]))
            continue
        if c is None:
            res.diffs.append(Diff("block", "missing", "표 #%d 누락" % (idx + 1), "%dx%d" % g["shape"]))
            continue
        ok = True
        if g["shape"] != c["shape"]:
            ok = False
            res.diffs.append(Diff("block", "changed", "표 #%d 행렬 불일치" % (idx + 1),
                                  "%dx%d" % g["shape"], "%dx%d" % c["shape"]))
        if g["aligns"] != c["aligns"]:
            ok = False
            res.diffs.append(Diff("block", "changed", "표 #%d 정렬 정보 불일치" % (idx + 1),
                                  ",".join(g["aligns"]), ",".join(c["aligns"])))
        if g["header_blank"] != c["header_blank"]:
            ok = False
            res.diffs.append(Diff("block", "changed", "표 #%d 헤더 행 유무 불일치" % (idx + 1),
                                  "header=%s" % (not g["header_blank"]), "header=%s" % (not c["header_blank"])))
        tbl_hits += 1 if ok else 0
    scores.append(tbl_hits / len(gt) if gt else 1.0)

    # --- 이미지 (개수 + 순서 + alt) --------------------------------------
    gi, ci = gp["images"], cp["images"]
    scores.append(seq_ratio(gi, ci))
    sm = difflib.SequenceMatcher(a=gi, b=ci, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        for k in range(i1, i2):
            partner = ci[j1 + (k - i1)] if j1 + (k - i1) < j2 else None
            if partner is not None:
                res.diffs.append(Diff("block", "changed", "이미지 #%d alt 불일치" % (k + 1), gi[k], partner))
            else:
                res.diffs.append(Diff("block", "missing", "이미지 #%d 누락" % (k + 1), gi[k]))
        for k in range(j1 + (i2 - i1), j2):
            res.diffs.append(Diff("block", "extra", "정답에 없는 이미지", "", ci[k]))

    # --- 목록 -----------------------------------------------------------
    gl, cl = gp["lists"], cp["lists"]
    scores.append(seq_ratio(gl, cl))
    if gl != cl:
        res.diffs.append(Diff("block", "changed", "목록 구성 불일치",
                              str(gl), str(cl)))

    # --- 인용 / 코드 블록 -------------------------------------------------
    for key, label in (("quotes", "인용 블록"), ("code", "코드 블록")):
        if gp[key] != cp[key]:
            res.diffs.append(Diff("block", "changed", "%s 개수 불일치" % label, str(gp[key]), str(cp[key])))
        scores.append(1.0 if gp[key] == cp[key] else 0.0)

    res.block_score = round(sum(scores) / len(scores), 4)


def align_blocks(gold: Doc, cand: Doc) -> List[Tuple[Optional[Block], Optional[Block]]]:
    """golden/candidate 블록을 시그니처로 정렬. replace 구간은 위치로 짝짓는다."""
    ga = [b.signature() for b in gold.blocks]
    ca = [b.signature() for b in cand.blocks]
    pairs: List[Tuple[Optional[Block], Optional[Block]]] = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=ga, b=ca, autojunk=False).get_opcodes():
        if tag == "equal":
            pairs.extend((gold.blocks[i1 + k], cand.blocks[j1 + k]) for k in range(i2 - i1))
        elif tag == "replace":
            for k in range(max(i2 - i1, j2 - j1)):
                pairs.append((
                    gold.blocks[i1 + k] if i1 + k < i2 else None,
                    cand.blocks[j1 + k] if j1 + k < j2 else None,
                ))
        elif tag == "delete":
            pairs.extend((gold.blocks[k], None) for k in range(i1, i2))
        else:
            pairs.extend((None, cand.blocks[k]) for k in range(j1, j2))
    return pairs


def compare_text(gold: Doc, cand: Doc, res: Result) -> None:
    scores: List[float] = []
    for g, c in align_blocks(gold, cand):
        if g is None:
            res.diffs.append(Diff("text", "extra", "정답에 없는 블록", "", c.describe()))
            continue
        if c is None:
            scores.append(0.0)
            res.diffs.append(Diff("text", "missing", "블록 누락", g.describe()))
            continue
        r = ratio(g.plain(), c.plain())
        scores.append(r)
        if r < TEXT_THRESHOLD:
            res.diffs.append(
                Diff("text", "changed", "블록 텍스트 유사도 %.3f < %.2f" % (r, TEXT_THRESHOLD),
                     g.plain()[:110], c.plain()[:110], score=r)
            )
    res.text_score = round(sum(scores) / len(scores), 4) if scores else 0.0
    res.stats["text_blocks_compared"] = len(scores)


def compare_frontmatter(gold: Doc, cand: Doc, res: Result) -> None:
    g, c = gold.frontmatter, cand.frontmatter
    if not g:
        res.frontmatter_score = 1.0
        return
    hits = 0
    for k, v in g.items():
        actual = c.get(k)
        if actual is None:
            res.diffs.append(Diff("frontmatter", "missing", "frontmatter 키 누락: %s" % k, v))
        elif norm_text(actual) != norm_text(v):
            res.diffs.append(Diff("frontmatter", "changed", "frontmatter 값 불일치: %s" % k, v, actual))
        else:
            hits += 1
    for k in c:
        if k not in g:
            res.diffs.append(Diff("frontmatter", "extra", "정답에 없는 frontmatter 키: %s" % k, "", c[k]))
    res.frontmatter_score = round(hits / len(g), 4)


def compare(gold: Doc, cand: Doc, *, case: str = "", engine: str = "") -> Result:
    res = Result(case=case, engine=engine)
    compare_frontmatter(gold, cand, res)
    compare_structure(gold, cand, res)
    compare_blocks(gold, cand, res)
    compare_text(gold, cand, res)
    return res
