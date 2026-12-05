# SPDX-License-Identifier: MIT
"""Fresh status is independent of observed amplifier power."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.helpers.entity import EntityCategory
from .entity import ExpertEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ExpertFresh(entry, "status_fresh")])


class ExpertFresh(ExpertEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self):
        return True

    @property
    def is_on(self):
        return self.hub.fresh
