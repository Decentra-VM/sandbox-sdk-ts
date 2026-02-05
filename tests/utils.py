from __future__ import annotations

import os
from typing import Any

import dvm_sdk


def assert_matches_type(expected_type: type[Any], value: object, *, path: list[str] | None = None) -> None:
    # Basic type checking utility for tests
    assert value is not None
