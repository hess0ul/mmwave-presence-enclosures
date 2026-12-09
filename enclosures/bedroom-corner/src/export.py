"""Export the bedroom corner satellite: print-oriented STL, STEP, render meshes, three cable exits.

usage: export.py <out dir> [<HLK-LD2410C.step> <render mesh dir>]
  <out dir>/stl/<left|right|down>/{body, body_open-window, ceiling-plate}.stl (print-oriented)
  <out dir>/step/bedroom-corner_<left|right|down>.step
"""
import json
import os
import sys

import cadquery as cq

from gen_corner import BoxCoin, PCo

V = cq.Vector
OUT = sys.argv[1]
LD_STEP, RENDER = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else (None, None)
NAMES = {"gauche": "left", "droite": "right", "bas": "down"}


def stl(s, path):
    cq.exporters.export(s, path, tolerance=0.01, angularTolerance=0.1)


def on_bed(s):
    bb = s.BoundingBox()
    return s.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


if RENDER:
    os.makedirs(RENDER, exist_ok=True)
os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
reps = {}
for cab, tag in NAMES.items():
    b = BoxCoin(PCo(cable=cab))
    body, lid = b.build()
    body_open, _ = BoxCoin(PCo(cable=cab, open_window=True)).build()
    inv = b.trsf().inverse
    # body: radar face on the bed (face frame, then outward normal turned to -Z)
    face_down = lambda s: on_bed(s.moved(inv).rotate(V(0, 0, 0), V(1, 0, 0), -90))
    ceiling_down = lambda s: on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), 180))
    d = os.path.join(OUT, "stl", tag)
    os.makedirs(d, exist_ok=True)
    stl(face_down(body), os.path.join(d, "body.stl"))
    stl(face_down(body_open), os.path.join(d, "body_open-window.stl"))
    stl(ceiling_down(lid), os.path.join(d, "ceiling-plate.stl"))
    asm = cq.Assembly(name=f"bedroom-corner-{tag}")
    asm.add(body, name="body", color=cq.Color(0.92, 0.92, 0.9))
    asm.add(lid, name="ceiling_plate", color=cq.Color(0.75, 0.75, 0.75))
    asm.save(os.path.join(OUT, "step", f"bedroom-corner_{tag}.step"))
    reps[cab] = b.report()
    if not RENDER:
        continue
    for k, s in (("body", body), ("lid", lid), ("ld", b.ld_module(LD_STEP)), ("ldb", b.ld_board()),
                 ("cable", b.cable_solid())):
        stl(s, os.path.join(RENDER, f"coin_{cab}_{k}.stl"))
json.dump(reps, open(os.path.join(OUT, "report.json"), "w"), indent=1)
print(json.dumps(reps))
