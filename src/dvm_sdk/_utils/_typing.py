from __future__ import annotations

import sys
from typing import Any, Union, TypeVar, cast
from typing_extensions import Annotated, get_args, get_origin

_T = TypeVar("_T")


def is_annotated_type(tp: type) -> bool:
    """Check if a type is an Annotated type."""
    return get_origin(tp) is Annotated


def strip_annotated_type(tp: type) -> type:
    """If the type is Annotated[X, ...], return X. Otherwise return tp as-is."""
    if get_origin(tp) is Annotated:
        args = get_args(tp)
        if args:
            return args[0]  # type: ignore[no-any-return]
    return tp


def extract_type_arg(tp: type, index: int = 0) -> type:
    """Extract a type argument from a generic type.

    For example:
        extract_type_arg(List[int], 0) -> int
        extract_type_arg(Dict[str, int], 1) -> int
        extract_type_arg(Annotated[int, ...], 0) -> int
    """
    args = get_args(tp)
    if not args:
        raise TypeError(f"Expected a generic type with at least {index + 1} argument(s), got {tp}")
    if index >= len(args):
        raise TypeError(f"Type {tp} only has {len(args)} argument(s), but index {index} was requested")
    return args[index]  # type: ignore[no-any-return]


def extract_type_var_from_base(
    tp: type,
    *,
    generic_bases: tuple[type, ...],
    index: int = 0,
) -> type | None:
    """Extract a TypeVar's concrete type from a class that inherits from a generic base.

    Walks through the class's MRO and original bases to find the concrete type
    that was passed to the generic base class.
    """
    for base in getattr(tp, "__orig_bases__", []):
        origin = get_origin(base)
        if origin is not None and origin in generic_bases:
            args = get_args(base)
            if args and index < len(args):
                return args[index]  # type: ignore[no-any-return]
    return None


def is_union_type(tp: type) -> bool:
    """Check if a type is a Union type."""
    return get_origin(tp) is Union


def is_type_alias(tp: type) -> bool:
    """Check if a type is a TypeAlias (typing_extensions)."""
    try:
        from typing_extensions import TypeAliasType

        return isinstance(tp, TypeAliasType)
    except ImportError:
        return False


def is_required_type(tp: type) -> bool:
    """Check if a type is typing.Required or typing_extensions.Required."""
    try:
        from typing_extensions import Required, get_origin

        return get_origin(tp) is Required
    except ImportError:
        return False


def is_not_required_type(tp: type) -> bool:
    """Check if a type is typing.NotRequired or typing_extensions.NotRequired."""
    try:
        from typing_extensions import NotRequired, get_origin

        return get_origin(tp) is NotRequired
    except ImportError:
        return False


def is_list_type(tp: type) -> bool:
    """Check if a type is a List type."""
    origin = get_origin(tp)
    return origin is list


def is_dict_type(tp: type) -> bool:
    """Check if a type is a Dict type."""
    origin = get_origin(tp)
    return origin is dict


def is_iterable_type(tp: type) -> bool:
    """Check if a type is an Iterable type."""
    from typing import Iterable

    origin = get_origin(tp)
    return origin is Iterable or origin is list or origin is tuple


def is_literal_type(tp: type) -> bool:
    """Check if a type is a Literal type."""
    from typing_extensions import Literal

    return get_origin(tp) is Literal
