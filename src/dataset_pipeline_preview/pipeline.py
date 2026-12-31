"""Run one domain end to end and report counts per stage."""
from __future__ import annotations

import json
from pathlib import Path

from . import DOMAINS
from .clean import clean
from .dedupe import dedupe
from .export import export
from .ingest import ingest
from .label import label_all
from .paths import resolve_inside


def load_config(domain: str, root: Path) -> dict:
    path = resolve_inside(root, Path("config") / f"{domain}.json", "config")
    if not path.exists():
        raise FileNotFoundError(f"No config for domain '{domain}' at {path}")
    cfg = json.loads(path.read_text(encoding="utf-8"))
    if domain not in DOMAINS or not isinstance(cfg, dict) or cfg.get("domain") != domain:
        raise ValueError(f"config for domain '{domain}' must declare the same known domain")
    return cfg


def _count(it, counts: dict, key: str):
    for item in it:
        counts[key] += 1
        yield item


def run_domain(domain: str, root: Path, out_dir: Path, *, no_label=False, dry_run=False) -> dict:
    cfg = load_config(domain, root)
    # Check the output folder before any stage runs, including dry runs.
    resolve_inside(root, out_dir, "output")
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
    out_dir = resolve_inside(root, out_dir, "output")
    manifest = export(stream, cfg, out_dir)
    return {"domain": domain, **counts, "split": manifest["counts"]}
