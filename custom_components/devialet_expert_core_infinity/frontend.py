# SPDX-License-Identifier: MIT
"""Serve the bundled dashboard card via HA's built-in frontend."""
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig

from .const import DOMAIN, VERSION

_DATA_KEY = f"{DOMAIN}_frontend_registered"
_URL = f"/{DOMAIN}/devialet-control-card.js"


async def async_register_card(hass):
    if hass.data.get(_DATA_KEY):
        return
    await hass.http.async_register_static_paths([
        StaticPathConfig(_URL, str(Path(__file__).parent / "frontend/devialet-control-card.js"), True)
    ])
    add_extra_js_url(hass, f"{_URL}?v={VERSION}")
    hass.data[_DATA_KEY] = True
