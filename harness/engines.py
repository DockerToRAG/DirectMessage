"""변환기 어댑터.

두 가지 방식을 지원한다.

  kind=cli   docx를 받아 md를 쓰는 커맨드를 실행한다. 플레이스홀더:
             {docx} {ooxml} {out} {outdir} {mediadir} {stem} {outroot} {root}

             {ooxml} 은 docx 를 풀어놓은 디렉터리다. 이 프로젝트의 변환기는
             README 대로 unzip 한 OOXML 트리를 직접 읽으므로 그쪽을 쓴다.
  kind=dir   이미 만들어 둔 md를 읽는다. API 기반 변환기(Upstage 등)의 출력을
             손으로 떨궈 놓고 채점할 때 쓴다.

네트워크/유료 API를 호출하는 어댑터는 `requires_network: true`로 표시하고,
`--allow-network`를 명시하지 않으면 실행하지 않는다. 문서를 외부로 보내는
동작이므로 기본값으로 돌리지 않는다.
"""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_CONFIG = os.path.join(HERE, "engines.json")


@dataclass
class Engine:
    name: str
    kind: str = "cli"
    cmd: List[str] = field(default_factory=list)
    path: str = ""
    note: str = ""
    requires_network: bool = False
    enabled: bool = True
    timeout: int = 600


@dataclass
class RunOutcome:
    engine: str
    ok: bool
    md_path: str = ""
    seconds: float = 0.0
    skipped: str = ""
    error: str = ""


def load_engines(config: str = DEFAULT_CONFIG) -> Dict[str, Engine]:
    with open(config, "r", encoding="utf-8") as fh:
        raw = json.load(fh)
    return {name: Engine(name=name, **spec) for name, spec in raw.get("engines", {}).items()}


def _fill(template: str, ctx: Dict[str, str]) -> str:
    for key, val in ctx.items():
        template = template.replace("{%s}" % key, val)
    return template


def run_engine(engine: Engine, docx: str, outdir: str, *,
               allow_network: bool = False, ooxml_dir: str = "") -> RunOutcome:
    stem = os.path.splitext(os.path.basename(docx))[0]
    engine_dir = os.path.join(outdir, engine.name)
    out_md = os.path.join(engine_dir, stem + ".md")
    ctx = {
        "docx": os.path.abspath(docx),
        "ooxml": os.path.abspath(ooxml_dir) if ooxml_dir else "",
        "out": out_md,
        "outdir": engine_dir,
        "mediadir": os.path.join(engine_dir, "media"),
        "stem": stem,
        "root": ROOT,
        "outroot": os.path.abspath(outdir),
    }

    if not engine.enabled:
        return RunOutcome(engine.name, False, skipped="비활성 (engines.json enabled=false)")

    if engine.kind == "dir":
        src = _fill(engine.path, ctx)
        if not os.path.exists(src):
            return RunOutcome(engine.name, False,
                              skipped="출력 파일 없음: %s" % os.path.relpath(src, ROOT))
        os.makedirs(engine_dir, exist_ok=True)
        if os.path.abspath(src) != os.path.abspath(out_md):
            shutil.copyfile(src, out_md)
        return RunOutcome(engine.name, True, md_path=out_md)

    if engine.requires_network and not allow_network:
        return RunOutcome(engine.name, False,
                          skipped="외부 API 호출 필요 — --allow-network 를 명시해야 실행됨")

    cmd = [_fill(c, ctx) for c in engine.cmd]
    if not shutil.which(cmd[0]):
        return RunOutcome(engine.name, False, skipped="실행 파일 없음: %s" % cmd[0])

    os.makedirs(engine_dir, exist_ok=True)
    start = time.time()
    try:
        proc = subprocess.run(cmd, cwd=engine_dir, capture_output=True, text=True, timeout=engine.timeout)
    except subprocess.TimeoutExpired:
        return RunOutcome(engine.name, False, seconds=time.time() - start,
                          error="timeout > %ds" % engine.timeout)
    elapsed = time.time() - start

    if not os.path.exists(out_md):
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-3:]
        return RunOutcome(engine.name, False, seconds=elapsed,
                          error="출력 없음 (rc=%d) %s" % (proc.returncode, " / ".join(tail)))
    return RunOutcome(engine.name, True, md_path=out_md, seconds=elapsed)
