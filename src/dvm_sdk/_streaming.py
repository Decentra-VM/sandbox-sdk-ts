# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

import json
from typing import (
    TYPE_CHECKING,
    Any,
    Generic,
    Iterator,
    AsyncIterator,
    TypeVar,
    Callable,
    Optional,
)
from typing_extensions import Self, override

import httpx

_T = TypeVar("_T")


class ServerSentEvent:
    """Represents a server-sent event (SSE)."""

    def __init__(
        self,
        *,
        event: str | None = None,
        data: str | None = None,
        id: str | None = None,
        retry: int | None = None,
    ) -> None:
        self.event = event
        self.data = data
        self.id = id
        self.retry = retry

    def json(self) -> Any:
        """Parse the data field as JSON."""
        if self.data is None:
            return None
        return json.loads(self.data)

    @override
    def __repr__(self) -> str:
        return f"ServerSentEvent(event={self.event!r}, data={self.data!r}, id={self.id!r})"


class SSEDecoder:
    """Decoder for Server-Sent Events stream."""

    _event: str | None
    _data: list[str]
    _last_event_id: str | None
    _retry: int | None

    def __init__(self) -> None:
        self._event = None
        self._data = []
        self._last_event_id = None
        self._retry = None

    def iter(self, iterator: Iterator[str]) -> Iterator[ServerSentEvent]:
        """Decode an iterator of lines into SSE events."""
        for line in iterator:
            line = line.rstrip("\n").rstrip("\r")
            sse = self.decode(line)
            if sse is not None:
                yield sse

    async def aiter(self, iterator: AsyncIterator[str]) -> AsyncIterator[ServerSentEvent]:
        """Decode an async iterator of lines into SSE events."""
        async for line in iterator:
            line = line.rstrip("\n").rstrip("\r")
            sse = self.decode(line)
            if sse is not None:
                yield sse

    def decode(self, line: str) -> ServerSentEvent | None:
        """Process a single line, returning an event if the line is empty (event boundary)."""
        # Empty line means dispatch event
        if not line:
            if not self._data and self._event is None:
                return None
            sse = ServerSentEvent(
                event=self._event,
                data="\n".join(self._data),
                id=self._last_event_id,
                retry=self._retry,
            )
            # Reset state for next event
            self._event = None
            self._data = []
            self._retry = None
            return sse

        # Lines starting with : are comments
        if line.startswith(":"):
            return None

        if ":" in line:
            field, _, value = line.partition(":")
            # Remove leading space from value
            if value.startswith(" "):
                value = value[1:]
        else:
            field = line
            value = ""

        if field == "event":
            self._event = value
        elif field == "data":
            self._data.append(value)
        elif field == "id":
            if "\0" not in value:
                self._last_event_id = value
        elif field == "retry":
            try:
                self._retry = int(value)
            except (ValueError, OverflowError):
                pass

        return None


class SSEBytesDecoder:
    """Decoder for SSE from a byte stream, handling line splitting."""

    _buffer: str
    _sse_decoder: SSEDecoder

    def __init__(self) -> None:
        self._buffer = ""
        self._sse_decoder = SSEDecoder()

    def iter_bytes(self, iterator: Iterator[bytes]) -> Iterator[ServerSentEvent]:
        """Decode an iterator of bytes into SSE events."""
        for chunk in iterator:
            self._buffer += chunk.decode("utf-8")
            lines = self._buffer.split("\n")
            # Last element might be incomplete
            self._buffer = lines.pop()
            for line in lines:
                sse = self._sse_decoder.decode(line.rstrip("\r"))
                if sse is not None:
                    yield sse
        # Handle any remaining buffer
        if self._buffer:
            sse = self._sse_decoder.decode(self._buffer.rstrip("\r"))
            if sse is not None:
                yield sse
            # Final dispatch with empty line
            sse = self._sse_decoder.decode("")
            if sse is not None:
                yield sse

    async def aiter_bytes(self, iterator: AsyncIterator[bytes]) -> AsyncIterator[ServerSentEvent]:
        """Decode an async iterator of bytes into SSE events."""
        async for chunk in iterator:
            self._buffer += chunk.decode("utf-8")
            lines = self._buffer.split("\n")
            self._buffer = lines.pop()
            for line in lines:
                sse = self._sse_decoder.decode(line.rstrip("\r"))
                if sse is not None:
                    yield sse
        if self._buffer:
            sse = self._sse_decoder.decode(self._buffer.rstrip("\r"))
            if sse is not None:
                yield sse
            sse = self._sse_decoder.decode("")
            if sse is not None:
                yield sse


class Stream(Generic[_T]):
    """Provides the core interface to iterate over a synchronous stream response."""

    response: httpx.Response

    _decoder: SSEBytesDecoder
    _cast_to: type[_T]
    _client: Any  # Avoid circular import with the actual client type
    _iterator: Iterator[_T] | None

    def __init__(
        self,
        *,
        cast_to: type[_T],
        response: httpx.Response,
        client: Any,
    ) -> None:
        self.response = response
        self._cast_to = cast_to
        self._client = client
        self._decoder = SSEBytesDecoder()
        self._iterator = None

    def _iter_events(self) -> Iterator[ServerSentEvent]:
        """Iterate over the SSE events in the response."""
        yield from self._decoder.iter_bytes(self.response.iter_bytes())

    def __next__(self) -> _T:
        if self._iterator is None:
            self._iterator = self.__iter__()
        return next(self._iterator)

    def __iter__(self) -> Iterator[_T]:
        for sse in self._iter_events():
            if sse.data:
                if sse.data == "[DONE]":
                    break

                if self._cast_to is str:
                    yield sse.data  # type: ignore[misc]
                else:
                    data = json.loads(sse.data)
                    if isinstance(data, self._cast_to):
                        yield data
                    else:
                        yield self._cast_to(**data) if isinstance(data, dict) else data  # type: ignore[call-arg]

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the response and release the connection."""
        self.response.close()

    def __stream__(self) -> Iterator[_T]:
        """Alias for __iter__ for compatibility."""
        yield from self.__iter__()


class AsyncStream(Generic[_T]):
    """Provides the core interface to iterate over an asynchronous stream response."""

    response: httpx.Response

    _decoder: SSEBytesDecoder
    _cast_to: type[_T]
    _client: Any
    _iterator: AsyncIterator[_T] | None

    def __init__(
        self,
        *,
        cast_to: type[_T],
        response: httpx.Response,
        client: Any,
    ) -> None:
        self.response = response
        self._cast_to = cast_to
        self._client = client
        self._decoder = SSEBytesDecoder()
        self._iterator = None

    async def _iter_events(self) -> AsyncIterator[ServerSentEvent]:
        async for sse in self._decoder.aiter_bytes(self.response.aiter_bytes()):
            yield sse

    async def __anext__(self) -> _T:
        if self._iterator is None:
            self._iterator = self.__aiter__()
        return await self._iterator.__anext__()

    async def __aiter__(self) -> AsyncIterator[_T]:
        async for sse in self._iter_events():
            if sse.data:
                if sse.data == "[DONE]":
                    break

                if self._cast_to is str:
                    yield sse.data  # type: ignore[misc]
                else:
                    data = json.loads(sse.data)
                    if isinstance(data, self._cast_to):
                        yield data
                    else:
                        yield self._cast_to(**data) if isinstance(data, dict) else data  # type: ignore[call-arg]

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the response and release the connection."""
        await self.response.aclose()

    async def __astream__(self) -> AsyncIterator[_T]:
        """Alias for __aiter__ for compatibility."""
        async for item in self.__aiter__():
            yield item
