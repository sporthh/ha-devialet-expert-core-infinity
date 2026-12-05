# Changelog

## 1.2.1 — localization and clearer diagnostics

- Add English, German and French to the card and visual editor, following the current HA user language with English fallback. Respect independent number-format settings.
- Add complete French integration strings and native HA translation keys for action/setup failures.
- Add concise diagnostic labels and detailed option help, including packet limits, privacy, passive capture and reload behavior.
- Replace household/cartridge-specific example labels and verify translation parity, language changes and regional variants.

## 1.2.0 — publication preparation

- Rename to Devialet Expert Core Infinity and use the new domain `devialet_expert_core_infinity`, intentionally without migration from the private prototype.
- Move native integration, tests and tools to a standard repository structure; exclude historical code, installers, vendors and build payloads.
- Apply MIT licensing, preserve protocol provenance and include a license with the installed component.
- Add Marketplace metadata template, My Home Assistant installation/setup buttons, GitHub validation workflows and release instructions.
- Keep the dashboard card and original integration icon bundled; verify wire output with 210 standalone test vectors, without importing an unlicensed reference controller.

This is a prepared candidate. Public GitHub metadata, remote validation, release publication and catalog inclusion remain separate steps.
