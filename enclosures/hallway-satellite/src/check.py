"""Fit checks for the hallway satellite (HLK-LD2450 alone), both versions, radome and open window.
Radar modelled without its header (desoldered, cores straight in the pad holes).

usage: check.py <HLK-LD2450.step> <scratch dir>
"""
import json
import sys

import numpy as np

import cadquery as cq
import trimesh

from gen import BoxSat, PS

V = cq.Vector
LD_STEP, SP = sys.argv[1], sys.argv[2]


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


def case(side, open_window):
    b = BoxSat(PS(side=side, open_window=open_window))
    p = b.p
    body, lid = b.build()
    ld = b.ld_module(LD_STEP)                               # header-less radar
    env = b.envelopes()["pad_joints"]
    jacket = b.cable()
    o = {"body_x_lid": vol(body, lid), "ld_x_body": vol(ld, body), "ld_x_lid": vol(ld, lid),
         "pad_joints_x_body": vol(env, body), "pad_joints_x_lid": vol(env, lid),
         "jacket_pinch_by_body": vol(jacket, body),          # end wall grip, expected > 0 (small)
         "jacket_x_lid": vol(jacket, lid), "jacket_x_ld": vol(jacket, ld),
         "jacket_end_to_web_mm": round(jacket.distance(body.intersect(
             b.world(b.box(b.xj - 0.05, b.x_w, -1, 10, -1, 10)))), 3)}
    # the jacket inside the seat, past the end wall: no pinch there (seat r + clr)
    seat_part = jacket.intersect(b.world(b.box(-b.xin + 0.05, b.xj, -1, 10, -1, 10)))
    o["jacket_in_seat_x_body"] = vol(seat_part, body)
    o["gap_ld_lid_mm"] = round(ld.distance(lid), 2)
    blk = body.intersect(b.world(b.seat_block()))
    o["gap_ld_seat_block_mm"] = round(ld.distance(blk), 2)
    # cores as planned
    ws = b.wire_solids()
    o["cores"] = {}
    for k, w in ws.items():
        o["cores"][k] = {"x_body": vol(w, body), "x_lid": vol(w, lid), "x_ld": vol(w, ld),
                         "gap_body_mm": round(w.distance(body), 2), "gap_lid_mm": round(w.distance(lid), 2)}
    ks = list(ws)
    # once they have risen out of the bundle (1.6 mm above the jacket axis), the cores never touch
    free = b.world(b.box(b.x_w, 60, -5, 60, b.zc + 1.6, 60))
    wf = {k: w.intersect(free) for k, w in ws.items()}
    o["cores_min_gap_past_bundle_mm"] = round(min(wf[ks[i]].distance(wf[ks[j]]) for i in range(4) for j in range(i + 1, 4)), 3)
    allw = ws[ks[0]].fuse(*[ws[k] for k in ks[1:]])
    # the plate comes on from the wall side (body pushed onto it): never touches a core
    o["closing_sweep_x_cores"] = max(vol(lid.translate(V(0, -d, 0)), allw) for d in (0.3, 1, 2, 3, 4, 6, 8, 12))
    if p.guides:
        fins = b.world(b.fins())
        o["fins_gap_mm"] = {"ld": round(fins.distance(ld), 2), "pad_joints": round(fins.distance(env), 2),
                            "cores": round(fins.distance(allw), 2)}
        o["fins"] = b.fin_info
        comb = body.intersect(b.world(b.comb()))
        o["comb_gap_mm"] = {"ld": round(comb.distance(ld), 2), "lid": round(comb.distance(lid), 2),
                            "cores": round(comb.distance(allw), 2)}
        o["comb"] = b.comb_info
        lid0 = BoxSat(PS(side=side, open_window=open_window, guides=False)).build()[1]
        cq.exporters.export(lid0, f"{SP}/hs_lid0.stl", tolerance=0.01, angularTolerance=0.1)
    # glue dot: bonds to the body, clear of the plate, inside the back plane
    g = [cq.Solid.makeSphere(r_, V(*c_)) for c_, r_ in b.glue_dots()]
    g = g[0].fuse(*g[1:])
    o["glue_x_lid"], o["glue_x_body"] = vol(g, lid), vol(g, body)
    o["glue_min_y"] = round(min(c_[1] - r_ for c_, r_ in b.glue_dots()), 2)
    # radar way in: from the open back straight in (along +Y), then way_k along the facet axis into its
    # frame. The socket end goes under the two lips sideways, then the header end is pressed in: the
    # lips are left out of this straight-line check
    n = V(0, b.c, -b.s)
    pa = p.ld_l / 2 + p.clr + p.ld_frame
    lips = b.world(b.lbox(p.ld_socket_u[1] - 0.3, pa + 0.2, b.ld_back + 0.05, b.ld_back + 1.1, -50, 50))
    body_nl = body.cut(lips)
    k = b.way_k
    path = [n * (-k * u) for u in np.linspace(0, 1, 7)]
    path += [n * -k + V(0, -dy, 0) for dy in np.linspace(0, b.Db + 6.0, 10)]
    o["radar_way_in_x_body"] = max(vol(ld.translate(v), body_nl) for v in path[1:])
    top = body.intersect(b.world(b.box(-60, 60, -5, 60, b.H - p.wall - 0.6, b.H + 1)))
    o["radar_way_in_gap_seat_block_mm"] = round(min(ld.translate(v).distance(blk) for v in path), 2)
    if p.guides:
        o["radar_way_in_gap_comb_mm"] = round(min(ld.translate(v).distance(comb) for v in path), 2)
    o["radar_way_in_gap_top_wall_mm"] = round(min(ld.translate(v).distance(top) for v in path), 2)
    o["slide_lid"] = [(d, vol(lid.translate(V(0, -d, 0)), body)) for d in (0.2, 0.5, 1.0, 1.5, 2.0, 3.0)]
    tag = f"{side}_{'open' if open_window else 'radome'}"
    up_body = (0.0, -b.c, b.s)                                 # radar facet on the bed
    for nm, s_, up in (("body", body, up_body), ("lid", lid, (0.0, 1.0, 0.0))):
        path_ = f"{SP}/hs_{tag}_{nm}.stl"
        cq.exporters.export(s_, path_, tolerance=0.01, angularTolerance=0.1)
        m = trimesh.load(path_)
        o[f"{nm}_watertight"] = bool(m.is_watertight)
        o[f"{nm}_parts"] = len(m.split(only_watertight=False))
        o[f"{nm}_vol"] = round(s_.Volume(), 1)
        o[f"{nm}_overhang_area_gt45"] = overhang(m, up)
        o[f"{nm}_islands"] = islands(m, up)
    if p.guides:
        isl0 = islands(trimesh.load(f"{SP}/hs_lid0.stl"), (0.0, 1.0, 0.0))
        o["lid_islands_from_fins"] = [v for v in o["lid_islands"] if v not in isl0]
    return b, o


if __name__ == "__main__":
    res = {}
    sides = sys.argv[3:] or ["droite", "gauche"]
    for side in sides:
        for ow in (False, True):
            b, o = case(side, ow)
            res[f"{side}_{'open-window' if ow else 'radome'}"] = o
        res[f"report_{side}"] = b.report()
    print(json.dumps(res, indent=1))
