"""Fit checks for the two bathroom cases: A = LOLIN S2 mini (gen_s2.py), B = XIAO ESP32-S3 + N2420 (gen_xiao.py).
Radar modelled without its header (desoldered, wires straight on the pads).

usage: check.py <HLK-LD2410C.step> <scratch dir>
"""
import json
import sys

import numpy as np

import cadquery as cq
import trimesh

from gen_s2 import BoxS2, PS2
from gen_xiao import BoxSdb, PS

V = cq.Vector
LD_STEP, SP = sys.argv[1], sys.argv[2]
FRONT_DOWN, WALL_DOWN = (0.0, -1.0, 0.0), (0.0, 1.0, 0.0)     # print: body radome on the bed, plate wall face


def vol(a, b):
    return round(a.intersect(b).Volume(), 3)


def overhang(mesh, up, limit=45.0):
    """Area (mm2) of downward faces leaning more than `limit` deg from vertical, bed layer excluded."""
    up = np.asarray(up, float) / np.linalg.norm(up)
    nz = mesh.face_normals @ up
    z = mesh.triangles_center @ up
    lean = np.degrees(np.arcsin(np.clip(-nz, -1, 1)))
    bad = (nz < 0) & (lean > limit + 0.5) & (z > z.min() + 0.05)
    return round(float(mesh.area_faces[bad].sum()), 1)


def islands(mesh, up, tol=0.01):
    """Vertices that are a strict local low point for the print orientation (every neighbour higher),
    bed layer excluded: a part of the print that would start in mid-air."""
    up = np.asarray(up, float) / np.linalg.norm(up)
    h = mesh.vertices @ up
    lo = h.min()
    return [np.round(mesh.vertices[i], 2).tolist() for i, nb in enumerate(mesh.vertex_neighbors)
            if h[i] > lo + 0.2 and nb and all(h[j] > h[i] + tol for j in nb)]


def mesh_checks(o, tag, body, lid, body0=None):
    for nm, s, up in (("body", body, FRONT_DOWN), ("lid", lid, WALL_DOWN)):
        path = f"{SP}/bath_{tag}_{nm}.stl"
        cq.exporters.export(s, path, tolerance=0.01, angularTolerance=0.1)
        m = trimesh.load(path)
        o[f"{nm}_watertight"] = bool(m.is_watertight)
        o[f"{nm}_parts"] = len(m.split(only_watertight=False))
        o[f"{nm}_vol"] = round(s.Volume(), 1)
        o[f"{nm}_overhang_area_gt45"] = overhang(m, up)
        o[f"{nm}_islands"] = islands(m, up)
    if body0 is not None:
        cq.exporters.export(body0, f"{SP}/bath_{tag}_body0.stl", tolerance=0.01, angularTolerance=0.1)
        isl0 = islands(trimesh.load(f"{SP}/bath_{tag}_body0.stl"), FRONT_DOWN)
        o["body_islands_from_guides"] = [v for v in o["body_islands"] if v not in isl0]      # expected []


def s2_case(open_window):
    b = BoxS2(PS2(open_window=open_window))
    p = b.p
    body, lid = b.build()
    mods = b.modules(LD_STEP)                      # header-less radar
    mods["ld_board"] = b.ld_module(None)
    envs = b.envelopes()
    envs.pop("ld_header")                          # desoldered
    cab = b.usb_cable()
    o = {"body_x_lid": vol(body, lid)}
    for k, m in mods.items():
        o[f"{k}_x_body"] = vol(m, body)
        o[f"{k}_x_lid"] = vol(m, lid)
    for k, e in envs.items():
        o[f"env_{k}_x_body"] = vol(e, body)
        o[f"env_{k}_x_lid"] = vol(e, lid)
    o["usb_cable_x_body"] = vol(cab, body)
    o["usb_cable_pinch_by_lid"] = vol(cab, lid)              # tongue squeeze, expected > 0
    for k in ("ld2410c", "ld_board"):
        o[f"{k}_x_s2"] = vol(mods[k], mods["s2mini"])
        o[f"{k}_x_overmold"] = vol(mods[k], envs["usb_overmold"])
    o["ld_back_x_overmold"] = vol(envs["ld_back"], envs["usb_overmold"])
    o["ld_wires_x_overmold"] = vol(envs["ld_wires"], envs["usb_overmold"])
    o["gap_ld_plug_mm"] = round(mods["ld2410c"].distance(envs["usb_overmold"]), 2)
    # metal near the S2 PCB antenna
    ant = b.antenna_zone()
    o["antenna_to_ld_mm"] = round(ant.distance(mods["ld_board"]), 2)
    o["antenna_to_plug_mm"] = round(ant.distance(envs["usb_shell"]), 2)
    o["antenna_to_screws_mm"] = round(ant.distance(b.screw_metal()), 2)
    o["antenna_to_wires_mm"] = round(ant.distance(envs["ld_wires"]), 2)
    # radar wires rising across the S2's bare face to the VBUS edge (core + insulation 0.32 mm)
    yr = b.s2_y1 + p.wire_y
    z_lo, z_hi = b.zc + p.comb_z[0] - 3.0, b.zc + p.pin_w - 0.6
    risers = [cq.Solid.makeCylinder(0.32, z_hi - z_lo, V(b.s2_x0 + u, yr, z_lo), V(0, 0, 1)) for u in p.pins_u]
    rs = risers[0].fuse(*risers[1:])
    o["risers_x_body"] = vol(rs, body)
    o["risers_x_s2"] = vol(rs, mods["s2mini"])
    o["antenna_to_risers_mm"] = round(ant.distance(rs), 2)
    o["risers_gap_mm"] = round(min(risers[i].distance(risers[i + 1]) for i in range(3)), 2)
    # S2 + plug + cable + risers taken out of the open back along -Y; lid pulled off the wall plane
    sp = mods["s2mini"].fuse(envs["usb_overmold"]).fuse(cab).fuse(rs).fuse(envs["s2_buttons"])
    o["slide_s2_plug_risers_buttons"] = [(d, vol(sp.translate(V(0, -d, 0)), body)) for d in (0.5, 2, 4, 8, 12)]
    o["button_groove"] = b.btn_groove_info
    o["slide_lid"] = [(d, vol(lid.translate(V(0, -d, 0)), body)) for d in (0.2, 0.5, 1.0, 1.5, 2.0, 3.0)]
    # plate pushed into the body: the flange bears on the rebate at once (expected > 0 from 0.05 mm)
    o["push_lid_in"] = [(d, vol(lid.translate(V(0, d, 0)), body)) for d in (0.05, 0.2)]
    body0 = None
    if p.guides:
        body0, _ = BoxS2(PS2(open_window=open_window, guides=False)).build()
        g = body.cut(body0)
        o["comb_vol"] = round(g.Volume(), 1)
        o["comb_gap_mm"] = {k: round(g.distance(v), 2) for k, v in
                            (("s2mini", mods["s2mini"]), ("ld2410c", mods["ld2410c"]),
                             ("usb_overmold", envs["usb_overmold"]), ("risers", rs))}
        o["comb_to_antenna_mm"] = round(g.distance(ant), 2)
        o["comb"] = b.comb_info
    mesh_checks(o, "s2" + ("_open" if open_window else ""), body, lid, body0)
    return b, o


def xiao_case(open_window):
    b = BoxSdb(PS(open_window=open_window))
    body, lid = b.build()
    mods = b.modules(LD_STEP)                      # header-less radar
    envs = b.envelopes()
    envs.pop("ld_header")                          # desoldered
    cab = b.usb_cable()
    o = {"body_x_lid": vol(body, lid)}
    for k, m in mods.items():
        o[f"{k}_x_body"] = vol(m, body)
        o[f"{k}_x_lid"] = vol(m, lid)
    for k, e in envs.items():
        o[f"env_{k}_x_body"] = vol(e, body)
        o[f"env_{k}_x_lid"] = vol(e, lid)
    o["xiao_x_ld"] = vol(mods["xiao"], mods["ld2410c"])
    o["gap_xiao_ld_mm"] = round(mods["xiao"].distance(mods["ld2410c"]), 2)
    ant = mods["antenna"]
    for k in ("xiao", "ld2410c"):
        o[f"keepout_{k}_mm"] = round(ant.distance(mods[k]), 2)
    for k in ("xiao_wires", "ld_wires", "usb_overmold", "usb_shell"):
        o[f"keepout_{k}_mm"] = round(ant.distance(envs[k]), 2)
    o["usb_cable_x_body"] = vol(cab, body)
    o["usb_cable_pinch_by_lid"] = vol(cab, lid)              # tongue squeeze, expected > 0
    o["usb_overmold_x_ld"] = vol(envs["usb_overmold"], mods["ld2410c"])
    o["usb_overmold_x_xiao"] = vol(envs["usb_overmold"], mods["xiao"])
    o["xiao_wires_x_ld"] = vol(envs["xiao_wires"], mods["ld2410c"])
    # XIAO + plug + cable taken out of the open back along -Y (cable leaves through the slot)
    xp = mods["xiao"].fuse(envs["usb_overmold"]).fuse(cab)
    o["slide_xiao_plug"] = [(d, vol(xp.translate(V(0, -d, 0)), body)) for d in (0.5, 2, 4, 8, 12, 20)]
    o["rib_stop_vol"] = vol(mods["xiao"].translate(V(0.3, 0, 0)), lid)        # plate rib stops it, > 0
    o["slide_lid"] = [(d, vol(lid.translate(V(0, -d, 0)), body)) for d in (0.2, 0.5, 1.0, 1.5, 2.0, 3.0)]
    o["push_lid_in"] = [(d, vol(lid.translate(V(0, d, 0)), body)) for d in (0.05, 0.2)]
    mesh_checks(o, "xiao" + ("_open" if open_window else ""), body, lid)
    return b, o


res = {}
for nm, fn in (("A_s2", s2_case), ("B_xiao", xiao_case)):
    for ow in (False, True):
        b, o = fn(ow)
        res[nm + ("_open-window" if ow else "")] = o
    res[nm + "_report"] = b.report()
print(json.dumps(res, indent=1))
