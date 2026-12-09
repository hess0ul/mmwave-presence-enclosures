"""Fit checks for the hallway-end case (XIAO ESP32-S3 + HLK-LD2450 + N2420), radome and open window.
Radar modelled without its header (desoldered, wires straight on the pads).

usage: check.py <HLK-LD2450.step> <scratch dir> [thin]     (thin: the thin USB cable variant)
Both versions: A (alone) and B (satellite: a bedroom satellite cable into the -X end wall).
"""
import json
import math
import sys

import numpy as np

import cadquery as cq
import trimesh

from gen import BoxCX, PC, THIN_CABLE

V = cq.Vector
LD_STEP, SP = sys.argv[1], sys.argv[2]
EXTRA = THIN_CABLE if sys.argv[3:4] == ["thin"] else {}      # check.py <step> <dir> thin: thin-cable variant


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


def floating(mesh_path, up, dz=0.2):
    """Print check by slicing: a slice polygon that overlaps nothing in the slice just below starts in
    mid-air. Returns [(height, area)]."""
    from shapely.ops import unary_union
    m = trimesh.load(mesh_path)
    up = np.asarray(up, float) / np.linalg.norm(up)
    z_ = np.array([0, 0, 1.0])
    ax = np.cross(up, z_)
    if np.linalg.norm(ax) > 1e-9:
        ang = math.acos(np.clip(up @ z_, -1, 1))
        m.apply_transform(trimesh.transformations.rotation_matrix(ang, ax / np.linalg.norm(ax)))
    elif up @ z_ < 0:
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
    z0, z1 = m.bounds[0][2], m.bounds[1][2]
    prev, bad = None, []
    for z in np.arange(z0 + dz, z1 - 0.05, dz):
        s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None:
            prev = None
            continue
        p2, _ = s.to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -z], [0, 0, 0, 1.0]]))
        cur = list(p2.polygons_full)
        if prev is not None:
            u = unary_union(prev)
            bad += [(round(z - z0, 2), round(pg.area, 2)) for pg in cur
                    if pg.area > 0.05 and pg.intersection(u).area < 0.02 * pg.area]
        prev = cur
    return bad


def case(open_window, satellite=False):
    b = BoxCX(PC(open_window=open_window, satellite=satellite, **EXTRA))
    p = b.p
    body, lid = b.build()
    mods = b.modules(LD_STEP)                       # header-less radar
    envs = b.envelopes()
    cab = b.usb_cable()
    om = envs["usb_overmold"]
    o = {"body_x_lid": vol(body, lid)}
    for k, m in mods.items():
        o[f"{k}_x_body"] = vol(m, body)
        o[f"{k}_x_lid"] = vol(m, lid)
    for k, e in envs.items():
        o[f"env_{k}_x_body"] = vol(e, body)
        o[f"env_{k}_x_lid"] = vol(e, lid)
    o["usb_cable_x_body"] = vol(cab, body)
    o["usb_cable_pinch_by_lid"] = vol(cab, lid)              # tongue squeeze, expected > 0
    o["xiao_x_ld"] = vol(mods["xiao"], mods["ld2450"])
    o["overmold_x_ld"] = vol(om, mods["ld2450"])
    o["overmold_x_xiao"] = vol(om, mods["xiao"])
    o["gap_ld_xiao_mm"] = round(mods["ld2450"].distance(mods["xiao"]), 2)
    o["gap_ld_plug_mm"] = round(mods["ld2450"].distance(om), 2)
    ant = mods["antenna"]
    for k in ("xiao", "ld2450"):
        o[f"keepout_{k}_mm"] = round(ant.distance(mods[k]), 2)
    for k in ("usb_overmold", "usb_shell", "xiao_joints"):
        o[f"keepout_{k}_mm"] = round(ant.distance(envs[k]), 2)
    # radar wires as planned (corner points of the guide routes, straight segments)
    ws = b.wire_solids()
    o["wires"] = {}
    for k, w in ws.items():
        o["wires"][k] = {"x_body": vol(w, body), "x_lid": vol(w, lid), "x_xiao": vol(w, mods["xiao"]),
                         "x_plug": vol(w, om), "gap_body_mm": round(w.distance(body), 2),
                         "gap_plug_mm": round(w.distance(om), 2), "antenna_mm": round(w.distance(ant), 2)}
    ks = list(ws)
    o["wires_min_gap_mm"] = round(min(ws[ks[i]].distance(ws[ks[j]]) for i in range(4) for j in range(i + 1, 4)), 2)
    # shelf of the plate: under the stack, clear of the plug / XIAO / antenna; the plate slides on
    # under the wires (lid pulled back along -Y: never touches them)
    if p.guides:
        sh = b.shelf()
        o["shelf_gap_mm"] = {"plug": round(sh.distance(om), 2), "xiao": round(sh.distance(mods["xiao"]), 2),
                             "antenna": round(sh.distance(ant), 2),
                             "wires": round(min(sh.distance(w) for w in ws.values()), 2)}
        allw = ws[ks[0]].fuse(*[ws[k] for k in ks[1:]])
        o["closing_sweep_x_wires"] = max(vol(lid.translate(V(0, -d, 0)), allw) for d in (0.5, 2, 4, 8, 12, 20))
        lid0 = BoxCX(PC(open_window=open_window, guides=False, satellite=satellite, **EXTRA)).build()[1]
        cq.exporters.export(lid0, f"{SP}/he_lid0.stl", tolerance=0.01, angularTolerance=0.1)
        o["shelf"] = b.shelf_info
    # radar way in: low under the XIAO posts, up along the facet, then into its frame along its axis
    n = V(0, b.c, -b.s)
    t_ = V(0, b.s, b.c)
    ld = mods["ld2450"]
    # (slid up the facet 3.2 mm behind its plane: just clear of the frame, under the XIAO stops)
    path = [V(0, -10.0, -4.2) * (1 - u) + (n * -3.2 + t_ * -4.6) * u for u in np.linspace(0, 1, 9)]
    path += [n * -3.2 + t_ * (-4.6 * (1 - u)) for u in np.linspace(0, 1, 6)]
    path += [n * (-3.2 * (1 - u)) for u in np.linspace(0, 1, 6)]
    # the socket end of the board goes under the two lips sideways, then the header end is pressed in:
    # the lips are left out of this straight-line check
    pa = p.ld_l / 2 + p.clr + p.ld_frame
    lips = b.lbox(p.ld_socket_u[1] - 0.3, pa + 0.2, b.ld_back + 0.05, b.ld_back + 1.1, -50, 50)
    body_nl = body.cut(lips)
    o["radar_way_in_x_body"] = max(vol(ld.translate(v), body_nl) for v in path[:-1])
    posts = [body.intersect(b.box(xc - 1.6, xc + 1.6, 0, b.Dt, b.post_zb - 0.1, b.H - p.wall + 0.05)) for xc in b.posts_x]
    o["radar_way_in_gap_posts_mm"] = round(min(ld.translate(v).distance(q) for v in path for q in posts), 2)
    # XIAO + plug + cable out through the open back; plate off along -Y (only the snap ridges rub)
    xp = mods["xiao"].fuse(om).fuse(cab)
    o["slide_xiao_plug"] = [(d, vol(xp.translate(V(0, -d, 0)), body)) for d in (0.5, 2, 4, 8, 12, 20)]
    o["slide_lid"] = [(d, vol(lid.translate(V(0, -d, 0)), body)) for d in (0.2, 0.5, 1.0, 1.5, 2.0, 3.0)]
    # plate pushed into the body: the flange bears on the rebate at once (expected > 0 from 0.05 mm)
    o["push_lid_in"] = [(d, vol(lid.translate(V(0, d, 0)), body)) for d in (0.05, 0.2)]
    if satellite:
        o.update(sat_checks(b, body, lid, mods, envs, ws, om, ant))
    tag = ("open" if open_window else "radome") + ("_sat" if satellite else "")
    up_body = (0.0, -b.c, b.s)                                 # radar facet on the bed
    for nm, s_, up in (("body", body, up_body), ("lid", lid, (0.0, 1.0, 0.0))):
        path_ = f"{SP}/he_{tag}_{nm}.stl"
        cq.exporters.export(s_, path_, tolerance=0.01, angularTolerance=0.1)
        m = trimesh.load(path_)
        o[f"{nm}_watertight"] = bool(m.is_watertight)
        o[f"{nm}_parts"] = len(m.split(only_watertight=False))
        o[f"{nm}_vol"] = round(s_.Volume(), 1)
        o[f"{nm}_overhang_area_gt45"] = overhang(m, up)
        o[f"{nm}_islands"] = islands(m, up)
        o[f"{nm}_floating_starts"] = floating(path_, up)
    if p.guides:
        isl0 = islands(trimesh.load(f"{SP}/he_lid0.stl"), (0.0, 1.0, 0.0))
        o["lid_islands_from_shelf"] = [v for v in o["lid_islands"] if v not in isl0]
    return b, o


def sat_checks(b, body, lid, mods, envs, ws, om, ant):
    """Version B: satellite jacket in its slot and seat, cores to D0 / D1 and to the LD2450 5V / GND."""
    p = b.p
    o = {}
    jk = b.sat_cable()
    o["sat_jacket_x_body"] = vol(jk, body)
    o["sat_jacket_pinch_by_lid"] = vol(jk, lid)                  # tongue squeeze, expected > 0
    o["sat_jacket_gap_plug_mm"] = round(jk.distance(om), 2)
    o["sat_jacket_antenna_mm"] = round(jk.distance(ant), 2)
    sw = b.sat_wire_solids()
    o["sat_wires"] = {}
    for k, w in sw.items():
        o["sat_wires"][k] = {"x_body": vol(w, body), "x_lid": vol(w, lid), "x_xiao": vol(w, mods["xiao"]),
                             "x_plug": vol(w, om), "x_ld": vol(w, mods["ld2450"]),
                             "gap_body_mm": round(w.distance(body), 2), "gap_lid_mm": round(w.distance(lid), 2),
                             "gap_plug_mm": round(w.distance(om), 2), "antenna_mm": round(w.distance(ant), 2)}
    ks = list(sw)
    o["sat_wires_min_gap_mm"] = round(min(sw[ks[i]].distance(sw[ks[j]]) for i in range(4) for j in range(i + 1, 4)), 2)
    o["sat_to_radar_wires_min_gap_mm"] = {k: round(min(sw[k].distance(w) for w in ws.values()), 2) for k in sw}
    allw = list(sw.values())
    allw = allw[0].fuse(*allw[1:])
    o["sat_closing_sweep_x_wires"] = max(vol(lid.translate(V(0, -d, 0)), allw) for d in (0.5, 2, 4, 8, 12, 20))
    o["sat_ledge"] = b.ledge_info
    led = b.ledge()
    o["sat_ledge_gap_mm"] = {"plug": round(led.distance(om), 2), "xiao": round(led.distance(mods["xiao"]), 2),
                             "data_cores": round(min(led.distance(sw[k]) for k in ("TX", "RX")), 2)}
    return o


res = {}
for ow, sat in ((False, False), (True, False), (False, True), (True, True)):
    b, o = case(ow, sat)
    res[("open-window" if ow else "radome") + (" B" if sat else " A")] = o
res["report_B"] = b.report()
print(json.dumps(res, indent=1))
