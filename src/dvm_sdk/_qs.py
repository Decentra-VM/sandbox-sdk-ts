# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

from typing import Any, List, Tuple, Mapping, Sequence
from typing_extensions import Literal

from ._types import NotGiven, NOT_GIVEN


ArrayFormat = Literal["comma", "repeat", "indices", "brackets"]
NestedFormat = Literal["dots", "brackets"]


def _encode_value(value: Any) -> str:
    """Encode a value to be used in a query string."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


class Querystring:
    """A custom querystring serializer that supports different array encoding formats.

    Formats:
        - "comma":    key=a,b,c
        - "repeat":   key=a&key=b&key=c
        - "indices":  key[0]=a&key[1]=b&key[2]=c
        - "brackets": key[]=a&key[]=b&key[]=c
    """

    array_format: ArrayFormat
    nested_format: NestedFormat

    def __init__(
        self,
        *,
        array_format: ArrayFormat = "repeat",
        nested_format: NestedFormat = "brackets",
    ) -> None:
        self.array_format = array_format
        self.nested_format = nested_format

    def stringify(
        self,
        params: Mapping[str, object],
        *,
        array_format: ArrayFormat | None = None,
        nested_format: NestedFormat | None = None,
    ) -> str:
        """Serialize a dictionary of parameters into a querystring.

        Args:
            params: The parameters to serialize.
            array_format: Override the array format for this call.
            nested_format: Override the nested format for this call.

        Returns:
            The querystring.
        """
        if array_format is None:
            array_format = self.array_format

        if nested_format is None:
            nested_format = self.nested_format

        pairs = self._stringify_pairs(params, array_format=array_format, nested_format=nested_format)
        return "&".join(f"{key}={value}" for key, value in pairs)

    def stringify_items(
        self,
        params: Mapping[str, object],
        *,
        array_format: ArrayFormat | None = None,
        nested_format: NestedFormat | None = None,
    ) -> list[tuple[str, str]]:
        """Serialize parameters into a list of (key, value) pairs.

        Useful for passing directly to httpx as `params`.
        """
        if array_format is None:
            array_format = self.array_format

        if nested_format is None:
            nested_format = self.nested_format

        return self._stringify_pairs(params, array_format=array_format, nested_format=nested_format)

    def _stringify_pairs(
        self,
        data: Mapping[str, object],
        *,
        array_format: ArrayFormat,
        nested_format: NestedFormat,
        prefix: str | None = None,
    ) -> list[tuple[str, str]]:
        result: list[tuple[str, str]] = []

        for key, value in data.items():
            if isinstance(value, NotGiven):
                continue
            if value is None:
                continue

            if prefix is not None:
                if nested_format == "dots":
                    encoded_key = f"{prefix}.{key}"
                else:
                    encoded_key = f"{prefix}[{key}]"
            else:
                encoded_key = key

            if isinstance(value, Mapping):
                result.extend(
                    self._stringify_pairs(
                        value,  # type: ignore[arg-type]
                        array_format=array_format,
                        nested_format=nested_format,
                        prefix=encoded_key,
                    )
                )
            elif isinstance(value, (list, tuple)):
                result.extend(
                    self._stringify_list(
                        encoded_key,
                        value,
                        array_format=array_format,
                        nested_format=nested_format,
                    )
                )
            else:
                result.append((encoded_key, _encode_value(value)))

        return result

    def _stringify_list(
        self,
        key: str,
        values: Sequence[object],
        *,
        array_format: ArrayFormat,
        nested_format: NestedFormat,
    ) -> list[tuple[str, str]]:
        result: list[tuple[str, str]] = []

        for i, value in enumerate(values):
            if isinstance(value, NotGiven) or value is None:
                continue

            if isinstance(value, Mapping):
                if array_format == "indices":
                    item_prefix = f"{key}[{i}]"
                elif array_format == "brackets":
                    item_prefix = f"{key}[]"
                else:
                    item_prefix = key
                result.extend(
                    self._stringify_pairs(
                        value,  # type: ignore[arg-type]
                        array_format=array_format,
                        nested_format=nested_format,
                        prefix=item_prefix,
                    )
                )
            elif isinstance(value, (list, tuple)):
                if array_format == "indices":
                    item_key = f"{key}[{i}]"
                elif array_format == "brackets":
                    item_key = f"{key}[]"
                else:
                    item_key = key
                result.extend(
                    self._stringify_list(
                        item_key,
                        value,
                        array_format=array_format,
                        nested_format=nested_format,
                    )
                )
            elif array_format == "comma":
                # For comma format, we accumulate all values and join at the end
                # handled below after collecting all
                pass
            elif array_format == "repeat":
                result.append((key, _encode_value(value)))
            elif array_format == "indices":
                result.append((f"{key}[{i}]", _encode_value(value)))
            elif array_format == "brackets":
                result.append((f"{key}[]", _encode_value(value)))

        # Handle comma format for non-mapping, non-list scalar values
        if array_format == "comma":
            scalar_values = [
                _encode_value(v) for v in values if not isinstance(v, (Mapping, list, tuple, NotGiven)) and v is not None
            ]
            if scalar_values:
                result.append((key, ",".join(scalar_values)))

        return result
