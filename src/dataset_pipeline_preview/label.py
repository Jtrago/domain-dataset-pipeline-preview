"""Labeling interface.

The private version labels records with a local LLM using per-domain prompts
and schemas. Those prompts and rules are not included. PlaceholderLabeler
attaches empty labels so the rest of the pipeline can be demonstrated.
"""
from __future__ import annotations

from typing import Iterable, Iterator, Protocol


class Labeler(Protocol):
    def label(self, record: dict, fields: list[str]) -> dict: ...


class PlaceholderLabeler:
    name = "placeholder"

    def label(self, record: dict, fields: list[str]) -> dict:
        labels = {f: "placeholder" for f in fields}
        labels.update(labeler=self.name, confidence=0.0)
        return labels


def label_all(records: Iterable[dict], cfg: dict, labeler: Labeler | None = None) -> Iterator[dict]:
    labeler = labeler or PlaceholderLabeler()
    fields = cfg.get("labels", {}).get("fields", [])
    for rec in records:
        yield {**rec, "labels": labeler.label(rec, fields)}
