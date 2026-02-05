from __future__ import annotations

import io
import pathlib
from typing import Any, Dict, List, Mapping, TypeVar, Union, cast
from datetime import date, datetime
from typing_extensions import Annotated, Required, get_args, get_origin, get_type_hints

from .._types import NOT_GIVEN, NotGiven

_T = TypeVar("_T")


class PropertyInfo:
    """Metadata class used with Annotated to configure how a property
    should be transformed when preparing API request parameters.

    Usage:
        class MyParams(TypedDict):
            my_field: Annotated[str, PropertyInfo(alias="myField")]
    """

    alias: str | None
    format: str | None

    def __init__(
        self,
        *,
        alias: str | None = None,
        format: str | None = None,
    ) -> None:
        self.alias = alias
        self.format = format

    def __repr__(self) -> str:
        return f"PropertyInfo(alias={self.alias!r}, format={self.format!r})"


def maybe_transform(
    data: object,
    expected_type: type,
) -> Any | None:
    """Transform a TypedDict params object for API consumption.

    This function:
    - Strips NotGiven values
    - Applies alias renaming from PropertyInfo annotations
    - Handles format conversions (e.g., dates to ISO strings)
    - Returns None if data is None or NOT_GIVEN

    This is the synchronous version.
    """
    if isinstance(data, NotGiven) or data is None:
        return None

    return _transform(data, expected_type)


async def async_maybe_transform(
    data: object,
    expected_type: type,
) -> Any | None:
    """Transform a TypedDict params object for API consumption.

    Async version of maybe_transform. The actual transformation is not
    async, but this wrapper exists so it can be awaited in async code
    for consistency.
    """
    if isinstance(data, NotGiven) or data is None:
        return None

    return _transform(data, expected_type)


def _transform(data: object, expected_type: type) -> object:
    """Recursively transform data according to the expected type annotations."""
    # Unwrap Annotated types
    stripped_type = _strip_annotated(expected_type)

    if isinstance(data, dict):
        return _transform_typeddict(data, expected_type)

    if isinstance(data, list):
        return _transform_list(data, expected_type)

    # Handle date/datetime formatting
    if isinstance(data, datetime):
        return data.isoformat()

    if isinstance(data, date):
        return data.isoformat()

    return data


def _transform_typeddict(data: dict[str, object], expected_type: type) -> dict[str, object]:
    """Transform a dict according to TypedDict annotations."""
    result: dict[str, object] = {}

    # Try to get type hints for the expected type
    try:
        type_hints = get_type_hints(expected_type, include_extras=True)
    except Exception:
        # If we can't get type hints (e.g., it's not a TypedDict),
        # just do basic transformation
        type_hints = {}

    for key, value in data.items():
        # Skip NotGiven values
        if isinstance(value, NotGiven):
            continue

        # Look up the field's type annotation
        field_type = type_hints.get(key)
        if field_type is not None:
            # Check for PropertyInfo annotation
            info = _get_property_info(field_type)
            output_key = info.alias if info and info.alias else key

            # Get the inner type for further transformation
            inner_type = _strip_annotated(field_type)
            inner_type = _strip_required(inner_type)

            # Transform the value
            transformed = _transform(value, inner_type)

            # Apply format if specified
            if info and info.format:
                transformed = _apply_format(transformed, info.format)

            result[output_key] = transformed
        else:
            # No type info available, pass through with basic transformation
            if isinstance(value, dict):
                result[key] = _transform_typeddict(value, type(None))
            elif isinstance(value, list):
                result[key] = [_transform(item, type(None)) for item in value if not isinstance(item, NotGiven)]
            elif isinstance(value, datetime):
                result[key] = value.isoformat()
            elif isinstance(value, date):
                result[key] = value.isoformat()
            else:
                result[key] = value

    return result


def _transform_list(data: list[object], expected_type: type) -> list[object]:
    """Transform a list according to the expected element type."""
    # Try to get the element type from List[X]
    args = get_args(expected_type)
    if args:
        element_type = args[0]
    else:
        element_type = type(None)

    return [
        _transform(item, element_type)
        for item in data
        if not isinstance(item, NotGiven)
    ]


def _get_property_info(tp: type) -> PropertyInfo | None:
    """Extract PropertyInfo from an Annotated type, if present."""
    if get_origin(tp) is Annotated:
        args = get_args(tp)
        for arg in args[1:]:
            if isinstance(arg, PropertyInfo):
                return arg
    # Also handle Required[Annotated[...]] and similar wrappers
    inner = _strip_required(tp)
    if inner is not tp and get_origin(inner) is Annotated:
        args = get_args(inner)
        for arg in args[1:]:
            if isinstance(arg, PropertyInfo):
                return arg
    return None


def _strip_annotated(tp: type) -> type:
    """Strip Annotated wrapper, returning the inner type."""
    if get_origin(tp) is Annotated:
        args = get_args(tp)
        if args:
            return args[0]  # type: ignore[no-any-return]
    return tp


def _strip_required(tp: type) -> type:
    """Strip Required/NotRequired wrapper, returning the inner type."""
    origin = get_origin(tp)
    try:
        from typing_extensions import Required, NotRequired

        if origin is Required or origin is NotRequired:
            args = get_args(tp)
            if args:
                return args[0]  # type: ignore[no-any-return]
    except ImportError:
        pass
    return tp


def _apply_format(value: object, fmt: str) -> object:
    """Apply a format transformation to a value."""
    if fmt == "iso8601" and isinstance(value, (date, datetime)):
        return value.isoformat()
    if fmt == "date" and isinstance(value, (date, datetime)):
        if isinstance(value, datetime):
            return value.date().isoformat()
        return value.isoformat()
    if fmt == "date-time" and isinstance(value, (date, datetime)):
        return value.isoformat()
    if fmt == "binary" and isinstance(value, (bytes, bytearray)):
        import base64

        return base64.b64encode(value).decode("ascii")
    return value
