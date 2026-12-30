"""De-duplication.

Preview edition: exact duplicates only (SHA-256 of case-folded text). The
private version adds near-duplicate detection, which is not included here.
"""
from __future__ import annotations

import hashlib
from typing import Iterable, Iterator


def fingerprint(text: str) -> str:
    return hashlib.sha256(" ".join(text.casefold().split()).encode("utf-8")).hexdigest()


def dedupe(records: Iterable[dict]) -> Iterator[dict]:
    seen: set[str] = set()
    for rec in records:
        fp = fingerprint(rec["text"])
        if fp not in seen:
            seen.add(fp)
            yield rec
