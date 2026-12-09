# Hallway-end box (XIAO ESP32-S3 + HLK-LD2450 + Airgain N2420)

[Français](../fr/hallway-end.md) · [Back to the home page](../../README.md)

One box for the radar, the ESP, its external Wi-Fi antenna and the USB-C plug. The plug stays inside: only the cable comes out.

It goes in the corner between the wall and the ceiling at the end of the hallway, about 2.5 m up. Its radar face is tilted 25° down: it looks down the hallway toward the living room.

The LD2450 tracks up to three people at once, position and speed. Home Assistant can show them on a floor plan.

<img src="../img/hallway-end/installed.png" width="760" alt="Box in the wall / ceiling corner, cable running down on the right">

| Along the wall | Height | Off the wall, bottom / top |
|---|---|---|
| 57.2 mm | 27.8 mm | 13.6 / 26.6 mm |

## At a glance

| Level | Build time | Indicative budget | Skills |
|---|---|---|---|
| advanced | ~2 h (A) to 2 h 30 (B), printing aside | 20 to 24 €, plus a USB-C cable and a 5 V charger | remove a 2 × 4 header, solder into the XIAO's round holes, clip a U.FL antenna; B: two wires in one hole, lay a cable into its slot |

Never soldered? [Getting started](basics.md) · Printing: [printing guide](printing.md) · Flashing and calibrating: [firmware and calibration](esphome.md)

## Pick your version now

**Add-on: bedroom satellite.** This box can also read the LD2410C of a [bedroom corner satellite](bedroom-corner.md) in the room behind the wall, through its 4-core cable.

<details>
<summary><b>How the satellite cable gets into the box</b></summary>

The XIAO has UARTs to spare, hence this add-on. The cable comes along the wall / ceiling corner. It enters the end wall in its top corner, above the USB cable, through a slot open toward the wall. The jacket is laid in from the back once everything is soldered. A seat holds it up to a stop that only lets the cores through, and a tongue of the wall plate pinches it.

</details>

| A · alone | B · with a bedroom satellite |
|---|---|
| <img src="../img/hallway-end/installed.png" width="360"> | <img src="../img/hallway-end/sat_installed.png" width="360"> |
| `stl/` | `stl/satellite/` |
| thin USB cable: `stl/thin-cable/` | thin USB cable: `stl/satellite_thin-cable/` |

**USB cable.** The case is drawn for a USB-C cable of Ø 4.0 mm. For a thin one, like Apple's woven 60W USB-C cable (Ø 3.2 to 3.3 mm), print the `thin-cable` folder of your version: only the cable slot and the plate tongue change. A shorter plug fits either way, it just leaves more room inside.

Each version below is a complete guide, from the parts list to the wall: go to yours and follow it to the end.

- [A · alone](#a--alone)
- [B · with a bedroom satellite](#b--with-a-bedroom-satellite)
- [Changing the model](#changing-the-model) (both)

**Side.** The USB cable (and in B the satellite cable) leaves on the right seen from the hallway. The top of the box goes flat against the ceiling.

## The order, and why

Solder everything on the bench first: nothing can be soldered once it is in the case. From then on the parts stay connected. They go in one by one, in the only order that works:

1. the radar (its frame is in front of everything);
2. the antenna, on the bottom;
3. the XIAO with its plug;
4. in B, the satellite cable, last.

Each picture shows the assembly as it is at that step.

---

## A · alone

1. [Parts and tools](#a1-parts-and-tools)
2. [Print](#a2-print)
3. [Prepare the LD2450](#a3-prepare-the-ld2450)
4. [Cut the wires](#a4-cut-the-wires)
5. [Solder the wires on the radar](#a5-solder-the-wires-on-the-radar)
6. [Solder on the XIAO](#a6-solder-on-the-xiao)
7. [Clip the antenna](#a7-clip-the-antenna)
8. [Flash and test on the bench](#a8-flash-and-test-on-the-bench)
9. [Radar into its frame](#a9-radar-into-its-frame)
10. [Antenna onto the bottom](#a10-antenna-onto-the-bottom)
11. [XIAO and plug into the body](#a11-xiao-and-plug-into-the-body)
12. [Close and fix in the corner](#a12-close-and-fix-in-the-corner)
13. [ESPHome](#a13-esphome)
14. [Taking it apart](#a14-taking-it-apart)

### A1. Parts and tools

<img src="../img/hallway-end/parts.png" width="760" alt="Body, wall plate, LD2450, XIAO, N2420, USB-C cable, four wires">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body + wall plate | `stl/` (thin USB cable: `stl/thin-cable/`) |
| 1 | Seeed XIAO ESP32-S3 | the plain one, not the Sense |
| 1 | HLK-LD2450 | |
| 1 | Airgain N2420 antenna, U.FL | on its 1.6 mm foam tape |
| 1 | USB-C cable, **straight** plug | rigid part ≤ 25 mm from the connector face, ≤ 12.4 × 6.6 mm, cable Ø 4.0 mm (Ø 3.3 mm with the `thin-cable` files) |
| ~6 cm | UL2464 4 × 30 AWG cable | its four cores make the radar wires |
| | VHB double-sided tape, or 2 countersunk M3 screws and plugs | fixing |

Tools: soldering iron with a fine tip, solder, desoldering wick or pump, flush cutters, stripper that goes down to 30 AWG, knife, ruler, tweezers, multimeter, small flat screwdriver; drill (screws).

Measure your USB-C plug before printing: only the rigid part counts. Up to about 28 mm fits as is, see [Changing the model](#changing-the-model).

Colours: red 5V, black GND, yellow TX, white RX.

### A2. Print

<img src="../img/hallway-end/print.png" width="760" alt="Body radar face down, plate wall face down">

- **Body**: already oriented, radar face flat on the bed. No supports.
- **Wall plate**: wall face on the bed.
- PLA or PETG. No silk, metallic or carbon-filled filament.
- 0.2 mm layers, 3 perimeters. The 0.8 mm radome and the 1.0 mm skin under the antenna must come out solid.

<details>
<summary><b>Why this orientation</b></summary>

The radome makes the first, smooth layers. The two ribs that stop the XIAO run from the radar face to the top wall, so they grow from the bed. The shelf on the inner face of the plate prints straight up.

</details>

### A3. Prepare the LD2450

Remove the 2 × 4 header (2.0 mm pitch) and clear the eight holes.

- Use wick or a pump, one row at a time.
- Do not pull a pin before its solder is liquid.

<img src="../img/common/ld2450_desolder.png" width="760" alt="Header lifted off the board">

<img src="../img/common/ld2450_pads.png" width="760" alt="Back of the LD2450: 5V, 3V3, PA9, GND in the inner column, RX, TX, DP, DM in the outer one">

Back of the board up, holes on the right:

- inner column: **5V**, 3V3, PA9, **GND**;
- outer column: **RX**, **TX**, DP, DM.

Only the four in bold are used.

### A4. Cut the wires

Slit the jacket of the UL2464 cable and pull its four cores out. Cut and strip them as in the table.

<img src="../img/hallway-end/wires.png" width="760" alt="Four wires of 40 to 55 mm, 2.5 mm bare at one end, 2 mm at the other">

| Wire | Length | Radar end | XIAO end |
|---|---|---|---|
| red 5V | 40 mm | 2.5 mm bare | 2 mm bare |
| black GND | 48 mm | 2.5 mm bare | 2 mm bare |
| white RX | 51 mm | 2.5 mm bare | 2 mm bare |
| yellow TX | 55 mm | 2.5 mm bare | 2 mm bare |

<details>
<summary><b>Why these lengths</b></summary>

The length is the routed path between the two pads (30 to 45 mm, measured in the model), plus 6 mm of slack, plus the bare ends. The slack is there to solder on the bench, then to hold the XIAO out of the box while the radar and the antenna go in.

</details>

### A5. Solder the wires on the radar

<img src="../img/common/ld2450_through_hole.png" width="760" alt="Wire through the hole from the back, soldered on the antenna side, cut flush">

1. Push each wire through its hole from the back (components side): red in 5V, black in GND, yellow in TX, white in RX.
2. Solder on the antenna side.
3. Cut flush: no more than 0.8 mm may stick out, because the radome only has a 1.0 mm recess in front of the board.

### A6. Solder on the XIAO

Each pin of the XIAO has two places to solder: a round hole, 1.27 mm in from the edge, and a half-hole cut in the edge itself. The radar wires go **in the round holes** of the right column (USB up).

- Push the wire in from the component side (the side with the shield can).
- Solder on that side.
- Cut flush underneath.

<details>
<summary><b>Why solder coming through is not a problem</b></summary>

The wall plate has a 0.8 mm recess behind this column, so the solder that comes through never lifts the board.

</details>

<img src="../img/hallway-end/xiao_hole.png" width="760" alt="Section through the 5V pin: radar wire in the round hole from the component side, soldered on top, cut flush underneath">

| LD2450 | XIAO |
|---|---|
| 5V | 5V |
| GND | GND |
| TX | D9 (GPIO8) |
| RX | D10 (GPIO9) |

Lay the radar on its antenna face beside the XIAO, header end next to the pin column, turned a little as in the picture. Its four pads then come in the same order as the four pins: each wire arches over into its hole without crossing another.

<img src="../img/hallway-end/soldered.png" width="760" alt="Radar lying beside the XIAO, four wires arching into 5V, GND, D10, D9">

With the multimeter, check:

- no short between 5V and GND;
- each wire end to end.

### A7. Clip the antenna

Do this before anything goes into the case: once the XIAO is in, its U.FL is out of reach.

1. Leave the antenna on its liner (red) for now.
2. Press the plug of the N2420 coax straight down onto the U.FL (bottom left of the XIAO, seen from the front) until it clicks.

The connector is fragile.

<img src="../img/hallway-end/ufl.png" width="760" alt="Antenna clipped to the XIAO">

### A8. Flash and test on the bench

1. Plug the XIAO into USB.
2. Flash [esphome/hallway-end.yaml](../../esphome/hallway-end.yaml) without its satellite blocks. The first flash goes over USB, the next ones over Wi-Fi.
3. Move in front of the radar: it must report a target. A silent radar almost always means TX and RX are swapped.
4. Unplug the USB cable: it goes back in at step A11.

### A9. Radar into its frame

Pictures from behind, through the open back: **left and right are swapped** compared with the hallway view.

<img src="../img/hallway-end/insert_ld.png" width="760" alt="Radar going into its frame, XIAO held behind the open back, antenna hanging">

1. Hold the XIAO behind the open back, on the cable side: the wires are long enough.
2. Put the radar in low, antennas toward the radome, header end on the cable side.
3. Bring it up along the inside of the radar face, about 3 mm off it (just clear of the frame), under the two ribs that come down from the top.
4. Slide the white-socket end under the two lips of the frame.
5. Press the header end in: the ribs of the frame hold it.

### A10. Antenna onto the bottom

The XIAO stays out.

1. Peel the liner off the antenna.
2. Lay it in the shallow pocket of the bottom wall, adhesive down, coax at the end away from the cable.
3. Press it flat.

<img src="../img/hallway-end/antenna.png" width="760" alt="Antenna going onto the bottom wall, XIAO held out of the back">

### A11. XIAO and plug into the body

1. Plug the USB-C cable into the XIAO.
2. Bring the board in through the open back, flat:
   - component side toward the radar;
   - the wired pin column at the bottom;
   - USB toward the cable end.
3. Push it in until it stops against the two ribs (they rest on its shield can).
4. Lay the plug behind the wires, and the cable in the slot of the end wall (the slot is open toward the wall).
5. Lay the extra coax in a loose loop up the far end wall to the U.FL. Bend radius 5 mm or more. Never wrap it around the antenna.

<img src="../img/hallway-end/insert_xiao.png" width="760" alt="XIAO and plug going in through the open back">

<img src="../img/hallway-end/routed.png" width="760" alt="From the open back, XIAO and plug see-through: the four wires from the radar header to the XIAO pins">

<details>
<summary><b>Where the four wires run</b></summary>

The four wires leave the radar header and come down behind the radar. They run along the box as a vertical stack in front of the plug: 5V lowest, then GND, RX, TX on top. Each one drops into its pin at the bottom edge of the XIAO. In that order none crosses another, at either end.

</details>

### A12. Close and fix in the corner

The wall plate carries the wire guide: a **shelf** that slides under the stack of wires as the plate goes on, between the plug and the antenna.

If the plate does not go on to the click, a wire is caught under the shelf: take the plate off and lift that wire.

<details>
<summary><b>What the shelf is for</b></summary>

It holds the wires more than 5 mm above the antenna (Airgain's minimum). Its front edge is chamfered: a wire that sags rides up onto it.

</details>

<img src="../img/hallway-end/close.png" width="760" alt="Wall plate going onto the open back">

<img src="../img/hallway-end/shelf.png" width="760" alt="Section through the stack: four wires on the shelf of the plate, in front of the plug, antenna below">

Two ways to fix it, with the same parts.

**With VHB tape** (no drilling):

1. Press the wall plate on until it clicks (ribs at the top and bottom). Its tongue closes the cable slot and pinches the cable.
2. Put the tape on the wall face of the plate, clear of the screw holes.
3. Clean the wall with isopropyl alcohol.
4. Press the box into the corner, top against the ceiling, for 30 s.

<img src="../img/hallway-end/tape.png" width="760" alt="VHB tape on the wall face of the closed box">

**With screws**: first the plate alone, then the body with everything inside.

<img src="../img/hallway-end/screws.png" width="760" alt="Wall plate screwed to the wall under the ceiling">

1. Hold the plate against the wall with its top edge 1.7 mm below the ceiling. A 1.75 mm filament offcut makes a good spacer.
2. Mark the two holes (13.1 mm apart, side by side), drill and plug them.
3. Screw with countersunk M3 screws, heads flush.
4. Hold the XIAO against the ribs, offer the body to the plate, top against the ceiling, and push until it clicks.

<img src="../img/hallway-end/closing.png" width="760" alt="Body pushed onto the screwed plate">

### A13. ESPHome

Ready-to-flash file, first flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md). To get help from an AI: [ai-setup.md](ai-setup.md).

Full example: [esphome/hallway-end.yaml](../../esphome/hallway-end.yaml) (delete the blocks marked `satellite version only`).

<details>
<summary><b>Configuration details</b></summary>

- `board: seeed_xiao_esp32s3`, UART on GPIO8 (D9, RX) / GPIO9 (D10, TX), 256000 baud.
- The `ld2450` platform gives the presence, the number of targets and the X / Y of each target (mm, from the radar). Those coordinates are what a floor-plan card in Home Assistant needs.
- With the box under a 2.5 m ceiling, the radar axis meets the floor about 5.3 m away; the LD2450 covers ±60° around it, up to about 6 m.

</details>

- Turn the radar's Bluetooth off once it works (switch in the example): its default password is public.

### A14. Taking it apart

Push a small flat screwdriver into the slot at the bottom of the wall side, between the body and the plate (cable side), and lever the body off.

---

## B · with a bedroom satellite

1. [Parts and tools](#b1-parts-and-tools)
2. [Print](#b2-print)
3. [Prepare the LD2450](#b3-prepare-the-ld2450)
4. [Cut the radar wires](#b4-cut-the-radar-wires)
5. [Prepare the satellite cable](#b5-prepare-the-satellite-cable)
6. [Solder on the radar](#b6-solder-on-the-radar)
7. [Solder on the XIAO](#b7-solder-on-the-xiao)
8. [Clip the antenna](#b8-clip-the-antenna)
9. [Flash and test on the bench](#b9-flash-and-test-on-the-bench)
10. [Radar into its frame](#b10-radar-into-its-frame)
11. [Antenna onto the bottom](#b11-antenna-onto-the-bottom)
12. [XIAO and plug into the body](#b12-xiao-and-plug-into-the-body)
13. [Lay in the satellite cable](#b13-lay-in-the-satellite-cable)
14. [Close and fix in the corner](#b14-close-and-fix-in-the-corner)
15. [ESPHome](#b15-esphome)
16. [Taking it apart](#b16-taking-it-apart)

### B1. Parts and tools

<img src="../img/hallway-end/sat_parts.png" width="760" alt="Body, wall plate, LD2450, XIAO, N2420, USB-C cable, four wires, satellite cable">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body + wall plate | `stl/satellite/` (thin USB cable: `stl/satellite_thin-cable/`) |
| 1 | Seeed XIAO ESP32-S3 | the plain one, not the Sense |
| 1 | HLK-LD2450 | |
| 1 | Airgain N2420 antenna, U.FL | on its 1.6 mm foam tape |
| 1 | USB-C cable, **straight** plug | rigid part ≤ 25 mm from the connector face, ≤ 12.4 × 6.6 mm, cable Ø 4.0 mm (Ø 3.3 mm with the `thin-cable` files) |
| ~6 cm | UL2464 4 × 30 AWG cable | its four cores make the radar wires |
| 1 | bedroom corner satellite, built, with its cable | [bedroom corner satellite](bedroom-corner.md): UL2464 4 × 30 AWG, Ø 2.5 mm, long enough to reach this box |
| | VHB double-sided tape, or 2 countersunk M3 screws and plugs | fixing |
| | Hot glue (optional) | a dot on the jacket in its seat |

Tools: soldering iron with a fine tip, solder, desoldering wick or pump, flush cutters, stripper that goes down to 30 AWG, knife, ruler, tweezers, multimeter, small flat screwdriver; drill (screws, and the hole through the wall for the satellite cable).

Colours, both cables: red 5V, black GND, yellow TX, white RX.

### B2. Print

<img src="../img/hallway-end/sat_print.png" width="760" alt="Body radar face down, plate wall face down, version B">

- **Body**: already oriented, radar face flat on the bed. No supports.
- **Wall plate**: wall face on the bed.
- PLA or PETG. No silk, metallic or carbon-filled filament.
- 0.2 mm layers, 3 perimeters. The 0.8 mm radome and the 1.0 mm skin under the antenna must come out solid.

<details>
<summary><b>Why this orientation</b></summary>

The two ribs that stop the XIAO grow from the bed. The satellite seat and stop at the cable end lean 30° and hang from the end wall. The shelf (radar wires) and the ledge (satellite data cores) print straight up.

</details>

### B3. Prepare the LD2450

Remove the 2 × 4 header (2.0 mm pitch) and clear the eight holes.

- Use wick or a pump, one row at a time.
- Do not pull a pin before its solder is liquid.

<img src="../img/common/ld2450_desolder.png" width="760" alt="Header lifted off the board">

<img src="../img/common/ld2450_pads.png" width="760" alt="Back of the LD2450: 5V, 3V3, PA9, GND in the inner column, RX, TX, DP, DM in the outer one">

Back of the board up, holes on the right:

- inner column: **5V**, 3V3, PA9, **GND**;
- outer column: **RX**, **TX**, DP, DM.

Only the four in bold are used. Clear 5V and GND well: each takes two wires.

### B4. Cut the radar wires

As in version A: four cores taken from the short piece of UL2464.

<img src="../img/hallway-end/wires.png" width="760" alt="Four wires of 40 to 55 mm, 2.5 mm bare at one end, 2 mm at the other">

| Wire | Length | Radar end | XIAO end |
|---|---|---|---|
| red 5V | 40 mm | 2.5 mm bare | 2 mm bare |
| black GND | 48 mm | 2.5 mm bare | 2 mm bare |
| white RX | 51 mm | 2.5 mm bare | 2 mm bare |
| yellow TX | 55 mm | 2.5 mm bare | 2 mm bare |

### B5. Prepare the satellite cable

Pass the cable through the wall first, then prepare its end. The hole goes near the ceiling, in the corner, as close as you can to the box: see the [plan](../../README.md#-the-sensors).

<img src="../img/hallway-end/sat_cable.png" width="760" alt="Satellite cable end: jacket stripped, four cores cut to 31 to 39 mm">

1. Strip 40 mm of jacket: score it with the knife without touching the cores, then pull it off.
2. Cut each core to its length, measured from the end of the jacket, and strip its end:

| Core | From the jacket end | Goes to | Bare end |
|---|---|---|---|
| yellow TX | 36 mm | XIAO D0 | 2 mm |
| white RX | 39 mm | XIAO D1 | 2 mm |
| black GND | 31 mm | LD2450 GND, with the radar's black wire | 2.5 mm |
| red 5V | 32 mm | LD2450 5V, with the radar's red wire | 2.5 mm |

<details>
<summary><b>Why these lengths</b></summary>

Lengths: the routed path in the model (22 to 31 mm, from the jacket end on its stop), plus 6 mm of slack, plus the bare end. The slack lets the jacket stand a few mm behind the box while you lay it in, at step B13.

</details>

### B6. Solder on the radar

<img src="../img/common/ld2450_through_hole.png" width="760" alt="Wire through the hole from the back, soldered on the antenna side, cut flush">

1. Push each wire through its hole from the back (components side): yellow in TX, white in RX.
2. **5V and GND take two wires each**: twist the bare end of the radar's red wire with the satellite's red core, then push both through the 5V hole together. Do the same with the two blacks in GND.
3. Solder on the antenna side.
4. Cut flush: no more than 0.8 mm may stick out, because the radome only has a 1.0 mm recess in front of the board.

<details>
<summary><b>Why two wires in one hole</b></summary>

The satellite is powered through these holes, and from there through the radar's wires to the XIAO. The XIAO's own 5V and GND pads are on its bottom edge, 5 mm from the antenna: no room for a second wire there.

</details>

### B7. Solder on the XIAO

Each pin of the XIAO has two places to solder: a round hole, 1.27 mm in from the edge, and a half-hole cut in the edge itself. Everything goes **in the round holes**.

- Push the wire in from the component side (the side with the shield can).
- Solder on that side.
- Cut flush underneath.

Which wire in which column:

- **Radar wires**: right column (USB up), as in version A.
- **Satellite data cores**: left column, the first two pins next to the USB: yellow TX in **D0**, white RX in **D1**.

<details>
<summary><b>Why solder coming through is not a problem</b></summary>

The wall plate has a 0.8 mm recess behind both pin columns.

</details>

| LD2450 | XIAO | | Satellite LD2410C | XIAO |
|---|---|---|---|---|
| 5V | 5V | | VCC | (LD2450 5V hole) |
| GND | GND | | GND | (LD2450 GND hole) |
| TX | D9 (GPIO8) | | TX | D0 (GPIO1) |
| RX | D10 (GPIO9) | | RX | D1 (GPIO2) |

<img src="../img/hallway-end/sat_soldered.png" width="760" alt="Bench: radar and XIAO as in version A, satellite cable beyond the USB end, TX and RX into D0 and D1, 5V and GND into the radar holes">

With the multimeter, check:

- no short between 5V and GND;
- each wire end to end;
- at the satellite end of the cable, its 5V and GND pads must beep with the radar's 5V and GND.

### B8. Clip the antenna

Do this before anything goes into the case: once the XIAO is in, its U.FL is out of reach.

1. Leave the antenna on its liner (red) for now.
2. Press the plug of the N2420 coax straight down onto the U.FL (bottom left of the XIAO, seen from the front) until it clicks.

The connector is fragile.

<img src="../img/hallway-end/ufl.png" width="760" alt="Antenna clipped to the XIAO">

### B9. Flash and test on the bench

1. Plug the XIAO into USB.
2. Flash [esphome/hallway-end.yaml](../../esphome/hallway-end.yaml) as it is (with its satellite blocks).
3. Move in front of both radars: each must report a target. A silent radar almost always means its TX and RX are swapped.
4. Unplug the USB cable: it goes back in at step B12.

### B10. Radar into its frame

Pictures from behind, through the open back: **left and right are swapped** compared with the hallway view.

<img src="../img/hallway-end/sat_insert_ld.png" width="760" alt="Radar going into its frame, XIAO held behind the open back with the satellite cable">

1. Hold the XIAO behind the open back, on the cable side, with the satellite cable: the wires are long enough.
2. Put the radar in low, antennas toward the radome, header end on the cable side.
3. Bring it up along the inside of the radar face, about 3 mm off it (just clear of the frame), under the two ribs that come down from the top.
4. Slide the white-socket end under the two lips of the frame.
5. Press the header end in.

### B11. Antenna onto the bottom

The XIAO stays out.

1. Peel the liner off the antenna.
2. Lay it in the shallow pocket of the bottom wall, adhesive down, coax at the end away from the cables.
3. Press it flat.

<img src="../img/hallway-end/antenna.png" width="760" alt="Antenna going onto the bottom wall, XIAO held out of the back">

### B12. XIAO and plug into the body

1. Plug the USB-C cable into the XIAO.
2. Bring the board in through the open back, flat:
   - component side toward the radar;
   - the radar's pin column at the bottom;
   - USB toward the cable end.
3. Push it in until it stops against the two ribs.
4. Lay the plug behind the radar wires, and its cable in the lower slot of the end wall.
5. Lay the extra coax in a loose loop up the far end wall to the U.FL. Bend radius 5 mm or more. Never wrap it around the antenna.

The satellite cable stays behind the box for now.

<img src="../img/hallway-end/sat_insert_xiao.png" width="760" alt="XIAO and plug going in, the satellite cable still behind the box">

### B13. Lay in the satellite cable

<img src="../img/hallway-end/sat_seat.png" width="760" alt="The jacket pushed into the upper slot of the end wall, from the back">

1. Push the jacket into the **upper slot** of the end wall, from the back, above the plug. The slot is open toward the wall.
2. Slide it in until its end touches the **stop**, 4 mm inside the end wall.

A lip in front of it and the top wall above hold it in its seat. The cores go through the slot of the stop.

<img src="../img/hallway-end/sat_routed.png" width="760" alt="Everything in place, XIAO and plug see-through">

- The yellow and white cores run along under the top wall, above the plug, to D0 and D1.
- The red and black cores go forward over the plug, down behind the radar, to its 5V and GND holes.

Optional: a small dot of hot glue on the jacket in its seat, clear of the back rim, keeps it there for good. The plate pinches it anyway.

### B14. Close and fix in the corner

The wall plate carries three guides. If the plate does not go on to the click, a wire is caught: take the plate off and lift it.

<details>
<summary><b>What the three guides are for</b></summary>

- the **shelf** that slides under the radar wires, between the plug and the antenna, as in version A;
- a **ledge** above the plug that slides under the two satellite data cores and keeps them under the top wall;
- a **tongue** that closes the upper slot and pinches the satellite jacket (as the lower one pinches the USB cable).

Their front edges are chamfered: a core that sags rides up onto them.

</details>

<img src="../img/hallway-end/sat_close.png" width="760" alt="Wall plate going onto the open back">

<img src="../img/hallway-end/sat_ledge.png" width="760" alt="Section: the two satellite data cores on the ledge above the plug, the radar wires on the shelf below, antenna at the bottom">

**With VHB tape** (no drilling):

1. Press the wall plate on until it clicks.
2. Put the tape on the wall face of the plate, clear of the screw holes.
3. Clean the wall with isopropyl alcohol.
4. Press the box into the corner, top against the ceiling, for 30 s.

<img src="../img/hallway-end/tape.png" width="760" alt="VHB tape on the wall face of the closed box">

**With screws**: first the plate alone, then the body with everything inside.

<img src="../img/hallway-end/screws.png" width="760" alt="Wall plate screwed to the wall under the ceiling">

1. Hold the plate against the wall with its top edge 1.7 mm below the ceiling. A 1.75 mm filament offcut makes a good spacer.
2. Mark the two holes (13.1 mm apart, side by side), drill and plug them.
3. Screw with countersunk M3 screws, heads flush.
4. Hold the XIAO against the ribs, offer the body to the plate, top against the ceiling, and push until it clicks. The satellite cable goes into the corner between the wall and the ceiling as it comes out.

<img src="../img/hallway-end/sat_closing.png" width="760" alt="Body pushed onto the screwed plate, both cables at the end">

### B15. ESPHome

Ready-to-flash file, first flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md). To get help from an AI: [ai-setup.md](ai-setup.md).

Full example: [esphome/hallway-end.yaml](../../esphome/hallway-end.yaml), as it is.

<details>
<summary><b>Configuration details</b></summary>

- `board: seeed_xiao_esp32s3`. Two UARTs: the LD2450 on GPIO8 (D9, RX) / GPIO9 (D10, TX), the bedroom LD2410C on GPIO1 (D0, RX) / GPIO2 (D1, TX), both 256000 baud. The logger stays on USB (`hardware_uart: USB_SERIAL_JTAG`).
- 256000 baud works over 2 to 3 m of unshielded cable. If the LD2410C drops out on a longer run, lower its baud rate before looking further.

</details>

- The bedroom radar shows up as its own entities (prefix `Bedroom 1`), with all its gate settings: calibrate it from the bedroom, as in [firmware and calibration](esphome.md#calibrating-an-ld2410c-wc-bathroom-bedroom).
- Turn both radars' Bluetooth off once they work.

### B16. Taking it apart

Push a small flat screwdriver into the slot at the bottom of the wall side, between the body and the plate (cable side), and lever the body off.

---

## Changing the model

The sources are in [`enclosures/hallway-end/src`](../../enclosures/hallway-end/src) (CadQuery 2.x). The parameters are at the top of `gen.py`.

<details>
<summary><b>Parameters</b></summary>

| Parameter | Default | Role |
|---|---|---|
| `tilt` | 25 | radar face tilt, degrees down |
| `plug_l` | 25.0 | rigid length of the USB-C plug (up to ~28 without enlarging the case) |
| `usb_cable_d` | 4.0 | USB cable diameter (`THIN_CABLE`: 3.3, for the `thin-cable` files) |
| `open_window` | False | radar bare instead of behind the 0.8 mm radome |
| `run_y` / `lane_dz` | 9.3 / 0.7 | radar wire stack: distance from the wall, pitch |
| `guides` | True | shelf (and in B, ledge) of the plate under the wires (False: none) |
| `shelf_t` / `shelf_y1` | 1.0 / 10.4 | shelf thickness, front edge from the wall |
| `pad_relief` | 0.8 | plate recess behind the XIAO pin columns |
| `keepout` | 5.0 | antenna to XIAO distance (Airgain minimum) |
| `post_rib_slope` | 0.33 | underside of the XIAO stop ribs, rising toward the radar face (prints without support) |
| `satellite` | False | version B: satellite slot, seat, stop, plate tongue and ledge |
| `sat_d` / `sat_clr` / `sat_squeeze` | 2.5 / 0.1 / 0.3 | satellite jacket diameter, play in the slot, pinch of the plate tongue |
| `sat_in` / `sat_stop` | 4.0 / 0.8 | jacket length inside the end wall up to the stop, stop thickness |
| `sat_lane_z` / `sat_lane_y` | 25.4 / (4.8, 5.55) | satellite data cores under the top wall |
| `ledge_x` / `ledge_y1` / `ledge_gap` | (-19.5, -0.6) / 6.4 / 0.3 | plate ledge: extent, front edge, gap to the plug |
| `snap_gap` / `snap_h` | 0.10 / 0.36 | plate edge to the walls, height of its ridges in the 0.4 mm grooves of the walls |
| `rim_t` / `rim_w` / `rim_gap` | 0.4 / 0.5 / 0.10 | flange of the plate: thickness, overlap on the rim of the body, play in its rebate (the plate cannot be pushed in) |
| `usb_slot_clr` | 0.05 | USB cable slot in the end wall: radius = cable radius + 0.05 |

</details>

<details>
<summary><b>Commands and checks</b></summary>

```
python export.py <out dir>                                    # STL (A and B) + STEP
python check.py <HLK-LD2450.step> <scratch dir>               # fit checks (radar 3D model not included)
python ../../../tools/guide/build_hallway_end.py <scene dir>  # guide scenes + wire lengths (wires.json)
```

Checks run on both versions, with the radome and with the open window, the radar modelled without its header:

- no interference between body, plate, radar, XIAO, plug and cable;
- the plate's flange bears on the rim of the body (pushed 0.05 mm further in, it already touches it), and pulled off, only its ridges rub (0.26 mm of interference with the walls);
- the USB slot is 4.1 mm wide for a 4.0 mm cable and the plate tongue pinches the cable;
- antenna 5.05 mm from the XIAO, 5.08 mm from the radar, 5.7 mm from the solder joints on the XIAO, 6.0 mm from the radar wires, 7.7 mm from the plug (Airgain minimum 5 mm);
- radar 4.9 mm from the XIAO and 6.3 mm from the plug;
- every radar wire clear of the case, the boards and the plug (0.63 mm), never inside another;
- the shelf 0.1 mm under the lowest wire, 0.64 mm from the plug, 0.41 mm from the XIAO, and the plate goes on without touching the wires;
- the radar's way in (low, up along the radar face 3.2 mm off it, into its frame) passes the stop ribs at 0.53 mm;
- the XIAO and its plug come out through the back.

Version B:

- the satellite jacket sits in its seat 0.29 mm above the plug and the plate tongue pinches it;
- the four satellite cores clear of the case, the plate and the plug (0.2 mm or more), 8.7 mm or more from the antenna;
- the ledge 0.3 mm above the plug and 0.2 mm under the data cores, and the plate goes on without touching any core.

Both:

- meshes closed, one part each;
- no overhang steeper than 45° except steps of 1 mm at most (snap grooves, edge of the antenna pocket, radar lips) and the 0.6 mm chamfer along the bottom of the radar face, on the bed;
- nothing that starts in mid-air (each print slice checked against the one below).

The `thin-cable` files pass the same checks with a 3.3 mm cable (slot 3.4 mm, the tongue pinches it).

Every picture is checked: no object drawn inside another.

</details>
