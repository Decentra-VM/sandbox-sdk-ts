from __future__ import annotations

from typing import (
    Any,
    Generic,
    TypeVar,
    Iterator,
    AsyncIterator,
    Callable,
)

_T = TypeVar("_T")


def consume_sync_iterator(iterator: Iterator[_T]) -> list[_T]:
    """Consume a synchronous iterator and return all items as a list."""
    return list(iterator)


async def consume_async_iterator(iterator: AsyncIterator[_T]) -> list[_T]:
    """Consume an asynchronous iterator and return all items as a list."""
    items: list[_T] = []
    async for item in iterator:
        items.append(item)
    return items
