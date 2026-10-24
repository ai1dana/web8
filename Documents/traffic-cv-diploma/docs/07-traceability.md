# 7. Traceability of requirements

| Requirement | Design element | Verification |
|---|---|---|
| FR-1 video input | Video input module, error handling | Test with supported and unsupported files |
| FR-2 detection | Detector (Section 2) | Precision, recall, mAP on annotated test set |
| FR-3 zone assignment | Zone and count module | Counts per configured zone match manual counts within the agreed tolerance |
| FR-4 flow display | Approach panel and history | Counts and flow visible per approach in the demo |
| FR-5 recommendation | Rule (Section 6.2) with bounds | Prepared scenarios give outputs consistent with the rule (`tests/test_rule.py`) |
| FR-6 saving results | Results store | CSV export of measurements and recommendations |
| FR-7 overlay | Video panel | Boxes and labels shown on sample frames |
| NFR-1 reproducibility | Fixed seed, saved configuration | Repeat runs and compare within tolerance |
| NFR-2 performance | Evaluation scripts | FPS and processing time on stated hardware |
| NFR-3 logging | `run_config.json`, `run.log` | Inspect files for parameters and errors |
| NFR-4 privacy | Data handling rules | Repository contains no unauthorized identifiable footage |
| NFR-5 safety bounds | Section 6.3 | Zero violations in all runs; no live-signal connection |
