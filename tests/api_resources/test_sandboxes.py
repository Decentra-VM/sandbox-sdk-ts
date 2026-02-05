# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

import os
from typing import Any, cast

import pytest

import dvm_sdk
from dvm_sdk import DvmClient, AsyncDvmClient

base_url = os.environ.get("TEST_API_BASE_URL", "http://127.0.0.1:4010")


class TestSandboxes:
    parametrize = pytest.mark.parametrize("client", [False], indirect=True, ids=["loose"])
    strict_client = pytest.mark.parametrize("client", [True], indirect=True, ids=["strict"])

    @pytest.fixture(name="client")
    def fixture_client(self, request: pytest.FixtureRequest) -> DvmClient:
        strict = getattr(request, "param", False)
        return DvmClient(
            api_key="test-api-key",
            base_url=base_url,
            _strict_response_validation=strict,
        )

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_create(self, client: DvmClient) -> None:
        sandbox = client.sandboxes.create()
        assert sandbox is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_create_with_params(self, client: DvmClient) -> None:
        sandbox = client.sandboxes.create(
            env_vars={"FOO": "bar"},
            image="decentravm/dvm-default-sandbox",
            name="my-project",
            resources={
                "cpus": 1,
                "memory": 512,
                "storage": 10,
            },
            wait_for_ready=True,
        )
        assert sandbox is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_raw_response_create(self, client: DvmClient) -> None:
        response = client.sandboxes.with_raw_response.create()
        assert response.http_request.headers.get("X-Stainless-Lang") == "python"

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_list(self, client: DvmClient) -> None:
        sandboxes = client.sandboxes.list()
        assert sandboxes is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_list_with_params(self, client: DvmClient) -> None:
        sandboxes = client.sandboxes.list(
            page=1,
            page_size=20,
        )
        assert sandboxes is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_delete(self, client: DvmClient) -> None:
        sandbox = client.sandboxes.delete("sandbox-id")
        assert sandbox is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_delete_with_params(self, client: DvmClient) -> None:
        sandbox = client.sandboxes.delete(
            "sandbox-id",
            create_snapshot=True,
            keep_storage=False,
            snapshot_name="final-backup",
        )
        assert sandbox is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_delete_all(self, client: DvmClient) -> None:
        response = client.sandboxes.delete_all()
        assert response is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_execute(self, client: DvmClient) -> None:
        response = client.sandboxes.execute(
            "sandbox-id",
            command='python -c "print(\'Hello, World!\')"',
        )
        assert response is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_execute_with_params(self, client: DvmClient) -> None:
        response = client.sandboxes.execute(
            "sandbox-id",
            command='python -c "print(\'Hello, World!\')"',
            env={"FOO": "bar"},
            timeout_param=5,
            working_dir="/workspace",
        )
        assert response is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    def test_upload(self, client: DvmClient) -> None:
        response = client.sandboxes.upload(
            "sandbox-id",
            path="/data/myfile.txt",
        )
        assert response is not None

    def test_empty_id_raises(self, client: DvmClient) -> None:
        with pytest.raises(ValueError, match="Expected a non-empty value"):
            client.sandboxes.delete("")

        with pytest.raises(ValueError, match="Expected a non-empty value"):
            client.sandboxes.download("", path="/data/file.txt")

        with pytest.raises(ValueError, match="Expected a non-empty value"):
            client.sandboxes.execute("", command="ls")

        with pytest.raises(ValueError, match="Expected a non-empty value"):
            client.sandboxes.upload("", path="/data/file.txt")


class TestAsyncSandboxes:
    parametrize = pytest.mark.parametrize("async_client", [False], indirect=True, ids=["loose"])

    @pytest.fixture(name="async_client")
    def fixture_async_client(self, request: pytest.FixtureRequest) -> AsyncDvmClient:
        strict = getattr(request, "param", False)
        return AsyncDvmClient(
            api_key="test-api-key",
            base_url=base_url,
            _strict_response_validation=strict,
        )

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    async def test_create(self, async_client: AsyncDvmClient) -> None:
        sandbox = await async_client.sandboxes.create()
        assert sandbox is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    async def test_list(self, async_client: AsyncDvmClient) -> None:
        sandboxes = await async_client.sandboxes.list()
        assert sandboxes is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    async def test_delete(self, async_client: AsyncDvmClient) -> None:
        sandbox = await async_client.sandboxes.delete("sandbox-id")
        assert sandbox is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    async def test_delete_all(self, async_client: AsyncDvmClient) -> None:
        response = await async_client.sandboxes.delete_all()
        assert response is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    async def test_execute(self, async_client: AsyncDvmClient) -> None:
        response = await async_client.sandboxes.execute(
            "sandbox-id",
            command='python -c "print(\'Hello, World!\')"',
        )
        assert response is not None

    @pytest.mark.skip("Prism tests are disabled")
    @parametrize
    async def test_upload(self, async_client: AsyncDvmClient) -> None:
        response = await async_client.sandboxes.upload(
            "sandbox-id",
            path="/data/myfile.txt",
        )
        assert response is not None

    async def test_empty_id_raises(self, async_client: AsyncDvmClient) -> None:
        with pytest.raises(ValueError, match="Expected a non-empty value"):
            await async_client.sandboxes.delete("")

        with pytest.raises(ValueError, match="Expected a non-empty value"):
            await async_client.sandboxes.download("", path="/data/file.txt")

        with pytest.raises(ValueError, match="Expected a non-empty value"):
            await async_client.sandboxes.execute("", command="ls")

        with pytest.raises(ValueError, match="Expected a non-empty value"):
            await async_client.sandboxes.upload("", path="/data/file.txt")
