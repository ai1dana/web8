"""Run all scenarios x controllers x seeds and write experiments/control/sumo_demo_results.csv + summary.

usage: python sim/run_all.py [--seeds 3]
Controllers: fixed (20 s per phase), rule (ground-truth queue), rule_noise (queue perturbed by 30 % noise,
a stand-in for detection error until Level 1 errors are measured).
"""
from __future__ import annotations

import argparse
import csv
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_network import SCENARIOS  # noqa: E402
from run import run_one  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "experiments" / "control"
METRICS = ["mean_wait_s", "max_wait_s", "mean_time_loss_s", "stops_per_veh", "mean_queue_veh", "max_queue_veh",
           "throughput_veh_h"]
CONTROLLERS = {"fixed": ("fixed", 0.0), "rule": ("rule", 0.0), "rule_noise30": ("rule", 0.3)}


def main(seeds: int) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for scenario in SCENARIOS:
        for label, (mode, noise) in CONTROLLERS.items():
            for seed in range(1, seeds + 1):
                r = run_one(scenario, mode, seed, noise)
                r["controller"] = label
                rows.append(r)
                print(scenario, label, seed, round(r["mean_wait_s"], 2), flush=True)
    keys = ["scenario", "controller", "seed", "vehicles", *METRICS]
    with open(OUT / "sumo_demo_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "sumo_demo_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "controller", "n_seeds", *[f"{m}_mean" for m in METRICS], "mean_wait_s_sd"])
        for scenario in SCENARIOS:
            for label in CONTROLLERS:
                sel = [r for r in rows if r["scenario"] == scenario and r["controller"] == label]
                w.writerow([scenario, label, len(sel), *[round(st.mean(r[m] for r in sel), 2) for m in METRICS],
                            round(st.pstdev(r["mean_wait_s"] for r in sel), 2)])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=3)
    main(ap.parse_args().seeds)
