# Hallway entrance satellite

HLK-LD2450 alone, on the wall above the entrance door frame, radar face tilted 15° down, wired to the [WC box](../wc) (version B) with a 4-core Ø 2.5 mm cable. The cable comes in at a bottom corner: the end wall grips the jacket, a seat open toward the wall holds it, a stop with a slot lets only the cores through, a dot of hot glue locks it. Wire guides: an exit comb on the body (one slot per pad column, open toward the wall), then three fins on the wall plate making a channel per column, their tips 0.9 mm from the back of the radar. The cores are cut to their exact length + 3 mm, the margin kept above the comb; an elastic-wire simulation of the assembly (`tools/guide/sim_hallway_satellite.py`) shows that the jacket can be seated with the radar in place and that no core is pinched as the body closes.

- Build guide: [English](../../docs/en/hallway-satellite.md) · [Français](../../docs/fr/hallway-satellite.md)
- `stl/right`, `stl/left`: one folder per cable side (seen from the hallway). Print the body and the wall plate from the same folder. `body_open-window.stl`: radar bare, only if detection is poor.
- `step/`: body + plate assemblies.
- `src/gen.py`: parametric model (CadQuery 2.x); `export.py`, `check.py`.
- ESPHome: read by the WC box, [`esphome/wc.yaml`](../../esphome/wc.yaml).

<img src="../../docs/img/hallway-satellite/right_installed.png" width="600">
