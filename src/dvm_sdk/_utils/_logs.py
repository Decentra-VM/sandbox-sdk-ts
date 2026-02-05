from __future__ import annotations

import os
import logging
from typing import Optional

logger: logging.Logger = logging.getLogger("dvm_sdk")

# Environment variable used to control log level
_log_env_var = "DVM_SDK_LOG"


def _get_log_level() -> Optional[str]:
    """Read the DVM_SDK_LOG environment variable."""
    return os.environ.get(_log_env_var)


def _parse_log_level(level_str: str) -> int:
    """Parse a log level string into a logging level integer.

    Accepts standard level names (debug, info, warn, warning, error, critical)
    as well as integer values.
    """
    level_str = level_str.strip().upper()

    # Map common aliases
    level_map = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARN": logging.WARNING,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
        "FATAL": logging.FATAL,
    }

    if level_str in level_map:
        return level_map[level_str]

    # Try to parse as integer
    try:
        return int(level_str)
    except ValueError:
        pass

    # Default to WARNING if we can't parse
    return logging.WARNING


def setup_logging() -> None:
    """Set up logging for the dvm_sdk package.

    Reads the DVM_SDK_LOG environment variable to determine the log level.
    If not set, logging is not configured (i.e. the library is silent by
    default).

    This function should only be called once, typically at import time.
    """
    env_val = _get_log_level()
    if env_val is None:
        return

    log_level = _parse_log_level(env_val)

    logger.setLevel(log_level)

    # Only add a handler if there isn't one already
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setLevel(log_level)
        formatter = logging.Formatter(
            "%(levelname)s [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
