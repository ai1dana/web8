# 6. Signal recommendation rule and evaluation

## 6.1 Measurements used

For each approach *i* and each sampling step (for example every second):

- `N_i`: number of vehicles inside the approach zone that are stationary or slow, used as a queue proxy;
- `F_i`: number of vehicles that arrived in the zone during a recent window, used as a flow measure;
- `W_i`: time since approach *i* last had green, used as a fairness guard.

The requirements report notes that a vehicle count alone may not represent queue length or waiting time. For that reason the prototype uses counts of **stationary vehicles in a zone** as a proxy, reports it as a proxy, and measures real waiting time only in simulation.

## 6.2 Rule

The rule is documented and deterministic so that FR-5 can be verified (`src/logic_engine/rule.py`, tests in `tests/test_rule.py`).

1. Define phases, each serving a set of approaches. For a phase *p*, the demand is `D_p = max over its approaches of N_i`, optionally with a flow term `F_i` weighted by a parameter.
2. Recommended green duration: `g_p = clamp( g_min_p + h * D_p , g_min_p , g_max_p )`, where `h` is the average headway of vehicles discharging from a queue (starting value to be calibrated from the footage and checked against sources) and `clamp` keeps the value within the limits.
3. While a phase is green, extend it only if demand remains, the extension stays below `g_max_p`, and no other phase has `W_i` above a configured limit.
4. Select the next phase as the one with highest demand, unless a waiting-time limit forces another phase (prevents starvation).
5. Phase changes always include the yellow and all-red intervals; the rule never shortens them.

A classical fixed-time plan, optionally computed with Webster's method (Webster, 1958), serves as the baseline.

## 6.3 Safety bounds

| Bound | Purpose | Source of the value |
|---|---|---|
| Minimum green `g_min` | Vehicles and pedestrians can complete movement; no flickering phases | Crossing distance and walking speed for the pedestrian phase; checked against applicable traffic standards |
| Maximum green `g_max` | Prevents unbounded waiting on other approaches | Standards and simulation tuning |
| Yellow and all-red | Safe clearance of the intersection | Approach speed and intersection geometry |
| No conflicting greens | Excludes unsafe phase combinations | Phase table fixed in configuration |
| Pedestrian time independent of vehicle demand | Interview R2 reported that pedestrian green may be too short for older people and strollers | Computed from crossing distance, not from vehicle counts |

The interview statement about 15–20 seconds is an account, not a measurement, and is used only to justify testing a pedestrian-safe minimum. The values used in this project are listed below: those from the Kazakhstan standard are cited, the rest are labelled as assumptions.

**Values used in this project.** Source: СТ РК 1412-2017 "Technical means of traffic regulation. Rules of application", edition with amendments 1–3 (in force from 24 November 2023), clauses 7.15, 7.27, 7.28, 7.31.

| Parameter | Value | Basis |
|---|---|---|
| Cycle length | 25–120 s | СТ РК 1412-2017, 7.31 (recommended) |
| Main phase (основной такт) | 7–30 s, so `g_min` ≥ 7 s and `g_max` ≤ 30 s | 7.31 |
| Intermediate phase (промежуточный такт) | 3–4 s, used as the yellow signal | 7.31, as amended |
| Transitional interval (переходный интервал) | 5–8 s, used as yellow + all-red | 7.31, as amended; reading to be confirmed |
| Flashing green before the end of green | at least 3 s | 7.28 |
| Signal order | red → red+yellow → green → yellow → red | 7.27 |
| Pedestrian signals | required on every crossing of a signalized intersection | 7.15 |
| Countdown display | where the operating mode allows | 7.32 |
| Minimum green for pedestrians | `width / v + reserve`, with v = 1.2 m/s and reserve = 5 s | **Assumption**, not in the standard; v and reserve to be confirmed |
| Starvation limit `max_wait` | 60 s | Project parameter, tuned in simulation |

Three points need care. First, the original 2017 text of clause 7.31 gave 2–8 s for the intermediate phase; the amended text splits it into 3–4 s and 5–8 s, and the current edition must be checked before the report is submitted. Second, the standard does not define how the intermediate phase and the transitional interval combine; this plan reads the first as the yellow signal and the second as the whole phase change, and the supervisor should confirm that reading. Third, the standard gives no pedestrian walking speed; 1.2 m/s is chosen on the cautious side because the interviews pointed to older people and strollers, and a 14 m crossing then needs 17 s of green. With a 30 s limit, a crossing wider than about 30 m cannot be served by one phase and would need a refuge island or another phase scheme. The code checks these limits when the configuration is loaded (`src/logic_engine/norms.py`). In this prototype the bounds are applied in software for analysis; a real deployment would need them enforced in the controller hardware, which is outside the scope.

## 6.4 Evaluation levels

**Level 1: perception.** Detection and tracking quality on annotated video.

| Metric | Meaning |
|---|---|
| Precision, recall, mAP@0.5, mAP@0.5:0.95 | Detection quality, overall and by class |
| MOTA, IDF1, identity switches | Tracking quality |
| Zone-count error (MAE and relative error) against manual counts at sampled frames | Accuracy of the quantity that drives the rule |
| Arrival-count error against manual counts | Accuracy of the flow measure |
| FPS and processing time | NFR-2 |

Data: a public set such as UA-DETRAC for training and comparison, plus **our own annotated clips** from the target intersection, divided so that test frames never appear in training. Clips cover day, evening, and where available night, rain or glare, because the literature identifies shadows, low light, weather and occlusion as the main failure sources (Arif et al., 2022; Premaratne et al., 2023). Results are reported per condition, not only as one average.

**Level 2: control recommendations.** Effect of the rule on traffic, measured in the SUMO simulator (Lopez et al., 2018), in the manner of Shirazi et al. (2023), who combine video-derived turning counts with SUMO.

1. Build a SUMO model of the studied intersection (geometry, phases, detectors).
2. Generate demand from counts measured in the video, and add scaled low, medium and high demand and an asymmetric case (one busy and one quiet approach, as described by R1).
3. Run three controllers: fixed-time baseline; the proposed rule using ground-truth counts; the proposed rule using counts perturbed by the error measured in Level 1. The last run shows how perception errors affect traffic performance.
4. Optionally add a simple actuated controller as a second baseline.
5. Repeat each scenario with several random seeds and report mean and standard deviation.

| Control metric | Definition |
|---|---|
| Mean waiting time | Average time vehicles spend stopped or slow, per vehicle |
| Mean and maximum queue length | In vehicles, per approach |
| Throughput | Vehicles passing through the intersection per hour |
| Number of stops | Per vehicle |
| Maximum waiting time of any approach | Fairness / starvation check |
| Safety-bound violations | Must be zero (NFR-5) |

## 6.5 Acceptance criteria and reporting

Thresholds are agreed with the supervisor before the final runs and recorded in the repository. Proposed starting points for discussion: reproducible counts across repeated runs within a stated tolerance (NFR-1); zone-count relative error at an agreed level; zero safety-bound violations; and a non-negative result against the baseline for every scenario, with any scenario where the proposal is worse reported openly.

## 6.6 Threats to validity

- One intersection and a small number of clips cannot support a general claim.
- Simulated traffic differs from real behaviour; results are simulation results.
- Detector performance on public data may differ from performance on local footage.
- Parameters tuned on a scenario may overfit it; tuning and final testing use different scenarios.
- Different studies use different data and settings, so their numbers are not compared with ours directly (Gorodokin et al., 2021; Segura Altamirano et al., 2023; Mathiane et al., 2023).

## 6.7 Demonstration run in SUMO

The repository contains a working SUMO set-up (`sim/`): a four-leg intersection with two lanes per approach, straight and right-turn demand only, one hour of Poisson traffic, and four scenarios (low, medium, high, asymmetric). Three controllers were run with three random seeds each: fixed-time (20 s per phase), the recommendation rule on the true queue, and the rule on a queue perturbed by 30 % noise. The phase limits come from the table in Section 6.3 (`g_min` = 17 s for a 14 m crossing, `g_max` = 30 s, yellow 4 s, all-red 2 s).

| Scenario | Mean wait, fixed → rule (s) | Max wait, fixed → rule (s) | Max queue, fixed → rule (veh) | Vehicles served, fixed → rule |
|---|---|---|---|---|
| Low | 8.31 → 7.66 | 29.7 → 27.0 | 7.3 → 7.3 | 1164 → 1164 |
| Medium | 9.07 → 7.99 | 30.7 → 29.7 | 13.7 → 13.0 | 2370 → 2372 |
| High | 9.76 → 8.96 | 41.7 → 36.3 | 18.7 → 16.3 | 3359 → 3359 |
| Asymmetric | 9.36 → 8.70 | 31.7 → 35.0 | 15.0 → 15.0 | 1903 → 1906 |

**How to read this.** These numbers show that the toolchain works; they are **not results for a real intersection**, because the geometry and demand are synthetic. Within this set-up the rule lowers mean waiting time by about 7–12 % against the fixed plan, with a spread between seeds of 0.1–0.4 s, but in the asymmetric scenario the longest single wait gets worse. The run with 30 % noise gave exactly the same result as the run with the true queue. The reason is that with `g_min` = 17 s and `g_max` = 30 s the recommended green reaches the upper limit as soon as seven or more vehicles are queued, so the rule mainly chooses which phase to serve, not how long. The narrow 7–30 s range allowed by the standard therefore limits how much the rule can adapt, and the measured effect of detection errors must be re-checked on a real intersection with its own geometry. Webster and actuated baselines are still to be added. To repeat: `python sim/build_network.py` then `python sim/run_all.py`. Raw results: `experiments/control/`.
