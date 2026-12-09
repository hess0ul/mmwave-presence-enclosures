"""Export the hallway-end case: print-oriented STL (radome / open window), STEP, report.

usage: export.py <out dir>
  <out dir>/stl/{body, body_open-window, wall-plate}.stl              version A
  <out dir>/stl/satellite/{body, body_open-window, wall-plate}.stl    version B (bedroom satellite cable)
  <out dir>/stl/thin-cable/, stl/satellite_thin-cable/                same for a thin USB cable (THIN_CABLE)
  <out dir>/step/hallway-end[_satellite][_thin-cable].step
  <out dir>/report.json
"""
import json
import os
import sys

import cadquery as cq

from gen import BoxCX, PC, THIN_CABLE

V = cq.Vector
OUT = sys.argv[1]


def stl(s, path):
    cq.exporters.export(s, path, tolerance=0.01, angularTolerance=0.1)


def on_bed(s):
    bb = s.BoundingBox()
    return s.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
def export(sat, sub, **kw):
    d = os.path.join(OUT, "stl", sub) if sub else os.path.join(OUT, "stl")
    os.makedirs(d, exist_ok=True)
    b = BoxCX(PC(satellite=sat, **kw))
    body, lid = b.build()
    body_open, _ = BoxCX(PC(open_window=True, satellite=sat, **kw)).build()
    facet_down = lambda s: on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), -(90 - b.p.tilt)))   # radar facet on the bed
    back_down = lambda s: on_bed(s.rotate(V(0, 0, 0), V(1, 0, 0), 90))                  # wall face on the bed
    stl(facet_down(body), os.path.join(d, "body.stl"))
    stl(facet_down(body_open), os.path.join(d, "body_open-window.stl"))
    stl(back_down(lid), os.path.join(d, "wall-plate.stl"))
    name = "hallway-end" + ("_satellite" if sat else "") + ("_thin-cable" if kw else "")
    asm = cq.Assembly(name=name)
    asm.add(body, name="body", color=cq.Color(0.92, 0.92, 0.9))
    asm.add(lid, name="wall_plate", color=cq.Color(0.75, 0.75, 0.75))
    asm.save(os.path.join(OUT, "step", name + ".step"))
    return b.report()


rep = {"A": export(False, ""), "B_satellite": export(True, "satellite"),
       "A_thin-cable": export(False, "thin-cable", **THIN_CABLE),
       "B_satellite_thin-cable": export(True, "satellite_thin-cable", **THIN_CABLE)}
json.dump(rep, open(os.path.join(OUT, "report.json"), "w"), indent=1)
print(json.dumps(rep))
