"""Path confinement helpers.

Config, input and output paths are resolved (symlinks included) and must stay
inside the project folder, so a modified local config cannot read or write
files elsewhere.
"""
from __future__ import annotations

from pathlib import Path


class PathEscapeError(ValueError):
    """Raised when a configured path resolves outside the project folder."""


def resolve_inside(base: Path, candidate: str | Path, label: str) -> Path:
    """Resolve *candidate* (relative to *base*) and require it to stay inside *base*."""
    base_resolved = Path(base).resolve()
    target = Path(candidate)
    if not target.is_absolute():
        target = base_resolved / target
    target = target.resolve()
    if target != base_resolved and base_resolved not in target.parents:
        raise PathEscapeError(f"{label} path must stay inside the project folder")
    return target
