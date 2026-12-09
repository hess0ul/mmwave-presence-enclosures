"""Fit checks for the bedroom corner satellite, three cable exits.

usage: check.py <HLK-LD2410C.step> <scratch dir>
"""
import json
import math
import sys

import numpy as np

import cadquery as cq
import trimesh

from gen_corner import BoxCoin, PCo

V = cq.Vector
LD_STEP, SP = sys.argv[1], sys.argv[2]


def vol(a, b):
    return round(a.intersect(b).Volume(), 3)


def overhang(mesh, up, limit=45.0):
    """Area (mm2) of downward faces leaning more than `limit` deg from vertical, bed layer excluded,
    for the print orientation `up`; and the largest single such face."""
    up = np.asarray(up, float) / np.linalg.norm(up)
    nz = mesh.face_normals @ up
    z = mesh.triangles_center @ up
    lean = np.degrees(np.arcsin(np.clip(-nz, -1, 1)))          # 0 = vertical wall, 90 = flat ceiling
    bad = (nz < 0) & (lean > limit + 0.5) & (z > z.min() + 0.05)
    return round(float(mesh.area_faces[bad].sum()), 1)


def islands(mesh, up, tol=0.01):
    """Vertices that are a strict local low point for the print orientation `up` (every neighbour
    higher), bed layer excluded: a part of the print that would start in mid-air."""
    up = np.asarray(up, float) / np.linalg.norm(up)
    h = mesh.vertices @ up
    lo = h.min()
    out = []
    for i, nb in enumerate(mesh.vertex_neighbors):
        if h[i] > lo + 0.2 and nb and all(h[j] > h[i] + tol for j in nb):
            out.append(np.round(mesh.vertices[i], 2).tolist())
    return out


res = {}
for cab in ("gauche", "droite", "bas"):
    b = BoxCoin(PCo(cable=cab))
    body, lid = b.build()
    mods = {"ld2410c": b.ld_module(LD_STEP), "ld_board": b.ld_board()}
    envs = b.envelopes()
    cable = b.cable_solid()
    o = {"body_x_lid": vol(body, lid)}
    for k, m in list(mods.items()) + list(envs.items()):
        o[f"{k}_x_body"] = vol(m, body)
        o[f"{k}_x_lid"] = vol(m, lid)
    o["cable_x_ld"] = vol(cable, mods["ld_board"].fuse(envs["ld_back"]))
    o["cable_x_body"] = vol(cable, body)                        # 0: the jacket slides in freely
    o["cable_x_lid"] = vol(cable, lid)                          # 0: the seat is in the body only
    o["cable_gap_body_mm"] = round(cable.distance(body), 2)
    # the jacket stays inside the case outline (never between the case and a wall or the ceiling)
    beyond = cq.Solid.makeBox(200, 100, 100, V(-100, -100, -90)).fuse(cq.Solid.makeBox(100, 200, 100, V(-100, -100, -90))) \
        .fuse(cq.Solid.makeBox(200, 200, 100, V(-100, -100, 0)))
    o["cable_beyond_faces"] = vol(cable, beyond)               # expected 0
    # stop: the jacket pushed 0.3 mm further in hits the web
    push = V(-0.3, 0, 0) if cab == "gauche" else V(0, -0.3, 0) if cab == "droite" else V(0, 0, 0.3)
    o["jacket_stop_vol"] = vol(cable.translate(push), body)    # expected > 0
    # plate pushed into the body: it bears on the rim at once (expected > 0 from 0.05 mm)
    o["push_plate_in"] = [(d, vol(body.translate(V(0, 0, d)), lid)) for d in (0.05, 0.2)]
    # body pulled down off the plate: only the snap ridges may rub; the cable leaves the notch
    o["slide_body"] = [(d, vol(body.translate(V(0, 0, -d)), lid)) for d in (0.3, 0.8, 1.5, 2.5, 3.5, 5.0)]
    # radar face reaches neither wall nor ceiling
    o["min_wall_gap_board_mm"] = round(min(
        mods["ld_board"].distance(cq.Solid.makeBox(1, 100, 100, V(-1, -50, -90))),
        mods["ld_board"].distance(cq.Solid.makeBox(100, 1, 100, V(-50, -1, -90)))), 2)
    for nm, s in (("body", body), ("lid", lid)):
        path = f"{SP}/coin_{cab}_{nm}.stl"
        cq.exporters.export(s, path, tolerance=0.01, angularTolerance=0.1)
        m = trimesh.load(path)
        o[f"{nm}_watertight"] = bool(m.is_watertight)
        o[f"{nm}_parts"] = len(m.split(only_watertight=False))
        o[f"{nm}_vol"] = round(s.Volume(), 1)
    # print orientations: body radar face on the bed (up = -n), plate ceiling face on the bed (up = -z)
    mb = trimesh.load(f"{SP}/coin_{cab}_body.stl")
    o["body_overhang_area_gt45"] = overhang(mb, -np.array(b.n.toTuple()))
    ml = trimesh.load(f"{SP}/coin_{cab}_lid.stl")
    o["lid_overhang_area_gt45"] = overhang(ml, (0.0, 0.0, -1.0))
    o["body_islands"] = islands(mb, -np.array(b.n.toTuple()))
    o["lid_islands"] = islands(ml, (0.0, 0.0, -1.0))
    # wire guides: the radar slides down the slope into its frame (from 7 mm up the slope, 2.4 mm
    # out of the frame) past the exit comb / along the bottom comb; board + back parts only
    ld_env = mods["ld_board"].fuse(envs["ld_back"])
    delta = b.w * (-7.0) - b.n * 2.4
    body0, lid0 = BoxCoin(PCo(cable=cab, guides=False)).build()
    if cab != "bas":                                           # fins of the plate above the pad row
        o["fins_gap_ld_mm"] = round(mods["ld2410c"].distance(lid.cut(lid0)), 2)
    guides = body.cut(body0)
    cq.exporters.export(body0, f"{SP}/coin_{cab}_body0.stl", tolerance=0.01, angularTolerance=0.1)
    isl0 = islands(trimesh.load(f"{SP}/coin_{cab}_body0.stl"), -np.array(b.n.toTuple()))
    o["body_islands_from_guides"] = [v for v in o["body_islands"] if v not in isl0]   # expected []
    o["insert_sweep_x_guides"] = max(vol(ld_env.translate(delta * t), guides) for t in (0.0, 0.1, 0.3, 0.5, 0.7, 1.0))
    o["insert_sweep_gap_guides_mm"] = round(min(ld_env.translate(delta * t).distance(guides)
                                                for t in (0.0, 0.1, 0.3, 0.5, 0.7, 1.0)), 2)
    o["guides"] = {"comb": {k: (np.round(v, 2).tolist() if not isinstance(v, (int, float)) else round(v, 2))
                            for k, v in b.comb.items()},
                   "fins": {k: np.round(v, 2).tolist() for k, v in getattr(b, "fins", {}).items()}}
    o["report"] = b.report()
    res[cab] = o
print(json.dumps(res, indent=1))
