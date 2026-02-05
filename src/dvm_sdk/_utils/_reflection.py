from __future__ import annotations

import inspect
from typing import Any, Callable


def function_has_argument(func: Callable[..., Any], arg_name: str) -> bool:
    """Check if a function (or method) accepts a given keyword argument.

    This inspects the function's signature and returns True if there is a
    parameter with the given name, or if the function accepts **kwargs.
    """
    try:
        sig = inspect.signature(func)
    except (ValueError, TypeError):
        return False

    for name, param in sig.parameters.items():
        if name == arg_name:
            return True
        if param.kind == inspect.Parameter.VAR_KEYWORD:
            # The function has **kwargs, so any keyword arg is accepted
            return True

    return False


def assert_signatures_in_sync(
    source: Callable[..., Any],
    target: Callable[..., Any],
    *,
    exclude: set[str] | None = None,
) -> None:
    """Assert that two callables have compatible signatures.

    This is useful in tests to ensure that wrapper functions stay in sync
    with the functions they wrap.

    Raises AssertionError if the target is missing parameters that exist
    in the source.
    """
    exclude = exclude or set()

    source_sig = inspect.signature(source)
    target_sig = inspect.signature(target)

    source_params = {
        name: param
        for name, param in source_sig.parameters.items()
        if name not in exclude and param.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)
    }

    target_params = {
        name: param
        for name, param in target_sig.parameters.items()
        if name not in exclude and param.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)
    }

    missing_in_target = set(source_params) - set(target_params)
    if missing_in_target:
        raise AssertionError(
            f"The following parameters are missing from {target.__qualname__}: {missing_in_target}"
        )


def get_function_return_type(func: Callable[..., Any]) -> Any:
    """Get the return type annotation of a function, if any.

    Returns None if no return annotation is set.
    """
    hints = getattr(func, "__annotations__", {})
    return hints.get("return")
