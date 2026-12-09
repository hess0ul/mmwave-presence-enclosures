"""Coverage sketches + sections of the bedroom corner satellite.

usage: section.py <render mesh dir> <out.png>
"""
import json
import math
import sys
import warnings
from functools import reduce

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle, Wedge, Polygon as MPoly, Circle
from matplotlib.path import Path
import numpy as np
import trimesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient

warnings.filterwarnings("ignore")
R, OUT = sys.argv[1], sys.argv[2]
REP = json.load(open(f"{R}/coin_report.json"))
X = REP["bas"]
E = math.radians(X["tilt"])
sE, cE, q = math.sin(E), math.cos(E), 1 / math.sqrt(2)
n = np.array([cE * q, cE * q, -sE])
u = np.array([-q, q, 0.0])
w = np.cross(u, n)
d = X["face_to_corner"]
h0 = d / (2 * cE * q)
M = np.array([h0, h0, 0.0])


def section(mesh, origin, normal, basis):
    s = mesh.section(plane_origin=origin, plane_normal=normal)
    if s is None:
        return None
    polys = []
    for ring in s.discrete:
        pts = np.column_stack([(ring - origin) @ b for b in basis])
        if len(pts) >= 3:
            pg = Polygon(pts).buffer(0)
            if pg.area > 1e-4:
                polys.append(pg)
    return reduce(lambda a, b: a.symmetric_difference(b), polys) if polys else None


def draw(ax, geom, color, alpha=1.0, z=1):
    if geom is None:
        return
    for g in (geom.geoms if isinstance(geom, MultiPolygon) else [geom]):
        if not isinstance(g, Polygon) or g.is_empty:
            continue
        g = orient(g)
        verts, codes = [], []
        for ring in [g.exterior, *g.interiors]:
            c = np.array(ring.coords)
            verts += c.tolist()
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec="#333", lw=0.4, alpha=alpha, zorder=z))


def note(ax, txt, xy, xyt, **kw):
    ax.annotate(txt, xy=xy, xytext=xyt, fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6), **kw)


fig = plt.figure(figsize=(13, 11))
gs = fig.add_gridspec(2, 2, height_ratios=(1, 1.1))
ax_pl, ax_el = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
ax_s, ax_f = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

# ------------------------------------------------------------- bedroom plan (m)
ax = ax_pl
S = 3.3
ax.add_patch(Rectangle((0, -S), S, S, fc="#f4f1ea", ec="#7a6f60", lw=2))
wd = Wedge((0, 0), 6.0, -45 - 60, -45 + 60, fc="#2d6a4f", alpha=0.13, ec="#2d6a4f", lw=0.8)
ax.add_patch(wd)
wd.set_clip_path(Rectangle((0, -S), S, S, transform=ax.transData))
ax.annotate("", xy=(2.2, -2.2), xytext=(0.03, -0.03), arrowprops=dict(arrowstyle="-|>", color="#1f3a5f", lw=1.4))
ax.add_patch(Rectangle((1.5, -S + 0.05), 1.6, 2.0, fc="#d9cbb4", ec="#8a7a60", lw=0.8))
ax.text(2.3, -S + 1.05, "lit\n(exemple)", ha="center", va="center", fontsize=8, color="#5a4a30")
ax.text(0.08, -0.25, "boîtier", fontsize=8.5)
ax.text(0.1, -S - 0.55, "Le radar vise la diagonale. Son cône fait ±60° :\n"
        "la chambre (90° vue du coin) y tient entière, murs compris.", fontsize=8.3, va="top")
ax.set_aspect("equal")
ax.set_xlim(-0.3, S + 0.4)
ax.set_ylim(-S - 1.3, 0.4)
ax.set_title("Chambre vue de dessus (m), ~11 m²", fontsize=10)
ax.grid(alpha=0.2)

# ------------------------------------------------------------- elevation along the diagonal (m)
ax = ax_el
H, Dg = 2.5, S * math.sqrt(2)
ax.plot([0, 0], [0, H + 0.1], color="#7a6f60", lw=4)
ax.plot([0, Dg], [H, H], color="#7a6f60", lw=4)
ax.plot([0, Dg], [0, 0], color="#7a6f60", lw=2)
room = Rectangle((0, 0), Dg, H, transform=ax.transData)
t = X["tilt"]
wd = ax.add_patch(Wedge((0.02, H - 0.02), 6.0, -t - 60, -t + 60, fc="#2d6a4f", alpha=0.13, ec="#2d6a4f", lw=0.8))
wd.set_clip_path(room)
ln, = ax.plot([0.02, 0.02 + 6 * math.cos(math.radians(-t))], [H - 0.02, H - 0.02 + 6 * math.sin(math.radians(-t))],
              color="#1f3a5f", lw=1.3)
ln.set_clip_path(room)
ax.text(1.9, 1.35, f"axe du radar\n{t:.0f}° vers le bas", color="#1f3a5f", fontsize=8.5)
ax.add_patch(Rectangle((2.2, 0), 2.2, 0.5, fc="#d9cbb4", ec="#8a7a60", lw=0.8))
ax.add_patch(Rectangle((2.6, 0.5), 1.2, 0.22, fc="#b5523b", alpha=0.45, ec="none"))
ax.text(3.2, 0.82, "dormeur", ha="center", fontsize=8, color="#b5523b")
ax.add_patch(Rectangle((1.0, 0), 0.35, 1.75, fc="#b5523b", alpha=0.35, ec="none"))
ax.text(1.18, 1.82, "debout", ha="center", fontsize=8, color="#b5523b")
r_far = math.hypot(Dg, H - 0.5)
ax.text(0.1, -0.45, f"Coin opposé, à hauteur de lit : {r_far:.1f} m du radar. Portée du LD2410C : 6 m\n"
        "en mouvement, ~4 à 5 m pour quelqu'un d'immobile. Le cône déborde sur le plafond\n"
        "et les murs proches : fais la calibration des portes (gates) pièce vide.", fontsize=8.2, va="top")
ax.set_aspect("equal")
ax.set_xlim(-0.2, Dg + 0.15)
ax.set_ylim(-1.15, H + 0.3)
ax.set_title("Coupe le long de la diagonale (m), plafond 2,5 m", fontsize=10)
ax.grid(alpha=0.2)

# ------------------------------------------------------------- case section in the symmetry plane (mm)
ax = ax_s
PARTS = [("body", "#dedbd4"), ("lid", "#a9a59d"), ("ldb", "#1f3a5f"), ("cable", "#2b2b2b")]
Mb = {k: trimesh.load(f"{R}/coin_bas_{k}.stl") for k, _ in PARTS}
nrm = np.array([q, -q, 0.0])
basis = (np.array([q, q, 0.0]), np.array([0.0, 0.0, 1.0]))          # s along the diagonal, z up
ax.add_patch(Rectangle((-4, 0), 54, 4, fc="#cfc8bd", ec="none", zorder=0))
ax.add_patch(Rectangle((-4, -28), 4, 32, fc="#cfc8bd", ec="none", zorder=0))
ax.text(20, 1.7, "plafond", fontsize=8, color="#555", va="center")
ax.text(-2.6, -20, "coin des murs", fontsize=8, color="#555", rotation=90, va="center")
for k, col in PARTS:
    draw(ax, section(Mb[k], np.zeros(3), nrm, basis), col, z=2)
c = np.array(X["ld_center"])
cs = (c @ basis[0], c[2])
bs = (n @ basis[0], n[2])
ax.annotate("", xy=(cs[0] + 14 * bs[0], cs[1] + 14 * bs[1]), xytext=cs,
            arrowprops=dict(arrowstyle="-|>", color="#1f3a5f", lw=1.2))
note(ax, "couvercle de plafond\n(vissé ou collé)", (20, -1), (33, -5.5))
note(ax, "LD2410C derrière\nun radôme de 0,8 mm", (cs[0] - 1.0, cs[1] - 2.0), (33, -12.5))
note(ax, "câble (version « en bas »),\nplaqué dans le coin", (1.77, -24), (6, -27.5))
ax.set_aspect("equal")
ax.set_xlim(-4, 50)
ax.set_ylim(-30, 4)
ax.set_title(f"Coupe du boîtier dans l'axe (mm), face à {d:.1f} mm du coin", fontsize=10)
ax.set_xlabel("le long de la diagonale depuis le coin (mm)")
ax.grid(alpha=0.25)

# ------------------------------------------------------------- face seen along the radar axis (mm)
ax = ax_f
basis_f = (u, -w)                                                     # right, up along the face
o = M - 0.4 * n
from scipy.spatial import ConvexHull
bm = trimesh.load(f"{R}/coin_gauche_body.stl")
sil = (bm.vertices - o) @ np.column_stack(basis_f)
hull = sil[ConvexHull(sil).vertices]
ax.add_patch(MPoly(hull, closed=True, fc="#eeebe5", ec="#777", lw=0.6, zorder=0))
draw(ax, section(bm, o, n, basis_f), "#dedbd4", z=1)
ax.text(-29, 6.5, "clair : contour vu de face (murs et pans coupés compris)\nfoncé : face avant", fontsize=7.5, color="#666", va="top")
ldb = trimesh.load(f"{R}/coin_bas_ldb.stl")
pts = (ldb.vertices - o) @ np.column_stack(basis_f)
ax.add_patch(Rectangle((pts[:, 0].min(), pts[:, 1].min()), np.ptp(pts[:, 0]), np.ptp(pts[:, 1]), fc="#1f3a5f",
                       alpha=0.25, ec="#1f3a5f", ls="--", lw=0.8, zorder=2))
ax.text(0, (pts[:, 1].min() + pts[:, 1].max()) / 2, "LD2410C\n22 × 16 mm", ha="center", va="center", fontsize=8,
        color="#1f3a5f", zorder=3)
# cable exits (projected on the face plane) for the three versions
xa, zc = X["along_walls_at_ceiling"], X["down_the_corner"]
for lab, P in (("câble à gauche", np.array([xa, 1.25, -1.25])), ("câble à droite", np.array([1.25, xa, -1.25])),
               ("câble en bas", np.array([1.25, 1.25, -zc]))):
    pp = (P - o) @ np.column_stack(basis_f)
    ax.add_patch(Circle(pp, 1.4, fc="#c98a2b", ec="#7a4f10", lw=0.8, zorder=4))
    off = {"câble à gauche": (-3, 8), "câble à droite": (3, 8), "câble en bas": (9, 2)}[lab]
    ax.annotate(lab, xy=pp, xytext=(pp[0] + off[0], pp[1] + off[1]), fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="-", lw=0.6))
ax.text(0, 1.0, "plafond", ha="center", fontsize=8, color="#555")
ax.set_aspect("equal")
ax.set_xlim(-30, 30)
ax.set_ylim(-36, 8)
ax.set_title("Face avant, vue dans l'axe du radar (mm)", fontsize=10)
ax.grid(alpha=0.25)

fig.text(0.01, 0.006, "Gris clair : boîtier · gris foncé : couvercle de plafond · bleu nuit : LD2410C · noir : câble 4 fils Ø 2,5 mm · "
         "orange : sorties de câble possibles (une par version).", fontsize=8.5)
plt.tight_layout(rect=(0, 0.02, 1, 1))
plt.savefig(OUT, dpi=150)
print("ok")
