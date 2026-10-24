from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
from collections import defaultdict, deque
from pathlib import Path

import cv2
import numpy as np

VEHICLE_CLASSES = {2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}  # COCO class ids


def load_zones(path: str) -> dict[str, np.ndarray]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {z["approach"]: np.array(z["polygon"], dtype=np.int32) for z in data["zones"]}


def zone_of(point: tuple[float, float], zones: dict[str, np.ndarray]) -> str | None:
    for name, poly in zones.items():
        if cv2.pointPolygonTest(poly, point, False) >= 0:
            return name
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--zones", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--weights", default="yolov8s.pt")
    ap.add_argument("--tracker", default="bytetrack.yaml")
    ap.add_argument("--conf", type=float, default=0.3)
    ap.add_argument("--sample-s", type=float, default=1.0, help="measurement interval, seconds")
    ap.add_argument("--still-px-s", type=float, default=15.0, help="below this speed a vehicle is stationary")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=out / "run.log", level=logging.INFO, format="%(asctime)s %(message)s")

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        msg = f"cannot open video: {args.video} (unsupported or missing file)"
        logging.error(msg)
        print(msg, file=sys.stderr)
        return 2
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    cap.release()

    from ultralytics import YOLO  # imported late so the error message above works without it

    zones = load_zones(args.zones)
    (out / "run_config.json").write_text(json.dumps({
        "video": args.video, "weights": args.weights, "tracker": args.tracker, "conf": args.conf,
        "sample_s": args.sample_s, "still_px_s": args.still_px_s, "seed": args.seed,
        "zones": {k: v.tolist() for k, v in zones.items()}, "fps_source": fps,
    }, indent=2), encoding="utf-8")

    history: dict[int, deque] = defaultdict(lambda: deque(maxlen=max(2, int(fps))))
    arrivals: dict[str, deque] = {a: deque() for a in zones}
    seen_in_zone: dict[str, set[int]] = {a: set() for a in zones}
    next_t = 0.0

    model = YOLO(args.weights)
    results = model.track(source=args.video, stream=True, persist=True, tracker=args.tracker,
                          classes=list(VEHICLE_CLASSES), conf=args.conf, verbose=False)
    with open(out / "measurements.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "approach", "zone_count", "stationary_in_zone", "arrivals_last_60s"])
        for i, res in enumerate(results):
            t = i / fps
            boxes = res.boxes
            counts = {a: 0 for a in zones}
            still = {a: 0 for a in zones}
            if boxes is not None and boxes.id is not None:
                for xyxy, tid in zip(boxes.xyxy.cpu().numpy(), boxes.id.int().cpu().tolist(), strict=False):
                    cx, cy = float((xyxy[0] + xyxy[2]) / 2), float(xyxy[3])  # bottom centre
                    history[tid].append((t, cx, cy))
                    zone = zone_of((cx, cy), zones)
                    if zone is None:
                        continue
                    counts[zone] += 1
                    h = history[tid]
                    if len(h) >= 2 and h[-1][0] > h[0][0]:
                        speed = float(np.hypot(h[-1][1] - h[0][1], h[-1][2] - h[0][2])) / (h[-1][0] - h[0][0])
                        still[zone] += speed < args.still_px_s
                    if tid not in seen_in_zone[zone]:
                        seen_in_zone[zone].add(tid)
                        arrivals[zone].append(t)
            if t >= next_t:
                for a in zones:
                    while arrivals[a] and arrivals[a][0] < t - 60:
                        arrivals[a].popleft()
                    w.writerow([round(t, 2), a, counts[a], still[a], len(arrivals[a])])
                next_t += args.sample_s
    logging.info("done: %d frames", i + 1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
