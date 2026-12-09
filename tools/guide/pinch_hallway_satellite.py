"""Pinch check on the closed shapes of sim_hallway_satellite.py.

The simulation's "closed penetration" counts any contact a core makes once the case is closed, a core
simply lying on the back of the radar under its own spring included. A core is pinched only when two parts
on opposite sides leave it less room than its diameter. For every node of every core (the free part,
between the slot of the stop and its pad): the two nearest parts whose outward directions face each other
(u1 . u2 < -0.5); pinch = core diameter - (d1 + d2), counted when > 0.

usage: python pinch_hallway_satellite.py <scratch dir> <droite|gauche> <shapes json> [<shapes json> ...]
prints {run: {"pinch_mm": worst, "where": [core, parts, point]}}
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_hallway_satellite as B                                               # noqa: E402
import sim_hallway_satellite as SM                                                # noqa: E402


def pinch(su, P):
    """Worst pinch along one core (closed case): (mm, parts, point)."""
    X = np.asarray(P, float)[3:-2]                      # the free chain: past the jacket head, before the pad
    groups = [("body", [su.S_body]), ("radar", su.S_ld), ("plate", [su.S_lid]), ("wall", [su.S_wall])]
    D, U = [], []
    for name, Ss in groups:
        best_d = np.full(len(X), 1e3)
        best_u = np.zeros((len(X), 3))
        for S in Ss:
            d, u = S.query(X, reach=1.5)
            m = d < best_d
            best_d[m], best_u[m] = d[m], u[m]
        D.append(best_d)
        U.append(best_u)
    worst, at = 0.0, None
    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            face = np.einsum("ij,ij->i", U[i], U[j]) < -0.5
            gap = D[i] + D[j]
            p_ = np.where(face, 2 * B.R_CORE - gap, 0.0)
            k = int(np.argmax(p_))
            if p_[k] > worst:
                worst, at = float(p_[k]), (groups[i][0], groups[j][0], np.round(X[k], 2).tolist())
    return worst, at


if __name__ == "__main__":
    tmp, side = sys.argv[1], sys.argv[2]
    su = SM.Setup(side, tmp)
    out = {}
    for f in sys.argv[3:]:
        shapes = json.load(open(f))
        for run, sh in shapes.items():
            w, at = 0.0, None
            for k, P in sh["closed"].items():
                p_, a_ = pinch(su, P)
                if p_ > w:
                    w, at = p_, [k] + list(a_)
            out[run] = {"pinch_mm": round(w, 3), "where": at}
            print(side, run, out[run], flush=True)
    json.dump(out, open(os.path.join(tmp, f"pinch_{side}.json"), "w"), indent=1)
