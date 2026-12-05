# SPDX-License-Identifier: MIT
"""Native integration for Devialet Expert amplifiers with Core Infinity."""
from dataclasses import dataclass
import logging

from homeassistant.const import EVENT_HOMEASSISTANT_STOP, Platform
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.helpers import config_validation as cv

from .const import DEFAULTS, DOMAIN
from .protocol import Settings
from .transport import ExpertHub
from .frontend import async_register_card, async_remove_card

PLATFORMS = [Platform.SWITCH, Platform.SELECT, Platform.NUMBER, Platform.SENSOR,
             Platform.BINARY_SENSOR, Platform.BUTTON]
_LOGGER = logging.getLogger(__name__)
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


def settings_for(entry):
    values = {**DEFAULTS, **entry.data, **entry.options}
    return Settings(**{key: values[key] for key in DEFAULTS})


@dataclass
class ExpertRuntime:
    hub: ExpertHub
    coordinator: DataUpdateCoordinator
    settings: Settings


async def async_setup(hass, config):
    await async_register_card(hass)
    return True


async def async_setup_entry(hass, entry):
    await async_register_card(hass)
    settings = settings_for(entry)
    coordinator = DataUpdateCoordinator(hass, _LOGGER, config_entry=entry, name=DOMAIN)
    hub = ExpertHub(settings)
    hub.on_update = lambda: coordinator.async_set_updated_data(hub.snapshot())
    try:
        await hub.async_start()
    except OSError as exc:
        raise ConfigEntryNotReady(translation_domain=DOMAIN, translation_key="port_unavailable") from exc
    entry.runtime_data = ExpertRuntime(hub, coordinator, settings)
    coordinator.async_set_updated_data(hub.snapshot())
    async def _async_stop(event):
        await hub.async_close()
    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _async_stop))
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except BaseException:
        await hub.async_close()
        raise
    return True


async def _async_options_updated(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.hub.async_close()
        return True
    return False


async def async_remove_entry(hass, entry):
    await async_remove_card(hass)
