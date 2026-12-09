# Hallway entrance satellite (HLK-LD2450)

[Français](../fr/hallway-satellite.md) · [Back to the home page](../../README.md)

An HLK-LD2450 radar alone, on the wall above the entrance door frame, looking down the hallway. It has no ESP of its own: a 4-core 2.5 mm cable links it to the [WC box](wc.md) (version B), whose XIAO reads it. The radar face is tilted 15° down. The LD2450 tracks up to three people at once (X / Y position), up to 6 m, over ±60°.

<img src="../img/hallway-satellite/right_installed.png" width="760" alt="Satellite on the wall above the door frame, cable leaving to the right">

| Along the wall | Height | Depth bottom / top |
|---|---|---|
| 49.5 mm | 22.0 mm | 8.0 / 13.9 mm |

## At a glance

| Level | Build time | Indicative budget | Skills |
|---|---|---|---|
| intermediate | ~1 h 30, printing aside | 6 to 10 € for the radar, plus the 4-core cable; it is read by the [WC box](wc.md), version B | remove a 2 × 4 header, strip and solder 30 AWG wire, cut to ±1 mm, put down a dot of hot glue |

Never soldered? [Getting started](basics.md) · Printing: [printing guide](printing.md) · Flashing and calibrating: [firmware and calibration](esphome.md)

## Pick your version now

The cable leaves the case on the right or on the left, seen from the hallway, facing the case. Take the side where it runs to the WC. Choose before printing: the body **and** the wall plate depend on the version.

| A · cable on the right | B · cable on the left |
|---|---|
| <img src="../img/hallway-satellite/right_installed.png" width="360"> | <img src="../img/hallway-satellite/left_installed.png" width="360"> |
| `stl/right/` | `stl/left/` |

In B the case is the mirror image of A. A board cannot be mirrored, so the radar sits turned half a turn in its plane, holes still on the cable side. Only the sign of its X readings changes (step [B13](#b13-esphome)).

Each version below is a complete guide. Go to yours and follow it to the end.

- [A · cable on the right](#a--cable-on-the-right)
- [B · cable on the left](#b--cable-on-the-left)
- [Changing the model](#changing-the-model) (both)

## The order, and why

1. Solder first, on the bench. The radar's header goes, the cable is soldered straight into its holes.
2. Put the radar into its frame. The jacket hangs out of the back.
3. Press the jacket into its seat, lay each pair of cores into its slot of the comb, then glue the jacket.
4. Fix the plate to the wall and snap the body onto it.

<details>
<summary><b>Why this order</b></summary>

The cores are short: they have just the margin needed to seat and glue the jacket once the radar is in place. On closing, the fins of the plate keep each pair in its channel up to the radar.

</details>

This end of the cable can be done whenever you like: its seat is open on the wall side, nothing has to be threaded. The other end, at the WC, is threaded through its cable gland before it is soldered ([WC guide, step B6](wc.md#b6-thread-the-hallway-cable)).

---

## A · cable on the right

1. [Parts and tools](#a1-parts-and-tools)
2. [Printing](#a2-printing)
3. [Remove the header](#a3-remove-the-header)
4. [Find the pads](#a4-find-the-pads)
5. [Prepare the cable end](#a5-prepare-the-cable-end)
6. [Solder the cores](#a6-solder-the-cores)
7. [Pre-bend the cores](#a7-pre-bend-the-cores)
8. [Bench test](#a8-bench-test)
9. [Radar into its frame](#a9-radar-into-its-frame)
10. [Cable into its seat](#a10-cable-into-its-seat)
11. [Fix the plate to the wall](#a11-fix-the-plate-to-the-wall)
12. [Close](#a12-close)
13. [ESPHome](#a13-esphome)
14. [Taking it apart](#a14-taking-it-apart)

### A1. Parts and tools

<img src="../img/hallway-satellite/parts.png" width="760" alt="Body, wall plate, LD2450, cable and two screws">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body | `stl/right/body.stl` |
| 1 | Wall plate | `stl/right/wall-plate.stl` |
| 1 | HLK-LD2450 | 44 × 15 mm, 5 V (~120 mA), UART 256000 baud |
| 1 | UL2464 cable, 4 × 30 AWG, Ø 2.5 mm overall | from the WC box to here; 7-strand 0.10 mm cores, about 0.65 mm over the insulation |
| 2 | Countersunk screws Ø 3 mm, ~16 mm, and wall plugs | or, without drilling: double-sided foam tape 1 mm thick at most (3M VHB type) |
| | Hot glue | one dot in the case, to lock the jacket |
| | Clips or glue dots | to hold the cable along the wall |

Tools: fine-tip iron, hot glue gun (low temperature if you have one), solder, wick or desoldering pump, flush cutters, stripper that goes down to 30 AWG, knife, ruler, tweezers, multimeter, small flat screwdriver, drill if you use screws, isopropyl alcohol if you use tape.

Measure your cable with calipers: the case is drawn for 2.5 mm and pinches the jacket by 0.2 mm. For another diameter, see [Changing the model](#changing-the-model).

Colours used in this guide, the same as in the WC guide:

| Core | LD2450 pad | Goes to the WC XIAO at |
|---|---|---|
| red | 5V | 5V (half-hole) |
| black | GND | GND (half-hole) |
| yellow | TX | D7 (GPIO44) |
| white | RX | D8 (GPIO7) |

### A2. Printing

<img src="../img/hallway-satellite/print.png" width="760" alt="Body radar face down, plate wall face down">

- **Body**: the STL is already oriented, radar face flat on the bed. No supports.
- **Wall plate**: wall face on the bed (as exported).
- **Material**: plain PLA or PETG. No silk, metallic or carbon-filled filament: they attenuate the radar.
- **Settings**: 0.2 mm layers, 3 perimeters. The 0.8 mm radome in front of the antennas must come out solid.
- `body_open-window.stl` leaves the antennas bare. Only use it if detection is poor with the normal body.

<details>
<summary><b>Why this orientation</b></summary>

With the radar face on the bed, the radome makes the first, smooth layers. The front faces of the cable seat block and of the exit comb lean back on purpose: they print without supports. The three fins of the plate print straight up.

</details>

### A3. Remove the header

<img src="../img/common/ld2450_desolder.png" width="760" alt="2 × 4 header lifted off the board">

The header is too tall for the case. The cable is soldered straight into the holes.

1. Remove the 2 × 4 header (2.0 mm pitch) with wick or a pump, one row at a time. Do not pull a pin before its solder is liquid.
2. Clear the eight holes. Each one must be open: the 0.3 mm conductor of a 30 AWG core must go through easily.

### A4. Find the pads

<img src="../img/common/ld2450_pads.png" width="760" alt="Back of the LD2450: 5V, 3V3, PA9, GND in the inner column, RX, TX, DP, DM in the outer one">

Lay the board back up, holes on the right.

- Inner column: **5V**, 3V3, PA9, **GND**.
- Outer column: **RX**, **TX**, DP, DM.

Only the four in bold are used. Check against the labels printed on your board.

### A5. Prepare the cable end

Cut each core to the length in the **Cut to** row of the table. Everything is measured from the jacket end, ±1 mm.

| | 5V (red) | GND (black) | RX (white) | TX (yellow) |
|---|---|---|---|---|
| Exact length, from the jacket end to the back of the board | 12 mm | 19 mm | 9.5 mm | 12.2 mm |
| Advised margin | +3 mm | +3 mm | +3 mm | +3 mm |
| **Cut to**, 2.5 mm bare end included | **18 mm** | **25 mm** | **15 mm** | **18 mm** |

Strip the jacket over **25 mm**.

1. Strip the jacket over the length given.
2. Cut each core to its length.
3. Strip 2.5 mm at the end of each core, twist the 7 strands, tin them lightly.

30 AWG is fragile: a nicked strand breaks at the first bend. Use the 30 AWG notch of the stripper, or cut the insulation all around with the knife without pressing, then pull it off.

<img src="../img/hallway-satellite/right_cable.png" width="760" alt="Cable end: 25 mm of jacket stripped, cores 15 to 25 mm">

<details>
<summary><b>Why these lengths</b></summary>

Each core has an **exact length**: its path in the case, from the jacket end to the back of the board, measured on the model (9.5 to 19 mm). That is what a perfect build would need. The **advised margin** comes on top: it lets you press the jacket into its seat once the radar is in place (step A10). The 2.5 mm of bare end is added last.

- With less than +2 mm of margin, the jacket no longer reaches its seat once the radar is in place.
- From +2 to +4 mm, the simulation of the cores (elastic wires, laid in the comb, body closed step by step) pinches no core. With the margin pushed up as in step A10, the cores touch nothing as you close. The +3 mm margin sits in the middle: cut to ±1 mm, it stays within that range.

</details>

### A6. Solder the cores

<img src="../img/common/ld2450_through_hole.png" width="760" alt="Core through its hole from the back, soldered on the antenna side, cut flush">

1. Push each core through its hole **from the back** (components side) until the insulation touches the board: red in 5V, black in GND, yellow in TX, white in RX.
2. Turn the board over. Solder on the antenna side with little solder: a small flat cone.
3. Cut the tails flush. Nothing may stick out more than 0.8 mm: the radome has a 1.0 mm recess in front of the board, no more.
4. Multimeter: no short between 5V and GND, and each core goes from its pad to the far end of the cable.

### A7. Pre-bend the cores

Bend the cores now, on the bench, to the shape they will have in the case. Copy the picture. Bend each core once, with the tweezers: 30 AWG strands break if you work them back and forth.

<img src="../img/hallway-satellite/right_soldered.png" width="760" alt="Cores leaving the back square, then curving to the jacket, on the 5V / RX row side">

- Each core leaves the back of the board square for 1 to 2 mm, then makes a smooth curve to the jacket.
- The jacket runs along the board, about 5 mm behind its back, below the long edge nearest the 5V / RX row. It leaves past the end with the holes.
- No need to be precise: each pair is then laid into its slot of the comb (step A10).

### A8. Bench test

Recommended before closing anything. Do it if the WC box is already wired ([its guide](wc.md), version B):

1. Plug the WC XIAO into USB.
2. Flash [esphome/wc.yaml](../../esphome/wc.yaml).
3. Move in front of the radar: the LD2450 must see a target.

A silent radar is nearly always TX and RX swapped.

### A9. Radar into its frame

The radar goes in before the jacket: once the jacket is in its seat, the cores are too short for the radar to get past.

1. Hold the radar antennas against the radome, components toward you, **holes on the cable side**. The jacket hangs out of the open back.
2. Bring it in through the back, straight toward the radar face.
3. Slip the white connector end under the two small lips of the frame first.
4. Press the other end into the frame. The ribs on the long sides hold it.

<img src="../img/hallway-satellite/right_insert.png" width="760" alt="Radar going into its frame, jacket hanging out of the back">

### A10. Cable into its seat

Hold the body with its back toward you (the wall side is open). The cable seat is in the bottom corner, on the right seen from the front, so on the left when you look at the back. There you find, in order:

- a round groove, open toward the wall;
- a stop with a slot in it;
- the exit comb, a bar with two slots.

Everything is open on the wall side: the jacket and the cores go in sideways.

1. **The jacket in its groove.** Hold the jacket just behind its groove, jacket end against the stop. Press it into the groove from the wall side: it clips in. The four cores go into the slot of the stop.

<img src="../img/hallway-satellite/right_seat_in.png" width="760" alt="Radar in place, jacket pressed into its seat from the wall side">

2. **The cores in the comb.** Lay each pair into its slot, from the wall side:
   - RX and TX (white, yellow) in the slot nearest the stop;
   - 5V and GND (red, black) in the other.

   Each slot holds two cores one behind the other: the one to the lower pad at the bottom (RX, 5V), the other on the wall side. Under the bar, the cores run along the floor from the stop to their slot.

<img src="../img/hallway-satellite/right_comb.png" width="760" alt="From the back: each pair laid into its slot of the comb, from the wall side">

3. **The margin, above the comb.**
   - Pull each core gently by its part above the bar, toward its holes. None may loop under the bar.
   - Push the margin up, in the channel of its column. Each core makes a soft loop above its holes, as in the picture.
   - Check that no core sticks out past the plane of the back by more than a few tenths of a millimetre: the plate pushes them back as you close.

<img src="../img/hallway-satellite/right_routed.png" width="760" alt="From the back: each pair in its slot, the margin in a soft loop above the holes">

4. **Hot glue dot** on the wall side, where the jacket meets the stop, above and below the slot, 2 mm across in all.
   - Keep it within the plane of the back. Wipe off what sticks out: the back sits flat on the wall.
   - Do not rest the nozzle on the plastic.
   - Let it cool for a minute.

<img src="../img/hallway-satellite/right_glue.png" width="760" alt="Glue dots on the wall side, where the jacket meets the stop">

<details>
<summary><b>Why these steps</b></summary>

- The jacket clips into the end wall, which pinches it by 0.2 mm. The slot of the stop does not let the jacket through: the jacket end is always at the same place, 3 mm past the end wall.
- A loop of core under the bar would get caught against the wall, behind the other cores. So the margin stays above, in the channel of its column. The soft loop of the picture is the computed shape.
- The glue dot bonds the jacket to the case: a pull on the cable stops there, never at the solder joints.

</details>

### A11. Fix the plate to the wall

<img src="../img/hallway-satellite/right_plate.png" width="760" alt="Plate on the wall, notch at the bottom right">

The notch of the plate goes at the bottom, on the cable side: the cable seat block of the body fits into it. The three fins are just above it.

Place the plate high enough for everything to clear the door frame:

- the bottom of the body will come 1.7 mm below the lower edge of the plate;
- the cable runs 1.1 mm above the bottom of the body.

Fix it with screws or with tape. It is the same plate either way.

**With screws** (drilling; holds however often you take it apart)

<img src="../img/hallway-satellite/plate_screws.png" width="760" alt="Plate screwed to the wall">

1. Mark the two holes through the plate.
2. Drill and fit the wall plugs.
3. Screw in Ø 3 mm countersunk screws, heads flush with the plate.

**With double-sided tape** (no drilling)

<img src="../img/hallway-satellite/plate_tape.png" width="760" alt="Foam tape on the wall face of the plate, liner being peeled">

1. Clean the wall with isopropyl alcohol and let it dry. On a painted wall, try the tape somewhere hidden first: some paints come off with it.
2. Cut a piece of foam tape **1 mm thick at most** to the shape of the wall face of the plate, 1 mm in from the edges, clear of the notch and the screw holes.
3. Stick it on the plate, peel the liner, press the plate onto the wall for 30 s.
4. Wait before snapping the body on: VHB reaches about half its strength after 20 min and 90 % after 24 h.

Thicker tape holds the body off the wall: the jacket would no longer be pressed against it.

### A12. Close

Hold the body in front of the plate, back against the wall, cable along the wall. Push it straight toward the wall until it clicks (one ridge at the top, one at the bottom).

<img src="../img/hallway-satellite/right_closing.png" width="760" alt="Body pushed onto the plate">

Push straight, without forcing. If the body does not go home, a core is caught: take the body off and do step A10.3 again.

<img src="../img/hallway-satellite/right_fins.png" width="760" alt="Closed, plate hidden except its fins: each pair in its channel, from the bar to its holes">

<details>
<summary><b>How the plate guides the cores</b></summary>

The three fins of the plate come in behind the cores: each pair rises in its channel, between two fins, plate behind, back of the radar in front. On the cable side the fin is solid out to the end of the plate: no core can stray that way. The fin tips stop 0.9 mm from the back of the radar, a little more than a core: a core that ends up under a tip rides there without being pinched. The closing, simulated step by step, catches no core.

</details>

Then fix the cable along the wall or the door frame every 20 to 30 cm.

### A13. ESPHome

Ready-to-flash file, first flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md). To get help from an AI: [ai-setup.md](ai-setup.md).

The satellite is read by the XIAO of the WC box: [esphome/wc.yaml](../../esphome/wc.yaml), lines marked `satellite version only`.

```yaml
uart:
  - id: uart_ld2450
    rx_pin: GPIO44     # D7 <- LD2450 TX (yellow)
    tx_pin: GPIO7      # D8 -> LD2450 RX (white)
    baud_rate: 256000
    parity: NONE
    stop_bits: 1

ld2450:
  uart_id: uart_ld2450

sensor:
  - platform: ld2450
    target_count:
      name: Hallway entrance target count
    target_1:
      x:
        name: Hallway entrance target 1 X
      y:
        name: Hallway entrance target 1 Y
```

- The `ld2450` platform gives presence, the number of targets and the X / Y of each target (in mm, from the radar): what a floor plan card in Home Assistant needs. The full example declares all three targets.
- Keep the logger on USB (`hardware_uart: USB_SERIAL_JTAG`): GPIO44 is the satellite's RX.
- Cable longer than 3 m: measure the voltage at the radar while it runs. If it restarts or drops out, shorten the cable or use thicker cores.
- 256000 baud works over 2 to 3 m of unshielded cable. If the targets drop out on a longer run, lower the radar's baud rate (the `baud_rate` select of the `ld2450` platform). Then set the `uart` block to match and reinstall.
- Turn the radar's Bluetooth off once everything works (switch in the example): its default password is public.

<details>
<summary><b>Voltage drop and range</b></summary>

- The LD2450 draws about 120 mA (a supply of at least 200 mA is asked for). 30 AWG is about 0.34 Ω per metre per core: the drop, out and back, is about 0.08 V per metre of cable, so 0.25 V over 3 m and 0.4 V over 5 m.
- On a door frame at about 2.1 m, the axis hits the floor at about 8 m; the beam (±35° vertically) sees the floor from about 1.8 m, and the LD2450 tracks up to 6 m.

</details>

### A14. Taking it apart

1. Slide a small flat screwdriver into the slot at the bottom of the back, between the body and the plate, on the side away from the cable.
2. Lever the body off. The plate stays on the wall.

If the plate is taped, hold it with your other hand: the lever pulls on the tape.

---

## B · cable on the left

1. [Parts and tools](#b1-parts-and-tools)
2. [Printing](#b2-printing)
3. [Remove the header](#b3-remove-the-header)
4. [Find the pads](#b4-find-the-pads)
5. [Prepare the cable end](#b5-prepare-the-cable-end)
6. [Solder the cores](#b6-solder-the-cores)
7. [Pre-bend the cores](#b7-pre-bend-the-cores)
8. [Bench test](#b8-bench-test)
9. [Radar into its frame](#b9-radar-into-its-frame)
10. [Cable into its seat](#b10-cable-into-its-seat)
11. [Fix the plate to the wall](#b11-fix-the-plate-to-the-wall)
12. [Close](#b12-close)
13. [ESPHome](#b13-esphome)
14. [Taking it apart](#b14-taking-it-apart)

### B1. Parts and tools

<img src="../img/hallway-satellite/parts.png" width="760" alt="Body, wall plate, LD2450, cable and two screws">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body | `stl/left/body.stl` |
| 1 | Wall plate | `stl/left/wall-plate.stl` |
| 1 | HLK-LD2450 | 44 × 15 mm, 5 V (~120 mA), UART 256000 baud |
| 1 | UL2464 cable, 4 × 30 AWG, Ø 2.5 mm overall | from the WC box to here; 7-strand 0.10 mm cores, about 0.65 mm over the insulation |
| 2 | Countersunk screws Ø 3 mm, ~16 mm, and wall plugs | or, without drilling: double-sided foam tape 1 mm thick at most (3M VHB type) |
| | Hot glue | one dot in the case, to lock the jacket |
| | Clips or glue dots | to hold the cable along the wall |

Tools: fine-tip iron, hot glue gun (low temperature if you have one), solder, wick or desoldering pump, flush cutters, stripper that goes down to 30 AWG, knife, ruler, tweezers, multimeter, small flat screwdriver, drill if you use screws, isopropyl alcohol if you use tape.

Measure your cable with calipers: the case is drawn for 2.5 mm and pinches the jacket by 0.2 mm. For another diameter, see [Changing the model](#changing-the-model).

Colours used in this guide, the same as in the WC guide:

| Core | LD2450 pad | Goes to the WC XIAO at |
|---|---|---|
| red | 5V | 5V (half-hole) |
| black | GND | GND (half-hole) |
| yellow | TX | D7 (GPIO44) |
| white | RX | D8 (GPIO7) |

### B2. Printing

<img src="../img/hallway-satellite/print.png" width="760" alt="Body radar face down, plate wall face down (version A; B is its mirror image)">

The picture shows version A; your parts are its mirror image.

- **Body**: the STL is already oriented, radar face flat on the bed. No supports.
- **Wall plate**: wall face on the bed (as exported).
- **Material**: plain PLA or PETG. No silk, metallic or carbon-filled filament: they attenuate the radar.
- **Settings**: 0.2 mm layers, 3 perimeters. The 0.8 mm radome in front of the antennas must come out solid.
- `body_open-window.stl` leaves the antennas bare. Only use it if detection is poor with the normal body.

<details>
<summary><b>Why this orientation</b></summary>

With the radar face on the bed, the radome makes the first, smooth layers. The front faces of the cable seat block and of the exit comb lean back on purpose: they print without supports. The three fins of the plate print straight up.

</details>

### B3. Remove the header

<img src="../img/common/ld2450_desolder.png" width="760" alt="2 × 4 header lifted off the board">

The header is too tall for the case. The cable is soldered straight into the holes.

1. Remove the 2 × 4 header (2.0 mm pitch) with wick or a pump, one row at a time. Do not pull a pin before its solder is liquid.
2. Clear the eight holes. Each one must be open: the 0.3 mm conductor of a 30 AWG core must go through easily.

### B4. Find the pads

<img src="../img/common/ld2450_pads.png" width="760" alt="Back of the LD2450: 5V, 3V3, PA9, GND in the inner column, RX, TX, DP, DM in the outer one">

Lay the board back up, holes on the right.

- Inner column: **5V**, 3V3, PA9, **GND**.
- Outer column: **RX**, **TX**, DP, DM.

Only the four in bold are used. Check against the labels printed on your board.

### B5. Prepare the cable end

Cut each core to the length in the **Cut to** row of the table. Everything is measured from the jacket end, ±1 mm.

| | 5V (red) | GND (black) | RX (white) | TX (yellow) |
|---|---|---|---|---|
| Exact length, from the jacket end to the back of the board | 20 mm | 13 mm | 17.2 mm | 14.5 mm |
| Advised margin | +3 mm | +3 mm | +3 mm | +3 mm |
| **Cut to**, 2.5 mm bare end included | **26 mm** | **19 mm** | **23 mm** | **20 mm** |

Strip the jacket over **26 mm**.

1. Strip the jacket over the length given.
2. Cut each core to its length.
3. Strip 2.5 mm at the end of each core, twist the 7 strands, tin them lightly.

30 AWG is fragile: a nicked strand breaks at the first bend. Use the 30 AWG notch of the stripper, or cut the insulation all around with the knife without pressing, then pull it off.

<img src="../img/hallway-satellite/left_cable.png" width="760" alt="Cable end: 26 mm of jacket stripped, cores 19 to 26 mm">

<details>
<summary><b>Why these lengths</b></summary>

Each core has an **exact length**: its path in the case, from the jacket end to the back of the board, measured on the model (13 to 20 mm). That is what a perfect build would need. The **advised margin** comes on top: it lets you press the jacket into its seat once the radar is in place (step B10). The 2.5 mm of bare end is added last.

- With less than +1.5 mm of margin, the jacket no longer reaches its seat once the radar is in place.
- From +2 to +4 mm, the simulation of the cores (elastic wires, laid in the comb, body closed step by step) pinches no core. With the margin pushed up as in step B10, the cores touch nothing as you close. The +3 mm margin sits in the middle: cut to ±1 mm, it stays within that range.

</details>

### B6. Solder the cores

<img src="../img/common/ld2450_through_hole.png" width="760" alt="Core through its hole from the back, soldered on the antenna side, cut flush">

1. Push each core through its hole **from the back** (components side) until the insulation touches the board: red in 5V, black in GND, yellow in TX, white in RX.
2. Turn the board over. Solder on the antenna side with little solder: a small flat cone.
3. Cut the tails flush. Nothing may stick out more than 0.8 mm: the radome has a 1.0 mm recess in front of the board, no more.
4. Multimeter: no short between 5V and GND, and each core goes from its pad to the far end of the cable.

### B7. Pre-bend the cores

Bend the cores now, on the bench, to the shape they will have in the case. Copy the picture. Bend each core once, with the tweezers: 30 AWG strands break if you work them back and forth.

<img src="../img/hallway-satellite/left_soldered.png" width="760" alt="Cores leaving the back square, then curving to the jacket, on the GND side">

- Each core leaves the back of the board square for 1 to 2 mm, then makes a smooth curve to the jacket.
- The jacket runs along the board, about 5 mm behind its back, below the long edge nearest GND (the opposite edge to version A). It leaves past the end with the holes.
- No need to be precise: each pair is then laid into its slot of the comb (step B10).

### B8. Bench test

Recommended before closing anything. Do it if the WC box is already wired ([its guide](wc.md), version B):

1. Plug the WC XIAO into USB.
2. Flash [esphome/wc.yaml](../../esphome/wc.yaml).
3. Move in front of the radar: the LD2450 must see a target.

A silent radar is nearly always TX and RX swapped.

### B9. Radar into its frame

The radar goes in before the jacket: once the jacket is in its seat, the cores are too short for the radar to get past.

1. Hold the radar antennas against the radome, components toward you, **holes on the cable side**. The jacket hangs out of the open back.
2. Bring it in through the back, straight toward the radar face.
3. Slip the white connector end under the two small lips of the frame first.
4. Press the other end into the frame. The ribs on the long sides hold it.

<img src="../img/hallway-satellite/left_insert.png" width="760" alt="Radar going into its frame, jacket hanging out of the back">

### B10. Cable into its seat

Hold the body with its back toward you (the wall side is open). The cable seat is in the bottom corner, on the left seen from the front, so on the right when you look at the back. There you find, in order:

- a round groove, open toward the wall;
- a stop with a slot in it;
- the exit comb, a bar with two slots.

Everything is open on the wall side: the jacket and the cores go in sideways.

1. **The jacket in its groove.** Hold the jacket just behind its groove, jacket end against the stop. Press it into the groove from the wall side: it clips in. The four cores go into the slot of the stop.

<img src="../img/hallway-satellite/left_seat_in.png" width="760" alt="Radar in place, jacket pressed into its seat from the wall side">

2. **The cores in the comb.** Lay each pair into its slot, from the wall side:
   - RX and TX (white, yellow) in the slot nearest the stop;
   - 5V and GND (red, black) in the other.

   Each slot holds two cores one behind the other: the one to the lower pad at the bottom (TX, GND), the other on the wall side. Under the bar, the cores run along the floor from the stop to their slot.

<img src="../img/hallway-satellite/left_comb.png" width="760" alt="From the back: each pair laid into its slot of the comb, from the wall side">

3. **The margin, above the comb.**
   - Pull each core gently by its part above the bar, toward its holes. None may loop under the bar.
   - Push the margin up, in the channel of its column. Each core makes a soft loop above its holes, as in the picture.
   - Check that no core sticks out past the plane of the back by more than a few tenths of a millimetre: the plate pushes them back as you close.

<img src="../img/hallway-satellite/left_routed.png" width="760" alt="From the back: each pair in its slot, the margin in a soft loop above the holes">

4. **Hot glue dot** on the wall side, where the jacket meets the stop, above and below the slot, 2 mm across in all.
   - Keep it within the plane of the back. Wipe off what sticks out: the back sits flat on the wall.
   - Do not rest the nozzle on the plastic.
   - Let it cool for a minute.

<img src="../img/hallway-satellite/left_glue.png" width="760" alt="Glue dots on the wall side, where the jacket meets the stop">

<details>
<summary><b>Why these steps</b></summary>

- The jacket clips into the end wall, which pinches it by 0.2 mm. The slot of the stop does not let the jacket through: the jacket end is always at the same place, 3 mm past the end wall.
- A loop of core under the bar would get caught against the wall, behind the other cores. So the margin stays above, in the channel of its column. The soft loop of the picture is the computed shape.
- The glue dot bonds the jacket to the case: a pull on the cable stops there, never at the solder joints.

</details>

### B11. Fix the plate to the wall

<img src="../img/hallway-satellite/left_plate.png" width="760" alt="Plate on the wall, notch at the bottom left">

The notch of the plate goes at the bottom, on the cable side: the cable seat block of the body fits into it. The three fins are just above it.

Place the plate high enough for everything to clear the door frame:

- the bottom of the body will come 1.7 mm below the lower edge of the plate;
- the cable runs 1.1 mm above the bottom of the body.

Fix it with screws or with tape. It is the same plate either way. The next two pictures show the plate of version A; yours is its mirror image.

**With screws** (drilling; holds however often you take it apart)

<img src="../img/hallway-satellite/plate_screws.png" width="760" alt="Plate screwed to the wall">

1. Mark the two holes through the plate.
2. Drill and fit the wall plugs.
3. Screw in Ø 3 mm countersunk screws, heads flush with the plate.

**With double-sided tape** (no drilling)

<img src="../img/hallway-satellite/plate_tape.png" width="760" alt="Foam tape on the wall face of the plate, liner being peeled">

1. Clean the wall with isopropyl alcohol and let it dry. On a painted wall, try the tape somewhere hidden first: some paints come off with it.
2. Cut a piece of foam tape **1 mm thick at most** to the shape of the wall face of the plate, 1 mm in from the edges, clear of the notch and the screw holes.
3. Stick it on the plate, peel the liner, press the plate onto the wall for 30 s.
4. Wait before snapping the body on: VHB reaches about half its strength after 20 min and 90 % after 24 h.

Thicker tape holds the body off the wall: the jacket would no longer be pressed against it.

### B12. Close

Hold the body in front of the plate, back against the wall, cable along the wall. Push it straight toward the wall until it clicks (one ridge at the top, one at the bottom).

<img src="../img/hallway-satellite/left_closing.png" width="760" alt="Body pushed onto the plate">

Push straight, without forcing. If the body does not go home, a core is caught: take the body off and do step B10.3 again.

<img src="../img/hallway-satellite/left_fins.png" width="760" alt="Closed, plate hidden except its fins: each pair in its channel, from the bar to its holes">

<details>
<summary><b>How the plate guides the cores</b></summary>

The three fins of the plate come in behind the cores: each pair rises in its channel, between two fins, plate behind, back of the radar in front. On the cable side the fin is solid out to the end of the plate: no core can stray that way. The fin tips stop 0.9 mm from the back of the radar, a little more than a core: a core that ends up under a tip rides there without being pinched. The closing, simulated step by step, catches no core.

</details>

Then fix the cable along the wall or the door frame every 20 to 30 cm.

### B13. ESPHome

Ready-to-flash file, first flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md). To get help from an AI: [ai-setup.md](ai-setup.md).

The satellite is read by the XIAO of the WC box: [esphome/wc.yaml](../../esphome/wc.yaml), lines marked `satellite version only`.

```yaml
uart:
  - id: uart_ld2450
    rx_pin: GPIO44     # D7 <- LD2450 TX (yellow)
    tx_pin: GPIO7      # D8 -> LD2450 RX (white)
    baud_rate: 256000
    parity: NONE
    stop_bits: 1

ld2450:
  uart_id: uart_ld2450

sensor:
  - platform: ld2450
    target_count:
      name: Hallway entrance target count
    target_1:
      x:
        name: Hallway entrance target 1 X
      y:
        name: Hallway entrance target 1 Y
```

- **Sign of X.** In B the radar is turned half a turn in its plane: the same person gives an X of the opposite sign to version A. Y (distance) does not change. If your floor plan in Home Assistant shows the targets on the wrong side, add the line `filters: [multiply: -1]` under each `x`.
- The `ld2450` platform gives presence, the number of targets and the X / Y of each target (in mm, from the radar): what a floor plan card in Home Assistant needs. The full example declares all three targets.
- Keep the logger on USB (`hardware_uart: USB_SERIAL_JTAG`): GPIO44 is the satellite's RX.
- Cable longer than 3 m: measure the voltage at the radar while it runs. If it restarts or drops out, shorten the cable or use thicker cores.
- 256000 baud works over 2 to 3 m of unshielded cable. If the targets drop out on a longer run, lower the radar's baud rate (the `baud_rate` select of the `ld2450` platform). Then set the `uart` block to match and reinstall.
- Turn the radar's Bluetooth off once everything works (switch in the example): its default password is public.

<details>
<summary><b>Voltage drop and range</b></summary>

- The LD2450 draws about 120 mA (a supply of at least 200 mA is asked for). 30 AWG is about 0.34 Ω per metre per core: the drop, out and back, is about 0.08 V per metre of cable, so 0.25 V over 3 m and 0.4 V over 5 m.
- On a door frame at about 2.1 m, the axis hits the floor at about 8 m; the beam (±35° vertically) sees the floor from about 1.8 m, and the LD2450 tracks up to 6 m.

</details>

### B14. Taking it apart

1. Slide a small flat screwdriver into the slot at the bottom of the back, between the body and the plate, on the side away from the cable.
2. Lever the body off. The plate stays on the wall.

If the plate is taped, hold it with your other hand: the lever pulls on the tape.

---

## Changing the model

The sources are in [`enclosures/hallway-satellite/src`](../../enclosures/hallway-satellite/src) (CadQuery 2.x). The parameters are at the top of `gen.py`.

<details>
<summary><b>Parameters and commands</b></summary>

| Parameter | Default | Role |
|---|---|---|
| `side` | droite | `droite`: cable on the right (A); `gauche`: on the left (B) |
| `tilt` | 15 | radar face tilted down, degrees |
| `open_window` | False | radar bare instead of behind the 0.8 mm radome |
| `cable_d` | 2.5 | cable diameter (mm) |
| `squeeze` | 0.2 | how much the end wall pinches the jacket |
| `seat_clr` | 0.1 | round seat around the jacket (radius + 0.1) |
| `jacket_in` | 3.0 | jacket length in the seat, past the end wall |
| `stop_t` / `core_slot` | 1.0 / 1.9 | stop at the end of the seat: thickness, slot for the cores |
| `seat_floor` / `seat_front` / `seat_top` | 1.0 / 1.1 / 1.0 | plastic under, in front of and over the seat |
| `core_gap` | 5.0 | plate notch past the stop, where the cores come out |
| `notch_up` | 0.3 | notch of the plate: height above the cable seat block (the fins start there) |
| `notch_lead` | 1.0 | 45° chamfer on the top edge of the notch, over each slot of the comb |
| `guides` | True | exit comb of the body and fins of the plate (False: none) |
| `comb_z0` / `comb_z1` / `comb_slot` / `comb_y1` | 3.3 / 4.4 / 0.85 / 3.4 | comb: bottom and top of the bar, slot width, slot bottom from the wall |
| `fin_w` / `fin_gap` / `fin_top` | 1.0 / 0.9 / 0.35 | fins: thickness, gap from their tips to the back of the radar (more than a core), gap under the top |
| `fin_end_fill` | True | fin on the cable side filled out to the end of the plate: no room beyond it for a core to get caught |
| `screws_x` | (-7, 15) | screw positions along the plate (version A) |

```
python export.py <out dir>                                               # STL + STEP of both versions
python check.py <HLK-LD2450.step> <scratch dir>                          # fit checks (radar 3D model not included)
python ../../../tools/guide/build_hallway_satellite.py <scenes dir>      # guide scenes + core lengths (wires.json)
python ../../../tools/guide/sim_hallway_satellite.py <dir> droite seat 0.5 1 2 open    # margin to seat the jacket (or gauche)
python ../../../tools/guide/sim_hallway_satellite.py <dir> droite above 2 3 4          # closing, margin above the comb
python ../../../tools/guide/pinch_hallway_satellite.py <dir> droite <dir>/above_shapes_droite_2_3_4.json  # cores pinched once closed
```

The cable end lengths come from `wires.json`: if you change the model, rebuild the scenes and take the new lengths. The core margin is `MARGIN` (3 mm), at the top of `tools/guide/build_hallway_satellite.py`.

</details>

<details>
<summary><b>Checks and simulations</b></summary>

Checks passed on both versions, with radome and open window, radar modelled without its header:

- no interference between body, plate, radar and cable;
- the end wall pinches the jacket, the jacket stops on the stop and does not rub in its seat;
- radar 0.55 mm from the plate;
- its way in (straight through the back, then into its frame) passes 0.46 mm from the seat block, 0.35 mm over the comb and 0.33 mm under the top;
- comb 1.4 mm from the radar in place and 0.33 mm from the plate;
- fins 0.9 mm from the back of the radar, 0.6 mm from the solder joints and 0.35 mm under the top;
- the glue dot does not touch the plate and stays within the plane of the back;
- closed meshes, one part each;
- no overhang beyond 45° apart from the snap grooves (0.4 mm), the steps of the radar lips and the 0.6 mm chamfer along the bottom of the radar face, on the bed;
- nothing starts in mid-air, on the body or on the plate.

Cores simulated as elastic wires ([`tools/guide/rod.py`](../../tools/guide/rod.py)): fixed length, ends held where they leave the stop and in their hole, contacts with the body, the radar, the plate, the wall and between cores.

- Seating the jacket: radar in its frame, jacket held 2.6 mm behind its seat then pressed in step by step; it needs at least +2 mm (A) or +1.5 mm (B) of margin.
- Closing: cores laid in the comb, plate and wall coming on in 0.25 mm steps (a step where a core resists is redone in four).
- Margins of +2, +3 and +4 mm, both versions, 42 closings.
- Margin pushed up, as in the guide: no contact (a 0.05 mm brush at +4 mm), tightest bend 0.9 mm radius.
- Margin left toward the wall or down, or 0.5 mm forgotten under the bar: the plate pushes cores aside on its way.
- The whole margin gone sideways: cores leave their channel and pass under a fin tip.
- In every case, no core is pinched once closed: nowhere do two parts leave it less than its diameter ([`tools/guide/pinch_hallway_satellite.py`](../../tools/guide/pinch_hallway_satellite.py)).

Every picture is checked: no object drawn inside another. From the seating of the jacket on, the cores drawn are those of the +3 mm simulation, margin pushed up.

</details>
