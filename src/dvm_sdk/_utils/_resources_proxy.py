from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._proxy import LazyProxy

if TYPE_CHECKING:
    import dvm_sdk


class ResourcesProxy(LazyProxy[Any]):
    """A lazy proxy that defers the import of the `resources` submodule.

    This allows `dvm_sdk.resources` to be accessed as an attribute without
    importing the module eagerly, which helps avoid circular imports and
    speeds up initial package load time.
    """

    def __load__(self) -> Any:
        import dvm_sdk.resources

        return dvm_sdk.resources


# Module-level singleton used by dvm_sdk.__init__
resources = ResourcesProxy()
