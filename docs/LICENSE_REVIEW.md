# License and provenance review — 2026-12-05

## Scope and result

Reviewed the source, original artwork, fixtures, documentation and two allowlisted release archives prepared for this native HA project. Historical private material is excluded from publication and remains only in an ignored local archive. The selected license for this project's original contributions is MIT; a full copy accompanies both repository and installed component.

**Result:** no bundled third-party source with a missing or incompatible redistribution license was identified in the publication scope. This is a technical provenance review, not a binding legal opinion, proof of original authorship, patent clearance or guarantee against third-party claims.

## Findings

| Item | Finding / handling |
| --- | --- |
| Native Python integration | Independently written. Runtime imports are Python standard library and HA APIs; no added pip requirements. |
| Card and editor | Original JavaScript/CSS, no copied card library, CDN or bundled frontend dependency. |
| Icon | Original generic SVG amplifier illustration, rendered locally to 256/512px PNG; no manufacturer photograph/logo. SVG source is included. |
| Research controller | Grossman commit bd1daed67c9fdc941742e3ac5ad1060d29b22741 had no explicit redistribution license. None of its source, tests, images or documentation is in the public archives. |
| Other reviewed projects | No RZomerman or gnulabis/devimote source or GPL implementation is incorporated. Consulting protocol facts does not itself relicense an original implementation as GPL; actual code copying would need a separate license analysis. |
| Wire encoder/decoder | Fixed offsets, message identifiers and output bytes are interoperability facts. CRC uses binascii; volume uses IEEE-754 struct packing, rather than the reference's hand-written algorithms. |
| Test data | 210 command-output vectors contain factual wire headers, not source. Six status fixtures have replaced names, labels and unknown identifying header bytes. No diagnostic exports are included. |
| Development tools | probatio and Playwright installed separately for tests. Their packages retain their own licenses; virtual environments and node_modules are not shipped. CI references external actions rather than copying their implementation. |
| Product names | Used to identify compatibility; independent community-project statement present. MIT does not grant trademark rights. |

A line comparison of protocol.py with the pinned controller found no blocks of two or more identical nonblank/non-comment lines. This limited check supplements manual review; it cannot prove absence of protected similarity. The review did not use this metric as a legal conclusion. The original controller file's SHA256 was `bf1622d1d1f7dbd89ac4fb358a306bf9ed410e2b00a7293ddf2ea44d8d21d3fd`.

This was source-informed development, **not clean-room development**. Attribution documents provenance and does not create redistribution permission for the reference. MIT applies to the original code/artwork in this project, not the absent research projects or product brands. If future contributions copy third-party code, recheck permission, attribution and license compatibility before merging.

## Legal sources checked

- MIT license text and notice condition: https://opensource.org/license/mit
- German UrhG §69a(2): underlying ideas/principles, including interface ideas/principles, are distinguished from protected expression: https://www.gesetze-im-internet.de/urhg/__69a.html
- German MarkenG §23: identifying/reference use of marks is subject to its conditions, including honest commercial practices: https://www.gesetze-im-internet.de/markeng/__23.html
- Source repository reviewed: https://github.com/andrewmgrossman/devialet_expert_remote

The scope is German/EU copyright and the identified source licenses; no worldwide legal clearance is claimed. No decompilation exemption or patent license is inferred merely from public availability of the reference. If a rights holder disputes the provenance, review the specific contribution before further distribution.
