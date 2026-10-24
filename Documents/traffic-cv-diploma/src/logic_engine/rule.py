"""Signal recommendation rule (analysis only; nothing here controls a real signal).

Inputs per approach: N_i (stationary vehicles in zone) and W_i (seconds since green).
Output: next phase and a green duration clamped to configured safety bounds.
Parameter values in config/phases.example.json are PLACEHOLDERS and must be set
from the applicable standards and the studied intersection before any result is reported.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Phase:
    name: str
    approaches: tuple[str, ...]
    g_min: float  # s, includes pedestrian crossing time when the phase serves a crossing
    g_max: float  # s


@dataclass(frozen=True)
class Params:
    headway_s: float = 2.0      # average discharge headway h, calibrate from footage
    max_wait_s: float = 90.0    # starvation guard
    flow_weight: float = 0.0    # optional weight of the arrival-flow term


@dataclass
class Recommendation:
    phase: str
    green_s: float
    reason: str
    bounded: str = "none"       # "min", "max" or "none"
    demand: dict[str, float] = field(default_factory=dict)


def demand(phase: Phase, queue: dict[str, float], flow: dict[str, float], p: Params) -> float:
    return max(queue.get(a, 0.0) + p.flow_weight * flow.get(a, 0.0) for a in phase.approaches)


def green_for(phase: Phase, d: float, p: Params) -> tuple[float, str]:
    raw = phase.g_min + p.headway_s * d
    if raw < phase.g_min:
        return phase.g_min, "min"
    if raw > phase.g_max:
        return phase.g_max, "max"
    return raw, "none"


def recommend(
    phases: list[Phase],
    queue: dict[str, float],
    waiting: dict[str, float],
    flow: dict[str, float] | None = None,
    params: Params | None = None,
) -> Recommendation:
    """Pick the next phase and its green time. Yellow and all-red are never shortened here."""
    flow = flow or {}
    params = params or Params()
    demands = {ph.name: demand(ph, queue, flow, params) for ph in phases}
    starved = [
        ph for ph in phases
        if max(waiting.get(a, 0.0) for a in ph.approaches) > params.max_wait_s
    ]
    if starved:
        chosen = max(starved, key=lambda ph: max(waiting.get(a, 0.0) for a in ph.approaches))
        reason = f"waiting time above {params.max_wait_s:.0f} s"
    else:
        chosen = max(phases, key=lambda ph: demands[ph.name])
        reason = f"highest demand ({demands[chosen.name]:.0f} vehicles)"
    green, bound = green_for(chosen, demands[chosen.name], params)
    return Recommendation(chosen.name, round(green, 1), reason, bound, demands)
