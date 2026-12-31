"""dataset-pipeline-preview command line."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import DOMAINS
from .paths import PathEscapeError, resolve_inside
from .pipeline import run_domain


def _fmt(r: dict) -> str:
    line = (f"{r['domain']}: ingested={r['ingested']} cleaned={r['cleaned']} "
            f"deduplicated={r['deduplicated']} labeled={r['labeled']}")
    if "split" in r:
        s = r["split"]
        line += f" -> train={s['train']} val={s['val']} test={s['test']}"
    return line + (" (dry run)" if r.get("dry_run") else "")


def _run(args) -> int:
    root = Path(args.root)
    domains = DOMAINS if args.all else (args.domain,)
    try:
        for d in domains:
            print(_fmt(run_domain(d, root, Path(args.out), no_label=args.no_label, dry_run=args.dry_run)))
    except (PathEscapeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def _stats(args) -> int:
    found = False
    try:
        out = resolve_inside(Path.cwd(), args.out, "output")
    except PathEscapeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for manifest in sorted(out.glob("*/manifest.json")):
        m = json.loads(manifest.read_text(encoding="utf-8"))
        print(f"{m['domain']}: total={m['total']} {m['counts']}")
        found = True
    if not found:
        print("no datasets found; run the pipeline first")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="dataset-pipeline-preview",
                                description="Domain dataset pipeline (preview edition, fictional samples)")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the pipeline")
    g = r.add_mutually_exclusive_group(required=True)
    g.add_argument("--domain", choices=DOMAINS)
    g.add_argument("--all", action="store_true")
    r.add_argument("--no-label", action="store_true")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--root", default=".", help="folder containing config/ and samples/")
    r.add_argument("--out", default="output")
    r.set_defaults(func=_run)
    s = sub.add_parser("stats", help="summarize exported datasets")
    s.add_argument("--out", default="output")
    s.set_defaults(func=_stats)
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
