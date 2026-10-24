# 4. System architecture

## 4.1 Data path

Video file → frame reader → vehicle detection → tracking → zone assignment and counting → demand estimate per approach → signal recommendation rule with safety bounds → results store and dashboard.

There is deliberately **no arrow to a real signal controller**. In simulation experiments only, the recommendation is fed to the simulator (Section 6.4).

## 4.2 Context

```mermaid
flowchart LR
  video["Recorded test video"] --> sys
  data["Public dataset (UA-DETRAC)"] --> sys
  analyst(["Analyst or researcher"]) <--> sys
  supervisor(["Supervisor or traffic expert"]) --> sys
  sys[["Prototype: counts vehicles by approach, recommends green time"]] --> sumo["SUMO simulator (optional, evaluation)"]
  sys -. "not connected (out of scope)" .- ctrl["Live signal controller"]
```

| External element | Interaction |
|---|---|
| Video file / test footage | Input to the system |
| Analyst (student, researcher, traffic specialist) | Configures zones and parameters, runs analysis, reads results and recommendations |
| Supervisor / expert | Reviews rule parameters and results; validation of any safety-relevant setting |
| SUMO simulator (optional) | Receives recommendations to measure their effect in repeatable scenarios |

The user groups are those named in the requirements report; their needs remain preliminary until validated by interviews.

## 4.3 Use cases

```mermaid
flowchart LR
  analyst(["Analyst"])
  supervisor(["Supervisor"])
  sumo(["SUMO simulator"])
  subgraph proto["Prototype (system boundary)"]
    uc1("Load a video")
    uc2("Define zones and count lines")
    uc3("Run analysis")
    uc4("View overlay and counts")
    uc5("View recommendation and why")
    uc6("Export results")
    uc7("Review parameters and bounds")
    uc8("Inspect logs and decisions")
    uc9("Replay plan in SUMO")
  end
  analyst --- uc1 & uc2 & uc3 & uc4 & uc5 & uc6
  supervisor --- uc7 & uc8
  sumo --- uc9
```

| Actor | Use cases |
|---|---|
| Analyst | Load a video; define approach zones and count lines; run analysis; view overlaid detections; view counts and recommendation; export results; compare runs |
| Supervisor | Review parameters and safety bounds; inspect logs and the decision record |
| Simulation (system role) | Replay a recommendation sequence in SUMO and report traffic measures |

## 4.4 Components

```mermaid
flowchart TD
  vi["Video input (FR-1)"] --> det["Detector (FR-2)"]
  det --> trk["Tracker, e.g. ByteTrack (FR-2)"]
  trk --> zc["Zone and count module (FR-3, FR-4)"]
  zc --> rec["Recommendation module + safety bounds (FR-5, NFR-5)"]
  zc --> store[("Results store: run_config.json, measurements.csv, recommendations.csv, run.log")]
  rec --> store
  store --> dash["Dashboard (FR-4, FR-6, FR-7)"]
  store --> ev["Evaluation scripts"]
  rec -. "evaluation only" .-> sumo["SUMO replay"]
```

| Component | Responsibility | Requirements |
|---|---|---|
| Video input | Open a supported file, read frames with timestamps, reject invalid input | FR-1 |
| Detector | Vehicle detection with confidence and class | FR-2 |
| Tracker | Assign identities, produce trajectories | FR-2, FR-3 |
| Zone and count module | Map tracks to configured approach zones; count arrivals; flag stationary vehicles | FR-3, FR-4 |
| Recommendation module | Compute demand and recommended phase and green time within safety bounds | FR-5, NFR-5 |
| Results store | Write measurements, recommendations, configuration, logs | FR-6, NFR-1, NFR-3 |
| Dashboard | Show video overlay, per-approach metrics, recommendation, exports | FR-4, FR-6, FR-7 |
| Evaluation scripts | Compute detection, tracking and control metrics against ground truth and baseline | Section 6 |

Modules exchange data through the CSV/JSON formats in Section 3.3. This lets the recommendation rule be tested without any video, using synthetic or recorded counts (`src/logic_engine/replay.py`). ```mermaid
sequenceDiagram
  actor A as Analyst
  participant D as Dashboard
  participant C as CV worker
  participant L as Logic engine
  participant S as Store
  A->>D: load video and zones
  D->>C: start analysis
  C->>S: write measurements
  C->>L: counts per approach
  L->>S: write recommendation
  D->>S: read results
  S-->>D: results
  D-->>A: show results
  Note over L,S: no message goes to a signal controller
```

The four diagrams above (context, use case, components, sequence) are also kept as Mermaid source files in `docs/diagrams`, so they can be edited.
