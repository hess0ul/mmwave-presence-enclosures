# WC box (XIAO ESP32-S3 + HLK-LD2410C + Airgain N2420)

[Français](../fr/wc.md) · [Back to the home page](../../README.md)

One box for everything: the radar, the ESP, its external Wi-Fi antenna and the USB-C plug, which stays inside. It goes on the WC side wall next to the door frame, about 1 m from the floor.

<img src="../img/wc/installed_plain.png" width="760" alt="WC box on the wall">

| Along the wall | Height | Off the wall |
|---|---|---|
| 37.1 mm | 56.6 mm | 18.2 mm |

<details>
<summary><b>Why this shape</b></summary>

Seen from above it is a trapezoid. A 45° facet carries the radar and looks toward the toilet (about 25° off the radar axis). The open door stays out of the ±60° cone.

</details>

## At a glance

| Level | Build time | Indicative budget | Skills |
|---|---|---|---|
| advanced | ~2 h (A) to 2 h 30 (B), printing aside | 17 to 20 €, plus a USB-C cable and a 5 V charger | remove a header, solder on two boards (the XIAO's round holes), clip a U.FL antenna; B: feed and glue the satellite cable |

Never soldered? [Getting started](basics.md) · Printing: [printing guide](printing.md) · Flashing and calibrating: [firmware and calibration](esphome.md)

## Pick your version now

**Add-on: hallway satellite.** The XIAO can also read an HLK-LD2450 in the hallway ([hallway satellite](hallway-satellite.md), 4-core cable). Nothing sticks out of the box.

<details>
<summary><b>What this version adds to the box</b></summary>

The XIAO has UARTs to spare. This version adds a cable gland inside the top corner, door side: a hole in the flat top, then a short bore under the top wall that ends on a stop. The cable slides in from outside down to the stop, which only lets the cores through.

</details>

| A · WC only | B · with the hallway satellite |
|---|---|
| <img src="../img/wc/installed_plain.png" width="360"> | <img src="../img/wc/installed_satellite.png" width="360"> |
| `stl/radar-right/` | `stl/radar-right_satellite/` |

Each version is a complete guide, from the parts list to the wall. Go to yours and follow it to the end.

- [A · WC only](#a--wc-only)
- [B · with the hallway satellite](#b--with-the-hallway-satellite)
- [Changing the model](#changing-the-model) (both)

**Side.** The box exists in one hand only: radar on the right, seen from the front (toilet on the right of the box).

## The order, and why

1. Solder everything on the bench. Nothing can be soldered once it is in the case.
2. Then put the parts in one by one. They stay connected, so only one order works: the radar (its frame is behind the XIAO), the antenna, then the XIAO with its plug.

Each picture shows the assembly as it is at that step.

---

## A · WC only

1. [Parts and tools](#a1-parts-and-tools)
2. [Print](#a2-print)
3. [Prepare the LD2410C](#a3-prepare-the-ld2410c)
4. [Cut the wires](#a4-cut-the-wires)
5. [Solder the wires on the radar](#a5-solder-the-wires-on-the-radar)
6. [Solder on the XIAO](#a6-solder-on-the-xiao)
7. [Clip the antenna](#a7-clip-the-antenna)
8. [Flash and test on the bench](#a8-flash-and-test-on-the-bench)
9. [Radar into its frame](#a9-radar-into-its-frame)
10. [Antenna into its pocket](#a10-antenna-into-its-pocket)
11. [XIAO and plug into the body](#a11-xiao-and-plug-into-the-body)
12. [Close and fix to the wall](#a12-close-and-fix-to-the-wall)
13. [ESPHome](#a13-esphome)
14. [Taking it apart](#a14-taking-it-apart)

### A1. Parts and tools

<img src="../img/wc/parts.png" width="760" alt="Body, wall plate, LD2410C, XIAO, N2420, USB-C cable, 4-core cable">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body + wall plate | `stl/radar-right/` |
| 1 | Seeed XIAO ESP32-S3 | the plain one, not the Sense |
| 1 | HLK-LD2410C | |
| 1 | Airgain N2420 antenna, U.FL | on its 1.6 mm foam tape (the 1.0 mm N2420-T10 fits too) |
| 1 | USB-C cable, **straight** plug | rigid part ≤ 25 mm from the connector face, ≤ 12.4 × 6.6 mm, cable Ø 4.0 mm |
| ~3 cm | UL2464 4 × 30 AWG cable | its four cores make the radar wires |
| | VHB double-sided tape, or 2 countersunk M3 screws and plugs | wall fixing |

Tools: soldering iron with a fine tip, solder, desoldering wick, flush cutters, stripper that goes down to 30 AWG, knife, ruler, tweezers, multimeter, small flat screwdriver; drill (screws).

Measure your USB-C plug before printing: only the rigid part counts. Up to about 27.7 mm fits without enlarging the case, see [Changing the model](#changing-the-model).

Colours: red VCC / 5V, black GND, yellow TX, white RX.

### A2. Print

<img src="../img/wc/print.png" width="760" alt="Body radar facet down, plate wall face down">

- **Body**: already oriented, radar facet flat on the bed. No supports.
- **Wall plate**: wall face on the bed.
- PLA in a WC, PETG if the room is damp. No silk, metallic or carbon-filled filament.
- 0.2 mm layers, 3 perimeters. The 0.8 mm radome and the 1.0 mm skin in front of the antenna must come out solid.

<details>
<summary><b>Why this orientation</b></summary>

The radome makes the first, smooth layers. The worst overhang is the 45° front.

</details>

### A3. Prepare the LD2410C

Remove the 5-pin header and clear the holes.

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Header lifted off the board">

<img src="../img/common/ld2410c_pads.png" width="760" alt="Back of the LD2410C: TX, RX, OUT, GND, VCC">

Back of the board up, pad row toward you: **TX** (square pad), **RX**, **OUT**, **GND**, **VCC**. OUT stays unused.

<details>
<summary><b>Why OUT stays unused</b></summary>

ESPHome reads everything over TX / RX.

</details>

### A4. Cut the wires

Slit the jacket of 3 cm of UL2464 and pull the cores out. Cut four cores of the same length.

<img src="../img/wc/wires.png" width="760" alt="Four 25 mm wires, 2.5 mm bare at one end, 2 mm at the other">

| Wire | Length | Radar end | XIAO end |
|---|---|---|---|
| red, black, yellow, white | 25 mm each | 2.5 mm bare | 2 mm bare |

<details>
<summary><b>Why this length</b></summary>

The length is the routed path between the two pads (15.0 mm, measured in the model), plus 6 mm of slack (enough to solder on the bench, swing the XIAO aside and fit the radar), plus the bare ends.

</details>

### A5. Solder the wires on the radar

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Wire through the hole from the back, soldered on the antenna side">

1. Push each wire through its hole from the back (components side).
2. Solder on the antenna side.
3. Cut flush: no more than 1 mm may stick out.

Yellow in TX, white in RX, black in GND, red in VCC, OUT empty.

<details>
<summary><b>Why cut flush</b></summary>

The radome has a 1.1 mm recess there.

</details>

<img src="../img/wc/ld_wired.png" width="760" alt="Radar with its four wires soldered">

### A6. Solder on the XIAO

Each pin of the XIAO has two places to solder: a round hole, 1.27 mm in from the edge, and a half-hole cut in the edge itself. The radar wires go **in the round holes** of the right column (USB up).

1. Push the wire in from the component side (the side with the shield can).
2. Solder on that side.
3. Cut flush underneath.

Keep the joints small and cut every wire end flush: the radar sits right beside the board.

<img src="../img/wc/xiao_pins.png" width="760" alt="XIAO pins used">

<img src="../img/common/xiao_hole.png" width="760" alt="Section through the 5V pin: radar wire in the round hole from the component side, soldered on top, cut flush underneath">

| LD2410C | XIAO |
|---|---|
| VCC | 5V |
| GND | GND |
| TX | D9 (GPIO8) |
| RX | D10 (GPIO9) |

Stand the radar on its long edge beside the XIAO, about 6 mm away, back toward it and pad row on top. Each wire arches straight over into its hole, none crosses another.

<details>
<summary><b>Why it lines up</b></summary>

The radar pads TX, RX, OUT, GND, VCC fall level with D9, D10, 3V3, GND, 5V, at the same pitch.

The wall plate has a 0.8 mm recess behind this column, so the solder that comes through never lifts the board.

</details>

<img src="../img/wc/soldered_plain.png" width="760" alt="Radar standing beside the XIAO, four wires arching into the round holes">

Multimeter: no short between 5V and GND, each wire end to end.

### A7. Clip the antenna

Do it before filling the case: once the XIAO is in, its U.FL is out of reach.

1. Leave the antenna on its liner (red) for now.
2. Press the plug of the N2420 coax straight down onto the U.FL (bottom left of the XIAO, seen from the front) until it clicks. The connector is fragile.

<img src="../img/wc/ufl_plain.png" width="760" alt="Antenna clipped to the XIAO">

### A8. Flash and test on the bench

1. Plug the XIAO into USB.
2. Flash [esphome/wc.yaml](../../esphome/wc.yaml) (first flash over USB, then over Wi-Fi).
3. Check that the radar reports a presence when you move. A silent radar almost always means TX and RX are swapped.
4. Unplug the USB cable: it goes back in at step A11.

### A9. Radar into its frame

Pictures from behind, through the open back: **left and right are swapped** compared with the front view.

1. Hold the XIAO just out of the open back, on the door side, on its four short wires: the frame stays in view.
2. Put the radar into its frame from inside: antennas against the radome, pad row on the side away from the wall.
3. Slide the bottom edge under the two lips.
4. Press the top in: the ribs hold it.

<img src="../img/wc/insert_ld_plain.png" width="760" alt="Radar going into its frame, XIAO held aside, antenna hanging">

### A10. Antenna into its pocket

1. Swing the XIAO out on the radar side (the wires allow it), so the pocket stays free.
2. Stick the antenna at the bottom of the pocket in the door-side end wall, adhesive against the plastic, coax at the **top**.

It sits at the front of that wall on purpose: keep it in the pocket.

<img src="../img/wc/antenna_plain.png" width="760" alt="Antenna going into its pocket">

### A11. XIAO and plug into the body

1. Plug the USB-C cable into the XIAO.
2. Swing the board back in through the open back: flat, component side against the two fingers of the body, cable in the slot of the top wall (the slot is open toward the wall).
3. Lay the extra coax in a loose loop in front of the plug, on the room side. Bend radius 5 mm or more; never wrap it around the antenna.

<img src="../img/wc/insert_xiao_plain.png" width="760" alt="XIAO and plug going in against the fingers">

<img src="../img/wc/ld_wires_routed.png" width="760" alt="Radar wires between the back of the radar and the XIAO">

The radar wires pass in the gap between the back of the radar and the XIAO, beside its shield can.

<img src="../img/wc/routed_plain.png" width="760" alt="Everything in place, case see-through">

### A12. Close and fix to the wall

Two ways, with the same parts.

**With VHB tape** (no drilling):

1. Press the wall plate on until it clicks (ribs at the top and bottom).
2. Stick the tape on the wall face of the plate, clear of the screw holes.
3. Clean the wall with isopropyl alcohol.
4. Press for 30 s.

<img src="../img/wc/close_plain.png" width="760" alt="Wall plate snapped onto the body">

<img src="../img/wc/mount_tape_plain.png" width="760" alt="VHB tape on the wall face of the closed box">

**With screws**: first the plate alone, then the body with everything inside.

<img src="../img/wc/mount_screws.png" width="760" alt="Wall plate screwed to the wall">

1. Hold the plate against the wall and mark the two holes: 34.3 mm apart vertically, 10.9 mm horizontally. The top one is on the toilet side.
2. Drill, plug, screw with countersunk M3 screws, heads flush.
3. Hold the XIAO against the fingers, offer the body to the plate and push until it clicks.

<img src="../img/wc/closing_plain.png" width="760" alt="Body pushed onto the screwed plate">

<details>
<summary><b>How the board is held</b></summary>

The XIAO rests on the two tabs of the plate, its antenna-side edge against the rib. With screws, the board settles on the tabs of the plate when you push the body on.

</details>

### A13. ESPHome

Ready-to-flash file, first flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md). To get help from an AI: [ai-setup.md](ai-setup.md).

Full example: [esphome/wc.yaml](../../esphome/wc.yaml): leave out the lines marked `satellite version only`.

Calibrate the LD2410C gates with the room empty, then turn its Bluetooth off.

<details>
<summary><b>What the file sets</b></summary>

- `board: seeed_xiao_esp32s3`. Logger on USB (`hardware_uart: USB_SERIAL_JTAG`).
- 256000 baud, the LD2410C default.

</details>

### A14. Taking it apart

Push a small flat screwdriver into the slot at the bottom of the wall side, between the body and the plate. Lever the body off.

---

## B · with the hallway satellite

1. [Parts and tools](#b1-parts-and-tools)
2. [Print](#b2-print)
3. [Prepare the LD2410C](#b3-prepare-the-ld2410c)
4. [Cut the wires](#b4-cut-the-wires)
5. [Solder the wires on the radar](#b5-solder-the-wires-on-the-radar)
6. [Thread the hallway cable](#b6-thread-the-hallway-cable)
7. [Solder on the XIAO](#b7-solder-on-the-xiao)
8. [Clip the antenna](#b8-clip-the-antenna)
9. [Flash and test on the bench](#b9-flash-and-test-on-the-bench)
10. [Radar into its frame](#b10-radar-into-its-frame)
11. [Antenna into its pocket](#b11-antenna-into-its-pocket)
12. [XIAO and plug into the body](#b12-xiao-and-plug-into-the-body)
13. [Lock the hallway cable](#b13-lock-the-hallway-cable)
14. [Close and fix to the wall](#b14-close-and-fix-to-the-wall)
15. [ESPHome](#b15-esphome)
16. [Taking it apart](#b16-taking-it-apart)

### B1. Parts and tools

<img src="../img/wc/parts.png" width="760" alt="Body, wall plate, LD2410C, XIAO, N2420, USB-C cable, 4-core cable">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body + wall plate | `stl/radar-right_satellite/` |
| 1 | Seeed XIAO ESP32-S3 | the plain one, not the Sense |
| 1 | HLK-LD2410C | |
| 1 | Airgain N2420 antenna, U.FL | on its 1.6 mm foam tape (the 1.0 mm N2420-T10 fits too) |
| 1 | USB-C cable, **straight** plug | rigid part ≤ 25 mm from the connector face, ≤ 12.4 × 6.6 mm, cable Ø 4.0 mm |
| ~3 cm | UL2464 4 × 30 AWG cable | its four cores make the radar wires |
| 1 | UL2464 4 × 30 AWG cable, Ø 2.5 mm | to the hallway LD2450, length as needed |
| | Hot glue | a dot under the stop of the cable gland |
| | VHB double-sided tape, or 2 countersunk M3 screws and plugs | wall fixing |

Tools: soldering iron with a fine tip, solder, desoldering wick, flush cutters, stripper that goes down to 30 AWG, knife, ruler, tweezers, multimeter, small flat screwdriver; hot glue gun; drill (screws).

Measure your USB-C plug before printing: only the rigid part counts. Up to about 27.7 mm fits without enlarging the case, see [Changing the model](#changing-the-model).

Colours: red VCC / 5V, black GND, yellow TX, white RX.

### B2. Print

<img src="../img/wc/print.png" width="760" alt="Body radar facet down, plate wall face down">

- **Body**: already oriented, radar facet flat on the bed. No supports.
- **Wall plate**: wall face on the bed.
- PLA in a WC, PETG if the room is damp. No silk, metallic or carbon-filled filament.
- 0.2 mm layers, 3 perimeters. The 0.8 mm radome and the 1.0 mm skin in front of the antenna must come out solid.

<details>
<summary><b>Why this orientation</b></summary>

The radome makes the first, smooth layers. The worst overhang is the 45° front.

The cable gland is inside the corner; its 2.6 mm bore prints lying down, without support.

</details>

### B3. Prepare the LD2410C

Remove the 5-pin header and clear the holes.

<img src="../img/common/ld2410c_desolder.png" width="760" alt="Header lifted off the board">

<img src="../img/common/ld2410c_pads.png" width="760" alt="Back of the LD2410C: TX, RX, OUT, GND, VCC">

Back of the board up, pad row toward you: **TX** (square pad), **RX**, **OUT**, **GND**, **VCC**. OUT stays unused.

<details>
<summary><b>Why OUT stays unused</b></summary>

ESPHome reads everything over TX / RX.

</details>

### B4. Cut the wires

**Radar wires**: slit the jacket of 3 cm of UL2464 and pull the cores out. Cut four cores of the same length.

<img src="../img/wc/wires.png" width="760" alt="Four 25 mm wires, 2.5 mm bare at one end, 2 mm at the other">

| Wire | Length | Radar end | XIAO end |
|---|---|---|---|
| red, black, yellow, white | 25 mm each | 2.5 mm bare | 2 mm bare |

<details>
<summary><b>Why this length</b></summary>

The length is the routed path between the two pads (15.0 mm, measured in the model), plus 6 mm of slack (enough to solder on the bench, swing the XIAO aside and fit the radar), plus the bare ends.

</details>

**Hallway cable**: strip the end of the 4-core cable that goes to the hallway LD2450.

<img src="../img/wc/sat_cable.png" width="760" alt="Hallway cable end: jacket 82 mm, cores 65 to 82 mm">

| Strip the jacket | 5V (red) | GND (black) | RX (white) | TX (yellow) |
|---|---|---|---|---|
| 82 mm | 65 mm | 68 mm | 79 mm | 82 mm |

Measured from the end of the jacket, 2 mm bare at the end of each core.

<details>
<summary><b>Why these lengths</b></summary>

The jacket ends on the stop of the gland, under the top wall. The cores come out under the stop, turn along the wall plate and run down the edge of the XIAO (5 mm of slack included).

</details>

### B5. Solder the wires on the radar

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Wire through the hole from the back, soldered on the antenna side">

1. Push each wire through its hole from the back (components side).
2. Solder on the antenna side.
3. Cut flush: no more than 1 mm may stick out.

Yellow in TX, white in RX, black in GND, red in VCC, OUT empty.

<details>
<summary><b>Why cut flush</b></summary>

The radome has a 1.1 mm recess there.

</details>

<img src="../img/wc/ld_wired.png" width="760" alt="Radar with its four wires soldered">

### B6. Thread the hallway cable

Do it **now**: once the cores are soldered to the XIAO, the cable can no longer go through the gland.

<img src="../img/wc/sat_thread.png" width="760" alt="Section of the top corner: jacket in its bore down to the stop, cores through the stop">

Picture: the top corner cut in half, seen from the open back.

1. Push the cores into the hole in the top of the body (door-side corner), from outside.
2. Then push the jacket in, until the jacket stops.
3. The cores come out of the open back. The body now hangs on the cable while you solder.

<details>
<summary><b>How the cable gland works</b></summary>

Under the top wall the 2.6 mm bore ends on a 0.6 mm stop with a 2.2 mm hole: only the cores go through. The hole is set toward the wall side (it keeps the cores away from the antenna).

</details>

### B7. Solder on the XIAO

Each pin of the XIAO has two places to solder: a round hole, 1.27 mm in from the edge, and a half-hole cut in the edge itself. Everything goes on the right column (USB up).

- **Radar wires: in the round holes.** Wire in from the component side (the side with the shield can), soldered on that side, cut flush underneath.
- **Hallway cores: in the half-holes** of the same pins, laid in from the edge and soldered there. On 5V and GND the two cables share the pin: radar wire in the hole, hallway core in the half-hole.

Keep the joints small and cut every wire end flush: the radar sits right beside the board.

<img src="../img/wc/xiao_pins.png" width="760" alt="XIAO pins used">

<img src="../img/common/xiao_hole.png" width="760" alt="Section through the 5V pin: radar wire in the round hole from the component side, soldered on top, cut flush underneath">

| LD2410C | XIAO | | LD2450 | XIAO |
|---|---|---|---|---|
| VCC | 5V (hole) | | 5V | 5V (half-hole) |
| GND | GND (hole) | | GND | GND (half-hole) |
| TX | D9 (GPIO8) | | TX | D7 (GPIO44) |
| RX | D10 (GPIO9) | | RX | D8 (GPIO7) |

The hallway cores first, while the space beside the XIAO is still free. Lay the body on its door side behind the XIAO: the cores come out of its open back.

<img src="../img/wc/cores_satellite.png" width="760" alt="Hallway cores from the open back of the body into the half-holes 5V, GND, D8, D7">

<img src="../img/common/xiao_hole_edge.png" width="760" alt="Section through the 5V pin: radar wire in the round hole, hallway core in the half-hole of the edge">

1. Hallway cores: each core runs along the edge of the XIAO and turns into its half-hole. 5V first (closest to the edge), then GND, D8, D7, so that none crosses another.
2. Then the radar: its wires go into the round holes, above the cores.
3. Stand the radar on its long edge beside the XIAO, about 6 mm away, back toward it and pad row on top. Each wire arches straight over into its hole, none crosses another.

<details>
<summary><b>Why it lines up</b></summary>

The radar pads TX, RX, OUT, GND, VCC fall level with D9, D10, 3V3, GND, 5V, at the same pitch.

The wall plate has a 0.8 mm recess behind this column, so the solder that comes through never lifts the board.

</details>

<img src="../img/wc/soldered_satellite.png" width="760" alt="Radar and hallway cable wired to the XIAO, body lying behind">

Multimeter: no short between 5V and GND, each wire end to end.

### B8. Clip the antenna

Do it before filling the case: once the XIAO is in, its U.FL is out of reach.

1. Leave the antenna on its liner (red) for now.
2. Press the plug of the N2420 coax straight down onto the U.FL (bottom left of the XIAO, seen from the front) until it clicks. The connector is fragile.

<img src="../img/wc/ufl_satellite.png" width="760" alt="Antenna clipped to the XIAO, body still on the cable">

### B9. Flash and test on the bench

1. Plug the XIAO into USB.
2. Flash [esphome/wc.yaml](../../esphome/wc.yaml) (first flash over USB, then over Wi-Fi).
3. Check that the radar reports a presence when you move (and the LD2450). A silent radar almost always means TX and RX are swapped.
4. Unplug the USB cable: it goes back in at step B12.

### B10. Radar into its frame

Pictures from behind, through the open back: **left and right are swapped** compared with the front view.

1. Hold the XIAO just out of the open back, on the door side, on its four short wires: the frame stays in view.
2. Put the radar into its frame from inside: antennas against the radome, pad row on the side away from the wall.
3. Slide the bottom edge under the two lips.
4. Press the top in: the ribs hold it.

<img src="../img/wc/insert_ld_satellite.png" width="760" alt="Radar going into its frame, XIAO held aside, hallway cores and antenna hanging">

### B11. Antenna into its pocket

1. Swing the XIAO out on the radar side (the wires allow it), so the pocket stays free.
2. Stick the antenna at the bottom of the pocket in the door-side end wall, adhesive against the plastic, coax at the **top**.

It sits at the front of that wall on purpose: keep it in the pocket.

<img src="../img/wc/antenna_satellite.png" width="760" alt="Antenna going into its pocket, hallway cores">

### B12. XIAO and plug into the body

1. Plug the USB-C cable into the XIAO.
2. Swing the board back in through the open back: flat, component side against the two fingers of the body, cable in the slot of the top wall (the slot is open toward the wall).
3. Lay the extra coax in a loose loop in front of the plug, on the room side. Bend radius 5 mm or more; never wrap it around the antenna.

<img src="../img/wc/insert_xiao_satellite.png" width="760" alt="XIAO and plug going in, hallway cores">

<img src="../img/wc/routed_satellite.png" width="760" alt="Everything in place with the hallway wires, case see-through">

The radar wires pass in the gap between the back of the radar and the XIAO, beside its shield can.

<img src="../img/wc/guides_satellite.png" width="760" alt="From the open back: the ribbon of hallway cores in the two hooks under the top, then the four cores in the channel down the XIAO edge">

Lay the hallway cores as a flat ribbon. The case holds their path for you. Through the open back:

1. Push the ribbon into the **two hooks** under the top wall, either side of the plug: the four cores stacked, 5V lowest, then GND, RX, TX against the top.
2. Push the four cores into the **channel** that runs down the radar-side edge of the XIAO, side by side: 5V against the XIAO, then GND, RX, TX on the radar side.

Hooks and channel are open toward the wall: the wall plate closes them.

<details>
<summary><b>The path of the hallway cores</b></summary>

The hallway cores leave the stop under the top wall, turn 90°, run as a flat ribbon against the wall plate above the plug, then down the radar-side edge of the XIAO. This path keeps them more than 5 mm from the antenna (Airgain's minimum).

Each hook is a wide plate on the room side, with a foot under the ribbon.

</details>

### B13. Lock the hallway cable

<img src="../img/wc/sat_glue.png" width="760" alt="Same section: hot glue dot under the stop, around the cores">

1. Push the cable in from above to check that the jacket still sits on its stop.
2. Through the open back, put a small dot of hot glue under the stop, where the cores come out.
3. Keep it small (the antenna is 5 mm away) and clear of the edge of the box: the wall plate goes there.

<details>
<summary><b>What the glue is for</b></summary>

It glues the cores to the plastic. A pull on the cable stops there, never at the solder joints.

</details>

### B14. Close and fix to the wall

Two ways, with the same parts.

**With VHB tape** (no drilling):

1. Press the wall plate on until it clicks (ribs at the top and bottom).
2. Stick the tape on the wall face of the plate, clear of the screw holes.
3. Clean the wall with isopropyl alcohol.
4. Press for 30 s.

<img src="../img/wc/close_satellite.png" width="760" alt="Wall plate snapped onto the body">

<img src="../img/wc/mount_tape_satellite.png" width="760" alt="VHB tape on the wall face of the closed box">

**With screws**: first the plate alone, then the body with everything inside.

<img src="../img/wc/mount_screws.png" width="760" alt="Wall plate screwed to the wall">

1. Hold the plate against the wall and mark the two holes: 34.3 mm apart vertically, 10.9 mm horizontally. The top one is on the toilet side.
2. Drill, plug, screw with countersunk M3 screws, heads flush.
3. Hold the XIAO against the fingers, offer the body to the plate and push until it clicks.

<img src="../img/wc/closing_satellite.png" width="760" alt="Body pushed onto the screwed plate, hallway cable">

<details>
<summary><b>How the board is held</b></summary>

The XIAO rests on the two tabs of the plate, its antenna-side edge against the rib. With screws, the board settles on the tabs of the plate when you push the body on.

</details>

### B15. ESPHome

Ready-to-flash file, first flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md). To get help from an AI: [ai-setup.md](ai-setup.md).

Full example: [esphome/wc.yaml](../../esphome/wc.yaml).

- Calibrate the LD2410C gates with the room empty, then turn its Bluetooth off.
- 256000 baud works over 2 to 3 m of unshielded cable. If the LD2450 drops out on a longer run, lower its baud rate in ESPHome before looking further.

<details>
<summary><b>What the file sets</b></summary>

`board: seeed_xiao_esp32s3`. Keep the logger on USB (`hardware_uart: USB_SERIAL_JTAG`): GPIO44 is the RX of the hallway radar.

</details>

### B16. Taking it apart

Push a small flat screwdriver into the slot at the bottom of the wall side, between the body and the plate. Lever the body off.

---

## Changing the model

Sources in [`enclosures/wc/src`](../../enclosures/wc/src) (CadQuery 2.x), parameters at the top of `gen.py`.

<details>
<summary><b>Parameters and commands</b></summary>

| Parameter | Default | Role |
|---|---|---|
| `yaw` | 45 | facet angle from the wall normal |
| `plug_l` | 25.0 | rigid length of the USB-C plug (up to ~27.7 without enlarging the case) |
| `usb_cable_d` | 4.0 | USB cable diameter |
| `cable_hole` | True | hallway cable gland (hole in the top, bore and stop inside) and plate notch |
| `bore_d` / `core_hole_d` / `lip` | 2.6 / 2.2 / 0.6 | gland: jacket bore, core hole, stop thickness |
| `core_hole_dy` | -0.4 | core hole offset toward the wall (cores >= 5 mm from the antenna) |
| `boss_wall` / `entry_cs` | 1.0 / 0.5 | plastic around the bore, entry chamfer on the top |
| `pad_relief` | 0.8 | plate recess behind the XIAO pin column |
| `guides` | True | hooks and channel for the hallway cores (satellite version; False: none) |
| `guide_t` / `guide_gap` | 0.8 / 0.15 | thickness of the hook plates and channel walls, play around the cores |
| `open_window` | False | radar bare instead of behind the 0.8 mm radome |
| `snap_gap` / `snap_h` | 0.10 / 0.36 | plate edge to the walls, height of its ridges in the 0.4 mm grooves of the walls |
| `rim_t` / `rim_w` / `rim_gap` | 0.4 / 0.5 / 0.10 | flange of the plate: thickness, overlap on the rim of the body, play in its rebate (the plate cannot be pushed in) |

```
python export.py <out dir>                                 # STL (2 versions) + STEP
python check.py <HLK-LD2410C.step> <scratch dir>           # fit checks (radar 3D model not included)
python ../../../tools/guide/build_wc.py <scene dir>        # guide scenes + wire lengths (wires.json)
```

</details>

<details>
<summary><b>Checks run on the model</b></summary>

Checks run on both versions:

- no interference between case, plate, radar, XIAO, plug and cable;
- the plate's flange bears on the rim of the body (pushed 0.05 mm further in, it already touches it), and pulled off, only its ridges rub (0.26 mm of interference with the walls);
- the jacket sits on the stop of the gland;
- antenna at 6.6 mm from the XIAO, 13.1 mm from the radar, 7.7 mm from the plug, 5.0 mm from the hallway cable and from its wires (Airgain minimum 5 mm);
- every routed wire clear of the case and the boards;
- hooks and channel 0.8 mm from the XIAO, 0.2 mm from the plug, 2.8 mm from the radar and 6.7 mm from the antenna, and they add no overhang and nothing that starts in mid-air in print;
- the XIAO and plug come out through the back;
- meshes closed, one part each.

</details>
