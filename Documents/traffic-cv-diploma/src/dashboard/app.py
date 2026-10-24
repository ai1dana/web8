"""Analyst dashboard prototype (Streamlit). Shows counts, recommendation and its reason.

run:  streamlit run src/dashboard/app.py
Without a run folder it shows SYNTHETIC demo data so the layout can be reviewed.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from logic_engine.replay import load_config  # noqa: E402
from logic_engine.rule import recommend  # noqa: E402

st.set_page_config(page_title="Traffic CV prototype", layout="wide")
st.title("Intersection analysis (recommendation only, no signal control)")

run_dir = st.sidebar.text_input("Run folder (measurements.csv)", "")
cfg_path = st.sidebar.text_input("Phase config", "config/phases.example.json")
phases, params = load_config(cfg_path)

if run_dir and (Path(run_dir) / "measurements.csv").exists():
    df = pd.read_csv(Path(run_dir) / "measurements.csv")
    st.sidebar.success("Loaded measurements.csv")
else:
    rng = np.random.default_rng(0)
    rows = []
    for t in range(0, 300, 5):
        for a, base in {"north": 8, "south": 7, "east": 3, "west": 2}.items():
            rows.append((t, a, base + rng.integers(0, 4), max(0, base + rng.integers(-2, 3)), rng.integers(5, 20)))
    df = pd.DataFrame(rows, columns=["t_s", "approach", "zone_count", "stationary_in_zone", "arrivals_last_60s"])
    st.sidebar.warning("Synthetic demo data")

t_max = float(df["t_s"].max())
t_now = st.slider("Time in video (s)", 0.0, t_max, t_max / 2, step=float(df["t_s"].diff().dropna().min() or 1))
now = df[df["t_s"] == df["t_s"].iloc[(df["t_s"] - t_now).abs().argsort().iloc[0]]]

left, right = st.columns([3, 2])
with left:
    st.subheader("Approaches")
    cols = st.columns(len(now))
    for c, (_, r) in zip(cols, now.iterrows(), strict=False):
        c.metric(r["approach"].capitalize(), f"{int(r['stationary_in_zone'])} stationary",
                 f"{int(r['zone_count'])} in zone, {int(r['arrivals_last_60s'])}/min arrivals", delta_color="off")
    st.line_chart(df.pivot(index="t_s", columns="approach", values="stationary_in_zone"))
with right:
    st.subheader("Recommendation")
    queue = dict(zip(now["approach"], now["stationary_in_zone"].astype(float), strict=False))
    flow = dict(zip(now["approach"], now["arrivals_last_60s"].astype(float), strict=False))
    waiting = {a: 30.0 for a in queue}  # demo value; replay.py computes real waiting times
    rec = recommend(phases, queue, waiting, flow, params)
    st.metric("Suggested next phase", rec.phase, f"{rec.green_s:.0f} s green")
    st.write(f"Reason: {rec.reason}. Bound applied: {rec.bounded}.")
    st.caption("A recommendation for analysis. Yellow and all-red intervals are fixed and never shortened.")
    st.download_button("Export measurements (CSV)", df.to_csv(index=False), "measurements.csv")
