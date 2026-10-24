# SUMO setup

The simulation can be run with:

```bash
pip install eclipse-sumo traci
python sim/build_network.py
python sim/run.py medium rule --seed 1
python sim/run_all.py --seeds 3