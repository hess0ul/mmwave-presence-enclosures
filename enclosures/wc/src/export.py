"""Export the WC case (radar on the right seen from the front), with / without the satellite cable
gland, radome or open window, STEP.

usage: export.py <out dir>
  <out dir>/stl/radar-right[_satellite]/{body, body_open-window, wall-plate}.stl
  <out dir>/step/wc_<...>.step
"""
import json
import os
import sys

import cadquery as cq

from gen import BoxXiao, PX

V = cq.Vector
OUT = sys.argv[1]


def stl(s, path):
    cq.exporters.export(s, path, tolerance=0.01, angularTolerance=0.1)


def on_bed(s):
    bb = s.BoundingBox()
    return s.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def facet_down(s, yaw, mirrored):
    s = s.rotate(V(0, 0, 0), V(0, 0, 1), yaw if mirrored else -yaw)   # facet normal -> +Y
    return on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), -90))              # -> -Z, radome on the bed


def back_down(s):
    return on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), 90))               # wall face on the bed


os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
reps = {}
for hole in (False, True):
    b = BoxXiao(PX(cable_hole=hole))
    body, lid = b.build()
    body_open, _ = BoxXiao(PX(cable_hole=hole, open_window=True)).build()
    Lx = b.Lx
    mx = lambda s: s.mirror("YZ").translate(V(Lx, 0, 0))
    for side, mir in (("radar-right", False),):
        f = mx if mir else (lambda s: s)
        tag = side + ("_satellite" if hole else "")
        d = os.path.join(OUT, "stl", tag)
        os.makedirs(d, exist_ok=True)
        stl(facet_down(f(body), b.p.yaw, mir), os.path.join(d, "body.stl"))
        stl(facet_down(f(body_open), b.p.yaw, mir), os.path.join(d, "body_open-window.stl"))
        stl(back_down(f(lid)), os.path.join(d, "wall-plate.stl"))
        asm = cq.Assembly(name=f"wc_{tag}")
        asm.add(f(body), name="body", color=cq.Color(0.92, 0.92, 0.9))
        asm.add(f(lid), name="wall_plate", color=cq.Color(0.75, 0.75, 0.75))
        asm.save(os.path.join(OUT, "step", f"wc_{tag}.step"))
    reps["satellite" if hole else "plain"] = b.report()
json.dump(reps, open(os.path.join(OUT, "report.json"), "w"), indent=1)
print(json.dumps(reps))
