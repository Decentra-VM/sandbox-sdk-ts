# File generated from our OpenAPI spec by Stainless. See CONTRIBUTING.md for details.

from .._models import BaseModel

__all__ = ["SandboxCreateResponse"]


class SandboxCreateResponse(BaseModel):
    id: str
    """Sandbox ID"""

    cpu: float
    """CPU count (API units, minimum 1)"""

    created_at: str
    """Creation timestamp"""

    memory: float
    """Memory size in MiB"""

    name: str
    """Sandbox name"""

    status: str
    """Sandbox status"""

    storage: float
    """Storage size in GB"""
