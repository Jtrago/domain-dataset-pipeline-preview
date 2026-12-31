"""Ingestion. The preview reads bundled fictional JSONL samples only."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

from .paths import resolve_inside


def ingest(cfg: dict, root: Path) -> Iterator[dict]:
    path = resolve_inside(root, cfg["input"], "input")
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rec = json.loads(line)
                rec["domain"] = cfg["domain"]
                yield rec
