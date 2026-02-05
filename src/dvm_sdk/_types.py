# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

from os import PathLike
from typing import (
    IO,
    TYPE_CHECKING,
    Any,
    Dict,
    List,
    Type,
    Tuple,
    Union,
    Mapping,
    TypeVar,
    Optional,
    Sequence,
)
from typing_extensions import (
    Set,
    Literal,
    Protocol,
    Required,
    Annotated,
    TypeAlias,
    TypedDict,
    override,
    runtime_checkable,
)

import httpx
import pydantic

Transport = httpx.BaseTransport
AsyncTransport = httpx.AsyncBaseTransport
ProxiesDict = Dict[str, Union[Transport, str]]
ProxiesTypes = Union[str, Transport, ProxiesDict]
Timeout = Union[float, httpx.Timeout, None]

if TYPE_CHECKING:
    NoneType: Type[None]
else:
    NoneType = type(None)


class _NotGiven:
    """
    A sentinel singleton class used to distinguish omitted keyword arguments
    from those passed in with an explicit value of `None`.

    For example:

    ```py
    def get(timeout: Union[int, _NotGiven] = NOT_GIVEN) -> Response: ...

    get(timeout=1)  # 1s timeout
    get(timeout=NOT_GIVEN)  # default timeout behavior
    get()  # default timeout behavior
    ```

    All _comparisons_ to `NOT_GIVEN` will return `False`:

    ```py
    not_given is NOT_GIVEN  # True
    not_given == NOT_GIVEN  # True
    ```
    """

    def __bool__(self) -> Literal[False]:
        return False

    @override
    def __repr__(self) -> str:
        return "NOT_GIVEN"


NotGiven = _NotGiven


NOT_GIVEN = NotGiven()


def not_given() -> NotGiven:
    """Helper to return the NOT_GIVEN sentinel value."""
    return NOT_GIVEN


class _Omit:
    """In certain situations you need to be able to represent a case where a default value has
    to be explicitly removed and `None` is not an appropriate substitute, for example:

    ```py
    # as the default `Content-Type` header is `application/json` that will be sent
    client.post("/upload/files", files={"file": b"my_file_content"})

    # you can explicitly override the header to omit it entirely
    client.post(
        "/upload/files",
        files={"file": b"my_file_content"},
        headers={"Content-Type": Omit()},
    )
    ```
    """

    def __bool__(self) -> Literal[False]:
        return False

    @override
    def __repr__(self) -> str:
        return "OMIT"


Omit = _Omit


OMIT = Omit()


def omit() -> Omit:
    """Helper to return the OMIT sentinel value."""
    return OMIT


_T = TypeVar("_T")

NotGivenOr = Union[_T, NotGiven]

HeadersLike = Mapping[str, str]


@runtime_checkable
class ModelBuilderProtocol(Protocol):
    @classmethod
    def build(
        cls,
        *,
        response: httpx.Response,
        data: object,
    ) -> Any:
        ...


Headers = Mapping[str, Union[str, Omit]]
Query = Mapping[str, object]
Body = object
AnyMapping = Mapping[str, object]


class RequestOptions(TypedDict, total=False):
    headers: Headers
    max_retries: int
    timeout: float | httpx.Timeout | None
    params: Query
    extra_json: AnyMapping
    idempotency_key: str


# ---- File types ----

FileContent = Union[IO[bytes], bytes, PathLike[str]]

FileTypes = Union[
    # file (or bytes)
    FileContent,
    # (filename, file (or bytes))
    Tuple[Optional[str], FileContent],
    # (filename, file (or bytes), content_type)
    Tuple[Optional[str], FileContent, Optional[str]],
    # (filename, file (or bytes), content_type, headers)
    Tuple[Optional[str], FileContent, Optional[str], Mapping[str, str]],
]

RequestFiles = Union[Mapping[str, FileTypes], Sequence[Tuple[str, FileTypes]]]

# ---- Httpx types ----


class HttpxSendArgs(TypedDict, total=False):
    auth: Required[Union[Tuple[str, str], httpx.Auth, None]]


# Duplicate type alias for backwards compatibility
Base64FileInput = Union[IO[bytes], PathLike[str]]


# Type that can be used for the `content` argument of httpx requests
HttpxRequestFiles = Union[
    Mapping[str, FileTypes],
    Sequence[Tuple[str, FileTypes]],
]


# ---- Pydantic helpers ----

# Shortcut type aliases used in models
StrBytesIntFloat = Union[str, bytes, int, float]

IncEx = Union[Set[int], Set[str], Mapping[int, Any], Mapping[str, Any], None]
PostParser = Any  # placeholder for the actual function type
