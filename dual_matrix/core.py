"""
Dual Matrix core — RITE (geometric mean) + IceSun (harmonic mean) + Ka boost.
Scores are 0–100. Higher = more densified value under that axis.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from math import prod
from typing import Any


def _clamp(x: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, x))


def geometric_mean(values: list[float]) -> float:
    vals = [max(v, 0.01) for v in values]
    return prod(vals) ** (1.0 / len(vals))


def harmonic_mean(values: list[float]) -> float:
    vals = [max(v, 0.01) for v in values]
    return len(vals) / sum(1.0 / v for v in vals)


RITE_AXES = ("resources", "intensity", "transformation", "efficiency")
ICESUN_AXES = (
    "conversion",
    "ressources",
    "marche",
    "intensite",
    "couts",
    "ba",
    "vitalite",
    "relation",
)


@dataclass
class MatrixResult:
    mode: str
    ka: float
    rite: dict[str, float]
    icesun: dict[str, float]
    rite_score: float
    icesun_score: float
    hybrid_score: float
    chosen_score: float
    narrative: str
    signals: dict[str, Any] = field(default_factory=dict)
    plugins_applied: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class DualMatrixEngine:
    """Compute RITE / IceSun / Hybrid scores from axis dicts + Ka."""

    def __init__(self, ka: float = 50.0):
        self.ka = _clamp(ka, 1, 100)

    def ka_factor(self) -> float:
        # 1.0 at Ka=50, up to ~1.35 at Ka=100, down to ~0.75 at Ka=1
        return 0.75 + (self.ka / 100.0) * 0.60

    def score_rite(self, axes: dict[str, float]) -> tuple[dict[str, float], float]:
        clean = {k: _clamp(float(axes.get(k, 50))) for k in RITE_AXES}
        boosted = {k: _clamp(v * self.ka_factor()) for k, v in clean.items()}
        return boosted, _clamp(geometric_mean(list(boosted.values())))

    def score_icesun(self, axes: dict[str, float]) -> tuple[dict[str, float], float]:
        clean = {k: _clamp(float(axes.get(k, 50))) for k in ICESUN_AXES}
        # Vitalité absorbs Ka more directly
        clean["vitalite"] = _clamp(clean["vitalite"] * (0.85 + self.ka / 200.0))
        boosted = {k: _clamp(v * (1.0 + (self.ka - 50) / 250.0)) for k, v in clean.items()}
        return boosted, _clamp(harmonic_mean(list(boosted.values())))

    def run(
        self,
        rite_axes: dict[str, float],
        icesun_axes: dict[str, float],
        mode: str = "hybrid",
        signals: dict[str, Any] | None = None,
        plugins_applied: list[str] | None = None,
        narrative: str = "",
    ) -> MatrixResult:
        r_axes, r_score = self.score_rite(rite_axes)
        i_axes, i_score = self.score_icesun(icesun_axes)
        hybrid = _clamp(0.45 * r_score + 0.55 * i_score)

        mode = (mode or "hybrid").lower()
        if mode == "rite":
            chosen = r_score
        elif mode == "icesun":
            chosen = i_score
        elif mode == "auto":
            chosen = r_score if r_score >= i_score else i_score
            mode = "auto→rite" if r_score >= i_score else "auto→icesun"
        else:
            mode = "hybrid"
            chosen = hybrid

        return MatrixResult(
            mode=mode,
            ka=self.ka,
            rite=r_axes,
            icesun=i_axes,
            rite_score=round(r_score, 2),
            icesun_score=round(i_score, 2),
            hybrid_score=round(hybrid, 2),
            chosen_score=round(chosen, 2),
            narrative=narrative,
            signals=signals or {},
            plugins_applied=plugins_applied or [],
        )
