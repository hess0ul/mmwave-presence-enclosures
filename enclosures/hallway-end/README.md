# Hallway-end box

Seeed XIAO ESP32-S3 + HLK-LD2450 + Airgain N2420 antenna, USB-C plug inside, in the wall / ceiling corner at the end of the hallway, radar face tilted 25° down. The four radar wires run as a stack in front of the plug; a shelf on the wall plate holds them more than 5 mm above the antenna.

Version B also reads a [bedroom corner satellite](../bedroom-corner) (LD2410C) on D0 / D1: its cable enters the end wall above the USB cable, in a slot open toward the wall, up to a stop; a tongue of the plate pinches it and a ledge keeps its data cores under the top wall.

- Build guide: [English](../../docs/en/hallway-end.md) · [Français](../../docs/fr/hallway-end.md)
- `stl/`: version A, `body.stl`, `body_open-window.stl` (radar bare, only if detection is poor), `wall-plate.stl`.
- `stl/satellite/`: version B, same three files. Print the body and the plate from the same folder.
- `stl/thin-cable/`, `stl/satellite_thin-cable/`: A and B for a thin USB-C cable (Ø 3.3 mm, Apple woven type): narrower slot, tongue set for it.
- `step/`: body + plate assembly, `hallway-end.step` (A) and `hallway-end_satellite.step` (B). `src/gen.py`: parametric model (CadQuery 2.x); `export.py`, `check.py`.
- ESPHome: [`esphome/hallway-end.yaml`](../../esphome/hallway-end.yaml) (version A: delete the blocks marked `satellite version only`).

<img src="../../docs/img/hallway-end/installed.png" width="600">
