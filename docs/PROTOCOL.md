# Protocol facts and implementation provenance

## Observed device profile

Six user-labelled, newly received status frames from an Expert 440 Pro Dual with Core Infinity confirmed power at byte 562 bit 7, input at byte 563 bits 2–7, and volume `byte[565] / 2 - 97.5` dB. The initial diagnostic point was excluded because its state was already set before capture. The user subsequently confirmed correct feedback and control. No universal source numbering is claimed.

`Da` frames are 598 bytes long. Thirty 17-byte source records begin at offset 52, with observed ASCII type codes 0/1/3/4. The implemented profile requires the observed state structure and zero padding, valid text and an active current slot. It is explicitly opt-in and reports `integrity=structure_only`. An application CRC for this format has not been identified. No general statement that all Da firmware lacks a CRC is made.

Public fixtures retain state/source structure but replace the device name, all source labels, and the unknown header metadata at bytes 2–18. They contain no original MAC address or raw diagnostic export. Six expected state transitions remain.

## Original protocol research reference

Andrew Grossman's project, commit `bd1daed67c9fdc941742e3ac5ad1060d29b22741`, was reviewed for protocol behavior:
https://github.com/andrewmgrossman/devialet_expert_remote/tree/bd1daed67c9fdc941742e3ac5ad1060d29b22741

No reference source or documentation file is redistributed. The source-informed independent implementation differs in architecture, validation, asynchronous transport, CRC library use and numeric encoding. See LICENSE_REVIEW.md; this is not described as clean-room work.

| Wire fact | Implementation |
| --- | --- |
| Status transport | IPv4 UDP 45454, exact configured sender, 598-byte length |
| Documented reference status | Dr header; CCITT-FALSE over bytes 0–595; big-endian CRC at 596–597; 15 source records |
| Power / input / mute / volume | byte 562 bit 7 / byte 563 bits 2–7 / byte 563 bit 1 / byte 565 divided by 2 minus 97.5 |
| Command transport | UDP 45455; 142 bytes; Dr header; four repetitions, advancing 8-bit sequence at byte 3 and half-sequence at byte 5 |
| Command checksum | CCITT-FALSE over bytes 0–11, big-endian at bytes 12–13, using binascii.crc_hqx |
| Volume command | first two bytes of big-endian IEEE-754 float32, constrained to half-dB steps |
| Source command | 15 supported command slots, including the observed non-linear byte mapping |

The original comparison covered all 193 half-dB values from -96 to 0, 15 source slots and both power states: 210 cases, four command datagrams per case. Tests now use the resulting fixed wire vectors; the foreign controller is not a test dependency. These vectors express protocol outputs, not copies of source code.

Startup is passive. Commands are explicitly enabled, serialized and confirmed against a newer valid status generation; a matching observation is not a causal acknowledgement if another controller changes the device concurrently. Stale data is unknown, not standby. Status socket loss triggers rebinding; unload closes sockets and timers.
