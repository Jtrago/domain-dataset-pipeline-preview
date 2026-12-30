"""Run one domain end to end and report counts per stage."""
from __future__ import annotations

import json
from pathlib import Path

from .clean import clean
from .dedupe import dedupe
from .export import export
from .ingest import ingest
from .label import label_all


def load_config(domain: str, root: Path) -> dict:
    path = root / "config" / f"{domain}.json"
    if not path.exists():
        raise FileNotFoundError(f"No config for domain '{domain}' at {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _count(it, counts: dict, key: str):
    for item in it:
        counts[key] += 1
        yield item


def run_domain(domain: str, root: Path, out_dir: Path, *, no_label=False, dry_run=False) -> dict:
    cfg = load_config(domain, root)
    counts = {"ingested": 0, "cleaned": 0, "deduplicated": 0, "labeled": 0}
    stream = _count(ingest(cfg, root), counts, "ingested")
    stream = _count(clean(stream, cfg), counts, "cleaned")
    stream = _count(dedupe(stream), counts, "deduplicated")
    if not no_label:
        stream = _count(label_all(stream, cfg), counts, "labeled")
    if dry_run:
        for _ in stream:
            pass
        return {"domain": domain, **counts, "dry_run": True}
    manifest = export(stream, cfg, out_dir)
    return {"domain": domain, **counts, "split": manifest["counts"]}
