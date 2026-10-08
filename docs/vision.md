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

**Status.** The pipeline is built and tested. The AI City Challenge 2021 Track 1 data (Dataset A
and the 1-minute ground-truth sample) has been obtained, and two of its signalised intersections
are configured (section 6), but the videos are not in this environment yet: its network policy
blocks the Google Drive download hosts. **No accuracy result on real video exists yet**; section 6
lists what will be measured.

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

## 4. Counting (AI City Challenge Track 1, 2020 and 2021 editions)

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

## 6. AI City Challenge 2021, Track 1 (Dataset A)

**Data.** Licensed (research use, no redistribution); kept under `datasets/external/aicity2021/`
(git-ignored) with the download's own layout: `Dataset_A/cam_N.mp4` (31 videos, 8–15 fps, 1280×960),
`ROIs/cam_N.txt`, `movement_description/cam_N.txt`, `screen_shot_with_roi_and_movement/cam_N.jpg`,
`counting_gt_sample/counting_example_cam_5_1min.{mp4,csv}`. Nothing from it is committed.

What the download does and does not contain:

* **Ground truth only for one minute of cam_5**: 96 counted vehicles (clip id 10, 600 frames at
  10 fps; 93 cars, 3 trucks; 38 on movement 11 and 25 on movement 5, the two through movements of
  one road, then 13 / 10 / 5 on movements 3 / 4 / 2; movements 6, 8 and 9 do not occur). The
  full Dataset A ground truth was never released, so every other video can only be checked by eye.
* **No movement polylines**: movements are drawn as arrows on a screenshot per camera. For the
  cameras used here they were digitised by hand into the camera YAML (`aicity.movement_lines`) and
  checked by drawing them over the screenshot
  (`process_video.py --camera aicity21_cam_5 --reference-image <screenshot>`): the cyan lines follow
  the official red arrows.

**Cameras configured** (`configs/cameras/`):

| Config | Video | View | Ground truth |
|---|---|---|---|
| `aicity21_cam_5_sample` | 1-minute cam_5 clip | four-leg signalised, fisheye | 96 vehicles |
| `aicity21_cam_5` | cam_5, 30 min, 10 fps | same | none |
| `aicity21_cam_5_dawn`, `aicity21_cam_5_rain` | 5 min each | same, low light / rain | none |
| `aicity21_cam_7` | cam_7, 30 min, 8 fps | four-leg signalised, long-range PTZ | none |

The sample, dawn and rain configs inherit the cam_5 geometry (`extends: aicity21_cam_5`). Each
camera has 12 movements (right turn, through, left turn for each leg; U-turns are not counted) and
four approach zones with stop lines. **Approach names follow the image, not the compass** (the
dataset gives no orientation): for cam_5, west = upper-left leg, north = top, east = lower-right,
south = lower-left. The fisheye image is not undistorted, so speeds are rough.

**Planned evaluation, once the videos are in this environment:**

1. cam_5 sample: per-movement and per-class counts against the 96 ground-truth vehicles (absolute
   and relative error, segment RMSE), `yolo11n` vs `yolo11s`, frame stride 1 vs 2, CPU frames/s.
2. cam_5 (full, dawn, rain) and cam_7: no ground truth, so processing speed, counts per movement,
   per-approach arrivals per minute, annotated frames checked by eye, failure cases.
3. The shadow controller on these streams (advisory only), and the SUMO-trained forecaster on the
   minute rows only as an illustration of the domain shift.

Results, including bad ones, will be written here.

## 7. Tests

* `tests/unit/test_vision.py`: geometry, camera validation, zone mapping on scripted tracks
  (arrivals, stop-line throughput, queue, waiting time, speed), AI City files, movement assignment and
  accuracy, the camera template, camera inheritance (`extends`), and the AIC21 camera configs
  (12 movements, one leg per approach, each digitised line matched to itself).
* `tests/integration/test_aicity21_data.py`: runs only where the AIC21 files were downloaded
  (skipped otherwise): the ground-truth sample has 96 vehicles in 600 frames, and (`vision` marker)
  the full pipeline runs on the sample clip and is scored.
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
