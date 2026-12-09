"""Fit checks for the WC XIAO case (radar on the right), with / without the satellite cable gland.

usage: check.py <HLK-LD2410C.step> <scratch dir>
"""
import json
import math
import sys

import cadquery as cq
import numpy as np
import trimesh

from gen import BoxXiao, PX

V = cq.Vector
LD_STEP, SP = sys.argv[1], sys.argv[2]


def vol(a, b):
    return round(a.intersect(b).Volume(), 3)


def variant(mirror, hole):
    b = BoxXiao(PX(cable_hole=hole))
    body, lid = b.build()
    mods = b.modules(LD_STEP)
    envs = b.envelopes()
    if mirror:
        # mirrored case; real modules: LD upside down (proper rotation), XIAO shifted, antenna mirrored
        Lx = b.Lx
        mx = lambda s: s.mirror("YZ").translate(V(Lx, 0, 0))
        body, lid = mx(body), mx(lid)
        xc = (b.x_x0 + b.x_x1) / 2
        ld = mx(mods["ld2410c"]).mirror("XY").translate(V(0, 0, 2 * b.z_ld))
        mods = {"ld2410c": ld, "xiao": mods["xiao"].translate(V(Lx - 2 * xc, 0, 0)),
                "antenna": mx(mods["antenna"]), "tape": mx(mods["tape"])}
        envs = {k: mx(v) for k, v in envs.items()}
        envs["xiao_wires"] = b.envelopes()["xiao_wires"].translate(V(Lx - 2 * xc, 0, 0))
        envs["ld_header"] = mx(b.envelopes()["ld_header"]).mirror("XY").translate(V(0, 0, 2 * b.z_ld))
    out = {"body_x_lid": vol(body, lid)}
    for k, m in mods.items():
        out[f"{k}_x_body"] = vol(m, body)
        out[f"{k}_x_lid"] = vol(m, lid)
    for k, e in envs.items():
        out[f"env_{k}_x_body"] = vol(e, body)
        out[f"env_{k}_x_lid"] = vol(e, lid)
    ant = mods["antenna"]
    for k in ("xiao", "ld2410c"):
        out[f"keepout_{k}_mm"] = round(ant.distance(mods[k]), 2)
    for k in ("usb_plug", "usb_overmold", "usb_shell", "xiao_wires"):
        if k in envs:
            out[f"keepout_{k}_mm"] = round(ant.distance(envs[k]), 2)
    if b.p.plug_inside:
        cab = b.usb_cable() if not mirror else b.usb_cable().mirror("YZ").translate(V(b.Lx, 0, 0))
        out["usb_cable_x_body"] = vol(cab, body)
        out["usb_cable_pinch_by_lid"] = vol(cab, lid)          # tongue squeeze, expected > 0
        out["usb_overmold_x_ld"] = vol(envs["usb_overmold"], mods["ld2410c"])
        out["usb_overmold_x_xiao"] = vol(envs["usb_overmold"], mods["xiao"])
        if "fils_couloir" in envs:
            out["fils_x_overmold"] = vol(envs["fils_couloir"], envs["usb_overmold"])
            out["fils_x_usbcable"] = vol(envs["fils_couloir"], cab)
        # XIAO + plug + cable taken out of the open back along -Y (cable leaves through the slot)
        xp = mods["xiao"].fuse(envs["usb_overmold"]).fuse(cab)
        out["slide_xiao_plug"] = [(d, vol(xp.translate(V(0, -d, 0)), body)) for d in (0.5, 2, 4, 8, 12, 20)]
        # the plate rib stops the board sliding toward the antenna (+X here, -X when mirrored)
        sx = -0.3 if mirror else 0.3
        out["rib_stop_vol"] = vol(mods["xiao"].translate(V(sx, 0, 0)), lid)        # expected > 0
    if "cable_couloir" in envs:
        out["keepout_cable_couloir_mm"] = round(ant.distance(envs["cable_couloir"]), 2)
        out["cable_stop_vol"] = vol(envs["cable_couloir"].translate(V(0, 0, -0.3)), body)   # lip stops the jacket, > 0
    if "fils_couloir" in envs:
        out["keepout_fils_couloir_mm"] = round(ant.distance(envs["fils_couloir"]), 2)
        out["fils_x_xiao"] = vol(envs["fils_couloir"], mods["xiao"])
    if "cable_couloir" in envs:
        out["cable_x_xiao"] = vol(envs["cable_couloir"], mods["xiao"])
        out["cable_x_usb_plug"] = vol(envs["cable_couloir"], envs.get("usb_plug", envs.get("usb_overmold")))
    out["wires_x_ld"] = vol(envs["xiao_wires"], mods["ld2410c"])
    out["xiao_x_ld"] = vol(mods["xiao"], mods["ld2410c"])
    # lid pulled straight off the wall plane (-Y): only the snap ridges may rub
    out["slide"] = [(d, vol(lid.translate(V(0, -d, 0)), body)) for d in (0.2, 0.5, 1.0, 1.5, 2.0, 2.5)]
    # plate pushed into the body: the flange bears on the rebate at once (expected > 0 from 0.05 mm)
    out["push_lid_in"] = [(d, vol(lid.translate(V(0, d, 0)), body)) for d in (0.05, 0.2)]
    return b, body, lid, out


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


res = {}
for name, mir, hole in (("radar-right", False, False), ("radar-right_satellite", False, True)):
    b, body, lid, out = variant(mir, hole)
    for nm, s in (("body", body), ("lid", lid)):
        path = f"{SP}/xiao_{name}_{nm}.stl"
        cq.exporters.export(s, path, tolerance=0.01, angularTolerance=0.1)
        m = trimesh.load(path)
        out[f"{nm}_watertight"] = bool(m.is_watertight)
        out[f"{nm}_parts"] = len(m.split(only_watertight=False))
        out[f"{nm}_vol"] = round(s.Volume(), 1)
        # print: body radar facet on the bed (up = -facet normal), plate wall face on the bed (up = +Y)
        th = math.radians(b.p.yaw)
        up = (math.sin(th), -math.cos(th), 0.0) if nm == "body" else (0.0, 1.0, 0.0)
        out[f"{nm}_overhang_area_gt45"] = overhang(m, up)
        out[f"{nm}_islands"] = islands(m, up)
    if hole and b.p.guides:
        g = body.cut(BoxXiao(PX(cable_hole=hole, guides=False)).build()[0])
        mods = b.modules(LD_STEP)
        envs = b.envelopes()
        out["guides_vol"] = round(g.Volume(), 1)
        out["guides_gap_mm"] = {k: round(g.distance(v), 2) for k, v in
                                list(mods.items()) + [(k, envs[k]) for k in ("usb_overmold", "fils_couloir")]}
        out["guides"] = {"hooks_x": b.hooks, "hook_plates_x": b.hook_plates, "channel": b.channel,
                         "ribbon": {k: np.round(v, 2).tolist() for k, v in b.ribbon().items()}}
    res[name] = out
res["report"] = b.report()
print(json.dumps(res, indent=1))
