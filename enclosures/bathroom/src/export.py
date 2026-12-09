"""Export the two bathroom cases (A = S2 mini, B = XIAO), radome or open window, print-oriented STL + STEP.

usage: export.py <out dir>
  <out dir>/stl/s2/{body, body_open-window, wall-plate}.stl
  <out dir>/stl/xiao/{body, body_open-window, wall-plate}.stl
  <out dir>/step/bathroom_s2.step, bathroom_xiao.step
  <out dir>/report.json
"""
import json
import os
import sys

import cadquery as cq

from gen_s2 import BoxS2, PS2
from gen_xiao import BoxSdb, PS

V = cq.Vector
OUT = sys.argv[1]


def stl(s, path):
    cq.exporters.export(s, path, tolerance=0.01, angularTolerance=0.1)


def on_bed(s):
    bb = s.BoundingBox()
    return s.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


front_down = lambda s: on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), -90))   # radome on the bed
back_down = lambda s: on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), 90))     # wall face on the bed

os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
reps = {}
for tag, mk in (("s2", lambda **k: BoxS2(PS2(**k))), ("xiao", lambda **k: BoxSdb(PS(**k)))):
    b = mk()
    body, lid = b.build()
    body_open, _ = mk(open_window=True).build()
    d = os.path.join(OUT, "stl", tag)
    os.makedirs(d, exist_ok=True)
    stl(front_down(body), os.path.join(d, "body.stl"))
    stl(front_down(body_open), os.path.join(d, "body_open-window.stl"))
    stl(back_down(lid), os.path.join(d, "wall-plate.stl"))
    asm = cq.Assembly(name=f"bathroom_{tag}")
    asm.add(body, name="body", color=cq.Color(0.92, 0.92, 0.9))
    asm.add(lid, name="wall_plate", color=cq.Color(0.75, 0.75, 0.75))
    asm.save(os.path.join(OUT, "step", f"bathroom_{tag}.step"))
    reps[tag] = b.report()
json.dump(reps, open(os.path.join(OUT, "report.json"), "w"), indent=1)
print(json.dumps(reps))
