
from __future__ import annotations

import subprocess
from pathlib import Path

OUT = Path(__file__).parent / "net"
LEG = 150  
SPEED = 13.89  
APPROACHES = ["north", "south", "east", "west"]
SHORT = {"north": "n", "south": "s", "east": "e", "west": "w"}
POS = {"n": (0, LEG), "s": (0, -LEG), "e": (LEG, 0), "w": (-LEG, 0)}
STRAIGHT = {"n": "s", "s": "n", "e": "w", "w": "e"}
RIGHT = {"n": "w", "s": "e", "e": "n", "w": "s"}  


SCENARIOS = {
    "low": {"north": 300, "south": 300, "east": 300, "west": 300},
    "medium": {"north": 600, "south": 600, "east": 600, "west": 600},
    "high": {"north": 850, "south": 850, "east": 850, "west": 850},
    "asymmetric": {"north": 900, "south": 700, "east": 200, "west": 150},
}
RIGHT_SHARE = 0.2
HORIZON = 3600


def build_net() -> Path:
    OUT.mkdir(exist_ok=True)
    nodes = ['<nodes>', '  <node id="c" x="0" y="0" type="traffic_light"/>']
    nodes += [f'  <node id="{k}" x="{x}" y="{y}"/>' for k, (x, y) in POS.items()]
    nodes.append("</nodes>")
    edges = ["<edges>"]
    for k in POS:
        edges.append(f'  <edge id="{k}_in" from="{k}" to="c" numLanes="2" speed="{SPEED}"/>')
        edges.append(f'  <edge id="{k}_out" from="c" to="{k}" numLanes="2" speed="{SPEED}"/>')
    edges.append("</edges>")
    (OUT / "nodes.nod.xml").write_text("\n".join(nodes), encoding="utf-8")
    (OUT / "edges.edg.xml").write_text("\n".join(edges), encoding="utf-8")
    net = OUT / "intersection.net.xml"
    subprocess.run(
        ["netconvert", "--node-files", str(OUT / "nodes.nod.xml"), "--edge-files", str(OUT / "edges.edg.xml"),
         "-o", str(net), "--no-warnings"],
        check=True,
    )
    return net


def build_routes() -> None:
    for name, flows in SCENARIOS.items():
        lines = ['<routes>', '  <vType id="car" accel="2.6" decel="4.5" length="4.5" minGap="2.5" maxSpeed="13.89"/>']
        for k in POS:
            lines.append(f'  <route id="{k}_str" edges="{k}_in {STRAIGHT[k]}_out"/>')
            lines.append(f'  <route id="{k}_rt" edges="{k}_in {RIGHT[k]}_out"/>')
        for a in APPROACHES:
            k = SHORT[a]
            rate = flows[a] / 3600
            for kind, share in (("str", 1 - RIGHT_SHARE), ("rt", RIGHT_SHARE)):
                lines.append(
                    f'  <flow id="{k}_{kind}" route="{k}_{kind}" type="car" begin="0" end="{HORIZON}" '
                    f'period="exp({rate * share:.6f})" departLane="best" departSpeed="max"/>'
                )
        lines.append("</routes>")
        (OUT / f"{name}.rou.xml").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    print(build_net())
    build_routes()
    print("scenarios:", ", ".join(SCENARIOS))
