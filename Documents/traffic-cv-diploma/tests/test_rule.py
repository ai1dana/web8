import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from logic_engine.rule import Params, Phase, green_for, recommend

NS = Phase("NS", ("north", "south"), g_min=10, g_max=60)
EW = Phase("EW", ("east", "west"), g_min=10, g_max=60)
P = Params(headway_s=2.0, max_wait_s=90.0)


def test_no_demand_gives_minimum_green():
    g, bound = green_for(NS, 0, P)
    assert g == NS.g_min and bound in ("min", "none")


def test_green_never_below_min_or_above_max():
    for d in range(200):
        g, _ = green_for(NS, d, P)
        assert NS.g_min <= g <= NS.g_max


def test_high_demand_is_capped_and_flagged():
    g, bound = green_for(NS, 500, P)
    assert g == NS.g_max and bound == "max"


def test_busy_approach_gets_the_phase():
    rec = recommend([NS, EW], {"north": 12, "east": 1}, {"north": 5, "east": 5}, params=P)
    assert rec.phase == "NS" and 10 <= rec.green_s <= 60


def test_starved_approach_overrides_demand():
    rec = recommend([NS, EW], {"north": 30, "east": 0}, {"north": 5, "east": 120}, params=P)
    assert rec.phase == "EW" and "waiting" in rec.reason


def test_recommendation_is_deterministic():
    args = ([NS, EW], {"north": 4, "east": 4}, {"north": 10, "east": 10})
    assert recommend(*args, params=P) == recommend(*args, params=P)


def test_norm_limits_and_pedestrian_time():
    from logic_engine.norms import check_plan, pedestrian_green

    assert pedestrian_green(5) == 10          # ceil(5/1.2 + 5)
    assert pedestrian_green(1) == 7           # never below the main phase minimum
    ok = check_plan({"NS": 10, "EW": 10}, {"NS": 30, "EW": 30}, 4, 2)
    assert ok.ok, ok.problems
    bad = check_plan({"NS": 5, "EW": 10}, {"NS": 60, "EW": 30}, 6, 12)
    assert not bad.ok and len(bad.problems) >= 4
    too_long = check_plan({"NS": 10, "EW": 10, "X": 10, "Y": 10}, {k: 30 for k in ("NS", "EW", "X", "Y")}, 4, 4)
    assert any("longest cycle" in p for p in too_long.problems)
