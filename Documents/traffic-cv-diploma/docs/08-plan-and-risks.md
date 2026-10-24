# 8. Work plan, risks and open decisions

## 8.1 Work packages and stages

| Work package | Output |
|---|---|
| Compare detectors and trackers | Comparison table on own test clips |
| Design architecture | Context, use case, component and sequence diagrams |
| Build dashboard prototype | Streamlit app or Figma mockup |
| Specify the recommendation rule | Documented rule, parameter table, safety bounds |
| Plan and run evaluation | SUMO scenarios, metric scripts, results tables |
| Documentation | Markdown files in the repository, merge requests, diagrams |

**Development stages.**

1. Requirements and data: confirm scope, choose the intersection, collect and annotate clips.
2. Perception: compare detectors and trackers, fine-tune the chosen model.
3. Counting and rule: zone configuration, counts, recommendation rule with safety bounds, unit tests.
4. Integration: dashboard, result files, SUMO model and replay.
5. Evaluation: Level 1 and Level 2 experiments, results tables.
6. Documentation and defence: report, repository, diagrams, presentation.

## 8.2 Risks (linked to the requirements report)

| Risk | Effect | Response |
|---|---|---|
| Poor light, rain, glare | Lower detection quality | Test by condition; fine-tune on local night and weather frames; report limits |
| Occlusion by large vehicles | Under-counted queues | Use ByteTrack; choose camera view; compare zone counts to manual counts |
| Camera angle unsuitable for lane assignment | Wrong approach counts | Verify zones on sample frames before analysis |
| Public-data model fails on local video | Inflated expectations | Evaluate on local annotated clips |
| Count is not queue or waiting time | Misleading demand | Use stationary-vehicle proxy; measure waiting time in simulation |
| Safety misuse | Unsafe use of recommendations | Bounds, explicit no-control statement, no live connection |
| Privacy | Identifiable footage shared | Follow NFR-4; share annotations and metrics, not raw footage |
| Gap between simulation and reality | Overstated expectations | State clearly that results are from simulation |

**Processing delay.** If analysis runs slower than the video, a recommendation describes traffic that has already changed. The prototype records frames per second and per-frame latency (NFR-2) and reports the delay between a measured state and its recommendation. A slower model or larger input size is accepted only if this delay stays within a margin agreed with the supervisor.

## 8.3 Open decisions for the team and supervisor

1. Which intersection and how many annotated clips are available.
2. Whether SUMO evaluation is feasible within the schedule or whether recorded-video evaluation alone is reported.
3. Final acceptance thresholds and the signal phase structure used for the baseline.
4. Pedestrian walking speed and reserve time (not given in СТ РК 1412-2017), the measured crossing width, and how the standard's transitional interval combines with the yellow signal.
