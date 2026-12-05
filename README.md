# Devialet Expert Core Infinity

![Integration icon](custom_components/devialet_expert_core_infinity/brand/icon.png)

Control a Devialet Expert amplifier with Core Infinity directly from Home Assistant: power, input selection and absolute volume in dB, with status received from the amplifier. Includes a dashboard card with separate input buttons and a full-width volume slider.

Independent community project, not affiliated with or endorsed by Devialet. Devialet and Core Infinity identify compatible products; no manufacturer artwork is included. This project is MIT licensed.

![Dashboard card, simulated device](docs/images/preview-light.png)

## Compatibility

- Home Assistant **2026.11.0 or newer**. Works inside Home Assistant Core on HAOS; no additional Python installation or runtime packages.
- Tested by the initial user with an **Expert 440 Pro Dual with Core Infinity**. Other models/firmware and devices without Core Infinity are not verified. Core Infinity is part of the tested configuration, not a proven universal compatibility criterion.
- One amplifier / one integration entry per Home Assistant instance.
- IPv4 UDP status broadcasts must reach HA on **45454**. Control uses UDP **45455** to the configured amplifier address. Another listener must not own HA's status port.
- The observed `Da` / 598-byte status profile is opt-in. Its application CRC is **unverified**; it uses structural validation. The separate documented `Dr` profile retains CRC validation. See [protocol notes](docs/PROTOCOL.md).
- Integration setup, options, entities, action errors, dashboard card and card editor support **English, German and French**. Card/editor text follows the current HA user’s interface language, including regional variants; unsupported languages fall back to English. Numbers follow HA’s number-format preference. Custom titles and device input names are kept as entered/reported.

## Install

The first public release is being prepared at [sporthh/ha-devialet-expert-core-infinity](https://github.com/sporthh/ha-devialet-expert-core-infinity). The installation button requires a published GitHub release. Catalog inclusion is a separate step; a repository can be tested before it is in the catalog.

[![Open the repository in your Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=sporthh&repository=ha-devialet-expert-core-infinity&category=integration)

[![Set up Devialet Expert Core Infinity](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=devialet_expert_core_infinity)

The first button opens this repository in **your own HA Marketplace**; review and confirm installation there. The second starts integration setup after installation. No credentials are sent to this repository.

Manual fallback: extract `Devialet-Expert-Core-Infinity-HA-1.3.0.zip` and copy `custom_components/devialet_expert_core_infinity` to `/config/custom_components/`. Restart Home Assistant, then add **Devialet Expert Core Infinity** under Settings → Devices & services.

**Switching from the private prototype:** remove its integration entry and `/config/custom_components/devialet_expert_local`, then restart HA before installing this integration. The new domain is deliberately independent; old configuration, entity IDs and card references are not migrated. Configure the new entities in the card editor.

## First setup and UDP reception

Enter the amplifier's actual IPv4 address. `192.0.2.10` is a documentation placeholder. Setup is passive: it sends no commands and starts with control disabled.

With the amplifier on, inspect **Received UDP packets**, **Recent device feedback**, **Last valid device feedback**, **Reported input** and **Reported volume**. An increasing packet count proves datagram reception, not valid decoding. If diagnostics report `da_profile_not_enabled` for 598-byte `Da` packets, enable **Allow alternative status format (Da)**, then check the readings against the amplifier/remote. Select the profile only for that matching format.

No packets: check the amplifier IP, same LAN/broadcast domain, VLAN/VM network and availability of UDP 45454 on HA. Disable competing Devialet probes/integrations on HA. Do not solve conflicts by forcing socket sharing. See the [German setup and troubleshooting guide](docs/INSTALLATION_DE.md).

## Enable control

In integration options, check the volume bounds, enable control and select only the input slots you have verified. Input names and slots come from the device; there is no universal TV/Phono/Roon slot mapping. Validate input selection with the amplifier before retaining a permission. Changing the IP resets control and source permissions; renamed sources require approval again.

The suggested maximum of -30 dB is a starting point, not a guaranteed safe acoustic level. Limits apply to commands from this integration, not the physical remote or other controllers. Volume changes use 0.5 dB steps. Commands are serialized and confirmed from a newly observed device state. A timeout means the requested state was not observed in time; the command may already have executed.

## Dashboard card

Reload the browser after installation/update. Add **Devialet Control** to a dashboard and select the power switch, input select and dB number entities in the visual editor. Optional observed-value sensors preserve feedback when control is disabled. Assign the **Wake** button to allow power-on without a fresh status. Choose the inputs to display in the card editor, independently of integration control permissions. An empty display selection shows all enabled inputs. The card uses device-reported names, supports multiple rows, and allows 1–6 columns (at most three on narrow cards). No separate frontend resource is required. [Card instructions](docs/CARD.md).

## Updates, removal and diagnostics

Update through the Marketplace and restart when prompted. Existing configuration for this new domain is retained. To remove: delete the integration entry, uninstall it from the Marketplace (or remove its component folder for a manual installation), and restart HA. Remove dashboard cards that reference its entities.

Diagnostics redact the configured IP/name. **Advanced packet diagnostics** is optional and disabled by default. It keeps up to three automatic and eight manually saved status packets in memory until reload. **Save status packet for diagnostics** saves the latest received packet; it does not request another packet from the device. It is unavailable until advanced diagnostics is enabled and a packet has arrived. Raw packets and input names can contain device identifiers or personal labels. Review/redact diagnostics before posting them.

[Testing and device acceptance](docs/TESTING.md) · [License/provenance review](docs/LICENSE_REVIEW.md) · [Release preparation](docs/PUBLISHING.md) · [Contributing](CONTRIBUTING.md)
