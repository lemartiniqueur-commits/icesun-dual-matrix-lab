#!/usr/bin/env python3
"""CLI — run Dual Matrix on Éminence (or any cases/*.json)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from agents import MarketAgent, NatureCreditsAgent, ResourcesAgent
from dual_matrix import Coordinator


def load_case(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def merge_axes(*axis_blobs: dict) -> tuple[dict, dict]:
    rite: dict[str, float] = {
        "resources": 50,
        "intensity": 50,
        "transformation": 50,
        "efficiency": 50,
    }
    icesun: dict[str, float] = {
        "conversion": 50,
        "ressources": 50,
        "marche": 50,
        "intensite": 50,
        "couts": 50,
        "ba": 50,
        "vitalite": 55,
        "relation": 50,
    }
    for blob in axis_blobs:
        for k, v in blob.get("rite", {}).items():
            rite[k] = v
        for k, v in blob.get("icesun", {}).items():
            # ba can come from market and nature — take max densification
            if k == "ba" and k in icesun:
                icesun[k] = max(icesun[k], v)
            else:
                icesun[k] = v
    return rite, icesun


def run(case_path: Path, mode: str | None = None, ka: float | None = None) -> dict:
    case = load_case(case_path)
    ka = float(ka if ka is not None else case.get("ka_default", 70))
    mode = mode or case.get("matrix_hints", {}).get("preferred_mode", "hybrid")

    res = ResourcesAgent().analyze(case)
    mkt = MarketAgent().analyze(case, energy_value_eur_year=res["energy_value_eur_year"])
    nat = NatureCreditsAgent().analyze(case)

    rite, icesun = merge_axes(res["axes"], mkt["axes"], nat["axes"])
    # vitalité from Ka baseline + autonomy story
    icesun["vitalite"] = min(100.0, 50 + ka * 0.25 + min(res["autonomy_hours_proxy"], 24) * 0.5)

    hints = case.get("matrix_hints", {})
    coord = Coordinator(ka=ka)
    result = coord.run(
        rite_axes=rite,
        icesun_axes=icesun,
        mode=mode,
        gearshift_focus=hints.get("gearshift_focus"),
        equalizer_pairs=hints.get("equalizer_pairs"),
        signals={
            "resources": res,
            "market": mkt,
            "nature_credits": nat,
            "case_id": case["id"],
            "case_name": case["name"],
        },
        narrative=(
            f"{case['name']} @ Ka={ka:.0f} | "
            f"énergie ~{res['energy_value_eur_year']:.0f}€/an | "
            f"retreat brut ~{mkt['gross_revenue_eur_year']:.0f}€/an | "
            f"nature proxy ~{nat['revenue_eur_year_proxy']:.0f}€/an (Qha)"
        ),
    )
    return result.to_dict()


def main() -> None:
    root = Path(__file__).resolve().parent
    case_path = root / "cases" / "eminence_mq.json"
    if len(sys.argv) > 1:
        case_path = Path(sys.argv[1])
    mode = sys.argv[2] if len(sys.argv) > 2 else None
    ka = float(sys.argv[3]) if len(sys.argv) > 3 else None

    out = run(case_path, mode=mode, ka=ka)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
