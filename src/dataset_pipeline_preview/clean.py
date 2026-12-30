"""Basic cleaning: strip HTML tags, normalize whitespace, filter by length."""
from __future__ import annotations

import html
import re
from typing import Iterable, Iterator

_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    return _WS.sub(" ", html.unescape(_TAG.sub(" ", text))).strip()


def clean(records: Iterable[dict], cfg: dict) -> Iterator[dict]:
    lo = cfg.get("cleaning", {}).get("min_chars", 40)
    hi = cfg.get("cleaning", {}).get("max_chars", 20000)
    for rec in records:
        text = normalize_text(rec.get("text", ""))
        if lo <= len(text) <= hi:
            yield {**rec, "text": text}
