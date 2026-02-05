# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

from functools import cached_property as cached_property
from typing import TYPE_CHECKING, Any, Union, Generic, TypeVar, Mapping, Optional

import pydantic
from pydantic.fields import FieldInfo

from ._types import IncEx

_ModelT = TypeVar("_ModelT", bound=pydantic.BaseModel)

# --- Pydantic version detection ---

PYDANTIC_V2 = int(pydantic.VERSION.split(".")[0]) >= 2

# --- Compatibility helpers ---


def model_copy(model: _ModelT, *, update: Mapping[str, Any] | None = None) -> _ModelT:
    """Create a copy of a pydantic model, optionally updating fields.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_copy(update=update)  # type: ignore[call-arg]
    else:
        return model.copy(update=update)  # type: ignore[arg-type]


def model_dump(
    model: pydantic.BaseModel,
    *,
    exclude_unset: bool = False,
    exclude_defaults: bool = False,
    exclude_none: bool = False,
    warnings: bool = True,
    mode: str = "python",
) -> dict[str, Any]:
    """Dump a pydantic model to a dictionary.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_dump(
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
            warnings=warnings,
            mode=mode,  # type: ignore[arg-type]
        )
    else:
        return model.dict(  # type: ignore[union-attr]
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
        )


def model_json(
    model: pydantic.BaseModel,
    *,
    indent: int | None = None,
    exclude_unset: bool = False,
    exclude_defaults: bool = False,
    exclude_none: bool = False,
    warnings: bool = True,
) -> str:
    """Serialize a pydantic model to JSON.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_dump_json(
            indent=indent,
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
            warnings=warnings,
        )
    else:
        return model.json(  # type: ignore[union-attr]
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
        )


def model_json_schema(model: type[pydantic.BaseModel], *, mode: str = "validation") -> dict[str, Any]:
    """Return the JSON schema of a pydantic model.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_json_schema(mode=mode)  # type: ignore[call-arg]
    else:
        return model.schema()  # type: ignore[union-attr]


def model_parse(model: type[_ModelT], data: Any) -> _ModelT:
    """Parse raw data into a pydantic model instance.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_validate(data)
    else:
        return model.parse_obj(data)  # type: ignore[union-attr]


def model_parse_json(model: type[_ModelT], data: str | bytes) -> _ModelT:
    """Parse a JSON string or bytes into a pydantic model instance.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_validate_json(data)
    else:
        return model.parse_raw(data)  # type: ignore[union-attr]


def model_fields_set(model: pydantic.BaseModel) -> set[str]:
    """Return the set of explicitly set fields on a model.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_fields_set
    else:
        return model.__fields_set__  # type: ignore[union-attr]


def model_fields(model: type[pydantic.BaseModel]) -> dict[str, Any]:
    """Return the mapping of field name -> field info.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_fields  # type: ignore[return-value]
    else:
        # pydantic v1
        return model.__fields__  # type: ignore[return-value]


def field_is_required(field: FieldInfo) -> bool:
    """Check if a field is required.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return field.is_required()
    else:
        return field.required is True  # type: ignore[union-attr]


def field_get_default(field: FieldInfo) -> Any:
    """Get the default value for a field.

    Works for both pydantic v1 and v2.
    """
    value = field.default
    if PYDANTIC_V2:
        from pydantic_core import PydanticUndefined

        if value == PydanticUndefined:
            return None
        return value
    else:
        if value is None:
            return None
        return value


def field_outer_type(field: FieldInfo) -> Any:
    """Get the outer_type of a FieldInfo.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return field.annotation
    else:
        return field.outer_type_  # type: ignore[union-attr]


def get_model_config(model: type[pydantic.BaseModel]) -> Any:
    """Get the model config.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_config
    else:
        return model.__config__  # type: ignore[union-attr]


def get_model_fields(model: type[pydantic.BaseModel]) -> dict[str, FieldInfo]:
    """Get model fields as FieldInfo mappings.

    Works for both pydantic v1 and v2.
    """
    if PYDANTIC_V2:
        return model.model_fields
    else:
        # In v1, __fields__ has ModelField objects; wrap into FieldInfo-like
        return {name: f.field_info for name in model.__fields__ for f in [model.__fields__[name]]}  # type: ignore[union-attr]


def is_typeddict(tp: type) -> bool:
    """Check if a type is a TypedDict.

    Uses typing / typing_extensions to check.
    """
    from typing_extensions import is_typeddict as _is_typeddict

    return _is_typeddict(tp)


def is_basemodel(tp: type) -> bool:
    """Check if a type is a subclass of pydantic.BaseModel."""
    try:
        return issubclass(tp, pydantic.BaseModel)
    except TypeError:
        return False


def is_literal_type(tp: type) -> bool:
    """Check if a type is a Literal type."""
    from typing_extensions import get_origin, Literal as LiteralType

    return get_origin(tp) is LiteralType


def is_union(tp: type | None) -> bool:
    """Check if a type is a Union."""
    from typing import Union
    from typing_extensions import get_origin

    return get_origin(tp) is Union


def strip_annotated_type(tp: type) -> type:
    """If the type is Annotated[X, ...], return X. Otherwise return tp."""
    from typing_extensions import get_origin, get_args, Annotated

    if get_origin(tp) is Annotated:
        args = get_args(tp)
        if args:
            return args[0]  # type: ignore[return-value]
    return tp


ConfigDict = Any
