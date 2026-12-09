"""Export the hallway satellite, both versions: print-oriented STL (radome / open window), STEP, report.

usage: export.py <out dir>
  <out dir>/stl/{right,left}/{body, body_open-window, wall-plate}.stl
  <out dir>/step/hallway-satellite_{right,left}.step
  <out dir>/report.json
"""
import json
import os
import sys

import cadquery as cq

from gen import BoxSat, PS

V = cq.Vector
OUT = sys.argv[1]
NAMES = {"droite": "right", "gauche": "left"}


def stl(s, path):
    cq.exporters.export(s, path, tolerance=0.01, angularTolerance=0.1)


def on_bed(s):
    bb = s.BoundingBox()
    return s.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


rep = {}
os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
for side, tag in NAMES.items():
    d = os.path.join(OUT, "stl", tag)
    os.makedirs(d, exist_ok=True)
    b = BoxSat(PS(side=side))
    body, lid = b.build()
    body_open, _ = BoxSat(PS(side=side, open_window=True)).build()
    facet_down = lambda s: on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), -(90 - b.p.tilt)))   # radar facet on the bed
    back_down = lambda s: on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), 90))                  # wall face on the bed
    stl(facet_down(body), os.path.join(d, "body.stl"))
    stl(facet_down(body_open), os.path.join(d, "body_open-window.stl"))
    stl(back_down(lid), os.path.join(d, "wall-plate.stl"))
    asm = cq.Assembly(name=f"hallway-satellite_{tag}")
    asm.add(body, name="body", color=cq.Color(0.92, 0.92, 0.9))
    asm.add(lid, name="wall_plate", color=cq.Color(0.75, 0.75, 0.75))
    asm.save(os.path.join(OUT, "step", f"hallway-satellite_{tag}.step"))
    rep[tag] = b.report()
json.dump(rep, open(os.path.join(OUT, "report.json"), "w"), indent=1)
print(json.dumps(rep))
