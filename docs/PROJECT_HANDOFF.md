# Project handoff: continuing locally with Claude Code

First written at the end of the cloud session (2026-10-08); updated at the end of the first local
session (2026-10-08), which ran the real AI City video; final update at the end of the second local
session (2026-10-10), which closed all milestones. Branch: `feature/ai-traffic-prediction`
(renamed on GitHub from the cloud session's branch). It records exactly where the work stopped and
how to continue on a local machine (Windows first, Linux/macOS alternatives given). Read this file
completely before changing anything.

Rules of the project that still apply: never invent results; label synthetic data as synthetic;
keep SUMO code in `src/simulation/` and YOLO code in `src/vision/`; controllers consume
`TrafficState` only; the `SafetyLayer` is the only component that changes a signal; never commit
licensed data, videos or large generated files.

---

## Final status (2026-10-10)

**All six milestones are complete.** Everything below is synthetic / simulated except the AI City
video, and no result here comes from a real signal.

| Milestone | Status |
|---|---|
| 1 SUMO + TraCI + `TrafficState` + fixed / adaptive + safety layer + metrics | complete |
| 2 Webster baseline, synthetic history, forecasting, predictive controller | complete |
| 3 PPO `rl` / `rl_pred` behind the safety layer | complete (does not beat adaptive: +5.2 % / +2.8 % wait) |
| 4 YOLO + ByteTrack → zones → `TrafficState` from video | **complete, with limitations** (below) |
| 5 Dashboard + API, 2×2 grid, LSTM / GRU, multi-agent RL | complete |
| 6 Emergency priority and green corridors | complete, in simulation only |

**Milestone 4 limitations.**
* Accuracy is measured on **one labelled minute only** (cam_5 sample): **82 of 96 vehicles
  counted, absolute per-movement error 24 (25.0 %), segment RMSE 0.59**, `yolo11n` on CPU. This is
  our simplified measure, not the official AI City score. That minute was also the clip the fixes
  were developed on.
* cam_5 frames 6900–9900, cam_5 dawn / rain and cam_7's first 5 minutes were checked for
  **plausibility only, without ground truth; they do not establish accuracy**.
* Known failure cases:
  * vehicles missed or occluded at the **east signal pole**, with inflated east-zone arrivals and
    id switches;
  * **under-detection in the far north queue** (2–3 of ≈ 6–10 vehicles boxed), so that queue is
    undercounted.
* The system does not detect every vehicle. Details: `docs/vision.md` §6.

**Multi-agent RL (milestone 5), as measured.**
* Policy `ppo_grid_v1`: one PPO policy shared by the 4 grid junctions; 1.2M junction steps, 50 min.
* Held-out grid test week (7 days, same seeds as adaptive / predictive): **10.52 s mean wait
  against adaptive 10.17 s, +3.4 %**, lower on 1 of 7 days.
* Highest Jain index (0.994), but not distinguishable from adaptive (`docs/evidence.md`).
* One training seed and 7 test days: not statistically established (`docs/rl.md` §7,
  `docs/experiments.md` §5.6).

**Frontend verification** (local, Windows, Node 24.17, code at `4fbc6ce`):
* `npm ci`: OK. npm reports 5 high-severity audit findings; they were not changed.
* `npm run lint`: exit 0.
* `npm run build`: exit 0.
* `npx playwright test` (Playwright 1.56.1, 5 tests): **5 passed**.
  * Run 1: no test ran (Chromium 1194 missing; all 5 failed at browser launch).
  * Run 2: 4 passed, 1 failed. The Experiments page opened on the newest test run, the marl-only
    one; fixed, it now opens on the newest run that compares controllers.
  * Run 3: 5 passed.
  * Playwright's installer stalled while unpacking Chromium 1194, so the run used that same
    Chromium, unpacked by hand, through `CHROMIUM_PATH`.
* Checked in the dashboard:
  * `marl` is disabled ("unavailable") on the single intersection and enabled on the grid;
  * adaptive and predictive are enabled on both.
  * The e2e tests cover predictive (single and grid) and the switch to adaptive.
* Before `4fbc6ce`, grid `predictive` was unavailable: `configs/networks/grid.yaml` pinned
  `random_forest_grid_v1`, which git holds without weights. It is now unpinned (newest grid model,
  as on the single intersection).

**Key commits.**
* evidence ledger, paired statistics, safety audit and held-out guard (2026-10-16; this commit's
  hash is filled in at the next commit);
* `e95b730` sumo-gui display (real-world scheme, zoomed on the junctions);
* `7b53681` held-out scope reduced to W01–W05 before any label existed;
* `ec1cb87` API access control;
* `d931b49` CI (GitHub Actions), pinned versions, tests independent of trained models;
* `d63b16a` held-out validation set-up (frozen windows, blind labeller, window scorer);
* `78d9131` final audit corrections to the docs;
* `4fbc6ce` close milestone 4, grid forecaster unpinned, Experiments default, final handoff;
* `ac264c5` `--start-frame`, cam_5 frames 6900–9900;
* `47edf13` multi-agent RL;
* `71aaa80` LSTM / GRU;
* `61060c4` nested-box suppression;
* `9a4a385` cam_5 dawn / rain;
* `c63c266` cam_7;
* `2c6711c` real cam_5 results;
* `b576bb1` … `7330841` the cam_5 counting fixes;
* `80d8df9` milestone 6.

**Kept out of git on purpose (local only).**
* `models/prediction/random_forest_v2`, `random_forest_v3` (single) and `random_forest_grid_v2`,
  `lstm_grid_v1` (grid):
  * these are local retrains, and by convention (J.1) retrained version folders are not committed;
  * their weights are 0.04–154 MB;
  * `random_forest_grid_v2` and `lstm_grid_v1` are the forecasters in `docs/experiments.md`
    §5.5 / §5.6;
  * regenerate them with `scripts/generate_history.py` + `python -m src.prediction.train
    [--network grid]`.
* SQLite histories (`datasets/traffic*.db`).
* Per-run experiment folders (`experiments/**/runs/`, `experiments/vision/`).
* AIC21 data and videos.
* YOLO weights.

**Evidence ledger and paired statistics (2026-10-16).**
* `docs/evidence.md` traces every documented number to its source run and says what may and may not
  be claimed.
* `python scripts/paired_stats.py` recomputes the documented comparisons from the committed
  `runs.csv` files. It reproduces all 449 documented values, and adds 95 % paired intervals,
  Wilcoxon / sign tests and verdicts against a ±2 % practical margin. Comparisons and documented
  values: `configs/analysis/paired_comparisons.yaml`.
* Headline: sensing beats fixed time (established). Predictive vs adaptive is **not established**:
  single −2.1 %, CI −4.9 … +0.6 %; grid ±0.4 %.
* Found on 2026-10-16:
  * scenario runs start at Thursday 00:00, so predictive results in scenarios are confounded;
  * the test week has been reused by 5 runs;
  * cloud and local grid runs differ by 0.4 % on the same seeds.
* Corrected: −2.2 % → −2.1 %, 76 → 77 unassigned, "25–35 %" → "20–35 %", wording that overstated
  results (ledger §8).
* **Next: the confirmation on fresh days**, pre-registered in `docs/preregistration.md`:
  * control (A4): 28 single + 14 grid days, plus two demand-stress levels;
  * forecasting (A5): the same fresh days, inference only;
  * the analysis is in `configs/analysis/confirmation.yaml`;
  * the four helper pieces of its §8 now exist:
    * `--demand-scale` in `scripts/evaluate_days.py`;
    * `scripts/merge_day_runs.py`;
    * `scripts/evaluate_forecasters.py` (inference only, leakage checks);
    * `scripts/run_confirmation.py` with `notebooks/confirmation_colab.ipynb`;
  * the runs go on Colab (CPU runtime), from a `git bundle` and the model folders on Drive;
  * `python scripts/run_confirmation.py plan` lists every command without running anything.

**Next step: held-out counting validation** (`docs/vision.md` §6.8), research only.
* Done: 10 one-minute windows frozen; blind labelling tool `scripts/label_counts.py`; window scorer
  (`evaluate_counting.py --windows`); `events.csv` with both time stamps; `--device` for Colab.
* Scope reduced before any label existed: **W01–W05 only** (`configs/heldout/aicity21_cam_5_windows_W01-W05.yaml`); W06–W10 stay reserved.
* To do: label W01–W05 by hand (W03 twice if a second person is available), check agreement, freeze the labels, then **one** run
  over frames 9901–17 999 and score it both ways (`last_seen`; `roi_exit` without motorcycles).
* Guarded since 2026-10-16: the pipeline refuses cam_5 frames 9901–17 999 before decoding them
  (`configs/heldout/guard.yaml`, `src/vision/heldout_guard.py`). For the one run:
  * add the frozen labels' sha256 as a release (`until_frame` 14 202) and commit it first;
  * then run `process_video.py --start-frame 9901 --max-seconds 430 --heldout-labels <labels>`.
* No held-out results exist yet.

**Optional work left.**
* Vision:
  * cam_5 frames 9901–17 999 are the **held-out test** (windows frozen in `configs/heldout/aicity21_cam_5_windows.yaml`): never process, view or tune on them except through the protocol of `docs/vision.md` §6.8, after the labels are frozen;
  * a per-camera matching tolerance, then a cam_7 re-trace;
  * one line per lane;
  * a cam_4 config;
  * re-identification.
* RL: MARL with several seeds, a neighbour reward or communication.
* Repository: commit signing; a `main` branch / PR.
* API: user accounts / roles, rate limiting and HTTPS are not in place (a single shared token only;
  `docs/api.md`, "Access control").

---

## A. Project objective

An AI traffic-light system that learns historical traffic patterns, predicts congestion and adjusts
signal timing **proactively**, always under hard safety constraints (minimum green, yellow,
all-red, maximum green) and fairness rules. It is developed and evaluated in **SUMO** with
synthetic demand; a vision pipeline turns recorded intersection video into the same traffic-state
representation; emergency vehicles get a safe green corridor. The full specification is
`PROJECT_SPEC.md` (§0 is the implementation status table).

## B. Architecture

```text
 SUMO (TraCI / libsumo)          recorded video (AI City)                 emergency vehicles
 src/simulation/                 src/vision/                              (SUMO now; camera = future)
   traci_adapter, session          VideoReader → YOLO (detector.py)         emergency_source.py
          │                          → ByteTrack (tracker.py)                     │
          │                          → ZoneMapper (lane_mapper.py)                │
          ▼                          → MovementCounter (aicity.py)                ▼
   TrafficState (src/traffic/state.py) ◄──── same object, source=CAMERA   EmergencyVehicleObservation
          │                                                                       │
          ├─► MinuteAggregator → SQLite history (src/database)                    │
          ├─► forecasting (src/prediction: features, train, inference)            │
          ▼                                                                       ▼
   controller.decide(state, prediction)                         EmergencyPriorityManager.update()
   fixed · fixed_tuned (Webster) · fixed_coordinated ·                            │
   adaptive · predictive · rl · rl_pred  ── ControlDecision ──► manager.arbitrate()
                                                                         │
                                                                         ▼
                                   SafetyLayer.update()  (src/control/safety.py, authoritative)
                                                                         │
                                         TraciAdapter.apply_signal() ─► SUMO   (video: ShadowSignal, advisory only)
          │
          ├─► metrics / evaluation (src/evaluation) → experiments/
          └─► FastAPI backend (backend/app) → Next.js dashboard (frontend/)
```

Module map:

| Path | Role |
|---|---|
| `src/config.py`, `configs/default.yaml` | All parameters (dataclasses); env overrides only for SUMO, signal timings, log level (`ENV_OVERRIDES`). |
| `src/traffic/` | `TrafficState`, `DirectionState`, `SignalPhase`, minute aggregation, features, alerts, metrics. |
| `src/simulation/` | SUMO client / TraCI adapter, `SimulationSession` (one or many junctions), demand and route generation, history generation, `scenario_runner` (CLI), emergency source. |
| `src/control/` | Controllers (`fixed`, `webster`, `coordination`, `adaptive`, `predictive`, `rl/`), `safety.py`, `explain.py` (decision reasons). |
| `src/prediction/` | Feature building, training (`python -m src.prediction.train`), model registry, inference with fallback. |
| `src/emergency/` | `models.py`, `manager.py` (milestone 6). |
| `src/evaluation/` | Metrics, emergency metrics, reports. |
| `src/database/` | SQLAlchemy models + repository (SQLite under `datasets/`). |
| `src/vision/` | Milestone 4 (see "Vision status in detail"). |
| `backend/app/` | FastAPI: REST + WebSocket live runs (`services/live.py`), emergency endpoints. |
| `frontend/` | Next.js 16 + Recharts dashboard, Playwright e2e. |
| `scripts/` | `build_network.py`, `generate_scenarios.py`, `generate_history.py`, `compare_controllers.py`, `evaluate_days.py`, `evaluate_emergency.py`, `process_video.py`, `evaluate_counting.py`. |
| `sumo/` | Networks (single intersection `I01`, 2×2 grid `A B C D`), route files, sumocfgs (committed). |

## C. Implemented features

* Single intersection and 2×2 grid in SUMO; scenarios (normal, peaks, abnormal, incidents,
  severe congestion, grid scenarios, 9 emergency scenarios).
* Controllers: fixed, Webster-tuned fixed, coordinated fixed (green wave), adaptive, predictive
  (forecast-driven), PPO `rl` and `rl_pred` (prediction in the observation), all behind the
  `SafetyLayer`; explanations of every decision.
* Synthetic multi-week history in SQLite; forecasting (historical average, random forest; grid
  models with neighbour features + ablation); day-level evaluation on a held-out test week.
* Dashboard + API: live runs, network view, alerts, history, emergency panel / dispatch.
* Vision pipeline (recorded video → `TrafficState`), AI City Track 1 counting and scoring, shadow
  mode.
* Emergency vehicle priority and green corridors (see "Emergency vehicle priority" below).

## D. Completed milestones (from `PROJECT_SPEC.md` §0)

| Milestone | Status |
|---|---|
| 1 SUMO + TraCI + `TrafficState` + fixed/adaptive + safety + metrics | COMPLETE |
| 2 Webster baseline + synthetic history + prediction + predictive controller | COMPLETE |
| 3 PPO `rl` / `rl_pred` + comparison | COMPLETE |
| 4 YOLO + ByteTrack → zones → `TrafficState` from video | **COMPLETE, with limitations**: accuracy only on the labelled 1-minute cam_5 sample (82 of 96 counted, error 24 = 25.0 %, RMSE 0.59); unlabelled cam_5 (5 more daytime minutes, dawn, rain) and cam_7 (5 min) checked for plausibility only; misses at the east signal pole and in the far north queue |
| 5 Dashboard + API; 2×2 grid with coordination and neighbour features | COMPLETE: LSTM/GRU (ties the random forest; `docs/ai.md` §10) and multi-agent RL (`marl`, +3.4 % wait vs adaptive; `docs/rl.md` §7) done |
| 6 Emergency priority & green corridor | COMPLETE in simulation |

## E. Current milestone

None: all six milestones are complete (see "Final status"). Milestone 4 was closed with its
documented limitations after the cam_5 sample (scored), cam_7's first 5 minutes, cam_5 dawn / rain
and cam_5 frames 6900–9900 (plausibility only; `docs/vision.md` §6). What remains is optional
(section Q).

## F. Exact last completed task

The local session fixed the vision pipeline on the real cam_5 sample, one tested change at a time,
each scored against the 96-vehicle ground truth, then documented the results:

| Commit | Change |
|---|---|
| `b576bb1` | `assign_movement`: the movement line must lie **along** the track in the direction of travel (was: distance of the track's ends to the line). 28 → 78 counted. |
| `7bf6d69` | `retrace_movements` + `scripts/trace_movement_lines.py`; cam_5 movement lines re-traced from frames 900–6900 of `cam_5.mp4` (no ground truth). 78 → 82 counted, error 32 → 24. |
| `a241907` | `vision_overrides` + `process_video.py --model / --frame-stride`; yolo11n vs yolo11s, stride 1 vs 2 compared (defaults unchanged). |
| `daf436c` | cam_5 north stop line moved to the zone's downstream edge (north throughput 0 → 13); config test that each stop line faces its leg's traffic. |
| `7330841` | `ZoneMapper` counts arrivals / crossings once per tracker id (ByteTrack re-emits lost ids); east arrivals 22 → 7. |
| `2c6711c` | Real results in `docs/vision.md` §6, PROJECT_SPEC §0, README, this handoff. |
| `c63c266` | cam_7 evaluation (first 5 min, no ground truth) in `docs/vision.md` §6.4; no code or config change. |
| `9a4a385` | cam_5 dawn / rain evaluated (no ground truth, §6.5); dawn `start_time` from its on-screen overlay, rain's time marked unknown. |
| `61060c4` | `suppress_nested` in `tracker.py` (setting `vision.nested_box_suppression: 0.9`): a tracked box ≥ 90 % inside another is not passed on. cam_5 sample unchanged (82 / error 24, `counts.txt` identical), unassigned 23 → 21; east-zone inflation reduced only partly (§6.6). |
| `71aaa80` | LSTM / GRU forecasters (`src/prediction/models/lstm.py`, `seq_*` history columns, candidates when PyTorch is installed). Single: random forest stays selected (val 0.779 vs LSTM 0.794 / GRU 0.795). Grid: LSTM selected (`lstm_grid_v1`, val 0.748 vs RF 0.754) but final test skill equal (0.7490 vs 0.7494). Closed loop on the grid test week: −0.7 % wait for LSTM vs RF, within noise (`docs/experiments.md` §5.5). |
| `47edf13` | Multi-agent RL: `src/control/rl/grid_environment.py` (4 simulations × 4 junction agents in one VecEnv), `AlignedDecisionSchedule` + "may act now" flag, `marl` controller (one `RLController` per junction around one shared policy), `train --variant ppo_grid`; policy `models/rl/ppo_grid_v1` (1.2M junction steps, 50 min). Grid test week: +3.4 % wait vs adaptive (1/7 days lower), Jain 0.994 (highest; not distinguishable from adaptive, `docs/evidence.md`) (`docs/rl.md` §7, `docs/experiments.md` §5.6). |
| `ac264c5` | `--start-frame` on `process_video.py` (frames before it decoded and dropped, not seeked; times stay the video's; the shadow signal starts there). cam_5 frames 6900–9900 (5 min, never used before, no ground truth): 300 counted, 25 % unassigned (sample 20 %), 60 / min (per minute 45–80), same movement pattern, east-zone arrivals 2.5× the east-leg counts; failure cases: east pole, far north queue (`docs/vision.md` §6.7). cam_5 sample unchanged (82 / error 24, `counts.txt` byte-identical). |
| `4fbc6ce` | Milestone 4 closed as complete with limitations; `configs/networks/grid.yaml` no longer pins `random_forest_grid_v1` (no weights in git), so grid `predictive` works with the newest grid model; the Experiments page opens on the newest run that compares controllers; e2e checks `marl` is unavailable on the single intersection; final status section. Frontend lint / build OK, 5 of 5 Playwright passed. |
| `78d9131` | Audit corrections to the handoff, spec, README and vision docs (hashes for placeholders, Playwright account, measured vision speed 4.4–12.2 frames/s, simplified-measure caveat). |
| `d63b16a` | Held-out validation set-up for cam_5 (`docs/vision.md` §6.8): 10 frozen one-minute windows, `events.csv` with both time stamps, `evaluate_counting.py --windows`, blind labeller `scripts/label_counts.py`, `--device`. No held-out labels or results yet. |
| `d931b49` | CI: `.github/workflows/ci.yml` (Python tests with the pip SUMO, dashboard lint / build / production audit), `requirements-lock.txt`, `tests/conftest.py::save_tiny_forecaster` (two tests needed the git-ignored trained models). Clean clone: 260 passed, 27 skipped. |

## G. Exact point where work stopped

All work above is committed and pushed; the working tree is clean apart from the four untracked
local forecaster folders `models/prediction/random_forest_v2`, `random_forest_v3`,
`random_forest_grid_v2` and `lstm_grid_v1` (kept local on purpose; see J.1 and "Final status"). The real results are in `docs/vision.md` §6. cam_7
(first 5 minutes) has been run and judged for plausibility only (§6.4): its config was kept as
digitised, because re-tracing its lines failed. cam_5 dawn and rain (5 minutes each) have been run
and judged the same way (§6.5). Nested duplicate boxes are now suppressed after tracking (§6.6).
Frames 6900–9900 of cam_5 full have been run with the new `--start-frame` option and judged the
same way (§6.7); frames 9901–17 999 have not been processed: they are reserved as the held-out test (`docs/vision.md` §6.8). There are still **no ground-truth results for anything but the 1-minute cam_5
sample; do not report any**.

## H. Not implemented yet

* Held-out labels for cam_5 frames 9901–17 999 (§6.8, set up, not labelled). Evaluation of the rest of the unlabelled videos: cam_7 beyond
  its first 5 minutes, cam_7 dawn / rain (no configs).
* A per-camera matching tolerance (75 px is set for cam_5's scale; on cam_7 it is too loose, so
  re-tracing drifts), and video stabilisation (cam_7 sways by ≈ 16 px).
* `aicity21_cam_4` config (cam_4 identified as signalised, not configured).
* More than one line per movement (wide multi-lane entries such as cam_5 m11), re-identification
  across tracker id switches, truck handling (fine-tuning / class rules), tracking at frame stride 2.
* Env overrides for the vision model or stride (the CLI options exist on `process_video.py` only).
* Fisheye undistortion; camera calibration; lane-level detection.
* Multi-agent RL extensions: neighbour reward, communication, several training seeds, a full validation week.
* Emergency-aware RL; emergency-vehicle detection from video; GPS / V2X input; hardware.
* Applying SUMO-trained forecasters to camera data beyond a labelled domain-shift illustration.

## I. Known limitations

* All control results are SUMO simulations with synthetic demand. The vision counts are real
  video, but only one labelled minute exists, so it is both the development and the test clip.
* Vision: COCO-pretrained `yolo11n` without fine-tuning (close-up trucks labelled "car", some
  close-up and far vehicles missed); hand-drawn zones, one ground scale per camera (speeds
  approximate, worse on fisheye); queues inferred from tracked stopped vehicles; the real signal
  state in a video is not observed (shadow controller is advisory); CPU speed 4.4–12.2 processed frames/s for `yolo11n` + ByteTrack on the real 1280×960 cam_5 video (i5-1135G7, 4 cores, CPU), depending on machine load, sometimes above the video's 10 fps; `yolo11s` 2.7–3.2.
* cam_5 movement lines are re-traced from tracked vehicles (seeded by the screenshot arrows); m10
  keeps its arrow (one vehicle in the tracing window). cam_7 lines are screenshot arrows only: they
match the real frame, but re-tracing them failed (§6.4). On cam_7 the approach measurements
disagree with the movement counts (south zone arrivals 243 against 105 vehicles counted in 5
minutes): occlusion by trees and id switches.
* Counting score is our simplified measure (per movement/class count error, segment RMSE), not the
  official AI City score.
* Emergency: perfect vehicle knowledge from SUMO; one 15 s switch lead for all traffic levels; two
  phase groups only; conflicting vehicles at the same junction: one waits.

## J. Known bugs / issues / risks

1. **Fresh clone has no trained forecast models or SQLite histories** (`models/**/*.joblib` and
   `datasets/traffic*.db*` are git-ignored). Verified locally: `scripts/generate_history.py` +
   `python -m src.prediction.train` (history ≈ 15 min single, ≈ 17 min grid on a 4-core laptop) fix
   it. Training saves a **new version folder** (`random_forest_v2`, `random_forest_grid_v2`) whose
   `metadata.json` / `report.md` are not git-ignored: do not commit them (the latest version is used
   automatically, on the grid too since `configs/networks/grid.yaml` no longer pins
   `random_forest_grid_v1`, whose committed folder has no weights). RL `model.zip` files **are**
   committed.
2. (Resolved) The cam_5 sample has exactly 600 frames; `test_aicity21_data.py` is correct and runs
   when the files are present.
3. The sample CSV uses `video_clip_id` **10**; in `list_video_id.txt` id 10 is `cam_4_rain`. The
   sample config therefore sets `video_id: 10` only to match its own CSV. Full cam_5 is id 11.
4. Counting timestamps: `MovementCounter` stamps a vehicle with the frame its track ends; the
   ground truth uses the frame the vehicle leaves the ROI. Totals are unaffected, segment RMSE may
   shift slightly.
5. Approach names (north/east/south/west) in the AIC21 configs follow the **image**, not the
   compass (the dataset gives no orientation).
6. The cam_5 sample video has the official counts burned into the picture; it is the organisers'
   ground-truth visualisation, not a clean clip.
7. ByteTrack id switches (e.g. one east vehicle behind the signal pole gets 7 ids) still inflate
   approach arrivals; only re-identification would fix that.
8. One full-suite run early in the local session had 1 failure that was not captured; all later
   runs passed. Probably a timing-sensitive test; not confirmed.
9. Emergency results worth remembering: experiment D (police, congestion) still stops in 3/5
   seeds; F (conflict) one vehicle waits by design; I (evening peak) normal-traffic wait +7.6 %,
   worse in all 5 seeds; RL experiment E queue recovery ~269 s.

## K. Tests and results

Last full run, locally (Windows 11, Python 3.12.10, system SUMO 1.27.1 plus `eclipse-sumo` /
`libsumo` 1.28.0 wheels in `.venv`, ultralytics 8.4.174, torch 2.14.1 CPU, trained models present,
AIC21 files present): **345 passed, 0 skipped** (2026-10-16: 344 in one run, plus the cam_5 sample
counting test run on its own: 82 / 96, error 24, `counts.txt` unchanged). With the AIC21 files missing, the data tests skip.
Frontend (local, 2026-10-10): `npm run lint` and `npm run build` exit 0; 5 of 5 Playwright tests
passed (see "Final status"; Chromium via `CHROMIUM_PATH` where `npx playwright install` stalls).

| Location | Content |
|---|---|
| `tests/unit/` | config (incl. vision overrides), state, safety, controllers, Webster, coordination, demand, features, prediction, predictive, RL observation, repository, aggregation, alerts/explain, signal states, emergency manager, vision (geometry, cameras incl. AIC21 configs, `extends` and stop-line direction, zone mapping incl. re-emitted ids, AI City files, along-track assignment, line re-tracing, counting, accuracy). |
| `tests/integration/` | TraCI adapter; synthetic video through the vision pipeline (`vision` marker); AIC21 data tests (skipped without the files). |
| `tests/simulation/` | End-to-end SUMO runs, RL, emergency in SUMO (all controllers). |
| `backend/tests/` | API incl. live runs, emergency endpoints and access control. |
| `frontend/e2e/` | Playwright smoke tests (dashboard, network, emergency). |

Markers (auto-skip when the dependency is missing): `sumo`, `rl`, `vision`.

**CI** (`.github/workflows/ci.yml`, GitHub Actions, every push to `feature/ai-traffic-prediction` and every
pull request):
* Python job, Ubuntu, Python 3.12: `pip install -r requirements-dev.txt -c requirements-lock.txt` (SUMO from
  the `eclipse-sumo` / `libsumo` 1.28 wheels; no RL / vision extras, no trained models, histories or AIC21
  data), then `pytest -q -rs`. RL, vision, AIC21-data and torch tests skip there.
* Dashboard job, Node 24: `npm ci`, lint, build, `npm audit --omit=dev --audit-level=high`.
* Not in CI: Playwright e2e (needs trained models and history databases) and the RL / vision tests:
  run them locally.
* Checked before the first push on a clean clone with a fresh venv of only the dev requirements and the
  pip SUMO (local Windows, system SUMO hidden): 260 passed, 27 skipped, 0 failed. That run found two tests that silently
  needed the git-ignored trained models (they ran the predictive controller): they now use a small synthetic
  forecaster saved by `tests/conftest.py::save_tiny_forecaster`.
* `requirements-lock.txt` is the `pip freeze` of the local `.venv` (Windows, Python 3.12.10) as a
  constraints file.
* npm audit: 5 high findings, all one chain in the lint toolchain (`braces` GHSA-vfj7-8cjw-p6xm via
  `micromatch` / `fast-glob` / `eslint-config-next`, a dev dependency). `braces` 3.0.3 is the latest release
  and npm's only offer is a major downgrade of `eslint-config-next` (incompatible with Next 16), so nothing
  was changed. Production dependencies: 0 vulnerabilities.

## L. Git

* Branch: `feature/ai-traffic-prediction` (pushed to `origin`; renamed on GitHub from
  `claude/new-session-y8zqjh`; to update an old local clone: `git branch -m <old>
  feature/ai-traffic-prediction`, `git fetch origin`, `git branch -u
  origin/feature/ai-traffic-prediction`). No pull request.
* Authorship: from `b576bb1` on, commits are authored as `bellilihamza <bellilihamza952@gmail.com>`
  (repo-local git config) without a Claude co-author line. They are not signed, so GitHub does not
  show "Verified" (the cloud session's commits were SSH-signed by its environment).
* Latest commits:

```text
d931b49 CI: GitHub Actions tests and dashboard build; pinned versions; tests no longer need trained models
d63b16a Vision: held-out validation set-up for cam_5 (frozen windows, blind labeller, window scorer)
78d9131 docs: final audit corrections to the handoff, spec, README and vision docs
4fbc6ce Close milestone 4 with limitations; grid forecaster unpinned; final handoff
ac264c5 Vision: --start-frame; cam_5 frames 6900-9900 evaluated (no ground truth)
47edf13 feat(rl): complete multi-agent grid controller evaluation (milestone 5)
71aaa80 Prediction: LSTM / GRU forecasters (milestone 5)
61060c4 Vision: suppress nested duplicate boxes after tracking
9a4a385 Vision: cam_5 dawn / rain evaluation; dawn start time from its overlay
c63c266 Vision docs: cam_7 evaluation (first 5 minutes, no ground truth)
2c6711c Vision docs: real cam_5 results, method, failure cases; handoff update
7330841 Vision: count zone arrivals and crossings once per tracker id
daf436c Vision: cam_5 north stop line on the zone's downstream edge
a241907 Vision: --model and --frame-stride options for process_video.py
7bf6d69 Vision: re-trace cam_5 movement lines from tracked vehicles
b576bb1 Vision: assign AI City movements by arrow-along-track matching
7fedb9e docs: add project continuation handoff
2b14015 Vision: AIC21 Track 1 cam_5 / cam_7 configs digitised from the official screenshots
ae659a2 Vision: AIC21 Track 1 inputs (inline movement polylines, CSV ground truth)
80d8df9 Milestone 6 documentation: PROJECT_SPEC status, emergency design and results
```

## M. Files created / modified recently

* Second confirmation results (2026-10-18/19; Colab, code `07e4594`):
  * `experiments/confirmation2/` (new): merged `runs.csv` per set, `analysis/20261018T221332Z/` (`verdicts.md`,
    `paired/`, `safety/`), manifests. 49 of 49 day-runs, 0 failed; paired table reproduced locally (9 × 10⁻¹⁶);
  * **claim not confirmed**: surge vs adaptive Q1 −0.0 % (CI −2.2 … +2.1), Q2 +0.5 % (CI −2.8 … +3.7);
  * the confirmed controller `0.25@baseline` repeated its gain (R: −3.7 %, CI −5.3 … −2.0); its
    worst-direction cost stays (single +2.8 %, inconclusive; grid +12.4 %);
  * `docs/evidence.md` §8b and §9, `docs/experiments.md` §7.3, README, `docs/preregistration2.md` Deviations;
  * `scripts/run_confirmation.py` `manifest(prereg_commit=…)`: confirmation-2 manifests had recorded
    confirmation 1's commit (label only); tuning now records none. Tests added.
* Second confirmation set-up (2026-10-18): `docs/preregistration2.md` and `configs/analysis/confirmation2.yaml`
  (frozen at `c3e1976`), `scripts/run_confirmation2.py`, `notebooks/confirmation2_colab.ipynb`,
  `tests/unit/test_run_confirmation2.py` (new). Surge vs adaptive on 28 fresh single days (Q1 wait, Q2 worst
  direction, both must pass), ×1.5 and grid as secondary / exploratory.
* I4 tuning results (2026-10-18; Colab, code `d491cd9`):
  * `experiments/tuning/` (new): selections, per-day runs, training records, manifests; no models.
    Recomputed locally: identical;
  * `docs/experiments.md` §7.2;
  * single winner `0.25@i1_surge` (−2.1 % wait, −3.0 % worst direction vs adaptive, validation week); grid: none.
* I4 tuning set-up (2026-10-17; plan `docs/experiments.md` §7.1, fixed before any variant ran):
  * `src/prediction/train.py --fit-on train`; `scripts/evaluate_days.py --configs WEIGHT@VARIANT`;
    3 more variants in `configs/controllers/predictive_variants.yaml`;
  * `src/evaluation/tuning.py` (selection rule), `scripts/run_tuning.py`, `notebooks/tuning_colab.ipynb` (new);
  * tests: `tests/unit/test_train_fit_on.py`, `test_tuning.py`, `test_run_tuning.py` (new), `test_predictive_variants.py`.
* Pre-registered confirmation results (2026-10-17; Colab, code `22c9c55`):
  * `experiments/confirmation/` (new): merged `runs.csv` and `manifest.json` per set, `analysis/20261017T111647Z/`
    (paired, safety, forecast-single, forecast-grid), `manifests/`, `setup.json`. No databases, logs or models;
  * `docs/evidence.md` §8a and §9, `docs/preregistration.md` Deviations, `README.md`, `docs/experiments.md` §3.3;
  * `scripts/run_confirmation.py`: `require_models` before check / pilot / control / analyse; `analyse` creates
    `datasets/`. `notebooks/confirmation_colab.ipynb`: what to re-run after a runtime reset. Tests in
    `tests/unit/test_run_confirmation.py`.
* Predictive controller variants I1–I3 (2026-10-17; optional, all off by default, **not yet simulated**;
  `docs/experiments.md` §7):
  * `src/config.py` (`PredictiveControllerConfig`: `anticipation`, `surge_window_s`, `apply_to`, `cap_ratio`,
    `anticipation_max_wait_s`, validated), `configs/default.yaml` (the same keys, off);
  * `src/control/adaptive.py` (`anticipate` hook, behaviour unchanged), `src/control/predictive.py` (I1–I3);
  * `configs/controllers/predictive_variants.yaml` (new: `baseline`, `i1_surge`, `i2_waiting_only`, `i2_cap`,
    `i3_guard`), `scripts/evaluate_days.py` (`--variants`, `--variants-file`; labels `…@<variant>`, exact
    settings in `config.json`);
  * `tests/unit/test_predictive_variants.py` (new; with the defaults, decisions and logged reasons equal the
    original controller's on 1 152 state / forecast pairs for each of 6 weight / warm-up settings).
  * Tests run: `tests/unit` (no SUMO simulation was run for this change).
* Confirmation tooling (2026-10-16, after the pre-registration `80a571b`; no controller, model, metric
  or analysis changed):
  * `src/simulation/demand.py` (`scaled_demand_config`), `src/simulation/history.py`
    (`prepare_any_day(demand_config=)`), `scripts/evaluate_days.py` (`--demand-scale`, `demand_scale` column);
  * `scripts/merge_day_runs.py` (new);
  * `src/prediction/fresh_eval.py` and `scripts/evaluate_forecasters.py` (new);
  * `scripts/run_confirmation.py` and `notebooks/confirmation_colab.ipynb` (new);
  * `src/evaluation/safety_audit.py`: `runs.csv` found at any depth, so the pre-registered
    `--experiments experiments/confirmation` works;
  * tests: `tests/unit/test_demand.py`, `tests/unit/test_merge_day_runs.py`, `tests/unit/test_fresh_eval.py`,
    `tests/unit/test_run_confirmation.py`.
* Evidence ledger and paired statistics (2026-10-16): `docs/evidence.md` (new),
  `src/evaluation/paired.py` (new), `scripts/paired_stats.py` (new),
  `configs/analysis/paired_comparisons.yaml` (new), `tests/unit/test_paired_stats.py` (new),
  `requirements.txt` (`scipy` declared), corrections in `docs/{experiments,ai,rl,vision}.md`,
  `README.md`, `PROJECT_SPEC.md`, this file.
* Safety audit (2026-10-16): `src/evaluation/safety_audit.py`, `scripts/audit_safety.py`,
  `tests/unit/test_safety_audit.py` (new); safety counters `teleports`, `colliding_vehicles`, `emergency_stops`
  (`src/simulation/session.py`, `scenario_runner.py`) and `p95_waiting_time` (`src/evaluation/metrics.py`), written to
  `runs.csv` by `scripts/evaluate_days.py`; tests in `tests/unit/test_evaluation.py`,
  `tests/simulation/test_end_to_end.py`; results in `docs/evidence.md` §6a.
* Held-out guard (2026-10-16): `configs/heldout/guard.yaml`, `src/vision/heldout_guard.py`,
  `tests/unit/test_heldout_guard.py` (new); `src/errors.py` (`HeldOutAccessError`); `src/vision/video_processor.py`
  (`VideoReader.frames(start, stop)`, the guard, `stop_frame`, the source stops at `max_seconds`);
  `scripts/process_video.py` (`--heldout-labels`, refusal before any output); `scripts/trace_movement_lines.py`
  and `src/vision/labelling.py` (bounded reads; the labeller is exempt); `tests/integration/test_vision_video.py`;
  `docs/vision.md` §5, §6.8, §7.
* sumo-gui display (`e95b730`): `src/simulation/gui_view.py` (new), `sumo/gui/view.xml` (new),
  `src/simulation/session.py` (GUI runs only), `tests/unit/test_gui_view.py` (new), `README.md`, this file.
* API access control (`ec1cb87`): `backend/app/security.py` (new), `backend/app/main.py`, `backend/app/api/routes.py`,
  `src/config.py` / `configs/default.yaml` (`dashboard.api_token_env`, `protect_reads`), `backend/tests/test_auth.py`
  (new), `backend/tests/test_api.py` (local test client), `frontend/lib/api.ts`, `frontend/lib/useLiveFeed.ts`,
  `frontend/components/ApiTokenControl.tsx` (new), `frontend/app/layout.tsx`, `docs/api.md`, `README.md`, this file.
* CI and reproducibility (`d931b49`): `.github/workflows/ci.yml` (new), `requirements-lock.txt` (new),
  `tests/conftest.py` (`save_tiny_forecaster`), `tests/simulation/test_emergency_sumo.py` and
  `backend/tests/test_api.py` (predictive runs use it), `README.md`, `docs/setup.md`, this file.
* Held-out validation set-up (`d63b16a`): `src/vision/heldout.py` (new), `src/vision/labelling.py` (new),
  `scripts/label_counts.py` (new), `configs/heldout/aicity21_cam_5_windows.yaml` (new, frozen),
  `src/vision/aicity.py` (ROI-exit frame, unassigned tracks, `write_events`), `scripts/process_video.py`
  (`events.csv`, `--device`), `scripts/evaluate_counting.py` (`--windows`), `src/config.py` (`device`
  override), `tests/unit/test_heldout.py`, `tests/integration/test_labelling_tool.py`, `tests/unit/test_config.py`,
  `docs/vision.md` §5 / §6.8, this file.
* `4fbc6ce`: `configs/networks/grid.yaml` (`prediction_model: null`),
  `frontend/components/ExperimentsView.tsx` (default run), `frontend/e2e/smoke.spec.ts`, `docs/ai.md`,
  `PROJECT_SPEC.md`, `README.md`, this file.
* `47edf13` (multi-agent RL): `src/control/rl/grid_environment.py` (new), `src/control/rl/{agent,observation,train}.py`,
  `src/simulation/scenario_runner.py`, `src/config.py`, `configs/default.yaml`, backend `routes.py` / `schemas`,
  `backend/tests/test_api.py`, `tests/simulation/test_rl.py`, `tests/unit/test_rl_observation.py`,
  `models/rl/ppo_grid_v1/`, `experiments/day_evaluation/20261010-014635-grid-test/` (summaries),
  `docs/{rl,experiments,architecture}.md`, `PROJECT_SPEC.md`, `README.md`, this file.
* `71aaa80` (LSTM / GRU): `src/prediction/models/lstm.py` (new), `src/prediction/{features,inference,train}.py`,
  `src/prediction/models/baseline.py`, `tests/unit/test_prediction.py`,
  `experiments/day_evaluation/20261009-221003-grid-test/` (summaries), `docs/{ai,experiments}.md`,
  `PROJECT_SPEC.md`, `README.md`, this file.
* `ac264c5` `--start-frame`: `src/vision/video_processor.py` (`VideoReader.frames(start)`,
  `ShadowSignal.reset(start_time)`, `VideoTrafficSource(start_frame=)`), `scripts/process_video.py`,
  `tests/integration/test_vision_video.py`, `docs/vision.md` §5 / §6.7, `PROJECT_SPEC.md`, `README.md`,
  this file.
* Local session (b576bb1 → 2c6711c): `src/vision/aicity.py` (`assign_movement`, `_project`,
  `retrace_movements`), `src/vision/lane_mapper.py` (re-emitted ids), `src/config.py`
  (`vision_overrides`), `scripts/process_video.py` (`--model`, `--frame-stride`),
  `scripts/trace_movement_lines.py` (new), `configs/cameras/aicity21_cam_5.yaml` (re-traced lines,
  north stop line), `configs/cameras/aicity21_cam_5_sample.yaml` (comment),
  `tests/unit/test_vision.py`, `tests/unit/test_config.py`, `docs/vision.md`, `PROJECT_SPEC.md`,
  `README.md`, this file.
* Vision (69967a8 → 2b14015): `src/vision/*` (all), `src/config.py` (`VisionConfig`),
  `src/errors.py` (`VisionModelUnavailableError`, `VideoReadError`), `configs/default.yaml`
  (`vision:`), `configs/cameras/*`, `scripts/process_video.py`, `scripts/evaluate_counting.py`,
  `requirements-vision.txt`, `tests/unit/test_vision.py`, `tests/integration/test_vision_video.py`,
  `tests/integration/test_aicity21_data.py`, `tests/conftest.py`, `docs/vision.md`.
* Emergency (f318834 → 80d8df9): `src/emergency/*`, `src/control/safety.py`,
  `src/control/explain.py`, `src/simulation/{emergency_source,session,scenario_runner,routes,history}.py`,
  `src/evaluation/{emergency,metrics}.py`, `src/database/{models,repository}.py`,
  `scripts/{generate_scenarios,evaluate_emergency}.py`, `configs/{emergency,scenarios,default}.yaml`,
  `sumo/scenarios/emergency/*`, `sumo/configurations/*` (emergency), backend `routes.py`,
  `schemas`, `services/{data,live}.py`, frontend `EmergencyPanel.tsx` and dashboard components,
  `docs/emergency.md`, `docs/experiments.md` §6, `experiments/emergency/20261007-235240/`.

## N. Local dependencies

* **Python 3.11+** (cloud used 3.13), **Git**, **SUMO ≥ 1.20** (cloud: 1.27; on Windows use the
  official installer, which sets `SUMO_HOME`; or `pip install eclipse-sumo libsumo`).
* `requirements.txt`: traci, sumolib, numpy, pandas, PyYAML, scikit-learn, SQLAlchemy, joblib,
  fastapi, uvicorn. `requirements-dev.txt`: + pytest, eclipse-sumo, libsumo, httpx.
* `requirements-rl.txt`: gymnasium, stable-baselines3, torch.
* `requirements-vision.txt`: ultralytics (>=8.3,<9), opencv-python-headless, lap.
* Dashboard: Node.js 20+ (`frontend/`), Playwright for e2e.
* Locally `PYTHONPATH` points at the system SUMO's `tools` (1.27.1), so `traci` / `sumolib` and TraCI / GUI runs
  use SUMO 1.27.1, while headless runs use the `libsumo` 1.28 wheel. CI uses the 1.28 wheels for everything.
* Colab (optional, GPU): clone `-b feature/ai-traffic-prediction`, `mkdir -p datasets/external`, link the
  owner's Drive copy of the dataset as `datasets/external/aicity2021` (link not committed), check the
  sha256 of `cam_5.mp4` and of the local `yolo11n.pt` (`0ebbc80d…644ee1`) first, run with `--device cuda`,
  copy `experiments/vision/<run>` back to Drive. Never edit code in Colab. The held-out run stays local.

## O. Required datasets / files

Everything below lives in **git-ignored** folders. Keep the download's own layout under
`datasets/external/aicity2021/`:

```text
datasets/external/aicity2021/
├── counting_gt_sample/
│   ├── counting_example_cam_5_1min.mp4     ← the only labelled clip (90.7 MB)
│   └── counting_example_cam_5_1min.csv     ← ground truth (96 vehicles)
├── Dataset_A/
│   ├── cam_5.mp4  cam_5_dawn.mp4  cam_5_rain.mp4  cam_7.mp4  (cam_4.mp4 …)
│   ├── list_video_id.txt  datasetA_vid_stats.txt  list_class_id.txt
├── ROIs/cam_5.txt  ROIs/cam_7.txt  (cam_4.txt …)
├── movement_description/cam_N.txt
└── screen_shot_with_roi_and_movement/cam_N.jpg
```

Source: the user's Google Drive folder `AIC21_Track1_Vehicle_Counting` (owner
bellilihamza952@gmail.com; the original `AICity21_Track1_Vehicle_Counting.zip`, 5.4 GB). Unzipping
the zip into `datasets/external/aicity2021/` gives this layout (check that the folder names match
the paths above; if the zip adds a top folder, move its content up or adjust the camera YAMLs).

Useful Drive ids (folder root `11r06W_3KONBzvj0uzCtTFWAo3g42LwJA`): sample mp4
`1I7RUYXF4mouN-mJkJQBTSdpaAiInFa2q`, sample csv `1fM1tONIQQpTt62p7pkXY4rhm0Uy0S0fo`, cam_5
`1t0P7AWEqh--kcCBEi6LnhHP5GWs-ruxR`, cam_5_dawn `1S_MWdHHUm6T2K74dslIfPsVO6R-iqKHO`, cam_5_rain
`1rPHjPHQqx-o09gBc6rV8oolzIcALpfaJ`, cam_7 `19EoNsMc2vNKUVk__52FCbGNGsjLF1Hsj`, cam_4
`1UIAKzX280e2yrvWPRuuTmNRf4HCx44rg`.

The cloud container had recreated `ROIs/cam_5.txt`, `ROIs/cam_7.txt` and the sample CSV by hand;
those copies are **not** in git. Locally, use the files from the download. If the zip is extracted
elsewhere, link it instead of copying 5.8 GB (Windows, no admin rights needed):
`New-Item -ItemType Junction -Path datasets\external\aicity2021 -Target "<...>\AIC21_Track1_Vehicle_Counting"`
(the folder that contains `Dataset_A/`, `ROIs/`, `counting_gt_sample/`).

**DO NOT COMMIT**: MP4 or any video, dataset files (ROIs, CSVs, screenshots, descriptions),
extracted frames, model weights (`*.pt`, `*.joblib`), generated/annotated videos, per-frame outputs
(`states.jsonl`, `counts.txt`), `experiments/vision/` runs, SQLite databases, large experiment
artifacts. `.gitignore` already covers `datasets/external/`, `experiments/vision/`,
`models/vision/*.pt`, `models/**/*.joblib`, `datasets/traffic*.db*`; still run
`git status` before every commit.

---

## Vision status in detail (milestone 4)

Pipeline: recorded video → YOLO (`detector.py`) → ByteTrack (`tracker.py`) → approach zones
(`lane_mapper.py`) → `TrafficState(source=CAMERA)` once per second (`video_processor.py`) →
minute aggregation / shadow controller; in parallel → `MovementCounter` (`aicity.py`) → AI City
counts → `evaluate_counting.py`.

| Module | Content |
|---|---|
| `geometry.py` | `point_in_polygon`, `segments_intersect`, `ground_point` (bottom-centre of a box), `point_polyline_distance`. |
| `camera.py` | `ApproachZone` (polygon, optional 2-point stop line, capacity), `AICityFiles` (roi, movements JSON, inline `movement_lines`, ground_truth, video_id, `movement_approach`), `CameraConfig` (video, intersection_id, start_time, approaches, metres_per_pixel, fps override, data_label), `parse_camera`, `load_camera` (by name in `configs/cameras/` or path; supports `extends:` with deep merge, cycle check). |
| `detector.py` | `load_yolo` (weights into `models/vision/`, raises `VisionModelUnavailableError`), `YoloDetector`, COCO class filtering (car, motorcycle, bus, truck). |
| `tracker.py` | `Track(id, cls, bbox)`, `Tracker` protocol, `YoloTracker` = ultralytics `model.track(persist=True, tracker="bytetrack.yaml")`, output filtered by `suppress_nested` (a box ≥ `nested_box_suppression` = 0.9 inside another is dropped; the less confident of two twins). |
| `lane_mapper.py` | `ZoneMapper`: tracks → per-approach vehicle count, queue (stopped < 5 km/h), stopped vehicles, waiting time, average speed (metres_per_pixel), density (count / capacity), arrivals (first time in a zone), throughput (stop-line crossing, or leaving the zone without a stop line). A track dropped after `lost_track_s` is remembered, so an id that ByteTrack re-emits keeps its arrivals, crossings and waiting time (once per id per zone). |
| `aicity.py` | `load_roi`, `load_movements` (LabelMe JSON), `camera_movements` (inline lines first), `assign_movement` (the line's vertices projected onto the track must advance along it; score = their mean distance, max 75 px), `retrace_movements` (lines re-traced as the median of their member tracks, seeded by the current lines; a line is kept only while its own seed still matches it best), `MovementCounter` (ROI filter, lost after 10 frames, ≥3 points, ≥30 px), class map car/motorcycle → 1, bus/truck → 2, `write_counts`, `read_counts` (submission format and AIC21 CSV with header), `count_accuracy`. |
| `video_processor.py` | `VideoReader` (OpenCV, stride, raises `VideoReadError`), `ShadowSignal` (controller + safety layer, advisory, `signal_observed=false`), `VideoTrafficSource` (states per second, stats, try/finally cleanup). |

Vision settings (`configs/default.yaml: vision`): `model: yolo11n.pt`, `models_dir: models/vision`,
`classes: [car, motorcycle, bus, truck]`, `confidence: 0.3`, `image_size: 640`, `device: cpu`,
`tracker: bytetrack.yaml`, `frame_stride: 1`, `stopped_speed_kmh: 5.0`, `speed_window_s: 1.0`,
`lost_track_s: 1.0`, `nested_box_suppression: 0.9` (`null` = off), `cameras_dir: configs/cameras`.
`process_video.py --model <weights>
--frame-stride N` overrides the model and stride for one run (`src.config.vision_overrides`);
there is no env override.

Model weights: `yolo11n.pt` is downloaded automatically by ultralytics into `models/vision/` on
first use (needs internet to github.com); `models/vision/*.pt` is git-ignored. Offline: download
`yolo11n.pt` / `yolo11s.pt` from the ultralytics assets release and place them in `models/vision/`.

Cameras (`configs/cameras/`):

| Config | Video | id | Notes |
|---|---|---|---|
| `aicity_template.yaml` | placeholder | – | 2020 template; points to `aicity21_cam_5` for the 2021 style. |
| `aicity21_cam_5` | `Dataset_A/cam_5.mp4` (1280×960, 10 fps, 18 000 frames) | 11 | fisheye, four-leg signalised; mpp 0.05; capacity 12 per approach. |
| `aicity21_cam_5_sample` | `counting_gt_sample/counting_example_cam_5_1min.mp4` | 10 | `extends: aicity21_cam_5`; `ground_truth` = sample CSV. |
| `aicity21_cam_5_dawn`, `_rain` | `Dataset_A/cam_5_dawn.mp4`, `cam_5_rain.mp4` (3 000 frames each) | 12, 13 | `extends: aicity21_cam_5`; no ground truth. |
| `aicity21_cam_7` | `Dataset_A/cam_7.mp4` (8 fps, 14 400 frames) | 16 | long-range PTZ; mpp 0.1; capacities 10/8/10/8; **south zone widened to x 930–940 for the right-turn lane**. |
| (cam_4) | `Dataset_A/cam_4.mp4` (15 fps, 27 000 frames) | 8 | signalised fisheye, **not configured**. |

cam_5 geometry (image coordinates; names follow the image):

| Approach | Leg | Movements | Polygon | Stop line |
|---|---|---|---|---|
| west | upper-left | 1 right, 2 through, 3 left | (0,215) (190,175) (250,205) (70,255) | (70,255)–(250,205) |
| north | top | 4, 5, 6 | (540,110) (710,100) (720,155) (560,175) | (540,110)–(560,175) (left edge; was the bottom edge, never crossed) |
| east | lower-right | 7, 8, 9 | (960,380) (1120,420) (1060,620) (870,540) | (960,380)–(870,540) |
| south | lower-left | 10, 11, 12 | (0,560) (70,540) (220,930) (0,940) | (70,540)–(220,930) |

cam_5 ROI (dataset): (1,277) (450,99) (599,96) (1172,280) (960,955) (0,956). cam_7 ROI: (2,415)
(421,386) (1277,468) (1279,716) (2,596). cam_7 legs: north = top (1–3), east = right (4–6),
south = bottom (7–9), west = left (10–12). Movement polylines are in the YAMLs
(`aicity.movement_lines`, first point = entry, last = exit).

Movement mapping: the dataset has **no movement JSON files**, only `movement_description/cam_N.txt`
(text) and `screen_shot_with_roi_and_movement/cam_N.jpg` (arrows). The 12 cam_5 and 12 cam_7
movements were traced by hand from those screenshots and checked by drawing them back on the
screenshots (`--reference-image`); they follow the official arrows. U-turns are not counted. The
arrows only show where a movement starts, so the cam_5 lines were then re-traced from tracked
vehicles in frames 900–6900 of `cam_5.mp4`
(`python scripts/trace_movement_lines.py --camera aicity21_cam_5 --frames 900:6900`); m10 keeps its
arrow. cam_7 still has the arrows: its re-trace (frames 2400–7200) drifted (m1, m7, m11) and was
not adopted.

Scripts:

* `scripts/process_video.py --camera <name|path>` options: `--reference-frame` (zones on the first
  video frame → `reference.png`), `--reference-image <img>` (same on an image), `--controller
  fixed|adaptive` (shadow controller, default adaptive), `--annotate` (`annotated.mp4` with zones,
  movement lines, boxes, track ids, shadow phase), `--max-seconds N`, `--store` (minute rows into
  `datasets/traffic_camera.db`, source CAMERA). Outputs in `experiments/vision/CAM-<camera>-<time>/`:
  `states.jsonl`, `minutes.csv`, `shadow_actions.csv`, `counts.txt`, `summary.json` (frames,
  processing fps, tracks, counted vehicles, unassigned tracks, …), optional `annotated.mp4`. The
  last stdout line is `Outputs in <dir>`.
* `scripts/evaluate_counting.py <run dir> [...] [--segments 10]`: loads the camera config from
  `summary.json`, compares `counts.txt` with `aicity.ground_truth` (frames < frames decoded),
  writes `accuracy.json` and prints a markdown table (truth, predicted, absolute and relative count
  error, segment RMSE, processing fps); per movement/class detail in `accuracy.json`.

Measured: 4.4–12.2 processed frames/s for `yolo11n` + ByteTrack on the real 1280×960 cam_5 video (i5-1135G7, 4 cores, CPU), depending on machine load, sometimes above the video's 10 fps; `yolo11s` 2.7–3.2; synthetic clip ≈ 16–17. Accuracy:
"Validation status" below and `docs/vision.md` §6.

## Dataset status (AI City Challenge 2021 Track 1: Multi-Class Multi-Movement Vehicle Counting)

* Dataset A: **31 videos** (`cam_1` … `cam_20` plus dawn / rain / snow variants), 8–15 fps.
* Signalised four-way intersections identified: **cam_4** (fisheye), **cam_5** (fisheye), **cam_7**
  (long-range PTZ). Others: cam_9 all-way stop, cam_1 highway, cam_15 city street.
* Ground truth available: **only the 1-minute cam_5 sample**: **96 vehicles = 93 cars + 3 trucks**,
  frames 15–593. Per movement: m11 38, m5 25, m3 13, m4 10, m2 5, m10 2, m1 1, m7 1, m12 1;
  m6, m8, m9 absent. CSV header `video_clip_id,frame_id,movement_id,vehicle_class_id`, clip id 10.
  The sample is **frames 0–599 of `cam_5.mp4`** (confirmed by matching frames), with the official
  counts burned into the picture (organisers' visualisation). Never trace or tune on those frames.
  The full Dataset A ground truth was never released.
* No JSON movement polylines; arrows traced from the official screenshots; cam_5 and cam_7 have
  12 movements each; cam_7's south zone is widened for the right-turn lane; sample / dawn / rain
  configs use `extends`.

## Validation status

* cam_5 1-minute sample, real video, `yolo11n`, stride 1 (details and tables: `docs/vision.md` §6):

| Step | Counted (96) | Error (sum of per-movement/class errors) | Segment RMSE | Unassigned |
|---|---:|---:|---:|---:|
| Handoff state | 28 | 92 (95.8 %) | 1.73 | 77 (was given as 76; run folder says 77) |
| Along-track assignment (`b576bb1`) | 78 | 32 (33.3 %) | 0.76 | 27 |
| + re-traced lines (`7bf6d69`) | **82** | **24 (25.0 %)** | **0.59** | 23 |

* Per movement (truth / counted): m1 1/0, m2 5/4, m3 13/12, m4 10/14, m5 25/19, m7 1/2, m10 2/0,
  m11 38/30, m12 1/1. Cars / trucks counted 80 / 2 against 93 / 3 (no real truck counted as truck).
* yolo11s: 86 counted, error 28 (29.2 %), 3.2 fps; stride 2: error 70 (yolo11n) / 54 (yolo11s),
  fast through movements lost. Defaults unchanged.
* Approaches (truth from leg / arrivals / throughput): north 35/16/13, south 41/43/36, east 1/7/1,
  west 19/14/4.
* cam_7, first 5 minutes, no ground truth (plausibility only): 237 counted, 28 % unassigned,
  5.1 fps (video 8 fps); main road plausible (through m2 76, m8 74); approach arrivals inflated
  against the movement counts.
* cam_5 dawn / rain, 5 minutes each, no ground truth (plausibility only): 143 / 204 counted,
  30 % / 34 % unassigned (day sample 22 %), same movement pattern as by day (m11, m5, m4 dominate);
  east-zone arrivals (ZoneMapper, one per tracker id) 2.7–2.9× the east-leg movement counts (AI City
  counter), against 0.9–1.5× on the other legs. Duplicate tracks around the east signal pole
  contribute: 42–51 % of east-zone ids are in a nested-box pair there. Nested duplicates also occur
  in the far north and west queues, so their exact share of the inflation is not quantified. Dark
  vehicles are missed in rain.
* Nested-box suppression (§6.6), on identical detections: cam_5 sample unchanged (82 / error 24),
  unassigned 23 → 21; east arrivals ÷ east-leg counts: dawn 3.5× → 3.1×, rain 2.8× → 2.2×; cam_7
  approach arrivals unchanged. The 3 counts that disappeared were duplicates of counted vehicles.
* cam_5 full frames 6900–9900 (5 min, no ground truth, plausibility only; nested-box suppression
  on): 300 counted, 25 % unassigned (sample 20 % with suppression), 60 counted / min (45–80 per
  minute; the labelled minute's 83 is at the top), same movement pattern; east-zone arrivals 2.5×
  the east-leg counts; far north queue undercounted (2–3 of ≈ 6–10 vehicles boxed); 9.0 fps.
* Nothing measured on cam_5 full frames 9901–17 999 (the held-out test, §6.8). **Do not invent metrics.**

## Emergency vehicle priority (milestone 6, complete in simulation; do not redo)

Details: `docs/emergency.md`, results `docs/experiments.md` §6,
`experiments/emergency/20261007-235240/summary.md`.

* **Model** (`src/emergency/models.py`): `EmergencyVehicleObservation` (source-agnostic input
  incl. upcoming junctions and distances), `EmergencyVehicle` (type, priority, status, ETA per
  junction), `GreenCorridor` with one `JunctionPlan` per junction, `EmergencyEvent` log,
  `CorridorState`, `JunctionPriority`.
* **Manager** (`src/emergency/manager.py`, `EmergencyPriorityManager(cfg, signal, act=True)`):
  `update(t, observations)` once per step; `arbitrate(junction, state, normal_decision, t)` per
  junction; `act=False` = observe-only (baselines still get EV metrics).
* **States**: NONE → DETECTED → PLANNING → PREPARING → ACTIVE → PASSING → COMPLETED, or CANCELLED
  when the vehicle is lost (5 s) before passing; per junction PLANNED → PREPARING → ACTIVE →
  PASSED / CANCELLED.
* **Priorities** (`configs/default.yaml: emergency.priority`): ambulance 100, fire_truck 100,
  police 80. Score = priority / (1 + ETA / 30 s); ties by ETA; same-group vehicles served together.
* **ETA rules**: ETA = distance / max(speed, 5 m/s); prepare within 60 s; hold the needed green
  (`emergency_hold`) when ETA ≤ return time 29 s (switch lead 15 + min green 10 + yellow 3 +
  all-red 1); request the switch when ETA ≤ 15 s + remaining minimum green; ACTIVE plans are
  sticky (no flip-flop).
* **Controller wrapping**: every controller (fixed, fixed_tuned, fixed_coordinated, adaptive,
  predictive, rl, rl_pred) runs unchanged; the manager may replace its decision; then the
  `SafetyLayer` validates. No emergency vehicle → byte-identical behaviour (verified: experiment A
  and `test_no_emergency_vehicle_means_identical_runs`).
* **Safety**: emergency requests cannot skip yellow / all-red or shorten minimum green; only
  extension: during `emergency_hold` the max green moves from 60 s to `signal.priority_max_green`
  90 s (validated ≥ max_green).
* **Conflicts**: highest score wins, loser queued and logged with both scores.
* **Recovery**: priority released per junction once passed; priority windows recorded; optional
  compensation switch when held approaches waited > 30 s.
* **Integration**: SUMO source (`src/simulation/emergency_source.py`, no `bluelight` device), 9
  scenarios (`configs/emergency.yaml`), runner `--emergency/--no-emergency`, DB tables
  `emergency_vehicles` / `emergency_events`, API `/api/emergency/*` (incl. `POST register` to
  dispatch into a live run), dashboard panel / event log / corridor overlay / dispatch form.
* **Results** (predictive, 5 paired seeds, EV travel time s, off → on): B 44.6→37.8, C 55.0→42.2,
  D 52.2→46.8, E 50.0→37.2, F 49.3→43.8, G 95.4→79.2, H 41.4→37.0, I 57.0→40.2, J 84.2→75.1.
  Normal-traffic average wait over a run −3.8 % … +7.6 % (I worst), up to +12 % in the 5-minute
  window. Synthetic / simulated.
* **Not implemented**: emergency-aware RL, camera detection of emergency vehicles (interface only),
  GPS / V2X / hardware.

---

## P. Exact next commands to run locally

Windows PowerShell (repository root). Linux/macOS equivalents follow each block.

```powershell
# 0. get the code
git clone https://github.com/bellilihamza/AI-Predictive-Traffic-Management-System.git
cd AI-Predictive-Traffic-Management-System
git checkout feature/ai-traffic-prediction
git pull origin feature/ai-traffic-prediction
git log --oneline -3

# 1. Python environment
python --version                       # 3.11+
python -m venv .venv
.venv\Scripts\Activate.ps1             # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pytest httpx               # or: pip install -r requirements-dev.txt (also installs eclipse-sumo)
pip install -r requirements-vision.txt # ultralytics, OpenCV, lap
pip install -r requirements-rl.txt     # optional (RL tests / controllers)

# 2. SUMO
sumo --version
echo $env:SUMO_HOME
python -c "from src.simulation.sumo_client import *; print('sumo client import ok')"
```

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt -r requirements-vision.txt -c requirements-lock.txt   # + requirements-rl.txt if wanted
sumo --version; echo "$SUMO_HOME"
```

```powershell
# 3. forecast models + histories (git-ignored; needed by predictive controller / some SUMO tests)
python scripts/generate_history.py --weeks 5 --workers 4         # ~4 min -> datasets/traffic.db
python -m src.prediction.train                                   # -> models/prediction/<id>/model.joblib
python scripts/generate_history.py --network grid --weeks 5 --workers 4
python -m src.prediction.train --network grid

# 4. tests
python -m pytest -q                                   # last local run: 345 passed (AIC21 files present)
python -m pytest -q -m "not sumo"                     # quick run without SUMO
python -m pytest -q tests/unit/test_vision.py tests/integration/test_aicity21_data.py -rs

# 5. put the data in place (see section O), then check it
Test-Path datasets\external\aicity2021\counting_gt_sample\counting_example_cam_5_1min.mp4
Test-Path datasets\external\aicity2021\counting_gt_sample\counting_example_cam_5_1min.csv
Test-Path datasets\external\aicity2021\ROIs\cam_5.txt

# 6. check zones and movement lines on the first real frame (open reference.png and look)
python scripts/process_video.py --camera aicity21_cam_5_sample --reference-frame

# 7. run the 1-minute sample: YOLO + ByteTrack + zones + counting + shadow controller + annotated video
python scripts/process_video.py --camera aicity21_cam_5_sample --controller adaptive --annotate

# 8. score against the 96-vehicle ground truth (use the folder printed as "Outputs in ...")
python scripts/evaluate_counting.py experiments\vision\CAM-aicity21_cam_5_sample-<timestamp>

# 9. data test now runs instead of skipping
python -m pytest -q tests/integration/test_aicity21_data.py -rs

# 10. later: other videos (no ground truth)
python scripts/process_video.py --camera aicity21_cam_5 --controller adaptive --max-seconds 300 --store
python scripts/process_video.py --camera aicity21_cam_5_dawn --annotate
python scripts/process_video.py --camera aicity21_cam_5_rain --annotate
python scripts/process_video.py --camera aicity21_cam_7 --reference-frame
python scripts/process_video.py --camera aicity21_cam_7 --annotate --max-seconds 300
```

Linux/macOS: the same commands with `/` paths and `ls`/`test -f` instead of `Test-Path`.

Other entry points:

```powershell
# SUMO controllers (GUI)
python -m src.simulation.scenario_runner --controller predictive --scenario morning_peak --gui
python -m src.simulation.scenario_runner --controller predictive --scenario ambulance_single --gui
# forecasting evaluation on the test week
python scripts/evaluate_days.py --split test --controllers fixed fixed_tuned adaptive predictive
# dashboard
uvicorn backend.app.main:app --port 8000          # terminal 1
cd frontend; npm install; npm run dev             # terminal 2 -> http://localhost:3000
```

Shadow mode is built into `process_video.py` (`--controller fixed|adaptive`; advisory only;
forecasting models were trained on SUMO data, so the predictive controller is refused on video).

## Q. Optional next work (no milestone open)

**Evaluate the unlabelled AI City videos with the current pipeline, honestly (no ground truth).**

1. (Done) cam_7: geometry checked on the real frame, re-trace tried and rejected, first 5 minutes
   evaluated for plausibility (`docs/vision.md` §6.4).
2. (Done) cam_5 dawn and rain: evaluated for plausibility (`docs/vision.md` §6.5).
3. (Done) cam_5 full frames 6900–9900 with the new `--start-frame` option (`docs/vision.md` §6.7).
   Frames 9901–17 999 are now the held-out test set (item 6): do **not** process them for
   plausibility.
4. Optional, separate and tested: a per-camera matching tolerance (cam_5 must keep 82 counted /
   error 24; then retry the cam_7 re-trace), one line per lane for wide movements (cam_5 m11), a
   cam_4 config; the remaining cam_5 east-zone inflation (2.2–3.1× after nested-box suppression:
   split vehicles at the signal pole and id switches; re-identification would be needed).
5. Document the results (including bad ones) in `docs/vision.md` §6; commit code/config/docs only.
6. **Held-out validation (next):** follow `docs/vision.md` §6.8. Labels first (blind, outside the repo),
   then one run and the window scorer, both event definitions reported. No tuning after looking at results.

## R. Must NOT redo

* Any milestone 1–3, 5 or 6 work (SUMO setup, controllers, safety layer, history, forecasting,
  RL, grid, dashboard/API, emergency priority and its experiments).
* The vision module structure, `TrafficState` integration, shadow mode, AI City loaders/counter,
  CSV reader, inline movement lines, `extends`, `--reference-image`.
* The local session's fixes: along-track assignment, cam_5 re-traced lines (from frames 900–6900),
  `--model` / `--frame-stride`, the cam_5 north stop line, once-per-id arrivals. The yolo11s and
  stride-2 comparisons are done (defaults stay yolo11n, stride 1). An outbound-direction zone filter
  was tried and rejected (it dropped a queued, occluded vehicle).
* The cam_7 check: geometry matches the real frame; a re-trace with the cam_5 settings was tried on
  frames 2400–7200 and rejected (drift); the first 5 minutes are documented in §6.4.
* The multi-agent RL (`marl`, `ppo_grid_v1`) and its evaluation (`docs/rl.md` §7, `docs/experiments.md` §5.6).
* The LSTM / GRU forecasters and their evaluation (`docs/ai.md` §10, `docs/experiments.md` §5.5).
* `--start-frame` and the cam_5 frames 6900–9900 run (§6.7).
* The `4fbc6ce` changes: grid forecaster unpinned (newest grid model), Experiments page default run.
* `configs/heldout/aicity21_cam_5_windows.yaml` and `configs/heldout/aicity21_cam_5_windows_W01-W05.yaml`: frozen. Never edit or re-draw the
  windows; a new test needs a new file and unused frames.
* The cam_5 dawn / rain runs (§6.5) and nested-box suppression (§6.6); class-agnostic NMS alone
  would not help (most nested pairs are the same class).
* The cam_5 / cam_7 configs (adjust coordinates only if the real frame shows a mismatch).
* Fetching small dataset files via Drive in the cloud; the dataset facts in "Dataset status".
* Do not rewrite history, force-push or delete existing work. Do not open a PR unless asked.

---

## NEXT CLAUDE CODE PROMPT

```text
You are continuing an existing project: AI Predictive Traffic Management System
(repository bellilihamza/AI-Predictive-Traffic-Management-System, branch feature/ai-traffic-prediction).

Read docs/PROJECT_HANDOFF.md first, completely, then PROJECT_SPEC.md §0 and docs/vision.md.
Do not redesign completed architecture and do not redo completed work (milestones 1-3, 5, 6, the
vision pipeline, and the local session's cam_5 fixes listed in section R). Never invent results;
never commit videos, dataset files, weights, databases or generated outputs. Commit as the
repository's configured author, without a Claude co-author line.

1. Verify repository state: git status, git log --oneline -8, current branch
   feature/ai-traffic-prediction, in sync with origin.
2. Verify the environment (.venv, requirements, sumo --version, trained models present or
   regenerate them as in section P) and the AIC21 files under datasets/external/aicity2021/.
3. Run python -m pytest -q and report the exact result (last: 345 passed).
4. Re-run the cam_5 sample once (process_video.py --camera aicity21_cam_5_sample, then
   evaluate_counting.py) and confirm it still gives 82 counted, error 24, before changing anything.
5. All milestones are complete (see "Final status"). Do optional work only when the user asks
   for it (section Q, "Final status" - optional work left); cam_7, cam_5 dawn / rain and cam_5
   frames 6900-9900 are done (§6.4-6.7). Report speed, counts per movement and per
   approach, and failure cases; no accuracy numbers without ground truth.
6. Show me the results before modifying code; fix only real issues, one at a time, each with a
   test, and re-check the cam_5 sample score after each change.
7. Document the results in docs/vision.md §6; push to feature/ai-traffic-prediction. No pull request
   unless I ask.
```

