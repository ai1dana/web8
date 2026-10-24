# 5. Dashboard prototype

A Streamlit application (`src/dashboard/app.py`) is the prototype, with a Figma mockup drawn first if the team wants early feedback. It is an analyst tool, not an operator console for a live signal. Without a run folder it shows synthetic demo data so the layout can be reviewed.

| Area | Content | Requirement |
|---|---|---|
| Video panel | Frames with boxes, track IDs, zone polygons and counting lines | FR-7 |
| Approach panel | For each approach: vehicles in zone, stationary vehicles, arrivals per minute | FR-3, FR-4 |
| Recommendation panel | Recommended phase and green duration, the inputs behind it, and whether a minimum or maximum bound was applied | FR-5 |
| History | Charts of counts and recommendations over the video timeline | FR-4 |
| Run settings | Model, tracker, thresholds, zone file, rule parameters | NFR-3 |
| Export | Download measurements and recommendations as CSV | FR-6 |

**Prototype scenario.** The analyst loads a clip, draws or loads the zones, runs the analysis, watches the overlay and the demand per approach, and checks why a given green duration was recommended. The explanation shown next to each recommendation addresses the need for automated decisions to be understandable. The dashboard states clearly that it gives recommendations only and is not used for enforcement; this answers the driver's concern about fines (R1).
