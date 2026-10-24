"""Signal timing limits taken from СТ РК 1412-2017 and helpers to check a phase plan.

Source of the numbers (СТ РК 1412-2017, edition with amendments 1-3, in force 24.11.2023):
  7.31  recommended cycle 25-120 s; main phase (основной такт) 7-30 s;
        intermediate phase (промежуточный такт) 3-4 s; transitional interval (переходный интервал) 5-8 s
  7.28  green flashing for at least 3 s before the green is switched off
  7.27  signal order: red - red+yellow - green - yellow - red
  7.15  every crossing of a signalized intersection has pedestrian signals
The original 2017 text gave 2-8 s for the intermediate phase; verify against the current edition.

INTERPRETATION (to be confirmed with the supervisor): the standard lists the intermediate phase (3-4 s) and the
transitional interval (5-8 s) without defining how they combine. Here the intermediate phase is the yellow signal
and the transitional interval is the whole phase change, yellow + all-red, so all_red = transitional - yellow.

NOT from the standard (engineering assumptions, to be confirmed with the supervisor):
  pedestrian walking speed and reserve time, see pedestrian_green().
"""
from __future__ import annotations

import math
from dataclasses import dataclass

CYCLE_S = (25.0, 120.0)
MAIN_PHASE_S = (7.0, 30.0)
INTERMEDIATE_S = (3.0, 4.0)
TRANSITIONAL_S = (5.0, 8.0)
GREEN_FLASH_MIN_S = 3.0

PED_SPEED_M_S = 1.2   # assumption: slow walkers, strollers (R2 in the interviews)
PED_RESERVE_S = 5.0   # assumption: upper end of the 3-5 s reserve used in some city guidelines


def pedestrian_green(width_m: float, speed: float = PED_SPEED_M_S, reserve: float = PED_RESERVE_S) -> float:
    """Minimum green so that pedestrians can cross: width / speed + reserve (rounded up, not below the norm)."""
    return max(MAIN_PHASE_S[0], math.ceil(width_m / speed + reserve))


@dataclass(frozen=True)
class PlanCheck:
    ok: bool
    problems: list[str]


def check_plan(
    g_min: dict[str, float],
    g_max: dict[str, float],
    yellow_s: float,
    all_red_s: float,
) -> PlanCheck:
    """Check phase bounds and the resulting cycle range against the recommended limits."""
    problems: list[str] = []
    for name in g_min:
        lo, hi = g_min[name], g_max[name]
        if lo > hi:
            problems.append(f"{name}: g_min {lo} s is above g_max {hi} s")
        if lo < MAIN_PHASE_S[0]:
            problems.append(f"{name}: g_min {lo} s is below the main phase minimum {MAIN_PHASE_S[0]:.0f} s")
        if hi > MAIN_PHASE_S[1]:
            problems.append(
                f"{name}: g_max {hi} s is above the main phase maximum {MAIN_PHASE_S[1]:.0f} s "
                "(a wide crossing may need a refuge island or a different phase scheme)"
            )
    if not INTERMEDIATE_S[0] <= yellow_s <= INTERMEDIATE_S[1]:
        problems.append(f"yellow (intermediate phase) {yellow_s} s is outside {INTERMEDIATE_S}")
    change = yellow_s + all_red_s
    if not TRANSITIONAL_S[0] <= change <= TRANSITIONAL_S[1]:
        problems.append(f"phase change (yellow + all-red) {change} s is outside {TRANSITIONAL_S}")
    shortest = sum(g_min.values()) + change * len(g_min)
    longest = sum(g_max.values()) + change * len(g_max)
    if shortest < CYCLE_S[0]:
        problems.append(f"shortest cycle {shortest:.0f} s is below {CYCLE_S[0]:.0f} s")
    if longest > CYCLE_S[1]:
        problems.append(f"longest cycle {longest:.0f} s is above {CYCLE_S[1]:.0f} s")
    return PlanCheck(not problems, problems)
