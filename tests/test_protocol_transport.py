# SPDX-License-Identifier: MIT
"""Real wire/asyncio tests without Home Assistant or a physical amplifier."""
import asyncio
import binascii
import importlib
import importlib.util
import json
from pathlib import Path
import socket
import sys
import types
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "custom_components/devialet_expert_core_infinity"
PACKAGE = "_expert_wire_tests"
package = types.ModuleType(PACKAGE)
package.__path__ = [str(SOURCE)]
sys.modules[PACKAGE] = package
protocol = importlib.import_module(PACKAGE + ".protocol")
transport = importlib.import_module(PACKAGE + ".transport")


def frame(power=True, channel=1, db=-60, name="Phono"):
    packet = bytearray(598)
    packet[:2] = b"Dr"
    packet[19:23] = b"Test"
    for slot in range(15):
        packet[52 + slot * 17] = 48
    packet[69] = 49
    encoded = name.encode()
    packet[70:70 + len(encoded)] = encoded
    packet[562] = 128 if power else 0
    packet[563] = channel << 2
    packet[565] = round((db + 97.5) * 2)
    packet[596:] = binascii.crc_hqx(packet[:596], 65535).to_bytes(2, "big")
    return bytes(packet)


class ProtocolTests(unittest.TestCase):
    def recorded_da_frames(self):
        return json.loads((Path(__file__).parent / "recorded_da598_sanitized.json").read_text(encoding="utf-8"))

    def test_six_recorded_da_states(self):
        for sample in self.recorded_da_frames():
            with self.subTest(sample=sample["label"]):
                state = protocol.decode_status(bytes.fromhex(sample["packet_hex"]), accept_da=True)
                for key in ("power", "channel", "volume_db"):
                    self.assertEqual(state[key], sample[key])
                self.assertEqual(state["channels"]["0"], "TV")
                self.assertEqual(state["channels"]["2"], "Phono")
                self.assertEqual(state["channels"]["8"], "Roon Ready")
                self.assertEqual(state["integrity"], "structure_only")
                self.assertEqual(state["status_format"], "observed_da598")

    def test_da_profile_requires_explicit_selection(self):
        p = bytes.fromhex(self.recorded_da_frames()[0]["packet_hex"])
        with self.assertRaisesRegex(protocol.ProtocolError, "da_profile_not_enabled"):
            protocol.decode_status(p)

    def test_da_structure_rejections(self):
        p = bytes.fromhex(self.recorded_da_frames()[0]["packet_hex"])
        for index, value in ((52, 255), (562, 0), (563, 1), (563, 252), (564, 1), (580, 1), (597, 1)):
            changed = bytearray(p)
            changed[index] = value
            with self.subTest(index=index), self.assertRaises(protocol.ProtocolError):
                protocol.decode_status(changed, accept_da=True)
        with self.assertRaisesRegex(protocol.ProtocolError, "crc"):
            changed = bytearray(frame())
            changed[-1] ^= 1
            protocol.decode_status(changed, accept_da=True)

    def test_manual_capture_bounded_and_read_only(self):
        hub = transport.ExpertHub(protocol.Settings(host="127.0.0.1"))
        with self.assertRaises(ValueError): hub.mark_packet()
        hub.settings = protocol.Settings(host="127.0.0.1", capture_diagnostics=True)
        with self.assertRaises(ValueError): hub.mark_packet()
        p = b"Da" + frame()[2:]
        hub.datagram_received(p, ("127.0.0.1", 45454))
        for _ in range(8): hub.mark_packet()
        with self.assertRaises(ValueError): hub.mark_packet()
        samples = hub.snapshot()["marked_packet_samples"]
        self.assertEqual(len(samples), 8)
        self.assertEqual(bytes.fromhex(samples[0]["packet_hex"]), p)
        self.assertEqual(samples[0]["packet_at"], hub.last_packet_at)
        self.assertFalse(hub.settings.allow_commands)
        self.assertFalse(hub.fresh)

    def test_capture_is_opt_in_bounded_and_rate_limited(self):
        now = [0.0]
        settings = protocol.Settings(host="127.0.0.1")
        hub = transport.ExpertHub(settings, clock=lambda: now[0])
        hub.datagram_received(frame(), ("127.0.0.1", 45454))
        self.assertEqual(hub.packet_samples_hex, [])
        hub.settings = protocol.Settings(host="127.0.0.1", capture_diagnostics=True)
        for i in range(10):
            now[0] = i
            for _ in range(10): hub.datagram_received(frame(), ("127.0.0.1", 45454))
        self.assertEqual(len(hub.packet_samples_hex), 3)
        self.assertEqual(bytes.fromhex(hub.packet_samples_hex[0]), frame())
        self.assertFalse(hub.settings.allow_commands)

    def test_packet_updates_throttled_but_state_changes_immediate(self):
        now = [0.0]
        calls = []
        hub = transport.ExpertHub(protocol.Settings(host="127.0.0.1", stale_seconds=60),
            on_update=lambda: calls.append(now[0]), clock=lambda: now[0])
        hub.transport = object()
        for _ in range(100):
            hub.datagram_received(frame(), ("127.0.0.1", 45454))
        self.assertEqual(hub.packets_valid, 100)
        self.assertEqual(calls, [0.0])
        now[0] = 1
        hub.datagram_received(frame(db=-55), ("127.0.0.1", 45454))
        self.assertEqual(calls, [0.0, 1])
        now[0] = 6
        hub.datagram_received(frame(db=-55), ("127.0.0.1", 45454))
        self.assertEqual(calls, [0.0, 1, 6])

    def test_rejected_packet_updates_throttled(self):
        now = [0.0]
        calls = []
        hub = transport.ExpertHub(protocol.Settings(host="127.0.0.1"),
            on_update=lambda: calls.append(now[0]), clock=lambda: now[0])
        for _ in range(100):
            hub.datagram_received(frame()[:512], ("127.0.0.1", 45454))
        self.assertEqual(hub.packets_rejected, 100)
        self.assertEqual(calls, [0.0])
        now[0] = 5
        hub.datagram_received(frame()[:512], ("127.0.0.1", 45454))
        self.assertEqual(calls, [0.0, 5])

    def test_crc_and_status(self):
        self.assertEqual(binascii.crc_hqx(b"123456789", 65535), 0x29b1)
        state = protocol.decode_status(frame())
        self.assertTrue(state["power"])
        self.assertEqual(state["volume_db"], -60)
        self.assertEqual(state["channels"], {"1": "Phono"})
        self.assertEqual(state["channel"], 1)

    def test_header_diagnostic_does_not_bypass_validation(self):
        p = bytearray(frame())
        p[:2] = b"XX"
        p[596:] = binascii.crc_hqx(p[:596], 65535).to_bytes(2, "big")
        hub = transport.ExpertHub(protocol.Settings(host="127.0.0.1"))
        hub.datagram_received(bytes(p), ("127.0.0.1", 45454))
        state = hub.snapshot()
        self.assertEqual(state["last_error"], "header")
        self.assertEqual(state["packet_header_hex"], "58 58")
        self.assertTrue(state["status_crc_matches"])
        self.assertFalse(state["fresh"])
        self.assertEqual(state["packets_valid"], 0)
        self.assertIsNone(state["power"])

    def test_malformed_packets(self):
        for data in (frame()[:512], frame() + b"x", b"xx" + frame()[2:], frame()[:-1] + b"x"):
            with self.subTest(length=len(data)), self.assertRaises(protocol.ProtocolError):
                protocol.decode_status(data)
        p = bytearray(frame())
        p[52] = 9
        p[596:] = binascii.crc_hqx(p[:596], 65535).to_bytes(2, "big")
        with self.assertRaisesRegex(protocol.ProtocolError, "channel_flag"):
            protocol.decode_status(p)

    def test_volume_validation(self):
        for value in (True, None, "-60", float("nan"), float("inf"), -97, 1, -60.1, 10**400, [], {}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                protocol.half_db(value)
        self.assertEqual(protocol.half_db(-60.5), -60.5)

    def test_settings_validation(self):
        for values in ({"host": "0.0.0.0"}, {"host": "224.0.0.1"}, {"host": "::1"},
                       {"volume_max": -30.1}, {"volume_min": -20, "volume_max": -30},
                       {"stale_seconds": float("nan")}, {"command_timeout": 0},
                       {"allow_commands": 1}, {"confirmed_channels": {"15": "bad"}},
                       {"confirmed_channels": {"01": "bad"}}):
            with self.subTest(values=values), self.assertRaises(ValueError):
                protocol.Settings(**values)
        self.assertFalse(protocol.Settings().allow_commands)

    def test_counter_and_crc(self):
        packets, counter = protocol.encode_command("power", True, 254)
        self.assertEqual([p[3] for p in packets], [254, 255, 0, 1])
        self.assertEqual(counter, 2)
        for p in packets:
            self.assertEqual(len(p), 142)
            self.assertEqual(p[:2], b"Dr")
            self.assertEqual(p[6:8], b"\x01\x01")
            self.assertEqual(int.from_bytes(p[12:14], "big"), binascii.crc_hqx(p[:12], 65535))

    def test_all_recorded_command_vectors(self):
        vectors = json.loads((Path(__file__).parent / "command_vectors.json").read_text(encoding="utf-8"))
        self.assertEqual(len(vectors), 210)
        for vector in vectors:
            with self.subTest(kind=vector["kind"], value=vector["value"]):
                packets, counter = protocol.encode_command(vector["kind"], vector["value"], 0)
                self.assertEqual(counter, 4)
                self.assertEqual([p[:14].hex() for p in packets], vector["headers_hex"])
                self.assertTrue(all(len(p) == 142 and not any(p[14:]) for p in packets))


class HubTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_da_profile_updates_status_without_enabling_control(self):
        self.hub.settings = protocol.Settings(host="127.0.0.1", accept_da_status=True)
        sample = json.loads((Path(__file__).parent / "recorded_da598_sanitized.json").read_text(encoding="utf-8"))[0]
        self.hub.datagram_received(bytes.fromhex(sample["packet_hex"]), ("127.0.0.1", 45454))
        state = self.hub.snapshot()
        self.assertTrue(state["fresh"])
        self.assertTrue(state["power"])
        self.assertEqual(state["volume_db"], -60)
        self.assertEqual(state["integrity"], "structure_only")
        self.assertIsNone(state["status_crc_matches"])
        with self.assertRaisesRegex(transport.CommandError, "gesperrt"):
            await self.hub.async_command("power", False)

    async def asyncSetUp(self):
        self.loop = asyncio.get_running_loop()
        self.sim = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sim.bind(("127.0.0.1", 0))
        self.sim.setblocking(False)
        settings = protocol.Settings(host="127.0.0.1", allow_commands=True,
            stale_seconds=1, command_timeout=1, confirmed_channels={"1": "Phono"})
        self.hub = transport.ExpertHub(settings, bind_host="127.0.0.1", status_port=0,
            command_port=self.sim.getsockname()[1])
        await self.hub.async_start()

    async def asyncTearDown(self):
        await self.hub.async_close()
        self.sim.close()

    async def push(self, **kwargs):
        generation = self.hub.generation
        addr = self.hub.transport.get_extra_info("sockname")
        await self.loop.sock_sendto(self.sim, frame(**kwargs), addr)
        async with asyncio.timeout(1):
            while self.hub.generation == generation:
                await asyncio.sleep(.005)

    async def test_passive_start_and_exclusive_socket(self):
        self.assertIsNone(self.hub.snapshot()["power"])
        with self.assertRaises(TimeoutError):
            await asyncio.wait_for(self.loop.sock_recvfrom(self.sim, 1024), .05)
        other = transport.ExpertHub(self.hub.settings, bind_host="127.0.0.1",
            status_port=self.hub.transport.get_extra_info("sockname")[1])
        try:
            with self.assertRaises(OSError): await other.async_start()
            self.assertIsNone(other._sender)
        finally:
            await other.async_close()

    async def test_status_loss_recovery_and_remote(self):
        await self.push()
        self.assertTrue(self.hub.fresh)
        await asyncio.sleep(1.05)
        state = self.hub.snapshot()
        self.assertFalse(state["fresh"])
        self.assertIsNone(state["power"])
        self.assertIsNone(state["volume_db"])
        await self.push(power=False, db=-55)
        self.assertTrue(self.hub.fresh)
        self.assertFalse(self.hub.snapshot()["power"])
        self.assertEqual(self.hub.snapshot()["volume_db"], -55)

    async def test_invalid_status_and_filter(self):
        self.hub.datagram_received(frame(), ("127.0.0.2", 45454))
        self.assertEqual(self.hub.packets_received, 0)
        self.hub.datagram_received(frame()[:512], ("127.0.0.1", 45454))
        self.assertEqual(self.hub.packets_received, 1)
        self.assertEqual(self.hub.packets_rejected, 1)
        self.assertEqual(self.hub.last_packet_length, 512)
        self.assertFalse(self.hub.fresh)
        await self.push()
        self.assertEqual(self.hub.packets_valid, 1)
        self.assertIsNone(self.hub.last_error)

    async def test_wake_without_status_and_observed_reply(self):
        async def amplifier():
            packets = [(await self.loop.sock_recvfrom(self.sim, 1024))[0] for _ in range(4)]
            self.assertEqual([p[7] for p in packets], [1] * 4)
            self.assertEqual([p[3] for p in packets], [0, 1, 2, 3])
            await self.push()
        task = asyncio.create_task(amplifier())
        await self.hub.async_command("power", True)
        await task
        self.assertEqual(self.hub.last_command["result"], "observed")

    async def test_serialization_and_unload_cancellation(self):
        task = asyncio.create_task(self.hub.async_command("power", True))
        await asyncio.sleep(.01)
        with self.assertRaisesRegex(transport.CommandError, "anderer Befehl"):
            await self.hub.async_command("power", False)
        await self.hub.async_close()
        with self.assertRaises(asyncio.CancelledError): await task
        self.assertFalse(self.hub._lock.locked())

    async def test_timeout_not_old_cached_confirmation(self):
        await self.push()
        with self.assertRaisesRegex(transport.CommandError, "gesendet"):
            await self.hub.async_command("power", False)
        self.assertEqual(self.hub.last_command["result"], "confirmation_timeout")

    async def test_startup_outlasts_normal_command_timeout(self):
        async def amplifier():
            for _ in range(4):
                await self.loop.sock_recvfrom(self.sim, 1024)
            await asyncio.sleep(1.1)  # Normal timeout is one second in this fixture.
            await self.push()
        task = asyncio.create_task(amplifier())
        await self.hub.async_command("power", True)
        await task
        self.assertEqual(self.hub.last_command["result"], "observed")

    async def test_volume_and_source_gates(self):
        for value in (float("nan"), float("inf"), True, "-60", -29, -60.1, 10**400):
            with self.assertRaises(transport.CommandError): await self.hub.async_command("volume_db", value)
        with self.assertRaisesRegex(transport.CommandError, "On-Status"):
            await self.hub.async_command("volume_db", -60)
        await self.push()
        with self.assertRaisesRegex(transport.CommandError, "nicht freigegeben"):
            await self.hub.async_command("channel", 2)
        await self.push(name="Renamed")
        with self.assertRaisesRegex(transport.CommandError, "nicht freigegeben"):
            await self.hub.async_command("channel", 1)

    async def test_read_only_default(self):
        self.hub.settings = protocol.Settings(host="127.0.0.1")
        with self.assertRaisesRegex(transport.CommandError, "gesperrt"):
            await self.hub.async_command("power", True)

    async def test_receiver_restart(self):
        self.hub.transport.close()
        async with asyncio.timeout(7):
            await asyncio.sleep(.01)
            while self.hub.transport is None:
                await asyncio.sleep(.05)
        await self.push()
        self.assertTrue(self.hub.fresh)


if __name__ == "__main__":
    unittest.main(verbosity=2)
