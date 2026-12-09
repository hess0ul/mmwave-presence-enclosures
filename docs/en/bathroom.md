# Bathroom box (S2 mini or XIAO ESP32-S3 + HLK-LD2410C)

[Français](../fr/bathroom.md) · [Back to the home page](../../README.md)

One box for the radar, the ESP and the USB-C plug, which stays inside: only the cable comes out. It goes flat on a wall about 1 m from the floor, the radar looking straight into the room. Keep it out of the splash zone: the box is not waterproof.

## At a glance

| Level | Build time | Indicative budget | Skills |
|---|---|---|---|
| A: intermediate · B: advanced | ~1 h 30 (A) to 2 h (B), printing aside | A: 7 to 9 € · B: 17 to 20 €, plus a USB-C cable and a 5 V charger | remove a header, solder four wires between two boards; B: clip a U.FL antenna |

Never soldered? [Getting started](basics.md) · Printing: [printing guide](printing.md) · Flashing and calibrating: [firmware and calibration](esphome.md)

## Pick your version now

Same radar, same idea, two ESP boards. Choose before printing: the case, some parts and half of the steps differ.

| A · LOLIN S2 mini | B · XIAO ESP32-S3 + external antenna |
|---|---|
| <img src="../img/bathroom/s2_installed.png" width="360"> | <img src="../img/bathroom/xiao_installed.png" width="360"> |
| flat bar, 64.5 × 29.1 mm, 12.1 mm off the wall | small tower, 27.8 × 56.6 mm, 14.5 mm off the wall |
| antenna on the board: the simplest and cheapest | Airgain N2420 antenna in the case: better Wi-Fi through walls |
| the cable leaves one end: turn the box to send it left, right, up or down | the cable leaves the top |
| `stl/s2/` · [`esphome/bathroom-s2.yaml`](../../esphome/bathroom-s2.yaml) | `stl/xiao/` · [`esphome/bathroom-xiao.yaml`](../../esphome/bathroom-xiao.yaml) |

Each version below is a complete guide, from the parts list to the wall: go to yours and follow it to the end.

- [A · S2 mini](#a--s2-mini)
- [B · XIAO ESP32-S3](#b--xiao-esp32-s3)
- [Changing the model](#changing-the-model) (both)

## The order, and why

Everything is soldered on the bench first: nothing can be soldered once it is in the case. From then on the parts stay connected. They go in one by one, in the only order that works:

1. the radar (its frame is in front of the ESP);
2. in B, the antenna;
3. the ESP with its plug.

Each picture shows the assembly as it is at that step.

---

## A · S2 mini

1. [Parts and tools](#a1-parts-and-tools)
2. [Print](#a2-print)
3. [Prepare the LD2410C](#a3-prepare-the-ld2410c)
4. [Cut the wires](#a4-cut-the-wires)
5. [Solder the wires on the radar](#a5-solder-the-wires-on-the-radar)
6. [Solder on the ESP](#a6-solder-on-the-esp)
7. [Flash and test on the bench](#a7-flash-and-test-on-the-bench)
8. [Radar into its frame](#a8-radar-into-its-frame)
9. [ESP and plug into the body](#a9-esp-and-plug-into-the-body)
10. [Close and fix to the wall](#a10-close-and-fix-to-the-wall)
11. [ESPHome](#a11-esphome)
12. [Taking it apart](#a12-taking-it-apart)

### A1. Parts and tools

<img src="../img/bathroom/s2_parts.png" width="760" alt="Body, wall plate, LD2410C, S2 mini, USB-C cable, four wires">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body + wall plate | `stl/s2/` |
| 1 | LOLIN (WEMOS) S2 mini | ESP32-S2, 34.3 × 25.4 mm, USB-C |
| 1 | HLK-LD2410C | |
| 1 | USB-C cable, **straight** plug | rigid part ≤ 25 mm from the connector face, ≤ 12.4 × 6.6 mm, cable Ø 4.0 mm |
| ~6 cm | UL2464 4 × 30 AWG cable | its four cores make the radar wires |
| | VHB double-sided tape, or 2 countersunk M3 screws and plugs | wall fixing |

Tools: soldering iron with a fine tip, solder, desoldering wick, flush cutters, stripper that goes down to 30 AWG, knife, ruler, tweezers, multimeter, small flat screwdriver; drill (screws).

Measure your USB-C plug before printing: only the rigid part counts. A longer plug makes the case longer, see [Changing the model](#changing-the-model).

Colours: red VCC / 5V, black GND, yellow TX, white RX.

### A2. Print

- **Body**: already oriented, radome flat on the bed: it makes the first, smooth layers. No supports.
- **Wall plate**: wall face on the bed.
- PETG in a bathroom (damp, warm); PLA only well away from the shower. No silk, metallic or carbon-filled filament.
- 0.2 mm layers, 3 perimeters. The 0.8 mm radome must come out solid.

<img src="../img/bathroom/s2_print.png" width="760" alt="Body radome down, plate wall face down">

### A3. Prepare the LD2410C

Remove the 5-pin header and clear the holes.

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Header lifted off the board">

<img src="../img/common/ld2410c_pads.png" width="760" alt="Back of the LD2410C: TX, RX, OUT, GND, VCC">

Back of the board up, pad row toward you: **TX** (square pad), **RX**, **OUT**, **GND**, **VCC**. OUT stays unused: ESPHome reads everything over TX / RX.

### A4. Cut the wires

Four cores taken from the UL2464 cable (slit the jacket, pull the cores out).

<img src="../img/bathroom/s2_wires.png" width="760" alt="Four wires of 50 to 52 mm, 2.5 mm bare at both ends">

| Wire | Length | Bare ends |
|---|---|---|
| red VCC | 52 mm | 2.5 mm at both ends |
| black GND | 52 mm | 2.5 mm at both ends |
| white RX | 50 mm | 2.5 mm at both ends |
| yellow TX | 51 mm | 2.5 mm at both ends |

<details>
<summary><b>Why these lengths</b></summary>

The length is the routed path between the two pads (39 to 41 mm, measured in the model), plus 6 mm of slack (enough to solder on the bench and fold the S2 into the box), plus the bare ends.

</details>

### A5. Solder the wires on the radar

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Wire through the hole from the back, soldered on the antenna side">

1. Pass each wire through its hole from the back (components side): yellow in TX, white in RX, black in GND, red in VCC. OUT stays empty.
2. Solder on the antenna side.
3. Cut flush: no more than 1 mm may stick out.

<details>
<summary><b>Why cut flush</b></summary>

The radome has a 1.1 mm recess there.

</details>

### A6. Solder on the ESP

<img src="../img/bathroom/s2_pins.png" width="760" alt="S2 mini bare side up: pins 18, 16, GND, VBUS at the USB end of the outer row">

The last four pins of an outer row, at the USB end: **18, 16, GND, VBUS**.

| LD2410C | S2 mini |
|---|---|
| TX | 18 (GPIO18, ESP RX) |
| RX | 16 (GPIO16, ESP TX) |
| GND | GND |
| VCC | VBUS (5 V from the USB) |

<img src="../img/common/s2mini_hole.png" width="760" alt="Section through the VBUS pin: radar wire in from the bare side, soldered on the component side">

Each wire goes **in from the bare side** and is soldered on the component side. Keep the joints small.

1. Lay the S2 bare side up.
2. Stand the radar on its long edge about 2 cm from the pin row, back toward the S2, pad row on top.
3. Push the four wires through: each one arches over into its hole.
4. Hold the board on its edge and solder them underneath.
5. Cut flush on that side.

<img src="../img/bathroom/s2_soldered.png" width="760" alt="Radar standing beside the S2, four wires arching into pins 18, 16, GND, VBUS">

<details>
<summary><b>Why these pins and this side</b></summary>

The four pins come in the same order as TX, RX, GND, VCC on the radar, so no wire crosses another, on the bench or in the box.

In the box the bare side of the S2 faces the room (and the radar wires), the component side faces the wall. The joints stay small because the board sits 3.6 mm from the wall plate.

</details>

Multimeter: no short between 5V and GND, each wire end to end.

### A7. Flash and test on the bench

1. Put the S2 in download mode for this first flash: plug it into USB, hold the **0** button, press **RST**, release 0.
2. Flash [esphome/bathroom-s2.yaml](../../esphome/bathroom-s2.yaml). The first flash goes over USB, later ones over Wi-Fi.
3. Move: the radar must report a presence. A silent radar almost always means TX and RX are swapped.
4. Unplug the USB cable: it goes back in at step A9.

### A8. Radar into its frame

Pictures from behind, through the open back: **left and right are swapped** compared with the front view.

<img src="../img/bathroom/s2_insert_ld.png" width="760" alt="Radar going into its frame, S2 hanging out of the open back on its wires">

1. Let the S2 hang just out of the open back on its wires.
2. Offer the radar to its frame from inside: antennas against the radome, pad row along the long wall of the box, wires leaving toward the S2 end.
3. Slide the cable-end edge under the two lips.
4. Press the other end in: the ribs hold it.

### A9. ESP and plug into the body

1. Plug the USB-C cable into the S2.
2. Fold the S2 into the open back, component side toward you, bare side toward the radar.
3. Put the cable into the slot of the end wall (the slot is open toward the wall).

<img src="../img/bathroom/s2_insert_s2.png" width="760" alt="S2 and plug going into the open back">

A **comb** printed in the box guides the wires, one slot per wire. You don't push them in one by one: as the S2 goes down, each wire rising straight from its hole slides into its slot. If one misses, lift the board, set that wire straight above its hole again and push again.

<details>
<summary><b>How the board and wires settle in</b></summary>

The S2 fills the width of the box: the walls hold it in place, three posts from the front stop it. Button 0, at the USB end on the VBUS edge, sticks out past the board: it slides down a groove in that wall, so it is not pressed on the way in.

The four wires leave the radar along the long wall, turn, and rise across the bare face of the S2 to their pins. The comb, from the front wall, keeps them apart and in line with their holes. Each slot is open toward the board, with a chamfered mouth.

</details>

<img src="../img/bathroom/s2_comb.png" width="760" alt="Close-up through the front: the four wires in the slots of the comb, below pins VBUS, GND, 16, 18">

<img src="../img/bathroom/s2_routed.png" width="760" alt="Everything in place, case see-through, seen from the room">

Nothing sits over the S2's antenna (the end away from the USB): no wire, no screw, no plug.

### A10. Close and fix to the wall

Two ways, with the same parts.

**With VHB tape** (no drilling):

1. Press the wall plate on until it clicks (ribs on both long sides).
2. Stick the tape on the wall face of the plate, clear of the screw holes.
3. Clean the wall with isopropyl alcohol.
4. Press for 30 s.

<details>
<summary><b>What the plate does</b></summary>

Its tongue closes the cable slot and pinches the cable. Two fingers of the plate hold the antenna end of the S2.

</details>

<img src="../img/bathroom/s2_close.png" width="760" alt="Wall plate going onto the open back">

<img src="../img/bathroom/s2_tape.png" width="760" alt="VHB tape on the wall face of the closed box">

**With screws**: first the plate alone, then the body with everything inside.

<img src="../img/bathroom/s2_screws.png" width="760" alt="Wall plate screwed to the wall">

1. Hold the plate against the wall with the cable end where you want the cable to leave.
2. Mark the two holes (16 mm apart, on the centre line), drill, plug.
3. Screw with countersunk M3 screws, heads flush.
4. Hold the S2 against its posts, offer the body to the plate and push until it clicks.

<img src="../img/bathroom/s2_closing.png" width="760" alt="Body pushed onto the screwed plate">

### A11. ESPHome

Ready-to-flash file, first flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md). To get help from an AI: [ai-setup.md](ai-setup.md).

Full example: [esphome/bathroom-s2.yaml](../../esphome/bathroom-s2.yaml).

<details>
<summary><b>What the example sets</b></summary>

- `board: lolin_s2_mini`, UART on GPIO18 (RX) / GPIO16 (TX).
- 256000 baud, the LD2410C default.

</details>

Calibrate the LD2410C gates with the room empty, then turn its Bluetooth off. A fan in the radar's field can read as movement: lower the sensitivity of its gate rather than moving the box.

### A12. Taking it apart

Find the slot in the rim of the wall side, between the body and the plate (on a long side, at the antenna end of the S2). Push a small flat screwdriver into it and lever the body off.

---

## B · XIAO ESP32-S3

1. [Parts and tools](#b1-parts-and-tools)
2. [Print](#b2-print)
3. [Prepare the LD2410C](#b3-prepare-the-ld2410c)
4. [Cut the wires](#b4-cut-the-wires)
5. [Solder the wires on the radar](#b5-solder-the-wires-on-the-radar)
6. [Solder on the ESP](#b6-solder-on-the-esp)
7. [Clip the antenna](#b7-clip-the-antenna)
8. [Flash and test on the bench](#b8-flash-and-test-on-the-bench)
9. [Radar into its frame](#b9-radar-into-its-frame)
10. [Antenna into its pocket](#b10-antenna-into-its-pocket)
11. [ESP and plug into the body](#b11-esp-and-plug-into-the-body)
12. [Close and fix to the wall](#b12-close-and-fix-to-the-wall)
13. [ESPHome](#b13-esphome)
14. [Taking it apart](#b14-taking-it-apart)

### B1. Parts and tools

<img src="../img/bathroom/xiao_parts.png" width="760" alt="Body, wall plate, LD2410C, XIAO, N2420, USB-C cable, four wires">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body + wall plate | `stl/xiao/` |
| 1 | Seeed XIAO ESP32-S3 | the plain one, not the Sense |
| 1 | HLK-LD2410C | |
| 1 | Airgain N2420 antenna, U.FL | on its 1.6 mm foam tape |
| 1 | USB-C cable, **straight** plug | rigid part ≤ 25 mm from the connector face, ≤ 12.4 × 6.6 mm, cable Ø 4.0 mm |
| ~4 cm | UL2464 4 × 30 AWG cable | its four cores make the radar wires |
| | VHB double-sided tape, or 2 countersunk M3 screws and plugs | wall fixing |

Tools: soldering iron with a fine tip, solder, desoldering wick, flush cutters, stripper that goes down to 30 AWG, knife, ruler, tweezers, multimeter, small flat screwdriver; drill (screws).

Measure your USB-C plug before printing: only the rigid part counts. Up to about 27.7 mm fits as is, see [Changing the model](#changing-the-model).

Colours: red VCC / 5V, black GND, yellow TX, white RX.

### B2. Print

- **Body**: already oriented, radome flat on the bed: it makes the first, smooth layers. No supports.
- **Wall plate**: wall face on the bed.
- PETG in a bathroom (damp, warm); PLA only well away from the shower. No silk, metallic or carbon-filled filament.
- 0.2 mm layers, 3 perimeters. The 0.8 mm radome and the 1.0 mm skin in front of the antenna must come out solid.

<img src="../img/bathroom/xiao_print.png" width="760" alt="Body radome down, plate wall face down">

### B3. Prepare the LD2410C

Remove the 5-pin header and clear the holes.

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Header lifted off the board">

<img src="../img/common/ld2410c_pads.png" width="760" alt="Back of the LD2410C: TX, RX, OUT, GND, VCC">

Back of the board up, pad row toward you: **TX** (square pad), **RX**, **OUT**, **GND**, **VCC**. OUT stays unused: ESPHome reads everything over TX / RX.

### B4. Cut the wires

Four cores taken from the UL2464 cable (slit the jacket, pull the cores out).

<img src="../img/bathroom/xiao_wires.png" width="760" alt="Four wires of 20 to 31 mm, 2.5 mm bare at one end, 2 mm at the other">

| Wire | Length | Radar end | XIAO end |
|---|---|---|---|
| red VCC | 31 mm | 2.5 mm bare | 2 mm bare |
| black GND | 26 mm | 2.5 mm bare | 2 mm bare |
| yellow TX | 24 mm | 2.5 mm bare | 2 mm bare |
| white RX | 20 mm | 2.5 mm bare | 2 mm bare |

<details>
<summary><b>Why these lengths</b></summary>

The length is the routed path between the two pads (10 to 21 mm, measured in the model), plus 6 mm of slack (enough to solder on the bench and swing the XIAO aside while the radar goes in), plus the bare ends.

</details>

### B5. Solder the wires on the radar

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Wire through the hole from the back, soldered on the antenna side">

1. Pass each wire through its hole from the back (components side): yellow in TX, white in RX, black in GND, red in VCC. OUT stays empty.
2. Solder on the antenna side.
3. Cut flush: no more than 1 mm may stick out.

<details>
<summary><b>Why cut flush</b></summary>

The radome has a 1.1 mm recess there.

</details>

### B6. Solder on the ESP

Each pin of the XIAO has two places to solder: a round hole, 1.27 mm in from the edge, and a half-hole cut in the edge itself. The radar wires go **in the round holes** of the right column (USB up).

<img src="../img/common/xiao_hole.png" width="760" alt="Section through the 5V pin: radar wire in the round hole from the component side, soldered on top, cut flush underneath">

| LD2410C | XIAO |
|---|---|
| VCC | 5V |
| GND | GND |
| TX | D9 (GPIO8) |
| RX | D10 (GPIO9) |

1. Stand the radar on its long edge beside the XIAO, about 6 mm away, back toward it and pad row on top.
2. Push each wire into its round hole from the component side (the side with the shield can). Each wire arches over, none crosses another.
3. Solder on that side.
4. Cut flush underneath.

<img src="../img/bathroom/xiao_soldered.png" width="760" alt="Radar standing beside the XIAO, four wires arching into 5V, GND, D10, D9">

<details>
<summary><b>Why solder may come through</b></summary>

The wall plate has a 0.8 mm recess behind this column, so the solder that comes through never lifts the board.

</details>

Multimeter: no short between 5V and GND, each wire end to end.

### B7. Clip the antenna

Do this before anything goes into the case: once the XIAO is in, its U.FL is out of reach.

1. Leave the antenna on its liner (red) for now.
2. Press the plug of the N2420 coax straight down onto the U.FL (bottom left of the XIAO, seen from the front) until it clicks. The connector is fragile.

<img src="../img/bathroom/xiao_ufl.png" width="760" alt="Antenna clipped to the XIAO">

### B8. Flash and test on the bench

1. Plug the XIAO into USB.
2. Flash [esphome/bathroom-xiao.yaml](../../esphome/bathroom-xiao.yaml). The first flash goes over USB, later ones over Wi-Fi.
3. Move: the radar must report a presence. A silent radar almost always means TX and RX are swapped.
4. Unplug the USB cable: it goes back in at step B11.

### B9. Radar into its frame

Pictures from behind, through the open back: **left and right are swapped** compared with the front view.

<img src="../img/bathroom/xiao_insert_ld.png" width="760" alt="Radar going into its frame, XIAO swung out of the open back, antenna hanging">

1. Swing the XIAO out of the open back like a door, hinged on its pin column. The short wires stay put and the frame stays in view.
2. Offer the radar to its frame from inside: antennas against the radome, pad column against the side wall, away from the antenna pocket.
3. Slide the bottom edge under the two lips.
4. Press the top in: the ribs hold it.

### B10. Antenna into its pocket

The XIAO stays swung out.

1. Peel the liner off the antenna.
2. Stick it at the bottom of the pocket in the far end wall, adhesive against the plastic, coax at the **top**.

It sits at the front of that wall on purpose: keep it in the pocket, more than 5 mm from the boards.

<img src="../img/bathroom/xiao_antenna.png" width="760" alt="Antenna going into its pocket in the end wall">

### B11. ESP and plug into the body

1. Plug the USB-C cable into the XIAO.
2. Swing the board back in through the open back: flat, component side toward the radar, pin column against the side wall.
3. Put the cable into the slot of the top wall (the slot is open toward the wall).
4. Lay the extra coax in a loose loop: up from the antenna, under the top wall in front of the USB cable, down in front of the plug to the U.FL. Bend radius 5 mm or more; never wrap it around the antenna.

<img src="../img/bathroom/xiao_insert_xiao.png" width="760" alt="XIAO and plug going in against the posts">

<img src="../img/bathroom/xiao_routed.png" width="760" alt="Everything in place, case see-through, seen from the room">

<details>
<summary><b>How the board and wires settle in</b></summary>

Four posts from the front land on the edges of the XIAO, on pins that carry no wire.

The radar wires pass in the gap between the back of the radar and the XIAO, beside its shield can. The radar's pad column and the XIAO's pin column run in opposite orders, so the wires cross there, each in its own lane.

</details>

### B12. Close and fix to the wall

Two ways, with the same parts.

**With VHB tape** (no drilling):

1. Press the wall plate on until it clicks (ribs on both long sides).
2. Stick the tape on the wall face of the plate, clear of the screw holes.
3. Clean the wall with isopropyl alcohol.
4. Press for 30 s.

<details>
<summary><b>What the plate does</b></summary>

Its tongue closes the cable slot and pinches the cable. The XIAO rests on the two tabs of the plate, its antenna-side edge against the rib.

</details>

<img src="../img/bathroom/xiao_close.png" width="760" alt="Wall plate going onto the open back">

<img src="../img/bathroom/xiao_tape.png" width="760" alt="VHB tape on the wall face of the closed box">

**With screws**: first the plate alone, then the body with everything inside.

<img src="../img/bathroom/xiao_screws.png" width="760" alt="Wall plate screwed to the wall">

1. Hold the plate against the wall.
2. Mark the two holes (34.3 mm apart vertically, one above the other), drill, plug.
3. Screw with countersunk M3 screws, heads flush.
4. Hold the XIAO against the posts, offer the body to the plate and push until it clicks. The board settles on the tabs of the plate.

<img src="../img/bathroom/xiao_closing.png" width="760" alt="Body pushed onto the screwed plate">

### B13. ESPHome

Ready-to-flash file, first flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md). To get help from an AI: [ai-setup.md](ai-setup.md).

Full example: [esphome/bathroom-xiao.yaml](../../esphome/bathroom-xiao.yaml).

<details>
<summary><b>What the example sets</b></summary>

- `board: seeed_xiao_esp32s3`, UART on GPIO8 (D9, RX) / GPIO9 (D10, TX).
- 256000 baud, the LD2410C default.

</details>

Calibrate the LD2410C gates with the room empty, then turn its Bluetooth off. A fan in the radar's field can read as movement: lower the sensitivity of its gate rather than moving the box.

### B14. Taking it apart

Find the slot in the rim of the wall side, between the body and the plate (at the bottom, antenna side). Push a small flat screwdriver into it and lever the body off.

---

## Changing the model

Sources in [`enclosures/bathroom/src`](../../enclosures/bathroom/src) (CadQuery 2.x), parameters at the top of `gen_s2.py` (A) and `gen_xiao.py` (B):

<details>
<summary><b>The parameters</b></summary>

| Parameter | Default | Role |
|---|---|---|
| `plug_l` | 25.0 | rigid length of the USB-C plug (A: the case grows with it; B: up to ~27.7 without enlarging the case) |
| `plug_w` / `plug_t` | 12.4 / 6.6 | width and thickness of the plug |
| `usb_cable_d` | 4.0 | USB cable diameter |
| `open_window` | False | radar bare instead of behind the 0.8 mm radome |
| `guides` | True | A: comb for the four radar wires (False: none) |
| `comb_slot` / `comb_gap` | 1.0 / 0.45 | A: comb slot width, gap between the comb and the S2 |
| `wire_y` | 0.85 | A: height of the wires above the S2's bare face |
| `screw_dx` | (13.0, 29.0) | A: screws on the plate, from the antenna end of the S2 |
| `pad_relief` | 0.8 | B: plate recess behind the XIAO pin column |
| `keepout` | 5.0 | B: antenna to XIAO distance (Airgain minimum) |
| `snap_gap` / `snap_h` | 0.10 / 0.36 | plate edge to the walls, height of its ridges in the 0.4 mm grooves of the walls |
| `rim_t` / `rim_w` / `rim_gap` | 0.4 / 0.5 / 0.10 | flange of the plate: thickness, overlap on the rim of the body, play in its rebate (the plate cannot be pushed in) |
| `btn_groove` / `btn_x` / `btn_depth` | True / (-7.8, 0.2) / 1.0 | A: groove in the VBUS-side long wall for button 0, which sticks out past the board: on/off, extent from the USB end of the board, depth |

</details>

<details>
<summary><b>Commands and checks run</b></summary>

```
python export.py <out dir>                                 # STL (2 versions) + STEP
python check.py <HLK-LD2410C.step> <scratch dir>           # fit checks (radar 3D model not included)
python ../../../tools/guide/build_bathroom.py <scene dir>  # guide scenes + wire lengths (wires.json)
```

Checks run on both versions, with the radome and with the open window, the radar modelled without its header:

- no interference between body, plate, radar, ESP, plug and cable;
- the plate's flange bears on the rim of the body (pushed 0.05 mm further in, it already touches it), and pulled off, only its ridges rub (0.26 mm of interference with the walls);
- the plate tongue pinches the cable;
- the ESP, its plug and cable come out through the open back;
- meshes closed, one part each;
- no overhang steeper than 45° except bridges of 1 mm or less (snap grooves, radar lips, and in B the roof of the antenna pocket), and nothing that starts in mid-air in print;
- every picture is checked: no object drawn inside another.

Version A:

- radar 0.8 mm from the plug;
- nothing metal near the S2 antenna (radar 29.2 mm, plug 21.1 mm, wires 16.2 mm, screws 4.7 mm);
- the four wires 1.9 mm apart, 0.18 mm of play each side in the comb;
- the comb 0.45 mm from the S2, 2.2 mm from the plug, 5.8 mm from the radar and 15.0 mm from the S2 antenna;
- the S2, plug, wires and the button that sticks out past the board go in past the comb and the walls without touching them (button groove 1.0 mm deep, 0.6 mm of wall left behind it);
- the comb adds no overhang and nothing that starts in mid-air.

Version B:

- XIAO 3.9 mm from the radar;
- antenna 5.05 mm from the XIAO (Airgain minimum 5 mm), 6.4 mm from the radar, 7.7 mm from the plug, 19 mm from the radar wires;
- the plate rib stops the XIAO toward the antenna.

</details>
