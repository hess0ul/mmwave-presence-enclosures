"""Wire helpers for the guide scenes: even resampling, and untangling (wires pushed out of each
other and out of the parts they would cross)."""
import os

import numpy as np
import trimesh


def resample_path(pts, step=0.25):
    P = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s_ = np.concatenate([[0], np.cumsum(seg)])
    t = np.append(np.arange(0, s_[-1], step), s_[-1])
    return np.column_stack([np.interp(t, s_, P[:, i]) for i in range(3)])


def untangle(paths, radii, floor_z=None, end=2.5, margin=0.06, iters=300, obstacles=(), end0=None, end1=None,
             obstacle_margin=None):
    """Push wires apart where they run through each other, both wires of a pair moving away from
    each other (on the bench: the upper one lifts over the other). Small smooth steps, each path
    resampled after every step so it never stretches into straight chords; the ends stay in place."""
    P = [resample_path(p) for p in paths]
    k_ = np.arange(-8, 9)
    w = np.exp(-0.5 * (k_ / 3.0) ** 2)
    w /= w.sum()

    e0 = end if end0 is None else end0
    e1 = end if end1 is None else end1
    om = margin if obstacle_margin is None else obstacle_margin

    def free_mask(B):
        s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))])
        return (s_ > e0) & (s_ < s_[-1] - e1)
    for it in range(iters):
        pushes = [np.zeros_like(p) for p in P]
        frees = [free_mask(p) for p in P]
        any_bad = False
        # out of the parts: a wire point closer to a part than its radius moves away from it
        for j, X in enumerate(P):
            for mesh in obstacles:
                lo, hi = mesh.bounds
                rj = radii[j] + om
                near = np.where(np.all((X >= lo - rj) & (X <= hi + rj), axis=1) & frees[j])[0]
                if not len(near):
                    continue
                cp, dist, tri = trimesh.proximity.closest_point(mesh, X[near])
                inside = mesh.contains(X[near])
                gap = np.where(inside, -dist, dist)
                bad = gap < rj
                for kk, c_, g_, t_, ins in zip(near[bad], cp[bad], gap[bad], tri[bad], inside[bad]):
                    v = X[kk] - c_
                    dvec = mesh.face_normals[t_] if (ins or np.linalg.norm(v) < 1e-6) else v / np.linalg.norm(v)
                    pushes[j][kk] += dvec * (rj - g_)
                    any_bad = True
        for j in range(len(P)):
            for i in range(j):
                need = radii[i] + radii[j] + margin
                A, Bj = P[i], P[j]
                lo = np.maximum(A.min(0), Bj.min(0)) - need
                hi = np.minimum(A.max(0), Bj.max(0)) + need
                if np.any(lo > hi):
                    continue
                D = np.linalg.norm(Bj[:, None, :] - A[None, :, :], axis=2)
                for (X, Y, DD, px, fx, sgn) in ((Bj, A, D, pushes[j], frees[j], 1.0), (A, Bj, D.T, pushes[i], frees[i], -1.0)):
                    dmin = DD.min(1)
                    bad = np.where((dmin < need) & fx)[0]
                    for kk in bad:
                        any_bad = True
                        v = X[kk] - Y[DD[kk].argmin()]
                        on_floor = floor_z is not None and X[kk][2] < floor_z + 0.2
                        if on_floor:
                            dvec = np.array([0, 0, sgn])      # later wire over, earlier one stays down
                        elif np.linalg.norm(v) < 1e-6:
                            dvec = np.array([0, 0, sgn])
                        else:
                            dvec = v / np.linalg.norm(v)
                        px[kk] += dvec * (need - dmin[kk]) * 0.5
        if not any_bad:
            break
        for j in range(len(P)):
            if not np.any(pushes[j]):
                continue
            sm = np.column_stack([np.convolve(pushes[j][:, a], w, mode="same") for a in range(3)]) * 2.5
            sm[~frees[j]] = 0
            B = P[j] + sm
            if floor_z is not None:
                B[:, 2] = np.maximum(B[:, 2], floor_z)
            P[j] = resample_path(B)
    return P


def scene_obstacles(sc, skip_groups=()):
    """trimesh copies of the solid (non decor, visible) meshes already in a scene."""
    out = []
    for m in sc.d["meshes"]:
        if m.get("decor") or m.get("opacity", 1.0) < 0.05 or m.get("group") in skip_groups:
            continue
        mm = trimesh.load(os.path.join(sc.out, m["file"]), force="mesh")
        if m.get("offset"):
            mm.apply_translation(m["offset"])
        out.append(mm)
    return out


def solids_to_meshes(solids, tmp):
    """trimesh copies of CadQuery solids (through a temporary STL)."""
    import cadquery as cq
    out = []
    for i, s in enumerate(solids):
        f = os.path.join(tmp, f"_obst{i}.stl")
        cq.exporters.export(s, f, tolerance=0.02, angularTolerance=0.15)
        out.append(trimesh.load(f, force="mesh"))
        os.remove(f)
    return out
