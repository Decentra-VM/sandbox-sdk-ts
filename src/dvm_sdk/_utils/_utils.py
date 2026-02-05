from __future__ import annotations

import os
import copy
import inspect
import functools
from typing import (
    IO,
    Any,
    Dict,
    List,
    Type,
    Tuple,
    Union,
    Mapping,
    TypeVar,
    Callable,
    Iterable,
    Optional,
    Sequence,
    cast,
    overload,
)
from pathlib import Path
from typing_extensions import TypeGuard

from .._types import NOT_GIVEN, FileTypes, NotGiven, NotGivenOr, HeadersLike

_T = TypeVar("_T")
CallableT = TypeVar("CallableT", bound=Callable[..., Any])


def is_given(obj: NotGivenOr[_T]) -> TypeGuard[_T]:
    """Return True if the value was explicitly provided (i.e. is not NOT_GIVEN)."""
    return not isinstance(obj, NotGiven)


def is_list(obj: object) -> TypeGuard[list[object]]:
    """Return True if the object is a list."""
    return isinstance(obj, list)


def is_dict(obj: object) -> TypeGuard[dict[str, object]]:
    """Return True if the object is a dict."""
    return isinstance(obj, dict)


def is_mapping(obj: object) -> TypeGuard[Mapping[str, object]]:
    """Return True if the object is a Mapping."""
    return isinstance(obj, Mapping)


def is_iterable(obj: object) -> TypeGuard[Iterable[object]]:
    """Return True if the object is iterable (but not a string or bytes)."""
    return hasattr(obj, "__iter__") and not isinstance(obj, (str, bytes))


def flatten(t: Iterable[Iterable[_T]]) -> list[_T]:
    """Flatten an iterable of iterables into a single list."""
    return [item for sublist in t for item in sublist]


def coerce_integer(val: str) -> int:
    """Coerce a string value to an integer."""
    return int(val)


def coerce_float(val: str) -> float:
    """Coerce a string value to a float."""
    return float(val)


def coerce_boolean(val: str) -> bool:
    """Coerce a string value to a boolean.

    Truthy values: 'true', '1', 'on', 'yes'
    Falsy values: 'false', '0', 'off', 'no'
    """
    lower = val.lower()
    if lower in ("true", "1", "on", "yes"):
        return True
    if lower in ("false", "0", "off", "no"):
        return False
    raise ValueError(f"Could not coerce {val!r} to a boolean")


def strip_not_given(obj: object) -> object:
    """Recursively remove all NotGiven sentinel values from a dict/list structure."""
    if isinstance(obj, dict):
        return {key: strip_not_given(value) for key, value in obj.items() if not isinstance(value, NotGiven)}
    if isinstance(obj, list):
        return [strip_not_given(item) for item in obj if not isinstance(item, NotGiven)]
    return obj


def deepcopy_minimal(obj: _T) -> _T:
    """Attempt a minimal deep copy of the given object.

    For dicts and lists we do a recursive copy to avoid mutating the original.
    For everything else we return the object as-is (since most primitive types
    are immutable).
    """
    if isinstance(obj, dict):
        return cast(_T, {key: deepcopy_minimal(value) for key, value in obj.items()})
    if isinstance(obj, list):
        return cast(_T, [deepcopy_minimal(item) for item in obj])
    # For other types just return as-is; we don't need to deep copy immutable types
    return obj


def extract_files(
    query: Mapping[str, object],
    *,
    paths: Sequence[Sequence[str]],
) -> list[tuple[str, FileTypes]]:
    """Extract file-like objects from a nested dict structure.

    Walks through the given mapping following the specified paths and returns
    a list of (field_name, file) tuples suitable for passing to httpx as `files`.
    """
    files: list[tuple[str, FileTypes]] = []
    for path in paths:
        _extract_items(query, path, 0, files)
    return files


def _extract_items(
    obj: object,
    path: Sequence[str],
    index: int,
    files: list[tuple[str, FileTypes]],
) -> None:
    if index >= len(path):
        return

    key = path[index]
    is_last = index + 1 == len(path)

    if isinstance(obj, Mapping):
        try:
            value = obj[key]
        except KeyError:
            return

        if is_last:
            if isinstance(value, (str, bytes, IO)) or hasattr(value, "read"):
                # It's a file-like value
                files.append((key, cast(FileTypes, value)))
            elif isinstance(value, (list, tuple)):
                for item in value:
                    if isinstance(item, (str, bytes, IO)) or hasattr(item, "read"):
                        files.append((key, cast(FileTypes, item)))
                    elif isinstance(item, tuple):
                        files.append((key, cast(FileTypes, item)))
        else:
            if isinstance(value, Mapping):
                _extract_items(value, path, index + 1, files)
            elif isinstance(value, (list, tuple)):
                for item in value:
                    _extract_items(item, path, index + 1, files)


def file_from_path(path: str) -> FileTypes:
    """Open a file from the given path and return it as a tuple of (filename, file, content_type).

    The caller is responsible for closing the file handle.
    """
    import mimetypes

    contents = open(path, "rb")  # noqa: SIM115
    p = Path(path)
    content_type, _ = mimetypes.guess_type(str(p))
    if content_type is None:
        content_type = "application/octet-stream"
    return (p.name, contents, content_type)


def get_required_header(headers: HeadersLike, header: str) -> str:
    """Get a required header value from a headers dict.

    Raises ValueError if the header is not found.
    """
    lower_header = header.lower()
    if isinstance(headers, Mapping):
        for key, value in headers.items():
            if key.lower() == lower_header:
                if isinstance(value, str):
                    return value
                raise ValueError(f"Expected header {header!r} to be a string, got {type(value)}")

    raise ValueError(f"Could not find {header!r} in response headers")


def get_async_library() -> str:
    """Determine which async library is currently running.

    Returns one of 'asyncio', 'trio', or 'unknown'.
    """
    try:
        import sniffio

        return sniffio.current_async_library()
    except ImportError:
        return "asyncio"
    except sniffio.AsyncLibraryNotFoundError:
        return "asyncio"


def lru_cache(*, maxsize: int | None = 128) -> Callable[[CallableT], CallableT]:
    """A typed version of functools.lru_cache that preserves type information.

    Unlike the stdlib version, this decorator retains the type signature of the
    wrapped function.
    """

    def decorator(func: CallableT) -> CallableT:
        wrapper = functools.lru_cache(maxsize=maxsize)(func)
        return cast(CallableT, wrapper)

    return decorator


def json_safe(data: object) -> object:
    """Convert data to JSON-safe types."""
    if isinstance(data, (str, int, float, bool, type(None))):
        return data
    if isinstance(data, dict):
        return {key: json_safe(value) for key, value in data.items()}
    if isinstance(data, (list, tuple)):
        return [json_safe(item) for item in data]
    return str(data)


def maybe_coerce_integer(val: str | None) -> int | None:
    """Coerce a string value to an integer, returning None if the input is None."""
    if val is None:
        return None
    return int(val)


def maybe_coerce_float(val: str | None) -> float | None:
    """Coerce a string value to a float, returning None if the input is None."""
    if val is None:
        return None
    return float(val)


def maybe_coerce_boolean(val: str | None) -> bool | None:
    """Coerce a string value to a boolean, returning None if the input is None."""
    if val is None:
        return None
    return coerce_boolean(val)


def required_args(*variants: Sequence[str]) -> Callable[[CallableT], CallableT]:
    """Decorator that validates required arguments based on overloaded signatures.

    This is used to provide better error messages when calling overloaded
    functions with missing required arguments.
    """

    def inner(func: CallableT) -> CallableT:
        params = inspect.signature(func).parameters

        @functools.wraps(func)
        def wrapper(*args: object, **kwargs: object) -> object:
            # Build a set of provided argument names
            given_params: set[str] = set()
            for i, (name, _) in enumerate(params.items()):
                if i < len(args):
                    given_params.add(name)
            given_params.update(kwargs.keys())

            # Check if any variant matches
            matching = False
            for variant in variants:
                if all(param in given_params for param in variant):
                    matching = True
                    break

            if not matching:
                # Build error message
                if len(variants) > 1:
                    msg = "Missing required arguments; Expected either "
                    msg += " or ".join(
                        "(" + ", ".join(f"'{p}'" for p in variant) + ")" for variant in variants
                    )
                else:
                    variant = variants[0]
                    missing = [param for param in variant if param not in given_params]
                    msg = "Missing required arguments: " + ", ".join(f"'{p}'" for p in missing)
                raise TypeError(msg)

            return func(*args, **kwargs)

        return cast(CallableT, wrapper)

    return inner


def quote(string: str, safe: str = "") -> str:
    """Percent-encode a string for use in URLs."""
    from urllib.parse import quote as _quote

    return _quote(string, safe=safe)
