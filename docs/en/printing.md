# Printing the cases

[Français](../fr/printing.md) · [Back to the home page](../../README.md)

Everything you need to get the parts right the first time, even if you have never printed a case. In order: material, colour, orientation, slicer settings, then the checks before assembly.

The settings apply to every case. The differences are in the [Part by part](#part-by-part) table.

## Contents

1. [At a glance](#at-a-glance)
2. [Which material](#which-material)
3. [Which colour](#which-colour)
4. [Which files to print](#which-files-to-print)
5. [Slicer settings](#slicer-settings)
6. [Step by step, from zero](#step-by-step-from-zero)
7. [Part by part](#part-by-part)
8. [Checks after printing](#checks-after-printing)
9. [Why these choices](#why-these-choices)
10. [Variants](#variants)
11. [Common problems](#common-problems)

## At a glance

| Setting | Value | Why |
|---|---|---|
| Material | plain PLA; plain PETG in a bathroom or near a heat source | Transparent to the radar's 24 GHz and to 2.4 GHz Wi-Fi |
| Avoid | silk, metallic, glitter, carbon-filled, wood, marble, glow-in-the-dark | Metallic, conductive or uneven fillers in front of the radar and the antenna |
| Nozzle | 0.4 mm | 0.85 mm slots and 1.0 mm fins in some cases |
| Layers | 0.2 mm (0.16 mm if you want sharper clip ribs) | The radome is 0.8 mm, that is 4 solid layers |
| Perimeters | 3 | The 1.6 to 2 mm walls are almost all perimeters |
| Solid layers bottom / top | 4 / 4 | The radome is printed first: it must come out solid |
| Infill | 15 to 25 %, gyroid or grid | It hardly matters: the parts are thin walls |
| Supports | none | Nothing overhangs more than 45° |
| Brim | no | Small parts, wide base |
| Elephant-foot compensation | 0.1 to 0.15 mm | The plate's clip ribs are in its first layers |
| Seam | rear or aligned | To keep it off the visible faces |
| Orientation | as in the file, do not rotate anything | The STL files already sit on the right face |

Mass per sensor, case and plate: 5 to 13 g of PLA. A 1 kg spool makes more than 70.

## Which material

| Room | Material | Why |
|---|---|---|
| Bedroom, hallway, WC | PLA | The easiest to print, stiff, crisp |
| Bathroom, damp WC | PETG | Does not mind humidity or the heat of a shower |
| Near a radiator, a south-facing window, a spotlight | PETG (or ASA) | PLA softens around 55 to 60 °C, PETG around 80 °C, ASA around 95 °C |

The case and its plate clip onto each other. Print both in the same material, otherwise the clip fit changes.

Stick to a standard plain colour.

<details>
<summary><b>Why "plain"</b></summary>

The radar transmits at 24 GHz through 0.8 mm of plastic. The Wi-Fi antenna of the XIAO cases works through 1.0 mm. A standard PLA or PETG lets both through with almost no loss.

- Silk and metallic filaments contain flakes.
- Carbon filaments contain conductive fibres.
- Both kinds absorb or reflect the wave.
- Wood, marble or glow-in-the-dark filaments are not necessarily bad. But their fillers make the radome's thickness and behaviour uneven, so unpredictable.

A published measurement of seven PLA colours at 70 to 110 GHz finds a permittivity of 2.45 to 2.75 depending on the colour. Silver PLA is the highest and the most lossy ([arXiv 2607.16937](https://arxiv.org/pdf/2607.16937)).

</details>

## Which colour

- **The case** shows: pick the colour of the wall. A standard white, ivory or light grey PLA looks fine on a painted wall.
- **The wall plate** is hidden behind the case. Print it in any PLA leftover.
- **Avoid black for the case** if you have the choice. A plain dark grey gives the same look.
- **Avoid translucent**: the XIAO's charge LED would show through.
- **Painting the case** to match the wall: matt acrylic, one thin coat. Never metallic paint or "metal effect" lacquer on the radar face.
- In direct sunlight, a dark colour heats up: use PETG.

<details>
<summary><b>Why avoid black</b></summary>

Many black filaments are coloured with carbon black. It is the only common pigment that is slightly conductive. In small doses, the effect through 0.8 mm is usually negligible.

</details>

## Which files to print

Each case has its `stl/` folder, often with one subfolder per version. Print **the body and the plate from the same folder**: they go together.

| Case | Version | Folder | To print |
|---|---|---|---|
| [Bedroom corner satellite](../../enclosures/bedroom-corner) | cable left / right / down | `stl/left/`, `stl/right/`, `stl/down/` | `body.stl` + `ceiling-plate.stl` |
| [WC](../../enclosures/wc) | alone / with the hallway satellite | `stl/radar-right/`, `stl/radar-right_satellite/` | `body.stl` + `wall-plate.stl` |
| [Bathroom](../../enclosures/bathroom) | S2 mini / XIAO | `stl/s2/`, `stl/xiao/` | `body.stl` + `wall-plate.stl` |
| [Hallway end](../../enclosures/hallway-end) | alone / with a bedroom satellite; thin USB cable | `stl/`, `stl/satellite/`; `stl/thin-cable/`, `stl/satellite_thin-cable/` | `body.stl` + `wall-plate.stl` |
| [Hallway entrance (satellite)](../../enclosures/hallway-satellite) | cable right / left | `stl/right/`, `stl/left/` | `body.stl` + `wall-plate.stl` |

`body_open-window.stl` is the variant without a radome (see [Variants](#variants)): print it only if the normal version detects poorly.

**Downloading from GitHub.**
- One file: open the `.stl` file on GitHub, then click the download button ("Download raw file").
- Everything at once: green "Code" button, then "Download ZIP".

## Slicer settings

Names change a little from one slicer to another (PrusaSlicer, OrcaSlicer, Bambu Studio, Cura). The value does not.

**Quality**
- Layer height: 0.2 mm.
- First layer: 0.2 mm too.
- Line width: 0.4 to 0.45 mm.

**Walls**
- Perimeters: 3. A 4th does no harm.
- Bottom solid layers: 4 at least (0.8 mm thick at least). This is what guarantees a solid radome.
- Top solid layers: 4.
- Infill: 15 to 25 %, gyroid or grid.
- Gap fill: on.

**Supports and adhesion**
- Supports: off. No support blocker needed.
- Brim / raft: no.
- Elephant-foot compensation: 0.1 to 0.15 mm.
- XY compensation (hole / contour size): 0, unless your printer is known to print parts too big or too small.

**Temperatures and speeds**
- Those of your filament's maker. Do not chase speed.
- PETG: reduced cooling (30 to 50 %) and a minimum layer time of at least 8 s, otherwise the small parts melt onto themselves.

**Bed**
- Smooth PEI or glass: the radome comes out glossy and perfectly flat.
- Textured PEI: the radar face takes the texture. No effect on detection.
- PETG on smooth PEI: put on a little glue stick as a release agent. Otherwise PETG tears the coating.

<details>
<summary><b>Why these values</b></summary>

- First layer: if it is thicker, the radome keeps its 0.8 mm, but its first layer is squashed more.
- Speed: the parts weigh 2 to 10 g each, they come out fast anyway.

</details>

## Step by step, from zero

1. **Pick your case and its version** in its guide (each guide starts with "Pick your version now").
2. **Download** `body.stl` and the plate from the same folder.
3. **Open them in your slicer.** They already sit on the right face: do not rotate them, do not scale them.
4. **Set it up** as in [Slicer settings](#slicer-settings).
5. **Slice, then check the preview layer by layer**:
   - the first 4 layers of the body, under the radar window, are solid (no hole, no sparse infill);
   - no support has been added;
   - the wire guides (combs, fins, hooks) are there, in continuous lines.
6. **Print the plate first**: it is small and quick, and you will see right away whether your adhesion and elephant-foot settings are right.
7. **Print the body.**
8. **Do the [checks](#checks-after-printing)** before soldering anything.

## Part by part

Orientation as exported. Masses in PLA, solid part (infill changes almost nothing here).

| Case | Part | Face on the bed | Footprint × height | Mass | Watch for |
|---|---|---|---|---|---|
| Bedroom | body | radar face | 41.9 × 32 mm × 24.2 mm | 4.0 g | Wall-side faces at 35°: no support. Four-slot comb under the top edge: slots clear |
| Bedroom | ceiling plate | ceiling face | 29.5 × 29.5 mm × 5 mm | 1.7 to 1.9 g | Five wire-guide fins and two thin clip skirts: elephant foot compensated |
| WC | body | radar facet | 38.2 × 56.6 mm × 25.8 mm | 8.5 to 8.7 g | 45° front: the worst overhang, no support. 1.0 mm skin in front of the antenna: solid. Wire-guide hooks and channel, open toward the wall |
| WC | wall plate | wall face | 33.4 × 55.2 mm × 3.3 mm | 3.9 g | It closes the body's hooks: inner face nicely flat |
| Bathroom S2 | body | radome | 64.4 × 29.1 mm × 12.1 mm | 7.9 g | Solid radome, wire-guide comb clear |
| Bathroom S2 | wall plate | wall face | 63.0 × 26.7 mm × 5.3 mm | 3.2 g | Tongue that pinches the USB cable |
| Bathroom XIAO | body | radome | 27.8 × 56.6 mm × 14.5 mm | 7.3 g | 1.0 mm skin in front of the antenna |
| Bathroom XIAO | wall plate | wall face | 25.0 × 55.2 mm × 3.3 mm | 3.0 g | |
| Hallway end | body | radar face | 57.2 × 35.9 mm × 23.8 mm | 9.4 g | Two ribs from the radar face to the top: they grow from the bed. 1.0 mm skin under the antenna. B: satellite seat and stop lean 30° |
| Hallway end | wall plate | wall face | 55.8 × 25.0 mm × 10.4 mm | 3.2 to 3.3 g | Wire-guide shelf (and in B the ledge): print straight up |
| Entrance (satellite) | body | radar face | 49.5 × 24.5 mm × 13.3 mm | 4.5 g | Cable seat block and comb: front faces sloped on purpose |
| Entrance (satellite) | wall plate | wall face | 46.1 × 19.1 mm × 9.3 mm | 2.6 g | Three wire-guide fins: print straight up, sharp tips |

Each guide also shows the parts on the bed, at its "Printing" step.

## Checks after printing

1. **Radome.** Look at the radar face against the light: no hole, no missing line. A holed radome still works, but lets dust and moisture in.
2. **Deburring.** Remove strings and blobs, above all in the radar frame, the clip grooves and the slots of the wire guides. A knife, no forcing.
3. **Clip test, empty.** Offer the plate into the body and clip it. It must go in with a clear click, without forcing, then hold. Unclip it as in the guide's "Taking it apart" step.
   - too hard: elephant foot or over-extrusion. Sand the plate's ribs lightly (400 grit), or reprint with more elephant-foot compensation;
   - too loose: under-extrusion. Check the flow and reprint.
4. **Radar in its frame**, without soldering. It must go in with a finger push and hold on its own. If it binds, deburr the frame. Do not file the ribs that hold it.

## Why these choices

**The 0.8 mm radome.** Such a thin wall reflects almost nothing. It prints in 4 layers and tolerates the permittivity differences between filaments.

<details>
<summary><b>The maths and the sources</b></summary>

Makers of 24 GHz radars give two rules for the wall in front of the antennas ([Waveshare HMMD radome guide](https://files.waveshare.com/wiki/HMMD-mmWave-Sensor/HMMD-mmWave-Sensor%20Radome%20Design%20Guide%20.pdf), [HLK-LD2410C manual](https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_manual_v1.00.pdf)):

- either half a wavelength in the material, about 3.8 mm for a PLA;
- or a very thin wall, an eighth of a wavelength or less.

For a PLA (permittivity 2.5 to 2.8), an eighth of a wavelength is 0.9 to 0.95 mm: 0.8 mm stays below. A 3.8 mm half-wave wall would be bulkier. It would only work well with your filament's exact permittivity.

</details>

**The radar against its radome.** The choice here is compactness. The `body_open-window.stl` variant is there to compare if in doubt.

<details>
<summary><b>What the manual advises</b></summary>

The manual also advises a gap of one to one and a half wavelengths (12 to 19 mm) between the antenna and the wall, where space allows. That would be 1 to 2 cm more depth on every case. With such a thin wall, the reflection is low whatever the distance.

</details>

**Radar face on the bed.** It is the flattest and smoothest face possible. The radome's thickness is most accurate there (first layers). It is also the face you see.

**A separate plate.** The plate goes on the wall (screws or tape), the body clips onto it. You can open, repair or reprint the body without touching the wall. Printed wall face down, the plate sits perfectly flat against the wall.

**No supports.** Every overhanging face is sloped at 45° at most (chamfers, sloped fronts, corners under the bosses). Nothing to remove, nothing that leaves marks in the wire guides.

**Printed wire guides.** Combs, hooks, shelves and fins are part of the parts. Each wire has its place, checked on the model and, for the entrance satellite, simulated as the case closes.

## Variants

| Variant | When to pick it |
|---|---|
| `body_open-window.stl` | The radar is bare, no radome. Only if detection disappoints with the normal body, to compare. Dust gets in. |
| PETG instead of PLA | Bathroom, damp room, heat source, direct sunlight. |
| Plate screwed or taped | Same printed part: Ø 3 mm countersunk screws and plugs, or double-sided tape 1 mm thick at most. See each guide's mounting step. |
| Modified model | Cable diameter, radar tilt, thicknesses: the parameters are at the top of the `src/gen*.py` files, see the "Modify the model" section of each guide. You need CadQuery 2.x, then `python export.py ..` in the `src` folder to regenerate the STL files. |

## Common problems

| Symptom | Likely cause | Fix |
|---|---|---|
| The radome has holes | Fewer than 4 bottom solid layers, or under-extrusion | 4 bottom solid layers at least, check the flow |
| The plate will not clip | Elephant foot, over-extrusion | 0.15 mm compensation, light sanding of the ribs |
| The body comes off the bed during the print | Greasy or too cold bed | Clean with isopropyl alcohol, bed temperature from the filament's maker |
| The comb slots are clogged | Over-extrusion, 0.6 mm nozzle | 0.4 mm nozzle, flow checked; clear with a knife |
| PETG strings everywhere | Too little retraction, damp filament | Dry the filament, raise retraction a little |
| The body warped near a radiator | PLA too hot | Reprint in PETG |
