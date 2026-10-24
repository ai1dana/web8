"""Run one SUMO scenario with a fixed-time or a recommendation-based controller (simulation only).

usage: python sim/run.py SCENARIO MODE [--seed 1] [--noise 0.3]
MODE: fixed | rule   (rule = logic_engine.rule.recommend applied to the simulated queue)
The controller only drives the simulated signal; nothing here talks to a real controller.
"""
from __future__ import annotations

import argparse
import random
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import traci

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from logic_engine.replay import load_config  # noqa: E402
from logic_engine.rule import recommend  # noqa: E402

NET = Path(__file__).parent / "net"
HORIZON = 3600
HARD_END = 4500
CONFIG = ROOT / "config" / "phases.example.json"
FIXED_GREEN = 20  # s per phase in the fixed-time baseline


def _approach_of(link_group) -> str | None:
    if not link_group:
        return None
    return link_group[0][0].split("_")[0]  # lane id "n_in_0" -> "n"


def run_one(scenario: str, mode: str, seed: int = 1, noise: float = 0.0, config: Path = CONFIG) -> dict:
    phases, params = load_config(str(config))
    import json

    timing = json.loads(Path(config).read_text(encoding="utf-8")).get("timing", {})
    yellow, all_red = timing.get("yellow_s", 4), timing.get("all_red_s", 2)
    short = {"north": "n", "south": "s", "east": "e", "west": "w"}
    rng = random.Random(seed)

    tmp = Path(tempfile.mkdtemp())
    tripinfo = tmp / "tripinfo.xml"
    traci.start(
        ["sumo", "--net-file", str(NET / "intersection.net.xml"), "--route-files", str(NET / f"{scenario}.rou.xml"),
         "--seed", str(seed), "--no-step-log", "true", "--no-warnings", "true", "--tripinfo-output", str(tripinfo),
         "--end", str(HARD_END), "--time-to-teleport", "600"],
        label=f"{scenario}-{mode}-{seed}-{id(tmp)}",
    )
    tls = "c"
    groups = traci.trafficlight.getControlledLinks(tls)
    by_signal = [_approach_of(g) for g in groups]

    def state(green: set[str] | None, colour: str) -> str:
        return "".join((colour if a in (green or set()) else "r") for a in by_signal)

    approach_sets = [{short[a] for a in ph.approaches} for ph in phases]
    cur, t = 0, 0
    stage = "green"  # green -> yellow -> allred -> green
    stage_start = 0
    last_green_end = {a: 0 for a in short.values()}
    traci.trafficlight.setRedYellowGreenState(tls, state(approach_sets[cur], "G"))
    arrived = 0
    q_sum = q_n = q_max = 0
    nxt = cur

    def queue(a: str) -> float:
        q = traci.edge.getLastStepHaltingNumber(f"{a}_in")
        if noise > 0:
            q = max(0, round(q * (1 + rng.gauss(0, noise))))
        return float(q)

    while t < HORIZON or (traci.simulation.getMinExpectedNumber() > 0 and t < HARD_END):
        traci.simulationStep()
        t += 1
        if t <= HORIZON:
            arrived += traci.simulation.getArrivedNumber()
            for a in short.values():
                halt = traci.edge.getLastStepHaltingNumber(f"{a}_in")
                q_sum, q_n, q_max = q_sum + halt, q_n + 1, max(q_max, halt)
        elapsed = t - stage_start
        if stage == "green":
            switch = False
            if mode == "fixed":
                switch = elapsed >= FIXED_GREEN
                nxt = (cur + 1) % len(phases)
            else:
                ph = phases[cur]
                if elapsed >= ph.g_min:
                    q = {full: queue(short[full]) for full in short}
                    w = {full: (0 if short[full] in approach_sets[cur] else t - last_green_end[short[full]])
                         for full in short}
                    rec = recommend(phases, q, w, None, params)
                    if rec.phase != ph.name:
                        switch, nxt = True, [p.name for p in phases].index(rec.phase)
                    elif elapsed >= min(rec.green_s, ph.g_max) or elapsed >= ph.g_max:
                        switch, nxt = True, (cur + 1) % len(phases)
            if switch:
                for a in approach_sets[cur]:
                    last_green_end[a] = t
                traci.trafficlight.setRedYellowGreenState(tls, state(approach_sets[cur], "y"))
                stage, stage_start = "yellow", t
        elif stage == "yellow" and elapsed >= yellow:
            traci.trafficlight.setRedYellowGreenState(tls, state(None, "r"))
            stage, stage_start = "allred", t
        elif stage == "allred" and elapsed >= all_red:
            cur = nxt
            traci.trafficlight.setRedYellowGreenState(tls, state(approach_sets[cur], "G"))
            stage, stage_start = "green", t
    traci.close()

    trips = list(ET.parse(tripinfo).getroot().iter("tripinfo"))
    waits = [float(x.get("waitingTime")) for x in trips]
    losses = [float(x.get("timeLoss")) for x in trips]
    stops = [float(x.get("waitingCount", 0)) for x in trips]
    return {
        "scenario": scenario, "mode": mode, "noise": noise, "seed": seed, "vehicles": len(trips),
        "mean_wait_s": sum(waits) / len(waits), "max_wait_s": max(waits),
        "mean_time_loss_s": sum(losses) / len(losses), "stops_per_veh": sum(stops) / len(stops),
        "mean_queue_veh": q_sum / max(q_n, 1), "max_queue_veh": q_max, "throughput_veh_h": arrived,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario")
    ap.add_argument("mode", choices=["fixed", "rule"])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--noise", type=float, default=0.0)
    a = ap.parse_args()
    print(run_one(a.scenario, a.mode, a.seed, a.noise))
