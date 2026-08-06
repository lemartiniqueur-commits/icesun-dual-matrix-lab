"""Resources agent — soleil MQ, PV, batterie, fioul évité (signaux déterministes)."""
from __future__ import annotations

from typing import Any


class ResourcesAgent:
    name = "resources"

    def analyze(self, case: dict[str, Any]) -> dict[str, Any]:
        s = case["solar"]
        pv = float(s["pv_kwc"])
        bat = float(s["battery_kwh"])
        yield_y = float(s["specific_yield_kwh_kwc_year"])
        self_c = float(s["self_consumption_rate"])
        price = float(s["sei_kwh_price_eur"])
        diesel = float(s["diesel_backup_eur_kwh"])

        annual_kwh = pv * yield_y
        self_kwh = annual_kwh * self_c
        export_kwh = annual_kwh * (1.0 - self_c)
        # autonomie proxy: batterie couvre ~n heures charge moyenne
        daily_self = self_kwh / 365.0
        autonomy_hours = (bat / max(daily_self / 24.0, 0.01)) if daily_self else 0
        autonomy_hours = min(autonomy_hours, 48.0)

        bill_saved = self_kwh * price
        resilience_value = self_kwh * 0.15 * (diesel - price)  # fraction coupures
        export_value = export_kwh * price * 0.6  # rachat dégradé proxy

        # scores 0-100
        sun_score = min(100.0, (yield_y / 1600.0) * 100.0)
        storage_score = min(100.0, (bat / (pv * 2.5)) * 100.0)  # ~2.5 kWh/kWc idéal île
        autonomy_score = min(100.0, (autonomy_hours / 24.0) * 100.0)

        resources_axis = 0.4 * sun_score + 0.35 * storage_score + 0.25 * autonomy_score
        # IceSun ressources + conversion partial
        conversion = min(100.0, (self_c * 100.0) * 0.7 + storage_score * 0.3)

        return {
            "agent": self.name,
            "annual_kwh": round(annual_kwh, 1),
            "self_kwh": round(self_kwh, 1),
            "export_kwh": round(export_kwh, 1),
            "autonomy_hours_proxy": round(autonomy_hours, 1),
            "bill_saved_eur_year": round(bill_saved, 0),
            "resilience_value_eur_year": round(resilience_value, 0),
            "export_value_eur_year": round(export_value, 0),
            "energy_value_eur_year": round(bill_saved + resilience_value + export_value, 0),
            "axes": {
                "rite": {"resources": round(resources_axis, 1)},
                "icesun": {
                    "ressources": round(resources_axis, 1),
                    "conversion": round(conversion, 1),
                },
            },
        }
