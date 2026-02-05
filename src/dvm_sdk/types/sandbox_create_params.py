# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from __future__ import annotations

from typing import Dict, Optional
from typing_extensions import TypedDict

__all__ = ["SandboxCreateParams", "Resources"]


class SandboxCreateParams(TypedDict, total=False):
    env_vars: Dict[str, str]
    """Environment variables to set in the sandbox"""

    image: str
    """Docker image name (e.g., decentravm/dvm-default-sandbox)"""

    name: str
    """Custom sandbox name (auto-generated as sandbox-{user_id}-{timestamp} if not
    provided)
    """

    resources: Resources

    wait_for_ready: bool
    """Wait for sandbox to be ready before returning"""


class Resources(TypedDict, total=False):
    cpus: float
    """Number of CPUs (minimum: 1, 1 CPU = 0.25 Kubernetes vCPU)"""

    memory: float
    """Memory size in MiB"""

    storage: float
    """Storage size in GB"""
