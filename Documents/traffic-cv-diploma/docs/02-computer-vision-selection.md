# 2. Selection of computer-vision methods

## 2.1 Vehicle detection

The prototype must find cars, buses, trucks and motorcycles in fixed-camera footage. The reviews used in the literature section describe the shift to deep-learning detectors and the accuracy/speed trade-off between one-stage and two-stage models (Ma & Xue, 2024; Berwo et al., 2023; Premaratne et al., 2023). Candidates were compared on criteria that follow from the requirements: accuracy under occlusion and for small objects (FR-2), processing speed on student hardware (NFR-2), ease of fine-tuning on local footage, and reproducibility (NFR-1).

| Candidate | Type | Strengths | Limitations |
|---|---|---|---|
| Faster R-CNN (ResNet-50 FPN) | Two-stage | Strong localization, good on small objects | Slow; heavier to run and reproduce |
| SSD / MobileNet-SSD | One-stage, lightweight | Very low resource needs | Lower accuracy on small and occluded vehicles |
| YOLOv8 (n/s/m) | One-stage | Good speed/accuracy balance, simple fine-tuning, built-in tracker interface, ONNX export | Small distant vehicles may need larger input size |
| YOLO11 (n/s/m) | One-stage | Newer YOLO generation with similar tooling | Fewer independent traffic-specific evaluations |

Published COCO figures from the model authors are only a starting point; they do not transfer to a particular intersection camera. The model decision is therefore made from **our own measurements** (Section 2.3).

## 2.2 Tracking

Tracking is needed so that one vehicle is not counted twice and so that waiting vehicles can be told apart from passing ones (Jiménez-Bravo et al., 2022).

| Tracker | Principle | Strengths | Limitations |
|---|---|---|---|
| SORT | Kalman filter + IoU matching | Fast, simple | Many identity switches under occlusion |
| DeepSORT | SORT + appearance features | More robust to occlusion | Extra network, higher cost, weak on look-alike vehicles |
| ByteTrack | Also associates low-confidence detections | Keeps partly hidden vehicles; no appearance network | Depends on detector quality and threshold tuning |

## 2.3 Working choice and how it will be confirmed

**Working choice: a YOLO detector (YOLOv8s or YOLO11s) with ByteTrack.** The reasons are a one-stage detector's speed, simple fine-tuning on locally annotated frames, and a tracker that does not need a separate re-identification network. This is a hypothesis to be tested, not a conclusion.

**Confirmation experiment.** Run 3–4 candidates (for example YOLOv8n, YOLOv8s, YOLO11s and Faster R-CNN) on the same annotated test clips, each with at least two trackers, and report one table per clip set:

- detection: precision, recall, mAP@0.5 and mAP@0.5:0.95, by vehicle class;
- tracking: MOTA, IDF1 and number of identity switches (Bernardin & Stiefelhagen, 2008);
- cost: frames per second and peak memory on the stated test hardware (NFR-2).

The model with the best accuracy that still processes the test video at an acceptable speed is selected. If a smaller model is nearly as accurate, it is preferred.
