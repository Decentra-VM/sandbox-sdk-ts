# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

import io
import os
import pathlib
from typing import Any, Mapping, Optional, Sequence, Tuple, Union, overload
from typing_extensions import TypeGuard

import httpx

from ._types import (
    FileContent,
    FileTypes,
    HttpxRequestFiles,
    RequestFiles,
)


def is_file_content(obj: object) -> TypeGuard[FileContent]:
    """Check if the given object could be used as file content for uploads.

    Checks for:
    - bytes
    - io.IOBase (file-like objects with read/write methods)
    - os.PathLike (path objects)
    """
    return isinstance(obj, (bytes, io.IOBase, os.PathLike))


def is_mapping(obj: object) -> TypeGuard[Mapping[str, object]]:
    """Check if the given object is a Mapping type."""
    return isinstance(obj, Mapping)


def assert_is_file_content(obj: object, *, key: str | None = None) -> None:
    """Assert that the given object is valid file content.

    Raises:
        TypeError: If the object is not valid file content.
    """
    if not is_file_content(obj):
        prefix = f"Expected file content type for `{key}`" if key else "Expected file content type"
        raise TypeError(
            f"{prefix}, but got {type(obj)} instead. "
            f"File content must be bytes, a file-like object (IO[bytes]), or a path (os.PathLike)."
        )


def _read_file_content(content: FileContent) -> bytes:
    """Read file content to bytes."""
    if isinstance(content, bytes):
        return content
    if isinstance(content, os.PathLike):
        with open(content, "rb") as f:
            return f.read()
    # Must be IO[bytes]
    return content.read()


def _transform_file(file: FileTypes) -> tuple[Optional[str], bytes, Optional[str], Optional[Mapping[str, str]]]:
    """Transform a FileTypes value into a normalized (filename, content, content_type, headers) tuple."""
    if is_file_content(file):
        # Just file content, no metadata
        filename: Optional[str] = None
        if isinstance(file, os.PathLike):
            filename = os.path.basename(str(file))
        return (filename, _read_file_content(file), None, None)

    if isinstance(file, tuple):
        if len(file) == 2:
            name, content = file  # type: ignore[misc]
            return (name, _read_file_content(content), None, None)
        elif len(file) == 3:
            name, content, content_type = file  # type: ignore[misc]
            return (name, _read_file_content(content), content_type, None)
        elif len(file) == 4:
            name, content, content_type, headers = file  # type: ignore[misc]
            return (name, _read_file_content(content), content_type, headers)

    raise TypeError(f"Unexpected file type: {type(file)}")


def to_httpx_files(
    files: RequestFiles | None,
) -> HttpxRequestFiles | None:
    """Convert our file types to the httpx expected format.

    Args:
        files: Files to convert, either as a mapping or a sequence of (key, file) tuples.

    Returns:
        Files in httpx format, or None if input is None.
    """
    if files is None:
        return None

    if isinstance(files, Mapping):
        result: list[tuple[str, Any]] = []
        for key, file in files.items():
            name, content, content_type, _headers = _transform_file(file)
            if content_type is not None:
                result.append((key, (name, content, content_type)))
            elif name is not None:
                result.append((key, (name, content)))
            else:
                result.append((key, content))
        return result

    # Sequence of (key, file) pairs
    result_list: list[tuple[str, Any]] = []
    for key, file in files:
        name, content, content_type, _headers = _transform_file(file)
        if content_type is not None:
            result_list.append((key, (name, content, content_type)))
        elif name is not None:
            result_list.append((key, (name, content)))
        else:
            result_list.append((key, content))
    return result_list


async def async_to_httpx_files(
    files: RequestFiles | None,
) -> HttpxRequestFiles | None:
    """Async version of to_httpx_files.

    For now this is identical to the sync version since file reading
    operations are typically fast enough. In the future this could
    use aiofiles or similar for truly async I/O.

    Args:
        files: Files to convert.

    Returns:
        Files in httpx format, or None if input is None.
    """
    return to_httpx_files(files)
