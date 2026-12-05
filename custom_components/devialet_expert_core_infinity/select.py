# SPDX-License-Identifier: MIT
"""Only explicitly released slot/name pairs are controllable."""
from homeassistant.components.select import SelectEntity
from homeassistant.exceptions import HomeAssistantError
from .entity import ExpertEntity
from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ExpertSource(entry, "source")])


class ExpertSource(ExpertEntity, SelectEntity):
    @property
    def options(self):
        return [f"{slot}: {name}" for slot, name in self.state_data["controllable_channels"].items()]

    @property
    def current_option(self):
        state = self.state_data
        slot = str(state["channel"])
        name = state["controllable_channels"].get(slot)
        return f"{slot}: {name}" if name is not None else None

    @property
    def available(self):
        return (super().available and self.settings.allow_commands
                and self.state_data["power"] is True and bool(self.options))

    async def async_select_option(self, option):
        if option not in self.options:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="source_not_enabled")
        await self.command("channel", int(option.split(":", 1)[0]))
