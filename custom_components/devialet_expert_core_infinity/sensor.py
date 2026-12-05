# SPDX-License-Identifier: MIT
"""Observed device values and passive packet diagnostics."""
from datetime import datetime
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.helpers.entity import EntityCategory
from .entity import ExpertEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([ExpertSensor(entry, key) for key in
        ("observed_volume", "observed_source", "udp_packets", "last_valid_packet")])


class ExpertSensor(ExpertEntity, SensorEntity):
    def __init__(self, entry, key):
        super().__init__(entry, key)
        self.key = key
        if key == "observed_volume":
            self._attr_native_unit_of_measurement = "dB"
        if key in ("udp_packets", "last_valid_packet"):
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if key == "last_valid_packet":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def available(self):
        return True if self.key in ("udp_packets", "last_valid_packet") else super().available

    @property
    def native_value(self):
        state = self.state_data
        if self.key == "observed_volume":
            return state["volume_db"]
        if self.key == "observed_source":
            slot = str(state["channel"])
            name = state["channels"].get(slot)
            return f"{slot}: {name}" if name is not None else None
        if self.key == "udp_packets":
            return state["packets_received"]
        return datetime.fromisoformat(state["last_valid_at"]) if state["last_valid_at"] else None

    @property
    def extra_state_attributes(self):
        state = self.state_data
        if self.key == "observed_source":
            return {**super().extra_state_attributes, "reported_channels": state["channels"]}
        if self.key == "udp_packets":
            return {**super().extra_state_attributes, **{key: state[key] for key in ("receiver_active", "packets_valid", "packets_rejected",
                "last_packet_length", "last_packet_at", "last_error", "last_command",
                "packet_header_hex", "status_crc_received", "status_crc_calculated", "status_crc_matches",
                "status_format", "integrity")}}
        return super().extra_state_attributes
