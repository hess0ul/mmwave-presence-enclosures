"""Plan + front sections of the WC XIAO case, and the radar cone in the room.

usage: section_xiao.py <render mesh dir> <out.png>

All views are drawn as seen by someone standing in the WC facing the wall the
case is on: the wall is at the top of the plans, +X (door side) is on the left.
"""
import json
import math
import sys
import warnings
from functools import reduce

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Wedge, Rectangle, FancyArrowPatch
from matplotlib.path import Path
import numpy as np
import trimesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient

warnings.filterwarnings("ignore")
R, OUT = sys.argv[1], sys.argv[2]
X = json.load(open(f"{R}/xiao_report.json"))
Lx, P, H = X["outer_LxPxH"]
PARTS = [("body", "#dedbd4"), ("lid", "#a9a59d"), ("ld_simple", "#1f3a5f"), ("esp", "#2a6fb0"), ("ant", "#111111"), ("cable", "#c98a2b"),
         ("plug", "#5b5b5b"), ("usbcable", "#2b2b2b")]
import os
PARTS = [(k, c) for k, c in PARTS if os.path.exists(f"{R}/xiao_{k}.stl")]
MESH = {k: trimesh.load(f"{R}/xiao_{k}.stl") for k, _ in PARTS}


def cut(mesh, origin, normal, axes):
    s = mesh.section(plane_origin=origin, plane_normal=normal)
    if s is None:
        return None
    polys = []
    for ring in s.discrete:
        pts = ring[:, axes]
        if len(pts) >= 3:
            pg = Polygon(pts).buffer(0)
            if pg.area > 1e-4:
                polys.append(pg)
    if not polys:
        return None
    return reduce(lambda a, b: a.symmetric_difference(b), polys)   # even-odd: holes stay holes


def draw(ax, geom, color, tf):
    if geom is None:
        return
    geoms = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    for g in geoms:
        if not isinstance(g, Polygon) or g.is_empty:
            continue
        g = orient(g)
        verts, codes = [], []
        for ring in [g.exterior, *g.interiors]:
            c = np.array(ring.coords)
            c = np.column_stack(tf(c[:, 0], c[:, 1]))
            verts += c.tolist()
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec="#333", lw=0.4))


plan = lambda x, y: (-x, -y)          # facing the wall: X to the left, wall at the top
front = lambda x, z: (-x, z)

fig = plt.figure(figsize=(13, 10.5))
gs = fig.add_gridspec(2, 2, width_ratios=(1.15, 1), height_ratios=(1, 1))
ax_room, ax_front = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
ax_p1, ax_p2 = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

# ------------------------------------------------------------- room plan (m)
ax = ax_room
bx, by = X["boresight"]
fb = plan(bx, by)
a_bore = math.degrees(math.atan2(fb[1], fb[0]))           # -45 deg in figure coords
a_norm = -90.0
a_lo, a_hi = a_bore - 60, min(a_bore + 60, 0.0)           # clipped by the wall
ax.add_patch(Wedge((0, 0), 2.6, a_lo, a_hi, fc="#2d6a4f", alpha=0.13, ec="#2d6a4f", lw=0.8))
ax.plot([-1.6, 3.4], [0, 0], color="#7a6f60", lw=5, solid_capstyle="butt")
ax.add_patch(Rectangle((-0.06, -0.035), 0.06, 0.035, fc="#555", ec="none"))
for ang, col, ls, lab, at, ha in ((a_norm, "#7a6f60", ":", "normale\nau mur", (0.05, -1.6), "left"),
                                  (a_bore, "#1f3a5f", "-", f"axe du radar\n({X['yaw']:.0f}° de la normale)", (1.62, -2.1), "left"),
                                  (a_lo, "#2d6a4f", "--", "bord du cône\n(60° de l'axe)", (-0.72, -2.2), "right"),
                                  (-20.0, "#b5523b", "-", "vers les toilettes\n(~70° de la normale)", (2.2, -1.1), "left")):
    r = 2.6
    ax.annotate("", xy=(r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4, ls=ls))
    ax.text(*at, lab, color=col, fontsize=8.5, ha=ha, va="top")
ax.text(-1.25, 0.12, "côté porte  ←", fontsize=9, color="#555")
ax.text(3.3, 0.12, "→  fond du WC", fontsize=9, color="#555", ha="right")
ax.text(0.05, 0.12, "boîtier (~1 m du sol)", fontsize=8.5, ha="left")
ax.text(-1.3, -3.55, f"Le cône couvre de {a_norm - a_lo:.0f}° côté porte jusqu'au mur côté WC.\n"
        "Les toilettes sont à ~25° de l'axe, bien dans le lobe principal.\n"
        "Portée : réglable par « gates » dans ESPHome (0,75 m chacune).",
        fontsize=8.5, va="bottom")
ax.set_aspect("equal")
ax.set_xlim(-1.6, 3.4)
ax.set_ylim(-3.6, 0.4)
ax.set_title("Vue de dessus de la pièce (m), toi face au mur", fontsize=10)
ax.grid(alpha=0.2)

# ------------------------------------------------------------- front section (y = 6)
ax = ax_front
yc = 6.0
for k, col in PARTS:
    draw(ax, cut(MESH[k], [0, yc, 0], [0, 1, 0], [0, 2]), col, front)
ax.set_aspect("equal")
ax.set_xlim(-Lx - 25, 12)
ax.set_ylim(-4, H + 6)
ax.axhline(0, color="#999", lw=0.6, ls=":")
ax.annotate("câble USB (vers la multiprise)", xy=(-X["usb_x"], H), xytext=(-X["usb_x"] + 3, H + 4.3),
            fontsize=8, ha="left", arrowprops=dict(arrowstyle="-", lw=0.6))
pz = X.get("plug_z") or [H - 1, H]
ax.annotate("prise USB-C\n(dans le boîtier)", xy=(-X["usb_x"], (pz[0] + pz[1]) / 2), xytext=(4, 40), fontsize=8,
            ha="left", arrowprops=dict(arrowstyle="-", lw=0.6))
ax.add_patch(Rectangle((-X["antenna_x"][1], X["antenna_z"][0]), X["antenna_x"][1] - X["antenna_x"][0],
                       X["antenna_z"][1] - X["antenna_z"][0], fc="#111111", alpha=0.35, ec="#111111", ls="--", lw=0.6))
ax.annotate("antenne N2420\n(câble en haut)", xy=(-X["antenna_x"][0], 30), xytext=(-Lx - 24, 30), fontsize=8,
            ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.6))
ax.annotate("XIAO\nESP32-S3", xy=(-X["usb_x"] + 3, X["xiao_z"][0] + 9), xytext=(4, 22), fontsize=8, ha="left",
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.annotate("LD2410C", xy=(-8, 13.75), xytext=(1.5, 8), fontsize=8, ha="left", va="center",
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.text(-Lx - 24, 52, "boucle du câble d'antenne :\ndevant la prise", fontsize=8, va="center")
ax.set_title(f"Coupe verticale à {yc:.0f} mm du mur, vue de face ({Lx:.1f} × {H:.1f} mm)", fontsize=10)
ax.set_xlabel("← côté porte          (mm)          côté WC →")
ax.grid(alpha=0.25)

# ------------------------------------------------------------- plan sections
for ax, zc, title in ((ax_p1, X["ld_center"][2], "Coupe de dessus à hauteur du radar"),
                      (ax_p2, 50.0, "Coupe de dessus : prise USB-C et antenne")):
    ax.add_patch(Rectangle((-Lx - 8, 0), Lx + 16, 3, fc="#cfc8bd", ec="none", zorder=-1))
    ax.text(-Lx - 7, 1.5, "mur", fontsize=8, va="center", color="#555")
    for k, col in PARTS:
        draw(ax, cut(MESH[k], [0, 0, zc], [0, 0, 1], [0, 1]), col, plan)
    ax.set_aspect("equal")
    ax.set_xlim(-Lx - 8, 12)
    ax.set_ylim(-P - 14, 4)
    ax.set_title(f"{title} (z = {zc:.1f} mm)", fontsize=10)
    ax.set_xlabel("← côté porte          (mm)          côté WC →")
    ax.grid(alpha=0.25)
    # boresight
    lc = X["ld_center"]
    s0 = plan(lc[0], lc[1])
    ax.annotate("", xy=(s0[0] + 12 * fb[0], s0[1] + 12 * fb[1]), xytext=s0,
                arrowprops=dict(arrowstyle="-|>", color="#1f3a5f", lw=1.2))

ax = ax_p1
ax.annotate("radôme 0,8 mm", xy=(-8.9, -8.5), xytext=(1.5, -2.0), fontsize=8, ha="left",
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.annotate("barrette du LD2410C\n(fils vers le XIAO)", xy=(-18.5, -12.5), xytext=(-Lx - 7.5, -P - 9), fontsize=8,
            ha="left", arrowprops=dict(arrowstyle="-", lw=0.6))
ax.text(-Lx / 2, -P - 12.6, f"profondeur hors mur {P:.1f} mm, facette radar {X['facet_len']:.1f} mm", fontsize=8,
        ha="center")
ax.annotate("rebord du couvercle", xy=(-(X["xiao_x"][1] + 0.65), -2.6), xytext=(-24, 1.5), fontsize=8, va="center",
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax = ax_p2
a0, a1 = X["antenna_x"]
ay0, ay1 = X["antenna_y"]
k = 5.0
ax.add_patch(Rectangle(plan(a1 + k, ay1 + k), (a1 - a0) + 2 * k, (ay1 - ay0) + 2 * k, fc="none", ec="#b5523b",
                       ls="--", lw=0.9))
ax.text(-a0 + 5.6, -ay1 - 5.6, "5 mm\nlibres", fontsize=7.5, color="#b5523b", va="top")
ax.annotate("poche de l'antenne\n(peau 1,0 mm)", xy=(-Lx + 0.5, -9.5), xytext=(-Lx - 7.5, -P - 9), fontsize=8,
            ha="left", arrowprops=dict(arrowstyle="-", lw=0.6))
from matplotlib.patches import Circle
ax.add_patch(Circle(plan(*X["cable_xy"]), 1.25, fc="#c98a2b", ec="#7a4f10", ls="--", lw=0.8, alpha=0.85))
ax.annotate("câble du couloir Ø 2,5 (dans le coin,\ngaine coupée sous le dessus,\n4 mm au-dessus de l'antenne)", xy=plan(X["cable_xy"][0] + 1.0, X["cable_xy"][1] + 0.6),
            xytext=(1.5, -P - 6), fontsize=8, ha="left",
            arrowprops=dict(arrowstyle="-", lw=0.6))
ax.annotate("couvercle mural", xy=(-6, -1), xytext=(1.5, -5), fontsize=8, ha="left",
            arrowprops=dict(arrowstyle="-", lw=0.6))

fig.text(0.01, 0.006, "Gris clair : boîtier · gris foncé : couvercle mural · bleu nuit : LD2410C · bleu : XIAO (volume "
         "approché) · gris : prise et câble USB-C · noir : antenne N2420 · orange : câble du couloir. Version « capteur à droite ».", fontsize=8.5)
plt.tight_layout(rect=(0, 0.02, 1, 1))
plt.savefig(OUT, dpi=150)
print("ok")
