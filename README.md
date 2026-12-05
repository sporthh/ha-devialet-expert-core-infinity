# Devialet Expert Core Infinity

<img src="custom_components/devialet_expert_core_infinity/brand/icon.png" width="96" height="96" align="right" alt="Stylized Expert amplifier and remote">

Power, input selection and absolute volume in dB for Devialet Expert amplifiers with Core Infinity, directly in Home Assistant. Includes a dashboard card with your device’s input names, selectable input buttons and a full-width volume slider.

> **Credit to Andrew Grossman:** his [Devialet Expert Pro Network Control project](https://github.com/andrewmgrossman/devialet_expert_remote) and protocol investigations provided the essential foundation for this integration. Thank you for making that work available. This is an independently written Home Assistant implementation, not a redistribution of his controller. [Provenance](NOTICE.md).
>
> **AI disclosure:** the integration, dashboard card, translations, tests and documentation were created by **OpenAI Codex (AI)**, with human requirements and device feedback. The icon was created using OpenAI image generation. AI-generated software can contain mistakes; automated tests do not establish universal device compatibility or safety.
>
> **MIT / no warranty:** provided **AS IS**, without warranty, to the maximum extent permitted by law. Liability exclusions, operating risks and mandatory legal exceptions are described in [DISCLAIMER.md](DISCLAIMER.md). No affiliation with or endorsement by Devialet, Home Assistant or OpenAI is implied.

## Quick start

1. **Install** with the Marketplace button below and restart Home Assistant if prompted. The button requires a published GitHub release; a catalog listing is not required for direct repository installation.
2. Under **Settings → Devices & services → Add integration**, choose **Devialet Expert Core Infinity** and enter the amplifier’s IPv4 address. The amplifier and HA should be on the same local network. For a device using the Core Infinity **Da** status format, select **Allow alternative status format (Da)** during setup; details are in the field’s help text.
3. Switch the amplifier on. Its power, input and volume should appear automatically. Once those readings match the device, open the integration’s **Options**, choose an appropriate maximum volume, enable control and select the inputs you want to control. Start at a quiet level; -30 dB is a suggestion, not a guaranteed safe acoustic level.
4. Once the integration has finished loading, **reload this browser page once** (or reopen/refresh the Companion app). Then add **Devialet Expert Pro Core Infinity** to your dashboard. The card automatically assigns the integration’s control entities, feedback sensors and wake button when one device is identifiable; you can change them in the editor. Choose individual inputs in **Inputs shown on this card**; the separate column count only changes their layout. The names come from your amplifier. [Card guide](docs/CARD.md).

[![Open the repository in your Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=sporthh&repository=ha-devialet-expert-core-infinity&category=integration)

**Step 2 — only after installation and a Home Assistant restart:**

[![Set up Devialet Expert Core Infinity](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=devialet_expert_core_infinity)

The first button opens the repository in your own HA Marketplace; confirm installation there. **The second button only starts configuration; it does not install the integration.** Install first, restart Home Assistant (a browser refresh is not sufficient), then use the second button on that same HA instance. If HA reports that UI configuration is unsupported, check whether **Devialet Expert Core Infinity** appears under **Devices & services → Add integration**. If it is absent or setup still fails, check the HA logs for `devialet_expert_core_infinity` or `config_flow`; an unavailable or failed-to-load component can produce this message. No separate Python installation or additional runtime packages are needed.

### Enable control after setup

> **Control is OFF by default.** Receiving device values does not enable power, input or volume commands. Open **Settings → Devices & services → Devialet Expert Core Infinity → Options** (the configure/gear button on the integration entry). After checking the reported values and setting suitable volume limits, turn on **Allow control commands** and save. In German this is **Steuerbefehle erlauben**; in French, **Autoriser les commandes**.
>
> For input switching, also select the **Verified input numbers** you have checked on the amplifier. The card’s selection of visible input buttons is a separate display setting and does not grant control permission.

![Illustrative options guide highlighting Allow control commands, which is off by default](docs/images/enable-control.png)

*Illustration with the integration’s English labels, not a screenshot of a personal HA installation. The actual layout varies by HA version and language.*

![Dashboard card showing simulated device values](docs/images/preview-light.png)

## What you get

- Device feedback for power, current input and volume, including changes made with the physical remote.
- Power/standby, a separate wake button, verified input selection and half-dB volume commands within configurable limits.
- A card that shows only the inputs you select. Empty display selection means all inputs enabled in the integration. Display selection and control permission are separate settings.
- Device-assigned input names, multiple button rows and 1–6 columns, with at most three columns on a narrow card.
- English, German and French integration/card/editor text. Card/editor language follows the HA user setting; other languages fall back to English. Numbers follow HA’s formatting preference. Custom names are not translated.
- Local communication; no account or cloud service is required. Raw packet diagnostics are optional and off by default.

## Compatibility

Home Assistant **2026.11.0 or newer**, including HAOS. Hardware verification has covered an Expert Pro with Core Infinity; other models and firmware need confirmation. One amplifier / integration entry per HA instance is supported.

The alternative `Da` status profile is opt-in and uses structural validation; its application CRC is **unverified**. The separate `Dr` profile retains CRC validation. These are status-format differences, not proof that every Core Infinity firmware behaves identically. [Protocol details](docs/PROTOCOL.md).

## Troubleshooting — only if needed

- **No device values:** check the amplifier IP, that it is on, and whether the selected status format matches the device. Network details are in the [setup/troubleshooting guide](docs/INSTALLATION_DE.md).
- **Cannot bind UDP 45454:** another Devialet receiver or probe on HA may already use it. Only one listener should own the port.
- **An input is missing or disabled:** check the integration’s enabled input numbers and the card’s display selection. A renamed input needs its command mapping checked again.
- **The card is missing:** installation from the Marketplace only downloads files; also set up the integration under Devices & services, wait for it to load, then fully reload the browser and reopen Add card. The normal dashboard resource mode is registered automatically. For YAML-managed resources, add the module as shown in the [card guide](docs/CARD.md).
- **Turning on takes a while:** the card shows a startup message; power-on/wake waits at least 20 seconds for actual device feedback. Other commands keep the configured confirmation timeout.
- **A command times out:** the amplifier may already have executed it while feedback was delayed. Check its actual state before repeating.

UDP status arrives on **45454**; commands use **45455** to the amplifier. For VLANs/VMs, broadcasts must reach HA. Setup sends no commands. Volume limits apply to this integration, not the physical remote or other controllers.

**Advanced packet diagnostics** is for troubleshooting, not normal operation. It retains up to three automatic and eight manually saved packets in memory until reload. **Save status packet for diagnostics** saves an already received packet; it sends no request. Raw packets and input labels can contain device identifiers or personal data. Review diagnostics before sharing them.

## Manual installation, updates and removal

Manual installation: extract `Devialet-Expert-Core-Infinity-HA-1.3.6.zip`, copy `custom_components/devialet_expert_core_infinity` to `/config/custom_components/`, restart HA and add the integration.

Update through the Marketplace and restart when prompted. To remove it, delete the integration entry, uninstall it from the Marketplace (or remove the manually installed component folder), restart HA and remove its dashboard cards.

[German setup guide](docs/INSTALLATION_DE.md) · [Testing](docs/TESTING.md) · [License review](docs/LICENSE_REVIEW.md) · [Contributing](CONTRIBUTING.md) · [Release guide](docs/PUBLISHING.md)
