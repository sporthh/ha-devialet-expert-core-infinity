# SPDX-License-Identifier: MIT
"""UI configuration; setup is passive even if the device is offline."""
from dataclasses import asdict
try:
    import probatio as vol  # Bundled with current Home Assistant Core.
except ModuleNotFoundError:
    import voluptuous as vol  # Bundled with older Home Assistant releases.

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from . import settings_for
from .const import DEFAULTS, DOMAIN
from .protocol import Settings


def schema(values, *, options=False, channels=None):
    fields = {
        vol.Required("host", default=values["host"]): str,
        vol.Required("volume_min", default=values["volume_min"]): vol.Coerce(float),
        vol.Required("volume_max", default=values["volume_max"]): vol.Coerce(float),
        vol.Required("stale_seconds", default=values["stale_seconds"]): vol.Coerce(float),
        vol.Required("command_timeout", default=values["command_timeout"]): vol.Coerce(float),
        vol.Required("accept_da_status", default=values["accept_da_status"]): bool,
    }
    if not options:
        fields[vol.Required("name", default=values["name"])] = str
    else:
        fields[vol.Required("allow_commands", default=values["allow_commands"])] = bool
        fields[vol.Required("capture_diagnostics", default=values["capture_diagnostics"])] = bool
        fields[vol.Required("source_slots", default=list(values["confirmed_channels"]))] = selector.SelectSelector(
            selector.SelectSelectorConfig(multiple=True, options=[
                {"value": slot, "label": f"{slot}: {name}"} for slot, name in sorted((channels or {}).items(), key=lambda item: int(item[0])) if int(slot) < 15
            ])
        )
    return vol.Schema(fields)


class ExpertConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        errors = {}
        values = {**DEFAULTS, **(user_input or {})}
        if user_input is not None:
            try:
                settings = Settings(**values)
            except (ValueError, TypeError):
                errors["base"] = "invalid_settings"
            else:
                await self.async_set_unique_id(DOMAIN)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=settings.name, data=asdict(settings))
        return self.async_show_form(step_id="user", data_schema=schema(values), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return ExpertOptionsFlow()


class ExpertOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        previous = settings_for(self.config_entry)
        values = asdict(previous)
        runtime = getattr(self.config_entry, "runtime_data", None)
        channels = {**previous.confirmed_channels}
        if runtime and runtime.hub.status:
            channels.update(runtime.hub.status.get("channels", {}))
        values["confirmed_channels"] = {slot: name for slot, name in previous.confirmed_channels.items()
                                        if channels.get(slot) == name}
        errors = {}
        if user_input is not None:
            submitted = dict(user_input)
            slots = submitted.pop("source_slots", [])
            if any(slot not in channels for slot in slots):
                errors["base"] = "invalid_settings"
            else:
                values.update(submitted)
                values["confirmed_channels"] = {slot: channels[slot] for slot in slots}
                if values["host"] != previous.host:
                    # A different device requires a new control/source acceptance.
                    values["allow_commands"] = False
                    values["confirmed_channels"] = {}
                try:
                    settings = Settings(**values)
                except (ValueError, TypeError):
                    errors["base"] = "invalid_settings"
                else:
                    return self.async_create_entry(title="", data=asdict(settings))
        return self.async_show_form(step_id="init", data_schema=schema(values, options=True, channels=channels), errors=errors)
