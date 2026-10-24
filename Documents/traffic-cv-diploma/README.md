# Intelligent Traffic Management at Intersections Using Computer Vision

Diploma project, Astana IT University  
Software Engineering, group SE-2419  
**Project section:** Participant 2 — Design and Evaluation  
**Related section:** Problem Analysis and Initial Requirements

## Scope

The project explores a computer-vision prototype for one signalized intersection. It analyses recorded video and recommends traffic-signal phase durations. The prototype does not control a real traffic signal.

## Documentation

- [Purpose and scope](docs/01-purpose-and-scope.md)
- [Computer-vision method selection](docs/02-computer-vision-selection.md)
- [Data handling](docs/03-data-handling.md)
- [System architecture](docs/04-architecture.md)
- [Dashboard prototype](docs/05-dashboard-prototype.md)
- [Recommendation rule and evaluation](docs/06-recommendation-and-evaluation.md)
- [Requirements traceability](docs/07-traceability.md)
- [Work plan, risks, and open decisions](docs/08-plan-and-risks.md)
- [Repository documentation](docs/09-repository-and-documentation.md)
- [References](docs/references.md)

The diagrams are stored as Mermaid files in [`docs/diagrams`](docs/diagrams).

## Quick start

The following commands use Bash:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

pytest -q
streamlit run src/dashboard/app.py
```

The dashboard uses synthetic data when no analysis results are loaded.

To analyse a video, first create `config/zones.json` from `config/zones.example.json` and adjust the zones to match the video:

```bash
cp config/zones.example.json config/zones.json
python src/cv_worker/analyze.py VIDEO.mp4 --zones config/zones.json --out runs/run1
PYTHONPATH=src python -m logic_engine.replay runs/run1/measurements.csv config/phases.example.json
```

Video analysis requires the `ultralytics` package. Detection results should be evaluated on annotated video before drawing conclusions about system performance.

To run the SUMO simulation:

```bash
pip install eclipse-sumo traci
python sim/build_network.py
python sim/run_all.py --seeds 3
```

The phase configuration contains example values. Confirm the crossing width and signal timings for the selected intersection before using them in an evaluation.

## Development workflow

Work on a feature branch, open a merge request, and request a teammate’s review. The CI pipeline runs Ruff and pytest. Do not commit footage containing identifiable people unless its use and sharing are authorized.