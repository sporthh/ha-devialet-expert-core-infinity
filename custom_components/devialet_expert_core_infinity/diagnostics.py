# SPDX-License-Identifier: MIT
"""Diagnostics with redacted configuration; raw packet capture is explicitly opt-in."""
from homeassistant.components.diagnostics import async_redact_data


async def async_get_config_entry_diagnostics(hass, entry):
    runtime = entry.runtime_data
    return async_redact_data({"configuration": {**entry.data, **entry.options},
        "receiver": runtime.hub.snapshot()}, {"host", "name", "device_name"})
