# Bathroom box

HLK-LD2410C flat on the wall, radar straight out, USB-C plug inside: only the cable leaves. Two versions:

- **A · LOLIN S2 mini**: a flat bar, 64.5 × 29.1 × 12.1 mm. The cable leaves one end; the same box works in all four directions. A comb from the front wall keeps the four radar wires apart and in line with their pins as the board goes in.
- **B · XIAO ESP32-S3 + Airgain N2420**: a small tower, 27.8 × 56.6 × 14.5 mm, cable out of the top, antenna in a pocket of the end wall.

- Build guide: [English](../../docs/en/bathroom.md) · [Français](../../docs/fr/bathroom.md)
- `stl/s2/`, `stl/xiao/`: `body.stl`, `body_open-window.stl` (radar bare, only if detection is poor), `wall-plate.stl`.
- `step/`: body + plate assemblies. `src/gen_s2.py` (A), `src/gen_xiao.py` (B): parametric models (CadQuery 2.x); `export.py`, `check.py`.
- ESPHome: [`esphome/bathroom-s2.yaml`](../../esphome/bathroom-s2.yaml), [`esphome/bathroom-xiao.yaml`](../../esphome/bathroom-xiao.yaml).

<img src="../../docs/img/bathroom/s2_routed.png" width="600">
