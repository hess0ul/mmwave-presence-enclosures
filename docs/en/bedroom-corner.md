# Bedroom corner satellite (HLK-LD2410C)

[Français](../fr/bedroom-corner.md) · [Back to the home page](../../README.md)

A HLK-LD2410C radar on its own, in a top corner of the room, against two walls and the ceiling. A 4-core 2.5 mm cable links it to an ESP elsewhere:

- an S2 mini near a socket;
- or the [hallway-end box](hallway-end.md#b--with-a-bedroom-satellite) (version B), for a room behind the hallway end.

The case is a small corner cap. The radar looks down the room diagonal, 35° below the horizontal. Its ±60° cone covers the whole room.

<img src="../img/bedroom-corner/left_installed.png" width="760" alt="Satellite in the corner of the ceiling, cable running left">

| Along each wall, at the ceiling | Down the corner | Radar face to the corner |
|---|---|---|
| 29.6 mm | 20.2 mm | 25.5 mm |

The two edges against the ceiling are rounded (3 mm radius): the case sits flat even if paint has rounded the corner.

## At a glance

| Level | Build time | Indicative budget | Skills |
|---|---|---|---|
| intermediate | ~1 h 30, printing aside | 3 to 5 € for the radar, plus the 4-core cable and an ESP near a socket (S2 mini, ~4 €) | remove a header, solder 30 AWG wire into holes, put down a dot of hot glue |

Never soldered? [Getting started](basics.md) · Printing: [printing guide](printing.md) · Flashing and calibrating: [firmware and calibration](esphome.md)

## Pick your version now

The cable can leave the case in three directions. Choose before printing: the body **and** the ceiling plate are different for each version.

| A · cable to the left | B · cable to the right | C · cable down the corner |
|---|---|---|
| <img src="../img/bedroom-corner/left_installed.png" width="250"> | <img src="../img/bedroom-corner/right_installed.png" width="250"> | <img src="../img/bedroom-corner/down_installed.png" width="250"> |
| along the left wall / ceiling edge | along the right wall / ceiling edge | along the vertical edge between the two walls |
| `stl/left/` | `stl/right/` | `stl/down/` |

Left and right are seen from the room, facing the corner.

Each version is a complete guide: go to yours and follow it to the end.

- [A · cable to the left](#a--cable-to-the-left)
- [B · cable to the right](#b--cable-to-the-right)
- [C · cable down the corner](#c--cable-down-the-corner)
- [Changing the model](#changing-the-model) (all three)

---

## A · cable to the left

1. [Parts and tools](#a1-parts-and-tools)
2. [Print](#a2-print)
3. [Remove the header](#a3-remove-the-header)
4. [Find the pads](#a4-find-the-pads)
5. [Prepare the cable end](#a5-prepare-the-cable-end)
6. [Solder the cores](#a6-solder-the-cores)
7. [Pre-bend the cores](#a7-pre-bend-the-cores)
8. [Bench test](#a8-bench-test)
9. [Fit the cable and the radar in the body](#a9-fit-the-cable-and-the-radar-in-the-body)
10. [Fix the ceiling plate](#a10-fix-the-ceiling-plate)
11. [Close](#a11-close)
12. [ESPHome and calibration](#a12-esphome-and-calibration)
13. [Taking it apart](#a13-taking-it-apart)

### A1. Parts and tools

<img src="../img/bedroom-corner/parts.png" width="760" alt="Body, ceiling plate, LD2410C, cable and two screws">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body | `stl/left/body.stl` |
| 1 | Ceiling plate | `stl/left/ceiling-plate.stl` |
| 1 | HLK-LD2410C | 22 × 16 mm, 5 V, UART 256000 baud |
| 1 | UL2464 cable, 4 × 30 AWG, Ø 2.5 mm overall | long enough to reach the ESP; cores of 7 × 0.10 mm tinned strands, about 0.65 mm over insulation |
| 2 | Countersunk screws Ø 3 mm, ~16 mm, with plugs suited to your ceiling | or, without drilling: double-sided foam tape, 1 mm thick at most (3M VHB type) |
| | Hot glue | one dot inside the case, to lock the jacket |
| | Cable clips or glue dots | to hold the cable along the edge |

Tools: soldering iron with a fine tip, hot glue gun (low temperature if possible), solder, desoldering wick or pump, flush cutters, wire stripper that goes down to 30 AWG, sharp knife for the jacket, ruler, tweezers, multimeter, small flat screwdriver, drill if you screw the plate, isopropyl alcohol if you stick it.

Measure your cable with calipers first: the case is drawn for 2.5 mm. For another diameter, see [Changing the model](#changing-the-model).

<details>
<summary><b>Why the diameter matters</b></summary>

The jacket goes in with 0.2 mm of play. Its channel is set 0.6 mm in from the wall faces, so the cable never sticks out of the case outline.

</details>

Colours used in this guide:

| Core | Pad on the LD2410C | Goes to on the ESP |
|---|---|---|
| red | VCC | 5V |
| black | GND | GND |
| yellow | TX | a free RX pin |
| white | RX | a free TX pin |

If your cable has other colours, write your own table now and keep it for the ESP side.

### A2. Print

<img src="../img/bedroom-corner/print.png" width="760" alt="Body radar face down, plate ceiling face down">

- **Body**: the STL is already oriented, radar face flat on the bed. The faces against the walls lean 35°: no supports.
- **Ceiling plate**: ceiling face on the bed (as exported).
- **Material**: plain PLA or PETG. No silk, metallic or carbon-filled filament: they attenuate the radar.
- **Settings**: 0.2 mm layers, 3 perimeters. The 0.8 mm radome in front of the antennas must come out solid, without gaps.
- `body_open-window.stl` leaves the antennas bare. Use it only if detection is poor with the normal body.

### A3. Remove the header

<img src="../img/common/ld2410c_desolder.png" width="760" alt="5-pin header lifted off the board">

The 5-pin header is too tall for the case: the cable is soldered straight into the holes.

1. Cut the black plastic strip with flush cutters, between the pins, and pull it off.
2. Heat each pin and pull it out with tweezers, one at a time.
3. Clear the five holes with wick or a pump. Each hole must be open: the 0.3 mm conductor of a 30 AWG core must go through easily.

### A4. Find the pads

<img src="../img/common/ld2410c_pads.png" width="760" alt="Back of the LD2410C: TX, RX, OUT, GND, VCC from left to right">

Back of the board (components side) up, pad row toward you: **TX** (square pad), **RX**, **OUT**, **GND**, **VCC**, from left to right. Check against the labels printed on your board.

OUT is not used: four wires are enough.

<details>
<summary><b>What OUT is for</b></summary>

It is a logic output that goes high when someone is there, for setups without a serial link. ESPHome reads presence, distances and settings over TX / RX.

</details>

### A5. Prepare the cable end

Lengths are measured from the end of the jacket. Tolerance ±1 mm.

1. Strip the jacket over the length in the table.
2. Cut each core to its length.
3. Strip 2.5 mm of insulation at the end of each core, twist the 7 strands, tin them lightly.

30 AWG is fragile: a nicked strand breaks at the first bend. Use the 30 AWG notch of the stripper, or cut the insulation all around with the knife without pressing, then pull it off.

<img src="../img/bedroom-corner/left_cable.png" width="760" alt="Cable end">

| Strip the jacket | TX (yellow) | RX (white) | GND (black) | VCC (red) |
|---|---|---|---|---|
| 33 mm | 21 mm | 24 mm | 30 mm | 33 mm |

<details>
<summary><b>Why these lengths</b></summary>

They come from the routed path of each core inside the case, plus 3 mm of slack and 2.5 mm of bare end.

</details>

### A6. Solder the cores

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Core through its hole from the back, soldered on the antenna side, cut flush">

1. Push each core through its hole **from the back** (components side) until the insulation touches the board. Follow the table of step A1: yellow in TX, white in RX, black in GND, red in VCC, OUT stays empty.
2. Turn the board over. Solder on the antenna side with little solder: a small flat cone.
3. Cut the tails flush. Nothing may stick out more than 1 mm.
4. Multimeter: VCC and GND are side by side, check there is **no short** between them. Check each core end to end, from its pad to the far end of the cable.

<details>
<summary><b>Why cut flush</b></summary>

The radome has a 1.1 mm recess in front of the pad row, no more.

</details>

### A7. Pre-bend the cores

Bend the cores now, on the bench, as in the picture:

- square to the back of the board for about 2 mm;
- then toward the jacket.

Bend each core once, with the tweezers: 30 AWG strands break if you work them back and forth.

<img src="../img/bedroom-corner/left_soldered.png" width="760" alt="Cores bent toward TX side">

The cores run as a flat ribbon along the pad row, toward the **TX** end, where the jacket starts.

### A8. Bench test

Recommended before closing anything.

1. Connect the far end of the cable to your ESP with the table of step A1: TX of the radar to an RX pin of the ESP, RX to a TX pin.
2. Flash the [ESPHome configuration](#a12-esphome-and-calibration).
3. Move in front of the radar: it must report a presence.

A radar that stays silent almost always means TX and RX are swapped.

### A9. Fit the cable and the radar in the body

Hold the body open side up. The pictures of the whole body are taken from above, from the corner side, as you hold it: **left and right are swapped** compared with the room view.

Four moves, in this order:

1. **Cable** in its seat, open on the wall side.
   - Keep the radar just above its frame.
   - Lay the jacket and the cores in from that side, the four cores into the slot of the stop (first picture).
   - Slide the jacket along its seat until it butts against the stop (second picture).
2. **Hot glue dot**, 2 mm across, where the jacket meets the stop, on the open side of the seat.
   - Keep it inside the back faces of the case and wipe off what sticks out past them: they go flat against the walls.
   - Low-temperature glue gun if you have one. Do not rest the nozzle on the plastic.
   - Let it cool for a minute.
3. **Radar** in its frame: antennas against the radome, components toward you, **pad row on the cable side**.
   - Slide the board down the radar face into its frame (arrows).
   - One short side of the frame has two small lips: put that end of the board under them first, then press the other end down.
4. **Cores into the comb.** Just past the stop, a bar under the top edge has four slots.
   - Push each core into its own from above, in pad order.
   - The core of the pad nearest the cable goes into the slot nearest the stop.
   - Each core sits at the bottom of its slot.

<details>
<summary><b>How the cable is held</b></summary>

The cores are already soldered to the radar, so they could not be threaded through a closed hole. The seat (a round groove that hugs the jacket) and the slot of the stop are both open on the wall side for that. The body rises up to the ceiling there to hold the seat.

The jacket slides freely: the glue dot is what holds it. The slot lets the four cores through and nothing else. The jacket always ends at the same place, 5 mm past the end wall, and the cores get 3 mm of free room past the stop to bend.

The glue dot ties the jacket to the case: a pull on the cable stops there, never at the solder joints.

The ribs along the long sides of the frame hold the board. The plate closes the slots of the comb.

</details>

The seat runs along the top of the cut tip on the left (seen from the room), against the wall and the ceiling. Lay the jacket and the cores in from the wall side, through the end wall, and slide it in until it stops. First picture seen from the wall side, the next two from the room corner.

<img src="../img/bedroom-corner/left_seat_in.png" width="760" alt="Jacket and soldered cores laid in from the wall side, cores into the slot of the stop">

<img src="../img/bedroom-corner/left_seat.png" width="760" alt="Jacket sliding along its seat toward the stop">

<img src="../img/bedroom-corner/left_glue.png" width="760" alt="Glue dot where the jacket meets the stop">

<img src="../img/bedroom-corner/left_insert.png" width="760" alt="Radar sliding into its frame">

Pad row at the top of the frame, toward the ceiling.

<img src="../img/bedroom-corner/left_routed.png" width="760" alt="Cores routed">

<img src="../img/bedroom-corner/left_comb.png" width="760" alt="Each core in its slot of the comb, TX next to the stop">

In the comb, from the stop inward: TX, RX, GND, VCC. From there each core runs straight to its pad, as a ribbon under the ceiling plane. Nothing may rise above the top edge of the body.

### A10. Fix the ceiling plate

Hold the plate in the corner, pressed against both walls: it locates itself. Check that its cutout is on the cable side.

<img src="../img/bedroom-corner/left_plate.png" width="760" alt="Plate in the corner, cutout on the left">

The cutout is in the plate's left corner.

<details>
<summary><b>What the cutout is for</b></summary>

The raised part of the body that holds the cable fits into it.

</details>

Then fix it, with screws or with tape. Same plate in both cases.

**With screws** (drilling; holds through any number of removals)

<img src="../img/bedroom-corner/plate_screws.png" width="760" alt="Plate screwed to the ceiling">

1. Mark the two holes through the plate.
2. Drill and put in the plugs.
3. Screw with Ø 3 mm countersunk screws, heads flush with the plate.

**With double-sided tape** (no drilling)

<img src="../img/bedroom-corner/plate_tape.png" width="760" alt="Foam tape on the ceiling face of the plate, liner being peeled">

1. Clean the ceiling and the two walls in the corner with isopropyl alcohol, let dry. On a painted ceiling, try the tape on a hidden spot first: some paints peel off with it.
2. Cut a piece of foam tape **no thicker than 1 mm** (3M VHB type, or removable mounting strips) to the shape of the plate's ceiling face, 1 mm inside the edges, clear of the cutout and of the screw holes.
3. Stick it on the plate, peel the liner, press the plate into the corner for 30 s.
4. Wait before clipping the body on: VHB reaches about half its strength after 20 min and 90 % after 24 h.

<details>
<summary><b>Why thin tape</b></summary>

Thicker tape lowers the plate and the body with it: the cable would no longer lie flat in the corner.

</details>

### A11. Close

1. Hold the body under the plate, its two back faces against the walls.
2. Push it straight up until it clicks on the two skirts of the plate.

Push straight, without forcing. If the body does not go up to the click, a core is under a fin: bring the body down and set that core straight above its pad again.

<details>
<summary><b>What happens on closing</b></summary>

Under the plate, five fins come down between the four cores just above the pads, and the plate closes the slots of the comb.

</details>

<img src="../img/bedroom-corner/left_closing.png" width="760" alt="Body pushed up onto the plate">

<img src="../img/bedroom-corner/left_fins.png" width="760" alt="Closed, plate hidden except its fins: the fins between the cores, above the pads">

On its way up, the cable, held by the body, settles in the corner between the left wall and the ceiling. Then fix it along that edge every 20 to 30 cm.

### A12. ESPHome and calibration

- With an S2 mini: ready-to-flash file [`esphome/bedroom-s2.yaml`](../../esphome/bedroom-s2.yaml), radar on GPIO18 / GPIO16.
- With the hallway-end box instead: its [`esphome/hallway-end.yaml`](../../esphome/hallway-end.yaml) already has the satellite blocks (D0 / D1). See the guide [hallway end, version B](hallway-end.md#b--with-a-bedroom-satellite).
- First flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md).
- To get help from an AI: [ai-setup.md](ai-setup.md).

On the ESP, one UART per radar.

```yaml
uart:
  id: uart_bedroom
  rx_pin: GPIOXX        # <- TX of the LD2410C (yellow)
  tx_pin: GPIOYY        # -> RX of the LD2410C (white)
  baud_rate: 256000
  parity: NONE
  stop_bits: 1

ld2410:
  uart_id: uart_bedroom

binary_sensor:
  - platform: ld2410
    has_target:
      name: Bedroom presence
    has_moving_target:
      name: Bedroom moving target
    has_still_target:
      name: Bedroom still target

sensor:
  - platform: ld2410
    detection_distance:
      name: Bedroom detection distance

switch:
  - platform: ld2410
    engineering_mode:
      name: Bedroom engineering mode
    bluetooth:
      name: Bedroom radar bluetooth
```

- If you can, take the corner nearest the bed.
- Calibrate with the room empty, before tuning the timeout: with the gate thresholds (`g0` to `g8`, `move_threshold` and `still_threshold`, 0.75 m per gate) or with the HLKRadarTool app over Bluetooth.
- When the calibration is done, turn the radar's Bluetooth off (switch above): its default password is public.

<details>
<summary><b>UART, long cable and radar range</b></summary>

- A XIAO ESP32-S3 has three UARTs, an S2 mini two (the logger stays on USB in both cases).
- 30 AWG is about 0.34 Ω per metre and per core. The LD2410C draws about 80 mA: over 3 m of cable the drop is about 0.15 V (both ways), fine on 5 V. Beyond 5 m, measure the voltage at the radar or take a thicker cable.
- 256000 baud works over 2 to 3 m of unshielded cable. If the radar drops out on a longer run, lower its rate (the `baud_rate` select of the `ld2410` platform), then the `uart` block to match, and reinstall.
- The axis hits the floor about 3.5 m from the corner for a 2.5 m ceiling. The LD2410C sees movement up to 6 m, a still person better within 4 m.
- The cone also catches the nearby walls and ceiling: that is why you calibrate with the room empty.

</details>

### A13. Taking it apart

1. Push a small flat screwdriver into the slot in the middle of the top edge of the radar face, against the plate.
2. Pull the body down. The plate stays on the ceiling.

If the plate is taped, hold it with your other hand while you pull: the pry pulls on the tape.

---

## B · cable to the right

1. [Parts and tools](#b1-parts-and-tools)
2. [Print](#b2-print)
3. [Remove the header](#b3-remove-the-header)
4. [Find the pads](#b4-find-the-pads)
5. [Prepare the cable end](#b5-prepare-the-cable-end)
6. [Solder the cores](#b6-solder-the-cores)
7. [Pre-bend the cores](#b7-pre-bend-the-cores)
8. [Bench test](#b8-bench-test)
9. [Fit the cable and the radar in the body](#b9-fit-the-cable-and-the-radar-in-the-body)
10. [Fix the ceiling plate](#b10-fix-the-ceiling-plate)
11. [Close](#b11-close)
12. [ESPHome and calibration](#b12-esphome-and-calibration)
13. [Taking it apart](#b13-taking-it-apart)

### B1. Parts and tools

<img src="../img/bedroom-corner/parts.png" width="760" alt="Body, ceiling plate, LD2410C, cable and two screws">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body | `stl/right/body.stl` |
| 1 | Ceiling plate | `stl/right/ceiling-plate.stl` |
| 1 | HLK-LD2410C | 22 × 16 mm, 5 V, UART 256000 baud |
| 1 | UL2464 cable, 4 × 30 AWG, Ø 2.5 mm overall | long enough to reach the ESP; cores of 7 × 0.10 mm tinned strands, about 0.65 mm over insulation |
| 2 | Countersunk screws Ø 3 mm, ~16 mm, with plugs suited to your ceiling | or, without drilling: double-sided foam tape, 1 mm thick at most (3M VHB type) |
| | Hot glue | one dot inside the case, to lock the jacket |
| | Cable clips or glue dots | to hold the cable along the edge |

Tools: soldering iron with a fine tip, hot glue gun (low temperature if possible), solder, desoldering wick or pump, flush cutters, wire stripper that goes down to 30 AWG, sharp knife for the jacket, ruler, tweezers, multimeter, small flat screwdriver, drill if you screw the plate, isopropyl alcohol if you stick it.

Measure your cable with calipers first: the case is drawn for 2.5 mm. For another diameter, see [Changing the model](#changing-the-model).

<details>
<summary><b>Why the diameter matters</b></summary>

The jacket goes in with 0.2 mm of play. Its channel is set 0.6 mm in from the wall faces, so the cable never sticks out of the case outline.

</details>

Colours used in this guide:

| Core | Pad on the LD2410C | Goes to on the ESP |
|---|---|---|
| red | VCC | 5V |
| black | GND | GND |
| yellow | TX | a free RX pin |
| white | RX | a free TX pin |

If your cable has other colours, write your own table now and keep it for the ESP side.

### B2. Print

<img src="../img/bedroom-corner/print.png" width="760" alt="Body radar face down, plate ceiling face down">

- **Body**: the STL is already oriented, radar face flat on the bed. The faces against the walls lean 35°: no supports.
- **Ceiling plate**: ceiling face on the bed (as exported).
- **Material**: plain PLA or PETG. No silk, metallic or carbon-filled filament: they attenuate the radar.
- **Settings**: 0.2 mm layers, 3 perimeters. The 0.8 mm radome in front of the antennas must come out solid, without gaps.
- `body_open-window.stl` leaves the antennas bare. Use it only if detection is poor with the normal body.

### B3. Remove the header

<img src="../img/common/ld2410c_desolder.png" width="760" alt="5-pin header lifted off the board">

The 5-pin header is too tall for the case: the cable is soldered straight into the holes.

1. Cut the black plastic strip with flush cutters, between the pins, and pull it off.
2. Heat each pin and pull it out with tweezers, one at a time.
3. Clear the five holes with wick or a pump. Each hole must be open: the 0.3 mm conductor of a 30 AWG core must go through easily.

### B4. Find the pads

<img src="../img/common/ld2410c_pads.png" width="760" alt="Back of the LD2410C: TX, RX, OUT, GND, VCC from left to right">

Back of the board (components side) up, pad row toward you: **TX** (square pad), **RX**, **OUT**, **GND**, **VCC**, from left to right. Check against the labels printed on your board.

OUT is not used: four wires are enough.

<details>
<summary><b>What OUT is for</b></summary>

It is a logic output that goes high when someone is there, for setups without a serial link. ESPHome reads presence, distances and settings over TX / RX.

</details>

### B5. Prepare the cable end

Lengths are measured from the end of the jacket. Tolerance ±1 mm.

1. Strip the jacket over the length in the table.
2. Cut each core to its length.
3. Strip 2.5 mm of insulation at the end of each core, twist the 7 strands, tin them lightly.

30 AWG is fragile: a nicked strand breaks at the first bend. Use the 30 AWG notch of the stripper, or cut the insulation all around with the knife without pressing, then pull it off.

<img src="../img/bedroom-corner/right_cable.png" width="760" alt="Cable end">

| Strip the jacket | VCC (red) | GND (black) | RX (white) | TX (yellow) |
|---|---|---|---|---|
| 33 mm | 21 mm | 24 mm | 30 mm | 33 mm |

<details>
<summary><b>Why these lengths</b></summary>

They come from the routed path of each core inside the case, plus 3 mm of slack and 2.5 mm of bare end.

</details>

### B6. Solder the cores

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Core through its hole from the back, soldered on the antenna side, cut flush">

1. Push each core through its hole **from the back** (components side) until the insulation touches the board. Follow the table of step B1: yellow in TX, white in RX, black in GND, red in VCC, OUT stays empty.
2. Turn the board over. Solder on the antenna side with little solder: a small flat cone.
3. Cut the tails flush. Nothing may stick out more than 1 mm.
4. Multimeter: VCC and GND are side by side, check there is **no short** between them. Check each core end to end, from its pad to the far end of the cable.

<details>
<summary><b>Why cut flush</b></summary>

The radome has a 1.1 mm recess in front of the pad row, no more.

</details>

### B7. Pre-bend the cores

Bend the cores now, on the bench, as in the picture:

- square to the back of the board for about 2 mm;
- then toward the jacket.

Bend each core once, with the tweezers: 30 AWG strands break if you work them back and forth.

<img src="../img/bedroom-corner/right_soldered.png" width="760" alt="Cores bent toward VCC side">

The cores run as a flat ribbon along the pad row, toward the **VCC** end, where the jacket starts.

### B8. Bench test

Recommended before closing anything.

1. Connect the far end of the cable to your ESP with the table of step B1: TX of the radar to an RX pin of the ESP, RX to a TX pin.
2. Flash the [ESPHome configuration](#b12-esphome-and-calibration).
3. Move in front of the radar: it must report a presence.

A radar that stays silent almost always means TX and RX are swapped.

### B9. Fit the cable and the radar in the body

Hold the body open side up. The pictures of the whole body are taken from above, from the corner side, as you hold it: **left and right are swapped** compared with the room view.

Four moves, in this order:

1. **Cable** in its seat, open on the wall side.
   - Keep the radar just above its frame.
   - Lay the jacket and the cores in from that side, the four cores into the slot of the stop (first picture).
   - Slide the jacket along its seat until it butts against the stop (second picture).
2. **Hot glue dot**, 2 mm across, where the jacket meets the stop, on the open side of the seat.
   - Keep it inside the back faces of the case and wipe off what sticks out past them: they go flat against the walls.
   - Low-temperature glue gun if you have one. Do not rest the nozzle on the plastic.
   - Let it cool for a minute.
3. **Radar** in its frame: antennas against the radome, components toward you, **pad row on the cable side**.
   - Slide the board down the radar face into its frame (arrows).
   - One short side of the frame has two small lips: put that end of the board under them first, then press the other end down.
4. **Cores into the comb.** Just past the stop, a bar under the top edge has four slots.
   - Push each core into its own from above, in pad order.
   - The core of the pad nearest the cable goes into the slot nearest the stop.
   - Each core sits at the bottom of its slot.

<details>
<summary><b>How the cable is held</b></summary>

The cores are already soldered to the radar, so they could not be threaded through a closed hole. The seat (a round groove that hugs the jacket) and the slot of the stop are both open on the wall side for that. The body rises up to the ceiling there to hold the seat.

The jacket slides freely: the glue dot is what holds it. The slot lets the four cores through and nothing else. The jacket always ends at the same place, 5 mm past the end wall, and the cores get 3 mm of free room past the stop to bend.

The glue dot ties the jacket to the case: a pull on the cable stops there, never at the solder joints.

The ribs along the long sides of the frame hold the board. The plate closes the slots of the comb.

</details>

The seat runs along the top of the cut tip on the right (seen from the room), against the wall and the ceiling. Lay the jacket and the cores in from the wall side, through the end wall, and slide it in until it stops. First picture seen from the wall side, the next two from the room corner.

<img src="../img/bedroom-corner/right_seat_in.png" width="760" alt="Jacket and soldered cores laid in from the wall side, cores into the slot of the stop">

<img src="../img/bedroom-corner/right_seat.png" width="760" alt="Jacket sliding along its seat toward the stop">

<img src="../img/bedroom-corner/right_glue.png" width="760" alt="Glue dot where the jacket meets the stop">

<img src="../img/bedroom-corner/right_insert.png" width="760" alt="Radar sliding into its frame">

Pad row at the top of the frame, toward the ceiling.

<img src="../img/bedroom-corner/right_routed.png" width="760" alt="Cores routed">

<img src="../img/bedroom-corner/right_comb.png" width="760" alt="Each core in its slot of the comb, VCC next to the stop">

In the comb, from the stop inward: VCC, GND, RX, TX. From there each core runs straight to its pad, as a ribbon under the ceiling plane. Nothing may rise above the top edge of the body.

### B10. Fix the ceiling plate

Hold the plate in the corner, pressed against both walls: it locates itself. Check that its cutout is on the cable side.

<img src="../img/bedroom-corner/right_plate.png" width="760" alt="Plate in the corner, cutout on the right">

The cutout is in the plate's right corner.

<details>
<summary><b>What the cutout is for</b></summary>

The raised part of the body that holds the cable fits into it.

</details>

Then fix it, with screws or with tape. Same plate in both cases.

**With screws** (drilling; holds through any number of removals)

<img src="../img/bedroom-corner/plate_screws.png" width="760" alt="Plate screwed to the ceiling">

1. Mark the two holes through the plate.
2. Drill and put in the plugs.
3. Screw with Ø 3 mm countersunk screws, heads flush with the plate.

**With double-sided tape** (no drilling)

<img src="../img/bedroom-corner/plate_tape.png" width="760" alt="Foam tape on the ceiling face of the plate, liner being peeled">

1. Clean the ceiling and the two walls in the corner with isopropyl alcohol, let dry. On a painted ceiling, try the tape on a hidden spot first: some paints peel off with it.
2. Cut a piece of foam tape **no thicker than 1 mm** (3M VHB type, or removable mounting strips) to the shape of the plate's ceiling face, 1 mm inside the edges, clear of the cutout and of the screw holes.
3. Stick it on the plate, peel the liner, press the plate into the corner for 30 s.
4. Wait before clipping the body on: VHB reaches about half its strength after 20 min and 90 % after 24 h.

<details>
<summary><b>Why thin tape</b></summary>

Thicker tape lowers the plate and the body with it: the cable would no longer lie flat in the corner.

</details>

### B11. Close

1. Hold the body under the plate, its two back faces against the walls.
2. Push it straight up until it clicks on the two skirts of the plate.

Push straight, without forcing. If the body does not go up to the click, a core is under a fin: bring the body down and set that core straight above its pad again.

<details>
<summary><b>What happens on closing</b></summary>

Under the plate, five fins come down between the four cores just above the pads, and the plate closes the slots of the comb.

</details>

<img src="../img/bedroom-corner/right_closing.png" width="760" alt="Body pushed up onto the plate">

<img src="../img/bedroom-corner/right_fins.png" width="760" alt="Closed, plate hidden except its fins: the fins between the cores, above the pads">

On its way up, the cable, held by the body, settles in the corner between the right wall and the ceiling. Then fix it along that edge every 20 to 30 cm.

### B12. ESPHome and calibration

- With an S2 mini: ready-to-flash file [`esphome/bedroom-s2.yaml`](../../esphome/bedroom-s2.yaml), radar on GPIO18 / GPIO16.
- With the hallway-end box instead: its [`esphome/hallway-end.yaml`](../../esphome/hallway-end.yaml) already has the satellite blocks (D0 / D1). See the guide [hallway end, version B](hallway-end.md#b--with-a-bedroom-satellite).
- First flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md).
- To get help from an AI: [ai-setup.md](ai-setup.md).

On the ESP, one UART per radar.

```yaml
uart:
  id: uart_bedroom
  rx_pin: GPIOXX        # <- TX of the LD2410C (yellow)
  tx_pin: GPIOYY        # -> RX of the LD2410C (white)
  baud_rate: 256000
  parity: NONE
  stop_bits: 1

ld2410:
  uart_id: uart_bedroom

binary_sensor:
  - platform: ld2410
    has_target:
      name: Bedroom presence
    has_moving_target:
      name: Bedroom moving target
    has_still_target:
      name: Bedroom still target

sensor:
  - platform: ld2410
    detection_distance:
      name: Bedroom detection distance

switch:
  - platform: ld2410
    engineering_mode:
      name: Bedroom engineering mode
    bluetooth:
      name: Bedroom radar bluetooth
```

- If you can, take the corner nearest the bed.
- Calibrate with the room empty, before tuning the timeout: with the gate thresholds (`g0` to `g8`, `move_threshold` and `still_threshold`, 0.75 m per gate) or with the HLKRadarTool app over Bluetooth.
- When the calibration is done, turn the radar's Bluetooth off (switch above): its default password is public.

<details>
<summary><b>UART, long cable and radar range</b></summary>

- A XIAO ESP32-S3 has three UARTs, an S2 mini two (the logger stays on USB in both cases).
- 30 AWG is about 0.34 Ω per metre and per core. The LD2410C draws about 80 mA: over 3 m of cable the drop is about 0.15 V (both ways), fine on 5 V. Beyond 5 m, measure the voltage at the radar or take a thicker cable.
- 256000 baud works over 2 to 3 m of unshielded cable. If the radar drops out on a longer run, lower its rate (the `baud_rate` select of the `ld2410` platform), then the `uart` block to match, and reinstall.
- The axis hits the floor about 3.5 m from the corner for a 2.5 m ceiling. The LD2410C sees movement up to 6 m, a still person better within 4 m.
- The cone also catches the nearby walls and ceiling: that is why you calibrate with the room empty.

</details>

### B13. Taking it apart

1. Push a small flat screwdriver into the slot in the middle of the top edge of the radar face, against the plate.
2. Pull the body down. The plate stays on the ceiling.

If the plate is taped, hold it with your other hand while you pull: the pry pulls on the tape.

---

## C · cable down the corner

1. [Parts and tools](#c1-parts-and-tools)
2. [Print](#c2-print)
3. [Remove the header](#c3-remove-the-header)
4. [Find the pads](#c4-find-the-pads)
5. [Prepare the cable end](#c5-prepare-the-cable-end)
6. [Solder the cores](#c6-solder-the-cores)
7. [Pre-bend the cores](#c7-pre-bend-the-cores)
8. [Bench test](#c8-bench-test)
9. [Fit the cable and the radar in the body](#c9-fit-the-cable-and-the-radar-in-the-body)
10. [Fix the ceiling plate](#c10-fix-the-ceiling-plate)
11. [Close](#c11-close)
12. [ESPHome and calibration](#c12-esphome-and-calibration)
13. [Taking it apart](#c13-taking-it-apart)

### C1. Parts and tools

<img src="../img/bedroom-corner/parts.png" width="760" alt="Body, ceiling plate, LD2410C, cable and two screws">

| Qty | Part | Notes |
|---|---|---|
| 1 | Body | `stl/down/body.stl` |
| 1 | Ceiling plate | `stl/down/ceiling-plate.stl` |
| 1 | HLK-LD2410C | 22 × 16 mm, 5 V, UART 256000 baud |
| 1 | UL2464 cable, 4 × 30 AWG, Ø 2.5 mm overall | long enough to reach the ESP; cores of 7 × 0.10 mm tinned strands, about 0.65 mm over insulation |
| 2 | Countersunk screws Ø 3 mm, ~16 mm, with plugs suited to your ceiling | or, without drilling: double-sided foam tape, 1 mm thick at most (3M VHB type) |
| | Hot glue | one dot inside the case, to lock the jacket |
| | Cable clips or glue dots | to hold the cable along the edge |

Tools: soldering iron with a fine tip, hot glue gun (low temperature if possible), solder, desoldering wick or pump, flush cutters, wire stripper that goes down to 30 AWG, sharp knife for the jacket, ruler, tweezers, multimeter, small flat screwdriver, drill if you screw the plate, isopropyl alcohol if you stick it.

Measure your cable with calipers first: the case is drawn for 2.5 mm. For another diameter, see [Changing the model](#changing-the-model).

<details>
<summary><b>Why the diameter matters</b></summary>

The jacket goes in with 0.2 mm of play. Its channel is set 0.6 mm in from the wall faces, so the cable never sticks out of the case outline.

</details>

Colours used in this guide:

| Core | Pad on the LD2410C | Goes to on the ESP |
|---|---|---|
| red | VCC | 5V |
| black | GND | GND |
| yellow | TX | a free RX pin |
| white | RX | a free TX pin |

If your cable has other colours, write your own table now and keep it for the ESP side.

### C2. Print

<img src="../img/bedroom-corner/print.png" width="760" alt="Body radar face down, plate ceiling face down">

- **Body**: the STL is already oriented, radar face flat on the bed. The faces against the walls lean 35°: no supports.
- **Ceiling plate**: ceiling face on the bed (as exported).
- **Material**: plain PLA or PETG. No silk, metallic or carbon-filled filament: they attenuate the radar.
- **Settings**: 0.2 mm layers, 3 perimeters. The 0.8 mm radome in front of the antennas must come out solid, without gaps.
- `body_open-window.stl` leaves the antennas bare. Use it only if detection is poor with the normal body.

### C3. Remove the header

<img src="../img/common/ld2410c_desolder.png" width="760" alt="5-pin header lifted off the board">

The 5-pin header is too tall for the case: the cable is soldered straight into the holes.

1. Cut the black plastic strip with flush cutters, between the pins, and pull it off.
2. Heat each pin and pull it out with tweezers, one at a time.
3. Clear the five holes with wick or a pump. Each hole must be open: the 0.3 mm conductor of a 30 AWG core must go through easily.

### C4. Find the pads

<img src="../img/common/ld2410c_pads.png" width="760" alt="Back of the LD2410C: TX, RX, OUT, GND, VCC from left to right">

Back of the board (components side) up, pad row toward you: **TX** (square pad), **RX**, **OUT**, **GND**, **VCC**, from left to right. Check against the labels printed on your board.

OUT is not used: four wires are enough.

<details>
<summary><b>What OUT is for</b></summary>

It is a logic output that goes high when someone is there, for setups without a serial link. ESPHome reads presence, distances and settings over TX / RX.

</details>

### C5. Prepare the cable end

Lengths are measured from the end of the jacket. Tolerance ±1 mm.

1. Strip the jacket over the length in the table.
2. Cut each core to its length.
3. Strip 2.5 mm of insulation at the end of each core, twist the 7 strands, tin them lightly.

30 AWG is fragile: a nicked strand breaks at the first bend. Use the 30 AWG notch of the stripper, or cut the insulation all around with the knife without pressing, then pull it off.

<img src="../img/bedroom-corner/down_cable.png" width="760" alt="Cable end">

| Strip the jacket | TX (yellow) | RX (white) | GND (black) | VCC (red) |
|---|---|---|---|---|
| 27 mm | 25 mm | 27 mm | 24 mm | 27 mm |

<details>
<summary><b>Why these lengths</b></summary>

They come from the routed path of each core inside the case, plus 3 mm of slack and 2.5 mm of bare end.

</details>

### C6. Solder the cores

<img src="../img/common/ld2410c_through_hole.png" width="760" alt="Core through its hole from the back, soldered on the antenna side, cut flush">

1. Push each core through its hole **from the back** (components side) until the insulation touches the board. Follow the table of step C1: yellow in TX, white in RX, black in GND, red in VCC, OUT stays empty.
2. Turn the board over. Solder on the antenna side with little solder: a small flat cone.
3. Cut the tails flush. Nothing may stick out more than 1 mm.
4. Multimeter: VCC and GND are side by side, check there is **no short** between them. Check each core end to end, from its pad to the far end of the cable.

<details>
<summary><b>Why cut flush</b></summary>

The radome has a 1.1 mm recess in front of the pad row, no more.

</details>

### C7. Pre-bend the cores

Bend the cores now, on the bench, as in the picture:

- square to the back of the board for about 2 mm;
- then toward the jacket.

Bend each core once, with the tweezers: 30 AWG strands break if you work them back and forth.

<img src="../img/bedroom-corner/down_soldered.png" width="760" alt="Cores bent away from the board">

The cores rise off the back of the board and meet above the pad-row edge, where the jacket starts. The jacket runs on past that edge.

### C8. Bench test

Recommended before closing anything.

1. Connect the far end of the cable to your ESP with the table of step C1: TX of the radar to an RX pin of the ESP, RX to a TX pin.
2. Flash the [ESPHome configuration](#c12-esphome-and-calibration).
3. Move in front of the radar: it must report a presence.

A radar that stays silent almost always means TX and RX are swapped.

### C9. Fit the cable and the radar in the body

Hold the body open side up. The pictures of the whole body are taken from above, from the corner side, as you hold it: **left and right are swapped** compared with the room view.

Four moves, in this order:

1. **Cable** in its seat, open on the wall side.
   - Keep the radar just above its frame.
   - Lay the jacket and the cores in from that side, the four cores into the slot of the stop (first picture).
   - Slide the jacket along its seat until it butts against the stop (second picture).
2. **Hot glue dot**, 2 mm across, where the jacket meets the stop, on the open side of the seat.
   - Keep it inside the back faces of the case and wipe off what sticks out past them: they go flat against the walls.
   - Low-temperature glue gun if you have one. Do not rest the nozzle on the plastic.
   - Let it cool for a minute.
3. **Radar** in its frame: antennas against the radome, components toward you, **pad row on the cable side**.
   - Slide the board down the radar face into its frame (arrows).
   - One short side of the frame has two small lips: put that end of the board under them first, then press the other end down.
4. **Cores into the comb.** A low wall on the bottom rail of the frame has a slot in front of each pad. Drop each core into its own.

<details>
<summary><b>How the cable is held</b></summary>

The cores are already soldered to the radar, so they could not be threaded through a closed hole. The seat (a round groove that hugs the jacket) and the slot of the stop are both open on the wall side for that.

The jacket slides freely: the glue dot is what holds it. The slot lets the four cores through and nothing else. The jacket always ends at the same place, 5 mm past the end wall, and the cores get 3 mm of free room past the stop to bend.

The glue dot ties the jacket to the case: a pull on the cable stops there, never at the solder joints.

The ribs along the long sides of the frame hold the board.

</details>

The seat is in the bottom cut tip, along the vertical edge between the two wall faces, open toward that edge. Lay the jacket and the cores in from outside the edge, the cores into the slot of the stop, then slide it up until it stops. First picture seen from one wall side, the next two from the room corner.

<img src="../img/bedroom-corner/down_seat_in.png" width="760" alt="Jacket and soldered cores laid in from outside the edge, cores into the slot of the stop">

<img src="../img/bedroom-corner/down_seat.png" width="760" alt="Jacket sliding up its seat toward the stop">

<img src="../img/bedroom-corner/down_glue.png" width="760" alt="Glue dot where the jacket meets the stop">

<img src="../img/bedroom-corner/down_insert.png" width="760" alt="Radar sliding into its frame">

Pad row at the bottom of the frame.

<img src="../img/bedroom-corner/down_routed.png" width="760" alt="Cores routed">

<img src="../img/bedroom-corner/down_comb.png" width="760" alt="Each core in the slot in front of its pad">

The cores rise out of the jacket, come back down behind the low wall on the bottom rail of the frame, each through the slot in front of its pad, and into their hole.

### C10. Fix the ceiling plate

Hold the plate in the corner, pressed against both walls: it locates itself.

<img src="../img/bedroom-corner/down_plate.png" width="760" alt="Plate in the corner">

This plate has no cutout: the cable leaves through the bottom of the body.

Then fix it, with screws or with tape. Same plate in both cases.

**With screws** (drilling; holds through any number of removals)

<img src="../img/bedroom-corner/plate_screws.png" width="760" alt="Plate screwed to the ceiling">

1. Mark the two holes through the plate.
2. Drill and put in the plugs.
3. Screw with Ø 3 mm countersunk screws, heads flush with the plate.

**With double-sided tape** (no drilling)

<img src="../img/bedroom-corner/plate_tape.png" width="760" alt="Foam tape on the ceiling face of the plate, liner being peeled">

1. Clean the ceiling and the two walls in the corner with isopropyl alcohol, let dry. On a painted ceiling, try the tape on a hidden spot first: some paints peel off with it.
2. Cut a piece of foam tape **no thicker than 1 mm** (3M VHB type, or removable mounting strips) to the shape of the plate's ceiling face, 1 mm inside the edges, clear of the screw holes.
3. Stick it on the plate, peel the liner, press the plate into the corner for 30 s.
4. Wait before clipping the body on: VHB reaches about half its strength after 20 min and 90 % after 24 h.

### C11. Close

1. Hold the body under the plate, its two back faces against the walls.
2. Push it straight up until it clicks on the two skirts of the plate.

<img src="../img/bedroom-corner/down_closing.png" width="760" alt="Body pushed up onto the plate">

The cable runs straight down the vertical corner. Fix it along that edge every 20 to 30 cm.

### C12. ESPHome and calibration

- With an S2 mini: ready-to-flash file [`esphome/bedroom-s2.yaml`](../../esphome/bedroom-s2.yaml), radar on GPIO18 / GPIO16.
- With the hallway-end box instead: its [`esphome/hallway-end.yaml`](../../esphome/hallway-end.yaml) already has the satellite blocks (D0 / D1). See the guide [hallway end, version B](hallway-end.md#b--with-a-bedroom-satellite).
- First flash, exposed settings and step-by-step calibration: [firmware and calibration](esphome.md).
- To get help from an AI: [ai-setup.md](ai-setup.md).

On the ESP, one UART per radar.

```yaml
uart:
  id: uart_bedroom
  rx_pin: GPIOXX        # <- TX of the LD2410C (yellow)
  tx_pin: GPIOYY        # -> RX of the LD2410C (white)
  baud_rate: 256000
  parity: NONE
  stop_bits: 1

ld2410:
  uart_id: uart_bedroom

binary_sensor:
  - platform: ld2410
    has_target:
      name: Bedroom presence
    has_moving_target:
      name: Bedroom moving target
    has_still_target:
      name: Bedroom still target

sensor:
  - platform: ld2410
    detection_distance:
      name: Bedroom detection distance

switch:
  - platform: ld2410
    engineering_mode:
      name: Bedroom engineering mode
    bluetooth:
      name: Bedroom radar bluetooth
```

- If you can, take the corner nearest the bed.
- Calibrate with the room empty, before tuning the timeout: with the gate thresholds (`g0` to `g8`, `move_threshold` and `still_threshold`, 0.75 m per gate) or with the HLKRadarTool app over Bluetooth.
- When the calibration is done, turn the radar's Bluetooth off (switch above): its default password is public.

<details>
<summary><b>UART, long cable and radar range</b></summary>

- A XIAO ESP32-S3 has three UARTs, an S2 mini two (the logger stays on USB in both cases).
- 30 AWG is about 0.34 Ω per metre and per core. The LD2410C draws about 80 mA: over 3 m of cable the drop is about 0.15 V (both ways), fine on 5 V. Beyond 5 m, measure the voltage at the radar or take a thicker cable.
- 256000 baud works over 2 to 3 m of unshielded cable. If the radar drops out on a longer run, lower its rate (the `baud_rate` select of the `ld2410` platform), then the `uart` block to match, and reinstall.
- The axis hits the floor about 3.5 m from the corner for a 2.5 m ceiling. The LD2410C sees movement up to 6 m, a still person better within 4 m.
- The cone also catches the nearby walls and ceiling: that is why you calibrate with the room empty.

</details>

### C13. Taking it apart

1. Push a small flat screwdriver into the slot in the middle of the top edge of the radar face, against the plate.
2. Pull the body down. The plate stays on the ceiling.

If the plate is taped, hold it with your other hand while you pull: the pry pulls on the tape.

---

## Changing the model

The sources are in [`enclosures/bedroom-corner/src`](../../enclosures/bedroom-corner/src) (CadQuery 2.x). Parameters are at the top of `gen_corner.py`.

<details>
<summary><b>Parameters</b></summary>

| Parameter | Default | Role |
|---|---|---|
| `cable_d` | 2.5 | cable diameter (mm) |
| `cable_inset` | 0.6 | channel set in from the wall faces: the jacket stays inside the case outline |
| `entry_clr` | 0.2 | hole in the end wall (radius + 0.2): the jacket goes in freely |
| `seat_clr` | 0.15 | round seat around the jacket (radius + 0.15) |
| `stop_t` | 1.2 | thickness of the stop at the end of the seat |
| `core_slot` | 1.9 | slot in the stop, for the cores only |
| `jacket_in` | 5.0 | jacket length inside, past the end wall |
| `core_relief` | 3.0 | free room past the stop, where the cores bend |
| `guides` | True | wire guides (False: none) |
| `comb_slot` / `comb_pitch` | 0.75 / 1.55 | exit comb (A, B): slot width, pitch |
| `comb_y` | 2.7 | room between the wall and the comb, where the cores fan out |
| `fin_w` / `fin_gap` | 1.2 / 1.6 | fins of the plate (A, B): thickness, gap to the radar's back |
| `rail_slot` / `rail_h` | 0.9 / 5.5 | comb on the bottom rail of the frame (C): slot width, height |
| `tilt` | 35.26 | radar axis below the horizontal (25 to 45° print without supports) |
| `clr_len` | 0.3 | radar pocket, play at each end of the 22 mm side (`clr` 0.15 on the 16 mm side) |
| `ceil_round` / `vert_round` | 3.0 / 0 | radius of the edges against the ceiling (with a 45° flat next to the ceiling, for printing) / of the vertical edge (0: sharp) |
| `snap_gap` / `snap_h` | 0.10 / 0.36 | skirts of the plate: gap to the wall, height of the ridge in its 0.4 mm groove |
| `screws_xy` | (6, 20), (20, 6) | screw positions in the plate |

</details>

<details>
<summary><b>Commands and checks run</b></summary>

```
python export.py <out dir>                                    # STL + STEP
python check.py <HLK-LD2410C.step> <scratch dir>              # fit checks (radar 3D model not included)
python ../../../tools/guide/build_bedroom.py <scene dir>      # guide scenes + wire lengths (wires.json)
```

The cable-end lengths come from `wires.json`: if you change the model, rebuild the scenes and use the new lengths.

Checks run on this version, for the three cable exits:

- no interference between the body, the plate, the radar and its wires;
- every core at the bottom of its slot in the comb (0.05 mm play each side), clear of the case elsewhere, and never inside another core (every picture is checked: no object inside another);
- the radar passes at least 0.5 mm from the combs as it slides into its frame;
- the fins of the plate 1.3 mm from the radar's back;
- the jacket goes in without touching the end wall or its seat, butts against its stop and stays inside the faces against the walls;
- the plate rests on the rim of the body (pushed 0.05 mm further, it already touches it), and as the body comes off, only the ridges of the skirts rub;
- the glue dot clear of the ceiling plate and inside the back faces;
- meshes closed, one part each;
- no overhang steeper than 45° except the small lips and ribs, and the guides add no part of the print that starts in mid-air;
- the radar 3.5 mm from both walls.

</details>
