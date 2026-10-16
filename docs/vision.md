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

**Status.** The pipeline is built and tested, and has been run on real video: the AI City
Challenge 2021 Track 1 cam_5 1-minute sample, the only clip with ground truth. With `yolo11n` on a
4-core laptop CPU it counts **82 of the 96 vehicles, with a 25.0 % per-movement error**
(section 6, including the failure cases). On cam_7, a second junction without ground truth, the
first 5 minutes give plausible main-road counts, but its approach measurements are unreliable
(occlusion, id switches; section 6.4). On cam_5 at dawn and in rain (5 minutes each, no ground
truth) the traffic pattern holds, but more tracks are left unassigned: 30 % and 34 %, against 22 %
by day (section 6.5).

## 1. Modules

| Module | Responsibility |
|---|---|
| `detector.py` | `YoloDetector`: vehicles in one image (car, motorcycle, bus, truck), with class and confidence. |
| `tracker.py` | `Track` (stable id per vehicle); `YoloTracker`: YOLO + ByteTrack via ultralytics, with nested duplicate boxes suppressed (`suppress_nested`, section 6.6). Any object with `update(frame)` / `reset()` can replace it. |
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
| `arrivals` | vehicles that entered the zone since the previous second (vehicles already there at the start count once); once per tracker id |
| `throughput` | vehicles that crossed the zone's stop line (without a stop line: left the zone); once per tracker id |
| `queue_length`, `stopped_vehicles` | vehicles in the zone slower than `stopped_speed_kmh` (5 km/h) over `speed_window_s` |
| `waiting_time` | mean time stopped while in the zone |
| `average_speed` | km/h from pixel displacement × one `metres_per_pixel` scale (perspective ignored: **approximate**) |
| `density` | vehicles / zone capacity, capped at 1 |
| `time_since_green` | from the shadow signal (below) |

A camera usually sees only some arms. Unseen approaches are reported as zeros and listed in
`metadata.observed_directions`; anything downstream must treat them as unobserved, not as empty.

A track unseen for `lost_track_s` (1 s) leaves the measurements, but ByteTrack keeps a lost id for
30 frames and re-emits it after a short occlusion (behind a signal pole, for instance). A re-emitted
id is the same vehicle: its arrivals, stop-line crossings and waiting time are remembered, so it is
not counted again. Position and speed restart after the gap.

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
ends, its trajectory inside the ROI is assigned to the movement whose polyline lies closest
**along** it: every vertex of the polyline is projected onto the trajectory, the projections must
advance along it (same direction of travel), and the score is their mean distance (at most 75 px).
Comparing the line with the track, not the track's ends with the line, matters because movement
lines may be short arrows while vehicles are tracked right across the junction. Tracks that are too
short (< 3 points or < 30 px) or match no movement are counted as unassigned. Counts are written in
the challenge's line format.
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
# another detector or frame stride than configs/default.yaml, for comparisons
python scripts/process_video.py --camera aicity_cam_1 --model yolo11s.pt --frame-stride 2
# part of a video: 5 minutes from frame 6900 (frame numbers and times stay those of the whole video)
python scripts/process_video.py --camera aicity21_cam_5 --start-frame 6900 --max-seconds 300 --annotate
# on a GPU (e.g. Colab) instead of vision.device (cam_5 needs an end before its held-out frames)
python scripts/process_video.py --camera aicity21_cam_5 --max-seconds 300 --device cuda
# held-out validation (section 6.8): label windows blind, then score them window by window
python scripts/label_counts.py serve --camera aicity21_cam_5 --windows configs/heldout/aicity21_cam_5_windows_W01-W05.yaml --annotator A --out <outside-repo>/cam_5_heldout_A.csv
python scripts/evaluate_counting.py <run> --windows configs/heldout/aicity21_cam_5_windows_W01-W05.yaml --labels <labels.csv> --event roi_exit --exclude-motorcycles
# re-trace the movement lines from tracked vehicles (never on frames that are scored)
python scripts/trace_movement_lines.py --camera aicity21_cam_5 --frames 900:6900
```

Outputs go to `experiments/vision/<run>/` (git-ignored, derived from licensed video):
`states.jsonl`, `minutes.csv`, `shadow_actions.csv`, `counts.txt`, `summary.json`, `accuracy.json`,
`annotated.mp4`. `--store` writes the run and its minute rows to `datasets/traffic_camera.db`
(source `CAMERA`, not synthetic), separate from the SUMO histories.

`--start-frame N` decodes and drops the first N frames (about 440 frames/s; seeking is not used,
because it can land on the wrong frame in compressed video), and the shadow signal starts there.

**Held-out guard** (`src/vision/heldout_guard.py`, `configs/heldout/guard.yaml`, since 2026-10-16):
* every `VideoReader` asks the guard before it decodes a frame; cam_5 frames 9901–17 999 (the
  held-out test, section 6.8) are refused;
* `cam_5.mp4` is recognised by name or exact size, so copies are covered;
* a cam_5 run therefore needs `--max-seconds` ending before frame 9901 (e.g. `--start-frame 6900
  --max-seconds 300` reads up to 9900), and `trace_movement_lines.py --frames` must end there too;
* the one held-out run passes `--heldout-labels <frozen labels>`, whose sha256 must be released in
  `guard.yaml` (committed before the run); its `summary.json` records the release;
* the labelling tool is exempt;
* a run is refused before its output folder is created.

`--max-seconds S` now stops the source itself at the state S seconds after the start. Before, a start
frame that is not a whole second (e.g. frame 9901 = 990.1 s) let one extra state through by rounding.
No documented run is affected: all started at whole seconds, and the cam_5 sample still gives a
byte-identical `counts.txt` (82 / 96, error 24).

Speed: on the real 1280×960 AI City video, `yolo11n` + ByteTrack runs at 4.4–12.2 processed frames
per second on an Intel i5-1135G7 laptop CPU (4 cores), depending on machine load: sometimes above the
video's 10 fps, often below it. `yolo11s` runs at 2.7–3.2. On a synthetic clip made from the ultralytics sample photo
(810×1080) `yolo11n` ran at ≈ 16–17. `frame_stride: 2` barely saves time on the real video and
breaks the tracking of fast vehicles (section 6).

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
  The sample clip is **frames 0–599 of `cam_5.mp4`**, and it is the organisers' ground-truth
  visualisation: the official counts are burned into the picture next to each exit (e.g. "11C-25").
  The pipeline does not read that text.
* **No movement polylines**: movements are drawn as arrows on a screenshot per camera. For the
  cameras used here they were digitised by hand into the camera YAML (`aicity.movement_lines`) and
  checked by drawing them over the screenshot
  (`process_video.py --camera aicity21_cam_5 --reference-image <screenshot>`). The arrows only show
  where each movement starts, so for cam_5 they were then re-traced from tracked vehicles (below).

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

### 6.1 Results on the cam_5 ground-truth sample

Real video, `yolo11n` + ByteTrack at frame stride 1, Intel i5-1135G7 CPU. "Error" is the sum over
movements and classes of |predicted − truth|, our simplified measure, not the official score. The
1-minute sample is the only labelled clip, so it is both the development and the test clip: the
numbers are evidence, not a held-out result. No threshold was tuned on it, but each change below
was kept or dropped by its score on this minute, so the score is optimistic (`docs/evidence.md` §5).

| Step | Counted (truth 96) | Error | Relative | Segment RMSE | Unassigned tracks |
|---|---:|---:|---:|---:|---:|
| First run: endpoint-distance assignment, screenshot arrows | 28 | 92 | 95.8 % | 1.73 | 77 |
| Arrow-along-track assignment (section 4) | 78 | 32 | 33.3 % | 0.76 | 27 |
| + movement lines re-traced from tracked vehicles | **82** | **24** | **25.0 %** | **0.59** | 23 |

Runs: `CAM-aicity21_cam_5_sample-20261008-155052`, `-185407` and `-194919` in `experiments/vision/`
(local only). The first run's unassigned count was given as 76 until 2026-10-16; its run folder
(and the repeat `-162951`) says 77.

The first run failed for one reason: the arrows only cover where each movement starts, while
vehicles are tracked across the whole junction. So a track's end lay 300–380 px from the arrow
even when its direction matched it almost exactly, and the old rule rejected it.

| Movement | m1 | m2 | m3 | m4 | m5 | m6 | m7 | m8 | m9 | m10 | m11 | m12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Truth | 1 | 5 | 13 | 10 | 25 | 0 | 1 | 0 | 0 | 2 | 38 | 1 |
| Counted | 0 | 4 | 12 | 14 | 19 | 0 | 2 | 0 | 0 | 0 | 30 | 1 |

Cars / trucks: 80 / 2 counted against 93 / 3. Both counted trucks are on m4, where the truth has
none, so none of the 3 real trucks is counted as a truck.

**Re-traced movement lines** (`scripts/trace_movement_lines.py`, `retrace_movements` in
`src/vision/aicity.py`):
* seeded with the screenshot arrows, each line is replaced by the pointwise median of the
  trajectories assigned to it, and the assignment is repeated;
* a redrawn line is kept only while its own arrow still lies along it better than any other arrow.
  This guard stopped the rare m1 from drifting onto the m5 path;
* traced from frames 900–6900 of `cam_5.mp4` (10 minutes, 704 trajectories, no ground truth). The
  scored sample is frames 0–599;
* m10 had a single vehicle in that window and keeps its arrow;
* the result is consistent with the road layout: each exit receives exactly one right, one through
  and one left movement from the other three legs.

**Detector and frame stride** (same lines):

| Model | Stride | Tracks | Counted | Error | Relative | Segment RMSE | Cars / trucks | fps |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `yolo11n` | 1 | 189 | 82 | 24 | 25.0 % | 0.59 | 80 / 2 | 6.8 |
| `yolo11s` | 1 | 206 | 86 | 28 | 29.2 % | 0.66 | 83 / 3 | 3.2 |
| `yolo11n` | 2 | 97 | 30 | 70 | 72.9 % | 1.68 | 28 / 2 | 5.3 |
| `yolo11s` | 2 | 112 | 44 | 54 | 56.2 % | 1.45 | 42 / 2 | 2.9 |

* **`yolo11s`** finds more vehicles, and counts one real m5 truck as a truck. But it over-counts
  m4 more (17), adds false boxes (a "car" on a painted turn arrow) and is 2× slower, so `yolo11n`
  at stride 1 stays the default.
* **Stride 2** loses the fast through movements: m11 drops to 3–7 of 38 and m5 to 1–8 of 25,
  while the slow turns survive. The likely cause, not verified, is that ByteTrack cannot link a
  fast vehicle's boxes across 0.2 s gaps.

### 6.2 Approach measurements (`TrafficState`) on the sample

Truth = ground-truth vehicles leaving from each leg (movements mapped by `movement_approach`):

| Approach | Truth from leg | Arrivals | Throughput | Mean vehicles | Mean queue | Mean / max waiting (s) |
|---|---:|---:|---:|---:|---:|---|
| north | 35 | 16 | 13 | 0.37 | 0.14 | 0.19 / 2.9 |
| south | 41 | 43 | 36 | 0.83 | 0.34 | 1.65 / 13.6 |
| east | 1 | 7 | 1 | 1.25 | 0.86 | 4.43 / 20.5 |
| west | 19 | 14 | 4 | 0.69 | 0.47 | 1.86 / 13.5 |

Two problems were fixed to get here:
* **The north stop line ran along the traffic, not across it.** Its normal had a cosine of
  0.04 / 0.18 / 0.62 with the m4 / m5 / m6 entry directions, so no vehicle ever crossed it and
  north throughput was 0. It is now on the zone's downstream edge (throughput 13), and a config
  test checks this for every AIC21 camera.
* **Re-emitted tracker ids were counted again** (section 2). Arrivals went from 22 to 16 (north),
  46 to 43 (south) and 22 to 7 (east). The east zone's 22 arrivals had been one pickup waiting
  behind the signal pole, counted 9 times under one id.

The shadow controller made the same three phase changes before and after (advisory only).

**Tried and dropped**: an outbound-direction filter, meant to ignore vehicles leaving the junction
through an approach zone. No vehicle does that in this clip, and the filter removed the queued,
partly occluded pickup instead.

### 6.3 Open failure cases (seen in the annotated video)

* **m11 outer lane**: about 8 m11 vehicles enter on an outer lane, 76–91 px from the single m11
  line. One line per movement does not cover such a wide entry.
* **m10**: its vehicles drive along the bottom edge of the frame (0 of 2 counted).
* **m4 / m5 confusion** on the top leg remains (14 / 19 against 10 / 25).
* **Trucks**: the COCO model labels a close-up truck cab "car". There are no fine-tuned weights.
* **Missed vehicles**: some large close-up vehicles in the fisheye lower-left get no box, and north
  vehicles on the far top leg are detected late (16 distinct north arrivals against 35).
* **Id switches**: the waiting east pickup still gets 7 different ids behind the signal pole,
  which only re-identification would merge.

### 6.4 cam_7 (no ground truth): first 5 minutes

cam_7 is a long-range PTZ view (1280×960, **8 fps**, 14 400 frames). It is the first check of the
pipeline beyond the cam_5 clip it was developed on. There is no ground truth, so this is
plausibility, not accuracy. Frames 0–2399 were used for evaluation and frames 2400–7199 for
tracing; no frame was used for both.

**Geometry.**
* The first frame is identical to the official screenshot, and the hand-digitised zones, stop lines
  and arrows sit on the real lanes. No coordinate was changed.
* The camera sways by up to **≈ 16 px vertically**, around minutes 7–15, measured by template
  matching of fixed objects. That is small against the 75 px matching limit but noticeable for the
  thin zones (the west zone is ≈ 55 px tall). There is no stabilisation.

**Re-tracing the lines failed, so the arrows were kept.**
* `trace_movement_lines.py --frames 2400:7200` drifted three lines onto a neighbouring movement's
  path: m1 → the m2 through path, m7 → the m8 through path, m11 → the m10 right-turn path. m4 and
  m5 collapsed to 40–70 px stubs.
* On the evaluation window those lines assign more tracks (unassigned 28 % → 19 %), but only
  because the right-turn lines pull in through traffic (m1 30 → 51, m7 26 → 47).
* The likely cause is scale. The 75 px tolerance and the drift guard were set on cam_5. On cam_7
  lanes are ≈ 25–40 px apart and the three north arrows start within ≈ 50 px of each other, so the
  guard cannot tell the arrows apart. A per-camera tolerance would be needed (not implemented).

**Real run** (`process_video.py --camera aicity21_cam_7 --annotate --max-seconds 300`, `yolo11n`,
official arrows):

| Measure | Value |
|---|---|
| Processing speed | 5.1 frames/s (video 8 fps: 0.64× real time) |
| Tracks | 2 024 ids in 5 min; 674 reach the ROI; median 8 points inside it; 371 ids reappear after > 10 frames |
| Counted | 237 (224 cars, 13 trucks); 91 unassigned (28 %): 74 cover only part of an arrow (direction / order), 12 are > 75 px from every arrow |
| Per minute | 45, 56, 42, 56, 29 (+ 9 closed at the end of the window) |
| Per movement (m1–m12) | 30, 76, 10, 0, 6, 0, 26, 74, 5, 0, 9, 1 |
| Shadow controller | 10 green phases in 5 minutes, legal sequence (advisory) |

The main road dominates as expected: north through m2 76 and south through m8 74. The east and
west side streets are small. m4, m6 and m10 were never counted.

**The two paths through the pipeline disagree**, so the approach measurements are not reliable
on this camera:

| Leg | Vehicles counted on its movements | Zone arrivals | Zone throughput |
|---|---:|---:|---:|
| north | 116 | 154 | 74 |
| south | 105 | 243 | 55 |
| east | 6 | 29 | 4 |
| west | 10 | 53 | 6 |

**Failure cases** (annotated frames):
* bare tree branches cover the south and east legs, so queued vehicles get no box or switch ids.
  That inflates the south and east zone arrivals and leaves the east movements barely counted;
* large trucks under the branches are missed;
* the thin ROI band cuts trajectories short, so many cover only part of an arrow;
* far vehicles near the top are small.

### 6.5 cam_5 at dawn and in rain (no ground truth)

Two 5-minute clips (3 000 frames, 10 fps) of the same cam_5 view. Fixed objects shift by ≤ 4 px
against the daytime video, so the zones, re-traced lines and stop lines were used unchanged. The
dawn clip's on-screen time reads 4/11/2018 5:00:24 AM: a different day, with the low sun in the
upper right of the picture (lens flare) and a darker image. The rain clip has a wet, reflective road
and no on-screen time. Traffic is lighter than in the daytime sample. There is no ground truth, so
the clips are compared with the daytime sample for pattern, not accuracy.

| Clip | fps | Tracks | Counted | Unassigned | Unassigned share | Counted / min | Cars / trucks | Shadow phase changes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Day sample (1 min, labelled) | 6.5 | 189 | 82 | 23 | 22 % | 83 | 80 / 2 | 3 |
| Dawn (5 min) | 4.4 | 426 | 143 | 61 | 30 % | 29 | 134 / 9 | 24 |
| Rain (5 min) | 9.0 | 589 | 204 | 103 | 34 % | 41 | 189 / 15 | 15 |

Speed varies with machine load, as before.

Share of counted vehicles per movement (%):

| Clip | m1 | m2 | m3 | m4 | m5 | m6 | m7 | m8 | m9 | m10 | m11 | m12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Day sample | 0 | 5 | 15 | 17 | 23 | 0 | 2 | 0 | 0 | 0 | 37 | 1 |
| Dawn | 1 | 8 | 10 | 17 | 17 | 3 | 6 | 5 | 0 | 0 | 23 | 8 |
| Rain | 5 | 7 | 5 | 13 | 25 | 3 | 4 | 4 | 1 | 0 | 28 | 4 |

The same structure holds in all three: the main road's two through movements (m11, m5) and the m4
turn carry most of the traffic. The share of tracks left unassigned rises from 22 % to 30 %
(dawn) and 34 % (rain).

The pipeline has two separate outputs, and they must not be confused:
* **movement counts** (AI City counter): one count per completed trajectory assigned to a
  movement. This is what is scored on the labelled sample;
* **zone arrivals and throughput** (`ZoneMapper`): one arrival per tracker id entering an approach
  zone. They feed the `TrafficState` the shadow controller reads.

Per leg, counted on its movements / zone arrivals / zone throughput:

| Clip | north | south | east | west |
|---|---|---|---|---|
| Dawn | 55 / 71 / 28 | 45 / 66 / 44 | 15 / **43** / 14 | 28 / 40 / 20 |
| Rain | 83 / 72 / 33 | 67 / 92 / 69 | 19 / **52** / 20 | 35 / 32 / 9 |

**The east-zone arrivals are inflated**: 2.7–2.9× the vehicles counted on the east leg's movements,
against 0.9–1.5× on the other legs. Duplicate tracks around the signal pole at the east stop line
contribute to this:
* in the annotated frames, the pole splits a vehicle into two boxes, or a second box sits inside
  the first;
* measured on the same detections, 42–51 % of the track ids that enter the east zone are in a
  pair with one box ≥ 90 % inside another. Those pairs sit at the stop line (mean ground point
  ≈ (1000–1040, 500–550)). In the daytime sample it was 6 of the 7 east-zone ids.

Nested duplicates are also common in the far north and west queues at dawn and in rain (21–49 % of
their ids), so they are not specific to the pole. Suppressing them (section 6.6) lowers the east
ratio only partly: 3.5× → 3.1× at dawn and 2.8× → 2.2× in rain, on a replay of the same
detections. They are one cause of the inflation, not the whole of it. By day the same pole also
caused id switches (section 6.2).

**Failure cases** (annotated frames):
* **duplicate boxes on one vehicle**: a flatbed truck at dawn, and vehicles at the east stop line
  next to the signal pole (two boxes, so two tracks for one vehicle);
* **missed dark vehicles** on the wet road in rain;
* no false boxes were seen in the dawn sun-glare region or on rain reflections in the frames
  checked. That was only a check of individual frames, not a complete review.

**Not done yet**:
* the rest of cam_5 full: 5 more minutes done since (section 6.7); frames 9901–17 999 are now the held-out test (section 6.8);
* the rest of cam_7, and cam_7 dawn / rain (no configs). With no ground truth they can only be
  judged by eye, by rate and by speed;
* a per-camera matching tolerance, which re-tracing cam_7's lines would need;
* the SUMO-trained forecaster on camera minute rows, as an illustration of the domain shift.

### 6.6 Nested duplicate boxes (suppressed since this change)

Sections 6.1–6.5 were measured without this filter.

**The problem.** YOLO's NMS compares boxes by IoU. A second, smaller box on part of the same
vehicle has a low IoU with the full box, so both survive. Most such pairs are the same class
(car inside car: 2 130 of 2 631 pairs at dawn, 95 of 107 by day), so class-agnostic NMS would not
remove them.

**The filter.** `suppress_nested` (`src/vision/tracker.py`), applied to `YoloTracker`'s output:
* a tracked box lying ≥ 90 % inside another box in the same frame is not passed on;
* of two near-identical boxes, the less confident one is dropped;
* ByteTrack's own state is unchanged;
* the setting is `vision.nested_box_suppression: 0.9` (`null` = off), recorded in `summary.json`.
  The 0.9 was fixed before the evaluation, not tuned.

**Before / after on identical saved detections** (offline replay; exact, because the filter runs
after the tracker):

| Clip | Boxes removed | Track ids | Counted | Unassigned | East zone arrivals ÷ east-leg movement counts |
|---|---:|---:|---:|---:|---|
| cam_5 sample (labelled) | 107 | 189 → 186 | 82 → 82 | 23 → 21 | 3.5× → 3.0× |
| cam_5 dawn | 2 460 | 426 → 401 | 143 → 142 | 30 % → 28 % | 3.5× → 3.1× |
| cam_5 rain | 683 | 589 → 530 | 204 → 204 | 34 % → 32 % | 2.8× → 2.2× |
| cam_7, first 5 min | 1 204 | 2 020 → 1 883 | 237 → 235 | 91 → 90 | 4.8× → 4.8× |

* **Labelled sample (the gate):** the real pipeline run gives **82 of 96 counted, error 24
  (25.0 %), RMSE 0.59**, unchanged; `counts.txt` is byte-identical to the run without the filter.
  Unassigned tracks fall 23 → 21, and zone arrivals change south 43 → 42 and east 7 → 6.
* **No real vehicle was found removed.**
  * All 3 counts that disappeared were duplicate counts: in each case the box containing the
    removed one belongs to a track counted on the same movement (cam_7 m8 ×2, dawn m7 ×1).
  * The 2 cam_7 "trucks" that disappeared were truck-labelled boxes inside vehicles counted as
    cars. Which label is right cannot be checked without ground truth.
  * Annotated frames show the removed boxes as second boxes on the dawn flatbed truck, on the
    pickup at the east pole, and nearly identical twins on cam_7.
* **Rain:** one track changed movement (m5 → m4) because its path changed. That cannot be judged
  without ground truth.
* **What it does not fix:** the east inflation remains 2.2–3.1× on cam_5, and cam_7's approach
  arrivals (occlusion by trees, id switches) are essentially unchanged.
* `trace_movement_lines.py` also uses `YoloTracker`, so any re-trace from now on includes the
  filter. The committed cam_5 lines were traced before it existed, so re-running that trace may
  give slightly different lines.

### 6.7 cam_5, later in the same daytime video (no ground truth)

Frames 6900–9900 of `cam_5.mp4` (5 minutes, 14:41:29–14:46:29 by the video's on-screen clock,
which matches the computed timestamps), processed with `--start-frame 6900 --max-seconds 300`.
This part of the video was never used: the scored sample is frames 0–599 and the movement lines
were traced on frames 900–6900. Same configuration as the sample run: `yolo11n`, ByteTrack,
nested-box suppression on (section 6.6), and no change to zones or lines. There is no ground truth,
so this is a check of pattern and plausibility, not of accuracy.

| Clip | fps | Tracks | Counted | Unassigned | Unassigned share | Counted / min | Cars / trucks | Shadow phase changes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Day sample (1 min, labelled), with suppression | 11.0 | 186 | 82 | 21 | 20 % | 83 | 80 / 2 | 3 |
| **Day, frames 6900–9900 (5 min)** | 9.0 | 725 | 300 | 98 | 25 % | 60 | 293 / 7 | 21 |
| Dawn (5 min), with suppression (§6.6 replay) | – | 401 | 142 | – | 28 % | 28 | – | – |
| Rain (5 min), with suppression (§6.6 replay) | – | 530 | 204 | – | 32 % | 41 | – | – |

Counted per minute: 55, 51, 66, 45, 80 (plus 3 trajectories closed when the clip ends). The
labelled minute's 83 is at the top of that range, which fits a signal cycle and the minute-to-minute
variation, not a lower detection rate later in the video.

Share of counted vehicles per movement (%):

| Clip | m1 | m2 | m3 | m4 | m5 | m6 | m7 | m8 | m9 | m10 | m11 | m12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Day sample | 0 | 5 | 15 | 17 | 23 | 0 | 2 | 0 | 0 | 0 | 37 | 1 |
| Day, frames 6900–9900 | 3 | 5 | 6 | 20 | 25 | 5 | 2 | 3 | 2 | 0 | 22 | 6 |

The structure is the same as in the sample, at dawn and in rain: the two main-road through
movements (m5, m11) and the m4 turn carry two thirds of the traffic. Over 5 minutes the movements
the sample minute did not have (m1, m6, m8, m9) appear. m10 is still never counted.

Per leg, counted on its movements / zone arrivals / zone throughput:

| Clip | north | south | east | west |
|---|---|---|---|---|
| Day sample | 33 / 16 / 13 | 31 / 42 / 35 | 2 / 6 / 1 | 16 / 14 / 4 |
| Day, frames 6900–9900 | 151 / 131 / 82 | 85 / 125 / 84 | 22 / **54** / 23 | 42 / 58 / 21 |

**The east-zone arrivals are still inflated**: 2.5× the vehicles counted on the east leg's
movements, against 0.9–1.5× on the other legs (sample 3.0×, dawn 3.1×, rain 2.2× with suppression).
The same cause is visible in the annotated frames.

**Failure cases** (annotated frames at 40, 130, 220 and 290 s):
* **east stop line, next to the signal pole**: three queued vehicles had only two boxes; the
  middle one, partly hidden by the pole and the vehicles around it, was not detected. The pole is
  the known source of the east-zone inflation and id switches (sections 6.2, 6.5);
* **far north queue**: when traffic queues on the top leg, only 2–3 of about 6–10 visible vehicles
  in and behind the north zone have a box. Two large trucks far up the top leg had no box. This is
  the late detection of small, distant vehicles already seen in the sample (section 6.3), and it
  means the camera's north queue length is undercounted;
* no false boxes were seen on the parked cars of the dealership lot at the top of the image, in the
  frames checked. That was only a check of individual frames, not a complete review.

**What this shows.**
* On daytime frames the pipeline was not tuned on, the movement counts keep the pattern of the
  labelled minute, and the share of unassigned tracks rises only from 20 % to 25 %.
* The failure cases are the same as on the scored and tracing frames (east pole, far north queue),
  with no new kind seen.
* Processing ran at 9.0 frames/s, close to the video's 10 fps (speed varies with machine load).
* Without ground truth this does not show that the counts are right.
* Frames 9901–17 999 (13.5 minutes) are not processed; they are now the held-out test (section 6.8).

### 6.8 Held-out validation on 10 minutes of cam_5 (set up; no results yet)

The only labelled minute (section 6.1) was also the clip the fixes were developed on, and the same
pipeline scores 24 errors on the annotated demo clip but 28 on the clean `cam_5.mp4` (pixel-level
differences only). A held-out test is needed before the counts can be trusted for research use.
**This is research-only validation** (AI City data licence: non-commercial, academic use).

**Windows, frozen before any label or prediction existed:** `configs/heldout/aicity21_cam_5_windows.yaml`.
* Ten 1-minute windows of `Dataset_A/cam_5.mp4` (frames 10 500–17 699), drawn with a fixed seed
  from the 600-frame slots after a 600-frame guard.
* Frames 0–600, 900–6 899 and 6 900–9 900 were already used (scored sample / diagnostic, line
  tracing, plausibility run).
* `tests/unit/test_heldout.py` fails if the file is edited.
* It is a temporal hold-out on the camera the pipeline was tuned on: it cannot show
  generalisation to other cameras, lighting or sites.

**Labels** follow the challenge's event:
* one row per car or truck at the frame it **fully exits the ROI**, with its movement (official
  screenshot arrows), class and the clicked position;
* **buses count as trucks**; two-wheelers are logged and never counted;
* flags `occluded`, `class_uncertain`, `movement_uncertain`.

The format is in `src/vision/heldout.py`. Labelling uses `scripts/label_counts.py`:
* a local web page (127.0.0.1) with exact frames (decoded in order, no seeking), the ROI and the
  official screenshot;
* it never reads pipeline output, so labels stay blind;
* it refuses to save inside the repository;
* W03 and W07 are labelled by two annotators (`label_counts.py agreement`: count difference,
  matched share, Cohen's κ on movement and class).

**Predictions.** `process_video.py` now also writes `events.csv`:
* every counted and unassigned trajectory, with two time stamps: the last frame seen (as in
  `counts.txt`, unchanged) and the last frame inside the ROI;
* the class name and the last ground point.

One run is therefore scored both ways:
* **as before** (`--event last_seen`, motorcycles counted as cars);
* **with the challenge's rules applied** (`--event roi_exit --exclude-motorcycles`).

Both results are reported, decided before the test.

**Scoring** (`evaluate_counting.py --windows … --labels …`), per window and pooled:
* signed bias, absolute and relative error;
* approach and movement × class errors;
* class counts;
* MAE / RMSE over 6-s bins (with and without zero-count bins);
* unassigned rate;
* movement confusion from vehicles matched within ±15 frames and 150 px;
* window-level bootstrap 95 % intervals.

Windows the run did not cover are reported, not dropped. Detection precision / recall and
tracking scores (IDF1, MOTA, HOTA) cannot be computed from exit-frame counts.

**Dry run on the development minute only** (frames 0–599 as one window, ground truth converted to
the labels format):
* the window scorer reproduces section 6.1 exactly: 96 / 82, bias −14, movement × class error
  24 (25.0 %), approach error 16, 21 unassigned, segment RMSE 0.59;
* the ROI-exit stamp did not agree better with the ground truth than the last-seen stamp (6-s bin
  MAE 1.80 vs 1.60). Matched by time only, both stamps have a median offset of 0 frames, and
  their mean offsets differ by under one frame (+1.0 vs +1.7).

So there is no evidence yet that either stamp is better, and the test reports both.

**Provisional targets** (proposed, not validated requirements): \|pooled bias\| ≤ 5 %, approach
error ≤ 10 %, movement error ≤ 15 %, unassigned rate ≤ 10 %. A pass would mean "adequate for
research on this camera", not production readiness.

**Scope reduced to 5 windows (decided 2026-10-10, before any label existed):** to halve the manual
labelling, only **W01–W05** are labelled and scored (`configs/heldout/aicity21_cam_5_windows_W01-W05.yaml`, the first five windows by order; a
test checks they equal the frozen ones). That is roughly half the vehicles, so the bootstrap intervals
will be wider. W03 is the window labelled twice if a second annotator is available. W06–W10 stay
reserved and unlabelled; if labelled later, they are a separate extension, never merged in after
seeing these results.

Labels are made by people. AI-made labels would turn the test into one model checked against
another, with errors partly shared with the pipeline (small far vehicles, occlusions), so they are
not used as ground truth.

**Guarded since 2026-10-16** (section 5, "Held-out guard"):
* frames 9901–17 999 can no longer be decoded by the pipeline by accident;
* the one run needs the frozen labels released in `configs/heldout/guard.yaml`:
  * labels sha256;
  * windows file;
  * `until_frame` 14 202, for `--start-frame 9901 --max-seconds 430` (W05 ends at 14 100);
* the release is committed before the run, and W06–W10 frames stay undecoded;
* the labelling tool is exempt.

**Status:** windows, tool, scorer and guard are ready; **labels for W01–W05 do not exist yet**, so
there are no held-out results.

## 7. Tests

* `tests/unit/test_vision.py`:
  * geometry, camera validation, the camera template and camera inheritance (`extends`);
  * zone mapping on scripted tracks: arrivals, stop-line throughput, queue, waiting time, speed, and
    a tracker id re-emitted after a gap counting once;
  * AI City files and accuracy;
  * movement assignment: a short arrow matched to a track that runs past it, wrong direction, too
    far, turn against through from the same leg;
  * line re-tracing: extension to the exit across lanes, rare movements keeping their seed;
  * the AIC21 camera configs: 12 movements, one leg per approach, each line matched to itself, each
    stop line facing its leg's traffic.
* `tests/unit/test_config.py`: the `--model` / `--frame-stride` overrides and the
  `nested_box_suppression` setting (default 0.9, `null` = off).
* `tests/unit/test_vision.py` also covers `suppress_nested`: a nested box is removed whatever its
  class, queue neighbours are kept, the less confident of two twins is removed, and the filter can
  be turned off.
* `tests/integration/test_aicity21_data.py`: runs only where the AIC21 files were downloaded
  (skipped otherwise): the ground-truth sample has 96 vehicles in 600 frames, and (`vision` marker)
  the full pipeline runs on the sample clip and is scored.
* `tests/integration/test_vision_video.py` (`vision` marker, skipped without the extras): a synthetic
  video through the whole source (states, shadow signal with a legal phase sequence, minute
  aggregation), frame stride, a start frame (times stay the video's, the stride counts from it, the
  shadow signal starts there; out-of-range or negative start frames refused), unreadable videos and
  missing weights raise, real YOLO detects the bus in
  the ultralytics sample photo, and ByteTrack keeps one id for it across a moving clip. Held-out
  guard on a clip protected from frame 20: a bounded read never decodes frame 20, a refused read
  decodes nothing, the labelling purpose is exempt; `--max-seconds` gives the same states and frames
  with and without the reader bound (also from a start that is not a whole second);
  `process_video.py` refuses a protected video before creating its run folder.
* `tests/unit/test_heldout_guard.py` (no video decoded): cam_5 protected from frame 9901; reads up to
  9900 allowed, the rest, unbounded reads and unreleased labels refused; copies matched by size; a
  release opens frames up to its `until_frame` only; guard file validation (never fails open); the
  real cam_5 recognised without opening it; `stop_frame` reproduces the documented runs (9901, 2401).
* `tests/unit/test_heldout.py`: the frozen cam_5 windows; invalid window files; labels round trip
  (also readable by `read_counts`); ROI-exit and unassigned trajectories in `events.csv`; window
  scores computed by hand; matching gates; uncovered windows, stray and flagged labels;
  pooling and a reproducible bootstrap; annotator agreement; labels refused inside the repository;
  the label session's validation and persistence.
* `tests/integration/test_labelling_tool.py` (`vision` marker): the labeller's frame cache returns
  exact frames, and its web API (load, frame, add, refuse context frames and missing clicks,
  delete) works end to end.

## 8. Limitations

* Hand-drawn zones and one ground scale per camera; no lane-level detection, no camera
  calibration, no fisheye undistortion.
* One line per movement: wide multi-lane entries are only partly covered (cam_5 m11).
* A pretrained COCO model (`yolo11n`) without fine-tuning: small, occluded, close-up and
  far-away vehicles are missed, and close-up trucks are often labelled "car".
* Nested duplicate boxes are suppressed (section 6.6), but the cam_5 east-zone arrivals remain
  inflated, 2.2–3.1× the east-leg movement counts at dawn and in rain (split vehicles at the
  signal pole, id switches).
* The filter can change a trajectory, and so the movement it is assigned to: one rain track moved
  from m5 to m4. Without ground truth it cannot be checked which is right.
* Movement lines re-traced from now on include the filter. The committed cam_5 lines were traced
  without it.
* There is no re-identification: a vehicle that gets a new tracker id after an occlusion is
  counted again in the approach measurements.
* Only one minute of real video has ground truth, so the accuracy figures come from the clip that
  was also used for development.
* CPU speed (4.4–12.2 frames/s for `yolo11n`, depending on machine load) is often below the 10 fps
  of the AI City video, so real-time processing is not guaranteed.
* Queues are inferred from tracked stopped vehicles, so a queue longer than the visible zone is
  undercounted.
* The real signal is not observed; the shadow controller's decisions are advisory.
