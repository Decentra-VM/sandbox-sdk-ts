from __future__ import annotations

import sys
from typing import TYPE_CHECKING, Any

# Python version detection
PYTHON_VERSION = sys.version_info

# Python 3.10+ has native union syntax (X | Y)
HAS_NATIVE_UNION_SYNTAX = PYTHON_VERSION >= (3, 10)

# Python 3.11+ has native ExceptionGroup and TaskGroup
HAS_EXCEPTION_GROUP = PYTHON_VERSION >= (3, 11)

# Python 3.12+ has native override decorator
HAS_NATIVE_OVERRIDE = PYTHON_VERSION >= (3, 12)


def typed_cache(func: Any) -> Any:
    """A typed version of functools.cache that preserves type information.

    Falls back to functools.lru_cache(maxsize=None) on Python < 3.9.
    """
    import functools

    if hasattr(functools, "cache"):
        return functools.cache(func)
    return functools.lru_cache(maxsize=None)(func)


def get_origin(tp: type) -> type | None:
    """Cross-version get_origin that works with Python 3.8+.

    Uses typing_extensions.get_origin for consistency.
    """
    from typing_extensions import get_origin as _get_origin

    return _get_origin(tp)


def get_args(tp: type) -> tuple[type, ...]:
    """Cross-version get_args that works with Python 3.8+.

    Uses typing_extensions.get_args for consistency.
    """
    from typing_extensions import get_args as _get_args

    return _get_args(tp)


def is_union(tp: type | None) -> bool:
    """Check if a type is a Union type, handling both old-style and new-style unions."""
    from typing import Union
    from typing_extensions import get_origin

    origin = get_origin(tp)
    if origin is Union:
        return True

    # Python 3.10+ has types.UnionType for X | Y syntax
    if PYTHON_VERSION >= (3, 10):
        import types

        if isinstance(tp, types.UnionType):
            return True

    return False


def is_typeddict(tp: type) -> bool:
    """Check if a type is a TypedDict.

    Works across Python versions by using typing_extensions.
    """
    from typing_extensions import is_typeddict as _is_typeddict

    return _is_typeddict(tp)


def model_json(model: Any, *, indent: int | None = None) -> str:
    """Serialize a pydantic model to JSON, compatible with v1 and v2."""
    import pydantic

    if int(pydantic.VERSION.split(".")[0]) >= 2:
        return model.model_dump_json(indent=indent)
    return model.json(indent=indent)  # type: ignore[union-attr]


def model_dump(model: Any, **kwargs: Any) -> dict[str, Any]:
    """Dump a pydantic model to dict, compatible with v1 and v2."""
    import pydantic

    if int(pydantic.VERSION.split(".")[0]) >= 2:
        return model.model_dump(**kwargs)  # type: ignore[no-any-return]
    return model.dict(**kwargs)  # type: ignore[no-any-return, union-attr]


def model_validate(model_class: type, data: Any) -> Any:
    """Validate data against a pydantic model, compatible with v1 and v2."""
    import pydantic

    if int(pydantic.VERSION.split(".")[0]) >= 2:
        return model_class.model_validate(data)  # type: ignore[union-attr]
    return model_class.parse_obj(data)  # type: ignore[union-attr]
