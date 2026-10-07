# Reuse the project's marker handling (auto-skip `sumo` / `rl` tests when those are not installed).
from tests.conftest import pytest_collection_modifyitems

__all__ = ["pytest_collection_modifyitems"]
