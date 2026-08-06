"""Plug-ins artisan: Gearshift, Equalizer, Sliders, KaMirror."""
from __future__ import annotations

from copy import deepcopy
from typing import Iterable


class Sliders:
    """Ajustements fins par axe (delta en points 0–100)."""

    def __init__(self, deltas: dict[str, float] | None = None):
        self.deltas = deltas or {}

    def apply(self, axes: dict[str, float]) -> dict[str, float]:
        out = deepcopy(axes)
        for k, d in self.deltas.items():
            if k in out:
                out[k] = max(0.0, min(100.0, out[k] + d))
        return out


class Gearshift:
    """Réorientation rapide: boost un cluster d'axes, léger drain sur le reste."""

    def __init__(self, focus: Iterable[str], boost: float = 12.0, drain: float = 3.0):
        self.focus = set(focus)
        self.boost = boost
        self.drain = drain

    def apply(self, axes: dict[str, float]) -> dict[str, float]:
        out = {}
        for k, v in axes.items():
            if k in self.focus:
                out[k] = min(100.0, v + self.boost)
            else:
                out[k] = max(0.0, v - self.drain)
        return out


class Equalizer:
    """Harmonise des paires d'axes (tire vers la moyenne pour éviter déséquilibre)."""

    def __init__(self, pairs: list[tuple[str, str]], strength: float = 0.35):
        self.pairs = pairs
        self.strength = strength

    def apply(self, axes: dict[str, float]) -> dict[str, float]:
        out = deepcopy(axes)
        for a, b in self.pairs:
            if a in out and b in out:
                mid = (out[a] + out[b]) / 2.0
                out[a] = out[a] + (mid - out[a]) * self.strength
                out[b] = out[b] + (mid - out[b]) * self.strength
        return out


class KaMirror:
    """Reflète le Ka sur vitalité + relation (IceSun) et efficiency (RITE)."""

    def __init__(self, ka: float):
        self.ka = max(1.0, min(100.0, ka))

    def apply_icesun(self, axes: dict[str, float]) -> dict[str, float]:
        out = deepcopy(axes)
        pulse = (self.ka - 50.0) * 0.25
        for k in ("vitalite", "relation"):
            if k in out:
                out[k] = max(0.0, min(100.0, out[k] + pulse))
        return out

    def apply_rite(self, axes: dict[str, float]) -> dict[str, float]:
        out = deepcopy(axes)
        pulse = (self.ka - 50.0) * 0.2
        if "efficiency" in out:
            out["efficiency"] = max(0.0, min(100.0, out["efficiency"] + pulse))
        return out
