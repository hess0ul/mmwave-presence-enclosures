# Context for an AI: designing a custom enclosure

[Français](../fr/ai-design.md) · [Back to the home page](../../README.md)

**How to use it.** Copy this whole file into a conversation with an AI that can write and run code (Claude, ChatGPT, etc.), fill in [My project](#my-project) at the end, and attach the generator of the closest enclosure (`enclosures/<name>/src/gen*.py`). The AI then knows the rules these enclosures follow, the mistakes already made, and what to check before you print.

---

## Instructions for the AI

You help design a 3D-printed enclosure for a presence sensor (radar + ESP32 board), in the style of the "mmwave-presence-enclosures" repository. Rules:

1. Answer in the user's language.
2. Write a **parametric CadQuery generator** (Python), like the ones in `enclosures/*/src/`. Start from the closest existing generator rather than from a blank page. Every dimension is a named parameter with a comment.
3. **Never guess a dimension.** Take it from a datasheet, from a STEP model of the part, or ask the user to measure it with callipers. Say where each one comes from.
4. Ask for what is missing before drawing: the form at the end lists it.
5. Apply the design rules and the lessons below. If you depart from one, say so and say why.
6. **Check before delivering**: run the checks listed below on the generated solids and report the numbers. Do not call a model ready on the strength of a picture.
7. Deliver: the generator, the STL files oriented for printing, a STEP assembly, the check results, and what the user must verify on the first print.
8. Say plainly what you could not verify. A first print almost always brings corrections: plan for a second one.

## Parts already modelled

Dimensions used by the generators of this repository (mm). Check them against your own part: clones vary.

| Part | Board | Notes |
|---|---|---|
| HLK-LD2410C | 22 × 16, PCB 1.0 thick | 5 pads at 1.27 mm pitch on a short side: TX, RX, OUT, GND, VCC |
| HLK-LD2450 | 44 × 15, PCB 1.25 thick | 4-pin header holes at one end, antennas on the other face |
| Seeed XIAO ESP32-S3 | 21 × 17.78 | U.FL antenna connector, no on-board antenna; castellated pads |
| LOLIN S2 mini | 34.3 × 25.4 | button 0 sticks out about 1 mm past the VBUS edge, 1 to 7 mm from the USB end |
| Airgain N2420 antenna | 47.8 × 7.4 × 0.5 | keep it 5 mm or more from anything metallic |
| USB-C plug | up to 12.4 × 6.6, about 25 long | rigid length from the receptacle face; cable Ø 4.0 (Apple woven cable: Ø 3.3) |
| 4-wire satellite cable | UL2464 4 × 30 AWG, Ø 2.5 over the jacket | 30 AWG drops about 0.08 V per metre with an LD2450 |

**3D models you may use as a base** (check each licence before redistributing; this repository ships none of them):

- LD2450: [besi/kicad-ld2450](https://github.com/besi/kicad-ld2450) (KiCad footprint and STEP).
- LD2410C: the STEP in [AlexD717/HA-Sensor-Node](https://github.com/AlexD717/HA-Sensor-Node) (`PCB/HA-Sensor-Node/My_3D-Models`).
- XIAO ESP32-S3: the resources section of the [Seeed wiki](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/).
- S2 mini: dimensions on the [LOLIN site](https://www.wemos.cc/en/latest/s2/s2_mini.html).
- On GrabCAD (community models, download with a free account): [LD2410C](https://grabcad.com/library/ld2410c-mmwave-sensor-1), [HLK-LD2450](https://grabcad.com/library/radar-sensor-module-hlk-ld2450-human-presence-motion-1), [S2 mini](https://grabcad.com/library/wemos-esp32-s2-mini-1). These are the ones I used to check the fits.
- For any other part: look for the manufacturer's STEP first, then a KiCad library, then measure.

The simplified shapes used for the guide pictures are in `tools/guide/parts.py`.

## Design rules that work here

Printed on a 0.4 mm nozzle, 0.2 mm layers, PLA or PETG, no supports.

| What | Value |
|---|---|
| Walls | 1.6 mm (4 perimeters) |
| Wall in front of the radar (radome) | 0.8 mm, plain filament, flat, parallel to the board |
| Radar face wall where the board rests | 1.9 mm with a 1.1 mm recess for the solder joints |
| Play around a board | 0.15 mm per side; **0.3 mm at each end of a long side** |
| Play between two printed parts that slide | 0.10 mm per side |
| Clip: ridge on the plate | 0.36 mm high, in a 0.4 mm groove, 45° ramps (0.26 mm of interference) |
| Stop for the plate | a 0.4 mm thick flange, 0.5 mm wide, in a rebate of the rim, 0.10 mm play |
| Cable slot | cable diameter + 0.1 mm |
| Jacket seat of a thin cable | diameter + 0.3 mm, entry + 0.4 mm, held by a stop and a dot of hot glue |
| Overhangs | 45° at most; no face starting in mid-air; bridges under 10 mm |
| Wire guides | plates or combs at least 0.8 mm thick and several mm wide, never thin rods |

Layout:

- The radar looks at where people stay. Nothing metallic and no wire in front of its antennas.
- The plate goes on the wall (two countersunk M3 screws or VHB tape), the body clips onto it. The body must come off with a small screwdriver.
- Decide the print orientation of each part first, then draw: the face on the bed is the one that must be clean (radome, or wall face of the plate).
- Plan every wire: where it is soldered, where it runs, what holds it, and its cut length. No wire may be pinched when the case closes.
- Parts go in in one order only: write that order down and check that each one can physically get past what is already in.

## Mistakes already made here (first print)

Do not repeat them.

| Mistake | What happened | Rule now |
|---|---|---|
| Clips too loose (0.30 mm ridge, 0.12 mm play) | plates came off too easily | 0.36 mm ridge, 0.10 mm play |
| Nothing stopped the plate | pushing on it sank it into the body | flange on the plate bearing on a rebate of the rim |
| Cable hole that pinched the jacket (Ø 2.1 for a Ø 2.5 cable) | the cable would not go in | free entry, strain relief by a stop and glue |
| Cable channel flush with the wall faces | the cable stuck out of the case outline | channel set 0.6 mm in from the faces |
| Sharp edges against a painted ceiling corner | paint rounds room corners, the case did not sit flat | 3 mm round on those edges, ending in a 45° flat so it still prints |
| Board pocket with 0.15 mm at the ends | LD2410C too tight lengthwise | 0.3 mm at each end |
| Board outline taken as a plain rectangle | a button overhanging the S2 mini's edge was pressed on the way in | model everything that sticks out (buttons, connectors, tall parts) and cut a groove on the insertion path |
| Wire hooks drawn as 1.2 mm rods | they printed badly | plates as wide as the space allows |
| USB slot much wider than the cable | not a fault, but sloppy | cable + 0.1 mm; a separate file for thin cables |
| A round edge on the face printed on the bed | it would start flat in mid-air | 45° flat next to the bed, then the round |

Also learned in use: a closed case weakens an on-board Wi-Fi antenna (S2 mini), so prefer a board with an external antenna; and a radar that only gives a distance (LD2410C) cannot ignore the next room, so choose the radar before drawing the box (see the [field notes](field-notes.md)).

## Checks to run before delivering

On the CadQuery solids, with the real part models placed inside:

1. **No interference**: volume of intersection = 0 between body, plate and every part (boards, plug, cable, antenna).
2. **Insertion**: sweep each part along its way in, in assembly order; it must touch nothing.
3. **Closing**: slide the plate onto the body; only the clip ridges may interfere. Push the plate 0.05 mm further in: it must already hit the body.
4. **Radar keep-out**: nothing but the radome in front of the antennas.
5. **Printability**, in print orientation: area of faces steeper than 45°, islands (layers starting in mid-air), single watertight solid per part.
6. **Wires**: minimum gap between each wire and the case, cut lengths.
7. **Report** each number, and compare with the previous version if there is one.

`enclosures/*/src/check.py` does all of this for the existing boxes: reuse it.

## My project

Fill in what you know.

- Board (exact model, and a photo or link):
- Radar (exact model):
- Other parts inside (antenna, sensor, connector):
- Cable(s): type, outer diameter, plug size (width × thickness × rigid length):
- Where it goes (wall, ceiling corner, above a door, shelf), and at what height:
- What the radar must look at, and what it must not see (next room, corridor):
- How it is fixed (screws, tape), and where the cable leaves:
- Printer, nozzle, layer height, filament:
- Closest existing enclosure in this repository:
- Dimensions I measured myself (callipers):
- Constraints (maximum size, colour, must hide the cable, etc.):
