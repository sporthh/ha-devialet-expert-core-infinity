# Notices and provenance

The independently implemented integration, dashboard card, original amplifier illustration, tests and documentation are distributed under the MIT license in LICENSE. The same license is included inside the installable component folder so it survives Marketplace installation.

Protocol research reference: Andrew Grossman's Devialet Expert Pro Network Control, commit `bd1daed67c9fdc941742e3ac5ad1060d29b22741`:
https://github.com/andrewmgrossman/devialet_expert_remote

No license granting general redistribution was found for that reference. Its controller, web interface, documentation files and images are **not included**. This implementation uses independently written code and documented wire-format facts, verified against command outputs and device captures. The reference is acknowledged, not relicensed under MIT. This was source-informed development, not a clean-room process.

No source from RZomerman/ha-devialet-expert or gnulabis/devimote is included. The CRC operation uses Python's binascii.crc_hqx; volume encoding uses standard IEEE-754 packing. There is no copied CRC implementation or CRC table.

Home Assistant APIs and Python's standard library are provided by the user's environment. Playwright and probatio are development/test dependencies, obtained separately under their own licenses; node_modules, virtual environments and dependency binaries are not included in the repository/install archives.

Devialet, Expert and Core Infinity are product/brand references, not a claim of affiliation or endorsement. The MIT license does not grant rights to third-party trademarks. The icon is original generic amplifier artwork; no third-party photograph or manufacturer logo is shipped. The external My Home Assistant badges are linked from the official service, not bundled artwork.
