# Field notes

[Français](../fr/field-notes.md) · [Back to the home page](../../README.md)

What the sensors do once on the wall, in a real flat: what works, what does not, and the settings that were kept. Measured in December 2026 on three sensors in service: WC, bathroom, hallway entrance.

## In short

- The hallway (LD2450) works well once its zone is drawn.
- The WC and the bathroom (LD2410C) detect their own room well, but **also the room next door** through the partition. This is the main flaw, and no setting really fixes it.

## The next-room problem (LD2410C)

The LD2410C gives a distance, not a position. From the bathroom, someone sitting in the WC is seen between 1.5 and 2.2 m, with an energy of 90 to 100 %: exactly the same slice as the bathtub. The radar cannot tell them apart.

What was tried:

| Attempt | Result |
|---|---|
| Raising the thresholds of that slice | the bathtub is no longer seen either |
| Switching to the 0.2 m resolution | same slice, same problem |
| Shorter range (max gate 2) | the bathtub falls out of range, the light flickers in the shower |

Ideas for later:

- move the sensor onto the shared partition, so that it turns its back to the next room;
- replace the LD2410C with a radar that gives a position (X, Y), which lets you draw a zone.

## Settings kept

**WC (LD2410C).** 0.2 m resolution: 9 gates of 20 cm, 1.8 m range, a good fit for a small room. Thresholds of gates 2 to 8 computed from 8 minutes with the room empty (maximum + 10). Radar timeout 2 s.

**Bathroom (LD2410C).** 0.75 m resolution, max gate 3 (3 m), factory thresholds, radar timeout 2 s. At the factory range (6 m), the radar saw targets 5 m away, through the wall.

**Hallway (LD2450).** Zone 1 in `Detection`, limited to 3.5 m in front of the radar. Without a zone it saw into a bedroom through the open door, and the hallway light came on 6 to 9 times an hour. Presence timeout 2 s.

In all three, the delay is set in the radar and Home Assistant adds none.

## Pitfalls

- **LD2450 zone that does not save.** Set the zone type first, then write the four bounds one at a time, about 3 s apart. Sent all at once, two bounds read back as 0.
- **Settings "Unknown" at boot (LD2410C).** The ESP sometimes asks the radar too early. The ESPHome files read the settings again 15 s after boot.
- **Engineering mode floods the history.** About 18 values a second. Turn it off after calibrating, and exclude the per-gate energies from the Home Assistant recorder.
- **Ghost trace on leaving (LD2410C).** The radar keeps a still target for about 8 s after you leave. An automation that depends on the distance has to wait longer than that before it fires (15 s here).
- **The LD2450 sees someone walk into the WC** for about twenty seconds. Accepted as is.

## Tests

| Test | WC | Bathroom | Hallway |
|---|---|---|---|
| Entering | OK | OK | OK |
| Still | OK (65 s) | OK | not tested |
| Leaving | OK | OK | OK |
| Next room | not tested | **fails** (WC seen through the partition) | fixed by the zone |

Not installed yet: the hallway end and the two bedrooms.
