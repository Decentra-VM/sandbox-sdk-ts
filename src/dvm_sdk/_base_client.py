# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

import os
import json
import time
import uuid
import email
import random
import logging
import platform
import email.utils
from abc import ABC, abstractmethod
from typing import (
    TYPE_CHECKING,
    Any,
    Dict,
    Type,
    Union,
    Generic,
    Mapping,
    TypeVar,
    Iterable,
    Iterator,
    Optional,
    Generator,
    AsyncIterator,
    cast,
    overload,
)
from typing_extensions import Literal

import httpx

from ._types import (
    NOT_GIVEN,
    Body,
    Omit,
    Query,
    Headers,
    Timeout,
    NotGiven,
    RequestFiles,
    RequestOptions,
)
from ._compat import cached_property
from ._version import __version__
from ._constants import (
    RAW_RESPONSE_HEADER,
    OVERRIDE_CAST_TO_HEADER,
    DEFAULT_TIMEOUT,
    DEFAULT_MAX_RETRIES,
    DEFAULT_CONNECTION_LIMITS,
    INITIAL_RETRY_DELAY,
    MAX_RETRY_DELAY,
)
from ._exceptions import (
    APIError,
    APIStatusError,
    APITimeoutError,
    APIConnectionError,
    APIResponseValidationError,
)

log: logging.Logger = logging.getLogger(__name__)

# Type variable for response types
ResponseT = TypeVar("ResponseT")

# Re-export for convenience
__all__ = [
    "DEFAULT_MAX_RETRIES",
    "DEFAULT_TIMEOUT",
    "DEFAULT_CONNECTION_LIMITS",
    "BaseClient",
    "SyncAPIClient",
    "AsyncAPIClient",
    "DefaultHttpxClient",
    "DefaultAsyncHttpxClient",
    "DefaultAioHttpClient",
    "make_request_options",
]

_HttpxClientT = TypeVar("_HttpxClientT", bound=Union[httpx.Client, httpx.AsyncClient])
_DefaultStreamT = TypeVar("_DefaultStreamT")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _merge_mappings(
    obj1: Mapping[str, object] | None,
    obj2: Mapping[str, object] | None,
) -> dict[str, object]:
    """Merge two mappings, with obj2 values taking precedence."""
    if obj1 is None and obj2 is None:
        return {}
    if obj1 is None:
        return dict(obj2)  # type: ignore[arg-type]
    if obj2 is None:
        return dict(obj1)
    return {**obj1, **obj2}


def _base_url_to_string(base_url: str | httpx.URL) -> str:
    if isinstance(base_url, httpx.URL):
        return str(base_url)
    return base_url


def make_request_options(
    *,
    query: dict[str, object] | None = None,
    extra_headers: Headers | None = None,
    extra_query: Query | None = None,
    extra_body: Body | None = None,
    timeout: float | httpx.Timeout | None | NotGiven = NOT_GIVEN,
    post_parser: Any = NOT_GIVEN,
    idempotency_key: str | None = None,
) -> RequestOptions:
    """Create a dict of type RequestOptions without keys of NotGiven values.

    This is the primary way resource methods assemble per-request options
    before passing them to the underlying client ``get``/``post``/... helpers.
    """
    options: dict[str, Any] = {}

    if extra_headers is not None:
        options["headers"] = extra_headers

    if extra_query is not None:
        options["extra_query"] = extra_query

    if extra_body is not None:
        options["extra_body"] = extra_body

    if not isinstance(timeout, NotGiven):
        options["timeout"] = timeout

    if query is not None:
        options["query"] = query

    if not isinstance(post_parser, NotGiven):
        options["post_parser"] = post_parser

    if idempotency_key is not None:
        options["idempotency_key"] = idempotency_key

    return options  # type: ignore[return-value]


def _build_headers(header_dict: dict[str, str | Omit]) -> dict[str, str]:
    """Filter out Omit sentinel values from a header dictionary."""
    return {k: v for k, v in header_dict.items() if not isinstance(v, Omit)}


def _platform_headers() -> dict[str, str]:
    return {
        "X-Stainless-Lang": "python",
        "X-Stainless-Package-Version": __version__,
        "X-Stainless-OS": str(platform.system()),
        "X-Stainless-Arch": str(platform.machine()),
        "X-Stainless-Runtime": platform.python_implementation(),
        "X-Stainless-Runtime-Version": platform.python_version(),
    }


def _parse_retry_after_header(response_headers: httpx.Headers) -> float | None:
    """Parse the Retry-After header and return delay in seconds, or None."""
    retry_after = response_headers.get("retry-after")
    if retry_after is None:
        return None

    # Try parsing as a number of seconds first
    try:
        return float(retry_after)
    except ValueError:
        pass

    # Try parsing as an HTTP-date
    try:
        retry_date_tuple = email.utils.parsedate_tz(retry_after)
        if retry_date_tuple is not None:
            retry_date = email.utils.mktime_tz(retry_date_tuple)
            delay = retry_date - time.time()
            if delay > 0:
                return delay
    except Exception:
        pass

    return None


def _should_retry(response: httpx.Response) -> bool:
    """Determine if a response should be retried based on status code and headers."""
    # Check for the explicit x-should-retry header
    should_retry_header = response.headers.get("x-should-retry")
    if should_retry_header == "true":
        return True
    if should_retry_header == "false":
        return False

    # Retry on 408, 409, 429, and >=500
    if response.status_code in (408, 409, 429):
        return True
    if response.status_code >= 500:
        return True

    return False


def _calculate_retry_delay(
    remaining_retries: int,
    max_retries: int,
    response_headers: httpx.Headers | None = None,
) -> float:
    """Calculate the delay before the next retry using exponential backoff with jitter."""
    # Check for Retry-After header
    if response_headers is not None:
        retry_after = _parse_retry_after_header(response_headers)
        if retry_after is not None:
            return retry_after

    nb_retries = max_retries - remaining_retries

    # Apply exponential back-off, but not more than the max.
    sleep_seconds = min(INITIAL_RETRY_DELAY * pow(2.0, nb_retries), MAX_RETRY_DELAY)

    # Apply some jitter, plus-or-minus half of the current interval.
    jitter = 1 - 0.25 * random.random()
    timeout = sleep_seconds * jitter

    return timeout


def _log_debug(message: str, *args: Any) -> None:
    """Log a debug message if the DVM_SDK_LOG environment variable is set."""
    if os.environ.get("DVM_SDK_LOG") == "debug":
        log.debug(message, *args)


# ---------------------------------------------------------------------------
# FinalRequestOptions helper
# ---------------------------------------------------------------------------


class FinalRequestOptionsInput:
    """A lightweight container used internally to build the final request."""

    method: str
    url: str
    headers: dict[str, str | Omit]
    max_retries: int | NotGiven
    timeout: float | httpx.Timeout | None | NotGiven
    json_data: object | None
    files: RequestFiles | None
    params: dict[str, object] | None
    idempotency_key: str | None
    post_parser: Any

    def __init__(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str | Omit] | None = None,
        max_retries: int | NotGiven = NOT_GIVEN,
        timeout: float | httpx.Timeout | None | NotGiven = NOT_GIVEN,
        json_data: object | None = None,
        files: RequestFiles | None = None,
        params: dict[str, object] | None = None,
        idempotency_key: str | None = None,
        post_parser: Any = NOT_GIVEN,
    ) -> None:
        self.method = method
        self.url = url
        self.headers = headers or {}
        self.max_retries = max_retries
        self.timeout = timeout
        self.json_data = json_data
        self.files = files
        self.params = params
        self.idempotency_key = idempotency_key
        self.post_parser = post_parser

    def get_max_retries(self, default: int) -> int:
        if isinstance(self.max_retries, NotGiven):
            return default
        return self.max_retries

    def get_timeout(self, default: httpx.Timeout) -> httpx.Timeout | None:
        if isinstance(self.timeout, NotGiven):
            return default
        if isinstance(self.timeout, (int, float)):
            return httpx.Timeout(self.timeout)
        return self.timeout


# ---------------------------------------------------------------------------
# BaseClient
# ---------------------------------------------------------------------------


class BaseClient(ABC, Generic[_HttpxClientT, _DefaultStreamT]):
    _client: _HttpxClientT
    _version: str
    _base_url: httpx.URL
    max_retries: int
    timeout: httpx.Timeout
    _custom_headers: dict[str, str]
    _custom_query: dict[str, object]
    _strict_response_validation: bool
    _idempotency_header: str | None = None

    def __init__(
        self,
        *,
        version: str,
        base_url: str | httpx.URL,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float | Timeout | None | NotGiven = NOT_GIVEN,
        custom_headers: Mapping[str, str] | None = None,
        custom_query: Mapping[str, object] | None = None,
        _strict_response_validation: bool,
    ) -> None:
        self._version = version
        if isinstance(base_url, str):
            base_url_parsed = httpx.URL(base_url)
        else:
            base_url_parsed = base_url
        # Ensure trailing slash
        if not str(base_url_parsed).endswith("/"):
            base_url_parsed = httpx.URL(str(base_url_parsed) + "/")
        self._base_url = base_url_parsed
        self.max_retries = max_retries
        self._custom_headers = dict(custom_headers or {})
        self._custom_query = dict(custom_query or {})
        self._strict_response_validation = _strict_response_validation

        if isinstance(timeout, NotGiven):
            self.timeout = DEFAULT_TIMEOUT
        elif isinstance(timeout, (int, float)):
            self.timeout = httpx.Timeout(timeout)
        elif timeout is None:
            self.timeout = httpx.Timeout(None)
        else:
            self.timeout = timeout

    @property
    def base_url(self) -> httpx.URL:
        return self._base_url

    @base_url.setter
    def base_url(self, url: str | httpx.URL) -> None:
        if isinstance(url, str):
            url = httpx.URL(url)
        if not str(url).endswith("/"):
            url = httpx.URL(str(url) + "/")
        self._base_url = url

    @property
    def platform_headers(self) -> dict[str, str]:
        return _platform_headers()

    @property
    def auth_headers(self) -> dict[str, str]:
        return {}

    @property
    def default_headers(self) -> dict[str, str | Omit]:
        return {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": self.user_agent,
            **self.platform_headers,
            **self.auth_headers,
        }

    @property
    def user_agent(self) -> str:
        return f"DvmSDK/Python {self._version}"

    def _build_request(
        self,
        options: FinalRequestOptionsInput,
    ) -> httpx.Request:
        headers = _build_headers({**self.default_headers, **options.headers})

        params = options.params
        if self._custom_query:
            params = {**self._custom_query, **(params or {})}

        # Determine the absolute URL
        url = options.url
        if url.startswith("/"):
            url = url.lstrip("/")
        absolute_url = str(self._base_url) + url

        json_data = options.json_data
        files = options.files
        content_type = headers.get("Content-Type", "")

        # If we have files, don't send json_data and let httpx handle multipart
        if files is not None:
            # Remove Content-Type so httpx can set the multipart boundary
            headers.pop("Content-Type", None)
            request = httpx.Request(
                method=options.method,
                url=absolute_url,
                headers=headers,
                params=params,
                files=files,
            )
        elif json_data is not None and "multipart/form-data" not in content_type:
            # Strip out NotGiven and Omit values from json_data
            json_data = self._serialize_json_body(json_data)
            request = httpx.Request(
                method=options.method,
                url=absolute_url,
                headers=headers,
                params=params,
                json=json_data,
            )
        else:
            request = httpx.Request(
                method=options.method,
                url=absolute_url,
                headers=headers,
                params=params,
            )

        _log_debug("Request: %s %s", options.method, absolute_url)
        return request

    def _serialize_json_body(self, data: object) -> object:
        """Recursively strip out NotGiven and Omit values from request data."""
        if isinstance(data, dict):
            return {
                key: self._serialize_json_body(value)
                for key, value in data.items()
                if not isinstance(value, (NotGiven, Omit))
            }
        if isinstance(data, (list, tuple)):
            return [self._serialize_json_body(item) for item in data]
        return data

    def _build_request_options(
        self,
        *,
        options: RequestOptions | dict[str, Any],
        method: str,
        url: str,
        json_data: object | None = None,
        files: RequestFiles | None = None,
    ) -> FinalRequestOptionsInput:
        headers_dict: dict[str, str | Omit] = {}
        raw_headers = options.get("headers")
        if raw_headers is not None:
            for k, v in raw_headers.items():
                headers_dict[k] = v

        timeout = options.get("timeout", NOT_GIVEN)
        if timeout is None or isinstance(timeout, NotGiven):
            timeout_val: float | httpx.Timeout | None | NotGiven = NOT_GIVEN
        else:
            timeout_val = timeout

        extra_query = options.get("extra_query")
        extra_body = options.get("extra_body")
        query = options.get("query")
        post_parser = options.get("post_parser", NOT_GIVEN)
        idempotency_key = options.get("idempotency_key")

        # Merge query with extra_query
        merged_params: dict[str, object] | None = None
        if query is not None or extra_query is not None:
            merged_params = {}
            if query is not None:
                merged_params.update(query)  # type: ignore[arg-type]
            if extra_query is not None:
                merged_params.update(extra_query)  # type: ignore[arg-type]

        # Merge json_data with extra_body
        if extra_body is not None and json_data is not None:
            if isinstance(json_data, dict):
                json_data = {**json_data, **extra_body}  # type: ignore[arg-type]
            else:
                json_data = extra_body
        elif extra_body is not None:
            json_data = extra_body

        return FinalRequestOptionsInput(
            method=method,
            url=url,
            headers=headers_dict,
            timeout=timeout_val,
            json_data=json_data,
            files=files,
            params=merged_params,
            post_parser=post_parser,
            idempotency_key=idempotency_key,
        )

    def _process_response_data(
        self,
        *,
        data: object,
        cast_to: type[ResponseT],
        response: httpx.Response,
    ) -> ResponseT:
        """Process the response data and cast it to the expected type."""
        if cast_to is type(None):
            return cast(ResponseT, None)
        if cast_to == str:
            return cast(ResponseT, response.text)
        if cast_to == bytes:
            return cast(ResponseT, response.content)
        if cast_to == int:
            return cast(ResponseT, int(response.text))
        if cast_to == float:
            return cast(ResponseT, float(response.text))
        if cast_to == bool:
            return cast(ResponseT, response.text.lower() == "true")
        if cast_to == httpx.Response:
            return cast(ResponseT, response)

        origin = getattr(cast_to, "__origin__", None)
        if origin is list:
            if isinstance(data, list):
                return cast(ResponseT, data)
        if origin is dict:
            if isinstance(data, dict):
                return cast(ResponseT, data)

        # Try to construct the model from the data
        if isinstance(data, dict):
            try:
                return cast(ResponseT, cast_to(**data))  # type: ignore[call-arg]
            except (TypeError, ValueError):
                pass

        if isinstance(data, list):
            return cast(ResponseT, data)

        # Fallback
        if self._strict_response_validation:
            raise APIResponseValidationError(
                response=response,
                body=data,
                message=f"Could not parse response data as {cast_to.__name__}",
            )
        return cast(ResponseT, data)

    @abstractmethod
    def _make_status_error(
        self,
        err_msg: str,
        *,
        body: object,
        response: httpx.Response,
    ) -> APIStatusError:
        ...

    def _make_status_error_from_response(
        self,
        response: httpx.Response,
    ) -> APIStatusError:
        err_text = response.text.strip()
        body: object = err_text
        try:
            body = json.loads(err_text)
        except Exception:
            pass

        if isinstance(body, dict):
            err_msg = body.get("message", err_text) or err_text  # type: ignore[assignment]
            if isinstance(err_msg, dict):
                err_msg = json.dumps(err_msg)
        else:
            err_msg = err_text or f"Error code: {response.status_code}"

        return self._make_status_error(
            str(err_msg),
            body=body,
            response=response,
        )


# ---------------------------------------------------------------------------
# SyncAPIClient
# ---------------------------------------------------------------------------


class SyncAPIClient(BaseClient[httpx.Client, Any]):
    _client: httpx.Client

    def __init__(
        self,
        *,
        version: str,
        base_url: str | httpx.URL,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float | Timeout | None | NotGiven = NOT_GIVEN,
        http_client: httpx.Client | None = None,
        custom_headers: Mapping[str, str] | None = None,
        custom_query: Mapping[str, object] | None = None,
        _strict_response_validation: bool = False,
    ) -> None:
        super().__init__(
            version=version,
            base_url=base_url,
            max_retries=max_retries,
            timeout=timeout,
            custom_headers=custom_headers,
            custom_query=custom_query,
            _strict_response_validation=_strict_response_validation,
        )
        if http_client is not None:
            self._client = http_client
        else:
            self._client = DefaultHttpxClient(
                base_url=base_url,
                timeout=self.timeout,
                limits=DEFAULT_CONNECTION_LIMITS,
                follow_redirects=True,
            )

    def __enter__(self) -> SyncAPIClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def close(self) -> None:
        """Close the underlying HTTP client."""
        if hasattr(self, "_client"):
            self._client.close()

    @property
    def is_closed(self) -> bool:
        return self._client.is_closed

    def _request(
        self,
        *,
        cast_to: type[ResponseT],
        options: FinalRequestOptionsInput,
        remaining_retries: int | None = None,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        if remaining_retries is None:
            retries = options.get_max_retries(self.max_retries)
        else:
            retries = remaining_retries

        request = self._build_request(options)

        try:
            response = self._client.send(
                request,
                stream=stream,
            )
        except httpx.TimeoutException as exc:
            _log_debug("Request timed out")
            if retries > 0:
                return self._retry_request(
                    cast_to=cast_to,
                    options=options,
                    remaining_retries=retries,
                    stream=stream,
                    stream_cls=stream_cls,
                    response_headers=None,
                )
            raise APITimeoutError(request=request) from exc
        except httpx.ConnectError as exc:
            _log_debug("Connection error: %s", str(exc))
            if retries > 0:
                return self._retry_request(
                    cast_to=cast_to,
                    options=options,
                    remaining_retries=retries,
                    stream=stream,
                    stream_cls=stream_cls,
                    response_headers=None,
                )
            raise APIConnectionError(request=request) from exc
        except Exception as exc:
            _log_debug("Unexpected error: %s", str(exc))
            if retries > 0:
                return self._retry_request(
                    cast_to=cast_to,
                    options=options,
                    remaining_retries=retries,
                    stream=stream,
                    stream_cls=stream_cls,
                    response_headers=None,
                )
            raise APIConnectionError(
                request=request,
                message=f"Unexpected error: {str(exc)}",
            ) from exc

        _log_debug("Response: status=%d", response.status_code)

        try:
            response.raise_for_status()
        except httpx.HTTPStatusError:
            # Check if we should retry
            if retries > 0 and _should_retry(response):
                return self._retry_request(
                    cast_to=cast_to,
                    options=options,
                    remaining_retries=retries,
                    stream=stream,
                    stream_cls=stream_cls,
                    response_headers=response.headers,
                )
            raise self._make_status_error_from_response(response)

        return self._process_response(
            cast_to=cast_to,
            options=options,
            response=response,
            stream=stream,
            stream_cls=stream_cls,
        )

    def _process_response(
        self,
        *,
        cast_to: type[ResponseT],
        options: FinalRequestOptionsInput,
        response: httpx.Response,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        # Handle streaming responses
        if stream:
            if stream_cls is not None:
                return stream_cls(response=response, cast_to=cast_to, client=self)
            return response

        # Check if the cast_to type is an APIResponse subclass
        api_response_cls = None
        try:
            from ._response import APIResponse

            if isinstance(cast_to, type) and issubclass(cast_to, APIResponse):
                api_response_cls = cast_to
        except ImportError:
            pass

        if api_response_cls is not None:
            return cast(
                ResponseT,
                api_response_cls(
                    response=response,
                    client=self,
                    cast_to=cast_to,
                    stream=stream,
                    stream_cls=stream_cls,
                    options=options,
                ),
            )  # type: ignore[call-arg]

        # Parse JSON response
        try:
            data = response.json()
        except Exception:
            data = response.text

        result = self._process_response_data(
            data=data,
            cast_to=cast_to,
            response=response,
        )

        # Apply post_parser if provided
        if not isinstance(options.post_parser, NotGiven) and options.post_parser is not NOT_GIVEN:
            result = options.post_parser(result)

        return result

    def _retry_request(
        self,
        *,
        cast_to: type[ResponseT],
        options: FinalRequestOptionsInput,
        remaining_retries: int,
        stream: bool,
        stream_cls: type[Any] | None,
        response_headers: httpx.Headers | None,
    ) -> ResponseT | Any:
        remaining = remaining_retries - 1
        delay = _calculate_retry_delay(remaining, self.max_retries, response_headers)
        _log_debug("Retrying request in %.2f seconds (remaining retries: %d)", delay, remaining)
        time.sleep(delay)
        return self._request(
            cast_to=cast_to,
            options=options,
            remaining_retries=remaining,
            stream=stream,
            stream_cls=stream_cls,
        )

    def get(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        options: RequestOptions | dict[str, Any] = {},
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="GET",
            url=path,
        )
        return self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    def post(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        body: object | None = None,
        options: RequestOptions | dict[str, Any] = {},
        files: RequestFiles | None = None,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="POST",
            url=path,
            json_data=body,
            files=files,
        )
        return self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    def put(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        body: object | None = None,
        options: RequestOptions | dict[str, Any] = {},
        files: RequestFiles | None = None,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="PUT",
            url=path,
            json_data=body,
            files=files,
        )
        return self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    def patch(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        body: object | None = None,
        options: RequestOptions | dict[str, Any] = {},
        files: RequestFiles | None = None,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="PATCH",
            url=path,
            json_data=body,
            files=files,
        )
        return self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    def delete(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        body: object | None = None,
        options: RequestOptions | dict[str, Any] = {},
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="DELETE",
            url=path,
            json_data=body,
        )
        return self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    def get_api_list(
        self,
        path: str,
        *,
        model: type[Any],
        page: type[Any],
        options: RequestOptions | dict[str, Any] = {},
        method: str = "GET",
        body: object | None = None,
    ) -> Any:
        opts = self._build_request_options(
            options=options,
            method=method,
            url=path,
            json_data=body,
        )
        return self._request(
            cast_to=page,
            options=opts,
        )


# ---------------------------------------------------------------------------
# AsyncAPIClient
# ---------------------------------------------------------------------------


class AsyncAPIClient(BaseClient[httpx.AsyncClient, Any]):
    _client: httpx.AsyncClient

    def __init__(
        self,
        *,
        version: str,
        base_url: str | httpx.URL,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float | Timeout | None | NotGiven = NOT_GIVEN,
        http_client: httpx.AsyncClient | None = None,
        custom_headers: Mapping[str, str] | None = None,
        custom_query: Mapping[str, object] | None = None,
        _strict_response_validation: bool = False,
    ) -> None:
        super().__init__(
            version=version,
            base_url=base_url,
            max_retries=max_retries,
            timeout=timeout,
            custom_headers=custom_headers,
            custom_query=custom_query,
            _strict_response_validation=_strict_response_validation,
        )
        if http_client is not None:
            self._client = http_client
        else:
            self._client = DefaultAsyncHttpxClient(
                base_url=base_url,
                timeout=self.timeout,
                limits=DEFAULT_CONNECTION_LIMITS,
                follow_redirects=True,
            )

    async def __aenter__(self) -> AsyncAPIClient:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    def __del__(self) -> None:
        try:
            import asyncio

            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                loop = None

            if loop is not None and loop.is_running():
                loop.create_task(self.close())
        except Exception:
            pass

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        if hasattr(self, "_client"):
            await self._client.aclose()

    @property
    def is_closed(self) -> bool:
        return self._client.is_closed

    async def _request(
        self,
        *,
        cast_to: type[ResponseT],
        options: FinalRequestOptionsInput,
        remaining_retries: int | None = None,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        if remaining_retries is None:
            retries = options.get_max_retries(self.max_retries)
        else:
            retries = remaining_retries

        request = self._build_request(options)

        try:
            response = await self._client.send(
                request,
                stream=stream,
            )
        except httpx.TimeoutException as exc:
            _log_debug("Request timed out")
            if retries > 0:
                return await self._retry_request(
                    cast_to=cast_to,
                    options=options,
                    remaining_retries=retries,
                    stream=stream,
                    stream_cls=stream_cls,
                    response_headers=None,
                )
            raise APITimeoutError(request=request) from exc
        except httpx.ConnectError as exc:
            _log_debug("Connection error: %s", str(exc))
            if retries > 0:
                return await self._retry_request(
                    cast_to=cast_to,
                    options=options,
                    remaining_retries=retries,
                    stream=stream,
                    stream_cls=stream_cls,
                    response_headers=None,
                )
            raise APIConnectionError(request=request) from exc
        except Exception as exc:
            _log_debug("Unexpected error: %s", str(exc))
            if retries > 0:
                return await self._retry_request(
                    cast_to=cast_to,
                    options=options,
                    remaining_retries=retries,
                    stream=stream,
                    stream_cls=stream_cls,
                    response_headers=None,
                )
            raise APIConnectionError(
                request=request,
                message=f"Unexpected error: {str(exc)}",
            ) from exc

        _log_debug("Response: status=%d", response.status_code)

        try:
            response.raise_for_status()
        except httpx.HTTPStatusError:
            if retries > 0 and _should_retry(response):
                return await self._retry_request(
                    cast_to=cast_to,
                    options=options,
                    remaining_retries=retries,
                    stream=stream,
                    stream_cls=stream_cls,
                    response_headers=response.headers,
                )
            raise self._make_status_error_from_response(response)

        return self._process_response(
            cast_to=cast_to,
            options=options,
            response=response,
            stream=stream,
            stream_cls=stream_cls,
        )

    def _process_response(
        self,
        *,
        cast_to: type[ResponseT],
        options: FinalRequestOptionsInput,
        response: httpx.Response,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        # Handle streaming responses
        if stream:
            if stream_cls is not None:
                return stream_cls(response=response, cast_to=cast_to, client=self)
            return response

        # Check if the cast_to type is an AsyncAPIResponse subclass
        api_response_cls = None
        try:
            from ._response import AsyncAPIResponse

            if isinstance(cast_to, type) and issubclass(cast_to, AsyncAPIResponse):
                api_response_cls = cast_to
        except ImportError:
            pass

        if api_response_cls is not None:
            return cast(
                ResponseT,
                api_response_cls(
                    response=response,
                    client=self,
                    cast_to=cast_to,
                    stream=stream,
                    stream_cls=stream_cls,
                    options=options,
                ),
            )  # type: ignore[call-arg]

        # Parse JSON response
        try:
            data = response.json()
        except Exception:
            data = response.text

        result = self._process_response_data(
            data=data,
            cast_to=cast_to,
            response=response,
        )

        # Apply post_parser if provided
        if not isinstance(options.post_parser, NotGiven) and options.post_parser is not NOT_GIVEN:
            result = options.post_parser(result)

        return result

    async def _retry_request(
        self,
        *,
        cast_to: type[ResponseT],
        options: FinalRequestOptionsInput,
        remaining_retries: int,
        stream: bool,
        stream_cls: type[Any] | None,
        response_headers: httpx.Headers | None,
    ) -> ResponseT | Any:
        remaining = remaining_retries - 1
        delay = _calculate_retry_delay(remaining, self.max_retries, response_headers)
        _log_debug("Retrying request in %.2f seconds (remaining retries: %d)", delay, remaining)

        import asyncio

        await asyncio.sleep(delay)

        return await self._request(
            cast_to=cast_to,
            options=options,
            remaining_retries=remaining,
            stream=stream,
            stream_cls=stream_cls,
        )

    async def get(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        options: RequestOptions | dict[str, Any] = {},
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="GET",
            url=path,
        )
        return await self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    async def post(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        body: object | None = None,
        options: RequestOptions | dict[str, Any] = {},
        files: RequestFiles | None = None,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="POST",
            url=path,
            json_data=body,
            files=files,
        )
        return await self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    async def put(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        body: object | None = None,
        options: RequestOptions | dict[str, Any] = {},
        files: RequestFiles | None = None,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="PUT",
            url=path,
            json_data=body,
            files=files,
        )
        return await self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    async def patch(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        body: object | None = None,
        options: RequestOptions | dict[str, Any] = {},
        files: RequestFiles | None = None,
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="PATCH",
            url=path,
            json_data=body,
            files=files,
        )
        return await self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    async def delete(
        self,
        path: str,
        *,
        cast_to: type[ResponseT],
        body: object | None = None,
        options: RequestOptions | dict[str, Any] = {},
        stream: bool = False,
        stream_cls: type[Any] | None = None,
    ) -> ResponseT | Any:
        opts = self._build_request_options(
            options=options,
            method="DELETE",
            url=path,
            json_data=body,
        )
        return await self._request(
            cast_to=cast_to,
            options=opts,
            stream=stream,
            stream_cls=stream_cls,
        )

    async def get_api_list(
        self,
        path: str,
        *,
        model: type[Any],
        page: type[Any],
        options: RequestOptions | dict[str, Any] = {},
        method: str = "GET",
        body: object | None = None,
    ) -> Any:
        opts = self._build_request_options(
            options=options,
            method=method,
            url=path,
            json_data=body,
        )
        return await self._request(
            cast_to=page,
            options=opts,
        )


# ---------------------------------------------------------------------------
# Default httpx client classes
# ---------------------------------------------------------------------------


class DefaultHttpxClient(httpx.Client):
    """A pre-configured httpx.Client with sensible defaults for use with the DVM SDK.

    This client uses the same default timeout, connection limits, and redirect
    settings that SyncAPIClient uses internally. Pass an instance of this class
    to the ``http_client`` parameter of :class:`DvmClient` if you want to
    customise the transport while retaining the SDK defaults.
    """

    def __init__(
        self,
        *,
        base_url: str | httpx.URL | None = None,
        timeout: httpx.Timeout = DEFAULT_TIMEOUT,
        limits: httpx.Limits = DEFAULT_CONNECTION_LIMITS,
        follow_redirects: bool = True,
        **kwargs: Any,
    ) -> None:
        kwargs_with_defaults: dict[str, Any] = {
            "timeout": timeout,
            "limits": limits,
            "follow_redirects": follow_redirects,
            **kwargs,
        }
        if base_url is not None:
            kwargs_with_defaults["base_url"] = base_url
        super().__init__(**kwargs_with_defaults)


class DefaultAsyncHttpxClient(httpx.AsyncClient):
    """A pre-configured httpx.AsyncClient with sensible defaults for use with the DVM SDK.

    This client uses the same default timeout, connection limits, and redirect
    settings that AsyncAPIClient uses internally. Pass an instance of this class
    to the ``http_client`` parameter of :class:`AsyncDvmClient` if you want to
    customise the transport while retaining the SDK defaults.
    """

    def __init__(
        self,
        *,
        base_url: str | httpx.URL | None = None,
        timeout: httpx.Timeout = DEFAULT_TIMEOUT,
        limits: httpx.Limits = DEFAULT_CONNECTION_LIMITS,
        follow_redirects: bool = True,
        **kwargs: Any,
    ) -> None:
        kwargs_with_defaults: dict[str, Any] = {
            "timeout": timeout,
            "limits": limits,
            "follow_redirects": follow_redirects,
            **kwargs,
        }
        if base_url is not None:
            kwargs_with_defaults["base_url"] = base_url
        super().__init__(**kwargs_with_defaults)


class DefaultAioHttpClient:
    """Placeholder for an aiohttp-based HTTP client.

    This class provides a basic interface compatible with the SDK's async
    client pattern but backed by aiohttp instead of httpx.  It is intentionally
    minimal -- production usage should extend or replace it as needed.
    """

    def __init__(
        self,
        *,
        base_url: str | None = None,
        timeout: float | None = 60.0,
        **kwargs: Any,
    ) -> None:
        self._base_url = base_url or ""
        self._timeout = timeout
        self._session: Any = None
        self._closed = False

    async def _ensure_session(self) -> Any:
        if self._session is None:
            try:
                import aiohttp

                timeout_obj = aiohttp.ClientTimeout(total=self._timeout)
                self._session = aiohttp.ClientSession(
                    base_url=self._base_url,
                    timeout=timeout_obj,
                )
            except ImportError:
                raise ImportError(
                    "The aiohttp package is required to use DefaultAioHttpClient. "
                    "Install it with: pip install aiohttp"
                )
        return self._session

    async def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        json: Any = None,
        params: dict[str, Any] | None = None,
        data: Any = None,
    ) -> Any:
        session = await self._ensure_session()
        return await session.request(
            method,
            url,
            headers=headers,
            json=json,
            params=params,
            data=data,
        )

    async def close(self) -> None:
        if self._session is not None and not self._closed:
            await self._session.close()
            self._closed = True

    @property
    def is_closed(self) -> bool:
        return self._closed

    async def __aenter__(self) -> DefaultAioHttpClient:
        await self._ensure_session()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
