"""Guide scenes + wire table for the bathroom boxes:
  s2:   LOLIN S2 mini + HLK-LD2410C, flat bar, USB-C plug inside, cable through an end wall;
  xiao: Seeed XIAO ESP32-S3 + HLK-LD2410C + N2420 antenna, upright, USB-C plug inside (the WC
        box with the radar straight out).

usage: python build_bathroom.py <out dir>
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
import build_wc as W                                                               # noqa: E402  (WC helpers)
sys.path.insert(0, os.path.join(HERE, "..", "..", "enclosures", "bathroom", "src"))
from gen_s2 import BoxS2, PS2                                                      # noqa: E402
from gen_xiao import BoxSdb, PS                                                    # noqa: E402
from parts import ld2410c, s2mini, xiao, n2420, usb_plug, rigid, apply             # noqa: E402
from scene import Scene, cam, fit_cam, bbox_pts, fillet_path, path_len             # noqa: E402
from wires import untangle, scene_obstacles, solids_to_meshes                      # noqa: E402

V = cq.Vector
CORE, TXT, BRD = W.CORE, W.TXT, W.BRD
JACKET, COPPER, SOLDER, COAX = W.JACKET, W.COPPER, W.SOLDER, W.COAX
PLA, LID = W.PLA, W.LID
R_CORE, R_CU, R_COAX = W.R_CORE, W.R_CU, W.R_COAX
USB_SQUEEZE = W.USB_SQUEEZE
BARE = 2.5            # stripped ends: through the board + solder, trimmed after
SLACK = 6.0           # room to solder on the bench and to fit the radar with the board hanging out
LD_TO_XIAO = W.LD_TO_XIAO
# LD2410C pad -> S2 mini pin (outer row of the VBUS edge, same order along the box as the pads)
LD_TO_S2 = {"TX": "18@oR", "RX": "16@oR", "GND": "GND@oR", "VCC": "VBUS@oR"}
S2_NAME = {"TX": "GPIO18", "RX": "GPIO16", "GND": "GND", "VCC": "VBUS"}
ORDER = ("TX", "RX", "GND", "VCC")

lab, wall, bench, unit, tr, bez, State, draw_state = W.lab, W.wall, W.bench, W.unit, W.tr, W.bez, W.State, W.draw_state
I4 = np.eye(4)


def Tr(*d):
    return rigid(np.eye(3), d)


def cut_len(ins):
    """Cut length of a radar wire: insulated length + slack + both stripped ends, up to the mm."""
    return int(math.ceil(ins + SLACK + 2 * BARE))


def on_bed(s_, dx):
    bb = s_.BoundingBox()
    return s_.translate(V(-(bb.xmin + bb.xmax) / 2 + dx, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def screws_scene(sc, lid, screw_xz, p, view):
    sc.mesh(lid, LID)
    for x, z in screw_xz:
        scr = cq.Solid.makeCone(3.4, 1.7, 1.7, V(x, p.lid + 14, z), V(0, -1, 0)).fuse(
            cq.Solid.makeCylinder(1.5, 16, V(x, p.lid + 12.3, z), V(0, -1, 0)))
        sc.mesh(scr, "#9aa0a6", metal=0.6, rough=0.35, group=f"screw{x}")
        sc.allow(f"screw{x}", "block0")                                # screwed into the wall plug
        sc.arrow((x, p.lid + 34, z), (x, p.lid + 17, z), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(lid) + [(20, 30, 30)], view, margin=1.15)


# ================================================================ S2 mini box
class S2Layout:
    """X along the box (cable end +X), Y out of the wall, Z across (the S2's VBUS edge at +Z)."""

    def __init__(self):
        b = BoxS2(PS2())
        self.body, self.lid = b.build()
        self.b, p = b, b.p
        # LD2410C: antenna face toward the room, pad row on the -Z edge (translation only)
        self.Mld = rigid(np.eye(3), (b.ld_x, b.D - p.front - 3.49, b.ld_z))
        self.ld = ld2410c().placed(self.Mld)
        self.n_ld = np.array([0, 1.0, 0])
        # S2 mini: components toward the wall, USB end at +X (its VBUS edge lands on +Z)
        R = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
        self.Ms2 = rigid(R, (b.s2_x0, b.s2_y0, b.zc))
        self.s2 = s2mini().placed(self.Ms2)
        self.Mp = rigid(R, (b.rz, b.usb_yc, b.zc))
        self.plug = usb_plug(L=p.plug_l, W=p.plug_w, T=p.plug_t).placed(self.Mp)
        self.usb_cable = [np.array([b.plug_x1, b.usb_yc, b.zc]), np.array([b.Lx + 70, b.usb_yc, b.zc])]

    def ld_routes(self):
        """Radar pad (wire in from the back, soldered on the antenna side) -> along -X under the
        radar, each at its own height (VCC highest) -> up across the S2's bare face to its pin,
        through the comb -> into the hole from the room side, soldered on the component side.
        Returns {name: (full path, insulated part)}."""
        b, p = self.b, self.b.p
        n = self.n_ld
        y_run = b.s2_y1 + p.wire_y
        lane = {"VCC": 0, "GND": 1, "RX": 2, "TX": 3}
        out = {}
        for k, pin in LD_TO_S2.items():
            pad, front = self.ld.anchors[k], self.ld.anchors[k + "_front"]
            hole, comp = self.s2.anchors[pin + "_back"], self.s2.anchors[pin]
            zl = pad[2] + 1.7 - 0.65 * lane[k]
            mid = [pad - n * 0.9, np.array([pad[0] - 1.2, y_run, zl]), np.array([hole[0], y_run, zl]),
                   np.array([hole[0], y_run, hole[2]])]
            ins = fillet_path([pad] + mid + [hole], r=1.0, seg=8)
            out[k] = ([front + n * 0.9] + ins + [comp - np.array([0, 0.9, 0])], ins)
        return out


def s2_joint(sc, s2p, pin, out_dir):
    """Solder on the component side of an S2 pin (out_dir: outward normal of that side)."""
    sc.mesh(cq.Solid.makeCone(0.75, 0.25, 0.45, V(*s2p.anchors[pin]), V(*out_dir)), SOLDER, metal=0.6, rough=0.3)


def build_s2(OUT, save, table):
    L = S2Layout()
    b, p = L.b, L.b.p
    rt = L.ld_routes()
    ins = {k: path_len(v[1]) for k, v in rt.items()}
    cut = {k: cut_len(v) for k, v in ins.items()}
    table["s2"] = {"ld_wires_mm": cut, "routed_mm": {k: round(v, 1) for k, v in ins.items()},
                   "bare_mm": BARE, "slack_mm": SLACK, "box": b.report()}
    n = L.n_ld
    ROOM = np.array([-0.35, 1.0, 0.3])           # from the room, a little from the cable side
    BACK = np.array([0.35, -1.0, 0.45])          # from behind the wall plane, into the open back
    c0 = L.usb_cable[0]

    # --- installed, cable to the left (the box works in any of the four directions)
    sc = Scene("bathroom_s2_installed", OUT, None)
    wall(sc, x0=-40, x1=140, z0=-60, z1=80)
    sc.mesh(L.body, PLA).mesh(L.lid, LID)
    sc.tube([c0, np.array([b.Lx + 8, c0[1], c0[2]]), np.array([b.Lx + 22, c0[1], c0[2] - 6]),
             np.array([b.Lx + 26, c0[1], c0[2] - 40])], JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(b.Lx + 30, 0, -30)], ROOM, margin=1.3)
    save(sc)

    # --- radar wires cut to length
    sc = Scene("bathroom_s2_wires", OUT, None)
    bench(sc, -R_CORE)
    for row, k in enumerate(("VCC", "GND", "RX", "TX")):
        y = -row * 3.0
        L_ = cut[k]
        sc.tube([(0, y, 0), (BARE, y, 0)], COPPER, radius=R_CU)
        sc.tube([(BARE, y, 0), (L_ - BARE, y, 0)], CORE[k], radius=R_CORE)
        sc.tube([(L_ - BARE, y, 0), (L_, y, 0)], COPPER, radius=R_CU)
        lab(sc, (L_, y, 0), k, (120, 0), f"{k}  {L_} mm")
    sc.label((BARE / 2, 0, 0), f"{BARE:g} mm", off=(-30, -60), bg="#fff", border="#333")
    sc.label((cut["VCC"] - BARE / 2, -9, 0), f"{BARE:g} mm", off=(0, 60), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-6, 4, 0), (max(cut.values()) + 16, -13, 0)], (0, -0.35, 1), margin=1.05)
    save(sc)

    # --- S2 pins used, bare side up (the wires go in from this side)
    Rb = [[1, 0, 0], [0, -1, 0], [0, 0, -1]]                 # bare side up, VBUS edge toward -Y
    sc = Scene("bathroom_s2_pins", OUT, None)
    s2b = s2mini().placed(rigid(Rb, (0, 0, 4.5)))
    bench(sc, 0.0, c=(17, 0), size=120)
    sc.part(s2b)
    for i, k in enumerate(ORDER):
        lab(sc, s2b.anchors[LD_TO_S2[k] + "_back"], k, (0, 60 + 45 * (i % 2)), S2_NAME[k])
    sc.label((34.3, 0, 4.5), "USB-C", off=(150, 0), bg="#fff", border="#333")
    sc.label((3.0, 0, 4.5), "antenna", off=(-150, 0), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-6, -16, 0), (40, 16, 0)], (0, -0.45, 1), margin=1.1)
    save(sc)

    # --- bench: S2 bare side up; radar standing on its long edge beside the VBUS edge, back toward
    #     the S2, pad row on top: each wire arches over into its hole (same order on both boards)
    ZB = 0.0
    M_s2_bench = rigid(Rb, (0, 0, ZB + 4.5))
    Rl = np.diag([1.0, -1.0, -1.0])                               # model y -> -Y (back toward +Y), z -> -Z
    pin_x = np.mean([s2b.anchors[LD_TO_S2[k]][0] for k in ORDER])
    pad_x = np.mean([ld2410c().anchors[k][0] for k in ORDER])
    M_ld_bench = rigid(Rl, (pin_x - pad_x, -12.7 - 22.0 + 2.49, ZB + 8.0))
    s2p, ldp = s2mini().placed(M_s2_bench), ld2410c().placed(M_ld_bench)
    nb = np.array([0, -1.0, 0])                                   # out of the radar's antenna face
    paths = []
    for k in ORDER:
        pad, front = ldp.anchors[k], ldp.anchors[k + "_front"]
        hole, comp = s2p.anchors[LD_TO_S2[k] + "_back"], s2p.anchors[LD_TO_S2[k]]
        head = [front + nb * 0.9, pad, pad - nb * 1.0]
        arc = bez(head[-1], -nb + np.array([0, 0, 0.6]), hole + np.array([0, 0, 1.6]), (0, 0, 1),
                  ins[k] + SLACK - 1.0 - 1.6)
        paths.append(head + arc[1:] + [hole + np.array([0, 0, 1.6]), hole, comp + np.array([0, 0, -0.9])])
    sc = Scene("bathroom_s2_soldered", OUT, None)
    bench(sc, ZB)
    sc.part(s2p).part(ldp)
    for k, P in zip(ORDER, untangle(paths, [R_CORE] * 4, obstacles=scene_obstacles(sc), end0=2.5, end1=2.5,
                                    obstacle_margin=0.08)):
        sc.tube(P, CORE[k], radius=R_CORE)
        sc.sphere(ldp.anchors[k + "_front"] + nb * 0.25, SOLDER, radius=0.55)
        s2_joint(sc, s2p, LD_TO_S2[k], (0, 0, -1.0))
        lab(sc, s2p.anchors[LD_TO_S2[k] + "_back"], k, (90, -40 - 40 * ORDER.index(k)), S2_NAME[k])
    sc.d["camera"] = fit_cam(bbox_pts(s2p.solids["pcb"][0]) + bbox_pts(ldp.solids["pcb"][0]), (0.35, -0.75, 0.9),
                             margin=1.05)
    save(sc)

    def scene_parts(sc, ld_M, s2_M, plug=False, cable=False, body_op=1.0, final=False):
        ldp_, s2p_ = L.ld.placed(ld_M), L.s2.placed(s2_M)
        sc.mesh(L.body, PLA, opacity=body_op, group="body")
        sc.part(ldp_, group="ld").part(s2p_, group="s2")
        if plug:
            sc.part(L.plug.placed(s2_M), group="plug")
            sc.allow("plug", "s2")                                    # plug in the USB-C receptacle
        if cable:
            sc.tube(tr(s2_M, L.usb_cable), JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
        if final:
            for k in ORDER:
                sc.tube(rt[k][0], CORE[k], radius=R_CORE)
            return ldp_, s2p_
        wl = []
        dn = s2_M[:3, :3] @ np.array([0, 1.0, 0])                     # room side of the S2
        for k in ORDER:
            pad, front = ldp_.anchors[k], ldp_.anchors[k + "_front"]
            hole, comp = s2p_.anchors[LD_TO_S2[k] + "_back"], s2p_.anchors[LD_TO_S2[k]]
            head = [front + n * 0.9, pad, pad - n * 1.0]
            arc = bez(head[-1], -n, hole + dn * 1.4, dn, ins[k] + SLACK - 1.0 - 1.4, sag=(0, -1, 0))
            wl.append(head + arc[1:] + [hole + dn * 1.4, hole, comp - dn * 0.9])
        for k, P in zip(ORDER, untangle(wl, [R_CORE] * 4, obstacles=scene_obstacles(sc), end0=2.4, end1=2.4,
                                        obstacle_margin=0.08)):
            sc.tube(P, CORE[k], radius=R_CORE)
        return ldp_, s2p_

    # --- radar into its frame, the S2 hanging on its wires just out of the open back
    sc = Scene("bathroom_s2_insert_ld", OUT, None)
    s2_M = Tr(-4.0, -24.0, -8.0)
    ldp_, _ = scene_parts(sc, Tr(0, -6.0, 0), s2_M)
    c_ = np.array([b.ld_x, b.D - p.front - 6.0 - 4.0, b.ld_z])
    for dx in (-6.0, 6.0):
        sc.arrow(c_ + np.array([dx, -10.0, 3.5]), c_ + np.array([dx, -1.0, 3.5]), radius=0.6)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [tr(s2_M, [(b.s2_x0, b.s2_y0, 0)])[0]], BACK, margin=1.1)
    save(sc)

    # --- USB-C plugged into the S2; S2 + plug into the box, the risers into the comb, the cable in
    #     the slot of the end wall (open toward the wall)
    sc = Scene("bathroom_s2_insert_s2", OUT, None)
    scene_parts(sc, I4, Tr(0, -10.0, 0), plug=True, cable=True)
    for x_ in (12.0, 52.0):
        sc.arrow((x_, -26.0, b.zc), (x_, -12.5, b.zc), radius=0.8)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(0, -20, 0), (b.Lx + 20, -20, b.Hz)], BACK, margin=1.08)
    save(sc)

    # --- in place, see-through, from the room
    sc = Scene("bathroom_s2_routed", OUT, None)
    scene_parts(sc, I4, I4, plug=True, cable=True, body_op=0.16, final=True)
    sc.d["camera"] = fit_cam(bbox_pts(L.body), ROOM, margin=1.05)
    save(sc)

    # --- close-up: the four risers between the teeth of the comb (front wall see-through)
    sc = Scene("bathroom_s2_comb", OUT, None)
    scene_parts(sc, I4, I4, plug=True, body_op=0.35, final=True)
    ctr = np.array([np.mean(b.comb_info["x"]), b.s2_y1, b.zc + 4.0])
    for k in ORDER:
        x_ = L.s2.anchors[LD_TO_S2[k] + "_back"][0]
        lab(sc, (x_, b.s2_y1 + p.wire_y, b.comb_info["z"][1] + 1.0), k, (0, -60), S2_NAME[k])
    sc.d["camera"] = fit_cam([ctr + np.array(d_) for d_ in [(-9, 0, -9), (9, 0, 13), (-9, 4, 13), (9, 4, -9)]],
                             np.array([-0.15, 1.0, 0.25]), margin=1.0, target=ctr)
    save(sc)

    # --- close with the wall plate (its tongue pinches the cable in the slot)
    sc = Scene("bathroom_s2_close", OUT, None)
    scene_parts(sc, I4, I4, plug=True, cable=True, final=True)
    lid_o = L.lid.translate(V(0, -14, 0))
    sc.mesh(lid_o, LID)
    for x_ in (8.0, 50.0):
        sc.arrow((x_, -34, b.zc), (x_, -16.5, b.zc), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + bbox_pts(lid_o) + [(8, -34, b.zc)], BACK, margin=1.05)
    save(sc)

    # --- fixing: tape on the closed box, or the plate screwed first and the box pushed onto it
    sc = Scene("bathroom_s2_tape", OUT, None)
    sc.mesh(L.body, PLA).mesh(L.lid, LID)
    sc.tube([c0, np.array([b.Lx + 25, c0[1], c0[2]])], JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    tape = cq.Solid.makeBox(b.s2_x1 - b.s2_x0 - 4, 0.9, b.Hz - 2 * p.wall - 3, V(b.s2_x0 + 2, -0.9, p.wall + 1.5))
    for x, z in b.screw_xz:
        tape = tape.cut(cq.Solid.makeCylinder(4.0, 5, V(x, -3, z), V(0, 1, 0)))
    sc.mesh(tape, "#4a4f57")
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(0, -2, 0)], BACK, margin=1.1)
    save(sc)

    sc = Scene("bathroom_s2_screws", OUT, None)
    wall(sc, x0=-40, x1=140, z0=-60, z1=80)
    screws_scene(sc, L.lid, b.screw_xz, p, ROOM)
    save(sc)

    sc = Scene("bathroom_s2_closing", OUT, None)
    wall(sc, x0=-40, x1=140, z0=-60, z1=80)
    sc.mesh(L.lid, LID)
    off = np.array([0, 16.0, 0])
    sc.mesh(L.body.translate(V(*off)), PLA)
    sc.tube([c0 + off, np.array([b.Lx + 8, c0[1], c0[2]]) + off, np.array([b.Lx + 26, c0[1] + 10, c0[2] - 30])],
            JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    for x_ in (10.0, 52.0):
        sc.arrow((x_, b.D + 34, b.zc), (x_, b.D + 18, b.zc), radius=0.9)
    sc.d["camera"] = fit_cam(bbox_pts(L.body.translate(V(*off))) + bbox_pts(L.lid) + [(10, b.D + 34, b.zc)], ROOM,
                             margin=1.15)
    save(sc)

    # --- print bed, parts kit
    bp = on_bed(L.body.rotate(V(0, 0, 0), V(1, 0, 0), -90), -36)
    lp = on_bed(L.lid.rotate(V(0, 0, 0), V(1, 0, 0), 90), 36)
    sc = Scene("bathroom_s2_print", OUT, None)
    sc.block((0, 0, -1), (170, 110, 2), "#2f3336")
    sc.mesh(bp, PLA).mesh(lp, LID)
    sc.d["camera"] = fit_cam(bbox_pts(bp) + bbox_pts(lp), (0, -1, 1.1), margin=1.2)
    save(sc)

    sc = Scene("bathroom_s2_parts", OUT, None)
    bench(sc, 0.0, size=500)
    sc.mesh(bp.translate(V(-10, 40, 0)), PLA)
    sc.mesh(lp.translate(V(-10, 40, 0)), LID)
    sc.part(ld2410c(with_header=True).placed(rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (-55, -25, 2.49 + 6.0))))
    sc.part(s2mini().placed(rigid(np.eye(3), (-25, -30, 1.2))))
    sc.part(usb_plug().placed(rigid([[0, -1, 0], [1, 0, 0], [0, 0, 1]], (60, -45, 3.3))))
    sc.tube([(60, -20, 3.3), (60, -5, 2), (72, 10, 2), (90, 15, 2)], JACKET, radius=2.0)
    for i, k in enumerate(("VCC", "GND", "RX", "TX")):
        y_ = -55 - 2.4 * i
        sc.tube([(-60, y_, R_CORE), (-20, y_, R_CORE)], CORE[k], radius=R_CORE)
    sc.d["camera"] = fit_cam([(-75, -70, 0), (90, 70, 0), (-75, 70, 15), (90, -70, 15)], (0, -0.8, 1), margin=1.02)
    save(sc)
    return L


# ================================================================ XIAO box
class XiaoLayout:
    """X along the wall (antenna end +X), Y out of the wall, Z up. Same interface as the WC layout
    so that the WC drawing helpers (State, draw_state) work on it."""

    def __init__(self):
        b = BoxSdb(PS())
        self.body, self.lid = b.build()
        self.b, p = b, b.p
        b.P = b.D                                     # name used by the WC helpers
        # LD2410C portrait: turned +90 deg about Y (model x -> -Z, model z -> +X): pad column at -X
        self.Mld = rigid([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], (b.ld_x, b.D - p.front - 3.49, b.ld_z))
        self.ld = ld2410c().placed(self.Mld)
        self.n_ld = np.array([0, 1.0, 0])
        # XIAO: front view x -> -X, y (up) -> +Z, component side toward the room
        self.Mx = rigid([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], (b.x_x1, b.x_y1, b.x_z0))
        self.xiao = xiao(ufl_plug=True).placed(self.Mx)
        # N2420 up the far end wall, radiating face toward the inside (-X), feed at the top
        self.Ma = rigid([[0, 0, -1], [0, 1, 0], [1, 0, 0]], (b.a_x1, b.a_y0, b.a_z0))
        self.ant = n2420(tape=p.tape).placed(self.Ma)
        ux = b.usb_c[0]
        self.ux = ux
        self.Mp = rigid([[0, 1, 0], [0, 0, 1], [1, 0, 0]], (ux, b.usb_yc, b.rz))
        self.plug = usb_plug(L=p.plug_l, W=p.plug_w, T=p.plug_t).placed(self.Mp)
        self.usb_cable = [np.array([ux, b.usb_yc, b.rz + p.plug_l]), np.array([ux, b.usb_yc, b.H + 40])]

    def xpad(self, name):
        return self.xiao.anchors[name]

    def ld_routes(self):
        """Radar pad (wire in from the back, soldered on the antenna side) -> across the gap between
        the radar and the XIAO, each wire in its own lane beside the shield can -> down onto the
        XIAO's component side, into its round hole (soldered there, cut flush underneath)."""
        n = self.n_ld
        face = np.array([0, 1.0, 0])
        lane = {"TX": 4.55, "RX": 3.95, "GND": 3.35, "VCC": 2.75}
        out = {}
        for k, xp in LD_TO_XIAO.items():
            pad, front = self.ld.anchors[k], self.ld.anchors[k + "_front"]
            tgt = self.xpad(xp)
            ym = (pad[1] + tgt[1]) / 2
            pts = [front + n * 0.6, pad, pad - n * 1.1, np.array([lane[k], ym + 1.5, pad[2]]),
                   np.array([lane[k], ym - 1.5, tgt[2]]), tgt + face * 1.4, tgt + face * 0.02]
            out[k] = fillet_path(pts, r=1.2, seg=8)
        return out

    def coax_route(self):
        """N2420 coax: up from the feed, under the top wall in front of the USB cable, down in front of
        the plug, into the gap between the XIAO and the radar, to the U.FL."""
        b = self.b
        f, u = self.ant.anchors["feed"], self.xiao.anchors["UFL"]
        ztop = b.H - b.p.wall
        yf = b.usb_yc + b.p.plug_t / 2 + 1.2
        pts = [f + (0, 0, -0.3), f + (0, 0, 1.6), (f[0] - 2.0, yf + 0.6, ztop - 1.0), (self.ux + 2.0, yf + 0.6, ztop - 1.2),
               (self.ux + 3.5, yf + 0.4, b.rz + 2.0), (u[0] + 1.5, u[1] + 2.6, b.x_z1 - 2.0),
               (u[0] + 0.6, u[1] + 2.4, u[2] + 3.0), u + (0, 0.9, 0.6), u + (0, 0, 0)]
        return fillet_path([np.asarray(p_, float) for p_ in pts], r=2.2, seg=8)

    def obstacles(self):
        sol = [self.body, self.lid, self.plug.solids["overmold"][0], self.plug.solids["shell"][0],
               self.ant.solids["pcb"][0]]
        sol += [s for k, (s, c) in self.ld.solids.items() if k in ("pcb", "parts")]
        sol += [s for k, (s, c) in self.xiao.solids.items() if k in ("pcb", "can", "usb", "misc", "ufl")]
        sol.append(cq.Solid.makeCylinder(self.b.p.usb_cable_d / 2, 30, V(*self.usb_cable[0])))
        return sol


def build_xiao(OUT, save, table):
    L = XiaoLayout()
    b, p = L.b, L.b.p
    ld_r = L.ld_routes()
    names = list(ld_r)
    obst = solids_to_meshes(L.obstacles(), OUT)
    ws = untangle([ld_r[k] for k in names], [R_CORE] * len(names), obstacles=obst, end0=2.0, end1=1.5,
                  obstacle_margin=0.1)
    ld_r = {k: list(v) for k, v in zip(names, ws)}
    coax = L.coax_route()
    cut_ld = {k: W.wire_cut(v[1:], SLACK, 2.5, W.BARE) for k, v in ld_r.items()}
    ld_len = {k: cut_ld[k] - 2.5 - W.BARE - 1.1 for k in cut_ld}
    coax_len = path_len(coax) + 4.0
    table["xiao"] = {"ld_wires_mm": cut_ld, "ld_routed_mm": {k: round(path_len(v[1:]), 1) for k, v in ld_r.items()},
                     "coax_route_mm": round(path_len(coax), 1), "box": b.report()}
    n = L.n_ld
    ROOM = np.array([-0.45, 1.0, 0.3])
    BACKV = np.array([0.3, -1.0, 0.45])
    sat_r = {}

    # --- installed
    sc = Scene("bathroom_xiao_installed", OUT, None)
    wall(sc)
    sc.mesh(L.body, PLA).mesh(L.lid, LID)
    sc.tube(L.usb_cable[:1] + [L.usb_cable[0] + (0, 0, 130)], JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(0, 0, 85)], ROOM, margin=1.25)
    save(sc)

    # --- radar wires cut to length
    sc = Scene("bathroom_xiao_wires", OUT, None)
    bench(sc, -R_CORE)
    for row, k in enumerate(("VCC", "GND", "TX", "RX")):
        y = -row * 3.0
        L_ = cut_ld[k]
        sc.tube([(0, y, 0), (2.5, y, 0)], COPPER, radius=R_CU)
        sc.tube([(2.5, y, 0), (L_ - W.BARE, y, 0)], CORE[k], radius=R_CORE)
        sc.tube([(L_ - W.BARE, y, 0), (L_, y, 0)], COPPER, radius=R_CU)
        lab(sc, (L_, y, 0), k, (120, 0), f"{k}  {L_} mm")
    sc.label((1.25, 0, 0), "2.5 mm", off=(-30, -60), bg="#fff", border="#333")
    sc.label((cut_ld["RX"] - W.BARE / 2, -9, 0), f"{W.BARE:g} mm", off=(0, 60), bg="#fff", border="#333")
    sc.d["camera"] = fit_cam([(-6, 4, 0), (max(cut_ld.values()) + 16, -13, 0)], (0, -0.35, 1), margin=1.05)
    save(sc)

    # --- bench: XIAO face up, radar standing on its long edge beside the pad column (as the WC box)
    ZB = -1.25
    GAP = 6.0
    Mx_b = np.linalg.inv(L.Mx)
    xb = xiao()
    W_ = 17.78
    R = np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1]], float)
    t = np.array([W_ + GAP - 2.49, xb.anchors["5V"][1] - ld2410c().anchors["VCC"][0], ZB + 8.0])
    M_ld_bench = rigid(R, t) @ np.linalg.inv(L.Mld)
    Ra = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)
    t_a = np.array([-8.0, 2.0, ZB + 0.12 + p.tape])
    M_ant_bench = rigid(Ra, t_a) @ np.linalg.inv(L.Ma)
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
        st = State(L, ld=M_ld_bench, xiao=Mx_b, ant=(M_ant_bench if stage == "ufl" else None))
        sc = Scene(f"bathroom_xiao_{stage}", OUT, None)
        bench(sc, ZB)
        draw_state(sc, st, ld_r, sat_r, coax, ld_len=ld_len, coax_len=coax_len + 20, z_floor=ZB, arch=(0, 0, 1),
                   coax_path=coax_b)
        xi = st.xiao()
        if stage == "soldered":
            for k, xp in LD_TO_XIAO.items():
                lab(sc, xi.anchors[xp], k, (-170, 0), xp)
            sc.d["camera"] = fit_cam([(-2, -2, 0), (W_ + GAP + 2, 24, 0), (W_ + GAP, 12, 15)], (-0.3, -0.8, 1.0),
                                     margin=1.05)
        else:
            liner = apply(cq.Solid.makeBox(50.0, 6.6, 0.12, V(-2.5, 0.4, -p.tape - 0.12)), rigid(Ra, t_a))
            sc.mesh(liner, "#c0392b")
            u = xi.anchors["UFL"]
            sc.arrow(u + (0, 9.0, 9.5), u + (0, 1.0, 2.7), radius=0.45)
            sc.d["camera"] = fit_cam([(-16, -1, 0), (W_ + GAP + 2, 24, 0), (W_ + GAP, 12, 15), (-16, lo_ + 2, 0)],
                                     (-0.1, -0.8, 1.0), margin=1.08)
        save(sc)

    # --- radar into its frame, the XIAO held just out of the open back
    def swung(hy, deg=-100):
        """XIAO swung out of the open back like a door, hinged on its pad column (the short radar
        wires stay put); hy: where the column is."""
        hx, th = b.x_x0 + 1.27, math.radians(deg)
        return Tr(hx, hy, 0) @ rigid([[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]],
                                     (0, 0, 0)) @ Tr(-hx, -b.x_y1 + 0.5, 0)
    out_x = swung(b.x_y1 - 7.0)
    ant_hang = Tr(-34.0, -16.0, -44.0)
    st = State(L, ld=Tr(*(-n * 9.0)), xiao=out_x, ant=ant_hang, body=I4)
    sc = Scene("bathroom_xiao_insert_ld", OUT, None)
    draw_state(sc, st, ld_r, sat_r, coax, ld_len=ld_len, coax_len=coax_len + 20, body_op=0.55)
    cb = np.array([b.ld_x, b.D - p.front - 9.0 - 3.0, b.ld_z])
    for dz in (-6.0, 6.0):
        sc.arrow(cb + np.array([3.0, -8.0, dz]), cb + np.array([3.0, -1.0, dz]), radius=0.6)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + bbox_pts(st.xiao().solids["pcb"][0]) +
                             bbox_pts(apply(L.ant.solids["pcb"][0], ant_hang)), BACKV, margin=1.08)
    save(sc)

    # --- antenna into its pocket (radar in place, XIAO still out)
    st = State(L, ld=I4, xiao=swung(b.x_y1 - 1.5), ant=Tr(0.0, -12.5, 0), body=I4)
    sc = Scene("bathroom_xiao_antenna", OUT, None)
    draw_state(sc, st, ld_r, sat_r, coax, ld_len=ld_len, coax_len=coax_len + 10)
    fa = L.ant.anchors["feed"]
    xa, ya = (b.a_x0 + b.a_x1) / 2, b.a_y0 - 12.5
    for z_ in (b.a_z0 + 10.0, b.a_z1 - 10.0):
        sc.arrow((xa, ya - 10.0, z_), (xa, ya - 0.9, z_), radius=0.6)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(xa, ya - 10.0, b.a_z0)], np.array([-0.9, -1.0, 0.45]), margin=1.05)
    save(sc)

    # --- XIAO + plug in, against the posts
    xin = Tr(0, -9.0, 0)
    st = State(L, ld=I4, xiao=xin, ant=I4, body=I4, plug=xin)
    sc = Scene("bathroom_xiao_insert_xiao", OUT, None)
    draw_state(sc, st, ld_r, sat_r, coax, ld_len=ld_len, coax_len=coax_len)
    for x_, z_ in ((8.0, 14), (12.0, 40)):
        sc.arrow((x_, -24, z_), (x_, -9.5, z_), radius=1.0)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(10, -22, 0)], W.SIDE_BACK, margin=1.05)
    save(sc)

    # --- everything in place, see-through, from the room
    st = State(L, ld=I4, xiao=I4, ant=I4, body=I4, plug=I4)
    sc = Scene("bathroom_xiao_routed", OUT, None)
    draw_state(sc, st, ld_r, sat_r, coax, final=True, body_op=0.16)
    sc.d["camera"] = fit_cam(bbox_pts(L.body), ROOM, margin=1.05)
    save(sc)

    # --- close (plate), tape, screws first
    sc = Scene("bathroom_xiao_close", OUT, None)
    draw_state(sc, st, ld_r, sat_r, coax, final=True)
    lid_o = L.lid.translate(V(0, -14, 0))
    sc.mesh(lid_o, LID)
    for x_, z_ in ((6, 8), (20, 50)):
        sc.arrow((x_, -34, z_), (x_, -16, z_), radius=1.0)
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + bbox_pts(lid_o) + [(6, -34, 8)], W.SIDE_BACK, margin=1.05)
    save(sc)

    sc = Scene("bathroom_xiao_tape", OUT, None)
    sc.mesh(L.body, PLA).mesh(L.lid, LID)
    sc.tube(L.usb_cable[:1] + [L.usb_cable[0] + (0, 0, 40)], JACKET, radius=p.usb_cable_d / 2, soft=USB_SQUEEZE)
    tape = cq.Solid.makeBox(b.Lx - p.end - p.wall - 3, 0.9, 40, V(p.wall + 1.5, -0.9, 6))
    for x, z in b.screw_xz:
        tape = tape.cut(cq.Solid.makeCylinder(4.0, 5, V(x, -3, z), V(0, 1, 0)))
    sc.mesh(tape, "#4a4f57")
    sc.d["camera"] = fit_cam(bbox_pts(L.body) + [(10, -2, 0)], (0.45, -1.0, 0.35), margin=1.1)
    save(sc)

    sc = Scene("bathroom_xiao_screws", OUT, None)
    wall(sc)
    screws_scene(sc, L.lid, b.screw_xz, p, ROOM)
    save(sc)

    sc = Scene("bathroom_xiao_closing", OUT, None)
    wall(sc)
    sc.mesh(L.lid, LID)
    off = np.array([0, 16.0, 0])
    sc.mesh(L.body.translate(V(*off)), PLA)
    sc.tube([L.usb_cable[0] + off, L.usb_cable[0] + off + (0, 0, 60)], JACKET, radius=p.usb_cable_d / 2,
            soft=USB_SQUEEZE)
    for x_, z_ in ((6, 10), (20, 46)):
        sc.arrow((x_, b.D + 34, z_), (x_, b.D + 18, z_), radius=1.0)
    sc.d["camera"] = fit_cam(bbox_pts(L.body.translate(V(*off))) + bbox_pts(L.lid) + [(6, b.D + 34, 10)], ROOM,
                             margin=1.15)
    save(sc)

    # --- print bed, parts kit
    bp = on_bed(L.body.rotate(V(0, 0, 0), V(1, 0, 0), -90), -24)
    lp = on_bed(L.lid.rotate(V(0, 0, 0), V(1, 0, 0), 90), 24)
    sc = Scene("bathroom_xiao_print", OUT, None)
    sc.block((0, 0, -1), (150, 120, 2), "#2f3336")
    sc.mesh(bp, PLA).mesh(lp, LID)
    sc.d["camera"] = fit_cam(bbox_pts(bp) + bbox_pts(lp), (0, -1, 1.1), margin=1.2)
    save(sc)

    sc = Scene("bathroom_xiao_parts", OUT, None)
    bench(sc, 0.0, size=500)
    sc.mesh(bp.translate(V(-30, 30, 0)), PLA)
    sc.mesh(lp.translate(V(-10, 30, 0)), LID)
    sc.part(ld2410c(with_header=True).placed(rigid([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (-50, -25, 2.49 + 6.0))))
    sc.part(xiao().placed(rigid(np.eye(3), (-25, -36, 1.2))))
    sc.part(n2420().placed(rigid(np.eye(3), (5, -40, 1.6))))
    sc.part(usb_plug().placed(rigid([[0, -1, 0], [1, 0, 0], [0, 0, 1]], (65, -30, 3.3))))
    sc.tube([(65, -5, 3.3), (65, 20, 2), (80, 45, 2), (100, 50, 2)], JACKET, radius=2.0)
    for i, k in enumerate(("VCC", "GND", "TX", "RX")):
        y_ = -60 - 2.4 * i
        sc.tube([(-70, y_, R_CORE), (-30, y_, R_CORE)], CORE[k], radius=R_CORE)
    sc.d["camera"] = fit_cam([(-75, -70, 0), (100, 60, 0), (-75, 60, 15), (100, -70, 15)], (0, -0.8, 1), margin=1.02)
    save(sc)
    return L


# ================================================================ common
def build_common(OUT, save):
    """Wire through an S2 mini hole from the bare side, soldered on the component side: section
    through the VBUS pin."""
    sc = Scene("s2mini_hole", OUT, None)
    s2b = s2mini()
    h = s2b.anchors["VBUS@oR"]                       # component side
    hb = s2b.anchors["VBUS@oR_back"]                 # bare side
    cut = [[-1, 0, 0, float(h[0])]]                  # keep x <= pin: section through it
    half = cq.Solid.makeBox(60, 60, 20, V(float(h[0]) - 60, -30, -10))
    for kk, (s_, c) in s2b.solids.items():
        h_ = s_.intersect(half)
        if h_.Volume() > 1e-6:
            sc.mesh(h_, c, metal=0.55 if kk in ("usb",) else 0.0, group="s2", decor=False)
    sc.tube(fillet_path([hb + (-7, 6, -8), hb + (-2.0, 1.2, -4.0), hb + (0, 0, -2.0), hb + (0, 0, -0.04)], r=1.4),
            CORE["VCC"], radius=R_CORE)
    sc.mesh(cq.Solid.makeCylinder(R_CU, 1.45, V(*(hb + (0, 0, -0.05)))), COPPER, clip=cut, metal=0.6, rough=0.3)
    sc.mesh(cq.Solid.makeCylinder(0.5, 1.2, V(*(hb + (0, 0, 0.0)))), SOLDER, clip=cut, metal=0.6, rough=0.3)
    sc.mesh(cq.Solid.makeCone(0.75, 0.22, 0.45, V(*h)), SOLDER, clip=cut, metal=0.6, rough=0.3)
    sc.label(hb + (-2.0, 1.2, -4.0), "LD2410C VCC", off=(-220, 20), bg=CORE["VCC"], color="#fff")
    sc.label(h + (0, 0, 0.5), "VBUS", off=(-160, -60), bg="#fff", border="#333")
    sc.label(h + (-4.0, -3.0, 0.0), "component side", off=(-60, -110), bg="#fff", border="#333")
    sc.d["camera"] = cam(h + np.array([14, 9, 5]), h + np.array([0, 0, -0.8]), fov=26, ortho=9.5)
    save(sc)


def build(OUT):
    os.makedirs(OUT, exist_ok=True)
    scenes, table = [], {}

    def save(sc):
        scenes.append(sc.save())
    build_s2(OUT, save, table)
    build_xiao(OUT, save, table)
    build_common(OUT, save)
    json.dump(table, open(os.path.join(OUT, "wires.json"), "w"), indent=1)
    open(os.path.join(OUT, "scenes.txt"), "w").write("\n".join(os.path.relpath(s_, OUT) for s_ in scenes))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "box"} for k, v in table.items()}, indent=1))


if __name__ == "__main__" and len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
    build(sys.argv[1])
