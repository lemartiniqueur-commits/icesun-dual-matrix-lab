"""Market agent — retreat eco-luxe + green premium + énergie (proxy local)."""
from __future__ import annotations

from typing import Any


class MarketAgent:
    name = "market"

    def analyze(self, case: dict[str, Any], energy_value_eur_year: float = 0.0) -> dict[str, Any]:
        m = case["market"]
        rooms = float(m["rooms"])
        rate = float(m["night_rate_eur"])
        occ = float(m["occupancy_target"])
        premium = float(m["green_premium_pct"])

        nights = rooms * 365.0 * occ
        gross = nights * rate
        green_uplift = gross * premium
        # énergie comme levier marge / story
        energy_story_boost = min(0.08, energy_value_eur_year / max(gross, 1.0))

        # scores
        occupancy_score = occ * 100.0
        rate_score = min(100.0, (rate / 350.0) * 100.0)
        premium_score = min(100.0, premium / 0.20 * 100.0)
        marche = 0.4 * occupancy_score + 0.35 * rate_score + 0.25 * premium_score

        intensity = min(100.0, (nights / (rooms * 365.0)) * 120.0)  # occupancy densifiée
        transformation = min(100.0, 55.0 + premium * 200.0 + energy_story_boost * 100.0)

        return {
            "agent": self.name,
            "gross_revenue_eur_year": round(gross, 0),
            "green_uplift_eur_year": round(green_uplift, 0),
            "nights_year": round(nights, 0),
            "energy_story_boost_pct": round(energy_story_boost * 100, 2),
            "axes": {
                "rite": {
                    "intensity": round(intensity, 1),
                    "transformation": round(transformation, 1),
                },
                "icesun": {
                    "marche": round(marche, 1),
                    "intensite": round(min(100.0, intensity * 0.9), 1),
                    "ba": round(min(100.0, 50 + premium * 150 + energy_story_boost * 80), 1),
                },
            },
        }
