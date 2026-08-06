"""Nature Credits scout — proxy Verra Nature Framework (qualité × surface)."""
from __future__ import annotations

from typing import Any


class NatureCreditsAgent:
    """
    Proxy pédagogique des Nature Credits (Verra Nature Framework).
    Qha gain ≈ area_ha * max(0, target_quality - baseline_quality)
    Ce n'est PAS une certification — c'est un scout d'opportunité B (Ba) + M.
    """

    name = "nature_credits"

    def analyze(self, case: dict[str, Any]) -> dict[str, Any]:
        n = case.get("nature") or {}
        area = float(n.get("area_ha_proxy", 0))
        base_q = float(n.get("baseline_quality", 0))
        target_q = float(n.get("target_quality", 0))
        price = float(n.get("credit_price_eur_qha_proxy", 20))
        open_fw = bool(n.get("verra_nature_framework", False))

        delta_q = max(0.0, target_q - base_q)
        qha_gain = area * delta_q
        # conservation / additionality haircut proxy
        issuable = qha_gain * 0.6
        revenue_proxy = issuable * price

        # scores
        readiness = 70.0 if open_fw else 35.0
        ecological_lift = min(100.0, delta_q / 0.4 * 100.0)
        scale_score = min(100.0, area / 10.0 * 100.0)
        ba = 0.35 * readiness + 0.4 * ecological_lift + 0.25 * scale_score
        # relation: ancrage territoire / parties prenantes
        relation = min(100.0, 40.0 + (20.0 if open_fw else 0) + ecological_lift * 0.25)
        # costs: plus le projet est early, plus K est "bon" si lean (inverse du friction)
        couts = min(100.0, 45.0 + readiness * 0.25)  # higher = better cost position
        efficiency = min(100.0, 40.0 + (issuable / max(area, 0.01)) * 80.0)

        return {
            "agent": self.name,
            "qha_gain_raw": round(qha_gain, 3),
            "qha_issuable_proxy": round(issuable, 3),
            "revenue_eur_year_proxy": round(revenue_proxy, 0),
            "framework_open": open_fw,
            "habitat": n.get("habitat"),
            "disclaimer": n.get("notes", "Proxy only — not a Verra issuance."),
            "axes": {
                "rite": {"efficiency": round(efficiency, 1)},
                "icesun": {
                    "ba": round(ba, 1),
                    "relation": round(relation, 1),
                    "couts": round(couts, 1),
                },
            },
        }
