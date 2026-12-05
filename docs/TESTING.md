# Verification and acceptance — 2026-12-05

## Local automated checks

- **47 Python tests passed**, covering protocol/transport, HA adapters, translated action/capture errors, translation reproducibility and release boundaries. They include real loopback UDP, exclusive binding, passive startup, sender/CRC/structure rejection, status loss/recovery, receiver restart, command serialization, fresh-generation confirmation, timeout/unload handling, input/volume gates and configuration options.
- 210 command vector cases cover 193 half-dB targets, 15 source slots and both power states, with four complete header outputs per case. The tests no longer load the research controller.
- Six anonymized device-status fixtures verify the recorded power/input/volume transitions. Unknown header metadata, device names and source labels are replaced.
- 129 isolated headless Edge browser checks passed: observed power/input/volume, service mapping, one volume command per slider commit, bounds/permissions, standby/wake, errors, no optimistic updates, safe text, editor configuration, responsive layout and automatic per-installation input buttons. German light/dark/mobile and English/French screenshots were regenerated from simulated data. Input checks cover 12/15 inputs, exact custom names and renames, independent display filtering, editor selection, permissions, long labels and responsive columns. Language checks cover live switching of the same card/editor, regional variants, English fallback, tooltips/accessibility, target preview, error fallback, and number-format overrides. The ha-form entity picker is a test double, not the full HA editor.
- Resource registration tests cover lazy-load preservation, existing URL/type updates, duplicate/concurrent calls, retry after resource-store failure, YAML read-only behavior and removal of this integration’s resource only. Browser tests serve the bundle over local HTTP and import it as an ES module, including a duplicate-import check. HA APIs were checked against the official 2026.11.3 source and 2026.12.0 wheel; adapters remain test doubles.
- 28 imported HA symbols/modules were found by static source inspection in the official HA 2026.12.0 wheel. This is an API-name check, not a full HA runtime test.
- Local package checks verify matching versions, new domain, complete English/German/French translation key and placeholder sets, MIT license retention, JSON/Python syntax, original PNG dimensions and real repository metadata.
- Release-tool checks verify repository/button reconfiguration, fixture identifier removal and exclusion of unrelated files, vendor binaries, node_modules and local environments from the public file list.

Startup coverage includes confirmation after the normal command timeout, translated pending startup text without optimistic on-state, explicit role-based entity discovery, ambiguous-device fallback and list-mode input selection. Full HA selector rendering and actual amplifier boot timing still require installation testing.

Standby discovery checks cover unavailable input/volume entities with retained capability metadata and preservation of platform capabilities. Catalog checks cover descriptive registration, preview opt-in and labelled sample values that cannot send commands or appear outside preview mode. The full HA card-picker rendering still needs on-system confirmation.

Native slider integration uses a contract double for HA’s documented source-level properties and slider-moved/value-changed events. Checks cover deferred registration/upgrade, numeric dB bounds/step, no command while dragging or cancelling, one command on commit, duplicate/out-of-bounds rejection, disabled standby and a 44px fallback hit area. Native HA rendering/gestures remain to verify on a real HA frontend; the standalone screenshots show the fallback. No HA frontend source is redistributed.

Regression for 1.3.6: the 1.3.5 code failed the native release sequence (target -62.5 dB was overwritten to observed -59.5 dB before commit). The fixed code passes that same synchronous property-read sequence and cancellation cleanup; cancelled gestures send no command.

## Hardware verification scope

Functional feedback and control have been reported as correct on an Expert Pro amplifier with Core Infinity. This is limited device verification, not a universal model/firmware certification or an independently witnessed safety assessment. Automated tests cannot establish compatibility for every installation.

## Still to verify on the new installation

- Run the prepared hassfest and HACS jobs in the public GitHub repository; local checks do not substitute for them. No remote CI success or catalog acceptance is claimed here.
- Test the My Home Assistant repository button, installation of a real release, config/options flows, icon cache and bundled frontend registration on HAOS.
- Compare source and volume feedback with the physical device/remote before enabling commands. Validate each input slot, a deliberately quiet volume target, standby and wake after a longer standby interval.
- Verify HA restart, unload/removal, prolonged network interruption/recovery and unchanged playback availability.
- The observed Da profile has no verified application CRC. Device models/firmware beyond the initial configuration are unverified.

Automated checks use isolated browser state and loopback simulators. They do not send commands to a live amplifier.
