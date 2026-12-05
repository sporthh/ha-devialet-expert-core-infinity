# Release and Marketplace maintenance

The repository uses the MIT license and the integration domain `devialet_expert_core_infinity`. Keep the public-facing README focused on installation and use. Preserve prominent credit to [Andrew Grossman](https://github.com/andrewmgrossman/devialet_expert_remote), the OpenAI Codex AI disclosure and the warranty/liability notices.

## Release checklist

1. Keep the manifest, const.py and package.json versions aligned; update the changelog and installation filename.
2. Run the Python tests, browser tests and `python tools/validate_release.py --public`. GitHub hassfest, HACS validation and Linux tests must pass for the release commit.
3. Run `python tools/build_zip.py`. It creates an HA installation archive and a repository source archive, each with a SHA256 file. Only the explicitly selected public files are included; do not upload local environments, credentials, downloaded dependencies or diagnostic exports.
4. Prepare a GitHub release targeting the checked commit. Attach the archives and checksums and verify the notices and credits in the release body. Publishing the release is a separate action; a draft is not an installable public release.
5. Test the My Home Assistant repository button and setup button against a real HA installation. The direct repository button can be used before catalog inclusion once a release exists.

For a fork/new repository, `python tools/configure_repository.py --owner YOUR_GITHUB_NAME --repository YOUR_REPOSITORY` updates maintainer, documentation/issue URLs and the repository button locally. Keep required credits and disclosure intact.

## Catalog inclusion

Only the repository owner or a major contributor should submit the catalog request. Ensure the repository is public, has a description, issues enabled and relevant topics, then create a complete GitHub release after the required checks pass. Submit an alphabetical `owner/repository` entry to the integration list in `hacs/default`, using its complete PR checklist and links to the release and passing HACS/hassfest runs. This repository does not submit that request automatically.

Marketplace installation and HA Core inclusion are separate processes. Since 1 December 2026, new Core integrations are curated/invited by HA. Current primary sources:

- https://contributors.home-assistant.io/marketplace/guides/integrations/
- https://contributors.home-assistant.io/marketplace/guides/catalog/
- https://contributors.home-assistant.io/blog/2026/12/01/new-integrations-go-to-the-marketplace/

## Icon provenance

The runtime icons are exported from `tools/integration-icon-master.png` with `npm run build:icon` at 256 and 512 pixels. The generation prompt and tool provenance are in `tools/icon-prompt.txt`. The reference product photograph is not part of this repository. Do not describe stylization as an automatic copyright/design/trademark clearance.
