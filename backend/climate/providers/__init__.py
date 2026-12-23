"""Providers: one module per way of reaching a brand's air conditioners.

Each provider module offers start_login/fetch_qr_image/check_login for
signing in and a Client(account) with devices(), status(), model() and
control(). Adding a brand is adding a module here.
"""

from __future__ import annotations

from types import ModuleType

from ..errors import ClimateError
from . import tcl_cloud

PROVIDERS: dict[str, ModuleType] = {tcl_cloud.NAME: tcl_cloud}
DEFAULT = tcl_cloud.NAME


def get(name: str) -> ModuleType:
    try:
        return PROVIDERS[name]
    except KeyError:
        raise ClimateError(f"Unknown provider: {name}", code="usage") from None
