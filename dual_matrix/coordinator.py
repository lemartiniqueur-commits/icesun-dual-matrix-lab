"""Coordinator: assemble agents → axes → plugins → DualMatrixEngine."""
from __future__ import annotations

from typing import Any

from .core import DualMatrixEngine, MatrixResult
from .plugins import Equalizer, Gearshift, KaMirror, Sliders


class Coordinator:
    def __init__(self, ka: float = 50.0):
        self.ka = ka
        self.engine = DualMatrixEngine(ka=ka)

    def run(
        self,
        rite_axes: dict[str, float],
        icesun_axes: dict[str, float],
        mode: str = "hybrid",
        gearshift_focus: list[str] | None = None,
        equalizer_pairs: list[list[str]] | None = None,
        slider_deltas: dict[str, float] | None = None,
        signals: dict[str, Any] | None = None,
        narrative: str = "",
    ) -> MatrixResult:
        applied: list[str] = []

        # Map short IceSun keys (C,R,M...) if provided in gearshift
        key_map = {
            "C": "conversion",
            "R": "ressources",
            "M": "marche",
            "I": "intensite",
            "K": "couts",
            "B": "ba",
            "V": "vitalite",
            "Rel": "relation",
        }

        icesun = dict(icesun_axes)
        rite = dict(rite_axes)

        mirror = KaMirror(self.ka)
        icesun = mirror.apply_icesun(icesun)
        rite = mirror.apply_rite(rite)
        applied.append("KaMirror")

        if gearshift_focus:
            focus = [key_map.get(x, x) for x in gearshift_focus]
            # split focus between matrices by known keys
            i_focus = [f for f in focus if f in icesun]
            r_focus = [f for f in focus if f in rite]
            if i_focus:
                icesun = Gearshift(i_focus).apply(icesun)
            if r_focus:
                rite = Gearshift(r_focus).apply(rite)
            # default: if only IceSun short codes, still mark plugin
            applied.append(f"Gearshift:{','.join(gearshift_focus)}")

        if equalizer_pairs:
            pairs = []
            for p in equalizer_pairs:
                if len(p) == 2:
                    a = key_map.get(p[0], p[0])
                    b = key_map.get(p[1], p[1])
                    pairs.append((a, b))
            if pairs:
                icesun = Equalizer(pairs).apply(icesun)
                applied.append("Equalizer")

        if slider_deltas:
            mapped = {key_map.get(k, k): v for k, v in slider_deltas.items()}
            icesun = Sliders({k: v for k, v in mapped.items() if k in icesun}).apply(icesun)
            rite = Sliders({k: v for k, v in mapped.items() if k in rite}).apply(rite)
            applied.append("Sliders")

        return self.engine.run(
            rite_axes=rite,
            icesun_axes=icesun,
            mode=mode,
            signals=signals,
            plugins_applied=applied,
            narrative=narrative,
        )
