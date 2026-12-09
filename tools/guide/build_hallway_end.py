"""Guide scenes + wire table for the hallway-end box: Seeed XIAO ESP32-S3 + HLK-LD2450 + Airgain
N2420, in the wall / ceiling corner at the end of the hallway, radar facet tilted down.

usage: python build_hallway_end.py <out dir>
writes <out>/*.json (scenes), <out>/meshes/*.stl, <out>/wires.json, <out>/scenes.txt
"""
import json
import math
import os
import sys

import cadquery as cq
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_wc as W                                                               # noqa: E402  (shared helpers)
import importlib.util                                                              # noqa: E402
_spec = importlib.util.spec_from_file_location(
    "gen_hallway_end", os.path.join(HERE, "..", "..", "enclosures", "hallway-end", "src", "gen.py"))
_gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_gen)                                                      # (the WC gen.py is "gen")
BoxCX, PC = _gen.BoxCX, _gen.PC
from parts import ld2450, xiao, n2420, usb_plug, rigid, apply                      # noqa: E402
from scene import Scene, cam, fit_cam, bbox_pts, fillet_path, path_len             # noqa: E402
from wires import untangle, scene_obstacles, solids_to_meshes                      # noqa: E402

V = cq.Vector
JACKET, COPPER, SOLDER, COAX = W.JACKET, W.COPPER, W.SOLDER, W.COAX
PLA, LID = W.PLA, W.LID
R_CORE, R_CU, R_COAX = W.R_CORE, W.R_CU, W.R_COAX
USB_SQUEEZE = W.USB_SQUEEZE
CORE = {"5V": W.CORE["5V"], "GND": W.CORE["GND"], "TX": W.CORE["TX"], "RX": W.CORE["RX"]}
TXT = {"5V": "#fff", "GND": "#fff", "TX": "#222", "RX": "#222"}
BRD = {"RX": "#888"}
BARE_LD, BARE_X = 2.5, 2.0
SLACK = 6.0
# LD2450 pad -> XIAO pin (right column of the XIAO, along its bottom edge here)
LD_TO_XIAO = {"5V": "5V", "GND": "GND", "TX": "D9", "RX": "D10"}
ORDER = ("5V", "GND", "RX", "TX")
I4 = np.eye(4)
tr, unit, bez = W.tr, W.unit, W.bez
PLA, LID = W.PLA, W.LID


def Tr(*d):
    return rigid(np.eye(3), d)


def lab(sc, pos, k, off, text=None):
    sc.label(pos, text or k, off=off, bg=CORE[k], color=TXT[k], border=BRD.get(k))


class Layout:
    """X along the wall (+X on the viewer's left seen from the hallway, the USB cable leaves at -X),
    Y out of the wall, Z up; the ceiling at Z = H. satellite: version B (bedroom satellite cable)."""

    def __init__(self, satellite=False):
        b = BoxCX(PC(satellite=satellite))
        self.satellite = satellite
        self.body, self.lid = b.build()
        self.b, p = b, b.p
        c, s = b.c, b.s
        # facet frame -> world: rotation about X by -tilt, then +Db along Y
        self.F = rigid([[1, 0, 0], [0, c, s], [0, -s, c]], (0, b.Db, 0))
        # LD2450: turned 180 deg about the depth axis (header at -X), antenna face on the facet
        self.Mld = self.F @ Tr(0, -(p.face + 0.63), b.sL + p.ld_h / 2) @ rigid(np.diag([-1, 1, -1]), (0, 0, 0))
        self.ld = ld2450().placed(self.Mld)
        self.n_ld = self.Mld[:3, :3] @ np.array([0, 1.0, 0])          # out of the antenna face
        # XIAO on its side, USB toward -X, component side toward the room: front view x -> -Z, y -> -X
        self.Mx = rigid([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], (b.x_u1, b.x_y1, b.z1))
        self.xiao = xiao(ufl_plug=True).placed(self.Mx)
        # N2420 flat in the bottom pocket, radiating face up, feed at +X
        self.Ma = Tr(b.a_x0, b.a_y0, b.a_z0)
        self.ant = n2420(tape=p.tape).placed(self.Ma)
        # USB-C plug, face on the receptacle, cable toward -X
        self.Mp = rigid([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], (b.X_r, b.usb_yc, b.usb_zc))
        self.plug = usb_plug(L=p.plug_l, W=p.plug_w, T=p.plug_t).placed(self.Mp)
        self.usb_cable = [np.array([b.X_r - p.plug_l, b.usb_yc, b.usb_zc]), np.array([-b.Lo / 2 - 60, b.usb_yc, b.usb_zc])]
        if satellite:
            r = p.sat_d / 2
            xo = -b.Lo / 2
            # jacket: from its end on the stop, out through the slot, into the wall / ceiling corner
            self.sat_jacket = fillet_path([np.array([b.sat_x0, b.sat_y, b.sat_z]), np.array([xo - 1.5, b.sat_y, b.sat_z]),
                                           np.array([xo - 12.0, r + 0.05, b.H - r - 0.05]),
                                           np.array([xo - 90.0, r + 0.05, b.H - r - 0.05])], r=5.0, seg=8)

    def sat_plan_routes(self):
        """Satellite cores as planned by the generator, rounded: jacket end -> XIAO D0 / D1 or LD2450 5V / GND."""
        out = {}
        for k, pts in self.b.sat_plan().items():
            out[k] = fillet_path([np.asarray(q, float) for q in pts], r=1.0, seg=8)
        return out



    # ------------------------------------------------------------ routes
    def ld_routes(self):
        """Final radar wires: {name: [antenna-side tip, back pad, ..., XIAO hole]} (the planned corner
        points of the generator, rounded, then pulled clear of the parts)."""
        b = self.b
        n = self.n_ld
        plan = b.wire_plan()
        out = {}
        for k, pts in plan.items():
            pts = [np.asarray(q, float) for q in pts]
            body = fillet_path(pts[1:], r=1.0, seg=8)
            out[k] = [self.ld.anchors[k + "_front"] + n * 0.6, pts[0]] + body
        return out

    def coax_route(self):
        """N2420 coax: out of the feed end, up the inside of the end wall beyond the radar frame, then
        across to the U.FL at the top corner of the XIAO."""
        b = self.b
        f, u = self.ant.anchors["feed"], self.xiao.anchors["UFL"]
        xw = b.xin - 2.2
        pts = [f + (-0.3, 0, 0), f + (1.4, 0, 0.4), np.array([xw, f[1] - 0.6, f[2] + 3.0]),
               np.array([xw, u[1] + 1.4, u[2] - 3.0]), np.array([xw - 1.5, u[1] + 1.2, u[2] + 0.6]),
               u + (1.6, 0.3, 0.0), u + (0.0, 0.0, 0.0)]
        return fillet_path([np.asarray(q, float) for q in pts], r=2.0, seg=8)

    def obstacles(self):
        sol = [self.body, self.lid, self.plug.solids["overmold"][0], self.plug.solids["shell"][0],
               self.ant.solids["pcb"][0]]
        if self.satellite:
            sol.append(self.b.sat_cable())
        sol += [s_ for k, (s_, c) in self.ld.solids.items() if k in ("pcb", "parts", "socket")]
        sol += [s_ for k, (s_, c) in self.xiao.solids.items() if k in ("pcb", "can", "usb", "misc", "ufl", "ufl_plug")]
        return sol


class St:
    """Where each part is at one step (4x4 moves applied to the in-box placement; None: not there)."""

    def __init__(self, L, **M):
        self.L = L
        self.M = {k: M.get(k) for k in ("ld", "xiao", "ant", "plug", "body", "lid")}

    def part(self, key):
        M = self.M[key]
        src = {"ld": self.L.ld, "xiao": self.L.xiao, "ant": self.L.ant, "plug": self.L.plug}[key]
        return None if M is None else src.placed(M)

    def solid(self, key):
        M = self.M[key]
        return None if M is None else apply(self.L.body if key == "body" else self.L.lid, M)

    def vec(self, key, v):
        return self.M[key][:3, :3] @ np.asarray(v, float)


def draw(sc, st, routes, coax, final=False, ld_len=None, coax_len=None, body_op=1.0, lid_op=1.0, arch=None,
         z_floor=None, coax_path=None, usb=True, joints=True, fade=(), extra=None):
    """extra: more loose wires (the satellite cores) untangled together with the radar wires; returned."""
    extra_out = None
    L = st.L
    if st.M["body"] is not None:
        sc.mesh(st.solid("body"), PLA, opacity=body_op, group="body")
    if st.M["lid"] is not None:
        sc.mesh(st.solid("lid"), LID, opacity=lid_op, group="lid")
    ld, xi, an, pl = st.part("ld"), st.part("xiao"), st.part("ant"), st.part("plug")
    for key, part in (("ld", ld), ("xiao", xi), ("ant", an), ("plug", pl)):
        if part is not None:
            sc.part(part, group=key, opacity=0.22 if key in fade else 1.0)
    if pl is not None and xi is not None:
        sc.allow("plug", "xiao")                                  # plug in the USB-C receptacle
    if pl is not None and usb:
        sc.tube(tr(st.M["plug"], L.usb_cable), JACKET, radius=L.b.p.usb_cable_d / 2, soft=USB_SQUEEZE,
                opacity=0.22 if "plug" in fade else 1.0)
    if ld is not None and xi is not None:
        n = st.vec("ld", L.n_ld)                                  # out of the radar's antenna face
        fx = st.vec("xiao", (0, 1.0, 0))                          # out of the XIAO component side
        if final:
            paths = [tr(I4, routes[k][1:]) for k in ORDER]
        else:
            paths = []
            for k in ORDER:
                a_, f_, h_ = ld.anchors[k], ld.anchors[k + "_front"], xi.anchors[LD_TO_XIAO[k]]
                head = [a_, a_ - n * 1.1]
                da = -n if arch is None else unit(-n + np.asarray(arch) * 0.8)
                mid = bez(head[-1], da, h_ + fx * 1.6, fx, ld_len[k], sag=(0, 0, -1) if arch is None else arch)
                paths.append(head + mid[1:] + [h_ + fx * 1.6, h_ + fx * 0.02])
            obst = scene_obstacles(sc)
            ex = list(extra or [])
            allp = untangle(paths + ex, [R_CORE] * (4 + len(ex)),
                            floor_z=(z_floor + R_CORE) if z_floor is not None else None,
                            obstacles=obst, end0=1.6, end1=1.8, obstacle_margin=0.06)
            paths, extra_out = allp[:4], allp[4:]
        for k, P_ in zip(ORDER, paths):
            f_ = ld.anchors[k + "_front"]
            sc.tube([f_ + n * 0.6] + list(P_), CORE[k], radius=R_CORE)
            if joints:
                sc.sphere(f_ + n * 0.25, SOLDER, radius=0.5)
                h_ = xi.anchors[LD_TO_XIAO[k]]
                sc.mesh(cq.Solid.makeCone(0.6, 0.2, 0.4, V(*h_), V(*fx)), SOLDER, metal=0.6, rough=0.3)
    if an is not None and xi is not None:
        if final or coax_path is not None:
            sc.tube(coax if final else coax_path, COAX, radius=R_COAX)
        else:
            fa, ua = an.anchors["feed"], xi.anchors["UFL"]
            da = st.vec("ant", unit((0.25, -0.5, 1.0)))              # up off the feed, toward the open back
            cp = bez(fa, da, ua, fx, coax_len, sag=(0, 0, -1))
            obst = scene_obstacles(sc)
            cp = untangle([cp], [R_COAX], obstacles=obst, end0=1.0, end1=1.0, obstacle_margin=0.08)[0]
            sc.tube(cp, COAX, radius=R_COAX)
    return extra_out


def wall_ceiling(sc, b, x0=-80, x1=80, z0=-90):
    sc.d["light"] = {"key": [0.6, 1.0, -0.4], "ground": "#e9e5dd", "hemi": 1.0, "ambient": 0.32}
    sc.block(((x0 + x1) / 2, -1.5, (z0 + b.H) / 2), (x1 - x0, 3, b.H - z0), W.WALL)
    sc.block(((x0 + x1) / 2, 40.0, b.H + 1.5), (x1 - x0, 83, 3), "#f1efe9")


ROOM = np.array([-0.3, 1.0, -0.45])          # from the hallway, below the box
BACK = np.array([0.3, -1.0, 0.25])           # from behind the wall plane, into the open back
BELOW_BACK = np.array([0.35, -1.0, -0.55])   # from behind and below


def on_bed(s_, dx):
    bb = s_.BoundingBox()
    return s_.translate(V(-(bb.xmin + bb.xmax) / 2 + dx, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def build_main(OUT, save, table):
    L = Layout()
    b, p = L.b, L.b.p
    rt = L.ld_routes()
    names = list(rt)
    obst = solids_to_meshes(L.obstacles(), OUT)
    ws = untangle([rt[k][1:] for k in names], [R_CORE] * 4, obstacles=obst, end0=2.0, end1=2.0, obstacle_margin=0.08)
    rt = {k: [rt[k][0]] + list(w) for k, w in zip(names, ws)}
    coax = L.coax_route()
    cut = {k: W.wire_cut(v[1:], SLACK, BARE_LD, BARE_X) for k, v in rt.items()}
    ld_len = {k: cut[k] - BARE_LD - BARE_X - 1.1 for k in cut}
    coax_len = path_len(coax) + 4.0
    table["hallway_end"] = {"ld_wires_mm": cut, "routed_mm": {k: round(path_len(v[1:]), 1) for k, v in rt.items()},
                            "bare_mm": [BARE_LD, BARE_X], "slack_mm": SLACK, "coax_route_mm": round(path_len(coax), 1),
                            "box": b.report()}
    c0 = L.usb_cable[0]

    # --- installed in the corner, from the hallway
    sc = Scene("hallway_installed", OUT, None)
    wall_ceiling(sc, b)
    sc.mesh(L.body, PLA).mesh(L.lid, LID)
    sc.tube([c0, np.array([-b.Lo / 2 - 6, c0[1], c0[2]]), np.array([-b.Lo / 2 - 14, c0[1], c0[2] - 8]),
             np.array([-b.Lo / 2 - 16, c0[1], c0[2] - 70])], JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(-b.Lo / 2 - 16, 0, -40)], ROOM, margin=1.3)
    save(sc)

    # --- the four wires, cut and stripped
    sc = Scene("hallway_wires", OUT, None)
    W.bench(sc, -R_CORE)
    for row, k in enumerate(ORDER):
        y = -row * 3.0
        L_ = cut[k]
        sc.tube([(0, y, 0), (BARE_LD, y, 0)], COPPER, radius=R_CU)
        sc.tube([(BARE_LD, y, 0), (L_ - BARE_X, y, 0)], CORE[k], radius=R_CORE)
        sc.tube([(L_ - BARE_X, y, 0), (L_, y, 0)], COPPER, radius=R_CU)
        lab(sc, (L_, y, 0), k, (120, 0), f"{k}  {L_} mm")
    sc.label((BARE_LD / 2, 0, 0), f"{BARE_LD:g} mm", off=(-30, -60), bg="#fff", border="#333")
    kl = ORDER[-1]
    sc.label((cut[kl] - BARE_X / 2, -9, 0), f"{BARE_X:g} mm", off=(0, 60), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-6, 4, 0), (max(cut.values()) + 16, -13, 0)], (0, -0.35, 1), margin=1.05)
    save(sc)
    # --- bench: XIAO face up; radar lying on its antenna face beside the pin column, header end next
    #     to it, turned 8 deg so that its four pads come in the same order as the four pins: each
    #     wire arches over into its hole, none crosses another
    ZB = -1.25
    Mx_b = np.linalg.inv(L.Mx)                                      # box -> XIAO front-view frame (= bench)
    phi = math.radians(8.0)
    R0 = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]], float)      # model x -> -y, y -> -z, z -> +x
    Rz = np.array([[math.cos(phi), -math.sin(phi), 0], [math.sin(phi), math.cos(phi), 0], [0, 0, 1]])
    c_ld = np.array([33.0, 29.4, ZB + 0.63])
    M_ld_b = rigid(Rz @ R0, c_ld) @ np.linalg.inv(L.Mld)
    Ra = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)        # antenna length along +y, left of the XIAO
    t_a = np.array([-8.0, 2.0, ZB + 0.12 + p.tape])
    M_ant_b = rigid(Ra, t_a) @ np.linalg.inv(L.Ma)
    fb = (rigid(Ra, t_a) @ np.append(n2420().anchors["feed"], 1.0))[:3]
    ub = xiao(ufl_plug=True).anchors["UFL"]
    zc_ = ZB + R_COAX

    def coax_bench(top):
        zu = ub[2] - 0.45
        q = [fb + (0, -0.3, 0), fb + (0, 2.5, 0), np.array([fb[0], top, zc_]), np.array([-3.4, top, zc_]),
             np.array([-3.4, 7.0, zc_]), np.array([-2.6, ub[1], zc_]), np.array([-1.0, ub[1], zu]),
             np.array([ub[0] - 0.9, ub[1], zu])]
        return fillet_path(q, r=3.0, seg=10)
    lo_, hi_ = fb[1] + 6, fb[1] + 80
    for _ in range(40):
        mid_ = (lo_ + hi_) / 2
        lo_, hi_ = (mid_, hi_) if path_len(coax_bench(mid_)) < coax_len + 20 else (lo_, mid_)
    coax_b = coax_bench(lo_)
    for stage in ("soldered", "ufl"):
        st = St(L, ld=M_ld_b, xiao=Mx_b, ant=(M_ant_b if stage == "ufl" else None))
        sc = Scene(f"hallway_{stage}", OUT, None)
        W.bench(sc, ZB)
        draw(sc, st, rt, coax, ld_len=ld_len, coax_len=coax_len + 20, arch=(0, 0, 1), z_floor=ZB, coax_path=coax_b)
        xi = st.part("xiao")
        if stage == "soldered":
            for i, k in enumerate(ORDER):
                lab(sc, xi.anchors[LD_TO_XIAO[k]], k, (-170, -30 + 20 * i), LD_TO_XIAO[k])
            ldp = st.part("ld")
            pts_ = [(-2, -2, 0), (18, 24, 0)] + bbox_pts(ldp.solids["pcb"][0])
            sc.d["camera"] = fit_cam(pts_, (-0.25, -0.75, 1.0), margin=1.02)
        else:
            liner = apply(cq.Solid.makeBox(50.0, 6.6, 0.12, V(-2.5, 0.4, -p.tape - 0.12)), rigid(Ra, t_a))
            sc.mesh(liner, "#c0392b")
            u = xi.anchors["UFL"]
            sc.arrow(u + (0, 9.0, 9.5), u + (0, 1.0, 2.7), radius=0.45)
            ldp = st.part("ld")
            pts_ = [(-16, -1, 0), (18, 24, 0), (-16, lo_ + 2, 0)] + bbox_pts(ldp.solids["pcb"][0])
            sc.d["camera"] = fit_cam(pts_, (-0.1, -0.8, 1.0), margin=1.05)
        save(sc)

    # --- radar into its frame, XIAO held behind the open back, antenna hanging on its coax
    n = L.n_ld
    x_out = Tr(-30.0, -16.0, 5.0)
    ant_hang = Tr(-14.0, -22.0, -16.0)
    ld_out = Tr(0.0, -10.0, -4.2)
    st = St(L, ld=ld_out, xiao=x_out, ant=ant_hang, body=I4)
    sc = Scene("hallway_insert_ld", OUT, None)
    draw(sc, st, rt, coax, ld_len=ld_len, coax_len=coax_len + 20, body_op=0.55)
    ldo = st.part("ld")
    cb = np.mean([ldo.anchors[k] for k in ("5V", "GND", "TX", "RX")], axis=0)
    mv = unit(np.array([0.0, 10.0, 4.2]))
    for dx in (10.0, 26.0):
        base = cb + np.array([dx, 0, 0])
        sc.arrow(base - mv * 9.0, base - mv * 1.4, radius=0.6)
    pts_ = bbox_pts(L.body) + bbox_pts(st.part("xiao").solids["pcb"][0]) + bbox_pts(st.part("ant").solids["pcb"][0])
    sc.d["camera"] = fit_cam(pts_, BACK + np.array([0, 0, 0.3]), margin=1.05)
    save(sc)

    # --- antenna onto the bottom of the body (radar in place, XIAO still out)
    ant_in = Tr(0.0, -4.5, 1.8)
    st = St(L, ld=I4, xiao=x_out, ant=ant_in, body=I4)
    sc = Scene("hallway_antenna", OUT, None)
    draw(sc, st, rt, coax, ld_len=ld_len, coax_len=coax_len + 20)
    for x_ in (-2.0, 16.0):
        sc.arrow((x_, -14.0, 7.0), (x_, -3.0, 5.4), radius=0.6)
    pts_ = bbox_pts(L.body) + bbox_pts(st.part("xiao").solids["pcb"][0])
    sc.d["camera"] = fit_cam(pts_, BACK + np.array([0, 0, 0.55]), margin=1.05)
    save(sc)

    # --- XIAO + plug just behind the open back: the four drops laid into the comb first
    def semi(dy):
        """Final wires, the drops into the XIAO stretched back by dy (the XIAO not yet in)."""
        out = {}
        for k in ORDER:
            r_ = rt[k]
            h_ = np.asarray(r_[-1], float)
            i0 = next(i for i, q in enumerate(r_) if i > 2 and abs(q[0] - h_[0]) < 0.05 and abs(q[2] - h_[2]) < 0.05
                      and q[1] < b.p.run_y - 0.5)
            hm = h_ + (0, -dy, 0)
            out[k] = list(r_[:i0 + 1]) + [hm + (0, 1.4, 0), hm]
        return out
    for nm, dy in (("insert_xiao", 7.0),):
        mv = Tr(0, -dy, 0)
        st = St(L, ld=I4, xiao=mv, ant=I4, body=I4, plug=mv)
        sc = Scene(f"hallway_{nm}", OUT, None)
        draw(sc, st, semi(dy), coax, final=True)
        for x_, z_ in ((-14.0, 17.0), (9.0, 20.0)):
            sc.arrow((x_, -26.0, z_), (x_, -11.0, z_), radius=0.9)
        sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(0, -24, 0)], BACK + np.array([0.4, 0, 0.2]), margin=1.05)
        save(sc)

    # --- everything in place, case see-through, from the hallway
    st = St(L, ld=I4, xiao=I4, ant=I4, plug=I4, body=I4)
    sc = Scene("hallway_routed", OUT, None)
    draw(sc, st, rt, coax, final=True, body_op=1.0, fade=("xiao", "plug"))
    sc.d["camera"] = fit_cam(bbox_pts(L.body), BACK + np.array([0.15, 0, 0.35]), margin=1.03)
    save(sc)

    # --- close with the plate: its shelf slides under the stack of wires
    sc = Scene("hallway_close", OUT, None)
    draw(sc, st, rt, coax, final=True)
    lid_o = L.lid.translate(V(0, -14, 0))
    sc.mesh(lid_o, LID)
    for x_, z_ in ((-20.0, 6.0), (16.0, 22.0)):
        sc.arrow((x_, -34, z_), (x_, -16.5, z_), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + bbox_pts(lid_o) + [(-20, -34, 6)], BACK + np.array([0.5, 0, 0.3]),
                             margin=1.05)
    save(sc)

    # --- section through the stack (X = -8), plate on: the four wires on the shelf, in front of the plug
    xs = -8.0
    keep = [[1, 0, 0, -xs]]
    half = cq.Solid.makeBox(200, 200, 200, V(xs, -100, -100))
    sc = Scene("hallway_shelf", OUT, None)
    for s_, c_ in ((L.body, PLA), (L.lid, LID)):
        sc.mesh(s_.intersect(half), c_)
    for part, g in ((L.ld, "ld"), (L.ant, "ant"), (L.plug, "plug"), (L.xiao, "xiao")):
        for kk, (s_, c_) in part.solids.items():
            h_ = s_.intersect(half)
            if h_.Volume() > 1e-6:
                sc.mesh(h_, c_, group=g, metal=0.55 if kk in ("shell", "usb", "can") else 0.0)
    sc.allow("plug", "xiao")
    for k in ORDER:
        r_ = [np.asarray(q, float) for q in rt[k][1:]]
        seg = [q for q in r_ if q[0] >= xs]
        i1 = next(i for i, q in enumerate(r_) if q[0] >= xs)
        if i1 > 0:
            a_, b_ = r_[i1 - 1], r_[i1]
            t_ = (xs - a_[0]) / (b_[0] - a_[0])
            seg = [a_ + (b_ - a_) * t_ + (0.02, 0, 0)] + seg
        sc.tube(seg, CORE[k], radius=R_CORE)
    for i, k in enumerate(reversed(ORDER)):
        lab(sc, (xs, p.run_y, b.lane_z(3 - i)), k, (-150, -40 + 0 * i))
    sh = b.shelf_info
    sc.label((xs, 6.0, sh["z"][1] - 0.5), "shelf", off=(-120, 90), bg="#fff", border="#333")
    sc.label((xs, 7.4, 3.0), "antenna", off=(-120, 60), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(xs, 0, 0), (xs, b.Dt, b.H), (xs, 0, b.H), (xs, b.Dt, 0)], np.array([-1.0, 0.12, 0.08]),
                             margin=1.08)
    save(sc)

    # --- fixing: tape on the closed box, or the plate screwed first and the box pushed onto it
    sc = Scene("hallway_tape", OUT, None)
    sc.mesh(L.body, PLA).mesh(L.lid, LID)
    sc.tube([c0, np.array([-b.Lo / 2 - 25, c0[1], c0[2]])], JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    tape = cq.Solid.makeBox(b.Lo - 2 * p.wall - 4, 0.9, b.H - p.bottom - p.wall - 4, V(-b.xin + 2, -0.9, p.bottom + 2))
    for x, z in b.screw_xz:
        tape = tape.cut(cq.Solid.makeCylinder(4.0, 5, V(x, -3, z), V(0, 1, 0)))
    sc.mesh(tape, "#4a4f57")
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(0, -2, 0)], np.array([0.35, -1.0, 0.3]), margin=1.1)
    save(sc)

    sc = Scene("hallway_screws", OUT, None)
    wall_ceiling(sc, b)
    sc.mesh(L.lid, LID)
    for x, z in b.screw_xz:
        scr = cq.Solid.makeCone(3.4, 1.7, 1.7, V(x, p.lid + 14, z), V(0, -1, 0)).fuse(
            cq.Solid.makeCylinder(1.5, 16, V(x, p.lid + 12.3, z), V(0, -1, 0)))
        sc.mesh(scr, "#9aa0a6", metal=0.6, rough=0.35, group=f"screw{x}")
        sc.allow(f"screw{x}", "block0")
        sc.arrow((x, p.lid + 34, z), (x, p.lid + 17, z), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.lid) + [(0, 36, 17)], ROOM, margin=1.2)
    save(sc)

    sc = Scene("hallway_closing", OUT, None)
    wall_ceiling(sc, b)
    sc.mesh(L.lid, LID)
    off = np.array([0, 16.0, 0])
    sc.mesh(L.body.translate(V(*off)), PLA)
    sc.tube([c0 + off, np.array([-b.Lo / 2 - 8, c0[1], c0[2]]) + off, np.array([-b.Lo / 2 - 22, c0[1] + 10, c0[2] - 40])],
            JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    for x_ in (-12.0, 12.0):
        sc.arrow((x_, b.Db + 40, 8.0), (x_, b.Db + 24, 8.0), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.body.translate(V(*off))) + bbox_pts(L.lid) + [(0, b.Db + 40, 8)],
                             np.array([-0.8, 0.9, -0.25]), margin=1.12)
    save(sc)

    # --- print bed, parts kit
    bp = on_bed(L.body.rotate(V(0, 0, 0), V(1, 0, 0), -(90 - p.tilt)), -36)
    lp = on_bed(L.lid.rotate(V(0, 0, 0), V(1, 0, 0), 90), 34)
    sc = Scene("hallway_print", OUT, None)
    sc.block((0, 0, -1), (170, 110, 2), "#2f3336")
    sc.mesh(bp, PLA).mesh(lp, LID)
    sc.d["camera"] = fit_cam(bbox_pts(bp) + bbox_pts(lp), (0, -1, 1.1), margin=1.2)
    save(sc)

    sc = Scene("hallway_parts", OUT, None)
    W.bench(sc, 0.0, size=500)
    sc.mesh(bp.translate(V(-10, 45, 0)), PLA)
    sc.mesh(lp.translate(V(10, 45, 0)), LID)
    sc.part(ld2450(with_header=True).placed(rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (-45, -15, 0.63 + 3.5))))
    sc.part(xiao().placed(rigid(np.eye(3), (5, -30, 1.2))))
    sc.part(n2420().placed(rigid(np.eye(3), (-50, -45, 1.6))))
    sc.part(usb_plug().placed(rigid([[0, -1, 0], [1, 0, 0], [0, 0, 1]], (55, -40, 3.3))))
    sc.tube([(55, -15, 3.3), (55, 5, 2), (70, 30, 2), (90, 35, 2)], JACKET, radius=2.0)
    for i, k in enumerate(ORDER):
        y_ = -62 - 2.4 * i
        sc.tube([(-50, y_, R_CORE), (-5, y_, R_CORE)], CORE[k], radius=R_CORE)
    sc.d["camera"] = fit_cam([(-75, -75, 0), (90, 75, 0), (-75, 75, 15), (90, -75, 15)], (0, -0.8, 1), margin=1.02)
    save(sc)
    return L, rt, coax, cut, ld_len, coax_len


# ================================================================ version B: bedroom satellite
SAT_ORDER = ("TX", "RX", "GND", "5V")
SAT_TO = {"TX": "D0", "RX": "D1", "5V": "5V", "GND": "GND"}   # XIAO pin (TX / RX) or LD2450 pad (5V / GND)
SAT_SLACK = 6.0
BARE_SAT = 0.0                                                  # cores leave the jacket insulated
SAT_FAN = {"TX": (-1, 1), "RX": (1, 1), "GND": (-1, -1), "5V": (1, -1)}     # (across, up) at the jacket end


def sat_paths(st, L, lens, jk, jdir, up=(0, 0, 1.0), sag=(0, 0, -1)):
    """Loose satellite cores for a step: from the jacket end (fanned 2 x 2) to the XIAO D0 / D1 (from the
    component side) and to the LD2450 5V / GND holes (from behind, at an angle beside the radar wire)."""
    xi, ld = st.part("xiao"), st.part("ld")
    u = unit(jdir)
    e1 = unit(np.cross(u, up))
    e2 = np.cross(e1, u)
    n = st.vec("ld", L.n_ld)
    fx = st.vec("xiao", (0, 1.0, 0))
    q = 0.36
    out = []
    for k in SAT_ORDER:
        a_, b_ = SAT_FAN[k]
        s0 = np.asarray(jk[0], float) + e1 * a_ * q + e2 * b_ * q
        if k in ("TX", "RX"):
            h_ = xi.anchors[SAT_TO[k]]
            mid = bez(s0, u, h_ + fx * 1.6, fx, lens[k], sag=sag)
            out.append([s0] + mid[1:] + [h_ + fx * 0.02])
        else:
            a = ld.anchors[k]
            v = s0 - a
            w = unit(v - n * (v @ n) + np.array([1e-6, 0, 0]))
            d_ = unit(-n * 0.8 + w * 0.9)
            pre = a + d_ * 1.2
            mid = bez(s0, u, pre, d_, lens[k], sag=sag)
            out.append([s0] + mid[1:] + [a + d_ * 0.02])
    return out


def draw_sat(sc, st, L, jk, paths, fade=(), joints=True):
    """Satellite jacket polyline + its four cores (already routed)."""
    p = L.b.p
    xi = st.part("xiao")
    sc.tube(jk, JACKET, radius=p.sat_d / 2, opacity=0.22 if "sat" in fade else 1.0,
            soft=p.sat_squeeze + 0.05 if st.M["lid"] is not None else 0.0)
    fx = st.vec("xiao", (0, 1.0, 0))
    for k, P_ in zip(SAT_ORDER, paths):
        sc.tube(list(P_), CORE[k], radius=R_CORE)
        if joints and k in ("TX", "RX"):
            h_ = xi.anchors[SAT_TO[k]]
            sc.mesh(cq.Solid.makeCone(0.6, 0.2, 0.4, V(*h_), V(*fx)), SOLDER, metal=0.6, rough=0.3)


def build_sat(OUT, save, table):
    L = Layout(satellite=True)
    b, p = L.b, L.b.p
    # final routes: radar wires and satellite cores untangled together, ends kept on their pads
    rt = L.ld_routes()
    names = list(rt)
    sp = L.sat_plan_routes()
    obst = solids_to_meshes(L.obstacles(), OUT)
    ws = untangle([rt[k][1:] for k in names] + [sp[k] for k in SAT_ORDER], [R_CORE] * 8, obstacles=obst,
                  end0=2.0, end1=2.0, obstacle_margin=0.08)
    rt = {k: [rt[k][0]] + list(w) for k, w in zip(names, ws[:4])}
    sr = {k: list(w) for k, w in zip(SAT_ORDER, ws[4:])}
    coax = L.coax_route()
    cut = {k: W.wire_cut(v[1:], SLACK, BARE_LD, BARE_X) for k, v in rt.items()}
    ld_len = {k: cut[k] - BARE_LD - BARE_X - 1.1 for k in cut}
    scut = {k: W.wire_cut(v, SAT_SLACK, BARE_SAT, BARE_X if k in ("TX", "RX") else BARE_LD, trim=0.0)
            for k, v in sr.items()}
    slen = {k: scut[k] - BARE_SAT - (BARE_X if k in ("TX", "RX") else BARE_LD) - 0.6 for k in scut}
    coax_len = path_len(coax) + 4.0
    table["hallway_end_satellite"] = {
        "ld_wires_mm": cut, "sat_cores_mm": scut, "sat_routed_mm": {k: round(path_len(v), 1) for k, v in sr.items()},
        "bare_mm": {"jacket_end": BARE_SAT, "xiao": BARE_X, "ld": BARE_LD}, "sat_slack_mm": SAT_SLACK,
        "strip_jacket_mm": max(scut.values()), "box": b.report()}
    c0 = L.usb_cable[0]
    jk = L.sat_jacket

    def usb_out(sc, off=np.zeros(3), z_drop=70.0):
        sc.tube([c0 + off, np.array([-b.Lo / 2 - 6, c0[1], c0[2]]) + off, np.array([-b.Lo / 2 - 14, c0[1], c0[2] - 8]) + off,
                 np.array([-b.Lo / 2 - 16, c0[1], c0[2] - z_drop]) + off], JACKET, radius=p.usb_cable_d / 2,
                soft=USB_SQUEEZE)

    # --- installed: both cables leave at the same end, the satellite one along the ceiling corner
    sc = Scene("hallway_sat_installed", OUT, None)
    wall_ceiling(sc, b, x0=-110)
    sc.mesh(L.body, PLA).mesh(L.lid, LID)
    usb_out(sc)
    sc.tube(jk, JACKET, radius=p.sat_d / 2, soft=p.sat_squeeze + 0.05)       # pinched by the plate tongue
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(-b.Lo / 2 - 16, 0, -40), (-b.Lo / 2 - 40, 0, b.H)], ROOM, margin=1.25)
    save(sc)

    # --- satellite cable end: jacket stripped, four cores cut
    sc = Scene("hallway_sat_cable", OUT, None)
    W.bench(sc, -p.sat_d / 2)
    sc.tube([(-40, 0, 0), (0, 0, 0)], JACKET, radius=p.sat_d / 2)
    for i, k in enumerate(SAT_ORDER):
        y = (1.5 - i) * 3.0
        L_ = scut[k]
        be = BARE_X if k in ("TX", "RX") else BARE_LD
        pts = [(0, (1.5 - i) * 0.7, 0), (6, y, 0), (L_ - be, y, 0)]
        sc.tube(fillet_path([np.asarray(q, float) for q in pts], r=3.0), CORE[k], radius=R_CORE)
        sc.tube([(L_ - be, y, 0), (L_, y, 0)], COPPER, radius=R_CU)
        lab(sc, (L_, y, 0), k, (130, 0), f"{k} → {SAT_TO[k]}  {L_} mm")
    sc.label((0, -6, 0), "jacket end: lengths from here", off=(-60, 70), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-14, 8, 0), (max(scut.values()) + 22, -9, 0)], (0, -0.35, 1), margin=1.05)
    save(sc)

    # --- bench: as version A, plus the satellite cable lying beyond the USB end
    ZB = -1.25
    Mx_b = np.linalg.inv(L.Mx)
    phi = math.radians(8.0)
    R0 = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]], float)
    Rz = np.array([[math.cos(phi), -math.sin(phi), 0], [math.sin(phi), math.cos(phi), 0], [0, 0, 1]])
    c_ld = np.array([33.0, 29.4, ZB + 0.63])
    M_ld_b = rigid(Rz @ R0, c_ld) @ np.linalg.inv(L.Mld)
    st = St(L, ld=M_ld_b, xiao=Mx_b)
    xi0, ld0 = st.part("xiao"), st.part("ld")
    pads = np.mean([ld0.anchors[k] for k in ("5V", "GND")], axis=0)
    holes = np.mean([xi0.anchors[k] for k in ("D0", "D1")], axis=0)
    je = np.array([(holes[0] + pads[0]) / 2 - 4.0, max(holes[1], pads[1]) + 13.0, ZB + p.sat_d / 2])
    jk_b = [je, je + np.array([-6.0, 12.0, 0]), je + np.array([-30.0, 40.0, 0])]
    sc = Scene("hallway_sat_soldered", OUT, None)
    W.bench(sc, ZB)
    sp_ = draw(sc, st, rt, coax, ld_len=ld_len, coax_len=coax_len + 20, arch=(0, 0, 1), z_floor=ZB,
               extra=sat_paths(st, L, slen, jk_b, (6.0, -12.0, 0), sag=(0, 0, 1)))
    draw_sat(sc, st, L, jk_b, sp_)
    for i, k in enumerate(SAT_ORDER):
        anc = xi0.anchors[SAT_TO[k]] if k in ("TX", "RX") else ld0.anchors[k]
        off = {"TX": (-170, -60), "RX": (-170, -20), "GND": (130, -120), "5V": (170, 60)}[k]
        lab(sc, anc, k, off, f"{k} → {SAT_TO[k]}")
    sc.d["camera"] = fit_cam([(-3, -2, 0), (18, 24, 0)] + bbox_pts(ld0.solids["pcb"][0]) + [tuple(je)],
                             (-0.25, -0.75, 1.0), margin=1.04)
    save(sc)

    # --- radar into its frame, XIAO held behind the open back; satellite cable hanging out of the back
    x_out = Tr(-30.0, -16.0, 5.0)
    ant_hang = Tr(-14.0, -22.0, -16.0)
    ld_out = Tr(0.0, -10.0, -4.2)
    jk_hang = [np.array([-24.0, -6.0, 26.0]), np.array([-34.0, -8.0, 27.0]), np.array([-46.0, -18.0, 24.0]),
               np.array([-80.0, -30.0, 4.0])]
    st = St(L, ld=ld_out, xiao=x_out, ant=ant_hang, body=I4)
    sc = Scene("hallway_sat_insert_ld", OUT, None)
    sp_ = draw(sc, st, rt, coax, ld_len=ld_len, coax_len=coax_len + 20, body_op=0.55,
               extra=sat_paths(st, L, slen, jk_hang, (1.0, 0.2, -0.1)))
    draw_sat(sc, st, L, jk_hang, sp_)
    ldo = st.part("ld")
    cb = np.mean([ldo.anchors[k] for k in ("5V", "GND", "TX", "RX")], axis=0)
    mv = unit(np.array([0.0, 10.0, 4.2]))
    for dx in (10.0, 26.0):
        base = cb + np.array([dx, 0, 0])
        sc.arrow(base - mv * 9.0, base - mv * 1.4, radius=0.6)
    pts_ = bbox_pts(L.body) + bbox_pts(st.part("xiao").solids["pcb"][0]) + [tuple(jk_hang[1])]
    sc.d["camera"] = fit_cam(pts_, BACK + np.array([0, 0, 0.3]), margin=1.05)
    save(sc)

    # --- XIAO + plug in; the satellite cable still hangs behind the box
    dy = 7.0
    jdy = 9.0
    jk_in = [np.array([b.sat_x0, b.sat_y - jdy, b.sat_z]), np.array([-b.Lo / 2 - 14.0, b.sat_y - jdy, b.sat_z]),
             np.array([-b.Lo / 2 - 60.0, b.sat_y - jdy - 6.0, b.sat_z - 20.0])]

    def semi(dy):
        out = {}
        for k in ORDER:
            r_ = rt[k]
            h_ = np.asarray(r_[-1], float)
            i0 = next(i for i, q in enumerate(r_) if i > 2 and abs(q[0] - h_[0]) < 0.05 and abs(q[2] - h_[2]) < 0.05
                      and q[1] < b.p.run_y - 0.5)
            hm = h_ + (0, -dy, 0)
            out[k] = list(r_[:i0 + 1]) + [hm + (0, 1.4, 0), hm]
        return out

    def loose_sat(sc, st, jk_):
        """Satellite cores for a step drawn after the (final) radar wires: untangled from the parts and
        from those wires."""
        sp0 = sat_paths(st, L, slen, jk_, (1.0, 0, 0))
        fixed = [np.asarray(tb["points"], float) for tb in sc.d["tubes"] if abs(tb["radius"] - R_CORE) < 1e-6]
        allp = untangle(fixed + sp0, [R_CORE] * (len(fixed) + 4), obstacles=scene_obstacles(sc), end0=1.6, end1=1.8,
                        obstacle_margin=0.06)
        return allp[len(fixed):]

    mv = Tr(0, -dy, 0)
    st = St(L, ld=I4, xiao=mv, ant=I4, body=I4, plug=mv)
    sc = Scene("hallway_sat_insert_xiao", OUT, None)
    draw(sc, st, semi(dy), coax, final=True)
    draw_sat(sc, st, L, jk_in, loose_sat(sc, st, jk_in))
    for x_, z_ in ((-14.0, 17.0), (9.0, 20.0)):
        sc.arrow((x_, -26.0, z_), (x_, -11.0, z_), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(0, -24, 0)], BACK + np.array([0.4, 0, 0.2]), margin=1.05)
    save(sc)

    # --- then the jacket into its slot and seat, from the back, over the plug, up to the stop
    st = St(L, ld=I4, xiao=I4, ant=I4, body=I4, plug=I4)
    sc = Scene("hallway_sat_seat", OUT, None)
    draw(sc, st, rt, coax, final=True)
    js = 5.0                                                     # the cores' slack lets the jacket stand this far back
    jk_s = [q + np.array([0, -js, 0]) for q in jk_in[:1]] + [np.array([-b.Lo / 2 - 14.0, b.sat_y - js, b.sat_z]),
                                                             np.array([-b.Lo / 2 - 60.0, b.sat_y - js - 6.0, b.sat_z - 20.0])]
    jk_s[0] = np.array([b.sat_x0, b.sat_y - js, b.sat_z])
    sp_ = []
    for k in SAT_ORDER:
        r_ = [np.asarray(q, float) for q in sr[k]]
        dx = 1.3 if k in ("TX", "GND") else 0.5                  # front pair nearer the end wall: no crossing
        s0 = r_[0] + (0, -js, 0)
        j = next(i for i, q in enumerate(r_) if q[0] > s0[0] + dx + 0.4)
        sp_.append(fillet_path([s0, s0 + (dx, 0, 0), np.array([s0[0] + dx, r_[j][1], r_[j][2]]), r_[j]], r=0.6) + r_[j + 1:])
    draw_sat(sc, st, L, jk_s, sp_)
    for x_ in (-27.5, -22.0):
        sc.arrow((x_, -js - 10, b.sat_z + 3.0), (x_, -js + 0.5, b.sat_z + 3.0), radius=0.6)
    sc.d["camera"] = fit_cam(bbox_pts(L.body.intersect(cq.Solid.makeBox(40, 60, 40, V(-b.Lo / 2 - 2, -10, -5)))) +
                             [(-b.Lo / 2 - 14, -js, b.sat_z), (-b.Lo / 2 - 14, -js - 10, b.sat_z + 3)],
                             np.array([-0.55, -1.0, 0.6]), margin=1.1)
    save(sc)

    # --- everything in place, XIAO and plug see-through
    st = St(L, ld=I4, xiao=I4, ant=I4, plug=I4, body=I4)
    sc = Scene("hallway_sat_routed", OUT, None)
    draw(sc, st, rt, coax, final=True, fade=("xiao", "plug"))
    draw_sat(sc, st, L, jk, [sr[k] for k in SAT_ORDER])
    sc.d["camera"] = fit_cam(bbox_pts(L.body), BACK + np.array([0.15, 0, 0.35]), margin=1.03)
    save(sc)

    # --- close: the plate's ledge slides under the two data cores, its tongue pinches the jacket
    sc = Scene("hallway_sat_close", OUT, None)
    draw(sc, st, rt, coax, final=True)
    draw_sat(sc, st, L, jk, [sr[k] for k in SAT_ORDER])
    lid_o = L.lid.translate(V(0, -14, 0))
    sc.mesh(lid_o, LID)
    for x_, z_ in ((-20.0, 6.0), (16.0, 22.0), (-10.0, 24.2)):
        sc.arrow((x_, -34, z_), (x_, -16.5, z_), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + bbox_pts(lid_o) + [(-20, -34, 6)], BACK + np.array([0.5, 0, 0.3]),
                             margin=1.05)
    save(sc)

    # --- section at X = -8, plate on: data cores on the ledge above the plug, radar wires on the shelf
    xs = -8.0
    half = cq.Solid.makeBox(200, 200, 200, V(xs, -100, -100))
    sc = Scene("hallway_sat_ledge", OUT, None)
    for s_, c_ in ((L.body, PLA), (L.lid, LID)):
        sc.mesh(s_.intersect(half), c_)
    for part, g in ((L.ld, "ld"), (L.ant, "ant"), (L.plug, "plug"), (L.xiao, "xiao")):
        for kk, (s_, c_) in part.solids.items():
            h_ = s_.intersect(half)
            if h_.Volume() > 1e-6:
                sc.mesh(h_, c_, group=g, metal=0.55 if kk in ("shell", "usb", "can") else 0.0)
    sc.allow("plug", "xiao")

    def from_x(r_):
        r_ = [np.asarray(q, float) for q in r_]
        seg = [q for q in r_ if q[0] >= xs]
        i1 = next((i for i, q in enumerate(r_) if q[0] >= xs), None)
        if i1:
            a_, b_ = r_[i1 - 1], r_[i1]
            t_ = (xs - a_[0]) / (b_[0] - a_[0])
            seg = [a_ + (b_ - a_) * t_ + (0.02, 0, 0)] + seg
        return seg
    for k in ORDER:
        sc.tube(from_x(rt[k][1:]), CORE[k], radius=R_CORE)
    for k in ("TX", "RX"):
        sc.tube(from_x(sr[k]), CORE[k], radius=R_CORE)
    li = b.ledge_info
    for i, (k, yl) in enumerate(zip(("TX", "RX"), p.sat_lane_y)):
        lab(sc, (xs, yl, p.sat_lane_z), k, (-170, -70 + 40 * i), f"satellite {k} → {SAT_TO[k]}")
    sc.label((xs, 4.5, li["z"][0] + 0.3), "ledge", off=(-150, 60), bg="#fff", border="#333")
    sc.label((xs, 6.0, b.shelf_info["z"][1] - 0.5), "shelf", off=(-150, 90), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(xs, 0, 0), (xs, b.Dt, b.H), (xs, 0, b.H), (xs, b.Dt, 0)], np.array([-1.0, 0.12, 0.08]),
                             margin=1.08)
    save(sc)

    # --- fixing with screws: body pushed onto the plate, both cables at the end
    sc = Scene("hallway_sat_closing", OUT, None)
    wall_ceiling(sc, b, x0=-110)
    sc.mesh(L.lid, LID)
    off = np.array([0, 16.0, 0])
    sc.mesh(L.body.translate(V(*off)), PLA)
    sc.tube([c0 + off, np.array([-b.Lo / 2 - 8, c0[1], c0[2]]) + off, np.array([-b.Lo / 2 - 22, c0[1] + 10, c0[2] - 40])],
            JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    r_ = p.sat_d / 2
    sc.tube(fillet_path([np.array([b.sat_x0, b.sat_y, b.sat_z]) + off, np.array([-b.Lo / 2 - 1.5, b.sat_y, b.sat_z]) + off,
                         np.array([-b.Lo / 2 - 22, r_ + 0.05, b.H - r_ - 0.05]),
                         np.array([-b.Lo / 2 - 90, r_ + 0.05, b.H - r_ - 0.05])], r=5), JACKET, radius=r_)
    for x_ in (-12.0, 12.0):
        sc.arrow((x_, b.Db + 40, 8.0), (x_, b.Db + 24, 8.0), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.body.translate(V(*off))) + bbox_pts(L.lid) + [(0, b.Db + 40, 8), (-b.Lo / 2 - 40, 0, b.H)],
                             np.array([-0.8, 0.9, -0.25]), margin=1.12)
    save(sc)

    # --- print bed and parts kit
    bp = on_bed(L.body.rotate(V(0, 0, 0), V(1, 0, 0), -(90 - p.tilt)), -36)
    lp = on_bed(L.lid.rotate(V(0, 0, 0), V(1, 0, 0), 90), 34)
    sc = Scene("hallway_sat_print", OUT, None)
    sc.block((0, 0, -1), (170, 110, 2), "#2f3336")
    sc.mesh(bp, PLA).mesh(lp, LID)
    sc.d["camera"] = fit_cam(bbox_pts(bp) + bbox_pts(lp), (0, -1, 1.1), margin=1.2)
    save(sc)

    sc = Scene("hallway_sat_parts", OUT, None)
    W.bench(sc, 0.0, size=500)
    sc.mesh(bp.translate(V(-10, 45, 0)), PLA)
    sc.mesh(lp.translate(V(10, 45, 0)), LID)
    sc.part(ld2450(with_header=True).placed(rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (-45, -15, 0.63 + 3.5))))
    sc.part(xiao().placed(rigid(np.eye(3), (5, -30, 1.2))))
    sc.part(n2420().placed(rigid(np.eye(3), (-50, -45, 1.6))))
    sc.part(usb_plug().placed(rigid([[0, -1, 0], [1, 0, 0], [0, 0, 1]], (55, -40, 3.3))))
    sc.tube([(55, -15, 3.3), (55, 5, 2), (70, 30, 2), (90, 35, 2)], JACKET, radius=2.0)
    sc.tube(fillet_path([np.array(v, float) for v in ((-20, -78, 1.25), (40, -78, 1.25), (75, -66, 1.25), (95, -40, 1.25))],
                        r=12), JACKET, radius=p.sat_d / 2)
    sc.label((40, -78, 1.25), "satellite cable", off=(0, 70), bg="#fff", border="#333")
    for i, k in enumerate(ORDER):
        y_ = -62 - 2.4 * i
        sc.tube([(-50, y_, R_CORE), (-5, y_, R_CORE)], CORE[k], radius=R_CORE)
    sc.d["camera"] = fit_cam([(-75, -90, 0), (95, 75, 0), (-75, 75, 15), (95, -90, 15)], (0, -0.8, 1), margin=1.02)
    save(sc)
    return L, rt, sr, scut


def fillet_joint(p_, r0=0.74, r1=0.17, h=0.42, steps=10):
    """Concave solder fillet on a pad: revolved profile, base r0 on the pad, r1 at height h."""
    prof = [(0.0, 0.0), (r0, 0.0)]
    for i in range(1, steps + 1):
        t = i / steps
        prof.append((r1 + (r0 - r1) * (1 - t) ** 2, h * t))
    prof.append((0.0, h))
    return cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val().translate(V(*p_))


def build_common(OUT, save):
    """HLK-LD2450: header removal, the pads used (back), a wire through a hole (section)."""
    BACK_UP = rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (0, 0, 0.63))      # antenna face on the bench (z = 0)
    hdr = ld2450(with_header=True)
    sc = Scene("ld2450_desolder", OUT, None)
    W.bench(sc, -0.02, c=(0, 0), size=200)
    ldh = hdr.placed(BACK_UP)
    sc.part(ldh, skip=("header", "pins"))
    lift = rigid(np.eye(3), (0, 0, 12))
    for k in ("header", "pins"):
        s_, c_ = hdr.solids[k]
        sc.mesh(apply(apply(s_, BACK_UP), lift), c_, metal=0.55 if k == "pins" else 0.0,
                rough=0.35 if k == "pins" else 0.6, group="header", decor=False)
    for x_ in (13.2, 20.6):
        sc.arrow((x_, 0.5, 3.0), (x_, 0.5, 11.0), radius=0.4)
    sc.d["camera"] = fit_cam(bbox_pts(ldh.solids["pcb"][0]) + [(17, 0, 22)], (0.35, -0.9, 0.75), margin=1.1)
    save(sc)

    sc = Scene("ld2450_pads", OUT, None)
    W.bench(sc, -0.02, c=(0, 0), size=200)
    ldb = ld2450().placed(BACK_UP)
    sc.part(ldb)
    offs = {"5V": (-150, -60), "GND": (-150, 60), "RX": (150, -60), "TX": (150, 0)}
    for k in ("5V", "GND", "TX", "RX"):
        lab(sc, ldb.anchors[k], k, offs[k])
    for k, o in (("3V3", (-150, -10)), ("PA9", (-150, 20)), ("DP", (150, 40)), ("DM", (150, 75))):
        sc.label(ldb.anchors[k], k, off=o, bg="#e6e6e6", color="#666", border="#aaa")
    c_ = np.array([16.9, 0.0, 1.25])
    sc.d["camera"] = fit_cam([c_ + d_ for d_ in [(-7, -6, 0), (7, 6, 0), (-7, 6, 0), (7, -6, 0)]], (0.0, -0.35, 1.0),
                             margin=1.25, target=c_)
    save(sc)

    # wire through the hole from the back, soldered on the antenna side: section through the 5V pad
    FLIP = rigid([[1, 0, 0], [0, 0, -1], [0, 1, 0]], (0, 0, -0.63))         # antenna face up at z = 0
    sc = Scene("ld2450_through_hole", OUT, None)
    ldf = ld2450().placed(FLIP)
    k = "5V"
    pf = ldf.anchors[k + "_front"]
    cut = [[0, -1, 0, float(pf[1])]]                                         # keep y <= pad: section through it
    for kk, (s_, c_) in ldf.solids.items():
        sc.mesh(s_, c_, clip=cut)
    P0 = pf + np.array([0, 0, -1.25])
    core = fillet_path([P0 + (0, 7, -7), P0 + (0, 1.8, -2.6), P0 + (0, 0, -1.4), P0 + (0, 0, -0.3)], r=1.6)
    sc.tube(core, CORE[k], radius=R_CORE)
    M_ = dict(clip=cut, metal=0.6, rough=0.3)
    sc.mesh(cq.Solid.makeCylinder(R_CU, 2.35, V(*(P0 + (0, 0, -0.3))), V(0, 0, 1)), COPPER, **M_)
    sc.mesh(cq.Solid.makeCylinder(0.45, 1.25, V(*P0), V(0, 0, 1)), SOLDER, **M_)
    sc.mesh(fillet_joint(pf), SOLDER, **M_)
    sc.label(pf + (0, 0, 0.8), "≤ 0.8 mm", off=(170, -60), bg="#fff", border="#333")
    sc.label(P0 + (0, 1.0, -2.0), k, off=(-170, 30), bg=CORE[k], color=TXT[k])
    sc.d["camera"] = cam(pf + np.array([-9, 30, 6]), pf + np.array([0, 0, -0.5]), fov=26, ortho=6.5)
    save(sc)


def build_xiao_hole(OUT, save):
    """Radar wire in a round hole of the XIAO, from the component side, soldered there, cut flush
    underneath: section through the 5V pin."""
    sc = Scene("hallway_xiao_hole", OUT, None)
    xb = xiao()
    h = xb.anchors["5V"]
    cut = [[0, -1, 0, float(h[1])]]
    half = cq.Solid.makeBox(60, 60, 20, V(-20, float(h[1]) - 60, -10))
    for kk, (s_, c_) in xb.solids.items():
        sc.mesh(s_.intersect(half), c_, metal=0.55 if kk in ("can", "usb") else 0.0, group="xiao", decor=False)
    sc.tube(fillet_path([h + (-6, 9, 9), h + (-1.5, 2.5, 4.2), h + (0, 0, 2.0), h + (0, 0, 0.04)], r=1.4),
            CORE["5V"], radius=R_CORE)
    sc.mesh(cq.Solid.makeCylinder(R_CU, 1.45, V(*(h + (0, 0, -1.4)))), COPPER, clip=cut, metal=0.6, rough=0.3)
    sc.mesh(cq.Solid.makeCylinder(0.5, 1.2, V(*(h + (0, 0, -1.235)))), SOLDER, clip=cut, metal=0.6, rough=0.3)
    sc.mesh(cq.Solid.makeCone(0.66, 0.2, 0.42, V(*(h + (0, 0, 0.035)))), SOLDER, clip=cut, metal=0.6, rough=0.3)
    sc.label(h + (-1.5, 2.5, 4.2), "LD2450 5V", off=(-200, -30), bg=CORE["5V"], color="#fff")
    sc.label(h + (0, 0, -1.3), "cut flush", off=(160, 60), bg="#fff", border="#333")
    sc.d["camera"] = cam(h + np.array([6, 20, 8]), h + np.array([0.6, 0, -0.2]), fov=26, ortho=9.0)
    save(sc)


def build(OUT):
    os.makedirs(OUT, exist_ok=True)
    scenes, table = [], {}

    def save(sc):
        scenes.append(sc.save())
    build_main(OUT, save, table)
    build_sat(OUT, save, table)
    build_common(OUT, save)
    build_xiao_hole(OUT, save)
    json.dump(table, open(os.path.join(OUT, "wires.json"), "w"), indent=1)
    open(os.path.join(OUT, "scenes.txt"), "w").write("\n".join(os.path.relpath(s_, OUT) for s_ in scenes))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "box"} for k, v in table.items()}, indent=1))


if __name__ == "__main__" and len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
    build(sys.argv[1])
