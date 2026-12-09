# WC box

Seeed XIAO ESP32-S3 + HLK-LD2410C + Airgain N2420 antenna, USB-C plug inside. Optional cable gland for the hallway satellite (HLK-LD2450), inside the top corner: the cable slides in through the flat top down to a stop that only lets the cores through, nothing sticks out. In that version two hooks under the top and a channel down the XIAO edge hold the four cores against the wall plate.

- Build guide: [English](../../docs/en/wc.md) · [Français](../../docs/fr/wc.md)
- `stl/radar-right/`, `stl/radar-right_satellite/`: radar on the right seen from the front, without / with the satellite cable gland.
- Each folder: `body.stl`, `body_open-window.stl` (radar bare, only if detection is poor), `wall-plate.stl`.
- `step/`: body + plate assemblies. `src/gen.py`: parametric model (CadQuery 2.x); `export.py`, `check.py`, `section.py`.
- ESPHome: [`esphome/wc.yaml`](../../esphome/wc.yaml).

<img src="../../docs/img/wc/installed_satellite.png" width="600">
