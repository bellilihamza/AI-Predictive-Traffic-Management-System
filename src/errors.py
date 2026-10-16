"""Project-wide exception hierarchy.

Errors are raised explicitly and never silently swallowed (spec section 74).
"""


class TrafficSystemError(Exception):
    """Base class for all project errors."""


class ConfigurationError(TrafficSystemError):
    """A configuration file or value is missing or invalid."""


class SumoNotFoundError(TrafficSystemError):
    """The SUMO binaries could not be located."""


class SumoConnectionError(TrafficSystemError):
    """TraCI could not connect to SUMO, or the SUMO process died."""


class InvalidTrafficStateError(TrafficSystemError, ValueError):
    """A TrafficState contains impossible values."""


class InvalidSignalTransitionError(TrafficSystemError):
    """A signal change would violate the GREEN -> YELLOW -> ALL_RED -> GREEN sequence."""


class VisionModelUnavailableError(TrafficSystemError):
    """The vision extras (ultralytics) or the YOLO weights are not available."""


class HeldOutAccessError(TrafficSystemError):
    """A read would decode held-out video frames outside the held-out protocol (configs/heldout/guard.yaml)."""


class VideoReadError(TrafficSystemError):
    """A video file is missing, unreadable or corrupted."""
