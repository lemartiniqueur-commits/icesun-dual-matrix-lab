"""Streamlit dashboard — Dual Matrix lab."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from run_case import run

ROOT = Path(__file__).resolve().parent
CASE = ROOT / "cases" / "eminence_mq.json"

st.set_page_config(page_title="IceSun Dual Matrix Lab", page_icon="🚀", layout="wide")
st.title("IceSun Dual Matrix Lab")
st.caption("IceSun Rocket × RITE — cas Éminence Solaire × Nature Credits (Martinique)")

with CASE.open(encoding="utf-8") as f:
    case = json.load(f)

col_a, col_b, col_c = st.columns(3)
with col_a:
    ka = st.slider("Ka", 1, 100, int(case.get("ka_default", 75)))
with col_b:
    mode = st.selectbox("Mode", ["hybrid", "rite", "icesun", "auto"], index=0)
with col_c:
    st.metric("Site", case["location"])
    st.metric("PV / Batterie", f"{case['solar']['pv_kwc']} kWc · {case['solar']['battery_kwh']} kWh")

result = run(CASE, mode=mode, ka=ka)
sig = result["signals"]

m1, m2, m3, m4 = st.columns(4)
m1.metric("Score choisi", result["chosen_score"], result["mode"])
m2.metric("RITE", result["rite_score"])
m3.metric("IceSun", result["icesun_score"])
m4.metric("Hybrid", result["hybrid_score"])

st.info(result["narrative"])
st.write("**Plugins**", ", ".join(result["plugins_applied"]))

c1, c2 = st.columns(2)
with c1:
    st.subheader("RITE")
    st.bar_chart(pd.Series(result["rite"]))
with c2:
    st.subheader("IceSun")
    st.bar_chart(pd.Series(result["icesun"]))

st.subheader("Signaux agents")
a1, a2, a3 = st.columns(3)
with a1:
    st.markdown("#### Resources")
    st.json({k: v for k, v in sig["resources"].items() if k != "axes"})
with a2:
    st.markdown("#### Market")
    st.json({k: v for k, v in sig["market"].items() if k != "axes"})
with a3:
    st.markdown("#### Nature Credits")
    st.json({k: v for k, v in sig["nature_credits"].items() if k != "axes"})

st.subheader("Raw result")
st.json(result)
