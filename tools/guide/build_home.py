"""The enclosures in a home: an overview of the flat with every sensor and its coverage, then one view
per enclosure at its place, close enough to see it, far enough to see the room around it.

The flat is a simplified version of the one these enclosures were drawn for (hallway in an L, WC and
bathroom on the left of the entrance, two bedrooms, living room + kitchen). Rooms and furniture are
plain shapes; the enclosures are the real models, placed as their guides mount them.

usage: python build_home.py <out dir>      (scenes + scenes.txt, rendered like the guide scenes)
"""
import math
import os
import sys

import cadquery as cq
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "enclosures", "bedroom-corner", "src"))
import build_wc as BW                                                             # noqa: E402
import build_bathroom as BB                                                       # noqa: E402
import build_hallway_end as BH                                                    # noqa: E402
import build_hallway_satellite as BS                                              # noqa: E402
from gen_corner import BoxCoin, PCo                                               # noqa: E402
from parts import rigid, apply                                                    # noqa: E402
from scene import Scene, cam, fillet_path                                         # noqa: E402
from contextlib import contextmanager                                             # noqa: E402

V = cq.Vector
H = 2500.0                      # ceiling
T = 70.0                        # partition walls
TE = 200.0                      # outer wall at the entrance
DOOR_H = 2040.0                 # door openings
PLA, LID = "#f3f1ec", "#d9d5cc"
JACKET = BW.JACKET
WALL, CEIL = "#e2ddd4", "#f2f0ea"
WOOD, TILE, TILE_W = "#c7a77f", "#d3d4cf", "#e9e8e3"
TRIM, LEAF = "#f7f6f2", "#ece8df"
USB_R = USB_R_END = USB_R_BATH = 2.0
SENSOR_COL = {"wc": "#d1495b", "bath": "#2f7fb5", "bed1": "#7a5cb8", "bed2": "#c4458f", "end": "#2a9d8f", "ent": "#e09f3e",
              "fp2s": "#5b8c3a", "fp2k": "#b5838d"}


class HScene(Scene):
    """Scene where the meshes of one piece of furniture share a group (they touch on purpose)."""
    cur = None
    n = 0

    def mesh(self, shape, color, group=None, **kw):
        return super().mesh(shape, color, group=group or self.cur, **kw)


@contextmanager
def piece(sc):
    HScene.n += 1
    sc.cur = f"piece{HScene.n}"
    try:
        yield
    finally:
        sc.cur = None


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r=8.0):
    s = box(x0, x1, y0, y1, z0, z1)
    try:
        return cq.Workplane(obj=s).edges().fillet(r).val()
    except Exception:
        return s


def P(M, p):
    return (M @ np.append(np.asarray(p, float), 1.0))[:3]


# ---------------------------------------------------------------- the flat (interior faces, mm)
# X east, Y north, Z up, floor Z = 0.
HALL1 = (0, 1500, 0, 5000)               # entrance leg, entrance door in the south wall
HALL2 = (0, 6600, 3500, 5000)            # the leg turning right (east) toward the living room
WC = (-1570, -70, 700, 1600)
BATH = (-2270, -70, 1670, 3670)
BED1 = (0, 3300, 5070, 8400)
BED2 = (3370, 6600, 5070, 8400)
LIVING = (6670, 11170, 400, 8400)
DOORS = {"entrance": (300, 1200), "wc": (770, 1500), "bath": (2200, 2930), "bed1": (400, 1130),
         "bed2": (3950, 4680)}


class Walls:
    """Wall blocks with door / window holes. Holes: (u0, u1, z0, z1) along the wall."""

    def __init__(self, sc, color=WALL, skip=()):
        self.sc, self.color, self.skip = sc, color, set(skip)

    def x(self, name, x0, x1, y0, y1, holes=(), z1=H):
        """Wall running along X between faces y0..y1."""
        if name in self.skip:
            return
        self._run(lambda u0, u1, v0, v1: ((u0 + u1) / 2, (y0 + y1) / 2, (v0 + v1) / 2, u1 - u0, y1 - y0, v1 - v0),
                  x0, x1, holes, z1)

    def y(self, name, x0, x1, y0, y1, holes=(), z1=H):
        if name in self.skip:
            return
        self._run(lambda u0, u1, v0, v1: ((x0 + x1) / 2, (u0 + u1) / 2, (v0 + v1) / 2, x1 - x0, u1 - u0, v1 - v0),
                  y0, y1, holes, z1)

    def _run(self, f, a0, a1, holes, z1):
        cuts = sorted(holes)
        u = a0
        for (h0, h1, hz0, hz1) in cuts:
            if h0 > u:
                self._blk(f(u, h0, 0, z1))
            if hz0 > 0:
                self._blk(f(h0, h1, 0, hz0))
            if hz1 < z1:
                self._blk(f(h0, h1, hz1, z1))
            u = h1
        if u < a1:
            self._blk(f(u, a1, 0, z1))

    def _blk(self, c):
        cx, cy, cz, sx, sy, sz = c
        if min(sx, sy, sz) > 0.5:
            self.sc.block((cx, cy, cz), (sx, sy, sz), self.color)


def build_walls(sc, skip=(), z1=H):
    w = Walls(sc, skip=skip)
    e0, e1 = DOORS["entrance"]
    w.x("entrance", -T, 1500 + T, -TE, 0, [(e0, e1, 0, DOOR_H + 60)], z1)
    w.y("hall_w", -T, 0, 0, 5000 + T, [(DOORS["wc"][0], DOORS["wc"][1], 0, DOOR_H),
                                      (DOORS["bath"][0], DOORS["bath"][1], 0, DOOR_H)], z1)
    w.y("hall1_e", 1500, 1500 + T, -TE, 3500, (), z1)
    w.x("hall2_s", 1500, 6670, 3500 - T, 3500, (), z1)
    w.x("hall_n", -T, 6670, 5000, 5070, [(DOORS["bed1"][0], DOORS["bed1"][1], 0, DOOR_H),
                                        (DOORS["bed2"][0], DOORS["bed2"][1], 0, DOOR_H)], z1)
    w.x("wc_s", -1570 - T, -T, 630, 700, (), z1)
    w.x("wc_n", -1570, -T, 1600, 1670, (), z1)
    w.y("wc_w", -1570 - T, -1570, 630, 1670, (), z1)
    w.x("bath_n", -2270 - T, -T, 3670, 3670 + T, (), z1)
    w.x("bath_s", -2270 - T, -1570 - T, 1600, 1670, (), z1)
    w.y("bath_w", -2270 - T, -2270, 1600, 3670 + T, [(2100, 2900, 1050, 2150)], z1)
    w.y("bed_mid", 3300, 3370, 5070, 8400, (), z1)
    w.y("bed1_w", -T, 0, 5000, 8400 + T, (), z1)
    w.x("bed_n", -T, 6670, 8400, 8400 + TE, [(1500, 2700, 900, 2200), (4300, 5500, 900, 2200)], z1)
    w.y("liv_w_s", 6600, 6670, 400 - TE, 3500, (), z1)
    w.y("liv_w_n", 6600, 6670, 5000, 8400 + TE, (), z1)
    w.x("liv_s", 6600, 11170 + TE, 400 - TE, 400, [(8200, 9800, 900, 2200)], z1)
    w.y("liv_e", 11170, 11170 + TE, 400 - TE, 8400 + TE, [(2000, 4400, 0, 2200), (5600, 7600, 900, 2200)], z1)
    w.x("liv_n", 6600, 11170, 8400, 8400 + TE, (), z1)
    return w


def floors(sc):
    for (x0, x1, y0, y1) in (HALL1, (HALL1[1], HALL2[1], HALL2[2], HALL2[3]), BED1, BED2, LIVING):
        sc.block(((x0 + x1) / 2, (y0 + y1) / 2, -10), (x1 - x0 + 70, y1 - y0 + 70, 20), WOOD)
    for (x0, x1, y0, y1) in (WC, BATH):
        sc.block(((x0 + x1) / 2, (y0 + y1) / 2, -10), (x1 - x0 + 70, y1 - y0 + 70, 20), TILE)


def ceiling(sc, x0, x1, y0, y1):
    sc.block(((x0 + x1) / 2, (y0 + y1) / 2, H + 10), (x1 - x0, y1 - y0, 20), CEIL)


# ---------------------------------------------------------------- trims, doors, furniture
def door_trim(sc, axis, u0, u1, face, n, top=DOOR_H, w=60.0, t=12.0):
    """Door casing on one face of a wall: axis 'x' (wall along X, face at y = face) or 'y'."""
    a = box(u0 - w, u1 + w, 0, t, 0, top + w).cut(box(u0, u1, -1, t + 1, -1, top))
    M = rigid(np.eye(3), (0, 0, 0))
    if axis == "x":
        M = rigid(np.diag([1, n, 1]), (0, face, 0)) if n > 0 else rigid([[1, 0, 0], [0, -1, 0], [0, 0, -1]], (0, face, top + w))
        if n < 0:
            a = box(u0 - w, u1 + w, face - t, face, 0, top + w).cut(box(u0, u1, face - t - 1, face + 1, -1, top))
            sc.mesh(a, TRIM, edges=True)
            return
        sc.mesh(apply(a, M), TRIM)
    else:
        if n > 0:
            a = box(face, face + t, u0 - w, u1 + w, 0, top + w).cut(box(face - 1, face + t + 1, u0, u1, -1, top))
        else:
            a = box(face - t, face, u0 - w, u1 + w, 0, top + w).cut(box(face - t - 1, face + 1, u0, u1, -1, top))
        sc.mesh(a, TRIM)


def door_leaf(sc, hinge, length, angle_deg, top=DOOR_H - 8, t=40.0, color=LEAF, handle=True):
    """A door leaf hinged at `hinge` (x, y), `length` long, turned to angle_deg (0 = along +X)."""
    with piece(sc):
        a = math.radians(angle_deg)
        leaf = box(0, length, -t / 2, t / 2, 6, top)
        R = [[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]
        M = rigid(R, (hinge[0], hinge[1], 0))
        sc.mesh(apply(leaf, M), color)
        if handle:
            for s in (1, -1):
                h = box(length - 80, length - 70, s * t / 2, s * (t / 2 + 50), 1040, 1050).fuse(
                    box(length - 200, length - 70, s * (t / 2 + 40), s * (t / 2 + 50), 1035, 1055))
                sc.mesh(apply(h, M), "#b9bcc0", metal=0.6, rough=0.35)


def skirting(sc, segs, h=60.0, t=10.0):
    for (x0, x1, y0, y1) in segs:
        sc.mesh(box(x0, x1, y0, y1, 0, h), TRIM, edges=False)


def socket(sc, c, n, usb=True):
    """Wall socket plate centred at c on a wall whose outward normal is n (axis-aligned)."""
    with piece(sc):
        n = np.asarray(n, float)
        t = 10.0
        if abs(n[0]) > 0.5:
            s = box(c[0], c[0] + n[0] * t, c[1] - 40, c[1] + 40, c[2] - 40, c[2] + 40)
        else:
            s = box(c[0] - 40, c[0] + 40, c[1], c[1] + n[1] * t, c[2] - 40, c[2] + 40)
        sc.mesh(rbox(*_bounds(s), r=3), "#fbfbf8")
        port = np.asarray(c, float) + n * t
        return port


def _bounds(s):
    b = s.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def toilet(sc, back_x, cy, direction=1):
    """Floor-standing toilet against a wall at x = back_x, facing +X (direction 1) or -X."""
    with piece(sc):
        d = direction
        tank = rbox(back_x, back_x + d * 180, cy - 190, cy + 190, 400, 820, r=15)
        pedestal = rbox(back_x + d * 150, back_x + d * 480, cy - 120, cy + 120, 0, 380, r=30)
        bowl = cq.Workplane("XY").ellipse(260, 185).extrude(110).val().translate(V(back_x + d * 420, cy, 300))
        seat = cq.Workplane("XY").ellipse(265, 190).extrude(18).val().translate(V(back_x + d * 420, cy, 410))
        for s_ in (tank, pedestal, bowl, seat):
            sc.mesh(s_, "#fdfdfb", rough=0.25)


def washbasin(sc, wall_x, cy, d=1):
    """Vanity against a wall at x = wall_x, facing +X (d = 1) or -X: cabinet, basin top, tap, mirror."""
    with piece(sc):
        cab = rbox(wall_x, wall_x + d * 460, cy - 400, cy + 400, 180, 820, r=6)
        top = rbox(wall_x, wall_x + d * 480, cy - 410, cy + 410, 820, 860, r=6)
        basin = cq.Workplane("XY").ellipse(170, 230).extrude(20).val().translate(V(wall_x + d * 270, cy, 860))
        tap = cq.Solid.makeCylinder(14, 160, V(wall_x + d * 60, cy, 860)).fuse(
            cq.Solid.makeCylinder(10, 120, V(wall_x + d * 60, cy, 1010), V(d, 0, -0.25)))
        mirror = box(wall_x, wall_x + d * 20, cy - 380, cy + 380, 1100, 1800)
        sc.mesh(cab, "#5f7486").mesh(top, "#f6f5f2").mesh(basin, "#ffffff", rough=0.2)
        sc.mesh(tap, "#c9ccd0", metal=0.7, rough=0.25).mesh(mirror, "#bfd2dc", metal=0.4, rough=0.1)


def shower(sc, x0, x1, y0, y1, glass_x):
    with piece(sc):
        tray = rbox(x0, x1, y0, y1, 0, 60, r=10)
        sc.mesh(tray, "#fafaf8")
        glass = box(glass_x - 5, glass_x + 5, y0 + 60, y1, 60, 2000)
        sc.mesh(glass, "#cfe3ea", opacity=0.28, edges=True)
        bar = cq.Solid.makeCylinder(12, 1100, V(x0 + 40, (y0 + y1) / 2, 900))
        head = cq.Solid.makeCylinder(110, 18, V(x0 + 260, (y0 + y1) / 2, 2050))
        arm = box(x0, x0 + 260, (y0 + y1) / 2 - 10, (y0 + y1) / 2 + 10, 2060, 2080)
        sc.mesh(bar, "#c9ccd0", metal=0.7, rough=0.25).mesh(head.fuse(arm), "#c9ccd0", metal=0.7, rough=0.25)


def bed(sc, x0, x1, y0, y1, head="e"):
    """Bed: frame, mattress, duvet, pillows; headboard on the side `head` (e / w / n / s)."""
    with piece(sc):
        frame = rbox(x0, x1, y0, y1, 0, 300, r=10)
        matt = rbox(x0 + 20, x1 - 20, y0 + 20, y1 - 20, 300, 500, r=40)
        sc.mesh(frame, "#8c6d50").mesh(matt, "#f1eee8")
        if head in ("e", "w"):
            hx = x1 if head == "e" else x0
            d = -1 if head == "e" else 1
            hb = rbox(hx, hx + d * 60, y0 - 30, y1 + 30, 0, 1050, r=15)
            duv = rbox(hx + d * 600, x0 if head == "e" else x1, y0 + 5, y1 - 5, 470, 560, r=40)
            sc.mesh(hb, "#6e5640").mesh(duv, "#93a9c0")
            for k in (0.27, 0.73):
                yc = y0 + (y1 - y0) * k
                pil = rbox(hx + d * 110, hx + d * 480, yc - 280, yc + 280, 500, 640, r=50)
                sc.mesh(pil, "#fbfaf6")


def nightstand(sc, x0, x1, y0, y1, lamp=True):
    with piece(sc):
        sc.mesh(rbox(x0, x1, y0, y1, 0, 520, r=8), "#a8835c")
        if lamp:
            c = ((x0 + x1) / 2, (y0 + y1) / 2)
            sc.mesh(cq.Solid.makeCylinder(60, 20, V(c[0], c[1], 520)).fuse(cq.Solid.makeCylinder(8, 260, V(c[0], c[1], 540))),
                    "#3a3a3a")
            sc.mesh(cq.Solid.makeCone(110, 70, 160, V(c[0], c[1], 780)), "#efe6d4")


def desk(sc, x0, x1, y0, y1, monitor=True):
    with piece(sc):
        top = rbox(x0, x1, y0, y1, 720, 750, r=5)
        legs = [box(x, x + 40, y, y + 40, 0, 720) for x in (x0 + 30, x1 - 70) for y in (y0 + 30, y1 - 70)]
        sc.mesh(top, "#b48c62")
        for l_ in legs:
            sc.mesh(l_, "#3a3a3a")
        if monitor:
            cx = (x0 + x1) / 2
            stand = box(cx - 100, cx + 100, y1 - 230, y1 - 120, 750, 760).fuse(box(cx - 20, cx + 20, y1 - 150, y1 - 120, 760, 1000))
            scr = rbox(cx - 340, cx + 340, y1 - 170, y1 - 140, 950, 1340, r=6)
            sc.mesh(stand, "#2b2b2b").mesh(scr, "#1d1f22")


def chair(sc, cx, cy, face=1):
    with piece(sc):
        seat = rbox(cx - 240, cx + 240, cy - 240, cy + 240, 430, 480, r=10)
        back = rbox(cx - 230, cx + 230, cy - face * 260, cy - face * 220, 480, 1100, r=20)
        post = cq.Solid.makeCylinder(25, 380, V(cx, cy, 50))
        base = cq.Solid.makeCylinder(260, 30, V(cx, cy, 30))
        sc.mesh(seat, "#3c4048").mesh(back, "#3c4048").mesh(post.fuse(base), "#2b2b2b")


def wardrobe(sc, x0, x1, y0, y1, h=2200):
    with piece(sc):
        sc.mesh(rbox(x0, x1, y0, y1, 0, h, r=6), "#e9e4da")


def window(sc, axis, u0, u1, face, n, z0=900, z1=2200):
    """Window frame + glass in a hole of a wall (axis: wall along 'x' with face y=face, or 'y')."""
    with piece(sc):
        fr = 50.0
        if axis == "x":
            outer = box(u0, u1, face, face + n * 60, z0, z1)
            inner = box(u0 + fr, u1 - fr, face - 200, face + 200, z0 + fr, z1 - fr)
            glass = box(u0 + fr, u1 - fr, face + n * 25, face + n * 31, z0 + fr, z1 - fr)
            sill = box(u0 - 40, u1 + 40, face, face + n * 120, z0 - 25, z0)
        else:
            outer = box(face, face + n * 60, u0, u1, z0, z1)
            inner = box(face - 200, face + 200, u0 + fr, u1 - fr, z0 + fr, z1 - fr)
            glass = box(face + n * 25, face + n * 31, u0 + fr, u1 - fr, z0 + fr, z1 - fr)
            sill = box(face, face + n * 120, u0 - 40, u1 + 40, z0 - 25, z0)
        sc.mesh(outer.cut(inner), "#fbfbf9").mesh(glass, "#bcd7e6", opacity=0.35).mesh(sill, "#f4f2ee")


def sofa(sc, x0, x1, y0, y1, back="s"):
    with piece(sc):
        base = rbox(x0, x1, y0, y1, 0, 420, r=40)
        sc.mesh(base, "#6b7a8c")
        if back == "s":
            sc.mesh(rbox(x0, x1, y0, y0 + 220, 420, 800, r=60), "#6b7a8c")
        for xa in (x0, x1 - 200):
            sc.mesh(rbox(xa, xa + 200, y0, y1, 420, 620, r=50), "#61707f")


def kitchen(sc, x0, x1, y0, y1):
    with piece(sc):
        sc.mesh(rbox(x0, x1, y0, y1, 0, 880, r=4), "#dfe3e6").mesh(rbox(x0, x1, y0, y1 + 20, 880, 920, r=4), "#4a4f55")


def screen(sc, cx, wall_y, w=2400):
    sc.mesh(box(cx - w / 2, cx + w / 2, wall_y - 20, wall_y, 900, 900 + w * 9 / 16), "#f8f8f6")


def shelving(sc, x0, x1, y0, y1, h=2000.0, n=5, t=20.0):
    """Open shelf unit: two sides, a top and n - 1 shelves."""
    with piece(sc):
        s = box(x0, x0 + t, y0, y1, 0, h).fuse(box(x1 - t, x1, y0, y1, 0, h))
        for i in range(1, n + 1):
            z = h * i / n
            s = s.fuse(box(x0 + t, x1 - t, y0, y1, z - t, z))
        sc.mesh(s, "#9a7b5c")


class FP2:
    """Aqara FP2 (64 x 64 x 29.5 mm, rounded), front toward aim_deg (0 = +X), tilted tilt_deg down, the
    middle of its back at `back`. seat_z: it sits on a shelf at that height, on a 12 mm stand."""
    W, D = 64.0, 29.5

    def __init__(self, back, aim_deg, tilt_deg=0.0, seat_z=None):
        a, b = math.radians(aim_deg), math.radians(tilt_deg)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
        body = apply(rbox(0, self.D, -self.W / 2, self.W / 2, -self.W / 2, self.W / 2, r=9), rigid(Rz @ Ry, back))
        self.stand = None
        if seat_z is not None:
            bb = body.BoundingBox()
            body = body.translate(V(0, 0, seat_z + 12.0 - bb.zmin))
            bb = body.BoundingBox()
            self.stand = cq.Solid.makeCylinder(16, 13.0, V((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, seat_z))
        self.body = body
        bb = body.BoundingBox()
        self.centre = np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2])

    def add(self, sc):
        with piece(sc):
            sc.mesh(self.body, "#fbfbf9")
            if self.stand is not None:
                sc.mesh(self.stand, "#dcdcd8")


def ceiling_light(sc, c, r=180):
    with piece(sc):
        sc.mesh(cq.Solid.makeCylinder(r, 60, V(c[0], c[1], H - 60)), "#fbfaf6")


def plate(sc, c, n, w=80.0, h=80.0, t=10.0, color="#fbfbf8"):
    """Flat plate on a wall (switch, small sign): centre c on the wall face, outward normal n (axis)."""
    n = np.asarray(n, float)
    if abs(n[0]) > 0.5:
        s = box(c[0], c[0] + n[0] * t, c[1] - w / 2, c[1] + w / 2, c[2] - h / 2, c[2] + h / 2)
    else:
        s = box(c[0] - w / 2, c[0] + w / 2, c[1], c[1] + n[1] * t, c[2] - h / 2, c[2] + h / 2)
    with piece(sc):
        sc.mesh(rbox(*_bounds(s), r=min(3.0, t / 3)), color)


def picture(sc, c, n, w, h, art="#9db4a6", frame="#3b3b3b"):
    """Framed picture on a wall: frame 25 mm, artwork inside, both 20 mm proud."""
    n = np.asarray(n, float)
    with piece(sc):
        if abs(n[0]) > 0.5:
            outer = box(c[0], c[0] + n[0] * 20, c[1] - w / 2, c[1] + w / 2, c[2] - h / 2, c[2] + h / 2)
            inner = box(c[0] + n[0] * 12, c[0] + n[0] * 30, c[1] - w / 2 + 25, c[1] + w / 2 - 25, c[2] - h / 2 + 25,
                        c[2] + h / 2 - 25)
            art_ = box(c[0], c[0] + n[0] * 12, c[1] - w / 2 + 25, c[1] + w / 2 - 25, c[2] - h / 2 + 25, c[2] + h / 2 - 25)
        else:
            outer = box(c[0] - w / 2, c[0] + w / 2, c[1], c[1] + n[1] * 20, c[2] - h / 2, c[2] + h / 2)
            inner = box(c[0] - w / 2 + 25, c[0] + w / 2 - 25, c[1] + n[1] * 12, c[1] + n[1] * 30, c[2] - h / 2 + 25,
                        c[2] + h / 2 - 25)
            art_ = box(c[0] - w / 2 + 25, c[0] + w / 2 - 25, c[1], c[1] + n[1] * 12, c[2] - h / 2 + 25, c[2] + h / 2 - 25)
        sc.mesh(outer.cut(inner), frame).mesh(art_, art, edges=False)


def coat_rack(sc, x_wall, y0, y1, z=1650):
    """Board with hooks on a wall at x = x_wall (facing -X), two jackets hanging (one piece)."""
    with piece(sc):
        sc.mesh(rbox(x_wall - 25, x_wall, y0, y1, z - 60, z + 60, r=5), "#8c6d50")
        for yc, col in ((y0 + 220, "#3d5a73"), (y0 + 720, "#7b4b3a")):
            sc.mesh(cq.Solid.makeCylinder(8, 70, V(x_wall - 25, yc, z), V(-1, 0, 0.35)), "#c9ccd0", metal=0.6)
            sc.mesh(rbox(x_wall - 260, x_wall - 30, yc - 230, yc + 230, z - 950, z + 30, r=60), col)


def shoe_cabinet(sc, x0, x1, y0, y1, h=950):
    with piece(sc):
        sc.mesh(rbox(x0, x1, y0, y1, 0, h, r=6), "#e7e2d7").mesh(rbox(x0, x1, y0, y1, h, h + 25, r=4), "#a8835c")


def mat(sc, x0, x1, y0, y1, color="#7a6a58"):
    with piece(sc):
        sc.mesh(rbox(x0, x1, y0, y1, 0, 12, r=4), color, edges=False)


def curtains(sc, u0, u1, wall_y, n=-1, z1=2380, color="#c9b9a0"):
    """Two curtain panels beside a window in a wall along X (face y = wall_y, room side n)."""
    for a, b in ((u0 - 300, u0 + 20), (u1 - 20, u1 + 140)):
        with piece(sc):
            sc.mesh(rbox(a, b, wall_y + n * 140, wall_y + n * 210, 60, z1, r=15), color)
    with piece(sc):
        sc.mesh(cq.Solid.makeCylinder(12, u1 - u0 + 530, V(u0 - 350, wall_y + n * 175, z1 + 30), V(1, 0, 0)), "#3a3a3a")


# ---------------------------------------------------------------- the enclosures, placed
class Placed:
    def __init__(self, body, lid, M, **pts):
        self.M = M
        self.body, self.lid = apply(body, M), apply(lid, M)
        self.pts = {k: [P(M, q) for q in v] for k, v in pts.items()}


WC_CASING = 12.0                # door casing on the WC side (door_trim t)


def place_wc():
    """WC box on the south wall of the WC (face y = 700), its door-side end against the door casing (as in
    the flat: hinge side of the door, the socket just above); radar facet toward the toilet at the west
    end. Local X -> +x, Y -> +y."""
    L = BW.Layout("right", True)
    x0 = WC[1] - WC_CASING - 4.0 - L.b.Lx
    M = rigid(np.eye(3), (x0, WC[2], 950.0))
    return Placed(L.body, L.lid, M, usb=L.usb_cable, jacket=L.jacket), L


def place_bath():
    """S2 box (version A) flat on the east wall of the bathroom (face x = -70), next to the door, radar
    toward the washbasin (west). Local Y -> -x, X -> +y (cable end north), Z -> +z."""
    L = BB.S2Layout()
    R = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
    M = rigid(R, (BATH[1], DOORS["bath"][1] + 150.0, 1000.0))
    return Placed(L.body, L.lid, M, usb=L.usb_cable), L


def place_end():
    """Hallway-end box, version B (it also reads the bedroom 1 satellite), against the west wall (x = 0)
    under the ceiling, middle of the second leg, looking east toward the living room. Local X -> -y,
    Y -> +x, Z -> +z; top against the ceiling. The satellite jacket enters the north end wall above the
    USB cable (pts "jacket": from its stop, out of the slot, into the wall / ceiling corner)."""
    L = BH.Layout(satellite=True)
    R = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]]
    M = rigid(R, (0.0, (HALL2[2] + HALL2[3]) / 2, H - L.b.H))
    pl = Placed(L.body, L.lid, M, usb=L.usb_cable, jacket=list(L.sat_jacket))
    pl.sat_soft = L.b.p.sat_squeeze + 0.05            # the plate tongue pinches the jacket
    return pl, L


def place_ent():
    """Entrance satellite, version A (cable on the right seen from the hallway, toward the WC side), above
    the entrance door frame: wall y = 0, local X -> +x."""
    L = BS.Layout("droite")
    xc = sum(DOORS["entrance"]) / 2
    M = rigid(np.eye(3), (xc, 0.0, DOOR_H + 60 + 70.0))
    return Placed(L.body, L.lid, M, cable=L.cable_out(40.0)), L


BED_PASS = 75.0                 # bedroom 1 satellite cable: through the hallway wall at this x


def place_bed(room="bed1"):
    """Bedroom corner satellites, both in a top corner on the hallway wall (y = 5070).
    bed1: south-west corner, just behind the wall from the hallway-end box; cable to the left (east along
    the hallway wall), through the wall, to that box. bed2: south-east corner, cable down the corner to
    an S2 mini by a socket. Corner frame: local X and Y along the two walls, Z up, origin at the ceiling."""
    if room == "bed1":
        b = BoxCoin(PCo(cable="gauche"))
        body, lid = b.build()
        M = rigid(np.eye(3), (BED1[0], BED1[2], H))
        r = b.cable_c
        far = [np.array([b.xa - b.p.end - b.p.jacket_in, r, -r]), np.array([BED_PASS - 0.3, r, -r])]
    else:
        b = BoxCoin(PCo(cable="bas"))
        body, lid = b.build()
        M = rigid([[0, -1, 0], [1, 0, 0], [0, 0, 1]], (BED2[1], BED2[2], H))
        r = b.cable_c
        far = [np.array([r, r, -b.zc + b.p.end + b.p.jacket_in]), np.array([r, r, -(H - 480.0)]),
               np.array([40.0, r, -(H - 430.0)])]
    return Placed(body, lid, M, cable=far), b


# ---------------------------------------------------------------- Home Assistant areas (overview)
AREAS = [("ent", (0, 1500, 0, 3500)), ("end", (0, 6600, 3500, 5000)), ("wc", WC), ("bath", BATH),
         ("bed1", BED1), ("bed2", BED2), ("fp2k", (6670, 11170, 400, 3500)), ("fp2s", (6670, 11170, 3500, 8400))]


# ---------------------------------------------------------------- scenes
LIGHT_ROOM = {"key": [0.45, -0.35, 1.0], "keyDist": 9000, "shadowBox": 7000, "shadowFar": 30000,
              "ground": "#e6e1d8", "hemi": 1.05, "ambient": 0.35}


def furnish(sc, rooms):
    if "wc" in rooms:
        toilet(sc, WC[0], (WC[2] + WC[3]) / 2, 1)
        sc.mesh(box(WC[0], WC[0] + 160, WC[2] + 80, WC[3] - 80, 820, 840), "#f4f2ee")       # shelf on the tank wall
    if "bath" in rooms:
        washbasin(sc, BATH[0], 2350.0, 1)
        shower(sc, BATH[0], BATH[0] + 900, BATH[3] - 900, BATH[3], BATH[0] + 900)
        sc.mesh(rbox(BATH[1] - 80, BATH[1], 1900, 2100, 300, 1500, r=10), "#f0f0ee")       # towel radiator
    if "bed1" in rooms:
        bed(sc, BED1[1] - 2000, BED1[1], 6500, 7900, head="e")
        nightstand(sc, BED1[1] - 450, BED1[1], 7950, 8240)
        desk(sc, 100, 1200, 7750, 8380)
        chair(sc, 650, 7350, face=1)
        wardrobe(sc, 1500, 2700, 5080, 5680)
        window(sc, "x", 1500, 2700, BED1[3], -1)
    if "bed2" in rooms:
        bed(sc, BED2[0], BED2[0] + 2000, 6500, 7900, head="w")
        nightstand(sc, BED2[0], BED2[0] + 450, 7950, 8240)
        wardrobe(sc, 5100, 6300, 5080, 5680)
        window(sc, "x", 4300, 5500, BED2[3], -1)
    if "living" in rooms:
        kitchen(sc, 7300, 10600, LIVING[2], LIVING[2] + 620)
        kitchen(sc, LIVING[1] - 620, LIVING[1], LIVING[2] + 660, 2000)
        sofa(sc, 7600, 10200, 5400, 6300, back="s")
        shelving(sc, 10350, 11100, 8060, 8400)                                            # right of the screen
        screen(sc, 8900, LIVING[3])
        sc.mesh(rbox(8300, 9500, 6900, 7500, 0, 400, r=10), "#a8835c")                     # coffee table


def trims(sc, sides=("hall", "rooms")):
    e0, e1 = DOORS["entrance"]
    door_trim(sc, "x", e0, e1, 0, 1, top=DOOR_H + 60)
    for k, (u0, u1) in (("wc", DOORS["wc"]), ("bath", DOORS["bath"])):
        if "hall" in sides:
            door_trim(sc, "y", u0, u1, 0, 1)
        if "rooms" in sides:
            door_trim(sc, "y", u0, u1, -T, -1)
    for k in ("bed1", "bed2"):
        u0, u1 = DOORS[k]
        if "hall" in sides:
            door_trim(sc, "x", u0, u1, 5000, -1)
        if "rooms" in sides:
            door_trim(sc, "x", u0, u1, 5070, 1)


def leaves(sc, closed=()):
    """Door leaves; the WC / bathroom doors open into their room, or `closed` (in their opening)."""
    e0, e1 = DOORS["entrance"]
    door_leaf(sc, (e0 + 5, -TE / 2), e1 - e0 - 10, 0, top=DOOR_H + 52, t=60, color="#7d8a96")
    for k in ("wc", "bath"):
        u0, u1 = DOORS[k]
        if k in closed:
            door_leaf(sc, (-T / 2, u0 + 5), u1 - u0 - 10, 90)
        elif k == "wc":                               # hinged on the sensor side, opens into the hallway
            door_leaf(sc, (-T / 2, u0 + 25), u1 - u0 - 10, 40)
        else:
            door_leaf(sc, (-T / 2, u0 + 25), u1 - u0 - 10, 180)
    door_leaf(sc, (DOORS["bed1"][0] + 20, 5095), DOORS["bed1"][1] - DOORS["bed1"][0] - 10, 80)
    door_leaf(sc, (DOORS["bed2"][1] - 20, 5095), DOORS["bed2"][1] - DOORS["bed2"][0] - 10, 100)


def sensors(sc, wc, bath, end, ent, b1, b2):
    for pl in (wc, bath, end, ent, b1, b2):
        sc.mesh(pl.body, PLA).mesh(pl.lid, LID)


def wc_cables(sc, wc, ent, full=True):
    """USB of the WC box to the socket just above it; the satellite cable from the top of the box up the
    corner by the door casing, along the ceiling, through the hallway wall, along the hallway to the
    entrance satellite."""
    u0 = wc.pts["usb"][0]
    ru = USB_R
    bb = wc.body.BoundingBox()
    port = socket(sc, (bb.xmax - 60.0, WC[2], bb.zmax + 105.0), (0, 1, 0))
    top = np.array([u0[0], u0[1], u0[2] + 30])
    sc.tube([u0] + fillet_path([top, (u0[0] - 6, port[1] + 40, top[2] + 30), (port[0], port[1] + 50, port[2]),
                                port + np.array([0, 2.0, 0])], r=18),
            JACKET, radius=ru, soft=BW.USB_SQUEEZE)
    j0 = wc.pts["jacket"][0]
    r = 1.25
    ywall = DOORS["wc"][0] - 35                       # through the WC / hallway wall, above the door frame
    pts = [j0, (j0[0], j0[1], H - 30), (WC[1] - r - 1, j0[1], H - 30), (WC[1] - r - 1, ywall, H - 30),
           (WC[1] - 0.3, ywall, H - 30)]
    sc.tube(fillet_path(pts, r=25), JACKET, radius=r)
    if full:
        c = ent.pts["cable"]
        hall = [(0.3, ywall, H - 30), (r + 1, ywall, H - 30), (r + 1, c[1][1], H - 30), (r + 1, c[1][1], c[1][2]),
                c[1], c[0]]
        sc.tube(fillet_path(hall, r=25)[::-1], JACKET, radius=r, soft=0.25)


def end_cable(sc, end):
    u0, u1 = end.pts["usb"]
    d = (u1 - u0) / np.linalg.norm(u1 - u0)
    corner_y = HALL2[3] - 25
    pts = [u0, u0 + d * 30, (u0[0], corner_y, u0[2]), (u0[0], corner_y, 300)]
    sc.tube(fillet_path(pts, r=30), JACKET, radius=USB_R_END, soft=BW.USB_SQUEEZE)


def bath_cable(sc, bath):
    u0, u1 = bath.pts["usb"]
    port = socket(sc, (BATH[1], u0[1] + 230, 1015), (-1, 0, 0))
    pts = [u0, u0 + (u1 - u0) / np.linalg.norm(u1 - u0) * 40, (u0[0] - 30, u0[1] + 120, u0[2] - 20),
           (port[0] - 60, port[1], port[2]), port + np.array([-2.0, 0, 0])]
    sc.tube(fillet_path(pts, r=30), JACKET, radius=USB_R_BATH, soft=BW.USB_SQUEEZE)


def pass_plate(sc, x0, face, n):
    """Small cover where a cable goes through a wall along Y, at the ceiling (x0..x0 + 14)."""
    plate(sc, (x0 + 7, face, H - 9), (0, n, 0), w=14, h=14, t=3)


def bed_cable(sc, pl, end=None, sides=("room", "hall")):
    """bed1: along the hallway wall, through it, then in the hallway along the ceiling edge and down the
    west wall / ceiling corner into the slot of the hallway-end box (version B), above its USB cable.
    bed2: down the corner to an S2 mini (in its case) by a socket."""
    r = 1.25
    if end is None:
        c = pl.pts["cable"]
        sc.tube(fillet_path(c, r=25), JACKET, radius=r, soft=0.25)
        y = c[2][1]
        sc.mesh(rbox(BED2[1] - 12.0, BED2[1], y - 32, y + 32, 255.0, c[2][2] - r - 0.3, r=3), PLA)
        socket(sc, (BED2[1], y + 150, 300), (-1, 0, 0))
        return
    if "room" in sides:
        sc.tube(pl.pts["cable"], JACKET, radius=r, soft=0.25)
        pass_plate(sc, BED_PASS, BED1[2], 1)
    if "hall" in sides:
        pass_plate(sc, BED_PASS, HALL2[3], -1)
        jk = end.pts["jacket"]                        # slot -> corner
        a = np.asarray(jk[-1], float)
        run = fillet_path([np.array([BED_PASS - 0.3, HALL2[3] - a[0], a[2]]), np.array([a[0], HALL2[3] - a[0], a[2]]),
                           a], r=20)
        sc.tube(list(run) + [np.asarray(q, float) for q in jk[::-1][1:]], JACKET, radius=r, soft=end.sat_soft)


def screen_xy(c, p, W=1600, Hh=1000):
    C, T_ = np.asarray(c["pos"], float), np.asarray(c["target"], float)
    f = (T_ - C) / np.linalg.norm(T_ - C)
    r = np.cross(f, (0, 0, 1.0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    d = np.asarray(p, float) - C
    th = math.tan(math.radians(c["fov"]) / 2)
    x, y, z = d @ r, d @ u, d @ f
    return (x / (z * th * W / Hh) + 1) / 2 * W, (1 - y / (z * th)) / 2 * Hh


def badge(sc, pl, n, k, off=(70, -70)):
    bb = pl.body.BoundingBox()
    c = ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)
    sc.label(c, str(n), off=off, bg=SENSOR_COL[k], color="#fff", size=28, line=SENSOR_COL[k])


def shot(sc, pts, view, fov=40, target=None, margin=1.0):
    from scene import fit_cam
    c = fit_cam(pts, view, fov=fov, margin=margin, target=target)
    c["far"] = 40000
    c["near"] = 5.0
    sc.d["camera"] = c
    return np.array(c["pos"])


def ortho_fit(sc, pts, view, pad=1.05):
    v = np.asarray(view, float)
    v /= np.linalg.norm(v)
    up = np.array([0, 0, 1.0])
    right = np.cross(-v, up)
    right /= np.linalg.norm(right)
    up2 = np.cross(right, -v)
    P_ = np.asarray(pts, float)
    u, w = P_ @ right, P_ @ up2
    cu, cw = (u.min() + u.max()) / 2, (w.min() + w.max()) / 2
    h = max(w.max() - w.min(), (u.max() - u.min()) / 1.6) * pad
    ctr = right * cu + up2 * cw
    ctr = ctr - v * (ctr @ v)
    c = cam(ctr + v * 40000, ctr, fov=30)
    c["ortho"] = float(h)
    c["far"] = 90000
    sc.d["camera"] = c


def corners(x0, x1, y0, y1, z0=0, z1=H):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


LIGHT_IN = {"keyDist": 9000, "shadowBox": 5000, "shadowFar": 30000, "ground": "#fbf8f2", "hemi": 1.45,
            "ambient": 0.45, "keyI": 1.3}


def eye(sc, pos, target, width):
    """A person's view: camera at `pos` looking at `target`, frame `width` mm wide at the target."""
    d = float(np.linalg.norm(np.asarray(target, float) - np.asarray(pos, float)))
    fov = math.degrees(2 * math.atan(width / 2 / 1.6 / d))
    c = cam(pos, target, fov=fov)
    c["far"], c["near"] = 40000, 5.0
    sc.d["camera"] = c


def build(OUT):
    global USB_R, USB_R_END, USB_R_BATH
    os.makedirs(OUT, exist_ok=True)
    scenes = []
    wc, Lwc = place_wc()
    bath, Lb = place_bath()
    end, Le = place_end()
    USB_R, USB_R_END, USB_R_BATH = Lwc.b.p.usb_cable_d / 2, Le.b.p.usb_cable_d / 2, Lb.b.p.usb_cable_d / 2
    ent, Ls = place_ent()
    b1, cb1 = place_bed("bed1")
    b2, cb2 = place_bed("bed2")
    NUM = {"ent": 1, "wc": 2, "bath": 3, "end": 4, "bed1": 5, "bed2": 6, "fp2s": 7, "fp2k": 8}

    # ---- overview: the flat without its ceiling, walls see-through, sensors, rooms tinted by HA area
    sc = HScene("home_overview", OUT, None, background="#f4f2ee")
    sc.d["light"] = LIGHT_ROOM
    floors(sc)
    w = build_walls(sc)
    for bx_ in sc.d["boxes"]:
        if bx_["color"] == WALL:
            bx_["opacity"] = 0.42
    trims(sc)
    leaves(sc)
    furnish(sc, ("wc", "bath", "bed1", "bed2", "living"))
    sensors(sc, wc, bath, end, ent, b1, b2)
    bed_cable(sc, b1, end)
    bed_cable(sc, b2)
    for k, (x0, x1, y0, y1) in AREAS:                                  # rooms tinted as their HA area
        sc.mesh(box(x0, x1, y0, y1, 1, 5), SENSOR_COL[k], opacity=0.38, edges=False, decor=True)
    fp2s = FP2((10725, 8300, 2000), 232, 12, seat_z=2000.0)       # living room: top of the shelf right of the screen
    fp2k = FP2((8950, LIVING[2] + 0.5, 2000), 90)                  # kitchen: kitchen wall above the worktop, facing it
    for f in (fp2s, fp2k):
        f.add(sc)
    for k, pl, off in (("ent", ent, (60, 60)), ("wc", wc, (-60, 50)), ("bath", bath, (-70, -30)),
                       ("end", end, (-60, -60)), ("bed1", b1, (60, -60)), ("bed2", b2, (-55, -60))):
        badge(sc, pl, NUM[k], k, off=off)
    for f, k, off in ((fp2s, "fp2s", (-80, 55)), (fp2k, "fp2k", (60, 60))):
        sc.label(tuple(f.centre), str(NUM[k]), off=off, bg=SENSOR_COL[k], color="#fff", size=28, line=SENSOR_COL[k])
    view = np.array([-0.18, -0.42, 1.0])
    ortho_fit(sc, corners(-2400, 11400, -250, 8650, 0, H), view, pad=0.98)
    scenes.append(sc.save())

    def decor_hall(sc, lights=True):
        plate(sc, (1500, 250, 1100), (-1, 0, 0))                       # light switches
        plate(sc, (0, 1660, 1100), (1, 0, 0))
        plate(sc, (0, 3070, 1100), (1, 0, 0))
        picture(sc, (1500, 2600, 1550), (-1, 0, 0), 600, 450, art="#c7b08a")
        picture(sc, (0, 4250, 1450), (1, 0, 0), 700, 500, art="#9db4a6")
        coat_rack(sc, 1500, 500, 1300)
        shoe_cabinet(sc, 0, 350, 60, 640)
        mat(sc, 400, 1100, 30, 630)
        if lights:
            for c in ((750, 1800), (3500, 4250)):
                ceiling_light(sc, c)

    def decor_bed1(sc, lights=True):
        plate(sc, (1260, 5070, 1100), (0, 1, 0))
        picture(sc, (BED1[1], 7200, 1550), (-1, 0, 0), 900, 600, art="#b7a3c2")
        curtains(sc, 1500, 2700, BED1[3])
        if lights:
            ceiling_light(sc, (1650, 6700), r=220)

    def save_pair(sc, name, pl, k, pos, target, width, corner=None, zoom_from=None, zoom_w=330.0, zoom_d=850.0):
        """Wide view (a person's eye) + a close-up of the sensor from the same side, for the inset (in the
        corner farthest from the sensor on screen)."""
        badge(sc, pl, NUM[k], k, off=BADGE_OFF.get(name, (80, 70)))
        eye(sc, pos, target, width)
        bb0 = pl.body.BoundingBox()
        sx, sy = screen_xy(sc.d["camera"], ((bb0.xmin + bb0.xmax) / 2, (bb0.ymin + bb0.ymax) / 2, (bb0.zmin + bb0.zmax) / 2))
        if corner is None:
            cs = {"tl": (300, 190), "tr": (1300, 190), "bl": (300, 810), "br": (1300, 810)}
            corner = max(cs, key=lambda q: (cs[q][0] - sx) ** 2 + (cs[q][1] - sy) ** 2)
        assert 60 < sx < 1540 and 60 < sy < 940, (name, sx, sy)
        sc.d["inset"] = {"corner": corner, "color": SENSOR_COL[k], "n": NUM[k]}
        scenes.append(sc.save())
        bb = pl.body.BoundingBox()
        c = np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2])
        src = np.asarray(zoom_from if zoom_from is not None else pos, float)
        u = (src - c) / np.linalg.norm(src - c)
        sc.name = name + "_zoom"
        sc.d["labels"] = []
        sc.d.pop("inset", None)
        eye(sc, c + u * zoom_d, c, zoom_w)
        scenes.append(sc.save())

    BADGE_OFF = {"home_entrance": (90, 80), "home_wc": (-120, -80), "home_bathroom": (-110, -80),
                 "home_hallway_end": (110, 80), "home_bedroom": (-110, 90)}

    # ---- 1. entrance: from the hallway, looking south at the entrance door
    sc = HScene("home_entrance", OUT, None)
    sc.d["light"] = dict(LIGHT_IN, key=[0.4, 1.0, 0.8])
    floors(sc)
    build_walls(sc)
    ceiling(sc, -T, 6670, -TE, 5070)
    trims(sc)
    leaves(sc, closed=("wc",))
    decor_hall(sc)
    sc.mesh(ent.body, PLA).mesh(ent.lid, LID)
    wc_cables(sc, wc, ent, full=True)
    save_pair(sc, "home_entrance", ent, "ent", (1000, 3400, 1600), (650, 0, 1700), 2800,
              zoom_from=(1050, 700, 1800), zoom_w=140.0, zoom_d=420.0)

    # ---- 2. WC: from above the toilet, looking at the door (open into the hallway)
    sc = HScene("home_wc", OUT, None)
    sc.d["light"] = dict(LIGHT_IN, key=[0.0, 0.35, 1.0])
    floors(sc)
    build_walls(sc)
    ceiling(sc, WC[0] - T, HALL1[1] + T, -TE, 5070)
    trims(sc)
    leaves(sc, closed=("bath",))
    furnish(sc, ("wc",))
    decor_hall(sc, lights=False)
    sc.mesh(wc.body, PLA).mesh(wc.lid, LID)
    wc_cables(sc, wc, ent, full=False)
    save_pair(sc, "home_wc", wc, "wc", (-1350, 1230, 1550), (-40, 1060, 960), 2400,
              zoom_from=(-650, 1250, 1300), zoom_w=165.0, zoom_d=560.0)

    # ---- 3. bathroom: south wall cut away (the WC left out), looking north
    sc = HScene("home_bathroom", OUT, None)
    sc.d["light"] = dict(LIGHT_IN, key=[-0.3, -1.0, 1.0])
    floors(sc)
    build_walls(sc, skip=("wc_n", "bath_s", "wc_s", "wc_w"))
    trims(sc, sides=("rooms",))
    leaves(sc, closed=("wc", "bath"))
    furnish(sc, ("bath",))
    mat(sc, -1300, -700, 3000, 3450, color="#9fb3bf")
    sc.mesh(bath.body, PLA).mesh(bath.lid, LID)
    bath_cable(sc, bath)
    save_pair(sc, "home_bathroom", bath, "bath", (-1000, 250, 2650), (-1150, 2800, 850), 2700,
              zoom_from=(-900, 2700, 1250))

    # ---- 4. hallway end: from the second leg, looking back west at the end wall
    sc = HScene("home_hallway_end", OUT, None)
    sc.d["light"] = dict(LIGHT_IN, key=[1.0, -0.25, 0.7])
    floors(sc)
    build_walls(sc)
    ceiling(sc, -T, 6670, -TE, 5070)
    trims(sc)
    leaves(sc)
    decor_hall(sc)
    sc.mesh(end.body, PLA).mesh(end.lid, LID)
    end_cable(sc, end)
    bed_cable(sc, b1, end, sides=("hall",))
    save_pair(sc, "home_hallway_end", end, "end", (4300, 3800, 1600), (0, 4350, 1800), 3300,
              zoom_from=(750, 3650, 1750), zoom_w=170.0, zoom_d=450.0)

    # ---- 5. bedroom: from the window side, looking back at the corner above the door (hallway wall)
    sc = HScene("home_bedroom", OUT, None)
    sc.d["light"] = dict(LIGHT_IN, key=[-0.6, -0.8, 0.7])
    floors(sc)
    build_walls(sc)
    ceiling(sc, -T, 3370, 5000, 8400 + TE)
    trims(sc, sides=("rooms",))
    leaves(sc)
    furnish(sc, ("bed1",))
    decor_bed1(sc)
    sc.mesh(b1.body, PLA).mesh(b1.lid, LID)
    bed_cable(sc, b1, end)
    save_pair(sc, "home_bedroom", b1, "bed1", (3100, 8100, 1650), (450, 5450, 1850), 3800,
              zoom_from=(650, 5750, 1900), zoom_w=130.0, zoom_d=420.0)

    open(os.path.join(OUT, "scenes.txt"), "w").write("\n".join(os.path.relpath(s_, OUT) for s_ in scenes))


def compose(scene_dir, png_dir, out_dir, inset_w=560, border=8, line=5):
    """Wide view + its close-up as an inset in a corner (white border, line in the sensor's colour)."""
    import json
    from PIL import Image, ImageDraw
    os.makedirs(out_dir, exist_ok=True)
    for f in sorted(os.listdir(png_dir)):
        name = f[:-4]
        if name.endswith("_zoom") or not f.endswith(".png"):
            continue
        im = Image.open(os.path.join(png_dir, f)).convert("RGB")
        d = json.load(open(os.path.join(scene_dir, name + ".json")))
        ins = d.get("inset")
        if ins:
            z = Image.open(os.path.join(png_dir, name + "_zoom.png")).convert("RGB")
            w = inset_w
            h = int(round(w * z.height / z.width))
            z = z.resize((w, h), Image.LANCZOS)
            W_, H_ = im.size
            m = 28
            x = m if ins["corner"][1] == "l" else W_ - m - w - 2 * border
            y = m if ins["corner"][0] == "t" else H_ - m - h - 2 * border
            frame = Image.new("RGB", (w + 2 * border, h + 2 * border), "white")
            frame.paste(z, (border, border))
            dr = ImageDraw.Draw(frame)
            dr.rectangle([line // 2, line // 2, w + 2 * border - 1 - line // 2, h + 2 * border - 1 - line // 2],
                         outline=ins["color"], width=line)
            im.paste(frame, (x, y))
        im.save(os.path.join(out_dir, f))


if __name__ == "__main__" and len(sys.argv) > 1:
    if sys.argv[1] == "--compose":
        compose(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        build(sys.argv[1])
