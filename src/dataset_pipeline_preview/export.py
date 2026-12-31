"""Export: deterministic train/val/test split to gzipped JSONL plus a manifest."""
from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
from typing import Iterable

SPLITS = ("train", "val", "test")


def assign_split(record_id: str, ratios: dict) -> str:
    bucket = int(hashlib.sha256(record_id.encode("utf-8")).hexdigest()[:8], 16) / 16 ** 8
    edge = 0.0
    for name in SPLITS:
        edge += ratios.get(name, 0.0)
        if bucket < edge:
            return name
    return "test"


def export(records: Iterable[dict], cfg: dict, out_dir: Path) -> dict:
    ratios = cfg.get("split", {"train": 0.8, "val": 0.1, "test": 0.1})
    buckets: dict[str, list[dict]] = {s: [] for s in SPLITS}
    for rec in records:
        buckets[assign_split(rec["id"], ratios)].append(rec)
    dest = (out_dir / cfg["domain"]).resolve()
    if out_dir.resolve() not in dest.parents:
        raise ValueError("output folder for domain must stay inside the output directory")
    dest.mkdir(parents=True, exist_ok=True)
    counts = {}
    for name, rows in buckets.items():
        with gzip.open(dest / f"{name}.jsonl.gz", "wt", encoding="utf-8") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        counts[name] = len(rows)
    manifest = {"domain": cfg["domain"], "counts": counts, "total": sum(counts.values()),
                "files": [f"{s}.jsonl.gz" for s in SPLITS], "preview_edition": True}
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
