# 3. Data handling

## 3.1 Input

| Option | Use in this project |
|---|---|
| Recorded files (MP4, AVI) | **Primary.** Repeatable runs, annotation, fair comparison of algorithms (FR-1, NFR-1) |
| Live stream (RTSP, WebRTC, HLS) | Future work only. The capture module is written behind one interface so a stream can replace a file later without changing other modules |

Unsupported or unreadable files return a clear error message (FR-1). Footage that shows identifiable people or plates is not committed to a public repository without authorization (NFR-4). Public datasets such as UA-DETRAC (Wen et al., 2020) are used for training and comparison where licenses allow.

## 3.2 Processing location

The prototype runs offline on a laptop or workstation. Edge deployment and server deployment are noted as future options with different latency and privacy properties.

| Option | Latency | Network need | Compute | Use here |
|---|---|---|---|---|
| Edge device at the intersection | Low | None for analysis | Limited; needs a small model | Future deployment option |
| Server or cloud | Higher, since video must travel | Continuous high bandwidth | High | Possible later for multi-site analytics |
| Workstation, offline | Not time-critical | None | Enough for the chosen model | **Chosen for the prototype** |

The offline choice fits the scope of recorded video and no live control. A hybrid design that analyses on the edge and sends only aggregated counts would also keep raw video, and the privacy issue, off the network.

## 3.3 Storage of results

For a student prototype a simple, portable store is sufficient: **CSV files plus a JSON run-configuration file**, optionally SQLite. A time-series database such as PostgreSQL with TimescaleDB is a possible later step if continuous streams are added. Each run saves:

- `run_config.json`: video file name, model and weights, tracker, thresholds, zone definitions, rule parameters, random seed, software versions (NFR-3);
- `measurements.csv`: timestamp, approach, zone count, stationary count, arrivals (FR-3, FR-4);
- `recommendations.csv`: timestamp, recommended phase and green duration, the reason, and any safety bound that was applied (FR-5, FR-6);
- `run.log`: warnings and errors (NFR-3).
