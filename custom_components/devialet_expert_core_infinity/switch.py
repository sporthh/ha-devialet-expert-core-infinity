# SPDX-License-Identifier: MIT
"""Observed amplifier power state; no optimistic state changes."""
from homeassistant.components.switch import SwitchEntity
from .entity import ExpertEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ExpertPower(entry, "power")])


class ExpertPower(ExpertEntity, SwitchEntity):
    @property
    def is_on(self):
        return self.state_data["power"]

    async def async_turn_on(self, **kwargs):
        await self.command("power", True)

    async def async_turn_off(self, **kwargs):
        await self.command("power", False)
