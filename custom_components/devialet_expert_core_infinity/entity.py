# SPDX-License-Identifier: MIT
"""Common push entity implementation."""
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .transport import CommandError


class ExpertEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, entry, key):
        runtime = entry.runtime_data
        super().__init__(runtime.coordinator)
        self.hub = runtime.hub
        self.settings = runtime.settings
        self._card_role = key
        self._card_device = entry.entry_id
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)},
            name=self.settings.name, manufacturer="Devialet", model="Expert Pro")

    @property
    def capability_attributes(self):
        # HA retains capabilities even when unavailable, unlike extra attributes.
        # Preserve Number/Select capabilities (bounds, step, options) through MRO.
        return {**(getattr(super(), "capability_attributes", None) or {}),
                "devialet_role": self._card_role, "devialet_device": self._card_device}

    @property
    def extra_state_attributes(self):
        return {"devialet_role": self._card_role, "devialet_device": self._card_device}

    @property
    def state_data(self):
        return self.hub.snapshot()

    @property
    def available(self):
        return self.hub.fresh

    async def command(self, kind, value):
        try:
            await self.hub.async_command(kind, value)
        except CommandError as exc:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key=exc.translation_key) from exc
