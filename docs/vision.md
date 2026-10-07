# Vision: recorded video → TrafficState (milestone 4)

```text
video ─► YOLO (detection) ─► ByteTrack (tracking) ─► approach zones ─► TrafficState (source CAMERA)
                                                          │                    │
                                                          └► AI City counts    ├► MinuteAggregator / forecaster
                                                                               └► shadow controller + SafetyLayer (advisory)
```

The vision module (`src/vision/`) turns recorded video into the same `TrafficState` that SUMO
produces, so the controllers, aggregation and storage are unchanged (spec §12–15, §64). Only this
package knows about YOLO, OpenCV or pixels. It is an optional install, like RL:

```powershell
pip install -r requirements-vision.txt     # ultralytics (YOLO + ByteTrack), OpenCV, lap
```

YOLO weights (`yolo11n.pt` by default) are downloaded into `models/vision/` on first use.

**Status.** The pipeline is built and tested. Results on the AI City Challenge data are **not
available yet**: the data has to be requested from the challenge (licence agreement; research use,
no redistribution), and the challenge website is blocked by this environment's network policy. Once
the videos and annotations are in `datasets/external/aicity2020/`, section 6 is the procedure.

## 1. Modules

| Module | Responsibility |
|---|---|
| `detector.py` | `YoloDetector`: vehicles in one image (car, motorcycle, bus, truck), with class and confidence. |
| `tracker.py` | `Track` (stable id per vehicle); `YoloTracker`: YOLO + ByteTrack via ultralytics. Any object with `update(frame)` / `reset()` can replace it. |
| `camera.py` | Camera configuration (`configs/cameras/<name>.yaml`): video, approach polygons, stop lines, scale, AI City files. |
| `lane_mapper.py` | `ZoneMapper`: tracks → per-approach `DirectionState`s. |
| `aicity.py` | AI City Track 1 ROI / movement loaders, per-movement counting, a simplified accuracy measure. |
| `video_processor.py` | `VideoReader`, `ShadowSignal`, `VideoTrafficSource` (one `TrafficState` per second of video). |

## 2. From tracks to traffic measurements

Each track's ground point (bottom-centre of its box) is placed in an approach zone, a polygon
drawn by hand for each camera (spec §14: predefined ROIs for the first version). Definitions follow
the SUMO adapter as closely as a camera allows:

| Field | Camera definition |
|---|---|
| `vehicle_count` | tracked vehicles in the zone |
| `arrivals` | vehicles that entered the zone since the previous second (vehicles already there at the start count once) |
| `throughput` | vehicles that crossed the zone's stop line (without a stop line: left the zone) |
| `queue_length`, `stopped_vehicles` | vehicles in the zone slower than `stopped_speed_kmh` (5 km/h) over `speed_window_s` |
| `waiting_time` | mean time stopped while in the zone |
| `average_speed` | km/h from pixel displacement × one `metres_per_pixel` scale (perspective ignored: **approximate**) |
| `density` | vehicles / zone capacity, capped at 1 |
| `time_since_green` | from the shadow signal (below) |

A camera usually sees only some arms. Unseen approaches are reported as zeros and listed in
`metadata.observed_directions`; anything downstream must treat them as unobserved, not as empty.

## 3. The signal: shadow mode

The signal in a recorded video is not observed, and this system must never control a real light.
`ShadowSignal` runs a controller (`fixed` or `adaptive`) and the usual `SafetyLayer` on the camera
states, as if they controlled the junction. Every state carries that shadow phase with
`metadata.signal_observed = false`, and every recorded decision is marked `advisory`. This shows
that the controllers run unchanged on camera data; it says nothing about how the real junction
would behave under them.

## 4. Counting (AI City Challenge 2020, Track 1)

Track 1 asks for vehicle counts per **movement of interest** (e.g. "from the north arm, turning
left") and class (car / truck) at fixed cameras, with a region of interest per camera. When a track
ends, its trajectory inside the ROI is assigned to the movement whose polyline it follows best
(travel direction + distance of its start and end to the polyline); tracks that are too short or
match no movement are counted as unassigned. Counts are written in the challenge's line format.
`scripts/evaluate_counting.py` compares them with the ground truth (if the download includes it):
total counts, absolute error per movement and class, and an RMSE over time segments. This is our
own simplified measure, **not** the official challenge score.

## 5. Running

```powershell
# 1. draw the zones: write the first frame with the configured polygons, adjust the YAML, repeat
python scripts/process_video.py --camera aicity_cam_1 --reference-frame
# 2. process (optionally the first N seconds), with an annotated video for checking by eye
python scripts/process_video.py --camera aicity_cam_1 --controller adaptive --annotate [--max-seconds 300] [--store]
# 3. counting accuracy against the ground truth
python scripts/evaluate_counting.py experiments/vision/CAM-aicity_cam_1-<timestamp>
```

Outputs go to `experiments/vision/<run>/` (git-ignored, derived from licensed video):
`states.jsonl`, `minutes.csv`, `shadow_actions.csv`, `counts.txt`, `summary.json`, `accuracy.json`,
`annotated.mp4`. `--store` writes the run and its minute rows to `datasets/traffic_camera.db`
(source `CAMERA`, not synthetic), separate from the SUMO histories.

Speed measured so far: ≈ 16–17 processed frames per second for `yolo11n` + ByteTrack on 810×1080
frames, CPU only (4 cores), on a clip made from the ultralytics sample photo. `frame_stride` trades
accuracy for speed.

## 6. With the AI City data (to do)

1. Request the data; put videos, ROIs, movements and ground truth under `datasets/external/aicity2020/`.
2. Pick 2–3 cameras that show a 4-arm intersection; copy `configs/cameras/aicity_template.yaml`, draw
   the zones, map movements to approaches.
3. Report counting accuracy, processing speed and failure cases (night, rain, occlusion, distant
   vehicles) here, including bad results.
4. Run the shadow controller and the forecaster on the minute rows, stating the domain shift: the
   forecasting models were trained on SUMO data.

## 7. Tests

* `tests/unit/test_vision.py`: geometry, camera validation, zone mapping on scripted tracks
  (arrivals, stop-line throughput, queue, waiting time, speed), AI City files, movement assignment and
  accuracy, the camera template.
* `tests/integration/test_vision_video.py` (`vision` marker, skipped without the extras): a synthetic
  video through the whole source (states, shadow signal with a legal phase sequence, minute
  aggregation), frame stride, unreadable videos and missing weights raise, real YOLO detects the bus in
  the ultralytics sample photo, and ByteTrack keeps one id for it across a moving clip.

## 8. Limitations

* Hand-drawn zones and one ground scale per camera; no lane-level detection, no camera calibration.
* A pretrained COCO model (`yolo11n`) without fine-tuning; small or occluded vehicles are missed.
* Queues are inferred from tracked stopped vehicles, so a queue longer than the visible zone is
  undercounted.
* The real signal is not observed; the shadow controller's decisions are advisory.
