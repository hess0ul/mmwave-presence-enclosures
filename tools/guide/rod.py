"""Quasi-static elastic wires, to check where the slack of a core goes and whether a closing part pinches it.

A core is a chain of n segments of length h (inextensible by construction: the unknowns are the segment
directions). It leaves a clamped start (point + direction: out of a slot) and must reach a clamped end
(point + direction: square into a pad hole). Its shape is the minimum of
    bending   sum |t[i+1] - t[i]|^2 / h        (t: unit segment directions, clamped ones included)
  + end       k_e |x[n] - x_end|^2
  + contact   k_c sum max(0, r + gap - d)^2     (d: signed distance to a part, or between two cores)
found with L-BFGS. Parts are dense surface samples in a KD-tree (signed distance from the nearest sample's
normal), cropped to the region the cores live in. A part can be moved (`offset`) between solves: a part
closing in is followed step by step, each solve starting from the previous shape.
"""
import numpy as np
import trimesh
from scipy.optimize import minimize
from scipy.spatial import cKDTree


class Surface:
    def __init__(self, mesh, lo, hi, step=0.05, name=""):
        m = mesh.copy()
        for ax in range(3):
            n = np.zeros(3)
            n[ax] = 1.0
            m = m.slice_plane(np.asarray(lo, float), n)
            m = m.slice_plane(np.asarray(hi, float), -n)
        self.name = name
        self.offset = np.zeros(3)
        self.tree = None
        if len(m.faces) == 0:
            return
        k = int(m.area / step ** 2) + 200
        pts, fi = trimesh.sample.sample_surface(m, k, seed=1)
        self.p, self.n = np.asarray(pts), m.face_normals[fi]
        self.tree = cKDTree(self.p)

    def query(self, X, reach=1.5):
        """Signed distance (> 0 outside) and the unit direction pointing away from the part. Points farther
        than `reach` from the surface (either side) read as far outside: only contacts matter here."""
        sd = np.full(len(X), 1e3)
        u = np.zeros((len(X), 3))
        if self.tree is None:
            return sd, u
        Xl = X - self.offset
        d, i = self.tree.query(Xl, distance_upper_bound=reach)
        m = np.isfinite(d)
        if not m.any():
            return sd, u
        v = Xl[m] - self.p[i[m]]
        nn = self.n[i[m]]
        dm = d[m]
        s = np.einsum("ij,ij->i", v, nn)
        sd[m] = np.where(s >= 0, dm, -dm)
        u[m] = np.where((s >= 0)[:, None] & (dm[:, None] > 1e-9), v / np.maximum(dm, 1e-9)[:, None], nn)
        return sd, u


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


class Chain:
    def __init__(self, x0, t_in, x_end, t_out, path, h):
        """path: initial guess from x0 to x_end (any spacing); it is cut into segments of length h, the
        chain length being the path length rounded to a whole number of segments."""
        P = np.asarray(path, float)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        n = max(int(round(s[-1] / h)), 3)
        self.h = s[-1] / n
        t = np.linspace(0, s[-1], n + 1)
        X = np.column_stack([np.interp(t, s, P[:, i]) for i in range(3)])
        D = np.diff(X, axis=0)
        self.V = D / np.linalg.norm(D, axis=1)[:, None]
        self.x0, self.t_in, self.x_end, self.t_out = np.asarray(x0, float), unit(t_in), np.asarray(x_end, float), unit(t_out)
        self.n = n
        self.length = s[-1]

    def nodes(self, V=None):
        V = self.V if V is None else V
        T = V / np.linalg.norm(V, axis=1)[:, None]
        return np.vstack([self.x0, self.x0 + self.h * np.cumsum(T, axis=0)])


class Wires:
    def __init__(self, chains, radius, surfaces, gap=0.03, k_e=2e4, k_c=2e4, skip_start=3):
        self.C, self.r, self.surfaces, self.gap, self.k_e, self.k_c = chains, radius, surfaces, gap, k_e, k_c
        self.skip = skip_start                         # nodes of the start bundle: cores touch there on purpose
        self.cut = np.cumsum([0] + [c.n for c in chains])

    def pack(self):
        return np.concatenate([c.V for c in self.C]).ravel()

    def unpack(self, z):
        Z = z.reshape(-1, 3)
        return [Z[a:b] for a, b in zip(self.cut[:-1], self.cut[1:])]

    def energy(self, z):
        Vs = self.unpack(z)
        E = 0.0
        grads = []
        allX, owner, idx = [], [], []
        gX_list, T_list, nv_list = [], [], []
        for k, (c, V) in enumerate(zip(self.C, Vs)):
            nv = np.linalg.norm(V, axis=1)
            T = V / nv[:, None]
            X = np.vstack([c.x0, c.x0 + c.h * np.cumsum(T, axis=0)])
            gT = np.zeros_like(T)
            # bending, clamped directions at both ends
            TT = np.vstack([c.t_in, T, c.t_out])
            dT = np.diff(TT, axis=0)
            E += (dT ** 2).sum() / c.h
            g_full = np.zeros_like(TT)
            g_full[:-1] -= 2 * dT / c.h
            g_full[1:] += 2 * dT / c.h
            gT += g_full[1:-1]
            # keep |V| near 1 (conditioning only)
            E += 1.0 * ((nv - 1) ** 2).sum()
            gV_norm = (2.0 * (nv - 1))[:, None] * T
            gX = np.zeros_like(X)
            e = X[-1] - c.x_end
            E += self.k_e * (e ** 2).sum()
            gX[-1] += 2 * self.k_e * e
            for S in self.surfaces:
                sd, u = S.query(X[1:])
                pen = self.r + self.gap - sd
                m = pen > 0
                if m.any():
                    E += self.k_c * (pen[m] ** 2).sum()
                    gX[1:][m] -= (2 * self.k_c * pen[m])[:, None] * u[m]
            gX_list.append(gX)
            T_list.append(T)
            nv_list.append((nv, gV_norm, gT))
            allX.append(X)
            owner.append(np.full(len(X), k))
            idx.append(np.arange(len(X)))
        # core against core (the start bundle left out)
        P = np.concatenate(allX)
        own = np.concatenate(owner)
        loc = np.concatenate(idx)
        pairs = cKDTree(P).query_pairs(2 * self.r + self.gap, output_type="ndarray")
        if len(pairs):
            a, b = pairs[:, 0], pairs[:, 1]
            keep = (own[a] != own[b]) & ~((loc[a] < self.skip) & (loc[b] < self.skip))
            a, b = a[keep], b[keep]
            if len(a):
                v = P[a] - P[b]
                dist = np.linalg.norm(v, axis=1)
                pen = 2 * self.r + self.gap - dist
                E += self.k_c * (pen ** 2).sum()
                gv = (2 * self.k_c * pen / np.maximum(dist, 1e-9))[:, None] * v
                for k in range(len(self.C)):
                    ma, mb = own[a] == k, own[b] == k
                    np.add.at(gX_list[k], loc[a][ma], -gv[ma])
                    np.add.at(gX_list[k], loc[b][mb], gv[mb])
        out = []
        for c, gX, T, (nv, gVn, gT) in zip(self.C, gX_list, T_list, nv_list):
            # x[j] = x0 + h sum_{i<j} t[i]  ->  dE/dt[i] = h sum_{j>i} dE/dx[j]
            suf = np.cumsum(gX[1:][::-1], axis=0)[::-1]
            gT = gT + c.h * suf
            proj = gT - np.einsum("ij,ij->i", gT, T)[:, None] * T
            out.append(proj / nv[:, None] + gVn)
        return E, np.concatenate(out).ravel()

    def solve(self, iters=300):
        res = minimize(self.energy, self.pack(), jac=True, method="L-BFGS-B", options={"maxiter": iters, "maxcor": 40})
        for c, V in zip(self.C, self.unpack(res.x)):
            c.V = V / np.linalg.norm(V, axis=1)[:, None]
        return res

    # ------------------------------------------------------------ measures
    def nodes(self):
        return [c.nodes() for c in self.C]

    def penetration(self):
        """Deepest core surface into a part, deepest core into another core (mm, > 0 is bad)."""
        worst, where = 0.0, None
        Xs = self.nodes()
        for k, X in enumerate(Xs):
            for S in self.surfaces:
                sd, _ = S.query(X[1:])
                pen = self.r - sd
                i = int(np.argmax(pen))
                if pen[i] > worst:
                    worst, where = float(pen[i]), (k, S.name, np.round(X[1:][i], 2).tolist())
        ww = 0.0
        for a in range(len(Xs)):
            for b in range(a + 1, len(Xs)):
                d, j = cKDTree(Xs[b]).query(Xs[a])
                bad = (np.arange(len(Xs[a])) >= self.skip) | (j >= self.skip)
                if bad.any():
                    ww = max(ww, float((2 * self.r - d[bad]).max()))
        return worst, where, ww

    def end_gap(self):
        return max(float(np.linalg.norm(c.nodes()[-1] - c.x_end)) for c in self.C)

    def min_radius(self):
        out = []
        for c in self.C:
            TT = np.vstack([c.t_in, c.V / np.linalg.norm(c.V, axis=1)[:, None], c.t_out])
            ang = np.arccos(np.clip(np.einsum("ij,ij->i", TT[:-1], TT[1:]), -1, 1))
            out.append(float(c.h / max(ang.max(), 1e-9)))
        return out
