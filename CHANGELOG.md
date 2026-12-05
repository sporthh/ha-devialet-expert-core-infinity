# Changelog

## 1.3.6 — native slider commit fix

- Fix volume drag release reverting to the old value: HA emits the end-of-movement event immediately before reading the slider value for its commit event. Defer cancellation cleanup until after that synchronous sequence instead of overwriting the pending target.
- Reproduce the actual property-read/event ordering in the regression test, including cancellation without a command. Keep live observed volume and all command limits unchanged.

## 1.3.5 — touch-friendly HA volume slider

- Use Home Assistant’s native ha-control-slider when registered, with a 44px touch surface, dB units, half-dB steps and configured bounds.
- Provide a broad accessible range fallback until the native component loads; automatically replace it without sending commands.
- Preview only during slider-moved and commit once on value-changed; retain actual device feedback and existing permission/standby/error behavior.

## 1.3.4 — card catalog preview and standby discovery

- Name the catalog entry Devialet Expert Pro Core Infinity and enable its visual preview. With no connected device, preview mode shows a labelled, non-interactive example; normal cards never invent device values.
- Keep discovery metadata in capability attributes so unavailable input/volume entities can be assigned during standby or before control is enabled. Preserve platform options, limits and steps.
- Update setup-completion messages and guides to the descriptive catalog name.

## 1.3.3 — startup feedback and card setup

- Allow at least 20 seconds for power-on/wake confirmation while retaining the configured timeout for other commands; show a translated startup hint without optimistic power state.
- Detect card entities from explicit integration device/role metadata, including feedback sensors and wake; preserve manual assignments and avoid ambiguous device selection.
- Show individual visible-input choices as a checkbox list, independently from column count and command permissions.
- Explain why the observed Da status profile needs explicit permission and clarify startup timing in all three integration languages.

## 1.3.2 — dashboard card resource registration

- Register the bundled card as a Lovelace JavaScript module instead of a global extra script, so dashboard resource loading owns its lifecycle and ordering.
- Load existing resources before inspection, update only this card’s URL/type, deduplicate its entries and serialize concurrent setup. Remove its stored entry when the integration is removed.
- Preserve YAML-managed resource configuration and document the explicit module entry for that mode.
- Add English/German/French setup-completion guidance to reload the browser once; emphasize the same step in the quick start.
- Highlight the initially disabled control permission in the README and German setup guide, with a labelled options illustration and exact setting names.
- Test real HTTP ES-module delivery, registration and duplicate imports in the browser, plus resource lifecycle and retry cases.

## 1.3.1 — icon and public documentation

- Replace the generic icon with an AI-generated stylized low-profile amplifier and dial remote. Ship PNG exports, master artwork and generation provenance without the manufacturer photograph or logo.
- Put Andrew Grossman’s protocol work/repository and the OpenAI Codex AI disclosure prominently in the README and release notices.
- Lead with a short setup path; move UDP counters and raw-packet procedures to optional troubleshooting.
- Remove setup-history references from public documentation. Add detailed English/German/French warranty/liability notices with mandatory-law exceptions, without changing MIT permissions.

## 1.3.0 — flexible input display

- Add an independent visual-editor input filter and 1–6 columns, with a responsive three-column limit on narrow cards. Use current device names by default and let card height grow with the number of inputs.
- Test 12/15 inputs, display subsets, renamed inputs, permission boundaries and long labels.
- Fix hassfest findings: config-entry-only configuration schema and explicit HTTP dependency. Add catalog categories/connectivity; run browser CI on supported Ubuntu 24.04 with current Node 24 actions.

## 1.2.1 — localization and clearer diagnostics

- Add English, German and French to the card and visual editor, following the current HA user language with English fallback. Respect independent number-format settings.
- Add complete French integration strings and native HA translation keys for action/setup failures.
- Add concise diagnostic labels and detailed option help, including packet limits, privacy, passive capture and reload behavior.
- Verify translation parity, language changes and regional variants.

## 1.2.0 — publication preparation

- Introduce the native integration domain `devialet_expert_core_infinity`.
- Provide a standard repository structure with source, tests, tools and bounded release packaging.
- Apply MIT licensing, preserve protocol provenance and include a license with the installed component.
- Add Marketplace metadata template, My Home Assistant installation/setup buttons, GitHub validation workflows and release instructions.
- Keep the dashboard card and original integration icon bundled; verify wire output with 210 standalone test vectors, without importing an unlicensed reference controller.

This is a prepared candidate. Public GitHub metadata, remote validation, release publication and catalog inclusion remain separate steps.
