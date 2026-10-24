"""Replay measurements.csv through the rule and write recommendations.csv.

usage: python -m logic_engine.replay runs/run1/measurements.csv config/phases.example.json
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

from .norms import MAIN_PHASE_S, check_plan, pedestrian_green
from .rule import Params, Phase, recommend


def load_config(path: str) -> tuple[list[Phase], Params]:
    """Read phases and timing, derive g_min from the crossing width, and warn if the plan breaks the norms."""
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    phases = []
    for p in cfg["phases"]:
        g_min = p.get("g_min")
        if g_min is None:
            g_min = pedestrian_green(p["crossing_width_m"]) if "crossing_width_m" in p else MAIN_PHASE_S[0]
        phases.append(Phase(p["name"], tuple(p["approaches"]), float(g_min), float(p["g_max"])))
    timing = cfg.get("timing", {})
    check = check_plan(
        {ph.name: ph.g_min for ph in phases},
        {ph.name: ph.g_max for ph in phases},
        timing.get("yellow_s", 4),
        timing.get("all_red_s", 2),
    )
    for problem in check.problems:
        print(f"WARNING: {problem}", file=sys.stderr)
    return phases, Params(**cfg.get("params", {}))


def main(meas_path: str, cfg_path: str) -> None:
    phases, params = load_config(cfg_path)
    by_time: dict[float, dict[str, dict]] = defaultdict(dict)
    with open(meas_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            by_time[float(row["t_s"])][row["approach"]] = row
    last_green = {a: 0.0 for ph in phases for a in ph.approaches}
    out = Path(meas_path).with_name("recommendations.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "phase", "green_s", "bounded", "reason"])
        for t in sorted(by_time):
            rows = by_time[t]
            queue = {a: float(r["stationary_in_zone"]) for a, r in rows.items()}
            flow = {a: float(r["arrivals_last_60s"]) for a, r in rows.items()}
            waiting = {a: t - last_green.get(a, 0.0) for a in queue}
            rec = recommend(phases, queue, waiting, flow, params)
            for a in next(ph for ph in phases if ph.name == rec.phase).approaches:
                last_green[a] = t
            w.writerow([t, rec.phase, rec.green_s, rec.bounded, rec.reason])
    print(f"wrote {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
