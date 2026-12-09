"""Guide scenes + wire table for the bedroom corner satellite (LD2410C, three cable exits).

usage: python build_bedroom.py <out dir>
writes <out>/*.json (scenes), <out>/meshes/*.stl, <out>/wires.json, <out>/scenes.txt
"""
import json
import math
import os
import sys

import cadquery as cq
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "enclosures", "bedroom-corner", "src"))
sys.path.insert(0, HERE)
from gen_corner import BoxCoin, PCo                              # noqa: E402
from parts import ld2410c, rigid, apply, WIRE                            # noqa: E402
from scene import Scene, cam, fit_cam, bbox_pts, fillet_path, path_len   # noqa: E402
from wires import untangle, scene_obstacles, solids_to_meshes, resample_path             # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
V = cq.Vector

CORE = {"VCC": WIRE["5V"], "GND": WIRE["GND"], "TX": WIRE["TX"], "RX": WIRE["RX"]}
TXT = {"VCC": "#fff", "GND": "#fff", "TX": "#222", "RX": "#222"}
BRD = {"RX": "#666"}
JACKET, COPPER, SOLDER = "#3b3b3b", "#c8ccd0", "#d4d7da"
PLA, LID = "#f3f1ec", "#d9d5cc"
WALL, CEIL, BENCH = "#e9e6e0", "#f4f2ee", "#cfd8d3"
R_CORE = 0.32          # UL2464 4C 30 AWG, 2.5 mm overall: cores ~0.65 mm over insulation
R_CU = 0.15            # 7 x 0.10 mm tinned strands: ~0.30 mm
R_JACK = 1.25
BARE = 2.5             # stripped end: 1.0 through the PCB + 1.5 for the solder, trimmed after
SLACK = 3.0            # extra core length, so nothing pulls when the LD goes into its frame
NAMES = {"gauche": "left", "droite": "right", "bas": "down"}


def face_matrix(b):
    return rigid(np.column_stack([b.u.toTuple(), b.n.toTuple(), b.w.toTuple()]), b.M.toTuple())


def ld_matrix(b):
    """LD2410C model frame -> world, same placement as BoxCoin.ld_module()."""
    p = b.p
    T = rigid(np.eye(3), (0, -(p.front + 3.49), b.b_board + p.ld_h / 2))
    R = np.eye(4) if b.hdr_up else rigid(np.diag([-1, 1, -1]), (0, 0, 0))
    return face_matrix(b) @ T @ R


# bench: LD2410C back side up (back face at z = 0), pad row toward the viewer (-y)
BENCH_M = rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (0, 0, 2.49))


def npv(v):
    return np.array(v.toTuple() if hasattr(v, "toTuple") else v, float)


def tr(M, pts):
    return [(M @ np.append(np.asarray(p, float), 1.0))[:3] for p in pts]


# ---------------------------------------------------------------- core routes
def core_routes(b, ld):
    """Centre line of each core, from inside the jacket end to the antenna side of its pad (world).
    The cores leave the jacket, bend in the notch relief toward the cavity, run as a flat ribbon
    under the ceiling plate (left / right) or above the bottom end wall (down), and enter their
    hole from the back of the board."""
    p = b.p
    c = b.cable_c                                                             # jacket axis off the faces
    k = c - p.cable_d / 2                                                     # inset from the first design
    n = npv(b.n)
    u = npv(b.u)
    if p.cable == "bas":
        J = np.array([c, c, -b.zc + p.end + p.jacket_in])                   # jacket end (top)
        axis = np.array([0, 0, 1.0])                                          # cores leave upward
        relief = np.array([2.45 + k, 2.45 + k, J[2] + p.stop_t + 1.4])       # past the web, in the relief
        ribbon = np.array([5.2, 5.2, J[2] + p.stop_t + 0.9])                  # ribbon start, above the post
        side = u                                                              # ribbon spreads across
    else:
        x_in = b.xa - p.end
        J = np.array([x_in - p.jacket_in, c, -c])
        axis = np.array([-1.0, 0, 0])
        relief = np.array([J[0] - p.stop_t - 1.6, 2.25 + k, -2.75 - k / 2])  # z - k / 2: lower, the loose cores
        # of the seat picture would clip the comb
        ribbon = np.array([J[0] - p.stop_t - 3.2, 4.6, -3.4])
        side = np.array([-1.0, 0, 0])
        if p.cable == "droite":
            sw = lambda a: np.array([a[1], a[0], a[2]])
            J, axis, relief, ribbon, side = sw(J), sw(axis), sw(relief), sw(ribbon), sw(side)
    # order across the ribbon = order of the pads seen from the jacket
    names = ["TX", "RX", "GND", "VCC"]
    names.sort(key=lambda k: float(np.dot(ld.anchors[k] - ribbon, side)))
    # 2 x 2 bundle in the jacket and through the slot of the stop (cores 0.65 apart, never inside each
    # other), fanned out in the relief toward their place in the ribbon
    u1 = unit3(np.cross(axis, (0, 0, 1.0))) if abs(axis[2]) < 0.5 else np.array([1.0, 0, 0])
    u2 = unit3(np.cross(axis, u1))
    # place in the 2 x 2 bundle so that no core crosses another on its way out: left / right, the cores
    # turn into the cavity one after the other (first slot first: on that side of the bundle); down,
    # they spread across the radar face
    quad = [u1 * a_ + u2 * b_ for a_ in (-0.325, 0.325) for b_ in (-0.325, 0.325)]
    if p.cable == "bas":
        quad.sort(key=lambda q_: (round(float(np.dot(q_, side)), 3), -float(np.dot(q_, (1.0, 1.0, 0)))))
    else:
        turn = np.array([0, 1.0, 0]) if p.cable == "gauche" else np.array([1.0, 0, 0])
        quad.sort(key=lambda q_: (-round(float(np.dot(q_, turn)), 3), float(q_[2])))
    routes, wps = {}, {}
    g = getattr(b, "comb", None)
    for i, name in enumerate(names):
        s = (i - 1.5) * 0.75                                                  # 0.75 mm apart in the ribbon
        q = quad[i]
        pad = ld.anchors[name]
        front = ld.anchors[name + "_front"]
        head = [J - axis * 1.0 + q, J + q, J + axis * (p.stop_t + 0.3) + q, relief + side * s * 0.5 + q * 0.6]
        if g is None:                                                         # no guides
            mid = [ribbon + side * s, pad - n * 2.4]
        elif p.cable == "bas":
            # down behind the comb on the bottom rail, through its slot, out toward the pad
            a = float(np.dot(pad - npv(b.M), u))
            d_c = g["d_floor"] + 1.6
            at = lambda d_, b_: npv(b.local_to_world(a, -d_, b_))
            mid = [at(d_c + 0.5, g["b"][1] + 1.0), at(d_c, g["b"][0] - 0.6), pad - n * 1.6]
        else:
            # through the slot of the exit comb (in pad order), straight to the fins above the pad
            zc = g["z_floor"] + R_CORE + 0.03
            c_in = np.array([g["x"][i], g["y"][0] - 1.0, zc])
            c_out = np.array([g["x"][i], g["y"][1] + 1.0, zc])
            if p.cable == "droite":
                c_in, c_out = c_in[[1, 0, 2]], c_out[[1, 0, 2]]
            # rise straight out of the pad, between the fins of the plate, to past their end
            t_up = ((pad[0] + pad[1]) / math.sqrt(2) - b.fins["s"][0] + 0.35) / (-n[2] * math.sqrt(2))
            mid = [c_in, c_out, pad - n * t_up]
        pts = head + mid + [pad - n * 0.6, pad, front + n * 0.9]
        routes[name] = fillet_path(pts, r=0.7 if g is not None else 1.6, seg=8)
        wps[name] = pts
    core_routes.wps = wps
    return J, axis, routes


def guide_pins(b):
    """Points held by the wire guides of the body (in their slot): mask function, or None."""
    g = getattr(b, "comb", None)
    if g is None:
        return None
    p = b.p
    if p.cable == "bas":
        M, u, n, w = npv(b.M), npv(b.u), npv(b.n), npv(b.w)
        a0, a1 = min(g["a"]) - 1.0, max(g["a"]) + 1.0

        def pin(X):
            Q = np.asarray(X) - M
            a, d, bb = Q @ u, -(Q @ n), Q @ w
            return (a > a0) & (a < a1) & (bb > g["b"][0] - 0.5) & (bb < g["b"][1] + 0.5) & \
                (d > g["d_floor"] - 0.5) & (d < g["d_top"] + 0.5)
        return pin
    lo = np.array([min(g["x"]) - 1.0, g["y"][0] - 0.5, g["z_floor"] - 0.5])
    hi = np.array([max(g["x"]) + 1.0, g["y"][1] + 0.5, -p.lid + 0.5])
    if p.cable == "droite":
        lo, hi = lo[[1, 0, 2]], hi[[1, 0, 2]]
    return lambda X: np.all((np.asarray(X) > lo) & (np.asarray(X) < hi), axis=1)


def separate(routes, obstacles, b=None):
    """Final core paths: pushed out of each other and >= 0.25 mm from the parts, ends kept (jacket
    end, through-hole in the radar). Where a guide holds the cores (a slot each), the path stays as
    designed: the parts before and after it are untangled on their own, that passage as fixed ends."""
    names = list(routes)
    pin = guide_pins(b) if b is not None else None
    if pin is None:
        out = untangle([routes[k] for k in names], [R_CORE] * len(names), obstacles=obstacles, end0=0.6, end1=3.6,
                       obstacle_margin=0.26)
        return {k: list(v) for k, v in zip(names, out)}
    heads, mids, tails = [], [], []
    for k in names:
        P = resample_path(routes[k])
        idx = np.where(pin(P))[0]
        i0, i1 = int(idx[0]), int(idx[-1])
        assert np.all(np.diff(idx) == 1), k                 # one passage through the guide
        heads.append(P[:i0 + 1])
        mids.append(P[i0:i1 + 1])
        tails.append(P[i1:])
    rr = [R_CORE] * len(names)
    hs = untangle(heads, rr, obstacles=obstacles, end0=0.6, end1=0.2, obstacle_margin=0.26)
    ts = untangle(tails, rr, obstacles=obstacles, end0=0.2, end1=3.6, obstacle_margin=0.26)
    return {k: list(h[:-1]) + list(m) + list(t[1:]) for k, h, m, t in zip(names, hs, mids, ts)}


def unit3(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def bez3(a, da, b, db, length, n=40):
    """Smooth wire a -> b, leaving a along da and arriving at b along -db, curve length ~ length."""
    a, b, da, db = np.asarray(a, float), np.asarray(b, float), unit3(da), unit3(db)
    t = np.linspace(0, 1, n)[:, None]

    def curve(h):
        return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * (a + da * h) + 3 * (1 - t) * t ** 2 * (b + db * h) + t ** 3 * b
    lo, hi = 0.05, 80.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if path_len(curve(mid)) < length else (lo, mid)
    return list(curve(lo))


def trim_path(pts, a=1.0, b=1.9):
    """Core as drawn: from the jacket end (a mm in) to the back face of its pad (b mm before the end,
    which is past the antenna face)."""
    P = np.asarray(pts, float)
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    keep = (s_ >= a) & (s_ <= s_[-1] - b)
    return P[keep]


def free_length(pts):
    """Insulated length from the jacket end to the back face of the pad."""
    return path_len(trim_path(pts))


def clearance(routes, solids, skip_start=4, skip_end=3):
    """Smallest gap (mm) between each core surface and the given solids, wire ends excluded."""
    meshes = []
    for i, s in enumerate(solids):
        f = os.path.join(OUT, f"_clr{i}.stl")
        cq.exporters.export(s, f, tolerance=0.02, angularTolerance=0.15)
        meshes.append(trimesh.load(f))
        os.remove(f)
    best = {}
    for name, pts in routes.items():
        P = np.asarray(pts)
        seg = []
        for a, c in zip(P[skip_start:-skip_end - 1], P[skip_start + 1:-skip_end]):
            k = max(1, int(np.linalg.norm(c - a) / 0.3))
            seg += [a + (c - a) * t / k for t in range(k)]
        seg = np.array(seg)
        d = min(float((-trimesh.proximity.ProximityQuery(m).signed_distance(seg)).min()) for m in meshes)
        best[name] = round(d - R_CORE, 2)
    return best


# ---------------------------------------------------------------- scene helpers
def room(sc, x=150, y=150, z=120):
    sc.d["light"] = {"key": [1.0, 0.45, -0.5], "ground": "#e9e5dd", "hemi": 1.0, "ambient": 0.3}
    sc.block((x / 2, -1.5, -z / 2), (x, 3, z), WALL)
    sc.block((-1.5, y / 2, -z / 2), (3, y, z), WALL)
    sc.block((x / 2, y / 2, 1.5), (x, y, 3), CEIL)


def bench(sc, z=-1.0, size=260):
    sc.block((0, 0, z - 1.0), (size, size, 2.0), BENCH)


def cable_far(b, drop=0.0):
    """Jacket centre line: from its end inside the case to far along the room corner. `drop`
    lowers the case end (body not pushed up yet)."""
    p = b.p
    r = b.cable_c                                                             # jacket axis off the faces
    if p.cable == "bas":
        e = -b.zc + p.end + p.jacket_in - drop
        return [np.array([r, r, e]), np.array([r, r, -b.zc - 110])]
    e = b.xa - p.end - p.jacket_in
    if drop:
        pts = [np.array([e, r, -r - drop]), np.array([b.xa + 4, r, -r - drop]),
               np.array([b.xa + 22, r, -r - drop * 0.35]), np.array([b.xa + 45, r, -r]),
               np.array([b.xa + 120, r, -r])]
    else:
        pts = [np.array([e, r, -r]), np.array([b.xa + 120, r, -r])]
    if p.cable == "droite":
        pts = [np.array([a[1], a[0], a[2]]) for a in pts]
    return pts


GLUE = "#efe7cf"


def glue_dot(b):
    """Hot glue where the jacket end meets the stop web, on the open side of the seat (toward the room
    corner), kept inside the back faces of the case: (centre, radius) spheres, world."""
    p = b.p
    k = b.cable_c - p.cable_d / 2                                             # inset of the jacket axis
    if p.cable == "bas":
        z = b.seat["zj"]
        return [((0.75 + k, 0.75 + k, z + 0.35), 0.6), ((0.46 + k, 1.7 + k, z + 0.5), 0.45),
                ((1.7 + k, 0.46 + k, z + 0.5), 0.45)]
    x = b.seat["xj"]
    dots = [((x - 0.35, 0.75 + k, -0.75 - k), 0.6), ((x - 0.5, 1.7 + k, -0.46 - k), 0.45),
            ((x - 0.5, 0.46 + k, -1.7 - k), 0.45)]
    if p.cable == "droite":
        dots = [((c[1], c[0], c[2]), r) for c, r in dots]
    return dots


def glue_check(b, body, lid):
    """Overlap of the glue dot with the plate (must be 0) and with the body (bond, > 0); the glue must
    also stay inside the back faces (x, y >= 0, z <= 0)."""
    sph = [cq.Solid.makeSphere(r, V(*c)) for c, r in glue_dot(b)]
    assert all(min(c[0] - r, c[1] - r) >= 0 and c[2] + r <= 0 for c, r in glue_dot(b))
    g = sph[0].fuse(*sph[1:])
    return round(g.intersect(lid).Volume(), 3), round(g.intersect(body).Volume(), 3)


def screw(x, y, z_head, L=16.0):
    head = cq.Solid.makeCone(3.0, 1.5, 1.5, V(x, y, z_head), V(0, 0, 1))
    return head.fuse(cq.Solid.makeCylinder(1.5, L, V(x, y, z_head + 1.5), V(0, 0, 1)))


def solder_blobs(sc, ld, names, n):
    for k in names:
        sc.sphere(ld.anchors[k + "_front"] + n * 0.25, SOLDER, radius=0.58)


ROOM_VIEW = np.array([1.0, 1.0, -0.62])        # from the corner toward the camera, inside the room
TOP_VIEW = np.array([-0.38, -0.3, 1.0])        # above, corner side: into the open top, onto the board back
INSERT_VIEW = np.array([-0.1, -0.1, 1.0])      # nearly straight down: the slide down the slope stays visible
table, scenes = {}, []


def save(sc):
    scenes.append(sc.save())


for cab, tag in NAMES.items():
    b = BoxCoin(PCo(cable=cab))
    body, lid = b.build()
    Mld = ld_matrix(b)
    ld = ld2410c().placed(Mld)
    n = npv(b.n)
    J, axis, routes = core_routes(b, ld)
    obst = solids_to_meshes([body, lid, ld.solids["pcb"][0], ld.solids["parts"][0]], OUT)
    routes = separate(routes, obst, b)
    # routes are resampled every 0.25 mm: skip 0.6 mm in the jacket end, 3.6 mm through the radar
    clr = clearance(routes, [body, lid, ld.solids["pcb"][0], ld.solids["parts"][0]], skip_start=3, skip_end=15)
    free = {k: free_length(v) for k, v in routes.items()}
    cut = {k: int(math.ceil(v + SLACK + BARE)) for k, v in free.items()}
    table[tag] = {"routed_mm": {k: round(v, 1) for k, v in free.items()}, "cut_mm": cut,
                  "jacket_strip_mm": max(cut.values()), "bare_mm": BARE, "slack_mm": SLACK,
                  "clearance_mm": clr, "glue_x_plate_body_mm3": glue_check(b, body, lid), "box": b.report()}
    order = sorted(routes, key=lambda k: free[k])

    Mb = BENCH_M @ np.linalg.inv(Mld)                                      # world -> bench

    # installed, from the room
    sc = Scene(f"bedroom_{tag}_installed", OUT, None)
    room(sc)
    sc.mesh(body, PLA).mesh(lid, LID)
    sc.tube(cable_far(b), JACKET, radius=R_JACK, soft=0.25)
    sc.d["camera"] = fit_cam(bbox_pts(body) + bbox_pts(lid), ROOM_VIEW, margin=1.9,
                             target=(b.xa * 0.42, b.xa * 0.42, -b.zc * 0.55))
    save(sc)

    # cable end prepared on the bench (straight cores, cut lengths)
    sc = Scene(f"bedroom_{tag}_cable", OUT, None)
    bench(sc, z=-R_JACK)
    sc.tube([(-40, 0, 0), (0, 0, 0)], JACKET, radius=R_JACK, soft=0.25)
    Lmax = max(cut.values())
    ys = {k: (1.5 - i) * 3.2 for i, k in enumerate(sorted(routes, key=lambda k: -cut[k]))}
    for i, k in enumerate(sorted(routes, key=lambda k: -cut[k])):
        y, L = ys[k], cut[k]
        pts = fillet_path([(-1.5, y * 0.1, 0), (0.0, y * 0.12, 0), (4.5, y, 0), (L - BARE, y, 0)], r=2.5)
        sc.tube(pts, CORE[k], radius=R_CORE)
        sc.tube([(L - BARE, y, 0), (L, y, 0)], COPPER, radius=R_CU)
        sc.label((L, y, 0), f"{k}  {L} mm", off=(130 + 40 * (Lmax - L), -18 + 0 * i), bg=CORE[k], color=TXT[k], border=BRD.get(k))
    k0 = min(cut, key=cut.get)
    sc.label((cut[k0] - BARE / 2, ys[k0], 0), f"{BARE:g} mm", off=(-40, 70), bg="#fff", border="#333")
    yd = min(ys.values()) - 6.0
    sc.arrow((0, yd, 0), (Lmax, yd, 0), color="#555", radius=0.18)
    sc.arrow((Lmax, yd, 0), (0, yd, 0), color="#555", radius=0.18)
    sc.label((Lmax / 2, yd, 0), f"{Lmax} mm", off=(0, 40), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-14, yd - 3, 0), (Lmax + 22, max(ys.values()) + 3, 0)], (0.0, -0.4, 1.0),
                             margin=1.04, target=(Lmax / 2 + 6, (yd + max(ys.values())) / 2, 0))
    save(sc)

    # soldered on the bench, cores pre-bent to their final shape
    sc = Scene(f"bedroom_{tag}_soldered", OUT, None)
    ldb = ld2410c().placed(BENCH_M)
    sc.part(ldb)
    for k, pts in routes.items():
        sc.tube(tr(Mb, trim_path(pts)), CORE[k], radius=R_CORE)
    nb = Mb[:3, :3] @ n
    solder_blobs(sc, ldb, routes.keys(), nb)
    Jb, ab = tr(Mb, [J])[0], Mb[:3, :3] @ axis
    sc.tube([Jb, Jb - ab * 10], JACKET, radius=R_JACK, soft=0.25)
    for k in routes:
        sc.label(ldb.anchors[k], k, off=(0, 70), bg=CORE[k], color=TXT[k], border=BRD.get(k))
    allp = [p for pts in routes.values() for p in tr(Mb, pts)] + [Jb - ab * 8] + bbox_pts(ldb.solids["pcb"][0])
    view = (0.2, -0.8, 1.0) if cab != "bas" else (1.0, 0.25, 0.8)
    sc.d["camera"] = fit_cam(allp, view, margin=1.12)
    save(sc)

    # routed in the case, from above the room side (plate not fitted yet)
    sc = Scene(f"bedroom_{tag}_routed", OUT, None)
    sc.mesh(body, PLA)
    sc.part(ld)
    for k, pts in routes.items():
        sc.tube(trim_path(pts), CORE[k], radius=R_CORE)
    cf = cable_far(b)
    sc.tube([cf[0], cf[0] - axis * 24], JACKET, radius=R_JACK, soft=0.25)
    for c, r in glue_dot(b):
        sc.sphere(c, GLUE, radius=r, opacity=0.92)
    sc.d["camera"] = fit_cam(bbox_pts(body) + [cf[0] - axis * 12], TOP_VIEW, margin=1.06)
    save(sc)

    # close-up: each core pushed into its slot of the comb, in pad order
    g = b.comb
    sc = Scene(f"bedroom_{tag}_comb", OUT, None)
    sc.mesh(body, PLA)
    sc.part(ld)
    for k, pts in routes.items():
        sc.tube(trim_path(pts), CORE[k], radius=R_CORE)
    sc.tube([cf[0], cf[0] - axis * 24], JACKET, radius=R_JACK, soft=0.25)
    for c, r in glue_dot(b):
        sc.sphere(c, GLUE, radius=r, opacity=0.92)
    if cab == "bas":
        u = npv(b.u)
        names = sorted(routes, key=lambda k: float(np.dot(ld.anchors[k] - npv(b.M), u)))
        mouths = {k: npv(b.local_to_world(float(np.dot(ld.anchors[k] - npv(b.M), u)), -(g["d_top"] + 0.4),
                                          (g["b"][0] + g["b"][1]) / 2)) for k in names}
        ctr = np.mean(list(mouths.values()), axis=0)
        view, lab = np.array([-0.2, -0.2, 1.0]), (0, -60)            # straight down the corner: no wall in the way
    else:
        names = sorted(routes, key=lambda k: float(np.dot(ld.anchors[k], np.array([-1.0, 0, 0]) if cab == "gauche"
                                                          else np.array([0, -1.0, 0]))))
        ym = (g["y"][0] + g["y"][1]) / 2
        mouths = {k: np.array([x, ym, -b.p.lid + 0.2]) for k, x in zip(names, g["x"])}
        if cab == "droite":
            mouths = {k: v[[1, 0, 2]] for k, v in mouths.items()}
        ctr = np.mean(list(mouths.values()), axis=0)
        view, lab = (np.array([-0.35, -0.55, 1.0]) if cab == "gauche" else np.array([-0.55, -0.35, 1.0])), (0, -60)
    for i, k in enumerate(names):
        sc.label(mouths[k], k, off=(lab[0], lab[1] - 46 * (i % 2)), bg=CORE[k], color=TXT[k], border=BRD.get(k))
    box_ = [ctr + np.array(d_) for d_ in [(-8, -8, -6), (8, 8, 4), (-8, 8, -6), (8, -8, 4)]]
    if cab == "bas":                                       # the stop at the bottom and the pads in view
        box_ += [np.mean([ld.anchors[k] for k in names], axis=0)]
    sc.d["camera"] = fit_cam(box_, view, margin=1.0, target=ctr)
    save(sc)

    if cab != "bas":
        # closed: the fins under the plate drop between the cores just above their pads (plate ghosted)
        sc = Scene(f"bedroom_{tag}_fins", OUT, None)
        sc.mesh(body, PLA)
        sc.mesh(lid, LID, clip=[[0, 0, -1, -b.p.lid - 0.02]])          # plate cut away: its fins only
        sc.part(ld)
        for k, pts in routes.items():
            sc.tube(trim_path(pts), CORE[k], radius=R_CORE)
        pc = np.mean([ld.anchors[k] for k in routes], axis=0)
        sc.d["camera"] = fit_cam([pc + np.array(d_) for d_ in [(-9, -9, -5), (9, 9, 3), (-9, 9, -5), (9, -9, 3)]],
                                 TOP_VIEW, margin=1.0, target=pc)
        save(sc)

    # cable into its seat, radar still out of the case (held above the open top, hanging on its
    # soldered cores). The seat and the slot of the stop are open toward the room corner:
    #   seat_in: jacket end and cores laid in sideways from that side, the cores into the slot;
    #   seat:    jacket slid along its seat until it stops on the web (cores stay in the slot);
    #   glue:    glue dot. Seen from the room-corner side, above.
    w = npv(b.w)
    delta = -w * 7.0 - n * 2.4                     # insert pose: 7 mm up the slope, clear of the frame lips
    wps = core_routes.wps
    ldp = ld.placed(rigid(np.eye(3), delta))                 # the radar waits in the insert pose (next step)
    if cab == "gauche":
        cdir, sv, glift = unit3((0, -1.0, 0)), np.array([0.25, -1.0, 0.9]), np.array([0, -2.5, 3.5])
        v_in = np.array([0.9, -0.8, 0.5])
    elif cab == "droite":
        cdir, sv, glift = unit3((-1.0, 0, 0)), np.array([-1.0, 0.25, 0.9]), np.array([-2.5, 0, 3.5])
        v_in = np.array([-0.8, 0.9, 0.5])
    else:
        cdir, sv, glift = unit3((-1.0, -1.0, 0)), np.array([-1.0, -0.9, 0.35]), np.array([-2.6, -2.6, 0])
        v_in = None
    out_d = np.array([0, 0, 1.0]) if cab != "bas" else axis       # cores leave the relief this way
    seat_paths = {}
    for stage in ("seat_in", "seat", "glue"):
        sc = Scene(f"bedroom_{tag}_{stage}", OUT, None)
        sc.mesh(body, PLA)
        sc.part(ldp)
        solder_blobs(sc, ldp, routes.keys(), n)
        off = cdir * (7.0 if cab != "bas" else 4.5) if stage == "seat_in" else np.zeros(3)
        sh = off + (-axis * 6.0 if stage != "glue" else np.zeros(3))
        seat_paths[stage] = {}
        perp = unit3(np.cross(axis, cdir))
        wl = []
        for k in routes:
            w_ = wps[k]
            head = [w_[0] + sh, w_[1] + sh, w_[2] + off, w_[3] + off]    # 2 x 2 bundle, then fanned out
            if cab == "bas" and stage == "seat_in":     # back in over the stop, into the relief
                head += [w_[3] + axis * 0.6, w_[3] + axis * 2.4]
            pad, front = ldp.anchors[k], ldp.anchors[k + "_front"]
            hp = fillet_path(head, r=1.0)
            rest = cut[k] - BARE - path_len(hp[1:]) - 1.0
            arc = bez3(head[-1], out_d, pad - n * 1.6, -n, max(rest, 2.0))
            P = hp + arc[1:] + [pad, front + n * 0.9]
            wl.append((k, P))
        sep = untangle([P for _, P in wl], [R_CORE] * len(wl), obstacles=scene_obstacles(sc), end0=0.6, end1=3.6,
                       obstacle_margin=0.12)
        for (k, _), P in zip(wl, sep):
            seat_paths[stage][k] = P
            sc.tube(P, CORE[k], radius=R_CORE)
        sc.tube([cf[0] + sh, cf[0] + sh - axis * 30], JACKET, radius=R_JACK, soft=0.25)
        J0 = cf[0]
        if stage == "seat_in":
            if cab == "bas":
                m_ = J0 - axis * 4.0 + perp * 3.2
                sc.arrow(m_ + cdir * 15.0, m_ + cdir * 2.2, radius=0.4)
            else:                                                  # short push, from the jacket into its seat
                m_ = J0 - axis * 3.0
                sc.arrow(m_ + cdir * 5.1, m_ + cdir * 1.0, radius=0.45)
        elif stage == "seat":
            side = np.cross(axis, sv)
            side = side / np.linalg.norm(side) * 2.6
            if side[2] < 0 or (abs(side[2]) < 1e-6 and side @ np.array([1.0, 1.0, 0]) > 0):
                side = -side
            sc.arrow(J0 - axis * 17 + side, J0 - axis * 5 + side, radius=0.4)
        else:
            for c, r in glue_dot(b):
                sc.sphere(c, GLUE, radius=r, opacity=0.95)
            gc = np.mean([np.array(c) for c, _ in glue_dot(b)], axis=0)
            sc.arrow(gc + glift * 2.6 + axis * 4, gc + glift * 0.55 + axis * 0.4, radius=0.3)
        tgt = J0 - axis * 3.0
        box_ = [tgt + np.array(d) for d in [(-9, -9, -7), (9, 9, 7), (-9, 9, -7), (9, -9, 7)]]
        v_ = sv if stage != "seat_in" else (v_in if v_in is not None else unit3(cdir * 0.45 + perp + (-axis) * 0.25))
        sc.d["camera"] = fit_cam(box_, v_, margin=0.95, target=tgt)
        save(sc)
    for stage, ps in seat_paths.items():
        c_ = clearance({k: v for k, v in ps.items()}, [body], skip_start=6, skip_end=3)
        print(tag, stage, "core clearance to the body", c_)
        if min(c_.values()) < 0:
            fb = os.path.join(OUT, "_dbg.stl")
            cq.exporters.export(body, fb, tolerance=0.02, angularTolerance=0.15)
            mb = trimesh.load(fb)
            for k, P in ps.items():
                P = np.asarray(P)
                d = -trimesh.proximity.ProximityQuery(mb).signed_distance(P) - R_CORE
                i = int(d.argmin())
                print("   ", k, "worst at point", i, "/", len(P), np.round(P[i], 2), round(float(d[i]), 2))

    # jacket already in its notch, LD going down the slope into its frame (open top, from above)
    sc = Scene(f"bedroom_{tag}_insert", OUT, None)
    sc.mesh(body, PLA)
    ldp = ld.placed(rigid(np.eye(3), delta))
    sc.part(ldp)
    for k, P in seat_paths["glue"].items():                # cores still loose: same as after the glue
        sc.tube(trim_path(P), CORE[k], radius=R_CORE)
    cf = cable_far(b)
    sc.tube([cf[0], cf[0] - axis * 24], JACKET, radius=R_JACK, soft=0.25)
    for c, r in glue_dot(b):
        sc.sphere(c, GLUE, radius=r, opacity=0.92)
    for a_ in (-13.2, 13.2):
        p0 = npv(b.local_to_world(a_, -6.5, b.b_board - 9.0))
        p1 = npv(b.local_to_world(a_, -5.2, b.b_board + 5.0))
        sc.arrow(p0, p1, radius=0.55)
    sc.d["camera"] = fit_cam(bbox_pts(body) + bbox_pts(ldp.solids["pcb"][0]) + [cf[0] - axis * 12], INSERT_VIEW,
                             margin=1.06)
    save(sc)

    # ceiling plate in the corner, cable notch shown
    sc = Scene(f"bedroom_{tag}_plate", OUT, None)
    room(sc)
    sc.mesh(lid, LID)
    if cab != "bas":
        xm = b.xa - b.p.end - b.p.jacket_in / 2
        tip, tail = np.array([xm, 2.0, -3.4]), np.array([xm, 12.0, -22.0])
        if cab == "droite":
            tip, tail = tip[[1, 0, 2]], tail[[1, 0, 2]]
        sc.arrow(tail, tip, radius=0.6)
    sc.d["camera"] = fit_cam(bbox_pts(lid) + [(14, 14, -26)], ROOM_VIEW, margin=1.25)
    save(sc)

    # body pushed up onto the plate
    drop = 14.0
    sc = Scene(f"bedroom_{tag}_closing", OUT, None)
    room(sc)
    sc.mesh(lid, LID)
    sc.mesh(body.translate(V(0, 0, -drop)), PLA)
    sc.tube(cable_far(b, drop=drop), JACKET, radius=R_JACK, soft=0.25)
    c0 = npv(b.local_to_world(9, 4, b.b_board + 8)) + np.array([0, 0, -drop])
    sc.arrow(c0 + np.array([0, 0, -16]), c0 + np.array([0, 0, -3]), radius=0.7)
    sc.d["camera"] = fit_cam(bbox_pts(body.translate(V(0, 0, -drop))) + bbox_pts(lid), ROOM_VIEW, margin=1.5)
    save(sc)

# ---------------------------------------------------------------- common steps (left variant geometry)
b = BoxCoin(PCo(cable="gauche"))
body, lid = b.build()
inv = b.trsf().inverse


def on_bed(s, dx=0.0, dy=0.0):
    bb = s.BoundingBox()
    return s.translate(V(-(bb.xmin + bb.xmax) / 2 + dx, -(bb.ymin + bb.ymax) / 2 + dy, -bb.zmin))


body_print = on_bed(body.moved(inv).rotate(V(0, 0, 0), V(1, 0, 0), -90), dx=-26)
lid_print = on_bed(lid.rotate(V(0, 0, 0), V(1, 0, 0), 180), dx=26)

# print bed
sc = Scene("bedroom_print", OUT, None)
sc.block((0, 0, -1), (150, 110, 2), "#2f3336")
sc.mesh(body_print, PLA).mesh(lid_print, LID)
sc.d["camera"] = fit_cam(bbox_pts(body_print) + bbox_pts(lid_print), (0, -1.0, 1.05), margin=1.3)
save(sc)

# parts kit
sc = Scene("bedroom_parts", OUT, None)
bench(sc, z=0.0, size=400)
sc.mesh(body_print.translate(V(-24, 6, 0)), PLA)
sc.mesh(lid_print.translate(V(-24, 6, 0)), LID)
ldk = ld2410c(with_header=True).placed(rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (46, 6, 2.49 + 6.0)))
sc.part(ldk)
sc.tube([(-75, -30, R_JACK), (10, -30, R_JACK), (35, -34, R_JACK), (95, -34, R_JACK)], JACKET, radius=R_JACK, soft=0.25)
for i in range(2):
    s = screw(0, 0, 0).rotate(V(0, 0, 0), V(1, 0, 0), 90).translate(V(76 + 9 * i, 14, 3.0))
    sc.mesh(s, "#9aa0a6", metal=0.6, rough=0.35)
sc.d["camera"] = fit_cam([(-75, -36, 0), (95, 28, 0), (-75, 28, 18), (95, -36, 18)], (0, -0.8, 1.0), margin=1.04)
save(sc)

# ceiling plate: screws
sc = Scene("bedroom_plate_screws", OUT, None)
room(sc)
sc.mesh(lid, LID)
for x, y in b.p.screws_xy:
    sc.mesh(screw(x, y, -b.p.lid - 16), "#9aa0a6", metal=0.6, rough=0.35)
    sc.arrow((x, y, -b.p.lid - 34), (x, y, -b.p.lid - 20), radius=0.55)
sc.d["camera"] = fit_cam(bbox_pts(lid) + [(10, 10, -40)], ROOM_VIEW, margin=1.3)
save(sc)

# ceiling plate: double-sided foam tape on its ceiling face (plate upside down on the bench)
top = cq.Workplane(lid).faces(">Z").val()
tape = cq.Workplane("XY").add(top.outerWire()).toPending().offset2D(-1.0).extrude(0.9).val()
for x, y in b.p.screws_xy:
    tape = tape.cut(cq.Solid.makeCylinder(4.4, 4, V(x, y, -1), V(0, 0, 1)))
liner = cq.Workplane("XY").add(top.outerWire()).toPending().offset2D(-1.0).extrude(0.12).val() \
    .translate(V(0, 0, 0.9))
for x, y in b.p.screws_xy:
    liner = liner.cut(cq.Solid.makeCylinder(4.4, 4, V(x, y, -1), V(0, 0, 1)))
liner = liner.cut(cq.Solid.makeBox(40, 60, 10, V(21, -10, -5)))             # one end already peeled
sc = Scene("bedroom_plate_tape", OUT, None)
sc.block((14, 14, -b.p.lid - b.p.skirt_h - 1.0), (220, 220, 2.0), BENCH)
sc.mesh(lid, LID).mesh(tape, "#4a4f57").mesh(liner, "#c0392b")
sc.d["camera"] = fit_cam(bbox_pts(lid) + [(14, 14, 6)], (0.55, -0.9, 1.1), margin=1.2)
save(sc)

# header removal
sc = Scene("ld2410c_desolder", OUT, None)
hdr = ld2410c(with_header=True)
ldh = hdr.placed(BENCH_M)
sc.part(ldh, skip=("header", "pins"))
lift = rigid(np.eye(3), (0, 0, 12))
for k in ("header", "pins"):
    s, c = hdr.solids[k]
    sc.mesh(apply(apply(s, BENCH_M), lift), c, metal=0.55 if k == "pins" else 0.0, rough=0.35 if k == "pins" else 0.6,
            group="header", decor=False)
for x in (-9.0, 9.0):
    sc.arrow((x, -6.54, 4.0), (x, -6.54, 12.0), radius=0.4)
sc.d["camera"] = fit_cam(bbox_pts(ldh.solids["pcb"][0]) + [(0, -6.5, 22)], (0.25, -0.9, 0.7), margin=1.12)
save(sc)

# pad map, back side
sc = Scene("ld2410c_pads", OUT, None)
bench(sc, z=-1.0)
ldb = ld2410c().placed(BENCH_M)
sc.part(ldb)
for k in ("TX", "RX", "OUT", "GND", "VCC"):
    sc.label(ldb.anchors[k], k, off=(0, 74), bg=CORE.get(k, "#9aa0a6"), color=TXT.get(k, "#fff"))
sc.d["camera"] = fit_cam(bbox_pts(ldb.solids["pcb"][0]), (0.0, -0.55, 1.0), margin=1.35)
save(sc)

# core through the hole from the back, soldered on the antenna side: section through the pad row
# board antenna side up (antenna face at z = 0, back at z = -1)
FLIP = rigid([[1, 0, 0], [0, 0, -1], [0, 1, 0]], (0, 0, -3.49))


def fillet_joint(p, r0=0.74, r1=0.17, h=0.42, steps=10):
    """Concave solder fillet on a pad: revolved profile, base r0 on the pad, r1 at height h."""
    prof = [(0.0, 0.0), (r0, 0.0)]
    for i in range(1, steps + 1):
        t = i / steps
        prof.append((r1 + (r0 - r1) * (1 - t) ** 2, h * t))
    prof.append((0.0, h))
    return cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val().translate(V(*p))


sc = Scene("ld2410c_through_hole", OUT, None)
ldf = ld2410c().placed(FLIP)
k = "GND"
pf = ldf.anchors[k + "_front"]                     # pad, antenna side (z = 0)
cut = [[0, -1, 0, float(pf[1])]]                   # keep y <= pad row: section through the holes
for kk, (s_, c) in ldf.solids.items():
    sc.mesh(s_, c, clip=cut)
P0 = pf + np.array([0, 0, -1.0])                   # back face
core = fillet_path([P0 + (0, 7, -7), P0 + (0, 1.8, -2.6), P0 + (0, 0, -1.4), P0 + (0, 0, -0.3)], r=1.6)
sc.tube(core, CORE[k], radius=R_CORE)
M = dict(clip=cut, metal=0.6, rough=0.3)
sc.mesh(cq.Solid.makeCylinder(R_CU, 2.1, V(*(P0 + (0, 0, -0.3))), V(0, 0, 1)), COPPER, **M)       # 0.8 mm out
sc.mesh(cq.Solid.makeCylinder(0.45, 1.0, V(*P0), V(0, 0, 1)), SOLDER, **M)                        # hole filled
sc.mesh(fillet_joint(pf), SOLDER, **M)
sc.label(pf + (0, 0, 0.8), "≤ 1 mm", off=(170, -60), bg="#fff", border="#333")
sc.label(P0 + (0, 1.0, -2.0), k, off=(-170, 30), bg=CORE[k], color=TXT[k])
sc.d["camera"] = cam(pf + np.array([-9, 30, 6]), pf + np.array([0, 0, -0.5]), fov=26, ortho=6.5)
save(sc)

json.dump(table, open(os.path.join(OUT, "wires.json"), "w"), indent=1)
open(os.path.join(OUT, "scenes.txt"), "w").write("\n".join(os.path.relpath(s, OUT) for s in scenes))
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "box"} for k, v in table.items()}, indent=1))
