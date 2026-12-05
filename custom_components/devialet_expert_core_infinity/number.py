# SPDX-License-Identifier: MIT
"""Absolute dB control with validated bounds and half-dB resolution."""
from homeassistant.components.number import NumberEntity, NumberMode
from .entity import ExpertEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ExpertVolume(entry)])


class ExpertVolume(ExpertEntity, NumberEntity):
    _attr_native_unit_of_measurement = "dB"
    _attr_native_step = 0.5
    _attr_mode = NumberMode.SLIDER

    def __init__(self, entry):
        super().__init__(entry, "volume_db")
        self._attr_native_min_value = self.settings.volume_min
        self._attr_native_max_value = self.settings.volume_max

    @property
    def available(self):
        return super().available and self.settings.allow_commands and self.state_data["power"] is True

    @property
    def native_value(self):
        return self.state_data["volume_db"]

    async def async_set_native_value(self, value):
        await self.command("volume_db", value)
