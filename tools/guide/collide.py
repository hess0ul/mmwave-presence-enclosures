"""Collision check of rendered scenes: an object drawn inside another one.

usage: python collide.py <scene.json>... [--tol 0.1] [--end 2.5]

For every scene, reports
  mesh/mesh   the surface of one object inside another object (deeper than --tol)
  tube/mesh   a wire or cable entering an object (its surface deeper than --tol)
  tube/tube   two wires running through each other
Meshes of the same object (same "group") and decor (solder, glue, bare copper) are not checked
against each other; the last --end mm at both ends of a wire are skipped (wire ends go into holes,
pads and jackets on purpose). Exit code 1 when anything is found.
"""
import json
import os
import sys

import numpy as np
import trimesh


def load(scene_path):
    d = json.load(open(scene_path))
    base = os.path.dirname(scene_path)
    objs = {}
    for m in d["meshes"]:
        if m.get("decor"):
            continue
        mesh = trimesh.load(os.path.join(base, m["file"]), force="mesh")
        if m.get("offset"):
            mesh.apply_translation(m["offset"])
        g = m.get("group", m["file"])
        objs.setdefault(g, []).append((mesh, m.get("clip")))
    for i, b in enumerate(d.get("boxes", [])):
        objs[f"block{i}"] = [(trimesh.creation.box(extents=b["size"]).apply_translation(b["center"]), None)]
    return d, objs


def visible(P, clip):
    """Points not cut away by the clipping planes of a mesh (three.js: kept where n.p + c >= 0)."""
    if not clip:
        return np.ones(len(P), bool)
    keep = np.ones(len(P), bool)
    for a, b_, c, k in clip:
        keep &= P @ np.array([a, b_, c]) + k >= 0
    return keep


def depth_inside(mesh, P):
    """Depth of each point inside mesh (0 outside)."""
    out = np.zeros(len(P))
    if not len(P):
        return out
    lo, hi = mesh.bounds
    near = np.all((P >= lo - 1e-6) & (P <= hi + 1e-6), axis=1)
    if not near.any():
        return out
    idx = np.where(near)[0]
    inside = mesh.contains(P[idx])
    if inside.any():
        ii = idx[inside]
        _, dist, _ = trimesh.proximity.closest_point(mesh, P[ii])
        out[ii] = dist
    return out


def signed_gap(mesh, P, reach):
    """Distance of each point to the mesh surface, negative inside; only points within `reach` of
    the mesh bounds are evaluated (others: +inf)."""
    out = np.full(len(P), np.inf)
    lo, hi = mesh.bounds
    near = np.all((P >= lo - reach) & (P <= hi + reach), axis=1)
    if not near.any():
        return out
    idx = np.where(near)[0]
    _, dist, _ = trimesh.proximity.closest_point(mesh, P[idx])
    inside = mesh.contains(P[idx])
    out[idx] = np.where(inside, -dist, dist)
    return out


def resample(pts, step=0.25, end=2.5):
    """Points every `step` mm along a polyline, without the first and last `end` mm."""
    P = np.asarray(pts, float)
    seg = np.diff(P, axis=0)
    ln = np.linalg.norm(seg, axis=1)
    s = np.concatenate([[0], np.cumsum(ln)])
    total = s[-1]
    if total <= 2 * end:
        return np.zeros((0, 3))
    t = np.arange(end, total - end, step)
    out = []
    for u in t:
        i = min(np.searchsorted(s, u, side="right") - 1, len(ln) - 1)
        f = (u - s[i]) / ln[i] if ln[i] > 0 else 0
        out.append(P[i] + seg[i] * f)
    return np.array(out)


def check(scene_path, tol=0.1, end=2.5, n_surf=4000):
    d, objs = load(scene_path)
    hits = []
    names = list(objs)
    allowed = {tuple(p) for p in d.get("allow", [])} | {tuple(p[::-1]) for p in d.get("allow", [])}
    # mesh / mesh: surface samples of A inside B
    samples = {}
    for g in names:
        pts = []
        for mesh, clip in objs[g]:
            n = int(min(n_surf, max(300, mesh.area * 4)))
            P, _ = trimesh.sample.sample_surface_even(mesh, n)
            pts.append(P[visible(P, clip)])
        samples[g] = np.concatenate(pts) if pts else np.zeros((0, 3))
    for ga in names:
        for gb in names:
            if ga == gb or (ga.startswith("block") and gb.startswith("block")) or (ga, gb) in allowed:
                continue
            P = samples[ga]
            best, where = 0.0, None
            for mesh, clip in objs[gb]:
                dep = depth_inside(mesh, P) * visible(P, clip)
                if dep.max(initial=0) > best:
                    best, where = dep.max(), P[int(dep.argmax())]
            if best > tol:
                hits.append(("mesh/mesh", ga, gb, round(float(best), 2), np.round(where, 1).tolist()))
    # tube / mesh
    tubes = d.get("tubes", [])
    tsamp = [resample(t["points"], end=end) for t in tubes]
    for i, t in enumerate(tubes):
        P, r = tsamp[i], t.get("radius", 0.3)
        if not len(P):
            continue
        for g in names:
            best, where = 0.0, None
            for mesh, clip in objs[g]:
                gap = signed_gap(mesh, P, r + 0.5)
                pen = (r - gap) * visible(P, clip)                  # > 0: tube surface inside
                if pen.max(initial=0) > best:
                    best, where = pen.max(), P[int(pen.argmax())]
            if best > tol + t.get("soft", 0.0):
                hits.append(("tube/mesh", f"tube{i}({t['color']})", g, round(float(best), 2),
                             np.round(where, 1).tolist()))
    # tube / tube
    for i in range(len(tubes)):
        for j in range(i + 1, len(tubes)):
            A, B = tsamp[i], tsamp[j]
            if not len(A) or not len(B):
                continue
            ra, rb = tubes[i].get("radius", 0.3), tubes[j].get("radius", 0.3)
            lo = np.maximum(A.min(0), B.min(0)) - ra - rb
            hi = np.minimum(A.max(0), B.max(0)) + ra + rb
            if np.any(lo > hi):
                continue
            D = np.linalg.norm(A[:, None, :] - B[None, :, :], axis=2)
            k = np.unravel_index(D.argmin(), D.shape)
            pen = ra + rb - D[k]
            if pen > tol:
                hits.append(("tube/tube", f"tube{i}({tubes[i]['color']})", f"tube{j}({tubes[j]['color']})",
                             round(float(pen), 2), np.round(A[k[0]], 1).tolist()))
    return hits


if __name__ == "__main__":
    args = sys.argv[1:]
    tol, end = 0.1, 2.5
    if "--tol" in args:
        i = args.index("--tol"); tol = float(args[i + 1]); del args[i:i + 2]
    if "--end" in args:
        i = args.index("--end"); end = float(args[i + 1]); del args[i:i + 2]
    bad = 0
    for p in args:
        hits = check(p, tol, end)
        name = os.path.basename(p)
        if hits:
            bad += 1
            print(f"{name}: {len(hits)}")
            for h in hits:
                print("   ", *h)
        else:
            print(f"{name}: ok")
    sys.exit(1 if bad else 0)
