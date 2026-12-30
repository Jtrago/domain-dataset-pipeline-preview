"""Ingestion. The preview reads bundled fictional JSONL samples only."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator


def ingest(cfg: dict, root: Path) -> Iterator[dict]:
    path = root / cfg["input"]
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rec = json.loads(line)
                rec["domain"] = cfg["domain"]
                yield rec
