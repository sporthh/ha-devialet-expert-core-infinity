# Contributing

Use Python 3.14 and Node.js 24. Install test dependencies with `python -m pip install -r requirements-dev.txt` and `npm ci`. For browser tests, run `npx playwright install chromium` (Linux CI uses `--with-deps`).

Run `python -m unittest discover -s tests -v`, `python tools/validate_release.py`, and `npm test`. On Windows with an existing Edge installation, set `BROWSER_PATH` to its executable for the npm commands. These tests use loopback UDP and mocked HA/browser state; they must never target a real amplifier automatically.

`python tools/build_zip.py` creates separate installation and source-repository archives in dist. Builds use an explicit inclusion list and exclude private archives, downloaded sources, node_modules and virtual environments.

The Python adapter tests use HA API doubles and real probatio; they are not a full HA runtime test. Test real HA loading, updates/unload and hardware changes separately. Do not enable live commands without the device owner's agreement. Keep default command permissions off.

Use original contributions or compatible, explicitly licensed dependencies. Document protocol facts and provenance; do not copy source from unlicensed projects. Contributions are accepted under the project MIT license. Review any diagnostic attachments for identifiers before including fixtures.
