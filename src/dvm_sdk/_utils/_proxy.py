from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

_T = TypeVar("_T")


class LazyProxy(ABC, Generic[_T]):
    """A proxy object that lazily loads its target on first access.

    This is useful for deferring expensive imports or object construction
    until the object is actually used.

    Subclasses must implement the `__load__` method which returns the
    actual object to proxy.
    """

    def __init__(self) -> None:
        # Use object.__setattr__ to avoid triggering __setattr__ which would
        # try to proxy to the not-yet-loaded target
        object.__setattr__(self, "__target__", None)
        object.__setattr__(self, "__loaded__", False)

    @abstractmethod
    def __load__(self) -> _T:
        """Load and return the proxied object.

        This method is called once on first access and the result is cached.
        """
        ...

    def _load(self) -> _T:
        """Internal method to load the target, with caching."""
        if not object.__getattribute__(self, "__loaded__"):
            target = self.__load__()
            object.__setattr__(self, "__target__", target)
            object.__setattr__(self, "__loaded__", True)
        return object.__getattribute__(self, "__target__")  # type: ignore[no-any-return]

    def __getattr__(self, name: str) -> Any:
        return getattr(self._load(), name)

    def __setattr__(self, name: str, value: Any) -> None:
        setattr(self._load(), name, value)

    def __delattr__(self, name: str) -> None:
        delattr(self._load(), name)

    def __repr__(self) -> str:
        try:
            return repr(self._load())
        except Exception:
            return f"<LazyProxy (unloaded)>"

    def __str__(self) -> str:
        return str(self._load())

    def __dir__(self) -> list[str]:
        return dir(self._load())

    def __eq__(self, other: object) -> bool:
        return self._load() == other

    def __ne__(self, other: object) -> bool:
        return self._load() != other

    def __hash__(self) -> int:
        return hash(self._load())

    def __bool__(self) -> bool:
        return bool(self._load())

    def __len__(self) -> int:
        return len(self._load())  # type: ignore[arg-type]

    def __iter__(self) -> Any:
        return iter(self._load())  # type: ignore[call-overload]

    def __contains__(self, item: object) -> bool:
        return item in self._load()  # type: ignore[operator]

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        return self._load()(*args, **kwargs)  # type: ignore[operator]

    def __getitem__(self, key: Any) -> Any:
        return self._load()[key]  # type: ignore[index]

    def __setitem__(self, key: Any, value: Any) -> None:
        self._load()[key] = value  # type: ignore[index]

    def __delitem__(self, key: Any) -> None:
        del self._load()[key]  # type: ignore[arg-type]

    def __instancecheck__(self, instance: object) -> bool:
        return isinstance(instance, type(self._load()))

    def __subclasscheck__(self, subclass: type) -> bool:
        return issubclass(subclass, type(self._load()))
