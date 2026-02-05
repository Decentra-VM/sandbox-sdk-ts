from __future__ import annotations

import sys
import asyncio
import functools
from typing import Any, TypeVar, Callable, Awaitable

_T = TypeVar("_T")


def _get_event_loop() -> asyncio.AbstractEventLoop:
    """Get or create an event loop for running async code in a sync context."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop is not None and loop.is_running():
        raise RuntimeError(
            "Cannot use sync client in an async context. "
            "Use the async client (AsyncDvmClient) instead, or run the sync "
            "client in a separate thread."
        )

    try:
        return asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop


def asyncify(func: Callable[..., _T]) -> Callable[..., Awaitable[_T]]:
    """Convert a synchronous function to an asynchronous one.

    The function will be run in a thread pool executor via anyio.
    """

    @functools.wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> _T:
        import anyio

        return await anyio.to_thread.run_sync(functools.partial(func, *args, **kwargs))

    return wrapper


def run_sync(coroutine: Awaitable[_T]) -> _T:
    """Run an async coroutine synchronously.

    This is a helper for running async code from a synchronous context.
    It will use the existing event loop if one is available (and not
    already running), or create a new one.

    Note: This cannot be called from within an already-running event loop.
    Use the async client instead in those cases.
    """
    loop = _get_event_loop()
    return loop.run_until_complete(asyncio.ensure_future(coroutine))  # type: ignore[arg-type]


def async_to_sync(func: Callable[..., Awaitable[_T]]) -> Callable[..., _T]:
    """Decorator that wraps an async function so it can be called synchronously.

    The sync wrapper will run the async function using anyio.from_thread.run
    when inside an async context, or asyncio.run() otherwise.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> _T:
        return run_sync(func(*args, **kwargs))

    return wrapper
