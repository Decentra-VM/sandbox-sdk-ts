from __future__ import annotations

import os
import logging

import pytest

import dvm_sdk

pytest_plugins = []

logging.getLogger("dvm_sdk").setLevel(logging.DEBUG)


@pytest.fixture(scope="session")
def client() -> dvm_sdk.DvmClient:
    return dvm_sdk.DvmClient(
        api_key="test-api-key",
        base_url=os.environ.get("TEST_API_BASE_URL", "http://127.0.0.1:4010"),
    )


@pytest.fixture(scope="session")
def async_client() -> dvm_sdk.AsyncDvmClient:
    return dvm_sdk.AsyncDvmClient(
        api_key="test-api-key",
        base_url=os.environ.get("TEST_API_BASE_URL", "http://127.0.0.1:4010"),
    )
