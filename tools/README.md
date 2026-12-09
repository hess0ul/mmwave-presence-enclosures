# Tools

## Guide pictures

Every picture in `docs/img/` is rendered from the CadQuery models, with simplified module models drawn for this repo (`guide/parts.py`: LD2410C, LD2450, XIAO ESP32-S3, S2 mini). No third-party CAD file is used or shipped.

```
pip install -r tools/requirements.txt
cd tools/render && npm install && npx playwright install chromium
python ../guide/build_bedroom.py build/bedroom          # scenes (JSON + STL) and wires.json
python ../guide/collide.py build/bedroom/*_*.json        # no part inside a part, no wire inside a part or a wire
npm run serve &                                           # serves this folder on 127.0.0.1:8765
node shot.cjs 8765 build/png $(sed 's|^|build/bedroom/|' build/bedroom/scenes.txt)
```

- `guide/scene.py` writes a scene: meshes, wires (tubes through points), arrows, labels, camera.
- `guide/build_<enclosure>.py` places the modules in the enclosure, routes each wire from anchor to anchor, checks its clearance to the case and computes its cut length (`wires.json`).
- `guide/wires.py` untangles wires: where two wires would run through each other, or a wire through a part, they are pushed apart in small smooth steps (ends kept on their pads). Where a wire guide of the case holds a core (a comb slot), that passage is kept as designed and only the parts before and after it are untangled.
- `guide/collide.py` checks every scene before rendering: an object drawn inside another one (part, wire, cable) fails the check. Overlaps that are real (a plug in its receptacle, a screw in its wall plug, a cable pinched by design) are declared in the scene.
- `render/scene.html` draws a scene with three.js (Z up, millimetres); `render/shot.cjs` saves it as a 1600 × 1000 PNG.

Wire lengths in the guides are `routed length + slack + bare end`, rounded up to the millimetre.

## Home views

`docs/img/home/` shows the six cases (five designs, the bedroom satellite twice) and the two Aqara FP2 in a simplified flat (walls, doors, furniture as plain blocks), each at its mounting place, with a close-up inset. The hallway-end box is drawn in version B: the bedroom 1 satellite's cable runs along the ceiling edge into its slot.

```
cd tools/render
python ../guide/build_home.py build/home                  # flat, sensors, cables, one scene per view (+ _zoom insets)
python ../guide/collide.py build/home/*.json
node shot.cjs 8765 build/png_home $(sed 's|^|build/home/|' build/home/scenes.txt)
python ../guide/build_home.py --compose build/home build/png_home build/png_home_final   # pastes the insets
```

- `guide/build_home.py` builds the rooms in millimetres (X east, Y north, Z up), places each case from its own generator at its height and orientation, routes the USB and satellite cables to a socket or along the ceiling, and tints each room of the overview with the colour of its sensor (its Home Assistant area).
- Furniture pieces are grouped, so `collide.py` checks them against each other, the walls, the cases and the cables.

## Wire slack simulation (hallway satellite)

- `guide/rod.py`: quasi-static elastic wires (inextensible chains, bending energy, contacts with the parts and between cores, L-BFGS). A part can move in small steps (the wall plate closing in), each solve starting from the previous shape.
- `guide/sim_hallway_satellite.py`: for each slack and each way the margin may bow, relaxes the four cores in the open body, then closes the plate. Reports penetration, bend radius, cores across a fin tip, and the slack needed to seat the jacket with the radar in place.
- `guide/pinch_hallway_satellite.py`: separates a real pinch (a core squeezed between two facing parts) from a core simply resting on one part.
