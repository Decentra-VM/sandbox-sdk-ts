from __future__ import annotations

from ._utils import (
    flatten as flatten,
    is_dict as is_dict,
    is_list as is_list,
    is_given as is_given,
    is_mapping as is_mapping,
    is_iterable as is_iterable,
    lru_cache as lru_cache,
    json_safe as json_safe,
    quote as quote,
    coerce_float as coerce_float,
    coerce_integer as coerce_integer,
    coerce_boolean as coerce_boolean,
    maybe_coerce_float as maybe_coerce_float,
    maybe_coerce_integer as maybe_coerce_integer,
    maybe_coerce_boolean as maybe_coerce_boolean,
    required_args as required_args,
    extract_files as extract_files,
    file_from_path as file_from_path,
    strip_not_given as strip_not_given,
    deepcopy_minimal as deepcopy_minimal,
    get_async_library as get_async_library,
    get_required_header as get_required_header,
)

from ._typing import (
    is_list_type as is_list_type,
    is_dict_type as is_dict_type,
    is_union_type as is_union_type,
    is_literal_type as is_literal_type,
    is_iterable_type as is_iterable_type,
    is_annotated_type as is_annotated_type,
    is_required_type as is_required_type,
    is_not_required_type as is_not_required_type,
    is_type_alias as is_type_alias,
    extract_type_arg as extract_type_arg,
    extract_type_var_from_base as extract_type_var_from_base,
    strip_annotated_type as strip_annotated_type,
)

from ._transform import (
    PropertyInfo as PropertyInfo,
    maybe_transform as maybe_transform,
    async_maybe_transform as async_maybe_transform,
)

from ._logs import (
    logger as logger,
    setup_logging as setup_logging,
)

from ._proxy import (
    LazyProxy as LazyProxy,
)

from ._reflection import (
    function_has_argument as function_has_argument,
    assert_signatures_in_sync as assert_signatures_in_sync,
    get_function_return_type as get_function_return_type,
)

from ._streams import (
    consume_sync_iterator as consume_sync_iterator,
    consume_async_iterator as consume_async_iterator,
)

from ._sync import (
    asyncify as asyncify,
    run_sync as run_sync,
    async_to_sync as async_to_sync,
)

from ._compat import (
    get_args as get_args,
    get_origin as get_origin,
    is_union as is_union,
    is_typeddict as is_typeddict,
    model_json as model_json,
    model_dump as model_dump,
    model_validate as model_validate,
)

from ._datetime_parse import (
    parse_date as parse_date,
    parse_time as parse_time,
    parse_datetime as parse_datetime,
)
