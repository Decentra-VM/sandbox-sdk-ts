from __future__ import annotations

import re
from datetime import date, time, datetime, timezone, timedelta
from typing import Union, Optional


# ISO 8601 date/time patterns
_DATE_RE = re.compile(
    r"(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})"
)

_TIME_RE = re.compile(
    r"(?P<hour>\d{2}):(?P<minute>\d{2})"
    r"(?::(?P<second>\d{2})"
    r"(?:\.(?P<microsecond>\d+))?)?"
    r"(?P<tzinfo>Z|[+-]\d{2}(?::?\d{2})?)?$"
)

_DATETIME_RE = re.compile(
    r"(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})"
    r"[T ]"
    r"(?P<hour>\d{2}):(?P<minute>\d{2})"
    r"(?::(?P<second>\d{2})"
    r"(?:\.(?P<microsecond>\d+))?)?"
    r"(?P<tzinfo>Z|[+-]\d{2}(?::?\d{2})?)?$"
)


def _parse_timezone(tz_str: Optional[str]) -> Optional[timezone]:
    """Parse a timezone string into a timezone object.

    Accepts:
        - 'Z' or 'z' for UTC
        - '+HH:MM' or '-HH:MM'
        - '+HHMM' or '-HHMM'
        - '+HH' or '-HH'
    """
    if tz_str is None or tz_str == "":
        return None
    if tz_str in ("Z", "z"):
        return timezone.utc

    sign = 1 if tz_str[0] == "+" else -1
    tz_str = tz_str[1:]

    # Remove colon if present
    tz_str = tz_str.replace(":", "")

    if len(tz_str) == 2:
        hours = int(tz_str)
        minutes = 0
    elif len(tz_str) == 4:
        hours = int(tz_str[:2])
        minutes = int(tz_str[2:])
    else:
        raise ValueError(f"Invalid timezone offset: {tz_str!r}")

    offset = timedelta(hours=hours, minutes=minutes) * sign
    return timezone(offset)


def _parse_microsecond(us_str: Optional[str]) -> int:
    """Parse a microsecond string, padding/truncating to 6 digits."""
    if us_str is None:
        return 0
    # Pad or truncate to 6 digits
    us_str = us_str[:6].ljust(6, "0")
    return int(us_str)


def parse_date(value: Union[str, date]) -> date:
    """Parse a date from an ISO 8601 string or return a date object as-is.

    Accepts formats like:
        - '2024-01-15'
    """
    if isinstance(value, date) and not isinstance(value, datetime):
        return value

    if isinstance(value, datetime):
        return value.date()

    if not isinstance(value, str):
        raise TypeError(f"Expected a string or date, got {type(value)}")

    match = _DATE_RE.fullmatch(value)
    if match is None:
        raise ValueError(f"Invalid date format: {value!r}")

    return date(
        year=int(match.group("year")),
        month=int(match.group("month")),
        day=int(match.group("day")),
    )


def parse_time(value: Union[str, time]) -> time:
    """Parse a time from an ISO 8601 string or return a time object as-is.

    Accepts formats like:
        - '14:30'
        - '14:30:00'
        - '14:30:00.123456'
        - '14:30:00Z'
        - '14:30:00+05:30'
    """
    if isinstance(value, time):
        return value

    if not isinstance(value, str):
        raise TypeError(f"Expected a string or time, got {type(value)}")

    match = _TIME_RE.fullmatch(value)
    if match is None:
        raise ValueError(f"Invalid time format: {value!r}")

    tz = _parse_timezone(match.group("tzinfo"))
    second = int(match.group("second")) if match.group("second") is not None else 0
    microsecond = _parse_microsecond(match.group("microsecond"))

    return time(
        hour=int(match.group("hour")),
        minute=int(match.group("minute")),
        second=second,
        microsecond=microsecond,
        tzinfo=tz,
    )


def parse_datetime(value: Union[str, datetime]) -> datetime:
    """Parse a datetime from an ISO 8601 string or return a datetime object as-is.

    Accepts formats like:
        - '2024-01-15T14:30:00'
        - '2024-01-15T14:30:00Z'
        - '2024-01-15T14:30:00+05:30'
        - '2024-01-15T14:30:00.123456Z'
        - '2024-01-15 14:30:00'
    """
    if isinstance(value, datetime):
        return value

    if not isinstance(value, str):
        raise TypeError(f"Expected a string or datetime, got {type(value)}")

    match = _DATETIME_RE.fullmatch(value)
    if match is None:
        raise ValueError(f"Invalid datetime format: {value!r}")

    tz = _parse_timezone(match.group("tzinfo"))
    second = int(match.group("second")) if match.group("second") is not None else 0
    microsecond = _parse_microsecond(match.group("microsecond"))

    return datetime(
        year=int(match.group("year")),
        month=int(match.group("month")),
        day=int(match.group("day")),
        hour=int(match.group("hour")),
        minute=int(match.group("minute")),
        second=second,
        microsecond=microsecond,
        tzinfo=tz,
    )
