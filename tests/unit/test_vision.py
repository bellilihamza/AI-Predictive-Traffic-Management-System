"""Vision module without the heavy extras: geometry, camera config, zone mapping, AI City counting."""

from datetime import datetime

import pytest

from src.config import VisionConfig
from src.errors import ConfigurationError
from src.traffic.state import Direction
from src.vision.aicity import (
    MovementCounter,
    assign_movement,
    count_accuracy,
    load_movements,
    load_roi,
    read_counts,
    write_counts,
)
from src.vision.camera import parse_camera
from src.vision.geometry import point_in_polygon, segments_intersect
from src.vision.lane_mapper import ZoneMapper
from src.vision.tracker import Track

# A 400x400 frame: the north approach is the strip x in [150, 200], y in [0, 150], stop line at y = 150.
CAMERA = {
    "video": "datasets/external/none.mp4",
    "intersection_id": "CAM1",
    "start_time": "2020-04-01T08:00:00",
    "metres_per_pixel": 0.1,
    "approaches": {
        "north": {"polygon": [[150, 0], [200, 0], [200, 150], [150, 150]], "stop_line": [[150, 150], [200, 150]],
                  "capacity": 10},
        "west": {"polygon": [[0, 200], [150, 200], [150, 250], [0, 250]], "capacity": 10},
    },
}
VISION = VisionConfig(stopped_speed_kmh=5.0, speed_window_s=1.0, lost_track_s=1.0)


def box(x: float, y: float) -> tuple[float, float, float, float]:
    """A 20x20 box whose ground point (bottom-centre) is (x, y)."""
    return (x - 10, y - 20, x + 10, y)


def test_geometry():
    square = [(0, 0), (2, 0), (2, 2), (0, 2)]
    assert point_in_polygon((1, 1), square) and not point_in_polygon((3, 1), square)
    assert segments_intersect((0, 0), (2, 2), (0, 2), (2, 0))
    assert not segments_intersect((0, 0), (1, 1), (2, 0), (3, 1))


def test_camera_config_validation():
    cam = parse_camera(CAMERA, "cam1")
    assert cam.observed == [Direction.NORTH, Direction.WEST]
    assert cam.start_time == datetime(2020, 4, 1, 8)
    with pytest.raises(ConfigurationError):
        parse_camera({**CAMERA, "approaches": {}}, "bad")
    with pytest.raises(ConfigurationError):
        parse_camera({**CAMERA, "approaches": {"north": {"polygon": [[0, 0], [1, 1]]}}}, "bad")
    with pytest.raises(ConfigurationError):
        parse_camera({**CAMERA, "approaches": {"up": CAMERA["approaches"]["north"]}}, "bad")


def test_arrival_queue_wait_and_stop_line_crossing():
    mapper = ZoneMapper(parse_camera(CAMERA, "cam1"), VISION)
    # Vehicle 1 creeps down the north approach at 1 px/s = 0.1 m/s = 0.36 km/h (stopped), then
    # waits, then crosses the stop line. Vehicle 2 stays outside every zone.
    t = 0.0
    for step in range(10):                      # 0..9 s, y from 100 to 109: slow -> stopped
        mapper.update(t, [Track(1, "car", box(175, 100 + step)), Track(2, "car", box(300, 300))])
        if step == 0:
            first = mapper.direction_states()
            assert first[Direction.NORTH].arrivals == 1 and first[Direction.NORTH].vehicle_count == 1
            assert first[Direction.WEST].arrivals == 0
        t += 1.0
    s = mapper.direction_states()
    north = s[Direction.NORTH]
    assert north.vehicle_count == 1 and north.queue_length == 1 and north.stopped_vehicles == 1
    assert north.arrivals == 0                  # already counted
    assert north.average_speed == pytest.approx(0.36, rel=0.05)
    assert 7.0 <= north.waiting_time <= 9.0     # stopped since its speed became measurable
    assert north.density == pytest.approx(0.1)
    assert sum(d.vehicle_count for d in s.values()) == 1   # vehicle 2 is outside all zones

    for y in (130, 160, 190):                   # accelerates over the stop line
        mapper.update(t, [Track(1, "car", box(175, y))])
        t += 1.0
    s = mapper.direction_states()
    assert s[Direction.NORTH].throughput == 1 and s[Direction.NORTH].vehicle_count == 0
    mapper.update(t + 5, [])                    # lost tracks are dropped
    assert not mapper.tracks


def test_tracker_id_seen_again_after_a_gap_is_the_same_vehicle():
    """ByteTrack keeps a lost id for ~3 s; the mapper drops it after 1 s. A re-emitted id is not a new arrival."""
    mapper = ZoneMapper(parse_camera(CAMERA, "cam1"), VISION)
    arrivals = 0
    for t in range(5):                                    # waiting in the north zone, 0-4 s
        mapper.update(float(t), [Track(1, "car", box(175, 120))])
    arrivals += mapper.direction_states()[Direction.NORTH].arrivals
    waited = mapper.tracks[1].stopped_s
    for t in (5, 6):                                      # hidden (e.g. behind a pole) for 2 s: dropped
        mapper.update(float(t), [])
    assert not mapper.tracks and mapper.direction_states()[Direction.NORTH].vehicle_count == 0
    for t in range(7, 10):                                # same id again, same place
        mapper.update(float(t), [Track(1, "car", box(175, 120))])
    s = mapper.direction_states()[Direction.NORTH]
    assert arrivals + s.arrivals == 1
    assert s.vehicle_count == 1 and s.queue_length == 1
    assert s.waiting_time >= waited + 1                  # keeps waiting from where it was


def test_stop_line_crossing_counts_once_per_tracker_id():
    mapper = ZoneMapper(parse_camera(CAMERA, "cam1"), VISION)
    throughput = 0
    for t, y in enumerate((130, 160)):                    # crosses the stop line (y = 150)
        mapper.update(float(t), [Track(1, "car", box(175, y))])
    throughput += mapper.direction_states()[Direction.NORTH].throughput
    mapper.update(3.0, [])                                # lost for 2 s: dropped
    for t, y in ((4, 140), (5, 165)):                     # re-detected behind the line, "crosses" again
        mapper.update(float(t), [Track(1, "car", box(175, y))])
    s = mapper.direction_states()[Direction.NORTH]
    assert throughput + s.throughput == 1 and s.arrivals == 0


def test_zone_without_stop_line_counts_leaving_as_throughput():
    mapper = ZoneMapper(parse_camera(CAMERA, "cam1"), VISION)
    for i, x in enumerate((20, 80, 140, 180)):  # eastbound through the west zone, leaves it at x > 150
        mapper.update(float(i), [Track(5, "truck", box(x, 225))])
    s = mapper.direction_states(time_since_green={Direction.WEST: 12.0})
    assert s[Direction.WEST].arrivals == 1 and s[Direction.WEST].throughput == 1
    assert s[Direction.WEST].time_since_green == 12.0
    assert s[Direction.EAST].vehicle_count == 0   # unobserved approach: zeros


def test_aicity_files_and_counting(tmp_path):
    roi = tmp_path / "cam_1.txt"
    roi.write_text("0,0\n400,0\n400,400\n0,400\n", encoding="utf-8")
    moi = tmp_path / "cam_1.json"
    moi.write_text('{"shapes": [{"label": "movement_1", "points": [[175, 0], [175, 400]]},'
                   ' {"label": "movement_2", "points": [[0, 225], [400, 225]]},'
                   ' {"label": "zone", "points": [[0, 0]]}]}', encoding="utf-8")
    assert len(load_roi(roi)) == 4
    movements = load_movements(moi)
    assert set(movements) == {1, 2}
    assert assign_movement([(170, 10), (172, 200), (176, 390)], movements) == 1
    assert assign_movement([(10, 230), (390, 220)], movements) == 2
    assert assign_movement([(390, 220), (10, 230)], movements) is None   # wrong direction of travel

    counter = MovementCounter(load_roi(roi), movements, lost_frames=2)
    for frame in range(20):
        tracks = [Track(1, "car", box(175, 10 + 19 * frame))]
        if 5 <= frame < 15:
            tracks.append(Track(2, "bus", box(10 + 38 * (frame - 5), 225)))
        counter.update(frame, tracks)
    events = counter.finish()
    assert sorted((e.movement, e.class_id) for e in events) == [(1, 1), (2, 2)]   # bus counts as truck

    out = tmp_path / "counts.txt"
    write_counts(events, 1, out)
    predicted = read_counts(out, 1)
    acc = count_accuracy(predicted, [(19, 1, 1), (14, 2, 2), (15, 2, 1)], n_frames=20, segments=2)
    assert acc["vehicles_truth"] == 3 and acc["total_abs_error"] == 1
    assert acc["per_movement_class"]["movement_2_class_1"] == {"predicted": 0, "truth": 1}


def test_short_arrow_matches_a_track_that_runs_past_it():
    """AIC21 movements are short arrows; a vehicle is tracked well beyond the arrow's tip."""
    arrows = {1: [(0, 200), (50, 200), (100, 200)]}
    long_track = [(x, 205) for x in range(0, 501, 20)]          # ends 400 px past the arrow
    assert assign_movement(long_track, arrows) == 1
    assert assign_movement([(x, 205) for x in range(-300, 501, 20)], arrows) == 1   # starts before it too
    assert assign_movement(long_track[::-1], arrows) is None   # same path, opposite direction of travel


def test_track_far_from_every_arrow_is_unassigned():
    arrows = {1: [(0, 200), (100, 200)]}
    assert assign_movement([(x, 300) for x in range(0, 201, 20)], arrows) is None     # 100 px aside
    assert assign_movement([(x, 300) for x in range(0, 201, 20)], arrows, max_mean_distance=120) == 1
    assert assign_movement([(0, 0), (0, 0)], arrows) is None                          # did not move


def test_turn_and_through_arrows_from_the_same_leg():
    """Both arrows start at the same entry; the one the vehicle actually follows wins."""
    arrows = {1: [(0, 200), (100, 200), (200, 200)],      # through
              2: [(0, 210), (90, 210), (100, 300)]}       # right turn
    through = [(x, 205) for x in range(0, 401, 20)]
    turn = [(x, 207) for x in range(0, 91, 15)] + [(98, y) for y in range(230, 451, 20)]
    assert assign_movement(through, arrows) == 1
    assert assign_movement(turn, arrows) == 2


def test_retrace_extends_short_arrows_to_where_vehicles_exit():
    from src.vision.aicity import retrace_movements

    seeds = {1: [(0, 200), (50, 200), (100, 200)],                 # through, drawn as a short arrow
             2: [(0, 260), (60, 270), (90, 330)]}                  # right turn
    through = [[(x, 200 + lane) for x in range(0, 601, 20)] for lane in (-15, -5, 5, 15)]
    turn = [[(x, 262) for x in range(0, 81, 10)] + [(92, y) for y in range(300, 601, 30)] for _ in range(3)]
    lines, members = retrace_movements(through + turn, seeds)
    assert members == {1: 4, 2: 3}
    assert lines[1][0] == (0, 200) and lines[1][-1] == (600, 200)    # median of the lanes, to the exit
    assert abs(lines[2][-1][0] - 92) <= 1 and lines[2][-1][1] == 600


def test_retrace_keeps_rare_movements_on_their_seed():
    from src.vision.aicity import retrace_movements

    seeds = {1: [(0, 200), (100, 200)],                            # busy through movement
             2: [(0, 230), (60, 260), (40, 330)]}                  # rare turn next to it
    through = [[(x, 205) for x in range(0, 401, 20)] for _ in range(10)]
    late = [[(x, 207) for x in range(120, 401, 20)] for _ in range(3)]      # first seen past arrow 1
    turn = [[(0, 232), (30, 245), (60, 262), (45, 300), (40, 340)]]
    lines, members = retrace_movements(through + late + turn, seeds, min_members=3)
    assert members[1] == 13 and lines[1][-1] == (400, 205)        # the late ones join once the line runs on
    assert members[2] == 1 and lines[2] == seeds[2]                # too few vehicles: line unchanged
    assert all(assign_movement(lines[m], seeds) == m for m in lines)          # each still follows its seed


def test_nested_duplicate_boxes_are_suppressed():
    from src.vision.tracker import suppress_nested

    outer = Track(1, "truck", (100, 100, 300, 250), 0.6)
    inner = Track(2, "car", (150, 140, 260, 240), 0.8)            # entirely inside the truck's box
    neighbour = Track(3, "car", (280, 120, 420, 250), 0.7)        # queue neighbour: partly overlapping
    assert suppress_nested([outer, inner, neighbour]) == [outer, neighbour]
    same_class = Track(4, "car", (105, 105, 290, 245), 0.9)       # car inside car
    assert suppress_nested([Track(5, "car", (100, 100, 300, 250), 0.5), same_class]) == [
        Track(5, "car", (100, 100, 300, 250), 0.5)]
    twin = Track(6, "car", (101, 101, 299, 249), 0.4)             # same box, other class, lower confidence
    assert suppress_nested([twin, outer]) == [outer]
    assert suppress_nested([]) == [] and suppress_nested([inner]) == [inner]
    assert suppress_nested([outer, inner], None) == [outer, inner]   # disabled


def test_aicity_template_parses():
    from src.vision.camera import load_camera

    cam = load_camera("aicity_template")
    assert cam.aicity.movement_approach == {1: Direction.NORTH}
    assert "licensed" in cam.data_label and str(cam.video).endswith("cam_N.mp4")


def test_inline_movement_lines_and_aic21_csv_ground_truth(tmp_path):
    from src.vision.aicity import camera_movements

    cam = parse_camera({**CAMERA, "aicity": {
        "movement_lines": {1: [[175, 0], [175, 400]], 2: [[0, 225], [200, 225], [400, 225]]},
        "movement_approach": {1: "north", 2: "west"}}}, "cam")
    lines = camera_movements(cam.aicity)
    assert lines[1] == [(175.0, 0.0), (175.0, 400.0)] and len(lines[2]) == 3
    assert assign_movement([(170, 10), (176, 390)], lines) == 1
    with pytest.raises(ConfigurationError):
        parse_camera({**CAMERA, "aicity": {"movement_lines": {1: [[0, 0]]}}}, "bad")
    assert camera_movements(None) == {}

    gt = tmp_path / "counting_example.csv"
    gt.write_text("video_clip_id,frame_id,movement_id,vehicle_class_id\n10,15,3,1\n10,19,4,1\n11,20,4,2\n",
                  encoding="utf-8")
    assert read_counts(gt) == [(15, 3, 1), (19, 4, 1), (20, 4, 2)]
    assert read_counts(gt, video_id=10) == [(15, 3, 1), (19, 4, 1)]


def test_camera_extends_another_camera(tmp_path):
    from src.vision.camera import load_camera

    (tmp_path / "base.yaml").write_text(
        "name: base\nvideo: a.mp4\nintersection_id: X\napproaches:\n"
        "  north: {polygon: [[0, 0], [1, 0], [1, 1]], capacity: 5}\n"
        "aicity: {video_id: 1, movement_lines: {1: [[0, 0], [1, 1]]}}\n", encoding="utf-8")
    (tmp_path / "clip.yaml").write_text(
        "extends: base.yaml\nvideo: b.mp4\naicity: {video_id: 7}\n", encoding="utf-8")
    cam = load_camera(tmp_path / "clip.yaml")
    assert cam.name == "clip" and cam.video.name == "b.mp4" and cam.intersection_id == "X"
    assert cam.aicity.video_id == 7 and cam.aicity.movement_lines[1] == ((0.0, 0.0), (1.0, 1.0))
    (tmp_path / "loop.yaml").write_text("extends: loop.yaml\n", encoding="utf-8")
    with pytest.raises(ConfigurationError):
        load_camera(tmp_path / "loop.yaml")


@pytest.mark.parametrize("name", ["aicity21_cam_5", "aicity21_cam_5_sample", "aicity21_cam_5_dawn",
                                  "aicity21_cam_5_rain", "aicity21_cam_7"])
def test_aic21_camera_configs(name):
    """Hand-digitised AIC21 cameras: 12 movements (right / through / left per leg), all in the 1280x960 image."""
    from src.vision.aicity import camera_movements
    from src.vision.camera import load_camera

    cam = load_camera(name)
    assert cam.name == name and len(cam.observed) == 4 and "licensed" in cam.data_label
    lines = camera_movements(cam.aicity)
    assert sorted(lines) == list(range(1, 13)) == sorted(cam.aicity.movement_approach)
    assert all(0 <= x <= 1280 and 0 <= y <= 960 for line in lines.values() for x, y in line)
    # three movements per leg, each leg one approach, four different approaches
    legs = [{cam.aicity.movement_approach[m] for m in range(first, first + 3)} for first in (1, 4, 7, 10)]
    assert all(len(leg) == 1 for leg in legs) and len(set.union(*legs)) == 4
    # the lines are distinct enough that a vehicle driving exactly along one is matched to it
    for movement, line in lines.items():
        assert assign_movement(line, lines) == movement, (name, movement)
    # each stop line faces the traffic of its leg: its normal, pointing away from the zone, agrees with
    # where the leg's movements go (a line drawn along the traffic would never be crossed)
    for d, zone in cam.approaches.items():
        (ax, ay), (bx, by) = zone.stop_line
        nx, ny = by - ay, ax - bx
        cx, cy = (sum(c) / len(zone.polygon) for c in zip(*zone.polygon))
        if ((ax + bx) / 2 - cx) * nx + ((ay + by) / 2 - cy) * ny < 0:
            nx, ny = -nx, -ny
        nx, ny = nx / (nx * nx + ny * ny) ** 0.5, ny / (nx * nx + ny * ny) ** 0.5
        cosines = []
        for m in (m for m, a in cam.aicity.movement_approach.items() if a is d):
            (x0, y0), (x1, y1) = lines[m][0], lines[m][min(3, len(lines[m]) - 1)]
            cosines.append(((x1 - x0) * nx + (y1 - y0) * ny) / ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
        assert sum(cosines) / len(cosines) > 0.5, (name, d, [round(c, 2) for c in cosines])
