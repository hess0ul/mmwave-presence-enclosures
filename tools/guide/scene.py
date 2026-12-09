"""Scene builder for the step renders (writes JSON + STL read by tools/render/scene.html)."""
import hashlib
import json
import os

import cadquery as cq
import numpy as np

RENDER_DIR = os.path.join(os.path.dirname(__file__), "..", "render")
# solder, glue and bare copper are meant to sit on / in what they join: not checked for collisions
DECOR_COLORS = {"#d4d7da", "#efe7cf", "#c8ccd0"}


class Scene:
    def __init__(self, name, out_dir, camera, size=(1600, 1000), background="#f4f2ee", badge=None):
        self.name, self.out = name, out_dir
        self.meshdir = os.path.join(out_dir, "meshes")
        os.makedirs(self.meshdir, exist_ok=True)
        self.d = {"size": list(size), "background": background, "camera": camera,
                  "meshes": [], "tubes": [], "spheres": [], "arrows": [], "labels": [], "boxes": []}
        if badge:
            self.d["badge"] = badge

    # meshes are cached by content hash so repeated parts are exported once
    def mesh(self, shape, color, opacity=1.0, offset=None, clip=None, edges=True, metal=0.0, rough=0.6, tol=0.02,
             group=None, decor=None):
        """group: object the mesh belongs to (meshes of one object may touch each other); decor:
        solder / glue, never checked for collisions."""
        path = self._export(shape, tol)
        m = {"file": os.path.relpath(path, self.out), "color": color, "opacity": opacity, "edges": edges,
             "metal": metal, "rough": rough, "group": group or f"m{len(self.d['meshes'])}",
             "decor": bool(decor if decor is not None else color.lower() in DECOR_COLORS)}
        if offset is not None:
            m["offset"] = [float(v) for v in offset]
        if clip:
            m["clip"] = [[float(v) for v in c] for c in clip]
        self.d["meshes"].append(m)
        return self

    def _export(self, shape, tol):
        # signature: bounding box, volume, centre of mass and second moments, so that mirror images
        # (same box, same volume) never share a cached mesh
        bb = shape.BoundingBox()
        c = cq.Shape.centerOfMass(shape)
        from OCP.GProp import GProp_GProps
        from OCP.BRepGProp import BRepGProp
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape.wrapped, g)
        m = g.MatrixOfInertia()
        mom = "".join(f"{m.Value(i, j):.3f}" for i in (1, 2, 3) for j in (1, 2, 3))
        sig = (f"{bb.xmin:.4f}{bb.xmax:.4f}{bb.ymin:.4f}{bb.ymax:.4f}{bb.zmin:.4f}{bb.zmax:.4f}{shape.Volume():.4f}"
               f"{c.x:.4f}{c.y:.4f}{c.z:.4f}{mom}{tol}")
        h = hashlib.sha1(sig.encode()).hexdigest()[:14]
        path = os.path.join(self.meshdir, h + ".stl")
        if not os.path.exists(path):
            cq.exporters.export(shape, path, tolerance=tol, angularTolerance=0.15)
        return path

    def part(self, part, opacity=1.0, offset=None, clip=None, skip=(), only=None, colors=None, group=None):
        self._parts = getattr(self, "_parts", 0) + 1
        g = group or f"{part.name}#{self._parts}"
        for k, (s, c) in part.solids.items():
            if k in skip or (only and k not in only):
                continue
            self.mesh(s, (colors or {}).get(k, c), opacity=opacity, offset=offset, clip=clip, group=g, decor=False,
                      metal=0.55 if c in ("#b9bcc0", "#c9a227") else 0.0, rough=0.35 if c in ("#b9bcc0", "#c9a227") else 0.6)
        return self

    def tube(self, pts, color, radius=0.3, opacity=1.0, caps=True, soft=0.0):
        """soft: how deep the tube may be squeezed into a part on purpose (pinched cable)."""
        t = {"points": [[float(v) for v in p] for p in pts], "color": color, "radius": radius,
             "opacity": opacity, "caps": caps}
        if soft:
            t["soft"] = soft
        self.d["tubes"].append(t)
        return self

    def allow(self, ga, gb):
        """Objects ga and gb overlap on purpose (a plug in its receptacle, a screw in the wall)."""
        self.d.setdefault("allow", []).append([ga, gb])
        return self

    def sphere(self, pos, color, radius=0.6, glow=False, opacity=1.0):
        self.d["spheres"].append({"pos": [float(v) for v in pos], "color": color, "radius": radius, "glow": glow,
                                  "opacity": opacity})
        return self

    def arrow(self, a, b, color="#d1495b", radius=0.5):
        self.d["arrows"].append({"from": [float(v) for v in a], "to": [float(v) for v in b], "color": color, "radius": radius})
        return self

    def label(self, pos, text, off=(0, -60), bg="#ffffff", color="#222", size=20, border=None, line="#333"):
        L = {"pos": [float(v) for v in pos], "text": text, "off": list(off), "bg": bg, "color": color, "size": size,
             "line": line}
        if border:
            L["border"] = border
        self.d["labels"].append(L)
        return self

    def block(self, center, size, color="#e9e6e0", emissive="#000000", opacity=1.0):
        self.d["boxes"].append({"center": [float(v) for v in center], "size": [float(v) for v in size], "color": color,
                                "emissive": emissive, "opacity": opacity})
        return self

    def save(self, check_arrows=True):
        path = os.path.join(self.out, self.name + ".json")
        json.dump(self.d, open(path, "w"), indent=0)
        if check_arrows and self.d["arrows"]:
            for i, w in enumerate(arrow_hits(self)):
                print(f"WARNING {self.name}: arrow {i} {w}")
        return path


def arrow_hits(sc):
    """Arrows whose shaft (first 85 % of the length) passes inside, or within its
    own radius of, an opaque mesh or block of the scene."""
    import trimesh
    meshes = []
    for m in sc.d["meshes"]:
        if m.get("opacity", 1.0) < 0.5:
            continue
        mesh = trimesh.load(os.path.join(sc.out, m["file"]))
        if m.get("offset"):
            mesh.apply_translation(m["offset"])
        meshes.append(mesh)
    for b in sc.d["boxes"]:
        if b.get("opacity", 1.0) >= 0.5:
            meshes.append(trimesh.creation.box(extents=b["size"]).apply_translation(b["center"]))
    out = []
    for a in sc.d["arrows"]:
        p0, p1 = np.array(a["from"]), np.array(a["to"])
        L = np.linalg.norm(p1 - p0)
        if L < 1e-6:
            continue
        ts = np.linspace(0, 0.85, 40)                 # the tip may touch its target
        P = p0 + (p1 - p0) * ts[:, None]
        r = a.get("radius", 0.5)
        worst = 1e9
        for m in meshes:
            d = trimesh.proximity.ProximityQuery(m).signed_distance(P)   # > 0 inside
            worst = min(worst, float((-d).min()))
        for t in sc.d["tubes"]:                                    # wires and cables too
            Q = np.array(t["points"])
            A_, B_ = Q[:-1], Q[1:]
            AB = B_ - A_
            L2 = np.maximum((AB ** 2).sum(1), 1e-12)
            for p_ in P:
                u = np.clip(((p_ - A_) * AB).sum(1) / L2, 0, 1)
                d = np.linalg.norm(A_ + AB * u[:, None] - p_, axis=1).min() - t.get("radius", 0.3)
                worst = min(worst, float(d))
        out.append(None if worst > r * 1.2 else f"gap {worst:.2f} mm (radius {r})")
    return [o for o in out if o]


def cam(pos, target, fov=30, up=(0, 0, 1), ortho=None):
    c = {"pos": [float(v) for v in pos], "target": [float(v) for v in target], "fov": fov, "up": list(up)}
    if ortho:
        c["ortho"] = ortho
    return c


def fit_cam(points, view, fov=30, aspect=1.6, margin=1.12, up=(0, 0, 1), target=None):
    """Camera looking along -view (view = direction from the target to the camera) that frames
    all `points` (any iterable of xyz)."""
    P = np.asarray([np.asarray(p, float) for p in points])
    c = np.asarray(target, float) if target is not None else (P.min(0) + P.max(0)) / 2
    v = np.asarray(view, float)
    v /= np.linalg.norm(v)
    upv = np.asarray(up, float)
    right = np.cross(-v, upv)
    right /= np.linalg.norm(right)
    up2 = np.cross(right, -v)
    th = np.tan(np.radians(fov) / 2)
    dist = 0.0
    for p in P:
        d = p - c
        x, y, z = abs(d @ right), abs(d @ up2), d @ v
        dist = max(dist, z + x / (th * aspect) * margin, z + y / th * margin)
    return cam(c + v * dist, c, fov=fov, up=up)


def bbox_pts(shape):
    bb = shape.BoundingBox()
    return [(x, y, z) for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax) for z in (bb.zmin, bb.zmax)]


# ---------------------------------------------------------------- wire paths
def fillet_path(pts, r=1.5, seg=6):
    """Polyline through waypoints with rounded corners (radius r), as dense points."""
    P = []
    for p in pts:                           # drop repeated points (they would swallow their neighbours)
        p = np.asarray(p, float)
        if not P or np.linalg.norm(p - P[-1]) > 1e-6:
            P.append(p)
    if len(P) < 3:
        return P
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-9 or lv < 1e-9:
            continue
        u, v = u / lu, v / lv
        cosang = np.clip(np.dot(u, v), -1, 1)
        ang = np.arccos(cosang)
        if ang > np.pi - 1e-3:              # straight
            out.append(b)
            continue
        t = min(r / np.tan(ang / 2), lu * 0.45, lv * 0.45)
        p0, p1 = b + u * t, b + v * t
        for k in range(seg + 1):            # quadratic Bezier approximation of the arc
            s = k / seg
            out.append((1 - s) ** 2 * p0 + 2 * (1 - s) * s * b + s ** 2 * p1)
    out.append(P[-1])
    return out


def path_len(pts):
    P = np.asarray(pts, float)
    return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


def cut_length(route_len, strip=2.0, slack=0.10, minimum=25.0, step=5.0):
    """Length to cut for a wire whose routed length is route_len: + strip at both ends + slack,
    rounded up to `step` mm."""
    L = max(route_len * (1 + slack) + 2 * strip, minimum)
    return int(np.ceil(L / step) * step)
