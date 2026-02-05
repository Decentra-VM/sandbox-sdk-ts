# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

import os
import json
import inspect
import logging
import datetime
import functools
from typing import (
    TYPE_CHECKING,
    Any,
    Generic,
    TypeVar,
    Callable,
    Iterator,
    AsyncIterator,
    Mapping,
    Union,
    cast,
    overload,
)
from typing_extensions import Awaitable, ParamSpec, override, get_args, get_origin

import httpx

from ._types import NoneType, ModelBuilderProtocol
from ._models import BaseModel, construct_type, is_basemodel
from ._compat import PYDANTIC_V2, model_parse, is_typeddict
from ._streaming import Stream, AsyncStream
from ._exceptions import APIResponseValidationError

_T = TypeVar("_T")
_P = ParamSpec("_P")

log: logging.Logger = logging.getLogger(__name__)


class BaseAPIResponse(Generic[_T]):
    """Base class for API responses, holding the raw httpx response and cast_to type."""

    _cast_to: type[_T]
    _client: Any
    _parsed: _T | None
    _stream: bool
    _stream_cls: type[Stream[Any]] | type[AsyncStream[Any]] | None
    _options: Any  # FinalRequestOptions

    http_response: httpx.Response

    retries_taken: int
    """The number of retries that were made before the request succeeded."""

    def __init__(
        self,
        *,
        raw: httpx.Response,
        cast_to: type[_T],
        client: Any,
        stream: bool = False,
        stream_cls: type[Stream[Any]] | type[AsyncStream[Any]] | None = None,
        options: Any = None,
        retries_taken: int = 0,
    ) -> None:
        self._cast_to = cast_to
        self._client = client
        self._parsed = None
        self._stream = stream
        self._stream_cls = stream_cls
        self._options = options
        self.http_response = raw
        self.retries_taken = retries_taken

    @property
    def headers(self) -> httpx.Headers:
        return self.http_response.headers

    @property
    def status_code(self) -> int:
        return self.http_response.status_code

    @property
    def url(self) -> httpx.URL:
        return self.http_response.url

    @property
    def method(self) -> str:
        return self.http_response.request.method

    @property
    def http_request(self) -> httpx.Request:
        return self.http_response.request

    @property
    def elapsed(self) -> datetime.timedelta:
        return self.http_response.elapsed

    @property
    def content(self) -> bytes:
        return self.http_response.content

    @property
    def text(self) -> str:
        return self.http_response.text

    def json(self, **kwargs: Any) -> Any:
        return self.http_response.json(**kwargs)

    def _parse(self, *, to: type[_T] | None = None) -> _T:
        """Parse the response body into the expected type.

        This handles:
        - NoneType (returns None)
        - str (returns text)
        - bytes (returns content)
        - httpx.Response (returns raw response)
        - BaseModel (parses JSON into model)
        - TypedDict (validates and returns dict)
        - List types
        - Other types (attempts JSON parsing)
        """
        cast_to = to if to is not None else self._cast_to

        # If already parsed and no override type, return cached
        if self._parsed is not None and to is None:
            return self._parsed

        parsed = self._parse_raw(cast_to=cast_to)

        if to is None:
            self._parsed = parsed

        return parsed

    def _parse_raw(self, *, cast_to: type[_T]) -> _T:
        """Internal method to do the actual parsing."""

        if cast_to is NoneType:
            return cast(_T, None)

        response = self.http_response

        if cast_to == str:
            return cast(_T, response.text)

        if cast_to == bytes:
            return cast(_T, response.content)

        if cast_to == httpx.Response:
            return cast(_T, response)

        if cast_to == bool:
            # Some APIs return "true"/"false" as text
            text = response.text.strip().lower()
            return cast(_T, text == "true" or text == "1")

        if cast_to == int:
            return cast(_T, int(response.text))

        if cast_to == float:
            return cast(_T, float(response.text))

        content_type = response.headers.get("content-type", "")

        # For JSON responses
        if "application/json" in content_type or self._is_likely_json(response):
            data = response.json()
            return self._parse_data(data=data, cast_to=cast_to)

        # Binary response types
        if cast_to == BinaryAPIResponse or cast_to == AsyncBinaryAPIResponse:
            return cast(_T, response)

        # Fallback: try parsing as JSON anyway
        try:
            data = response.json()
            return self._parse_data(data=data, cast_to=cast_to)
        except Exception:
            # If everything else fails, return the text
            return cast(_T, response.text)

    def _is_likely_json(self, response: httpx.Response) -> bool:
        """Heuristic to check if a response is likely JSON."""
        text = response.text.strip()
        if not text:
            return False
        return text[0] in ("{", "[", '"') or text in ("true", "false", "null")

    def _parse_data(self, *, data: object, cast_to: type[_T]) -> _T:
        """Parse already-deserialized data into the target type."""

        # Check for model builder protocol
        if inspect.isclass(cast_to) and issubclass(cast_to, ModelBuilderProtocol):
            return cast(_T, cast_to.build(response=self.http_response, data=data))

        # BaseModel
        if is_basemodel(cast_to):
            if isinstance(data, Mapping):
                return model_parse(cast_to, data)  # type: ignore[arg-type]
            if isinstance(data, (list, tuple)):
                return model_parse(cast_to, data)  # type: ignore[arg-type]
            return cast(_T, data)

        # TypedDict
        if is_typeddict(cast_to):
            if isinstance(data, Mapping):
                return cast(_T, data)
            return cast(_T, data)

        # Lists
        origin = get_origin(cast_to)
        if origin is list:
            inner_type = get_args(cast_to)
            if inner_type and isinstance(data, list):
                inner = inner_type[0]
                if is_basemodel(inner):
                    return cast(_T, [model_parse(inner, item) if isinstance(item, Mapping) else item for item in data])
            return cast(_T, data)

        # Generic fallback
        if isinstance(data, cast_to):
            return data

        return cast(_T, data)


class APIResponse(BaseAPIResponse[_T]):
    """Synchronous API response wrapper.

    Provides access to the parsed response data, headers, status code, etc.
    The response body is eagerly read and parsed.
    """

    def parse(self) -> _T:
        """Parse the response body and return the result.

        Caches the result for subsequent calls.
        """
        return self._parse()

    @override
    def __repr__(self) -> str:
        return (
            f"APIResponse(status_code={self.status_code}, "
            f"url={self.url}, "
            f"content_type={self.headers.get('content-type')})"
        )


class AsyncAPIResponse(BaseAPIResponse[_T]):
    """Asynchronous API response wrapper.

    Similar to APIResponse but for async usage.
    """

    async def parse(self) -> _T:
        """Parse the response body and return the result.

        Caches the result for subsequent calls.
        """
        return self._parse()

    @override
    def __repr__(self) -> str:
        return (
            f"AsyncAPIResponse(status_code={self.status_code}, "
            f"url={self.url}, "
            f"content_type={self.headers.get('content-type')})"
        )


class BinaryAPIResponse(APIResponse[bytes]):
    """A synchronous API response containing binary data.

    The response content is available as bytes.
    """

    @property
    def content(self) -> bytes:
        return self.http_response.content

    def write_to_file(self, path: str | os.PathLike[str]) -> None:
        """Write the binary response content to a file.

        Args:
            path: The file path to write to.
        """
        with open(path, "wb") as f:
            for chunk in self.http_response.iter_bytes():
                f.write(chunk)

    @override
    def __repr__(self) -> str:
        return (
            f"BinaryAPIResponse(status_code={self.status_code}, "
            f"content_length={len(self.content)})"
        )


class AsyncBinaryAPIResponse(AsyncAPIResponse[bytes]):
    """An asynchronous API response containing binary data."""

    @property
    def content(self) -> bytes:
        return self.http_response.content

    async def write_to_file(self, path: str | os.PathLike[str]) -> None:
        """Write the binary response content to a file.

        Args:
            path: The file path to write to.
        """
        with open(path, "wb") as f:
            async for chunk in self.http_response.aiter_bytes():
                f.write(chunk)

    @override
    def __repr__(self) -> str:
        return (
            f"AsyncBinaryAPIResponse(status_code={self.status_code}, "
            f"content_length={len(self.content)})"
        )


class StreamedBinaryAPIResponse:
    """A synchronous streaming binary response.

    Unlike BinaryAPIResponse, this does not read the entire body into memory.
    Instead, it provides an iterator over the response bytes.
    """

    http_response: httpx.Response

    def __init__(
        self,
        *,
        response: httpx.Response,
        **kwargs: Any,
    ) -> None:
        self.http_response = response

    @property
    def headers(self) -> httpx.Headers:
        return self.http_response.headers

    @property
    def status_code(self) -> int:
        return self.http_response.status_code

    @property
    def url(self) -> httpx.URL:
        return self.http_response.url

    @property
    def method(self) -> str:
        return self.http_response.request.method

    @property
    def content(self) -> bytes:
        return self.http_response.content

    @property
    def text(self) -> str:
        return self.http_response.text

    def json(self, **kwargs: Any) -> Any:
        return self.http_response.json(**kwargs)

    def read(self) -> bytes:
        return self.http_response.read()

    def iter_bytes(self, chunk_size: int | None = None) -> Iterator[bytes]:
        return self.http_response.iter_bytes(chunk_size)

    def iter_text(self, chunk_size: int | None = None) -> Iterator[str]:
        return self.http_response.iter_text(chunk_size)

    def iter_lines(self) -> Iterator[str]:
        return self.http_response.iter_lines()

    def write_to_file(self, path: str | os.PathLike[str]) -> None:
        """Write the streaming response to a file.

        Args:
            path: The file path to write to.
        """
        with open(path, "wb") as f:
            for chunk in self.http_response.iter_bytes():
                f.write(chunk)

    def close(self) -> None:
        self.http_response.close()

    def __enter__(self) -> StreamedBinaryAPIResponse:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    @override
    def __repr__(self) -> str:
        return (
            f"StreamedBinaryAPIResponse(status_code={self.status_code}, "
            f"url={self.url})"
        )


class AsyncStreamedBinaryAPIResponse:
    """An asynchronous streaming binary response.

    Provides async iteration over the response bytes.
    """

    http_response: httpx.Response

    def __init__(
        self,
        *,
        response: httpx.Response,
        **kwargs: Any,
    ) -> None:
        self.http_response = response

    @property
    def headers(self) -> httpx.Headers:
        return self.http_response.headers

    @property
    def status_code(self) -> int:
        return self.http_response.status_code

    @property
    def url(self) -> httpx.URL:
        return self.http_response.url

    @property
    def method(self) -> str:
        return self.http_response.request.method

    @property
    def content(self) -> bytes:
        return self.http_response.content

    @property
    def text(self) -> str:
        return self.http_response.text

    def json(self, **kwargs: Any) -> Any:
        return self.http_response.json(**kwargs)

    async def read(self) -> bytes:
        return await self.http_response.aread()

    async def iter_bytes(self, chunk_size: int | None = None) -> AsyncIterator[bytes]:
        async for chunk in self.http_response.aiter_bytes(chunk_size):
            yield chunk

    async def iter_text(self, chunk_size: int | None = None) -> AsyncIterator[str]:
        async for chunk in self.http_response.aiter_text(chunk_size):
            yield chunk

    async def iter_lines(self) -> AsyncIterator[str]:
        async for line in self.http_response.aiter_lines():
            yield line

    async def write_to_file(self, path: str | os.PathLike[str]) -> None:
        """Write the streaming response to a file.

        Args:
            path: The file path to write to.
        """
        with open(path, "wb") as f:
            async for chunk in self.http_response.aiter_bytes():
                f.write(chunk)

    async def close(self) -> None:
        await self.http_response.aclose()

    async def __aenter__(self) -> AsyncStreamedBinaryAPIResponse:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    @override
    def __repr__(self) -> str:
        return (
            f"AsyncStreamedBinaryAPIResponse(status_code={self.status_code}, "
            f"url={self.url})"
        )


# ---- Response wrapper helpers ----
# These are used by the resource classes to wrap the response methods
# (e.g. `.with_raw_response` and `.with_streaming_response`).


def to_raw_response_wrapper(
    func: Callable[_P, _T],
) -> Callable[_P, APIResponse[_T]]:
    """Wrap a sync function to return an APIResponse instead of the parsed result.

    The raw response includes the full httpx.Response alongside the parsed data.
    """

    @functools.wraps(func)
    def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> APIResponse[_T]:
        kwargs["extra_headers"] = {
            **(cast(Mapping[str, str], kwargs.get("extra_headers")) or {}),
            "X-Stainless-Raw-Response": "true",
        }
        return cast(APIResponse[_T], func(*args, **kwargs))

    return wrapper


def to_streamed_response_wrapper(
    func: Callable[_P, _T],
) -> Callable[_P, APIResponse[_T]]:
    """Wrap a sync function to return a streamed (non-eagerly-read) response.

    The response body is not read until explicitly requested.
    """

    @functools.wraps(func)
    def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> APIResponse[_T]:
        kwargs["extra_headers"] = {
            **(cast(Mapping[str, str], kwargs.get("extra_headers")) or {}),
            "X-Stainless-Stream-Response": "true",
        }
        return cast(APIResponse[_T], func(*args, **kwargs))

    return wrapper


def async_to_raw_response_wrapper(
    func: Callable[_P, Awaitable[_T]],
) -> Callable[_P, Awaitable[AsyncAPIResponse[_T]]]:
    """Wrap an async function to return an AsyncAPIResponse instead of the parsed result."""

    @functools.wraps(func)
    async def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> AsyncAPIResponse[_T]:
        kwargs["extra_headers"] = {
            **(cast(Mapping[str, str], kwargs.get("extra_headers")) or {}),
            "X-Stainless-Raw-Response": "true",
        }
        return cast(AsyncAPIResponse[_T], await func(*args, **kwargs))

    return wrapper


def async_to_streamed_response_wrapper(
    func: Callable[_P, Awaitable[_T]],
) -> Callable[_P, Awaitable[AsyncAPIResponse[_T]]]:
    """Wrap an async function to return a streamed (non-eagerly-read) async response."""

    @functools.wraps(func)
    async def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> AsyncAPIResponse[_T]:
        kwargs["extra_headers"] = {
            **(cast(Mapping[str, str], kwargs.get("extra_headers")) or {}),
            "X-Stainless-Stream-Response": "true",
        }
        return cast(AsyncAPIResponse[_T], await func(*args, **kwargs))

    return wrapper


_SyncResponseT = TypeVar("_SyncResponseT")
_AsyncResponseT = TypeVar("_AsyncResponseT")


def to_custom_raw_response_wrapper(
    func: Callable[_P, Any],
    response_cls: type[_SyncResponseT],
) -> Callable[_P, _SyncResponseT]:
    """Wrap a sync function to return a custom response type (e.g., BinaryAPIResponse).

    Used for endpoints that return specialized response types.
    """

    @functools.wraps(func)
    def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _SyncResponseT:
        kwargs["extra_headers"] = {
            **(cast(Mapping[str, str], kwargs.get("extra_headers")) or {}),
            "X-Stainless-Raw-Response": "true",
        }
        return cast(_SyncResponseT, func(*args, **kwargs))

    return wrapper


def to_custom_streamed_response_wrapper(
    func: Callable[_P, Any],
    response_cls: type[_SyncResponseT],
) -> Callable[_P, _SyncResponseT]:
    """Wrap a sync function to return a custom streamed response type
    (e.g., StreamedBinaryAPIResponse).
    """

    @functools.wraps(func)
    def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _SyncResponseT:
        kwargs["extra_headers"] = {
            **(cast(Mapping[str, str], kwargs.get("extra_headers")) or {}),
            "X-Stainless-Stream-Response": "true",
        }
        return cast(_SyncResponseT, func(*args, **kwargs))

    return wrapper


def async_to_custom_raw_response_wrapper(
    func: Callable[_P, Awaitable[Any]],
    response_cls: type[_AsyncResponseT],
) -> Callable[_P, Awaitable[_AsyncResponseT]]:
    """Wrap an async function to return a custom response type (e.g., AsyncBinaryAPIResponse)."""

    @functools.wraps(func)
    async def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _AsyncResponseT:
        kwargs["extra_headers"] = {
            **(cast(Mapping[str, str], kwargs.get("extra_headers")) or {}),
            "X-Stainless-Raw-Response": "true",
        }
        return cast(_AsyncResponseT, await func(*args, **kwargs))

    return wrapper


def async_to_custom_streamed_response_wrapper(
    func: Callable[_P, Awaitable[Any]],
    response_cls: type[_AsyncResponseT],
) -> Callable[_P, Awaitable[_AsyncResponseT]]:
    """Wrap an async function to return a custom streamed async response type
    (e.g., AsyncStreamedBinaryAPIResponse).
    """

    @functools.wraps(func)
    async def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _AsyncResponseT:
        kwargs["extra_headers"] = {
            **(cast(Mapping[str, str], kwargs.get("extra_headers")) or {}),
            "X-Stainless-Stream-Response": "true",
        }
        return cast(_AsyncResponseT, await func(*args, **kwargs))

    return wrapper
