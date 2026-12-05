# SPDX-License-Identifier: MIT
"""Independent Expert Pro wire implementation; no Home Assistant dependencies.

Protocol reference: Andrew Grossman, commit
bd1daed67c9fdc941742e3ac5ad1060d29b22741. No upstream source copied.
"""
import binascii
from dataclasses import dataclass, field
import ipaddress
import math
import struct


class ProtocolError(ValueError):
    """Rejected status datagram."""


def half_db(value, minimum=-96.0, maximum=0.0):
    if (type(value) not in (int, float) or not minimum <= value <= maximum
            or not math.isfinite(value) or value * 2 != round(value * 2)):
        raise ValueError(f"dB must be finite, within {minimum}..{maximum}, in 0.5 dB steps")
    return float(value)


@dataclass(frozen=True)
class Settings:
    host: str = "192.0.2.10"
    name: str = "Devialet Expert"
    volume_min: float = -96.0
    volume_max: float = -30.0
    stale_seconds: float = 5.0
    command_timeout: float = 4.0
    allow_commands: bool = False
    capture_diagnostics: bool = False
    accept_da_status: bool = False
    confirmed_channels: dict = field(default_factory=dict)

    def __post_init__(self):
        ip = ipaddress.IPv4Address(self.host)
        if ip.is_multicast or ip.is_unspecified or str(ip) == "255.255.255.255":
            raise ValueError("An IPv4 unicast host is required")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Device name required")
        half_db(self.volume_min)
        half_db(self.volume_max, self.volume_min, 0)
        for value in (self.stale_seconds, self.command_timeout):
            if type(value) not in (float, int) or not math.isfinite(value) or not 1 <= value <= 60:
                raise ValueError("Timeouts must be between 1 and 60 seconds")
        if type(self.allow_commands) is not bool:
            raise ValueError("allow_commands must be boolean")
        if type(self.capture_diagnostics) is not bool:
            raise ValueError("capture_diagnostics must be boolean")
        if type(self.accept_da_status) is not bool:
            raise ValueError("accept_da_status must be boolean")
        if not isinstance(self.confirmed_channels, dict):
            raise ValueError("Invalid channel mapping")
        for slot, name in self.confirmed_channels.items():
            if not isinstance(slot, str) or str(int(slot)) != slot or not 0 <= int(slot) < 15 or not isinstance(name, str) or not name:
                raise ValueError("Invalid confirmed channel")


def decode_status(packet, *, accept_da=False):
    if len(packet) != 598:
        raise ProtocolError(f"length:{len(packet)} (expected 598)")
    observed_da = packet[:2] == b"Da"
    if observed_da and not accept_da:
        raise ProtocolError("da_profile_not_enabled")
    if not observed_da and packet[:2] != b"Dr":
        raise ProtocolError("header")
    if not observed_da and binascii.crc_hqx(packet[:596], 0xffff) != int.from_bytes(packet[596:598], "big"):
        raise ProtocolError("crc")
    # Device captures: 30 typed source records ending at byte 562, followed by
    # power/source/volume and zero padding. No application CRC identified for Da.
    # This profile is deliberately separate from the documented CRC profile.
    if observed_da and (packet[562] & 0x7e != 0x40 or packet[563] & 1
                        or packet[564] != 0 or any(packet[566:])):
        raise ProtocolError("da_state_structure")
    channels = {}
    try:
        for slot in range(30 if observed_da else 15):
            start = 52 + slot * 17
            if packet[start] not in ((48, 49, 51, 52) if observed_da else (48, 49)):
                raise ProtocolError("channel_flag")
            if packet[start] != 48:
                channels[str(slot)] = packet[start + 1:start + 17].split(b"\0", 1)[0].decode("utf-8")
                if observed_da and not channels[str(slot)]:
                    raise ProtocolError("da_empty_source")
        name = packet[19:50].split(b"\0", 1)[0].decode("utf-8")
    except UnicodeError as exc:
        raise ProtocolError("utf8") from exc
    channel = packet[563] >> 2
    if channel > (29 if observed_da else 14):
        raise ProtocolError("channel_range")
    if observed_da and (not name or str(channel) not in channels):
        raise ProtocolError("da_current_source")
    return {"device_name": name, "power": bool(packet[562] & 128),
            "channel": channel, "muted": bool(packet[563] & 2),
            "volume_db": packet[565] / 2.0 - 97.5, "channels": channels,
            "status_format": "observed_da598" if observed_da else "documented_crc598",
            "integrity": "structure_only" if observed_da else "crc_verified"}


def encode_command(kind, value, counter):
    """Return the four command repetitions and the next 8-bit counter."""
    body = bytearray(142)
    body[:2] = b"Dr"
    if kind == "power":
        if type(value) is not bool:
            raise ValueError("Power must be boolean")
        body[6], body[7] = int(value), 1
    elif kind == "volume_db":
        db = half_db(value)
        body[7] = 4
        body[8:10] = b"\0\0" if db == 0 else struct.pack(">f", db)[:2]
    elif kind == "channel":
        if type(value) is not int or not 0 <= value < 15:
            raise ValueError("Invalid slot")
        body[7] = 5
        fixed = {0: 0xffe0, 1: 0x3f80, 2: 0x4000, 3: 0x4040}
        encoded = fixed.get(value, 0x4000 | (value << 5))
        body[8] = encoded >> 8
        body[9] = (encoded & 255) >> (1 if value > 7 else 0)
    else:
        raise ValueError("Unsupported command")
    packets = []
    for _ in range(4):
        body[3], body[5] = counter & 255, (counter & 255) >> 1
        body[12:14] = binascii.crc_hqx(body[:12], 0xffff).to_bytes(2, "big")
        packets.append(bytes(body))
        counter = (counter + 1) & 255
    return packets, counter
