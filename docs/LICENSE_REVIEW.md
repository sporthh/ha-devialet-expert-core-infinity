# License and provenance review — 2026-12-05

## Scope and result

Reviewed the source, generated icon, fixtures, documentation and the two explicitly selected release archives for this native HA project. The selected license for this project's original contributions is MIT; a full copy accompanies both repository and installed component.

**Result:** no bundled third-party source with a missing or incompatible redistribution license was identified in the publication scope. This is a technical provenance review, not a binding legal opinion, proof of original authorship, patent clearance or guarantee against third-party claims.

## Findings

| Item | Finding / handling |
| --- | --- |
| Native Python integration | Independently written. Runtime imports are Python standard library and HA APIs; no added pip requirements. |
| Card and editor | Original JavaScript/CSS, no copied card library, CDN or bundled frontend dependency. |
| Icon | New OpenAI-generated stylized amplifier/remote illustration. A product image was used as subject reference; that photograph and its logo are not distributed. The generated master and prompt are included. Stylization does not itself establish copyright/design/trademark clearance. |
| Research controller | Grossman commit bd1daed67c9fdc941742e3ac5ad1060d29b22741 had no explicit redistribution license. None of its source, tests, images or documentation is in the public archives. |
| Other reviewed projects | No RZomerman or gnulabis/devimote source or GPL implementation is incorporated. Consulting protocol facts does not itself relicense an original implementation as GPL; actual code copying would need a separate license analysis. |
| Wire encoder/decoder | Fixed offsets, message identifiers and output bytes are interoperability facts. CRC uses binascii; volume uses IEEE-754 struct packing, rather than the reference's hand-written algorithms. |
| Test data | 210 command-output vectors contain factual wire headers, not source. Six status fixtures have replaced names, labels and unknown identifying header bytes. No diagnostic exports are included. |
| Development tools | probatio and Playwright installed separately for tests. Their packages retain their own licenses; virtual environments and node_modules are not shipped. CI references external actions rather than copying their implementation. |
| Product names | Used to identify compatibility; independent community-project statement present. MIT does not grant trademark rights. |

A line comparison of protocol.py with the pinned controller found no blocks of two or more identical nonblank/non-comment lines. This limited check supplements manual review; it cannot prove absence of protected similarity. The review did not use this metric as a legal conclusion. The original controller file's SHA256 was `bf1622d1d1f7dbd89ac4fb358a306bf9ed410e2b00a7293ddf2ea44d8d21d3fd`.

This was source-informed development, **not clean-room development**. Attribution documents provenance and does not create redistribution permission for the reference. MIT applies to the project’s contributions to the extent rights are held, not the absent research projects or product brands. If future contributions copy third-party code, recheck permission, attribution and license compatibility before merging.

## Legal sources checked

- MIT license text and notice condition: https://opensource.org/license/mit
- German UrhG §69a(2): underlying ideas/principles, including interface ideas/principles, are distinguished from protected expression: https://www.gesetze-im-internet.de/urhg/__69a.html
- German MarkenG §23: identifying/reference use of marks is subject to its conditions, including honest commercial practices: https://www.gesetze-im-internet.de/markeng/__23.html
- Source repository reviewed: https://github.com/andrewmgrossman/devialet_expert_remote

The scope is German/EU copyright and the identified source licenses; no worldwide legal clearance is claimed. No decompilation exemption or patent license is inferred merely from public availability of the reference. If a rights holder disputes the provenance, review the specific contribution before further distribution.

## AI disclosure and image/notice limitations

The README and NOTICE prominently credit Andrew Grossman’s protocol work and state that OpenAI Codex (AI) created the integration, card, translations, documentation and tests with human requirements/device feedback. The icon was generated with OpenAI image generation. No independent copyright in purely AI-generated material or universal third-party rights clearance is asserted.

For the icon, [UrhG §23](https://www.gesetze-im-internet.de/urhg/__23.html) distinguishes an adaptation from a work with sufficient distance; calling an image stylized or AI-generated does not settle that question. The illustration uses a different, simplified single-unit composition without branding, but product-design/trademark questions are not conclusively resolved by this technical review. The MIT license does not waive third-party rights.

DISCLAIMER.md explains broad warranty/liability exclusions without claiming that mandatory liability can be waived. It preserves applicable mandatory rights and does not change the MIT permissions. This is not a lawyer-approved legal opinion.
