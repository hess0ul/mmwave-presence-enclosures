"""Simplified models of the modules, drawn for the build guides (own geometry, no third-party CAD).

Each builder returns a Part: named colored solids + named anchor points (pads, holes, connectors),
all in the module's own frame. Place a part with a 4x4 matrix (numpy) and read the anchors in the
same frame as the enclosure.

Frames (chosen to match the enclosure generators):
  LD2410C  x along 22 (-11..11), z along 16 (-8..8), y thickness: antenna face y = 3.49, PCB 2.49..3.49,
           back parts below. Header holes at z = -6.54, x = -5.03 + 2.54 k; pad 1 (square) = TX.
           Seen from the antenna face with the holes at the top, TX is on the left.
  LD2450   x along 44 (-22..22), z along 15, PCB y -0.62..0.63 (antenna face y = 0.63), back parts
           below; white socket at x -20.75..-12.6, header holes at x = 16.9.
  XIAO     "front view": xf from the left edge, yf from the bottom edge (USB-C at the top), h above the
           component face (PCB -1.2..0). Left column D0..D6 (top to bottom), right column 5V, GND,
           3V3, D10, D9, D8, D7.
  S2 mini  u from the antenna end (0) to the USB end (34.3), w across (-12.7..12.7), v above the
           component face (PCB -1.2..0). Component side up, USB at the bottom: +w is on the right.
"""
from dataclasses import dataclass, field

import cadquery as cq
import numpy as np

V = cq.Vector

PCB_BLUE = "#244f7e"
PCB_DARK = "#1f2a36"
GOLD = "#c9a227"
SILVER = "#b9bcc0"
CHIP = "#2b2b2b"
WHITE = "#efefe9"
BLACK = "#1c1c1c"
WIRE = {"5V": "#d62828", "GND": "#1c1c1c", "TX": "#f2c230", "RX": "#f4f4f2"}   # radar side names (UL2464: red, black, yellow, white)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, h, p, d):
    return cq.Solid.makeCylinder(r, h, V(*p), V(*d))


def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    return shapes[0].fuse(*shapes[1:]) if len(shapes) > 1 else shapes[0]


@dataclass
class Part:
    name: str
    solids: dict = field(default_factory=dict)      # key -> (shape, color)
    anchors: dict = field(default_factory=dict)     # key -> np.array([x, y, z])

    def add(self, key, shape, color):
        self.solids[key] = (shape, color)

    def placed(self, M):
        """Copy placed with the 4x4 matrix M (rigid)."""
        out = Part(self.name)
        for k, (s, c) in self.solids.items():
            out.solids[k] = (apply(s, M), c)
        for k, p in self.anchors.items():
            out.anchors[k] = (M @ np.append(p, 1.0))[:3]
        return out


def apply(shape, M):
    from OCP.gp import gp_Trsf
    t = gp_Trsf()
    t.SetValues(*[float(M[i, j]) for i in range(3) for j in range(4)])
    return shape.moved(cq.Location(t))


def rigid(R, t):
    M = np.eye(4)
    M[:3, :3] = np.asarray(R, float)
    M[:3, 3] = np.asarray(t, float)
    return M


# ---------------------------------------------------------------- radars
LD2410C_PINS = ["TX", "RX", "OUT", "GND", "VCC"]


def ld2410c(with_header=False):
    p = Part("LD2410C")
    y0, y1 = 2.49, 3.49
    pcb = box(-11, 11, y0, y1, -8, 8)
    holes = []
    for k in range(5):
        x = -5.03 + 2.54 * k
        holes.append(cyl(0.45, 2, (x, y0 - 0.5, -6.54), (0, 1, 0)))
    p.add("pcb", pcb.cut(fuse(holes)), PCB_BLUE)
    # antenna patches on the front (2 TX + 2 RX), feed lines
    pats = [box(x - 1.8, x + 1.8, y1, y1 + 0.04, 1.0, 5.2) for x in (-7.0, -2.4, 2.4, 7.0)]
    pats.append(box(-7.6, 7.6, y1, y1 + 0.04, 0.2, 0.5))
    p.add("patches", fuse(pats), GOLD)
    # back: radar chip, MCU, regulator, crystal, passives
    parts = [box(-3.0, 3.0, y0 - 0.9, y0, -1.5, 4.5), box(4.2, 8.2, y0 - 0.9, y0, -2.0, 2.0),
             box(-8.6, -5.6, y0 - 1.6, y0, -0.5, 2.5), box(-8.6, -6.8, y0 - 0.8, y0, 3.4, 6.0)]
    for i in range(6):
        parts.append(box(-2.5 + 1.4 * i, -1.9 + 1.4 * i, y0 - 0.5, y0, 5.6, 6.6))
    p.add("parts", fuse(parts), CHIP)
    rings = []
    for k in range(5):
        x = -5.03 + 2.54 * k
        for yy in (y0 - 0.035, y1):
            if k == 0:
                r = box(x - 0.7, x + 0.7, yy, yy + 0.035, -6.54 - 0.7, -6.54 + 0.7)
            else:
                r = cyl(0.7, 0.035, (x, yy, -6.54), (0, 1, 0))
            rings.append(r.cut(cyl(0.45, 1, (x, yy - 0.5, -6.54), (0, 1, 0))))
        p.anchors[LD2410C_PINS[k]] = np.array([x, y0, -6.54])            # back face of the pad
        p.anchors[LD2410C_PINS[k] + "_front"] = np.array([x, y1, -6.54])
    p.add("pads", fuse(rings), GOLD)
    if with_header:
        p.add("header", box(-6.35, 6.35, y0 - 2.5, y0, -7.81, -5.27), BLACK)
        p.add("pins", fuse([box(-5.03 + 2.54 * k - 0.32, -5.03 + 2.54 * k + 0.32, y0 - 8.5, y1 + 2.5, -6.86, -6.22)
                            for k in range(5)]), GOLD)
    return p


LD2450_PINS = ["5V", "GND", "TX", "RX"]
# 2 x 4 header, 2.0 mm pitch (HLK datasheet fig. 3/4). Back view, header on the right, z up:
# inner column 5V, 3V3, PA9, GND; outer column RX, TX, DP, DM.
LD2450_GRID = {"5V": (15.9, 3.52), "3V3": (15.9, 1.52), "PA9": (15.9, -0.48), "GND": (15.9, -2.48),
               "RX": (17.9, 3.52), "TX": (17.9, 1.52), "DP": (17.9, -0.48), "DM": (17.9, -2.48)}


def ld2450(with_header=False):
    p = Part("LD2450")
    y0, y1 = -0.62, 0.63
    pcb = box(-22, 22, y0, y1, -7.5, 7.5).cut(fuse([cyl(0.45, 3, (x, y0 - 1, z), (0, 1, 0))
                                                    for x, z in LD2450_GRID.values()]))
    p.add("pcb", pcb, PCB_DARK)
    pats = []
    for i in range(6):
        for zz in (-3.5, 3.5):
            pats.append(box(-13 + 4.4 * i, -10.6 + 4.4 * i, y1, y1 + 0.04, zz - 1.6, zz + 1.6))
    p.add("patches", fuse(pats), GOLD)
    p.add("socket", box(-20.75, -12.6, -5.18, y0, -4.15, 4.5), WHITE)
    p.add("parts", fuse([box(-6, 2, y0 - 1.0, y0, -3.5, 3.5), box(4, 9, y0 - 0.9, y0, -2.5, 2.5),
                         box(-10.5, -8.0, y0 - 1.4, y0, -5.5, -2.5)]), CHIP)
    rings = []
    for name, (x, z) in LD2450_GRID.items():
        for yy in (y0 - 0.035, y1):
            rings.append(cyl(0.7, 0.035, (x, yy, z), (0, 1, 0)).cut(cyl(0.45, 1, (x, yy - 0.5, z), (0, 1, 0))))
        p.anchors[name] = np.array([x, y0, z])
        p.anchors[name + "_front"] = np.array([x, y1, z])
    p.add("pads", fuse(rings), GOLD)
    if with_header:
        p.add("header", box(14.9, 18.9, y0 - 2.5, y0, -3.48, 4.52), BLACK)
        p.add("pins", fuse([box(x - 0.25, x + 0.25, y0 - 8.5, y1 + 2.0, z - 0.25, z + 0.25)
                            for x, z in LD2450_GRID.values()]), GOLD)
    return p


# ---------------------------------------------------------------- ESP boards
XIAO_W, XIAO_H = 17.78, 21.135
XIAO_RIGHT = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
XIAO_LEFT = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]


def xiao_pad_y(k):
    return 18.19 - 2.54 * k


XIAO_HOLE_X = 1.27      # through-hole centre from the board edge (2.54 grid, 15.24 between rows)


def xiao(ufl_plug=False):
    """Each pin: a castellated half-hole on the board edge AND a round through-hole 1.27 mm in,
    on one plated pad (both sides). Anchors: <pin> = through-hole on the component side,
    <pin>_back = same hole on the back, <pin>_edge = half-hole on the edge (mid-thickness)."""
    p = Part("XIAO ESP32-S3")
    W, Hh = XIAO_W, XIAO_H
    pcb = box(0, W, 0, Hh, -1.2, 0)
    cuts = []
    for k in range(7):
        y = xiao_pad_y(k)
        for x in (0.0, W):
            cuts.append(cyl(0.5, 2, (x, y, -1.5), (0, 0, 1)))
        for x in (XIAO_HOLE_X, W - XIAO_HOLE_X):
            cuts.append(cyl(0.5, 2, (x, y, -1.5), (0, 0, 1)))
    p.add("pcb", pcb.cut(fuse(cuts)), PCB_BLUE)
    pads = []
    for k in range(7):
        y = xiao_pad_y(k)
        for side, name in ((0, XIAO_LEFT[k]), (1, XIAO_RIGHT[k])):
            xe = 0.0 if side == 0 else W
            xh = XIAO_HOLE_X if side == 0 else W - XIAO_HOLE_X
            x0, x1 = (0.0, 2.1) if side == 0 else (W - 2.1, W)
            for z0 in (0.0, -1.235):
                pad = box(x0, x1, y - 0.65, y + 0.65, z0, z0 + 0.035)
                pad = pad.cut(cyl(0.5, 1, (xe, y, z0 - 0.5), (0, 0, 1))).cut(cyl(0.5, 1, (xh, y, z0 - 0.5), (0, 0, 1)))
                pads.append(pad)
            p.anchors[name] = np.array([xh, y, 0.035])
            p.anchors[name + "_back"] = np.array([xh, y, -1.235])
            p.anchors[name + "_edge"] = np.array([xe, y, -0.6])
    p.add("pads", fuse(pads), GOLD)
    p.add("can", box(3.28, 14.48, 2.0, 15.3, 0, 2.8), SILVER)
    p.add("usb", box(8.89 - 4.47, 8.89 + 4.47, Hh - 7.35 + 1.51, Hh + 1.51, 0, 3.3), SILVER)
    p.add("ufl", cyl(1.0, 1.25, (4.04, 1.73, 0), (0, 0, 1)), GOLD)
    p.add("misc", fuse([box(11.05 - 3.76, 11.05 + 3.76, 1.73 - 1.0, 1.73 + 1.0, 0, 1.14),
                        box(1.2, 3.4, 18.6, 20.4, 0, 1.0), box(14.4, 16.6, 18.6, 20.4, 0, 1.0)]), CHIP)
    p.anchors["UFL"] = np.array([4.04, 1.73, 1.25])
    p.anchors["USB"] = np.array([8.89, Hh + 1.51, 1.65])
    if ufl_plug:
        p.add("ufl_plug", cyl(1.05, 1.0, (4.04, 1.73, 1.25), (0, 0, 1)), SILVER)
        p.anchors["UFL"] = np.array([4.04, 1.73, 2.25])
    return p


S2_L, S2_W = 34.3, 25.4
S2_ROWS = {  # w position -> names from the antenna end to the USB end
    11.43: ["39", "37", "35", "33", "18", "16", "GND", "VBUS"],
    8.89: ["40", "38", "36", "34", "21", "17", "GND", "15"],
    -11.43: ["EN", "3", "5", "7", "9", "11", "12", "3V3"],
    -8.89: ["1", "2", "4", "6", "8", "10", "13", "14"],
}


def s2_pin_u(k):
    return 31.1 - 2.54 * (7 - k)


def s2mini():
    p = Part("S2 mini")
    holes, rings = [], []
    for w, names in S2_ROWS.items():
        for k, name in enumerate(names):
            u = s2_pin_u(k)
            holes.append(cyl(0.5, 3, (u, w, -2), (0, 0, 1)))
            for vv in (-1.235, 0.0):
                rings.append(cyl(0.8, 0.035, (u, w, vv), (0, 0, 1)).cut(cyl(0.5, 1, (u, w, vv - 0.5), (0, 0, 1))))
            key = f"{name}@{'o' if abs(w) > 10 else 'i'}{'R' if w > 0 else 'L'}"
            p.anchors[key] = np.array([u, w, 0.035])
            p.anchors[key + "_back"] = np.array([u, w, -1.235])
    p.add("pcb", box(0, S2_L, -S2_W / 2, S2_W / 2, -1.2, 0).cut(fuse(holes)), PCB_BLUE)
    p.add("pads", fuse(rings), GOLD)
    zig = []
    for i in range(7):
        zig.append(box(0.8 + 0.8 * i, 1.2 + 0.8 * i, -10.0, 10.0, 0, 0.035))
    zig.append(box(0.8, 6.0, -10.4, -10.0, 0, 0.035))
    p.add("antenna", fuse(zig), GOLD)
    p.add("chip", box(15, 22, -3.5, 3.5, 0, 0.9), CHIP)
    p.add("usb", box(S2_L - 7.35, S2_L + 0.3, -4.47, 4.47, 0, 3.3), SILVER)
    p.add("misc", fuse([box(24.5, 27.0, -2.0, 2.0, 0, 1.0), box(10.0, 12.0, -2.5, -0.5, 0, 0.8)]), CHIP)
    p.anchors["USB"] = np.array([S2_L + 0.3, 0.0, 1.65])
    return p


# ---------------------------------------------------------------- antenna, USB plug, cable ends
def n2420(tape=1.6):
    """Airgain N2420: flat 47.8 x 7.4 x 0.5 board; local x along the length (feed end at +x),
    y across, z thickness (radiating face z = 0.5 on top, foam tape below)."""
    p = Part("N2420")
    p.add("pcb", box(0, 47.8, 0, 7.4, 0, 0.5), "#2a2a2a")
    p.add("rad", fuse([box(3, 44, 1.2, 2.0, 0.5, 0.53), box(3, 30, 4.6, 5.4, 0.5, 0.53), box(43.5, 46.5, 1.2, 6.2, 0.5, 0.53)]), GOLD)
    p.add("tape", box(1.0, 46.8, 0.7, 6.7, -tape, 0), "#f2f2f2")
    p.anchors["feed"] = np.array([47.8, 3.7, 0.25])
    return p


def usb_plug(L=25.0, W=12.4, T=6.6):
    """USB-C plug: x along the plug (face at x = 0, cable at +x), y across, z thickness."""
    p = Part("USB-C plug")
    om = cq.Workplane("YZ").rect(W, T).extrude(L).edges("|X").fillet(1.6).val()
    p.add("overmold", om, "#3a3a3a")
    p.add("shell", box(-6.5, 0, -4.15, 4.15, -1.25, 1.25), SILVER)
    p.anchors["cable"] = np.array([L, 0, 0])
    return p
