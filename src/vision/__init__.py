"""Video perception (milestone 4): video -> YOLO -> tracking -> approach zones -> TrafficState.

Only this package knows about YOLO, OpenCV or pixel coordinates; it produces
ordinary ``TrafficState`` objects (source ``CAMERA``) that the controllers,
aggregator and forecaster consume unchanged. Heavy dependencies (ultralytics,
OpenCV) are imported lazily, so the pure-Python parts (geometry, camera
configuration, zone mapping, AI City counting) work without the extras.
"""
