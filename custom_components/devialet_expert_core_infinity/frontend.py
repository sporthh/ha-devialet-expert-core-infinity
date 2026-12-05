# SPDX-License-Identifier: MIT
"""Serve the card and register it with the dashboard resource collection."""
import asyncio
import logging
from pathlib import Path
from urllib.parse import urlsplit

from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace import LOVELACE_DATA

from .const import DOMAIN, VERSION

_LOGGER = logging.getLogger(__name__)
_DATA_KEY = f"{DOMAIN}_frontend_registration"
_URL = f"/{DOMAIN}/devialet-control-card.js"


def _own_resource(item):
    # Only the integration's relative URL; never change another host's resource.
    url = urlsplit(item.get("url", ""))
    return not url.scheme and not url.netloc and url.path == _URL


def _registration(hass):
    if _DATA_KEY not in hass.data:
        hass.data[_DATA_KEY] = {"lock": asyncio.Lock(), "static_registered": False, "yaml_warned": False}
    return hass.data[_DATA_KEY]


async def async_register_card(hass):
    state = _registration(hass)
    async with state["lock"]:
        if not state["static_registered"]:
            await hass.http.async_register_static_paths([
                StaticPathConfig(_URL, str(Path(__file__).parent / "frontend/devialet-control-card.js"), True)
            ])
            state["static_registered"] = True
        lovelace = hass.data[LOVELACE_DATA]
        resources = lovelace.resources
        # This public API loads storage lazily before inspecting its entries.
        await resources.async_get_info()
        matches = [item for item in resources.async_items() if _own_resource(item)]
        if lovelace.resource_mode != "storage":
            if not any(item.get("type") == "module" for item in matches) and not state["yaml_warned"]:
                _LOGGER.warning(
                    "Dashboard resources are managed in YAML. Add url: %s?v=%s with type: module, "
                    "reload dashboard resources, then reload the browser to use Devialet Control", _URL, VERSION
                )
                state["yaml_warned"] = True
            return
        url = f"{_URL}?v={VERSION}"
        if not matches:
            await resources.async_create_item({"url": url, "res_type": "module"})
        else:
            first = matches[0]
            if first["url"] != url or first.get("type") != "module":
                await resources.async_update_item(first["id"], {"url": url, "res_type": "module"})
            for duplicate in matches[1:]:
                await resources.async_delete_item(duplicate["id"])


async def async_remove_card(hass):
    """Remove only this card's stored resource when the config entry is removed."""
    lovelace = hass.data.get(LOVELACE_DATA)
    if lovelace is None or lovelace.resource_mode != "storage":
        return
    async with _registration(hass)["lock"]:
        await lovelace.resources.async_get_info()
        for item in list(lovelace.resources.async_items()):
            if _own_resource(item):
                await lovelace.resources.async_delete_item(item["id"])
