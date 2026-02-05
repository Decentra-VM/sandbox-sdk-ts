# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

import os
import inspect
from typing import (
    TYPE_CHECKING,
    Any,
    Type,
    Union,
    Generic,
    ClassVar,
    TypeVar,
    Mapping,
    Optional,
    cast,
)
from datetime import date, datetime
from typing_extensions import (
    Self,
    Unpack,
    ClassVar,
    Protocol,
    Required,
    Annotated,
    final,
    override,
    runtime_checkable,
)

import pydantic
import pydantic.generics
from pydantic.fields import FieldInfo

from ._types import (
    Body,
    IncEx,
    Query,
    Headers,
    NotGiven,
    NOT_GIVEN,
    NoneType,
    ModelBuilderProtocol,
)
from ._compat import (
    PYDANTIC_V2,
    ConfigDict,
    model_copy,
    model_dump,
    model_json,
    model_fields,
    model_parse,
    field_is_required,
    field_get_default,
    field_outer_type,
    model_fields_set,
    get_model_config,
    get_model_fields,
)

_ModelT = TypeVar("_ModelT", bound="BaseModel")
_T = TypeVar("_T")

__all__ = ["BaseModel", "GenericModel"]


def _build_field_mapping(model: type[BaseModel]) -> dict[str, str]:
    """Build a mapping from field alias -> field name for a model."""
    mapping: dict[str, str] = {}
    if PYDANTIC_V2:
        for name, field in model.model_fields.items():
            if field.alias is not None:
                mapping[field.alias] = name
    else:
        for name, field in model.__fields__.items():  # type: ignore[union-attr]
            alias = field.alias  # type: ignore[union-attr]
            if alias is not None and alias != name:
                mapping[alias] = name
    return mapping


if PYDANTIC_V2:

    class BaseModel(pydantic.BaseModel):
        """The base model class that all response models extend from.

        Provides common methods for serialization and field access with
        support for both pydantic v1 and v2.
        """

        model_config: ClassVar[pydantic.ConfigDict] = pydantic.ConfigDict(  # type: ignore[misc]
            extra="allow",
            defer_build=True,
            populate_by_name=True,
        )

        def to_dict(
            self,
            *,
            mode: str = "python",
            use_api_names: bool = True,
            exclude_unset: bool = True,
            exclude_defaults: bool = False,
            exclude_none: bool = False,
            warnings: bool = True,
        ) -> dict[str, object]:
            """Convert the model to a dictionary.

            Args:
                mode: The serialization mode, either "python" or "json".
                use_api_names: If True, field aliases (API names) will be used
                    as dictionary keys instead of Python field names.
                exclude_unset: If True, fields not explicitly set will be excluded.
                exclude_defaults: If True, fields equal to their default value will be excluded.
                exclude_none: If True, fields with None value will be excluded.
                warnings: If True, emit warnings for unexpected situations.

            Returns:
                Dictionary representation of the model.
            """
            result = self.model_dump(
                mode=mode,
                by_alias=use_api_names,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                warnings=warnings,
            )
            return result

        def to_json(
            self,
            *,
            indent: int | None = 2,
            use_api_names: bool = True,
            exclude_unset: bool = True,
            exclude_defaults: bool = False,
            exclude_none: bool = False,
            warnings: bool = True,
        ) -> str:
            """Serialize the model to a JSON string.

            Args:
                indent: Number of spaces for indentation (or None for no indentation).
                use_api_names: If True, field aliases (API names) will be used.
                exclude_unset: If True, fields not explicitly set will be excluded.
                exclude_defaults: If True, fields equal to their default value will be excluded.
                exclude_none: If True, fields with None value will be excluded.
                warnings: If True, emit warnings for unexpected situations.

            Returns:
                JSON string representation of the model.
            """
            return self.model_dump_json(
                indent=indent,
                by_alias=use_api_names,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                warnings=warnings,
            )

        @override
        def __str__(self) -> str:
            # We override __str__ to make it more user-friendly by
            # defaulting to the JSON representation with indentation
            return self.to_json(indent=2)

        @override
        def __repr__(self) -> str:
            return f"{self.__class__.__name__}({self.to_dict()})"

        @override
        def __repr_str__(self, join_str: str) -> str:
            return self.__repr__()

        @classmethod
        def construct(
            cls: type[_ModelT],
            _fields_set: set[str] | None = None,
            **values: object,
        ) -> _ModelT:
            """Construct a model instance without validation.

            This is a compatibility method that works for both pydantic v1 and v2.
            In v2, this delegates to model_construct.
            """
            return cls.model_construct(_fields_set=_fields_set, **values)

        if not TYPE_CHECKING:
            # Pydantic v2 already defines `model_fields_set` as a property, so we
            # don't need to override it in that case. But we need this for compatibility.
            pass

else:
    # Pydantic v1 BaseModel
    class BaseModel(pydantic.BaseModel):  # type: ignore[no-redef]
        """The base model class that all response models extend from (pydantic v1)."""

        class Config:
            extra: str = "allow"
            allow_population_by_field_name = True

        def to_dict(
            self,
            *,
            mode: str = "python",
            use_api_names: bool = True,
            exclude_unset: bool = True,
            exclude_defaults: bool = False,
            exclude_none: bool = False,
            warnings: bool = True,
        ) -> dict[str, object]:
            """Convert the model to a dictionary."""
            return self.dict(
                by_alias=use_api_names,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
            )

        def to_json(
            self,
            *,
            indent: int | None = 2,
            use_api_names: bool = True,
            exclude_unset: bool = True,
            exclude_defaults: bool = False,
            exclude_none: bool = False,
            warnings: bool = True,
        ) -> str:
            """Serialize the model to a JSON string."""
            return self.json(
                by_alias=use_api_names,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
            )

        @override
        def __str__(self) -> str:
            return self.to_json(indent=2)

        @override
        def __repr__(self) -> str:
            return f"{self.__class__.__name__}({self.to_dict()})"

        @classmethod
        def construct(
            cls: type[_ModelT],
            _fields_set: set[str] | None = None,
            **values: object,
        ) -> _ModelT:
            """Construct a model instance without validation."""
            m = cls.__construct__(_fields_set=_fields_set, **values)  # type: ignore[attr-defined]
            return m

        @property
        def model_fields_set(self) -> set[str]:
            """The set of fields that were explicitly set when creating the model."""
            return self.__fields_set__  # type: ignore[attr-defined]


if PYDANTIC_V2:

    class GenericModel(BaseModel):
        """A base class for generic models in pydantic v2.

        In pydantic v2, `pydantic.BaseModel` already supports generics natively,
        so this is simply an alias.
        """

        pass

else:

    class GenericModel(BaseModel, pydantic.generics.GenericModel):  # type: ignore[no-redef, misc]
        """A base class for generic models in pydantic v1.

        Pydantic v1 requires inheriting from `pydantic.generics.GenericModel`
        to support generic type parameters.
        """

        pass


def validate_type(*, type_: type[_T], value: object) -> _T:
    """Validate a value against a type, using pydantic validation.

    This is a convenience wrapper to validate arbitrary values.
    """
    if PYDANTIC_V2:
        from pydantic import TypeAdapter

        adapter = TypeAdapter(type_)
        return adapter.validate_python(value)  # type: ignore[return-value]
    else:
        from pydantic import parse_obj_as

        return parse_obj_as(type_, value)  # type: ignore[arg-type, return-value]


def construct_type(*, type_: type[_T], value: object) -> _T:
    """Construct a type instance without validation.

    For BaseModel subclasses, uses model_construct / __construct__.
    For other types, returns the value as-is.
    """
    if isinstance(value, type_):
        return value

    if isinstance(value, Mapping) and (inspect.isclass(type_) and issubclass(type_, BaseModel)):
        return type_.construct(**value)  # type: ignore[return-value]

    return cast(_T, value)


def is_basemodel(type_: type) -> bool:
    """Check if a type is a BaseModel subclass."""
    try:
        return issubclass(type_, BaseModel)
    except TypeError:
        return False
