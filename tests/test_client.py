# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

import os
import json
import asyncio
from typing import Any

import httpx
import pytest

from dvm_sdk import DvmClient, AsyncDvmClient, DvmError


class TestDvmClient:
    def test_raises_on_missing_api_key(self) -> None:
        with pytest.raises(DvmError, match="api_key"):
            DvmClient(api_key=None, _strict_response_validation=True)

    def test_creates_with_api_key(self) -> None:
        client = DvmClient(api_key="test-key")
        assert client.api_key == "test-key"

    def test_creates_from_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("DVM_SDK_API_KEY", "env-key")
        client = DvmClient()
        assert client.api_key == "env-key"

    def test_base_url_default(self) -> None:
        client = DvmClient(api_key="test-key")
        assert str(client.base_url) == "https://api.example.com/"

    def test_base_url_from_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("DVM_SDK_BASE_URL", "https://custom.api.com")
        client = DvmClient(api_key="test-key")
        assert str(client.base_url) == "https://custom.api.com/"

    def test_base_url_from_param(self) -> None:
        client = DvmClient(api_key="test-key", base_url="https://param.api.com")
        assert str(client.base_url) == "https://param.api.com/"

    def test_auth_headers(self) -> None:
        client = DvmClient(api_key="test-key")
        assert client.auth_headers == {"x-api-key": "test-key"}

    def test_copy(self) -> None:
        client = DvmClient(api_key="test-key", max_retries=3)
        copied = client.copy(api_key="new-key")
        assert copied.api_key == "new-key"
        assert copied.max_retries == 3

    def test_with_options(self) -> None:
        client = DvmClient(api_key="test-key")
        new_client = client.with_options(max_retries=5)
        assert new_client.max_retries == 5

    def test_default_headers_mutually_exclusive(self) -> None:
        client = DvmClient(api_key="test-key")
        with pytest.raises(ValueError, match="mutually exclusive"):
            client.copy(
                default_headers={"X-Custom": "1"},
                set_default_headers={"X-Other": "2"},
            )

    def test_default_query_mutually_exclusive(self) -> None:
        client = DvmClient(api_key="test-key")
        with pytest.raises(ValueError, match="mutually exclusive"):
            client.copy(
                default_query={"a": "1"},
                set_default_query={"b": "2"},
            )

    def test_has_sandboxes_resource(self) -> None:
        client = DvmClient(api_key="test-key")
        assert client.sandboxes is not None

    def test_has_with_raw_response(self) -> None:
        client = DvmClient(api_key="test-key")
        assert client.with_raw_response is not None
        assert client.with_raw_response.sandboxes is not None


class TestAsyncDvmClient:
    def test_raises_on_missing_api_key(self) -> None:
        with pytest.raises(DvmError, match="api_key"):
            AsyncDvmClient(api_key=None, _strict_response_validation=True)

    def test_creates_with_api_key(self) -> None:
        client = AsyncDvmClient(api_key="test-key")
        assert client.api_key == "test-key"

    def test_creates_from_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("DVM_SDK_API_KEY", "env-key")
        client = AsyncDvmClient()
        assert client.api_key == "env-key"

    def test_base_url_default(self) -> None:
        client = AsyncDvmClient(api_key="test-key")
        assert str(client.base_url) == "https://api.example.com/"

    def test_auth_headers(self) -> None:
        client = AsyncDvmClient(api_key="test-key")
        assert client.auth_headers == {"x-api-key": "test-key"}

    def test_copy(self) -> None:
        client = AsyncDvmClient(api_key="test-key", max_retries=3)
        copied = client.copy(api_key="new-key")
        assert copied.api_key == "new-key"
        assert copied.max_retries == 3

    def test_has_sandboxes_resource(self) -> None:
        client = AsyncDvmClient(api_key="test-key")
        assert client.sandboxes is not None
