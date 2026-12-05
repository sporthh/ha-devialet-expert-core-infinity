# SPDX-License-Identifier: MIT
"""HA adapter contract tests with explicit test doubles, not an HAOS runtime."""
import asyncio
from dataclasses import asdict
from enum import StrEnum
import importlib
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch

from test_protocol_transport import frame

SOURCE = Path(__file__).resolve().parents[1] / "custom_components/devialet_expert_core_infinity"


def module(name, **values):
    result = types.ModuleType(name)
    result.__dict__.update(values)
    result.__path__ = []
    sys.modules[name] = result
    return result


class Entity:
    pass


class Coordinator:
    def __init__(self, *args, **kwargs): self.data = None
    def async_set_updated_data(self, value): self.data = value


class CoordinatorEntity(Entity):
    def __init__(self, coordinator): self.coordinator = coordinator


class Flow:
    def __init_subclass__(cls, domain=None, **kwargs): super().__init_subclass__(**kwargs)
    def _async_current_entries(self): return []
    async def async_set_unique_id(self, value): self.unique_id = value
    def _abort_if_unique_id_configured(self): pass
    def async_show_form(self, **kwargs): return {"type": "form", **kwargs}
    def async_create_entry(self, **kwargs): return {"type": "create_entry", **kwargs}
    def async_abort(self, **kwargs): return {"type": "abort", **kwargs}


class Selector:
    def __init__(self, config): self.config = config
    def __call__(self, value):
        if not isinstance(value, list): raise ValueError("list required")
        return value


class HAError(Exception):
    def __init__(self, *args, translation_domain=None, translation_key=None, **kwargs):
        super().__init__(*args)
        self.translation_domain = translation_domain
        self.translation_key = translation_key
class NotReady(HAError): pass


def install_doubles():
    entries = module("homeassistant.config_entries", ConfigFlow=Flow, OptionsFlow=Flow)
    module("homeassistant", config_entries=entries)
    module("homeassistant.components")
    module("homeassistant.components.frontend", add_extra_js_url=lambda hass, url: hass.added_urls.append(url))
    module("homeassistant.components.lovelace", LOVELACE_DATA="lovelace")
    module("homeassistant.components.http", StaticPathConfig=lambda url, path, cache: types.SimpleNamespace(url=url, path=path, cache=cache))
    module("homeassistant.helpers")
    module("homeassistant.helpers.config_validation", config_entry_only_config_schema=lambda domain: {"domain": domain})
    platform = StrEnum("Platform", {key.upper(): key for key in ("switch", "select", "number", "sensor", "binary_sensor", "button")})
    module("homeassistant.const", Platform=platform, EVENT_HOMEASSISTANT_STOP="homeassistant_stop")
    module("homeassistant.core", callback=lambda fn: fn)
    module("homeassistant.exceptions", HomeAssistantError=HAError, ConfigEntryNotReady=NotReady)
    module("homeassistant.helpers.entity", EntityCategory=types.SimpleNamespace(DIAGNOSTIC="diagnostic"))
    module("homeassistant.helpers.device_registry", DeviceInfo=dict)
    module("homeassistant.helpers.selector", SelectSelector=Selector, SelectSelectorConfig=dict)
    module("homeassistant.helpers.update_coordinator", DataUpdateCoordinator=Coordinator, CoordinatorEntity=CoordinatorEntity)
    for domain, cls in (("switch", "SwitchEntity"), ("select", "SelectEntity"), ("number", "NumberEntity"),
                        ("sensor", "SensorEntity"), ("binary_sensor", "BinarySensorEntity"), ("button", "ButtonEntity")):
        values = {cls: type(cls, (Entity,), {})}
        if domain == "number": values["NumberMode"] = types.SimpleNamespace(SLIDER="slider")
        if domain == "sensor": values["SensorDeviceClass"] = types.SimpleNamespace(TIMESTAMP="timestamp")
        if domain == "binary_sensor": values["BinarySensorDeviceClass"] = types.SimpleNamespace(CONNECTIVITY="connectivity")
        module(f"homeassistant.components.{domain}", **values)
    module("homeassistant.components.diagnostics", async_redact_data=lambda data, keys: data)


install_doubles()
spec = importlib.util.spec_from_file_location("_expert_adapter_tests", SOURCE / "__init__.py", submodule_search_locations=[str(SOURCE)])
integration = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = integration
spec.loader.exec_module(integration)
flow_module = importlib.import_module(spec.name + ".config_flow")
proto = importlib.import_module(spec.name + ".protocol")
wire = importlib.import_module(spec.name + ".transport")


class Entry:
    entry_id = "test_entry"
    def __init__(self, settings=None):
        self.data = asdict(settings or proto.Settings(host="127.0.0.1"))
        self.options = {}
        self.callbacks = []
        self.runtime_data = None
    def async_on_unload(self, callback): self.callbacks.append(callback)
    def add_update_listener(self, callback): return lambda: None


class Resources:
    """Model HA's lazy storage load and the res_type-to-type API boundary."""
    def __init__(self, items=(), *, read_only=False):
        self.stored = [dict(item) for item in items]
        self.items = []
        self.loaded = False
        self.read_only = read_only
        self.created = 0
        self.updated = []
        self.deleted = []

    async def async_get_info(self):
        await asyncio.sleep(0)
        if not self.loaded:
            self.items = [dict(item) for item in self.stored]
            self.loaded = True
        return {"resources": len(self.items)}

    def async_items(self):
        return self.items

    async def async_create_item(self, data):
        assert self.loaded and not self.read_only
        self.created += 1
        item = {"id": f"created_{self.created}", "url": data["url"], "type": data["res_type"]}
        self.items.append(item)
        return item

    async def async_update_item(self, item_id, data):
        assert self.loaded and not self.read_only
        self.updated.append(item_id)
        item = next(item for item in self.items if item["id"] == item_id)
        item.update(url=data["url"], type=data["res_type"])
        return item

    async def async_delete_item(self, item_id):
        assert self.loaded and not self.read_only
        self.deleted.append(item_id)
        self.items = [item for item in self.items if item["id"] != item_id]


def frontend_hass(items=(), *, mode="storage"):
    resources = Resources(items, read_only=mode != "storage")
    return types.SimpleNamespace(
        data={"lovelace": types.SimpleNamespace(resources=resources, resource_mode=mode)},
        added_urls=[], http=types.SimpleNamespace(async_register_static_paths=AsyncMock()))


class AdapterTests(unittest.IsolatedAsyncioTestCase):
    async def test_translated_action_errors_keep_their_reason(self):
        entry, hub = self.entry_with_hub()
        power = importlib.import_module(spec.name + ".switch").ExpertPower(entry, "power")
        hub.async_command = AsyncMock(side_effect=wire.CommandError("internal detail", "confirmation_timeout"))
        with self.assertRaises(HAError) as error:
            await power.async_turn_off()
        self.assertEqual(error.exception.translation_key, "confirmation_timeout")
        self.assertEqual(error.exception.translation_domain, "devialet_expert_core_infinity")
        source = importlib.import_module(spec.name + ".select").ExpertSource(entry, "source")
        with self.assertRaises(HAError) as error:
            await source.async_select_option("9: Not enabled")
        self.assertEqual(error.exception.translation_key, "source_not_enabled")

    async def test_diagnostic_capture_has_translated_instructions_and_limit(self):
        entry, hub = self.entry_with_hub()
        capture = importlib.import_module(spec.name + ".button").ExpertCapture(entry, "capture_packet")
        with self.assertRaises(HAError) as error:
            await capture.async_press()
        self.assertEqual(error.exception.translation_key, "capture_unavailable")
        hub.settings = proto.Settings(host="127.0.0.1", capture_diagnostics=True)
        hub.datagram_received(frame(), ("127.0.0.1", 45454))
        for _ in range(8):
            await capture.async_press()
        with self.assertRaises(HAError) as error:
            await capture.async_press()
        self.assertEqual(error.exception.translation_key, "capture_full")

    async def test_bundled_card_registered_once(self):
        hass = frontend_hass()
        self.assertTrue(await integration.async_setup(hass, {}))
        self.assertTrue(await integration.async_setup(hass, {}))
        hass.http.async_register_static_paths.assert_awaited_once()
        resources = hass.data["lovelace"].resources
        self.assertEqual(resources.created, 1)
        self.assertEqual(resources.items[0]["type"], "module")
        self.assertTrue(resources.items[0]["url"].startswith('/devialet_expert_core_infinity/devialet-control-card.js?v='))
        self.assertEqual(hass.added_urls, [])
        registered = hass.http.async_register_static_paths.call_args.args[0][0]
        self.assertEqual(Path(registered.path).parts[-2:], ('frontend', 'devialet-control-card.js'))
        self.assertTrue(registered.cache)

    async def test_resource_loads_before_inspection_and_updates_own_entry(self):
        url = '/devialet_expert_core_infinity/devialet-control-card.js'
        other = {"id":"other", "url":"/local/other-card.js", "type":"module"}
        external = {"id":"external", "url":"https://example.invalid"+url, "type":"module"}
        hass = frontend_hass([other, external, {"id":"own", "url":url+'?v=old', "type":"js"}])
        await integration.async_setup(hass, {})
        resources = hass.data["lovelace"].resources
        self.assertEqual(resources.created, 0)
        self.assertEqual(resources.updated, ["own"])
        self.assertEqual(resources.items[:2], [other, external])
        self.assertEqual(resources.items[2]["type"], "module")
        self.assertNotEqual(resources.items[2]["url"], url+'?v=old')

    async def test_concurrent_frontend_registration_has_one_route_and_resource(self):
        hass = frontend_hass()
        await asyncio.gather(*(integration.async_setup(hass, {}) for _ in range(5)))
        hass.http.async_register_static_paths.assert_awaited_once()
        self.assertEqual(hass.data["lovelace"].resources.created, 1)

    async def test_frontend_resource_failure_can_retry_without_registering_route_twice(self):
        hass = frontend_hass()
        resources = hass.data["lovelace"].resources
        with patch.object(resources, "async_create_item", AsyncMock(side_effect=OSError("storage busy"))):
            with self.assertRaises(OSError): await integration.async_setup(hass, {})
        await integration.async_setup(hass, {})
        hass.http.async_register_static_paths.assert_awaited_once()
        self.assertEqual(resources.created, 1)

    async def test_duplicate_own_resources_are_deduplicated(self):
        url = '/devialet_expert_core_infinity/devialet-control-card.js'
        hass = frontend_hass([{"id":"a", "url":url, "type":"module"},
                              {"id":"b", "url":url+'?v=old', "type":"module"}])
        await integration.async_setup(hass, {})
        resources = hass.data["lovelace"].resources
        self.assertEqual(len(resources.items), 1)
        self.assertEqual(resources.deleted, ["b"])

    async def test_yaml_resource_config_is_never_changed(self):
        hass = frontend_hass(mode="yaml")
        with self.assertLogs(integration.__name__+'.frontend', level='WARNING') as logs:
            await integration.async_setup(hass, {})
        self.assertIn('type: module', logs.output[0])
        await integration.async_setup(hass, {})
        resources = hass.data["lovelace"].resources
        self.assertEqual(resources.items, [])
        self.assertEqual(resources.created, 0)

    async def test_yaml_existing_module_needs_no_extra_global_script(self):
        item = {"url":"/devialet_expert_core_infinity/devialet-control-card.js?v=manual", "type":"module"}
        hass = frontend_hass([item], mode="yaml")
        await integration.async_setup(hass, {})
        self.assertEqual(hass.data["lovelace"].resources.items, [item])
        self.assertEqual(hass.added_urls, [])

    async def test_remove_entry_removes_only_own_resource(self):
        other = {"id":"other", "url":"/local/other.js", "type":"module"}
        hass = frontend_hass([other])
        await integration.async_setup(hass, {})
        await integration.async_remove_entry(hass, Entry())
        await integration.async_remove_entry(hass, Entry())
        self.assertEqual(hass.data["lovelace"].resources.items, [other])

    async def test_config_flow_passive_and_invalid(self):
        flow = flow_module.ExpertConfigFlow()
        form = await flow.async_step_user()
        self.assertEqual(form["type"], "form")
        invalid = await flow.async_step_user({"host": "0.0.0.0"})
        self.assertEqual(invalid["errors"], {"base": "invalid_settings"})
        created = await flow.async_step_user({"host": "127.0.0.1"})
        self.assertEqual(created["type"], "create_entry")
        self.assertFalse(created["data"]["allow_commands"])
        self.assertFalse(created["data"]["accept_da_status"])
        self.assertEqual(created["data"]["confirmed_channels"], {})
        self.assertEqual(flow.unique_id, "devialet_expert_core_infinity")
        flow._async_current_entries = lambda: [Entry()]
        self.assertEqual((await flow.async_step_user())["reason"], "single_instance_allowed")

    async def test_da_profile_and_control_are_separate_options(self):
        flow = flow_module.ExpertOptionsFlow()
        flow.config_entry = Entry()
        result = await flow.async_step_init({"accept_da_status": True, "allow_commands": False, "source_slots": []})
        self.assertTrue(result["data"]["accept_da_status"])
        self.assertFalse(result["data"]["allow_commands"])

    def entry_with_hub(self, *, enabled=True):
        settings = proto.Settings(host="127.0.0.1", allow_commands=enabled, confirmed_channels={"1": "Phono"})
        entry = Entry(settings)
        hub = wire.ExpertHub(settings)
        hub.transport = object()
        hub.datagram_received(frame(), ("127.0.0.1", 45454))
        entry.runtime_data = integration.ExpertRuntime(hub, Coordinator(), settings)
        return entry, hub

    async def test_options_host_change_resets_control(self):
        entry, hub = self.entry_with_hub()
        flow = flow_module.ExpertOptionsFlow()
        flow.config_entry = entry
        result = await flow.async_step_init({"host": "192.0.2.156", "allow_commands": True, "source_slots": ["1"]})
        self.assertEqual(result["type"], "create_entry")
        self.assertFalse(result["data"]["allow_commands"])
        self.assertEqual(result["data"]["confirmed_channels"], {})

    async def test_renamed_source_not_preselected(self):
        entry, hub = self.entry_with_hub()
        hub.datagram_received(frame(name="Renamed"), ("127.0.0.1", 45454))
        flow = flow_module.ExpertOptionsFlow()
        flow.config_entry = entry
        form = await flow.async_step_init()
        marker = next(key for key in form["data_schema"].schema if str(key) == "source_slots")
        self.assertEqual(marker.default(), [])

    async def test_entities_observed_values_and_actions(self):
        entry, hub = self.entry_with_hub()
        hub.async_command = AsyncMock()
        entities = []
        for platform in integration.PLATFORMS:
            mod = importlib.import_module(spec.name + "." + platform.value)
            await mod.async_setup_entry(None, entry, entities.extend)
        self.assertEqual(len(entities), 10)
        self.assertEqual(len({e._attr_unique_id for e in entities}), 10)
        indexed = {entity._attr_translation_key: entity for entity in entities}
        for key in ("power", "source", "volume_db", "observed_source", "observed_volume", "wake"):
            self.assertEqual(indexed[key].extra_state_attributes["devialet_role"], key)
            self.assertEqual(indexed[key].extra_state_attributes["devialet_device"], entry.entry_id)
        self.assertTrue(indexed["power"].is_on)
        self.assertEqual(indexed["volume_db"].native_value, -60)
        self.assertEqual(indexed["volume_db"]._attr_native_max_value, -30)
        self.assertEqual(indexed["source"].options, ["1: Phono"])
        self.assertEqual(indexed["observed_source"].native_value, "1: Phono")
        await indexed["volume_db"].async_set_native_value(-55.5)
        hub.async_command.assert_awaited_with("volume_db", -55.5)
        await indexed["source"].async_select_option("1: Phono")
        hub.async_command.assert_awaited_with("channel", 1)
        with self.assertRaises(HAError): await indexed["source"].async_select_option("2: Unknown")
        # A stale status never turns into an observed standby; wake remains usable.
        hub.received = None
        self.assertFalse(indexed["power"].available)
        self.assertFalse(indexed["volume_db"].available)
        self.assertFalse(indexed["status_fresh"].is_on)
        self.assertTrue(indexed["wake"].available)
        await indexed["wake"].async_press()
        hub.async_command.assert_awaited_with("power", True)
        hub.async_command.side_effect = wire.CommandError("test timeout")
        with self.assertRaises(HAError) as error:
            await indexed["power"].async_turn_off()
        self.assertEqual(error.exception.translation_domain, "devialet_expert_core_infinity")
        self.assertEqual(error.exception.translation_key, "command_failed")

    async def test_discovery_capabilities_survive_unavailable_and_preserve_platform(self):
        entry, hub = self.entry_with_hub(enabled=False)
        number = importlib.import_module(spec.name + ".number").ExpertVolume(entry)
        source = importlib.import_module(spec.name + ".select").ExpertSource(entry, "source")
        with patch.object(Entity, "capability_attributes", property(lambda entity: {"platform_capability": "retained"}), create=True):
            for entity, role in ((number, "volume_db"), (source, "source")):
                self.assertFalse(entity.available)
                attrs = entity.capability_attributes
                self.assertEqual(attrs["devialet_device"], entry.entry_id)
                self.assertEqual(attrs["devialet_role"], role)
                self.assertEqual(attrs["platform_capability"], "retained")

    async def test_read_only_entity_availability(self):
        entry, hub = self.entry_with_hub(enabled=False)
        number = importlib.import_module(spec.name + ".number").ExpertVolume(entry)
        wake = importlib.import_module(spec.name + ".button").ExpertWake(entry, "wake")
        sensor = importlib.import_module(spec.name + ".sensor").ExpertSensor(entry, "observed_volume")
        self.assertFalse(number.available)
        self.assertFalse(wake.available)
        self.assertTrue(sensor.available)

    async def test_setup_unload_real_loopback(self):
        entry = Entry()
        hass = frontend_hass()
        hass.config_entries = types.SimpleNamespace(async_forward_entry_setups=AsyncMock(), async_unload_platforms=AsyncMock(return_value=True))
        hass.bus = types.SimpleNamespace(async_listen_once=lambda event, handler: lambda: None)
        with patch.object(integration, "ExpertHub", side_effect=lambda settings: wire.ExpertHub(settings, bind_host="127.0.0.1", status_port=0)):
            self.assertTrue(await integration.async_setup_entry(hass, entry))
        self.assertTrue(entry.runtime_data.hub.snapshot()["receiver_active"])
        self.assertFalse(entry.runtime_data.hub.snapshot()["fresh"])
        self.assertTrue(await integration.async_unload_entry(hass, entry))
        self.assertIsNone(entry.runtime_data.hub.transport)


if __name__ == "__main__":
    unittest.main(verbosity=2)
