# SPDX-License-Identifier: MIT
"""Single asynchronous UDP listener, passive diagnostics and serialized commands."""
import asyncio
import binascii
from datetime import datetime, timezone
import logging
import socket
import time

from .protocol import ProtocolError, Settings, decode_status, encode_command, half_db

_LOGGER = logging.getLogger(__name__)


class CommandError(Exception):
    """An action was rejected, failed to send, or was not observed."""

    def __init__(self, message, translation_key="command_failed"):
        super().__init__(message)
        self.translation_key = translation_key


class ExpertHub(asyncio.DatagramProtocol):
    def __init__(self, settings: Settings, on_update=lambda: None, *,
                 bind_host="0.0.0.0", status_port=45454, command_port=45455,
                 clock=time.monotonic):
        self.settings = settings
        self.on_update = on_update
        self.bind_host, self.status_port, self.command_port = bind_host, status_port, command_port
        self.clock = clock
        self.transport = None
        self._sender = None
        self._loop = None
        self._stale_timer = None
        self._retry_task = None
        self._closing = False
        self._lock = asyncio.Lock()
        self._pending = None
        self._counter = 0
        self.generation = 0
        self.status = None
        self.received = None
        self.packets_received = 0
        self.packets_valid = 0
        self.packets_rejected = 0
        self.last_packet_length = None
        self.last_packet_at = None
        self.last_valid_at = None
        self.last_error = None
        self.last_command = None
        self.packet_header_hex = None
        self.status_crc_received = None
        self.status_crc_calculated = None
        self.packet_samples_hex = []
        self.marked_packet_samples = []
        self._latest_packet = None
        self._sampled_at = -float("inf")
        self._logged_error_at = -float("inf")
        self._last_update_at = -float("inf")
        self._update_timer = None

    def _notify(self, *, immediate=False):
        """Count every packet, but publish repetitive diagnostics at most every 5 s."""
        if self._closing:
            return
        remaining = 5 - (self.clock() - self._last_update_at)
        if immediate or remaining <= 0:
            if self._update_timer:
                self._update_timer.cancel()
                self._update_timer = None
            self._last_update_at = self.clock()
            self.on_update()
        elif self._update_timer is None and self._loop is not None:
            self._update_timer = self._loop.call_later(remaining, self._publish_pending)

    def _publish_pending(self):
        self._update_timer = None
        self._notify(immediate=True)

    @property
    def fresh(self):
        return (self.transport is not None and self.received is not None
                and self.clock() - self.received < self.settings.stale_seconds)

    def snapshot(self):
        fresh = self.fresh
        status = self.status or {}
        channels = status.get("channels", {})
        allowed = {slot: name for slot, name in self.settings.confirmed_channels.items()
                   if channels.get(slot) == name} if fresh else {}
        return {"receiver_active": self.transport is not None, "fresh": fresh,
                "power": status.get("power") if fresh else None,
                "channel": status.get("channel") if fresh else None,
                "volume_db": status.get("volume_db") if fresh else None,
                "channels": dict(channels) if fresh else {},
                "controllable_channels": allowed,
                "packets_received": self.packets_received, "packets_valid": self.packets_valid,
                "packets_rejected": self.packets_rejected, "last_packet_length": self.last_packet_length,
                "last_packet_at": self.last_packet_at, "last_valid_at": self.last_valid_at,
                "last_error": self.last_error, "last_command": self.last_command,
                "packet_header_hex": self.packet_header_hex,
                "status_crc_received": self.status_crc_received,
                "status_crc_calculated": self.status_crc_calculated,
                "status_crc_matches": (self.status_crc_received == self.status_crc_calculated)
                    if self.status_crc_received is not None and self.packet_header_hex != "44 61" else None,
                "packet_samples_hex": list(self.packet_samples_hex),
                "marked_packet_samples": list(self.marked_packet_samples),
                "status_format": status.get("status_format"), "integrity": status.get("integrity")}

    def mark_packet(self):
        """Store the last received frame locally; never transmit a command."""
        if not self.settings.capture_diagnostics or self._latest_packet is None:
            raise ValueError("Rohpaket-Diagnose aktivieren und auf ein Paket warten.")
        if len(self.marked_packet_samples) >= 8:
            raise ValueError("Acht Markierungen vorhanden. Diagnose herunterladen; Neuladen leert die Aufnahme.")
        self.marked_packet_samples.append({"marked_at": datetime.now(timezone.utc).isoformat(),
            "packet_at": self.last_packet_at, "packet_hex": self._latest_packet.hex()})
        self._notify(immediate=True)

    async def async_start(self):
        self._loop = asyncio.get_running_loop()
        self._closing = False
        self._sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sender.setblocking(False)
        try:
            await self._bind()
        except BaseException:
            self._sender.close()
            self._sender = None
            raise

    async def _bind(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            # No SO_REUSEADDR: never steal traffic from another integration.
            sock.bind((self.bind_host, self.status_port))
            sock.setblocking(False)
            await self._loop.create_datagram_endpoint(lambda: self, sock=sock)
        except BaseException:
            sock.close()
            raise

    def connection_made(self, transport):
        self.transport = transport
        self._notify(immediate=True)

    def connection_lost(self, exc):
        self.transport = None
        if self._closing:
            return
        self.last_error = "receiver_closed" if exc is None else f"receiver_error:{exc}"
        self._notify(immediate=True)
        if self._retry_task is None or self._retry_task.done():
            self._retry_task = self._loop.create_task(self._retry())

    async def _retry(self):
        while not self._closing:
            await asyncio.sleep(5)
            try:
                await self._bind()
                return
            except OSError as exc:
                self.last_error = f"bind_failed:{exc}"
                self._notify()

    def error_received(self, exc):
        self.last_error = f"udp_error:{exc}"
        self._notify(immediate=True)

    def datagram_received(self, packet, addr):
        if self._closing or addr[0] != self.settings.host:
            return
        self.packets_received += 1
        self.last_packet_length = len(packet)
        self.last_packet_at = datetime.now(timezone.utc).isoformat()
        if self.settings.capture_diagnostics and len(packet) <= 2048:
            self._latest_packet = bytes(packet)
        if (self.settings.capture_diagnostics and len(self.packet_samples_hex) < 3
                and len(packet) <= 2048 and self.clock() - self._sampled_at >= 1):
            self.packet_samples_hex.append(packet.hex())
            self._sampled_at = self.clock()
        # Minimal diagnostics even on invalid headers, without raw payload/names.
        self.packet_header_hex = packet[:2].hex(" ")
        self.status_crc_received = packet[596:598].hex() if len(packet) == 598 else None
        self.status_crc_calculated = (binascii.crc_hqx(packet[:596], 0xffff).to_bytes(2, "big").hex()
                                      if len(packet) == 598 else None)
        try:
            status = decode_status(packet, accept_da=self.settings.accept_da_status)
        except ProtocolError as exc:
            self.packets_rejected += 1
            error_changed = self.last_error != str(exc)
            self.last_error = str(exc)
            if self.clock() - self._logged_error_at >= 30:
                _LOGGER.warning("Status rejected: %s (length %d)", exc, len(packet))
                self._logged_error_at = self.clock()
            self._notify(immediate=error_changed)
            return
        state_changed = status != self.status or not self.fresh
        self.status, self.received = status, self.clock()
        self.last_valid_at = self.last_packet_at
        self.packets_valid += 1
        self.generation += 1
        self.last_error = None
        if self._stale_timer:
            self._stale_timer.cancel()
        self._stale_timer = self._loop.call_later(self.settings.stale_seconds, self._expire) if self._loop else None
        if self._pending:
            future, kind, value, generation = self._pending
            if not future.done() and self.generation > generation and status[kind] == value:
                future.set_result(True)
        self._notify(immediate=state_changed)

    def _expire(self):
        self._stale_timer = None
        self._notify(immediate=True)

    async def async_command(self, kind, value):
        if not self.settings.allow_commands:
            raise CommandError("Steuerung gesperrt: erst in den Integrationsoptionen freigeben.", "control_disabled")
        if self._closing or self._sender is None or self.transport is None:
            raise CommandError("UDP-Empfaenger nicht bereit.", "receiver_unavailable")
        if self._lock.locked():
            raise CommandError("Ein anderer Befehl laeuft bereits.", "command_busy")
        async with self._lock:
            if kind not in ("power", "volume_db", "channel"):
                raise CommandError("Unbekannter Befehl.", "invalid_command")
            if kind == "volume_db":
                try:
                    half_db(value, self.settings.volume_min, self.settings.volume_max)
                except ValueError as exc:
                    raise CommandError(str(exc), "invalid_command") from exc
            state = self.snapshot()
            if kind != "power" and (not state["fresh"] or not state["power"]):
                raise CommandError("Frischer On-Status erforderlich.", "fresh_status_required")
            if kind == "channel" and (type(value) is not int or str(value) not in state["controllable_channels"]):
                raise CommandError("Quelle ist nicht freigegeben oder wurde umbenannt.", "source_not_enabled")
            try:
                packets, next_counter = encode_command(kind, value, self._counter)
            except ValueError as exc:
                raise CommandError(str(exc), "invalid_command") from exc
            future = asyncio.get_running_loop().create_future()
            self._pending = (future, kind, value, self.generation)
            self._counter = next_counter
            try:
                for packet in packets:
                    await self._loop.sock_sendto(self._sender, packet, (self.settings.host, self.command_port))
                self.last_command = {"kind": kind, "value": value, "result": "sent"}
                _LOGGER.info("Command sent: %s=%s", kind, value)
                self._notify(immediate=True)
                try:
                    # A cold start needs considerably longer than input/volume changes.
                    timeout = max(20.0, self.settings.command_timeout) if kind == "power" and value is True else self.settings.command_timeout
                    await asyncio.wait_for(future, timeout)
                except TimeoutError as exc:
                    self.last_command["result"] = "confirmation_timeout"
                    _LOGGER.warning("Command sent, confirmation timeout: %s=%s", kind, value)
                    raise CommandError("Befehl gesendet, Zielwert nicht rechtzeitig beobachtet. Nicht blind wiederholen.", "confirmation_timeout") from exc
                self.last_command["result"] = "observed"
                _LOGGER.info("Target observed: %s=%s", kind, value)
            except OSError as exc:
                self.last_command = {"kind": kind, "value": value, "result": "send_failed"}
                raise CommandError("UDP-Sendefehler; Teillieferung moeglich.", "send_failed") from exc
            finally:
                self._pending = None
                if not future.done():
                    future.cancel()
                self._notify(immediate=True)

    async def async_close(self):
        self._closing = True
        self._latest_packet = None
        if self._update_timer:
            self._update_timer.cancel()
            self._update_timer = None
        if self._stale_timer:
            self._stale_timer.cancel()
            self._stale_timer = None
        if self._pending and not self._pending[0].done():
            self._pending[0].cancel()
        if self._retry_task:
            self._retry_task.cancel()
            await asyncio.gather(self._retry_task, return_exceptions=True)
            self._retry_task = None
        if self.transport:
            self.transport.close()
            self.transport = None
        if self._sender:
            self._sender.close()
            self._sender = None
        await asyncio.sleep(0)
