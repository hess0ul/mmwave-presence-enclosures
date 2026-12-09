"""Guide scenes + core table for the hallway satellite: HLK-LD2450 alone, above the entrance door frame,
cable to the WC box leaving on the right (A) or on the left (B).

usage: python build_hallway_satellite.py <out dir>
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
sys.path.insert(0, HERE)
import build_wc as W                                                               # noqa: E402  (shared helpers)
import importlib.util                                                              # noqa: E402
_spec = importlib.util.spec_from_file_location(
    "gen_hallway_satellite", os.path.join(HERE, "..", "..", "enclosures", "hallway-satellite", "src", "gen.py"))
_gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_gen)
BoxSat, PS = _gen.BoxSat, _gen.PS
from parts import ld2450, rigid, apply                                             # noqa: E402
from scene import Scene, cam, fit_cam, bbox_pts, fillet_path, path_len             # noqa: E402
from wires import untangle, scene_obstacles, solids_to_meshes, resample_path       # noqa: E402

V = cq.Vector
JACKET, COPPER, SOLDER = W.JACKET, W.COPPER, W.SOLDER
PLA, LID = W.PLA, W.LID
R_CORE, R_CU, R_JACK = W.R_CORE, W.R_CU, W.R_JACK
CORE = {k: W.CORE[k] for k in ("5V", "GND", "TX", "RX")}
TXT = {"5V": "#fff", "GND": "#fff", "TX": "#222", "RX": "#222"}
BRD = {"RX": "#888"}
GLUE = "#efe7cf"
TRIM = "#f7f5f0"
BARE = 2.5             # stripped at the radar end: 1.25 through the PCB + room for the joint, trimmed after
MARGIN = 3.0           # slack advised on top of the exact length: the jacket is pressed into its seat after
                       # the radar is in its frame (simulated: sim_hallway_satellite.py)
SEAT_BACK = 3.0        # jacket held this far behind its seat (toward the wall) before it is pressed in
SIM_SHAPE = "above_up"   # pictures: each core straight under the comb, its margin pushed up above it (simulated)
NAMES = {"droite": "right", "gauche": "left"}
SOFT = 0.25            # the end wall pinches the jacket on purpose
I4 = np.eye(4)


def Tr(*d):
    return rigid(np.eye(3), d)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def lab(sc, pos, k, off, text=None):
    sc.label(pos, text or k, off=off, bg=CORE[k], color=TXT[k], border=BRD.get(k))


def bez3(a, da, b, db, length, n=40):
    """Smooth wire a -> b, leaving a along da and arriving at b along -db, curve length ~ length."""
    a, b, da, db = np.asarray(a, float), np.asarray(b, float), unit(da), unit(db)
    t = np.linspace(0, 1, n)[:, None]

    def curve(h):
        return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * (a + da * h) + 3 * (1 - t) * t ** 2 * (b + db * h) + t ** 3 * b
    assert path_len(curve(0.05)) < length, ("core too short for this pose", round(path_len(curve(0.05)), 2), length)
    lo, hi = 0.05, 80.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if path_len(curve(mid)) < length else (lo, mid)
    return list(curve(lo))


def trim_path(pts, a=1.0, b=2.15):
    """Core as measured: from the jacket end (a mm in) to the back face of its pad (b mm before the end:
    0.9 out of the antenna side + 1.25 of PCB)."""
    P = np.asarray(pts, float)
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    keep = (s_ >= a) & (s_ <= s_[-1] - b)
    return P[keep]


def clearance(routes, meshes, skip_start=10, skip_end=10):
    """Smallest gap (mm) between each core surface and the meshes (routes resampled every 0.25 mm; the
    ends in the jacket / web slot and through the radar left out)."""
    best = {}
    for name, pts in routes.items():
        P = resample_path(pts)[skip_start:-skip_end]
        d = min(float((-trimesh.proximity.ProximityQuery(m).signed_distance(P)).min()) for m in meshes)
        best[name] = round(d - R_CORE, 2)
    return best


class Layout:
    def __init__(self, side):
        b = BoxSat(PS(side=side))
        self.body, self.lid = b.build()
        self.b, self.side = b, side
        p = b.p
        c, s = b.c, b.s
        self.sx = 1.0 if side == "droite" else -1.0          # local -> world X
        F = rigid([[1, 0, 0], [0, c, s], [0, -s, c]], (0, b.Db, 0))
        R = np.diag([-1.0, 1.0, -1.0]) if side == "droite" else np.eye(3)   # A: turned 180 deg; B: as modelled
        self.Mld = F @ Tr(0, -(p.face + 0.63), b.sL + p.ld_h / 2) @ rigid(R, (0, 0, 0))
        self.ld = ld2450().placed(self.Mld)
        self.n = F[:3, :3] @ np.array([0, 1.0, 0])                       # out of the antenna face
        self.ax = np.array([self.sx, 0, 0])                               # along the jacket, into the case
        self.J = np.array(b.wpt((b.xj, b.r, b.zc)))                       # jacket end, on the web
        for k, q in b.ld_pads().items():
            assert np.allclose(self.ld.anchors[k], b.wpt(q), atol=0.02), (k, self.ld.anchors[k], b.wpt(q))

    def w(self, q):
        return np.array(self.b.wpt(q), float)

    def plan(self):
        """Planned corner points (world), through the board to the antenna side."""
        out = {}
        for k, pts in self.b.core_plan().items():
            P = [self.w(q) for q in pts]
            out[k] = P + [self.ld.anchors[k + "_front"] + self.n * 0.9]
        return out

    def obstacles(self):
        return [self.body, self.lid] + [s_ for k, (s_, c) in self.ld.solids.items() if k in ("pcb", "parts", "socket")]

    def cable_out(self, length=70.0, off=(0, 0, 0)):
        """Jacket centre line from its end on the web, out through the end wall, along the wall."""
        e = self.J + np.asarray(off, float)
        return [e, e - self.ax * (self.b.p.jacket_in + self.b.p.wall + length)]


def draw_cores(sc, paths, ldp, n, joints=True):
    for k, P in paths.items():
        sc.tube(P, CORE[k], radius=R_CORE)
        if joints:
            sc.sphere(ldp.anchors[k + "_front"] + n * 0.25, SOLDER, radius=0.5)


def loose(sc, L, ldp, ins, sh, off, mid_dir=None):
    """Cores of their cut length between a jacket shifted by `sh` (its cores laid `off` from their slot)
    and a radar placed at `ldp`: jacket end -> web exit -> free curve -> into the hole from the back."""
    n = L.n
    out = []
    for k in ins:
        w_ = L.plan()[k]
        head = [w_[0] + sh, w_[1] + sh, w_[2] + off]
        pad, front = ldp.anchors[k], ldp.anchors[k + "_front"]
        rest = L.cut[k] - BARE - path_len(head[1:]) - 1.6
        arc = bez3(head[-1], L.ax if mid_dir is None else mid_dir, pad - n * 1.6, -n, rest)
        out.append(head + arc[1:] + [pad, front + n * 0.9])
    sep = untangle(out, [R_CORE] * len(out), obstacles=scene_obstacles(sc), end0=1.6, end1=3.2, obstacle_margin=0.1)
    return {k: list(P) for k, P in zip(ins, sep)}


def wall_trim(sc, x0=-90, x1=90, z0=-60, z1=60):
    """Wall above the door, and the top of the door trim just under the case."""
    sc.d["light"] = {"key": [0.6, 1.0, -0.2], "ground": "#e9e5dd", "hemi": 1.0, "ambient": 0.34}
    sc.block(((x0 + x1) / 2, -1.5, (z0 + z1) / 2), (x1 - x0, 3, z1 - z0), W.WALL)
    sc.block(((x0 + x1) / 2, 6.0, (z0 - 1.0) / 2), (x1 - x0, 12.0, -1.0 - z0), TRIM)


ORDER = ("5V", "GND", "RX", "TX")


def final_routes(L, obst):
    """Cores at their exact length (no slack): the planned corner points, rounded, pulled clear of the parts.
    Each runs from 1 mm inside the jacket to 0.9 mm out of the antenna side of its pad."""
    plan = L.plan()
    names = list(plan)
    rt0 = {k: fillet_path(v, r=0.7, seg=8) for k, v in plan.items()}
    sep = untangle([rt0[k] for k in names], [R_CORE] * 4, obstacles=obst, end0=2.4, end1=3.0, obstacle_margin=0.12)
    return {k: list(v) for k, v in zip(names, sep)}


def build_side(side, OUT, save, table):
    L = Layout(side)
    b, p, sx = L.b, L.b.p, L.sx
    tag = NAMES[side]
    pre = f"hsat_{tag}"
    n = L.n
    obst = solids_to_meshes(L.obstacles(), OUT)
    rt = final_routes(L, obst)
    free = {k: path_len(trim_path(v)) for k, v in rt.items()}
    L.cut = {k: int(math.ceil(v + MARGIN + BARE)) for k, v in free.items()}
    # the cores with their margin, as the elastic-wire simulation leaves them: laid in the exit comb, straight
    # under it, the margin pushed up above it (in the channel), case open; then the plate closing
    import sim_hallway_satellite as SM                                     # (imports this module)
    su = SM.Setup(side, OUT)
    runs, shapes = SM.run(su, [MARGIN], {SIM_SHAPE: SM.ABOVE_DIRS[SIM_SHAPE]})
    sim = shapes[f"{MARGIN:g}_{SIM_SHAPE}"]
    seated = {k: [np.asarray(q) for q in v] for k, v in sim["open"].items()}
    closed = {k: [np.asarray(q) for q in v] for k, v in sim["closed"].items()}
    no_plate = [obst[0]] + obst[2:]                                       # body, radar (plate not on yet)
    clr = {"exact": clearance(rt, obst), "seated": clearance(seated, no_plate), "closed": clearance(closed, obst)}
    table[tag] = {"exact_mm": {k: round(v, 1) for k, v in free.items()}, "margin_mm": MARGIN, "cut_mm": L.cut,
                  "jacket_strip_mm": max(L.cut.values()), "bare_mm": BARE, "clearance_mm": clr,
                  "sim": runs[f"{MARGIN:g}_{SIM_SHAPE}"], "box": b.report()}
    vx = lambda v: np.array([v[0] * sx, v[1], v[2]])                     # local view direction -> world
    cab = L.cable_out()

    # --- installed above the door frame, from the hallway
    sc = Scene(f"{pre}_installed", OUT, None)
    wall_trim(sc)
    sc.mesh(L.body, PLA).mesh(L.lid, LID)
    sc.tube(L.cable_out(85.0), JACKET, radius=R_JACK, soft=SOFT)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [L.J - L.ax * 30], vx((-0.25, 1.0, -0.35)), margin=1.15)
    save(sc)

    # --- cable end prepared: jacket stripped, cores cut (bench)
    sc = Scene(f"{pre}_cable", OUT, None)
    W.bench(sc, -R_JACK, c=(0, 0), size=300)
    sc.tube([(-40, 0, 0), (0, 0, 0)], JACKET, radius=R_JACK, soft=0.25)
    Lmax = max(L.cut.values())
    srt = sorted(L.cut, key=lambda k: -L.cut[k])
    ys = {k: (1.5 - i) * 3.2 for i, k in enumerate(srt)}
    for k in srt:
        y, Lk = ys[k], L.cut[k]
        pts = fillet_path([(-1.5, y * 0.1, 0), (0.0, y * 0.12, 0), (4.5, y, 0), (Lk - BARE, y, 0)], r=2.5)
        sc.tube(pts, CORE[k], radius=R_CORE)
        sc.tube([(Lk - BARE, y, 0), (Lk, y, 0)], COPPER, radius=R_CU)
        lab(sc, (Lk, y, 0), k, (120 + 30 * (Lmax - Lk), 0), f"{k}  {Lk} mm")
    k0 = min(L.cut, key=L.cut.get)
    sc.label((L.cut[k0] - BARE / 2, ys[k0], 0), f"{BARE:g} mm", off=(-40, 70), bg="#fff", border="#333")
    yd = min(ys.values()) - 6.0
    sc.arrow((0, yd, 0), (Lmax, yd, 0), color="#555", radius=0.18)
    sc.arrow((Lmax, yd, 0), (0, yd, 0), color="#555", radius=0.18)
    sc.label((Lmax / 2, yd, 0), f"{Lmax} mm", off=(0, 40), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-12, yd - 3, 0), (Lmax + 20, max(ys.values()) + 3, 0)], (0.0, -0.4, 1.0),
                             margin=1.05, target=(Lmax / 2 + 6, (yd + max(ys.values())) / 2, 0))
    save(sc)

    # --- soldered on the bench, cores pre-bent to their shape in the case, margin included (radar back up)
    BACK_UP = rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (0, 0, 0.63))
    Mb = BACK_UP @ np.linalg.inv(L.Mld)                                    # world -> bench
    tr_ = lambda pts: [(Mb @ np.append(q, 1.0))[:3] for q in pts]
    sc = Scene(f"{pre}_soldered", OUT, None)
    W.bench(sc, -0.02, c=(0, 0), size=200)
    ldb = ld2450().placed(BACK_UP)
    sc.part(ldb)
    nb = Mb[:3, :3] @ n
    for k, P in seated.items():
        sc.tube(tr_(trim_path(P, a=0.0, b=0.0)), CORE[k], radius=R_CORE)
        sc.sphere(ldb.anchors[k + "_front"] + nb * 0.25, SOLDER, radius=0.5)
    Jb, ab = tr_([L.J])[0], Mb[:3, :3] @ L.ax
    sc.tube([Jb, Jb - ab * 12], JACKET, radius=R_JACK)
    offs = {"5V": (-60, -70), "GND": (-60, 70), "RX": (60, -70), "TX": (60, 70)}
    for k in seated:
        o_ = offs[k]
        lab(sc, ldb.anchors[k], k, (o_[0] * 1.6, o_[1] * 1.1))
    allp = [q for P in seated.values() for q in tr_(P)] + [Jb - ab * 10]
    sc.d["camera"] = fit_cam(allp + [ldb.anchors[k] for k in seated], (0.15, -0.55, 1.0), margin=1.25)
    save(sc)

    # --- radar into its frame first, the cable hanging out of the open back (jacket not seated yet):
    #     straight in from the open back, then along its axis
    k_in = b.way_k
    J0 = L.J
    hang = np.array([0, -SEAT_BACK, 0])
    sc = Scene(f"{pre}_insert", OUT, None)
    sc.mesh(L.body, PLA, group="body")
    ldi = L.ld.placed(Tr(*(-n * k_in)))
    sc.part(ldi, group="ld")
    ps = loose(sc, L, ldi, ORDER, hang, hang, mid_dir=unit(L.ax * 0.5 + np.array([0, 0.2, 1.0])))
    draw_cores(sc, ps, ldi, n)
    sc.tube(L.cable_out(30.0, off=hang), JACKET, radius=R_JACK)
    back_c = np.array(ldi.solids["pcb"][0].Center().toTuple())
    for dx in (-8.0, 6.0):
        base = back_c + np.array([dx * sx, 0, 0]) - n * 0.7
        sc.arrow(base - n * 9.0, base - n * 1.2, radius=0.6)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + bbox_pts(ldi.solids["pcb"][0]) + [L.J - L.ax * 15],
                             vx((0.85, -0.6, 0.6)), margin=1.05)
    save(sc)

    # --- then the jacket: held just behind its seat, pressed in sideways from the wall side (seat, slot of
    #     the stop and end-wall grip are all open toward the wall)
    v_seat = vx((0.45, -1.0, 0.35))
    tgt = J0 + L.ax * 0.5 + np.array([0, 0.0, 1.5])
    box_ = [tgt + np.array(d) for d in [(-11, -7, -6), (11, 5, 8), (-11, 5, -6), (11, -7, 8)]]
    sc = Scene(f"{pre}_seat_in", OUT, None)
    sc.mesh(L.body, PLA, group="body")
    sc.part(L.ld, group="ld")
    ps = loose(sc, L, L.ld, ORDER, hang, hang, mid_dir=unit(L.ax * 0.5 + np.array([0, 0.3, 1.0])))
    draw_cores(sc, ps, L.ld, n)
    sc.tube(L.cable_out(30.0, off=hang), JACKET, radius=R_JACK)
    for d_ in (1.5, 5.5):
        m_ = J0 - L.ax * d_
        sc.arrow(m_ + np.array([0, -SEAT_BACK - 9.0, 0]), m_ + np.array([0, -SEAT_BACK - 1.9, 0]), radius=0.4)
    sc.d["camera"] = fit_cam(box_, v_seat, margin=0.95, target=tgt)
    save(sc)

    # --- each pair of cores laid into its slot of the exit comb (close-up from behind, open back)
    sc = Scene(f"{pre}_comb", OUT, None)
    sc.mesh(L.body, PLA, group="body")
    sc.part(L.ld, group="ld")
    draw_cores(sc, seated, L.ld, n)
    sc.tube(L.cable_out(30.0), JACKET, radius=R_JACK, soft=SOFT)
    ci = b.comb_info
    zc_ = (ci["z"][0] + ci["z"][1]) / 2
    for i, x_ in enumerate(ci["x"]):
        mouth = np.array([x_, 0.2, ci["z"][1] + 0.1])
        txt = "5V · GND" if abs(abs(x_) - 15.9) < 0.05 else "RX · TX"
        sc.label(mouth, txt, off=(0 if i == 0 else 0, -70 - 50 * i), bg="#fff", border="#333")
        # laid in from the wall side (the slots are open toward the wall): arrows outside the case, from
        # below, ending under the cores where they turn up into their slot
        sc.arrow(np.array([x_, -5.0, 1.2]), np.array([x_, -0.7, 3.0]), radius=0.16)
    cc = np.array([np.mean(ci["x"]), 1.5, zc_])
    sc.d["camera"] = fit_cam([cc + np.array(d) for d in [(-6, -5, -4), (6, 4, 5), (-6, 4, -4), (6, -5, 5)]],
                             vx((0.25, -1.0, 0.45)), margin=1.0, target=cc)
    save(sc)

    # --- everything in place, from behind (open back): the cores with their margin, as simulated
    sc = Scene(f"{pre}_routed", OUT, None)
    sc.mesh(L.body, PLA, group="body")
    sc.part(L.ld, group="ld")
    draw_cores(sc, seated, L.ld, n)
    sc.tube(L.cable_out(30.0), JACKET, radius=R_JACK, soft=SOFT)
    hdr = np.mean([L.ld.anchors[k] for k in ORDER], axis=0)
    sc.d["camera"] = fit_cam([hdr + np.array(d) for d in [(-10, -8, -9), (10, 4, 7), (-10, 4, -9), (10, -8, 7)]]
                             + [L.J], vx((0.35, -1.0, 0.35)), margin=1.0, target=hdr + np.array([0, -2.0, -2.0]))
    save(sc)

    # --- last, the glue dot (cores already in the comb)
    sc = Scene(f"{pre}_glue", OUT, None)
    sc.mesh(L.body, PLA, group="body")
    sc.part(L.ld, group="ld")
    draw_cores(sc, seated, L.ld, n)
    sc.tube(L.cable_out(30.0), JACKET, radius=R_JACK, soft=SOFT)
    for c_, r_ in b.glue_dots():
        sc.sphere(c_, GLUE, radius=r_, opacity=0.95)
    gc = np.mean([np.array(c_) for c_, _ in b.glue_dots()], axis=0)
    sc.arrow(gc + np.array([0, -7.0, 2.5]), gc + np.array([0, -1.6, 0.6]), radius=0.3)
    sc.d["camera"] = fit_cam(box_, v_seat, margin=0.95, target=tgt)
    save(sc)

    # --- plate on the wall above the door frame (notch on the cable side)
    sc = Scene(f"{pre}_plate", OUT, None)
    wall_trim(sc)
    sc.mesh(L.lid, LID)
    nx = b.wpt((b.notch_x - 3.0, 0, 0))[0]
    sc.arrow((nx, 24.0, 12.0), (nx, 4.5, 4.0), radius=0.6)
    sc.d["camera"] = fit_cam(bbox_pts(L.lid) + [(nx, 24, 12)], vx((-0.25, 1.0, -0.35)), margin=1.12)
    save(sc)

    # --- body pushed onto the plate
    off = np.array([0, 16.0, 0])
    sc = Scene(f"{pre}_closing", OUT, None)
    wall_trim(sc)
    sc.mesh(L.lid, LID)
    sc.mesh(L.body.translate(V(*off)), PLA)
    e = L.J + off
    sc.tube(fillet_path([e, e - L.ax * 10.0, e - L.ax * 28.0 - off * 0.9, e - L.ax * 90.0 - off], r=8.0),
            JACKET, radius=R_JACK, soft=SOFT)
    for x_ in (-10.0, 12.0):
        sc.arrow((x_, b.Db + 38, 9.0), (x_, b.Db + 22, 9.0), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.body.translate(V(*off))) + bbox_pts(L.lid) + [(0, b.Db + 38, 9)],
                             vx((0.9, 0.55, 0.35)), margin=1.12)
    save(sc)

    # --- closed, plate cut away but its fins: each pair in its channel once the body is on (simulated)
    sc = Scene(f"{pre}_fins", OUT, None)
    sc.mesh(L.body, PLA, group="body")
    sc.mesh(L.lid, LID, clip=[[0, 1, 0, -(p.lid + 0.02)]], group="lid")
    sc.part(L.ld, group="ld")
    draw_cores(sc, closed, L.ld, n)
    sc.tube(L.cable_out(30.0), JACKET, radius=R_JACK, soft=SOFT)
    sc.d["camera"] = fit_cam([hdr + np.array(d) for d in [(-8, -7, -8), (8, 3, 7), (-8, 3, -8), (8, -7, 7)]],
                             vx((0.3, -1.0, -0.25)), margin=1.0, target=hdr + np.array([0, -2.0, -1.5]))
    save(sc)
    return L, rt


def on_bed(s_, dx):
    bb = s_.BoundingBox()
    return s_.translate(V(-(bb.xmin + bb.xmax) / 2 + dx, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def build_common(OUT, save):
    """Version A geometry: print bed, parts, plate fixing."""
    L = Layout("droite")
    b, p = L.b, L.b.p
    bp = on_bed(L.body.rotate(V(0, 0, 0), V(1, 0, 0), -(90 - p.tilt)), -32)
    lp = on_bed(L.lid.rotate(V(0, 0, 0), V(1, 0, 0), 90), 32)
    sc = Scene("hsat_print", OUT, None)
    sc.block((0, 0, -1), (160, 100, 2), "#2f3336")
    sc.mesh(bp, PLA).mesh(lp, LID)
    sc.d["camera"] = fit_cam(bbox_pts(bp) + bbox_pts(lp), (0, -1, 1.1), margin=1.25)
    save(sc)

    sc = Scene("hsat_parts", OUT, None)
    W.bench(sc, 0.0, c=(0, 0), size=500)
    sc.mesh(bp.translate(V(-6, 32, 0)), PLA)
    sc.mesh(lp.translate(V(6, 32, 0)), LID)
    sc.part(ld2450(with_header=True).placed(rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (-35, -12, 0.63 + 3.5))))
    sc.tube([(-75, -40, R_JACK), (0, -40, R_JACK), (30, -44, R_JACK), (85, -44, R_JACK)], JACKET, radius=R_JACK)
    for i in range(2):
        scr = cq.Solid.makeCone(3.4, 1.7, 1.7, V(0, 0, 0), V(1, 0, 0)).fuse(
            cq.Solid.makeCylinder(1.5, 16, V(1.7, 0, 0), V(1, 0, 0))).translate(V(30, -12 + 9 * i, 3.4))
        sc.mesh(scr, "#9aa0a6", metal=0.6, rough=0.35)
    sc.d["camera"] = fit_cam([(-75, -50, 0), (85, 55, 0), (-75, 55, 15), (85, -50, 15)], (0, -0.8, 1), margin=1.03)
    save(sc)

    sc = Scene("hsat_plate_screws", OUT, None)
    wall_trim(sc)
    sc.mesh(L.lid, LID)
    for x, z in b.screw_xz:
        x = b.wpt((x, 0, 0))[0]
        scr = cq.Solid.makeCone(3.4, 1.7, 1.7, V(x, p.lid + 14, z), V(0, -1, 0)).fuse(
            cq.Solid.makeCylinder(1.5, 16, V(x, p.lid + 12.3, z), V(0, -1, 0)))
        sc.mesh(scr, "#9aa0a6", metal=0.6, rough=0.35, group=f"screw{x}")
        sc.allow(f"screw{x}", "block0")
        sc.arrow((x, p.lid + 34, z), (x, p.lid + 17, z), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.lid) + [(0, 36, 11)], (-0.25, 1.0, -0.35), margin=1.2)
    save(sc)

    # double-sided foam on the wall face of the plate (plate on the bench, wall face up)
    x0, x1 = -b.xin + 0.12 + 1.0, b.xin - 0.12 - 1.0
    z0, z1 = p.wall + 0.12 + 1.0, b.H - p.wall - 0.12 - 1.0
    tape = cq.Solid.makeBox(x1 - x0, 0.9, z1 - z0, V(x0, -0.9, z0))
    liner = cq.Solid.makeBox(x1 - x0, 0.12, z1 - z0, V(x0, -1.02, z0))
    notch = cq.Solid.makeBox(b.notch_x + 1.0 + 40, 10, b.notch_top + 1.0 + 20, V(-40, -5, -20))
    tape, liner = tape.cut(notch), liner.cut(notch)
    for x, z in b.screw_xz:
        hole = cq.Solid.makeCylinder(4.4, 10, V(x, -5, z), V(0, 1, 0))
        tape, liner = tape.cut(hole), liner.cut(hole)
    liner = liner.cut(cq.Solid.makeBox(30, 10, 40, V(x1 - 14, -5, -5)))          # one end already peeled
    up = lambda s_: s_.rotate(V(0, 0, 0), V(1, 0, 0), -90)                      # wall face up
    sc = Scene("hsat_plate_tape", OUT, None)
    lid_u, tape_u, liner_u = up(L.lid), up(tape), up(liner)
    zb = lid_u.BoundingBox().zmin
    sc.block((0, -10, zb - 1.0), (220, 220, 2.0), W.BENCH)
    sc.mesh(lid_u, LID).mesh(tape_u, "#4a4f57").mesh(liner_u, "#c0392b")
    sc.d["camera"] = fit_cam(bbox_pts(lid_u) + bbox_pts(tape_u), (0.3, -0.9, 1.1), margin=1.2)
    save(sc)


def build(OUT):
    os.makedirs(OUT, exist_ok=True)
    scenes, table = [], {}

    def save(sc):
        scenes.append(sc.save())
    only = [a for a in sys.argv[2:] if a in NAMES]
    for side in (only or list(NAMES)):
        build_side(side, OUT, save, table)
    if not only:
        build_common(OUT, save)
    json.dump(table, open(os.path.join(OUT, "wires.json"), "w"), indent=1)
    open(os.path.join(OUT, "scenes.txt"), "w").write("\n".join(os.path.relpath(s_, OUT) for s_ in scenes))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "box"} for k, v in table.items()}, indent=1))


if __name__ == "__main__" and len(sys.argv) > 1:
    build(sys.argv[1])
