# SPDX-License-Identifier: MIT
"""Wake command remains available without current amplifier status."""
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from .entity import ExpertEntity
from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ExpertWake(entry, "wake"), ExpertCapture(entry, "capture_packet")])


class ExpertCapture(ExpertEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self):
        return self.settings.capture_diagnostics and self.hub._latest_packet is not None

    async def async_press(self):
        try:
            self.hub.mark_packet()
        except ValueError as exc:
            key = "capture_full" if len(self.hub.marked_packet_samples) >= 8 else "capture_unavailable"
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key=key) from exc


class ExpertWake(ExpertEntity, ButtonEntity):
    @property
    def available(self):
        return self.settings.allow_commands and self.hub.transport is not None

    async def async_press(self):
        await self.command("power", True)
