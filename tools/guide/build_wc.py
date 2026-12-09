"""Guide scenes + wire table for the WC box (XIAO ESP32-S3 + LD2410C + N2420 antenna, USB-C plug
inside, optional hallway satellite cable).

usage: python build_wc.py <out dir>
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
sys.path.insert(0, os.path.join(HERE, "..", "..", "enclosures", "wc", "src"))
sys.path.insert(0, HERE)
from gen import BoxXiao, PX                                                     # noqa: E402
from parts import ld2410c, xiao, n2420, usb_plug, rigid, apply, WIRE, xiao_pad_y  # noqa: E402
from scene import Scene, cam, fit_cam, bbox_pts, fillet_path, path_len          # noqa: E402
from wires import untangle, resample_path, scene_obstacles                       # noqa: E402

V = cq.Vector
CORE = {"VCC": WIRE["5V"], "5V": WIRE["5V"], "GND": WIRE["GND"], "TX": WIRE["TX"], "RX": WIRE["RX"]}
TXT = {"VCC": "#fff", "5V": "#fff", "GND": "#fff", "TX": "#222", "RX": "#222"}
BRD = {"RX": "#666"}
JACKET, COPPER, SOLDER, COAX = "#3b3b3b", "#c8ccd0", "#d4d7da", "#5a5f66"
PLA, LID = "#f3f1ec", "#d9d5cc"
WALL, BENCH = "#e9e6e0", "#cfd8d3"
R_CORE, R_CU, R_JACK, R_COAX = 0.32, 0.15, 1.25, 0.6
USB_SQUEEZE = 0.35    # the plate tongue pinches the USB cable by this much, on purpose
# hallway cores in the jacket: 2 x 2 bundle (x, y offsets, box frame); stack order in the ribbon
Q_SAT = {"TX": (-0.325, 0.325), "RX": (-0.325, -0.325), "GND": (0.325, 0.325), "5V": (0.325, -0.325)}
STACK = {"5V": 0, "GND": 1, "RX": 2, "TX": 3}
EXIT = {"5V": 0, "GND": 1, "RX": 2, "TX": 3}       # levels out of the open back, top first
LANE_X = {"5V": 0.62, "GND": 1.27, "RX": 1.92, "TX": 2.57}   # lanes beside the XIAO edge, out from it


BARE = 2.0            # stripped end on the XIAO half-holes / LD holes
SLACK = 6.0           # LD wires: room to solder on the bench, swing the XIAO aside, fit the radar
GLUE = "#efe7cf"

# pin map, radar right (default). LD2410C pad -> XIAO pad; hallway LD2450 wire -> XIAO pad
LD_TO_XIAO = {"VCC": "5V", "GND": "GND", "TX": "D9", "RX": "D10"}
SAT_TO_XIAO = {"5V": "5V", "GND": "GND", "TX": "D7", "RX": "D8"}


class Layout:
    """Everything placed in world coordinates for one version (radar right / left, with or
    without the hallway satellite cable)."""

    def __init__(self, side="right", satellite=True):
        self.side, self.sat = side, satellite
        b = BoxXiao(PX(cable_hole=satellite))
        body, lid = b.build()
        self.b, p = b, b.p
        self.Lx = b.Lx
        mir = side == "left"
        self.mir = mir
        # world mirror for the case (x -> Lx - x); modules get proper placements
        self.MX = rigid(np.diag([-1, 1, 1]), (b.Lx, 0, 0)) if mir else np.eye(4)
        mx = (lambda s: s.mirror("YZ").translate(V(b.Lx, 0, 0))) if mir else (lambda s: s)
        self.body, self.lid = mx(body), mx(lid)
        th = math.radians(p.yaw)
        F = rigid([[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]],
                  (b.s_c * math.cos(th), b.s_c * math.sin(th), b.z_ld))
        Mld = F @ rigid(np.eye(3), (0, -(p.face + 3.49), 0)) @ rigid([[0, 0, -1], [0, 1, 0], [1, 0, 0]], (0, 0, 0))
        if mir:   # mirrored case, LD turned upside down (a proper rotation): mirror X, then flip Z about z_ld
            Mld = rigid(np.diag([1, 1, -1]), (0, 0, 2 * b.z_ld)) @ self.MX @ Mld
        self.Mld = Mld
        self.ld = ld2410c().placed(Mld)
        self.n_ld = (Mld[:3, :3] @ np.array([0, 1.0, 0]))           # out of the antenna face
        # XIAO: front view (xf from the left edge, yf up, h above the component face) -> world
        xs = (b.Lx - 2 * (b.x_x0 + b.x_x1) / 2) if mir else 0.0      # shifted, not mirrored
        self.Mx = rigid([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], (b.x_x1 + xs, b.x_y1, b.x_z0))
        self.xiao = xiao(ufl_plug=True).placed(self.Mx)
        # antenna: N2420 length up (feed at the top), radiating face toward -X (inside)
        Ma = rigid([[0, 0, -1], [0, 1, 0], [1, 0, 0]], (b.a_x1, b.a_y0, b.a_z0))
        self.Ma = self.MX @ Ma if not mir else self.MX @ Ma @ rigid(np.diag([1, 1, 1]), (0, 0, 0))
        if mir:   # mirror is improper: rebuild a proper placement with the radiating face toward +X
            self.Ma = rigid([[0, 0, 1], [0, -1, 0], [1, 0, 0]], (b.Lx - b.a_x1, b.a_y0 + p.ant_w, b.a_z0))
        self.ant = n2420(tape=p.tape).placed(self.Ma)
        # USB-C plug standing on the receptacle, cable up through the top slot
        ux = b.usb_x + xs
        self.Mp = rigid([[0, 1, 0], [0, 0, 1], [1, 0, 0]], (ux, b.usb_yc, b.rz))
        self.plug = usb_plug(L=p.plug_l, W=p.plug_w, T=p.plug_t).placed(self.Mp)
        self.usb_cable = [np.array([ux, b.usb_yc, b.rz + p.plug_l]), np.array([ux, b.usb_yc, b.H + 40])]
        # hallway cable hole (jacket ends flush with the inside of the top wall)
        cx, cy = b.cable_xy
        if mir:
            cx = b.Lx - cx
        self.cable_xy = (cx, cy)
        ze = getattr(b, "jacket_end_z", b.H - p.wall)
        self.jacket_end = np.array([cx, cy, ze])
        self.jacket = [np.array([cx, cy, ze]), np.array([cx, cy, b.H + 60])]
        # hallway core lanes: the guides of the case (hooks, channel) are built around them
        lanes = b.ribbon()["lanes"]
        for i, k in enumerate(sorted(LANE_X, key=LANE_X.get)):
            assert abs(b.x_x0 - LANE_X[k] - lanes[i]) < 1e-6, (k, LANE_X[k], lanes[i])

    def xpad(self, name):
        """XIAO pad, on the component side (world)."""
        return self.xiao.anchors[name]

    def xedge(self, name):
        return self.xiao.anchors[name + "_edge"]


    # ------------------------------------------------------------ wires (radar right)
    def ld_routes(self):
        """LD2410C -> XIAO right column. Each wire: through its hole from the antenna side to the back,
        along the back of the radar (deeper than its chips), then onto the XIAO face between the pad
        column and the shield can, flat on its pad. Pad z rises by one pitch + 1.1 mm."""
        n = self.n_ld
        out = {}
        face = np.array([0, 1.0, 0])                      # XIAO component side (world, radar right)
        for i, (k, xp) in enumerate(sorted(LD_TO_XIAO.items(), key=lambda kv: self.ld.anchors[kv[0]][2])):
            pad, front = self.ld.anchors[k], self.ld.anchors[k + "_front"]
            tgt = self.xpad(xp)
            z0, z1 = pad[2], tgt[2]
            pts = [front + n * 0.6, pad, pad - n * 1.1,
                   pad - n * 2.6 + np.array([0, 0, (z1 - z0) * 0.25]),
                   np.array([tgt[0] + 0.9, tgt[1] + 3.3, z1]),
                   tgt + face * 1.4,
                   tgt + face * 0.02]
            out[k] = fillet_path(pts, r=1.6, seg=8)
        return out

    def sat_routes(self):
        """Hallway cable cores: out of the jacket under the top wall, 90 deg toward the XIAO as a flat
        ribbon against the plate (stacked in z, over the plug), down beside the XIAO edge (one lane
        each), into their half-hole."""
        cx, cy = self.cable_xy
        ztop = self.b.H - self.b.p.wall
        y = self.b.p.lid + 0.34
        x_edge = self.b.x_x0                                # radar-side edge of the XIAO
        lanes = LANE_X
        zrun = {"5V": ztop - 2.55, "GND": ztop - 1.9, "RX": ztop - 1.25, "TX": ztop - 0.6}
        out = {}
        for k, xp in SAT_TO_XIAO.items():
            tgt = self.xpad(xp)
            xl = x_edge - lanes[k]
            ze = self.jacket_end[2]
            lip = getattr(self.b, "lip_z", ztop)
            rb = getattr(self.b, "boss_r", 1.2)
            e = self.xedge(xp)
            # under the stop (the 2 x 2 bundle leaves the hole on the wall side, away from the antenna):
            # each core drops to its own level, moves onto the plate, then rises to its row in the
            # ribbon at its own x, so no core ever crosses another
            qx, qy = Q_SAT[k]
            m = 3 - STACK[k]
            zf = lip - 0.45 - 0.66 * m
            xr = cx - rb - 0.6 - 0.66 * m
            P2 = self.sat_head(k)[2]
            pts = self.sat_head(k)[:3] + [np.array([P2[0], P2[1], zf]), np.array([cx + qx - 0.8, y, zf]),
                                          np.array([xr, y, zf]), np.array([xr, y, zrun[k]]),
                   np.array([xl, y, zrun[k]]), np.array([xl, y, e[2] + 0.9]),
                   np.array([x_edge - 0.9, e[1], e[2]]), e + np.array([0.05, 0, 0])]
            out[k] = fillet_path(pts, r=0.6, seg=8)
        return out

    def sat_tail(self, k):
        """Last part of hallway core k, box frame with the XIAO in place: down its lane beside the
        XIAO edge (one lane each, 5V nearest), into the half-hole."""
        b = self.b
        x_edge = b.x_x0
        e = self.xedge(SAT_TO_XIAO[k])
        xl = x_edge - LANE_X[k]
        y = b.p.lid + 0.34
        return [np.array([xl, y, b.x_z1 + 3.5]), np.array([xl, y, e[2] + 0.9]),
                np.array([x_edge - 0.9, e[1], e[2]]), e + np.array([0.05, 0, 0])]

    def sat_head(self, k):
        """Hallway core k, box frame: in the jacket, through the stop, the bundle shifted toward the
        wall under it; then (box hanging on its cable, plate off) each core drops to its own level
        (5V highest ... TX lowest, the order of their pins) and leaves through the open back."""
        cx, cy = self.cable_xy
        qx, qy = Q_SAT[k]
        J = self.jacket_end
        lip = self.b.lip_z
        dy = self.b.p.core_hole_dy
        zk = lip - 0.45 - 0.7 * EXIT[k]
        P2 = np.array([cx + qx, cy + dy + qy, lip - 0.3])            # through the hole (offset toward the wall)
        jy = cy - 0.12 + qy                                          # bundle in the jacket, nudged toward the hole
        return [np.array([cx + qx, jy, J[2] + 1.0]), np.array([cx + qx, jy, J[2]]), P2,
                np.array([P2[0], P2[1], zk]), np.array([P2[0] + qx * 0.6, -2.5, zk])]

    def coax_route(self):
        """N2420 coax: up from the feed, over the antenna under the top wall, a loose loop in front of
        the plug (room side), down beside the shield can, clear of the fingers, to the U.FL."""
        f, u = self.ant.anchors["feed"], self.xiao.anchors["UFL"]
        pts = [f + (0, 0, -0.3), f + (-0.2, 0, 1.6), (31.5, 12.2, 53.6), (24.0, 13.6, 53.2), (17.5, 13.6, 47.5),
               (19.5, 13.4, 40.5), (26.5, 12.8, 43.5), (28.4, 11.6, 36.0), (27.4, 10.2, 26.0), (26.9, 8.6, 14.0),
               (26.8, 7.3, 8.8), (26.6, 6.3, 6.0), (25.9, 5.7, 5.05), u + (0.75, 0.0, -0.6), u + (0, 0, -0.25)]
        return fillet_path([np.asarray(p, float) for p in pts], r=2.5, seg=8)

    def obstacles(self):
        sol = [self.body, self.lid, self.plug.solids["overmold"][0], self.plug.solids["shell"][0],
               self.ant.solids["pcb"][0]]
        sol += [s for k, (s, c) in self.ld.solids.items() if k in ("pcb", "parts")]
        sol += [s for k, (s, c) in self.xiao.solids.items() if k in ("pcb", "can", "usb", "misc", "ufl")]
        sol.append(cq.Solid.makeCylinder(self.b.p.usb_cable_d / 2, 30, V(*self.usb_cable[0])))
        return sol


def clearance(routes, solids, skip_start=3, skip_end=2, tmp="/tmp", r=R_CORE):
    meshes = []
    for i, s in enumerate(solids):
        f = os.path.join(tmp, f"_wc_clr{i}.stl")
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
        worst = (1e9, None, None)
        for i, m in enumerate(meshes):
            d = -trimesh.proximity.ProximityQuery(m).signed_distance(seg)
            j = int(d.argmin())
            if d[j] < worst[0]:
                worst = (float(d[j]), i, seg[j])
        best[name] = (round(worst[0] - r, 2), worst[1], np.round(worst[2], 2).tolist())
    return best


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--routes":
    L = Layout("right", True)
    sol = L.obstacles()
    print("LD", clearance(L.ld_routes(), sol))
    print("SAT", clearance(L.sat_routes(), sol, skip_start=12, skip_end=10))
    print({k: round(path_len(v), 1) for k, v in L.ld_routes().items()}, {k: round(path_len(v), 1) for k, v in L.sat_routes().items()})
    c = clearance({"coax": L.coax_route()}, [o for i, o in enumerate(sol) if i != 4], skip_start=3, skip_end=4, r=R_COAX)
    print("COAX", c, round(path_len(L.coax_route()), 1))
    sys.exit()

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--probe":
    for side in ("right", "left"):
        L = Layout(side, True)
        b = L.b
        print(side, "Lx", L.Lx, "P", b.P, "H", b.H)
        for k in ("TX", "RX", "OUT", "GND", "VCC"):
            print("  LD", k, np.round(L.ld.anchors[k], 2))
        for k in ("5V", "GND", "3V3", "D10", "D9", "D8", "D7", "D0", "D1"):
            print("  XIAO", k, np.round(L.xpad(k), 2))
        print("  UFL", np.round(L.xiao.anchors["UFL"], 2), "feed", np.round(L.ant.anchors["feed"], 2))
        print("  n_ld", np.round(L.n_ld, 3), "cable", np.round(L.cable_xy, 2), "fingers", [np.round(f, 2) for f in b.fingers])
        print("  plug cable", np.round(L.usb_cable[0], 2))
        # sanity: modules against the case
        for nm, s in (("ld", L.ld.solids["pcb"][0]), ("xiao", L.xiao.solids["pcb"][0]), ("ant", L.ant.solids["pcb"][0]),
                      ("plug", L.plug.solids["overmold"][0])):
            print("  vol", nm, "x body", round(s.intersect(L.body).Volume(), 3), "x lid", round(s.intersect(L.lid).Volume(), 3))
    sys.exit()


# ================================================================ scenes
# Every picture shows the assembly as it is at that step: once two parts are soldered or clipped
# together, they stay connected in every later picture (dangling wires drawn with their real length).
def tr(M, pts):
    return [(M @ np.append(np.asarray(p, float), 1.0))[:3] for p in pts]


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def bez(a, da, b, db, length, n=48, sag=(0, 0, 0)):
    """Smooth wire a -> b leaving a along da and reaching b from the side db points to, with a
    curve length close to `length` (handles grown until it fits; a straight wire if it cannot)."""
    a, b, da, db, sag = np.asarray(a, float), np.asarray(b, float), unit(da), unit(db), np.asarray(sag, float)
    t = np.linspace(0, 1, n)[:, None]

    def curve(h):
        p1, p2 = a + da * h + sag * h * 0.3, b + db * h + sag * h * 0.3
        return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * b
    lo, hi = 0.05, 80.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if path_len(curve(mid)) < length else (lo, mid)
    return list(curve(lo))


def wire_cut(route, slack, bare_a, bare_b, trim=1.0):
    """Cut length of a loose wire: insulated routed length (minus `trim` where its bare end lies on
    the pad) + slack + both stripped ends, rounded up to the mm."""
    return int(math.ceil(path_len(route) - trim + slack + bare_a + bare_b))


def lab(sc, pos, k, off, text=None):
    sc.label(pos, text or k, off=off, bg=CORE[k], color=TXT[k], border=BRD.get(k))


def wall(sc, x0=-60, x1=100, z0=-50, z1=120):
    sc.d["light"] = {"key": [0.6, 1.0, 0.7], "ground": "#e9e5dd", "hemi": 1.0, "ambient": 0.3}
    sc.block(((x0 + x1) / 2, -1.5, (z0 + z1) / 2), (x1 - x0, 3, z1 - z0), WALL)


def bench(sc, z, c=(10, 10), size=400):
    sc.block((c[0], c[1], z - 1.0), (size, size, 2.0), BENCH)


BACK_VIEW = np.array([0.3, -1.0, 0.35])       # from behind the wall plane: into the open back
ROOM_VIEW = np.array([-0.55, 1.0, 0.25])      # from the room, toilet side
SIDE_BACK = np.array([1.0, -0.75, 0.45])      # behind and beside: moves toward / away from the wall stay visible
SIDE_ROOM = np.array([-1.0, 0.7, 0.35])       # room side, from along the wall


class State:
    """Where each part is at one step (4x4 moves applied to the in-box placement), and which ones
    exist yet. Wires between parts are drawn from the real pads."""

    def __init__(self, L, ld=None, xiao=None, ant=None, body=None, plug=None):
        self.L = L
        self.M = {"ld": ld, "xiao": xiao, "ant": ant, "body": body, "plug": plug}

    def placed(self, key, part):
        M = self.M[key]
        return None if M is None else part.placed(M)

    def ld(self):
        return self.placed("ld", self.L.ld)

    def xiao(self):
        return self.placed("xiao", self.L.xiao)

    def ant(self):
        return self.placed("ant", self.L.ant)

    def plug(self):
        return self.placed("plug", self.L.plug)

    def body(self):
        M = self.M["body"]
        return None if M is None else apply(self.L.body, M)

    def vec(self, key, v):
        return self.M[key][:3, :3] @ np.asarray(v, float)

    def pt(self, key, p):
        return tr(self.M[key], [p])[0]


def floor(pts, z0):
    """Keep a dangling wire on the bench (z >= z0)."""
    return [np.array([p_[0], p_[1], max(p_[2], z0)]) for p_ in pts]


def draw_state(sc, st, ld_r, sat_r, coax_final, final=False, ld_len=None, sat_len=None, coax_len=None,
               body_op=1.0, usb=True, z_floor=None, joints=True, arch=None, sat_paths=None, jacket=None,
               coax_path=None, sat_inside=False):
    """sat_inside: the XIAO is swung out of the back on its pad column; the hallway cores run inside
    the box along the open back to it (their slack hangs out behind the box)."""
    L = st.L
    if st.M["body"] is not None:
        sc.mesh(st.body(), PLA, opacity=body_op, group="body")
    ld, xi, an, pl = st.ld(), st.xiao(), st.ant(), st.plug()
    for key, part in (("ld", ld), ("xiao", xi), ("ant", an), ("plug", pl)):
        if part is not None:
            sc.part(part, group=key)
    if pl is not None and xi is not None:
        sc.allow("plug", "xiao")                       # plug pushed into the USB-C receptacle
    if pl is not None and usb:
        sc.tube(tr(st.M["plug"], L.usb_cable), JACKET, radius=L.b.p.usb_cable_d / 2, soft=USB_SQUEEZE)
    face = st.vec("xiao", (0, 1, 0)) if xi is not None else None          # XIAO component side
    inward = st.vec("xiao", (1, 0, 0)) if xi is not None else None        # from the pad column into the board
    if final:
        for k, v in ld_r.items():
            sc.tube(v[1:], CORE[k], radius=R_CORE)
        for k, v in sat_r.items():
            sc.tube(v[1:], CORE[k], radius=R_CORE)
        if an is not None:
            sc.tube(coax_final, COAX, radius=R_COAX)
    else:
        wires = []
        if ld is not None and xi is not None:
            n = st.vec("ld", L.n_ld) if st.M["ld"] is not None else L.n_ld
            for k, xp in LD_TO_XIAO.items():
                a_, f_, b_ = ld.anchors[k], ld.anchors[k + "_front"], xi.anchors[xp]
                head = [f_ + n * 0.6, a_, a_ - n * 1.1]
                if arch is not None:      # on the bench: an arch from the radar pad down into the hole
                    mid = bez(a_ - n * 1.1, unit(-n + np.asarray(arch) * 0.8), b_ + face * 1.6, face, ld_len[k],
                              sag=arch)
                else:
                    edir = st.vec("ld", L.Mld[:3, :3] @ np.array([0, 0, -1.0]))     # toward the pad edge
                    if np.dot(b_ - a_, n) < -1.5:            # XIAO behind the radar: straight back
                        head += [a_ - n * 2.6]
                        d0 = unit(b_ - head[-1])
                    else:                                     # round the pad edge of the radar
                        head += [a_ - n * 1.4 + edir * 1.0, a_ - n * 0.4 + edir * 2.4]
                        d0 = unit(edir + n * 0.6)
                    rest = ld_len[k] - path_len(head[2:])
                    mid = bez(head[-1], d0, b_ + face * 1.6, face, rest, sag=(0, 0, -1))
                if joints:
                    sc.sphere(f_ + n * 0.25, SOLDER, radius=0.5)
                wires.append((head + mid + [b_ + face * 0.02], CORE[k], R_CORE))
                if joints:
                    sc.mesh(cq.Solid.makeCone(0.62, 0.2, 0.4, V(*b_), V(*face)), SOLDER, metal=0.6, rough=0.3)
        if sat_paths is not None:
            for k, pts in sat_paths.items():
                wires.append((pts, CORE[k], R_CORE))
                if joints:
                    sc.sphere(pts[-1] + inward * 0.1, SOLDER, radius=0.42)
        elif st.M["body"] is not None and sat_r and xi is not None:
            back = st.vec("body", (0, -1.0, 0))
            for k, xp in SAT_TO_XIAO.items():
                e_ = xi.anchors[xp + "_edge"]
                head = tr(st.M["body"], L.sat_head(k))               # out of the open back, one level each
                tail = tr(st.M["xiao"], L.sat_tail(k))                # its lane beside the XIAO edge, into the half-hole
                rest = sat_len[k] - path_len(head[1:]) - path_len(tail)
                mid = bez(head[-1], back + st.vec("body", (0, 0, -0.6)), tail[0], st.vec("xiao", (0, 0, 1.0)), rest,
                          sag=unit(back * 1.0 + st.vec("body", (0, 0, -0.5))))
                if z_floor is not None:
                    mid = floor(mid, z_floor + R_CORE)
                wires.append((fillet_path(head, r=0.5) + mid[1:-1] + fillet_path(tail, r=0.6), CORE[k], R_CORE))
                if joints:
                    sc.sphere(e_ + inward * 0.05, SOLDER, radius=0.42)
        if an is not None and xi is not None and coax_path is not None:
            wires.append((coax_path, COAX, R_COAX))
        elif an is not None and xi is not None:
            f_ = an.anchors["feed"]
            fd = st.vec("ant", L.Ma[:3, :3] @ np.array([1.0, 0, 0]))           # along the antenna, feed end
            u = xi.anchors["UFL"]
            head = [f_ - fd * 0.3, f_ + fd * 1.4]
            b = L.b
            if 0 < f_[0] < b.Lx and 0 < f_[1] < b.P and 0 < f_[2] < b.H:      # feed inside the box
                zc = b.H - b.p.wall - 1.6
                if getattr(b, "hook_plates", None):    # satellite: out of the back right of the hook plates
                    x_r = max(q[1] for q in b.hook_plates) + 0.9
                    head += [np.array([x_r, f_[1] - 0.5, zc]), np.array([x_r + 0.5, -6.0, zc - 2.5])]
                else:
                    head += [np.array([f_[0] - 3.0, f_[1] - 1.0, zc]), np.array([f_[0] - 4.5, -3.0, zc - 1.5])]
            head = fillet_path(head, r=1.6)
            d0 = unit(head[-1] - head[-2])
            cx_ = bez(head[-1], d0, u + inward * 1.0, inward, coax_len - path_len(head),
                      sag=(0.6, -1, -0.4) if z_floor is None else (0, -1, 0))
            if z_floor is not None:
                cx_ = floor(cx_, z_floor + R_COAX)
            wires.append((head + cx_[1:] + [u], COAX, R_COAX))
        if wires:
            obst = scene_obstacles(sc)
            ws = untangle([w[0] for w in wires], [w[2] for w in wires],
                          floor_z=(z_floor + R_CORE) if z_floor is not None else None, obstacles=obst)
            for (pts, col, r_), p_ in zip(wires, ws):
                sc.tube(p_, col, radius=r_)
    if st.M["body"] is not None and sat_r:
        sc.tube(jacket if jacket is not None else tr(st.M["body"], L.jacket), JACKET, radius=R_JACK)


def build(OUT):
    os.makedirs(OUT, exist_ok=True)
    scenes, table = [], {}
    I = np.eye(4)
    Tr = lambda *d: rigid(np.eye(3), d)

    def save(sc):
        scenes.append(sc.save())

    for sat in (False, True):
        L = Layout("right", sat)
        b, p = L.b, L.b.p
        tag = "satellite" if sat else "plain"
        ld_r = L.ld_routes()
        sat_r = L.sat_routes() if sat else {}
        coax = L.coax_route()
        cut_ld = {k: wire_cut(v[1:], SLACK, 2.5, BARE) for k, v in ld_r.items()}
        cut_sat = {k: wire_cut(v[1:], 5.0, 0.0, BARE) for k, v in sat_r.items()}
        ld_len = {k: cut_ld[k] - 2.5 - BARE - 1.1 for k in cut_ld}            # insulated, between the bends
        sat_len = {k: cut_sat[k] - BARE - 1.5 for k in cut_sat}
        coax_len = path_len(coax) + 4.0
        table[tag] = {"ld_wires_mm": cut_ld, "ld_routed_mm": {k: round(path_len(v[1:]), 1) for k, v in ld_r.items()},
                      "sat_cores_mm": cut_sat, "sat_jacket_strip_mm": max(cut_sat.values()) if sat else None,
                      "coax_route_mm": round(path_len(coax), 1), "box": b.report()}
        n = L.n_ld

        # --- installed, from the room
        sc = Scene(f"wc_installed_{tag}", OUT, None)
        wall(sc)
        sc.mesh(L.body, PLA).mesh(L.lid, LID)
        sc.tube(L.usb_cable[:1] + [L.usb_cable[0] + (0, 0, 130)], JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
        if sat:
            j = L.jacket[0]
            sc.tube([j, j + (0, 0, 60), j + (30, 0, 90), j + (140, 0, 100)], JACKET, radius=R_JACK)
        sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(0, 0, 85)], ROOM_VIEW, margin=1.25)
        save(sc)

        # --- bench: XIAO face up. LD standing on its long edge beside the XIAO pad column, back toward
        #     it, pad row on top and level with 5V..D9 (one pitch each): each wire arches straight over
        #     into its round hole. B: the box lies on its door side behind, the hallway cores come out of
        #     its open back and run on the bench in the gap between the XIAO edge and the radar, each
        #     turning into the half-hole of its pin.
        ZB = -1.25                                                  # bench top (under the XIAO)
        GAP = 6.0                                                   # XIAO edge -> radar board back
        Mx_b = np.linalg.inv(L.Mx)                                  # box -> XIAO front-view frame (= bench)
        xb = xiao()
        W_ = 17.78
        R = np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1]], float)     # radar y -> x, x -> y, z -> -z
        t = np.array([W_ + GAP - 2.49, xb.anchors["5V"][1] - ld2410c().anchors["VCC"][0], ZB + 8.0])
        M_ld_bench = rigid(R, t) @ np.linalg.inv(L.Mld)
        Rb = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)    # box lying on its door side, top -> +x
        M_body_bench = rigid(Rb, (0.0, 40.0, b.Lx + ZB))
        # antenna lying on its liner left of the XIAO, length along y, feed end up (+y); the coax
        # turns over the top and comes down between the antenna and the XIAO to the U.FL
        Ra = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)
        t_a = np.array([-8.0, 2.0, ZB + 0.12 + p.tape])
        M_ant_bench = rigid(Ra, t_a) @ np.linalg.inv(L.Ma)
        fb = rigid(Ra, t_a) @ np.append(n2420().anchors["feed"], 1.0)
        fb = fb[:3]
        ub = xiao(ufl_plug=True).anchors["UFL"]                         # top of the U.FL plug
        zc_ = ZB + R_COAX

        def coax_bench(top):
            zu = ub[2] - 0.45                                          # coax leaves the side of the plug
            q = [fb + (0, -0.3, 0), fb + (0, 2.5, 0), np.array([fb[0], top, zc_]), np.array([-3.4, top, zc_]),
                 np.array([-3.4, 7.0, zc_]), np.array([-2.6, ub[1], zc_]), np.array([-1.0, ub[1], zu]),
                 np.array([ub[0] - 0.9, ub[1], zu])]
            return fillet_path(q, r=3.0, seg=10)
        lo_, hi_ = fb[1] + 6, fb[1] + 80
        for _ in range(40):
            mid_ = (lo_ + hi_) / 2
            lo_, hi_ = (mid_, hi_) if path_len(coax_bench(mid_)) < coax_len + 20 else (lo_, mid_)
        coax_b = coax_bench(lo_)
        sat_paths, jk = None, None
        if sat:
            Mb = M_body_bench
            cx, cy = L.cable_xy
            je = tr(Mb, [L.jacket_end])[0]
            lanes = {"5V": 0.6, "GND": 1.3, "RX": 2.0, "TX": 2.7}           # in the gap, from the XIAO edge
            zc = ZB + R_CORE
            # one flat ribbon on the bench from the open back of the box to the gap beside the XIAO
            xm = W_ + 1.65
            ctr = [np.array([42.0, 35.0, zc]), np.array([xm + 6.0, 31.5, zc]), np.array([xm, 27.0, zc])]
            sat_paths = {}
            for k, xp in SAT_TO_XIAO.items():
                e_ = xb.anchors[xp + "_edge"]
                xl = W_ + lanes[k]
                o = lanes[k] - 1.65
                rib = []
                for i_, c_ in enumerate(ctr):
                    d_ = unit((ctr[min(i_ + 1, 2)] - ctr[max(i_ - 1, 0)])[:2])
                    rib.append(c_ + np.array([-d_[1], d_[0], 0]) * o)
                hd = tr(Mb, L.sat_head(k))
                drop = hd[-1] + np.array([-0.6, -1.6, 0])
                drop[2] = zc
                tail = [np.array([xl, e_[1] + 1.2, zc]), np.array([W_ + 0.8, e_[1], zc + 0.15]), e_ + (-0.12, 0, 0)]
                sat_paths[k] = fillet_path(hd + [drop] + rib + tail, r=0.7)
            top = tr(Mb, [(cx, cy, b.H + 3.0)])[0]
            jk = [je, top, top + (12, 1.0, zc + R_JACK - R_CORE - top[2]), top + (40, 4.0, zc + R_JACK - R_CORE - top[2])]
        if sat:
            # B, first: the hallway cores into the half-holes (radar not there yet: the gap is free)
            st = State(L, xiao=Mx_b, body=M_body_bench)
            sc = Scene("wc_cores_satellite", OUT, None)
            bench(sc, ZB)
            draw_state(sc, st, ld_r, sat_r, coax, z_floor=ZB, sat_paths=sat_paths, jacket=jk)
            xi = st.xiao()
            for i, (k, xp) in enumerate(SAT_TO_XIAO.items()):
                lab(sc, xi.anchors[xp + "_edge"], k, (-190, -30 + 0 * i), f"{xp}")
            sc.d["camera"] = fit_cam([(-2, -2, 0), (W_ + 6, 24, 0), (0, 58, 0), (57, 58, 0), (57, 40, 36), (0, 40, 36)],
                                     (0.1, -0.85, 1.0), margin=1.05)
            save(sc)
        for stage in ("soldered", "ufl"):
            st = State(L, ld=M_ld_bench, xiao=Mx_b, ant=(M_ant_bench if stage == "ufl" else None),
                       body=(M_body_bench if sat else None))
            sc = Scene(f"wc_{stage}_{tag}", OUT, None)
            bench(sc, ZB)
            draw_state(sc, st, ld_r, sat_r, coax, ld_len=ld_len, sat_len=sat_len, coax_len=coax_len + 20, z_floor=ZB,
                       arch=(0, 0, 1), sat_paths=sat_paths, jacket=jk, coax_path=coax_b)
            xi = st.xiao()
            if stage == "soldered":
                for k, xp in LD_TO_XIAO.items():
                    lab(sc, xi.anchors[xp], k, (-170, 0), xp)
                if sat:
                    for k, xp in SAT_TO_XIAO.items():
                        if xp not in ("5V", "GND"):
                            lab(sc, xi.anchors[xp], k, (-170, 0), xp)
                pts_ = [(-2, -2, 0), (W_ + GAP + 2, 24, 0), (W_ + GAP, 12, 15)]
                sc.d["camera"] = fit_cam(pts_, (-0.3, -0.8, 1.0), margin=1.05 if not sat else 1.25)
            else:
                liner = apply(cq.Solid.makeBox(50.0, 6.6, 0.12, V(-2.5, 0.4, -p.tape - 0.12)), rigid(Ra, t_a))
                sc.mesh(liner, "#c0392b")
                u = xi.anchors["UFL"]
                sc.arrow(u + (0, 9.0, 9.5), u + (0, 1.0, 2.7), radius=0.45)
                pts_ = [(-16, -1, 0), (W_ + GAP + 2, 24, 0), (W_ + GAP, 12, 15), (-16, lo_ + 2, 0)]
                sc.d["camera"] = fit_cam(pts_, (-0.1, -0.8, 1.0), margin=1.08)
            save(sc)

        # --- in the body: radar going into its frame, XIAO held just out of the open back, beside the
        # door-side wall (the short wires allow it); this keeps the radar visible while it goes in
        px, py = b.x_x0 + 0.75, b.x_y1 + 0.3
        th_ = math.radians(0)
        out_x = Tr(px + 13.0, py - 9.0, 0) @ rigid([[math.cos(th_), -math.sin(th_), 0], [math.sin(th_), math.cos(th_), 0],
                                             [0, 0, 1]], (0, 0, 0)) @ Tr(-px, -py, 0)
        ant_hang = Tr(14.0, -10.0, -18.0)
        dn = -n * 2.5 + np.array([0, 0, 1.0])
        st = State(L, ld=Tr(*dn), xiao=out_x, ant=ant_hang, body=I)
        sc = Scene(f"wc_insert_ld_{tag}", OUT, None)
        draw_state(sc, st, ld_r, sat_r, coax, ld_len=ld_len, sat_len=sat_len, coax_len=coax_len + 20, body_op=0.55,
                   sat_inside=True)
        ldo = st.ld()
        cb = (ldo.anchors["OUT"] + ldo.anchors["OUT_front"]) / 2 + st.vec("ld", (0, 0, 1)) * 0 \
            + np.array([0, 0, b.z_ld - L.ld.anchors["OUT"][2]])            # board centre, offset pose
        hh = unit(np.cross(n, (0, 0, 1.0)))
        for base in (cb + np.array([0, 0, 14.0]), cb - hh * 10.0):   # past the top edge and beside the board
            sc.arrow(base - n * 15.0, base - n * 1.2, radius=0.6)
        pts_ = bbox_pts(ldo.solids["pcb"][0]) + bbox_pts(st.xiao().solids["pcb"][0]) + \
            [cb + np.array([0, 0, 15]) - n * 16, cb - np.array([0, 0, 15]) - n * 16, cb + n * 6]
        sc.d["camera"] = fit_cam(pts_, (-0.3, -0.9, 0.6), margin=1.15)
        save(sc)

        # --- antenna into its pocket (radar in its frame, XIAO still out)
        ant_off = Tr(-8.0, -7.0, 0)
        # radar in place now: the XIAO swings out of the back on the radar side, the door side (antenna
        # pocket) stays in view
        th2 = math.radians(-110)
        out_x2 = Tr(px, py - 8.0, 0) @ rigid([[math.cos(th2), -math.sin(th2), 0], [math.sin(th2), math.cos(th2), 0],
                                              [0, 0, 1]], (0, 0, 0)) @ Tr(-px, -py, 0)
        st = State(L, ld=I, xiao=out_x2, ant=ant_off, body=I)
        sc = Scene(f"wc_antenna_{tag}", OUT, None)
        draw_state(sc, st, ld_r, sat_r, coax, ld_len=ld_len, sat_len=sat_len, coax_len=coax_len + 10, sat_inside=True)
        fa = L.ant.anchors["feed"]
        d_ = unit((10.0, 7.0, 0))
        perp = -np.array([-d_[1], d_[0], 0]) * 5.0                         # on the camera side of the antenna
        for dz in (-20, -4):
            sc.arrow(fa + (-10.0, -8.0, dz) + perp, fa + (-1.5, -1.2, dz) + perp, radius=0.7)
        sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(30, -10, 0)], (0.75, -1.0, 0.3), margin=1.05)
        save(sc)

        # --- XIAO + plug going in against the fingers
        xin = Tr(0, -9.0, 0)
        st = State(L, ld=I, xiao=xin, ant=I, body=I, plug=xin)
        sc = Scene(f"wc_insert_xiao_{tag}", OUT, None)
        draw_state(sc, st, ld_r, sat_r, coax, ld_len=ld_len, sat_len=sat_len, coax_len=coax_len)
        for x_, z_ in ((15.0, 14), (24.0, 40)):
            sc.arrow((x_, -24, z_), (x_, -8.5, z_), radius=1.0)
        sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(20, -22, 0)], SIDE_BACK, margin=1.05)
        save(sc)

        # --- everything in place: case see-through, from the room
        st = State(L, ld=I, xiao=I, ant=I, body=I, plug=I)
        sc = Scene(f"wc_routed_{tag}", OUT, None)
        draw_state(sc, st, ld_r, sat_r, coax, final=True, body_op=0.16)
        sc.d["camera"] = fit_cam(bbox_pts(L.body), (-0.2, 1.0, 0.4), margin=1.05)
        save(sc)

        if sat:
            # the hallway cores pushed into the two hooks under the top and the channel down the XIAO
            # edge, from the open back (the plate closes both)
            sc = Scene("wc_guides_satellite", OUT, None)
            draw_state(sc, st, ld_r, sat_r, coax, final=True)
            zr = (b.H - p.wall) - 1.4
            for x0, x1 in b.hooks:
                xm = (x0 + x1) / 2
                sc.arrow((xm, -13.0, zr), (xm, -3.2, zr), radius=0.45)
            xc = sum(b.channel["x"]) / 2
            sc.arrow((xc, -13.0, 38.0), (xc, -3.2, 38.0), radius=0.45)
            pts_ = [(b.x_x0 - 6, 0, b.x_z1 - 2), (b.cable_xy[0] + 3, 0, b.H), (b.x_x0 - 6, 6, b.H),
                    (b.cable_xy[0] + 3, -13, b.x_z1 - 2)]
            sc.d["camera"] = fit_cam(pts_, BACK_VIEW, margin=1.08)
            save(sc)

        if not sat:
            sc = Scene("wc_ld_wires_routed", OUT, None)
            sc.mesh(L.body, PLA, opacity=0.14)
            sc.part(L.ld)
            sc.part(L.xiao)
            for k, v in ld_r.items():
                sc.tube(v[1:], CORE[k], radius=R_CORE)
            pts_ = bbox_pts(L.ld.solids["pcb"][0]) + bbox_pts(L.xiao.solids["pcb"][0])
            sc.d["camera"] = fit_cam(pts_, (0.9, 0.5, 0.6), margin=1.0)
            save(sc)

        # --- close with the plate (tape fixing): everything inside, plate coming from the wall side
        sc = Scene(f"wc_close_{tag}", OUT, None)
        draw_state(sc, st, ld_r, sat_r, coax, final=True)
        sc.mesh(L.lid.translate(V(0, -14, 0)), LID)
        for x_, z_ in ((6, 8), (32, 50)):
            sc.arrow((x_, -34, z_), (x_, -16, z_), radius=1.0)
        sc.d["camera"] = fit_cam(bbox_pts(L.body) + bbox_pts(L.lid.translate(V(0, -14, 0))) + [(6, -34, 8)], SIDE_BACK,
                                 margin=1.05)
        save(sc)

        # --- tape on the wall face of the closed box
        sc = Scene(f"wc_mount_tape_{tag}", OUT, None)
        sc.mesh(L.body, PLA).mesh(L.lid, LID)
        sc.tube(L.usb_cable[:1] + [L.usb_cable[0] + (0, 0, 40)], JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
        if sat:
            sc.tube([L.jacket[0], L.jacket[0] + (0, 0, 30)], JACKET, radius=R_JACK)
        tape = cq.Solid.makeBox(26, 0.9, 40, V(4, -0.9, 9))
        for x, z in b.screw_xz:
            tape = tape.cut(cq.Solid.makeCylinder(4.0, 5, V(x, -3, z), V(0, 1, 0)))
        sc.mesh(tape, "#4a4f57")
        sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(10, -2, 0)], (0.45, -1.0, 0.35), margin=1.1)
        save(sc)

        # --- screws: body with everything inside pushed onto the screwed plate
        sc = Scene(f"wc_closing_{tag}", OUT, None)
        wall(sc)
        sc.mesh(L.lid, LID)
        sc.mesh(L.body.translate(V(0, 16, 0)), PLA)
        sc.tube([L.usb_cable[0] + (0, 16, 0), L.usb_cable[0] + (0, 16, 30), L.usb_cable[0] + (0, 4, 70)], JACKET,
                radius=p.usb_cable_d / 2)
        if sat:
            j = L.jacket[0] + (0, 16, 0)
            sc.tube([j, j + (0, 0, 25), j + (0, -12, 60)], JACKET, radius=R_JACK)
        for x_, z_ in ((14, 8), (30, 46)):
            sc.arrow((x_, 54, z_), (x_, 37, z_), radius=1.0)
        sc.d["camera"] = fit_cam(bbox_pts(L.body.translate(V(0, 16, 0))) + bbox_pts(L.lid) + [(30, 54, 46)], SIDE_ROOM,
                                 margin=1.1)
        save(sc)

        if sat:
            # cable end prepared
            sc = Scene("wc_sat_cable", OUT, None)
            bench(sc, -R_JACK)
            Lmax = max(cut_sat.values())
            sc.tube([(-40, 0, 0), (0, 0, 0)], JACKET, radius=R_JACK)
            for i, k in enumerate(sorted(cut_sat, key=lambda k: -cut_sat[k])):
                y = (1.5 - i) * 3.2
                L_ = cut_sat[k]
                sc.tube(fillet_path([(-1.5, y * 0.1, 0), (0, y * 0.12, 0), (5, y, 0), (L_ - BARE, y, 0)], r=2.5),
                        CORE[k], radius=R_CORE)
                sc.tube([(L_ - BARE, y, 0), (L_, y, 0)], COPPER, radius=R_CU)
                lab(sc, (L_, y, 0), k, (110, 0), f"{k}  {L_} mm")
            yd = -9.0
            sc.arrow((0, yd, 0), (Lmax, yd, 0), color="#555", radius=0.2)
            sc.arrow((Lmax, yd, 0), (0, yd, 0), color="#555", radius=0.2)
            sc.label((Lmax / 2, yd, 0), f"{Lmax} mm", off=(0, 40), bg="#fff", border="#333")
            sc.d["camera"] = fit_cam([(-12, -12, 0), (Lmax + 30, 8, 0)], (0, -0.35, 1), margin=1.03)
            save(sc)

            # cable pushed in from the top until the jacket stops on the lip; only the cores go through
            # and leave under it, out of the open back. Section through the gland axis, parallel to the
            # back (plane y = cy), seen from the open back: bore, lip and core hole cut in half.
            cx, cy = L.cable_xy
            up = np.array([0, 0, 1.0])
            je = L.jacket_end
            keep = cq.Solid.makeBox(18, 25, 18, V(cx - 15, cy, b.H - 16))
            cut_ = L.body.intersect(keep)
            jack = cq.Solid.makeCylinder(R_JACK, 40, V(*je)).cut(cq.Solid.makeCylinder(0.88, 42, V(*(je - up))))
            jack = jack.intersect(cq.Solid.makeBox(10, 10, 60, V(cx - 5, cy, je[2] - 1)))     # sheath cut in half
            gl_cam = cam(je + np.array([7, -46, 6]), je + np.array([-1.5, 0, 0.5]), fov=27)
            sc = Scene("wc_sat_thread", OUT, None)
            sc.mesh(cut_, PLA)
            sc.mesh(jack, JACKET)
            th_paths = []
            for i, k in enumerate(("5V", "GND", "RX", "TX")):
                hd = L.sat_head(k)
                hd[0] = hd[0] + up * 8.0                                # cores run up inside the jacket
                hp = fillet_path(hd, r=0.8)
                out_ = hd[-1]
                tail = bez(out_, unit(hd[-1] - hd[-2]), out_ + (-6 + i * 2.2, -8.0, -20), (0, 0, 1), 26,
                           sag=(0, -0.4, -1))
                th_paths.append(hp + tail[1:])
            for k, p_ in zip(("5V", "GND", "RX", "TX"), untangle(th_paths, [R_CORE] * 4)):
                sc.tube(p_, CORE[k], radius=R_CORE)
            sc.arrow(np.array([cx + 3.6, cy - 1.5, b.H + 13]), np.array([cx + 3.6, cy - 1.5, b.H + 2.5]), radius=0.6)
            sc.d["camera"] = gl_cam
            save(sc)

            # hot glue dot inside, under the stop lip, on the cores where they leave it (open back side)
            st = State(L, ld=I, xiao=I, ant=I, body=None, plug=I)
            sc = Scene("wc_sat_glue", OUT, None)
            sc.mesh(cut_, PLA, group="body")
            sc.mesh(jack, JACKET)
            draw_state(sc, st, ld_r, {}, coax, final=True)
            for k, v in sat_r.items():
                sc.tube(v[1:], CORE[k], radius=R_CORE)
            g = np.array([cx, cy + p.core_hole_dy, b.lip_z - 0.7])            # where the cores leave the stop
            sc.sphere(g, GLUE, radius=1.2, opacity=0.92)
            sc.sphere(g + (-0.9, -0.3, -0.3), GLUE, radius=0.9, opacity=0.92)
            sc.arrow(g + (-5.5, -13, -6.5), g + (-1.2, -2.6, -1.4), radius=0.45)
            sc.d["camera"] = gl_cam
            save(sc)

    # ---------------------------------------------------------- common pictures
    L = Layout("right", False)
    b, p = L.b, L.b.p
    ld_r = L.ld_routes()
    cut_ld = {k: wire_cut(v[1:], SLACK, 2.5, BARE) for k, v in ld_r.items()}

    # radar wires cut to length
    sc = Scene("wc_wires", OUT, None)
    bench(sc, -R_CORE)
    for row, k in enumerate(("VCC", "GND", "TX", "RX")):
        y = -row * 3.0
        L_ = cut_ld[k]
        sc.tube([(0, y, 0), (2.5, y, 0)], COPPER, radius=R_CU)
        sc.tube([(2.5, y, 0), (L_ - BARE, y, 0)], CORE[k], radius=R_CORE)
        sc.tube([(L_ - BARE, y, 0), (L_, y, 0)], COPPER, radius=R_CU)
        lab(sc, (L_, y, 0), k, (120, 0), f"{k}  {L_} mm")
    sc.label((1.25, 0, 0), "2.5 mm", off=(-30, -60), bg="#fff", border="#333")
    sc.label((cut_ld["VCC"] - BARE / 2, -9, 0), f"{BARE:g} mm", off=(0, 60), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-6, 4, 0), (max(cut_ld.values()) + 16, -13, 0)], (0, -0.35, 1), margin=1.05)
    save(sc)

    # radar with its four wires soldered (antenna side up, wires out from under the pad row)
    sc = Scene("wc_ld_wired", OUT, None)
    bench(sc, -2.0)
    R = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)
    ldw = ld2410c().placed(rigid(R, (0, 0, -2.49 + 1.5)))
    sc.part(ldw)
    for k in ("VCC", "GND", "TX", "RX"):
        a_, f_ = ldw.anchors[k], ldw.anchors[k + "_front"]
        L_ = cut_ld[k] - 2.5
        w = fillet_path([f_ + (0, 0, 0.2), a_, a_ + (0, 0, -1.0), a_ + (-2.0, 0, -1.9), a_ + (-(L_ - 3.0), 0, -1.9)], r=0.9)
        sc.tube(w, CORE[k], radius=R_CORE)
        sc.tube([w[-1], w[-1] + (-BARE, 0, 0)], COPPER, radius=R_CU)
        sc.sphere(f_ + (0, 0, 0.2), SOLDER, radius=0.55)
        lab(sc, f_ + (0, 0, 0.3), k, (0, -70))
    sc.d["camera"] = fit_cam([(-28, -12, 0), (10, 12, 3)], (0.1, -0.6, 1.0), margin=1.1)
    save(sc)

    # wire through a round hole of the XIAO, soldered on the component side; B: hallway core in the
    # half-hole of the same pin. Section through the 5V pin, seen from the edge side.
    for name, both in (("xiao_hole", False), ("xiao_hole_edge", True)):
        sc = Scene(name, OUT, None)
        xb = xiao()
        h, e = xb.anchors["5V"], xb.anchors["5V_edge"]
        cut = [[0, -1, 0, float(h[1])]]                             # keep y <= pin: section through it
        half = cq.Solid.makeBox(60, 60, 20, V(-20, float(h[1]) - 60, -10))
        for kk, (s_, c) in xb.solids.items():
            sc.mesh(s_.intersect(half), c, metal=0.55 if kk in ("can", "usb") else 0.0, group="xiao", decor=False)
        sc.tube(fillet_path([h + (-6, 9, 9), h + (-1.5, 2.5, 4.2), h + (0, 0, 2.0), h + (0, 0, 0.04)], r=1.4),
                CORE["VCC"], radius=R_CORE)
        sc.mesh(cq.Solid.makeCylinder(R_CU, 1.45, V(*(h + (0, 0, -1.4)))), COPPER, clip=cut, metal=0.6, rough=0.3)
        sc.mesh(cq.Solid.makeCylinder(0.5, 1.2, V(*(h + (0, 0, -1.235)))), SOLDER, clip=cut, metal=0.6, rough=0.3)
        sc.mesh(cq.Solid.makeCone(0.66, 0.2, 0.42, V(*(h + (0, 0, 0.035)))), SOLDER, clip=cut, metal=0.6, rough=0.3)
        sc.label(h + (-1.5, 2.5, 4.2), "LD2410C VCC", off=(-200, -30), bg=CORE["VCC"], color="#fff")
        if both:
            sc.tube(fillet_path([e + (9, 7, -0.6), e + (4, 1.5, -0.1), e + (1.4, 0, 0), e + (0.05, 0, 0)], r=1.4),
                    CORE["5V"], radius=R_CORE)
            sc.sphere(e + (-0.1, 0, 0), SOLDER, radius=0.4)
            sc.label(e + (4, 1.5, -0.1), "LD2450 5V", off=(150, 50), bg=CORE["5V"], color="#fff")
        sc.d["camera"] = cam(h + np.array([6, 20, 8]), h + np.array([0.6, 0, -0.2]), fov=26, ortho=9.0)
        save(sc)

    # XIAO pin map (before soldering)
    sc = Scene("wc_xiao_pins", OUT, None)
    bench(sc, -1.2, c=(8.9, 10), size=120)
    xb = xiao()
    sc.part(xb)
    for xp, k, extra in (("5V", "VCC", ""), ("GND", "GND", ""), ("D10", "RX", " ← LD RX"), ("D9", "TX", " ← LD TX"),
                         ("D8", "RX", " ← LD2450 RX"), ("D7", "TX", " ← LD2450 TX")):
        lab(sc, xb.anchors[xp], k, (190, 0), xp + extra)
    sc.label(xb.anchors["UFL"], "U.FL", off=(-150, 40), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-6, -3, 0), (24, 24, 0)], (0, -0.25, 1), margin=1.2, target=(14, 10.5, 0))
    save(sc)

    # print bed
    sc = Scene("wc_print", OUT, None)
    sc.block((0, 0, -1), (170, 120, 2), "#2f3336")

    def on_bed(s_, dx):
        bb = s_.BoundingBox()
        return s_.translate(V(-(bb.xmin + bb.xmax) / 2 + dx, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    bp = on_bed(L.body.rotate(V(0, 0, 0), V(0, 0, 1), -p.yaw).rotate(V(0, 0, 0), V(1, 0, 0), -90), -28)
    lp = on_bed(L.lid.rotate(V(0, 0, 0), V(1, 0, 0), 90), 30)
    sc.mesh(bp, PLA).mesh(lp, LID)
    sc.d["camera"] = fit_cam(bbox_pts(bp) + bbox_pts(lp), (0, -1, 1.1), margin=1.2)
    save(sc)

    # wall plate screwed first (screw fixing)
    sc = Scene("wc_mount_screws", OUT, None)
    wall(sc)
    sc.mesh(L.lid, LID)
    for x, z in b.screw_xz:
        scr = cq.Solid.makeCone(3.4, 1.7, 1.7, V(x, p.lid + 14, z), V(0, -1, 0)).fuse(
            cq.Solid.makeCylinder(1.5, 16, V(x, p.lid + 12.3, z), V(0, -1, 0)))
        sc.mesh(scr, "#9aa0a6", metal=0.6, rough=0.35, group=f"screw{x}")
        sc.allow(f"screw{x}", "block0")                                # screwed into the wall plug
        sc.arrow((x, p.lid + 34, z), (x, p.lid + 17, z), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.lid) + [(20, 30, 30)], ROOM_VIEW, margin=1.1)
    save(sc)

    # parts kit
    sc = Scene("wc_parts", OUT, None)
    bench(sc, 0.0, size=500)
    sc.mesh(bp.translate(V(-30, 30, 0)), PLA)
    sc.mesh(lp.translate(V(-10, 30, 0)), LID)
    sc.part(ld2410c(with_header=True).placed(rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (-50, -25, 2.49 + 6.0))))
    sc.part(xiao().placed(rigid(np.eye(3), (-25, -36, 1.2))))
    sc.part(n2420().placed(rigid(np.eye(3), (5, -40, 1.6))))
    sc.part(usb_plug().placed(rigid([[0, -1, 0], [1, 0, 0], [0, 0, 1]], (65, -30, 3.3))))
    sc.tube([(65, -5, 3.3), (65, 20, 2), (80, 45, 2), (100, 50, 2)], JACKET, radius=2.0)
    sc.tube([(-70, -55, R_JACK), (40, -55, R_JACK), (70, -62, R_JACK)], JACKET, radius=R_JACK)
    sc.d["camera"] = fit_cam([(-75, -65, 0), (100, 60, 0), (-75, 60, 15), (100, -65, 15)], (0, -0.8, 1), margin=1.02)
    save(sc)

    json.dump(table, open(os.path.join(OUT, "wires.json"), "w"), indent=1)
    open(os.path.join(OUT, "scenes.txt"), "w").write("\n".join(os.path.relpath(s_, OUT) for s_ in scenes))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "box"} for k, v in table.items()}, indent=1))


if __name__ == "__main__" and len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
    build(sys.argv[1])
