"""Where does the slack of the satellite cores go? Elastic-wire simulation (rod.py), both versions.

For each slack value and each way the extra length may first bow (toward the open back, up, to either
side), the four cores (clamped where they leave the slot of the stop, clamped square into their pads) are
relaxed in the open body, radar in place. Then the wall plate comes on in small steps, each solve starting
from the previous shape. Reported per run: deepest core into a part or into another core at any step (a
core that cannot get out of the way is pinched), smallest bend radius, cores lying across a fin tip instead
of in their channel, how far a core sticks out past the back before closing.
Also: the slack the assembly needs (radar held fully behind the case, jacket already glued, cores reaching).

usage: python sim_hallway_satellite.py <scratch dir> <droite|gauche> [slack ...]            (arbitrary bows)
       python sim_hallway_satellite.py <scratch dir> <droite|gauche> above <slack ...>        (margin over the comb)
       python sim_hallway_satellite.py <scratch dir> <droite|gauche> below <slack ...>        (margin under the comb)
       python sim_hallway_satellite.py <scratch dir> <droite|gauche> seat <slack ...> [shape=plain,low,...] [open]
writes <scratch>/slack_sim_<side>.json and slack_shapes_<side>.json (closed shapes, for the guide pictures)
"""
import json
import os
import sys
import time

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_hallway_satellite as B                                               # noqa: E402
from rod import Surface, Chain, Wires, unit                                        # noqa: E402
from scene import path_len                                                         # noqa: E402
from wires import solids_to_meshes                                                 # noqa: E402

H = 0.3                  # segment length (mm)
START, END = 1.3, 0.6    # clamped: jacket end -> out of the slot of the stop; last length square into the hole
# local frame; "down": toward the wall and the bottom, into the notch of the plate under the fins (the
# place the guide asks for); the others: the slack left where it falls
DIRS = {"down": (0, -0.7, -0.7), "back": (0, -1, 0), "up": (0, 0, 1), "side_in": (1, 0, 0), "side_out": (-1, 0, 0)}
# with the exit comb: the cores are laid in their slots, the slack carried above the comb (in the channel)
# in one of these directions, or below it (between the stop and the comb, toward the wall)
COMB_DIRS = {"above_down": ((0, -0.7, -0.7), True), "above_back": ((0, -1, 0), True), "above_up": ((0, 0, 1), True),
             "above_in": ((1, 0, 0), True), "above_out": ((-1, 0, 0), True), "below": ((0, -1, -0.3), False)}
# the guide's way: the margin kept under the comb; LEFT mm of it left above the comb by mistake, bowed
# toward the plate, up or to either side (the worst a core can do in its channel)
LEFT = 0.5
BELOW_DIRS = {"below": ((0, -1, -0.3), False),
              "below+back": ((0, -1, -0.3), "split", (0, -1, 0)), "below+up": ((0, -1, -0.3), "split", (0, 0, 1)),
              "below+in": ((0, -1, -0.3), "split", (1, 0, 0)), "below+out": ((0, -1, -0.3), "split", (-1, 0, 0))}
# the guide's way since the 0.9 mm fin tips: each core pulled from above its slot, so that it runs straight
# under the comb, the margin above it in the channel (any of the five bows); and the mistake: LEFT mm of
# it left under the comb (bowed toward the wall and the floor, behind the bundle), the rest above
ABOVE_DIRS = {k: v for k, v in COMB_DIRS.items() if k != "below"}
ABOVE_DIRS.update({"above_up+below": ((0, 0, 1), "left_below", (0, -1, -0.3)),
                   "above_back+below": ((0, -1, 0), "left_below", (0, -1, -0.3))})
CLOSING = np.arange(10.0, -0.01, -0.25)


def at(P, s_):
    P = np.asarray(P, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return np.array([np.interp(s_, s, P[:, i]) for i in range(3)]), s


def bowed(P0, extra, d, section=None):
    """Middle of the exact core (between the clamped ends) lengthened by `extra` with a smooth bow along d,
    over `section` = (s0, s1) of its arc length only (default: all of it between the clamps)."""
    P0 = np.asarray(P0, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))])
    keep = (s >= START) & (s <= s[-1] - END)
    a, _ = at(P0, START)
    b, _ = at(P0, s[-1] - END)
    M = np.vstack([a, P0[keep], b])
    sm = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))]) + START
    s0, s1 = section if section else (START, s[-1] - END)
    u = np.clip((sm - s0) / max(s1 - s0, 1e-6), 0, 1)
    w = np.where((sm > s0) & (sm < s1), np.sin(np.pi * u) ** 2, 0.0)
    d = np.asarray(d, float)
    L0 = path_len(M)
    lo, hi = 0.0, 40.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if path_len(M + mid * w[:, None] * d) < L0 + extra else (lo, mid)
    return M + lo * w[:, None] * d


def comb_section(L, P0, above=True):
    """Arc-length span of the exact core above the exit comb (to the pad) or below it (from the stop)."""
    b, p = L.b, L.b.p
    P0 = np.asarray(P0, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))])
    lo = np.where(P0[:, 2] >= p.comb_z0 - 0.45)[0][0]          # where it turns up into its slot
    hi = np.where(P0[:, 2] >= p.comb_z1 + 0.55)[0][0]          # out of the top of the slot
    return (s[hi] + 0.3, s[-1] - END) if above else (START, s[lo] - 0.2)


def region(L, y0=-16.0):
    b = L.b
    lo = np.array(b.wpt((-b.Lo / 2 - 1.0, y0, -1.0)))
    hi = np.array(b.wpt((-9.0, 14.0, b.H + 1.0)))
    return np.minimum(lo, hi), np.maximum(lo, hi)


def out_of_channel(L, names, Xs):
    """Cores that leave their channel: nodes level with the fins, behind their tips (+0.6 mm), lying
    between another pair of fins than the one behind their own pad column. Returns {core: nodes}."""
    b, p = L.b, L.b.p
    z0, z1 = b.fin_info["z"]
    xs = np.sort(np.array(b.fin_info["x"]))
    dt = b.fin_info["tip_depth"]
    out = {}
    for k, X in zip(names, Xs):
        want = int(np.searchsorted(xs, L.ld.anchors[k][0]))
        y_tip = b.Db + (X[:, 2] - dt * b.s) * b.s / b.c - dt * b.c
        band = (X[:, 2] > z0) & (X[:, 2] < z1) & (X[:, 1] < y_tip + 0.6)
        ch = np.searchsorted(xs, X[:, 0])
        bad = int(np.sum(band & (ch != want)))
        if bad:
            out[k] = bad
    return out


class Setup:
    def __init__(self, side, tmp):
        self.L = L = B.Layout(side)
        lo, hi = region(L)
        mesh = lambda s_: solids_to_meshes([s_], tmp)[0]
        self.S_body = Surface(mesh(L.body), lo, hi, name="body")
        self.S_ld = [Surface(mesh(s_), lo, hi, name="radar") for k, (s_, c) in L.ld.solids.items()
                     if k in ("pcb", "parts", "socket")]
        self.S_lid = Surface(mesh(L.lid), lo, hi, name="plate")
        # the wall: closes the notch of the plate; comes in with the plate (the plate is fixed on it)
        wall = trimesh.creation.box(extents=(200, 10, 200))
        wall.apply_translation((0, -5.0, 0))
        self.S_wall = Surface(wall, lo, hi, name="wall")
        rt = B.final_routes(L, solids_to_meshes(L.obstacles(), tmp))
        self.names = list(rt)
        self.exact = {k: B.trim_path(v) for k, v in rt.items()}            # jacket end -> pad back face
        self.rt = rt

    def chains(self, slack, d, above=None, d2=None):
        """above: None, slack over the whole core; True / False: above / below the exit comb only;
        "split": all but LEFT mm below the comb (along d), LEFT mm above it (along d2);
        "left_below": LEFT mm below the comb (along d2), the rest above it (along d)."""
        L = self.L
        out = []
        for k in self.names:
            P0 = self.exact[k]
            x0, s = at(P0, START)
            pad = L.ld.anchors[k]
            if above == "left_below":
                P1 = bowed(P0, LEFT, d2, comb_section(L, P0, False))
                P1 = np.vstack([P0[0:1], P1, P0[-1:]])
                path = bowed(P1, slack - LEFT, d, comb_section(L, P1, True))
            elif above == "split":
                P1 = bowed(P0, slack - LEFT, d, comb_section(L, P0, False))
                P1 = np.vstack([P0[0:1], P1, P0[-1:]])
                path = bowed(P1, LEFT, d2, comb_section(L, P1, True))
            else:
                sec = None if above is None else comb_section(L, P0, above)
                path = bowed(P0, slack, d, sec)
            out.append(Chain(x0, L.ax, pad - L.n * END, L.n, path, H))
        return out

    def full(self, k, chain):
        """Whole core for drawing: in the jacket, through the slot, the chain, through the board."""
        L = self.L
        r_ = self.rt[k]
        head = [np.asarray(q) for q in r_[:3]]
        return head + list(chain.nodes()[1:]) + [L.ld.anchors[k], L.ld.anchors[k + "_front"] + L.n * 0.9]


def run(su, slacks, dirs=None):
    """dirs: {name: direction} (slack over the whole core) or {name: (direction, above)} (comb)."""
    L = su.L
    dirs = dirs or (COMB_DIRS if L.b.p.guides else DIRS)
    out, shapes = {}, {}
    for slack in slacks:
        for dn, spec in dirs.items():
            if not isinstance(spec[0], (tuple, list)):
                d, above, d2 = spec, None, None
            else:
                d, above, d2 = (list(spec) + [None])[:3]
            dw = np.array([d[0] * L.sx, d[1], d[2]])
            d2w = None if d2 is None else np.array([d2[0] * L.sx, d2[1], d2[2]])
            t0 = time.time()
            W = Wires(su.chains(slack, dw, above, d2w), B.R_CORE, [su.S_body] + su.S_ld)
            W.solve(600)
            pen_o, _, ww_o = W.penetration()
            back_out = max(0.0, float(-min(X[1:, 1].min() for X in W.nodes())))
            opened = {k: [list(map(float, q)) for q in su.full(k, c)] for k, c in zip(su.names, W.C)}
            worst, worst_at = close(su, W)
            pen, where, ww = W.penetration()
            rec = {"open_penetration_mm": round(max(pen_o, ww_o), 3), "past_back_before_closing_mm": round(back_out, 2),
                   "closing_worst_mm": round(worst, 3), "closing_worst_at": worst_at,
                   "closed_penetration_mm": round(max(pen, ww), 3), "closed_where": where,
                   "end_gap_mm": round(W.end_gap(), 3), "min_bend_radius_mm": round(min(W.min_radius()), 2),
                   "out_of_channel": out_of_channel(L, su.names, W.nodes()), "seconds": round(time.time() - t0, 1)}
            out[f"{slack:g}_{dn}"] = rec
            shapes[f"{slack:g}_{dn}"] = {"open": opened,
                                         "closed": {k: [list(map(float, q)) for q in su.full(k, c)]
                                                    for k, c in zip(su.names, W.C)}}
            print(L.side, slack, dn, rec, flush=True)
    return out, shapes


def assembly(su, slacks=(0, 1, 2, 3, 4, 5, 6, 7)):
    """Slack needed for the assembly: the jacket glued, the radar held entirely behind the back plane in
    front of its frame (then it goes straight in, and along its axis into the frame). Each core must reach
    its pad without stretching and without going through the radar or the body."""
    L = su.L
    b, n = L.b, L.n
    pre = -n * b.way_k
    ymax = max(s_.BoundingBox().ymax for k, (s_, c) in L.ld.solids.items() if k in ("pcb", "parts", "socket"))
    shift = pre + np.array([0, -(ymax + pre[1]) - 0.3, 0])
    ldp = L.ld.placed(B.Tr(*shift))
    lo, hi = region(L, y0=-30.0)
    surf = [su.S_body] + [Surface(solids_to_meshes([s_], TMP)[0], lo, hi, name="radar")
                          for k, (s_, c) in ldp.solids.items() if k in ("pcb", "parts", "socket")]
    res = {}
    for slack in slacks:
        chains = []
        ok = True
        for k in su.names:
            P0 = su.exact[k]
            x0, s = at(P0, START)
            Lc = path_len(P0) + slack - START - END
            xe = ldp.anchors[k] - n * END
            try:
                mid = B.bez3(x0, L.ax, xe, -n, Lc)
            except AssertionError:
                ok = False
                break
            chains.append(Chain(x0, L.ax, xe, n, mid, H))
        if not ok:
            res[f"{slack:g}"] = {"reach": False}
            print(L.side, "assembly", slack, res[f"{slack:g}"], flush=True)
            continue
        W = Wires(chains, B.R_CORE, surf)
        W.solve(1500)
        pen, where, ww = W.penetration()
        res[f"{slack:g}"] = {"end_gap_mm": round(W.end_gap(), 3), "penetration_mm": round(max(pen, ww), 3)}
        print(L.side, "assembly", slack, res[f"{slack:g}"], flush=True)
    return {"radar_shift": np.round(shift, 2).tolist(), "by_slack": res}


SHAPES = {"plain": (0, 0, 0), "low": (0, -0.8, -0.4), "high": (0, 0, 0.9), "inward": (0.7, 0, 0.3), "outward": (-0.7, 0, 0.3)}


def close(su, W, refine=4):
    """Wall plate (and the wall it is fixed on) coming on in small steps, each solve from the previous
    shape. A step that leaves a core in a part (> 0.05 mm, after a long solve) is redone from the shape
    before it in `refine` sub-steps: a core that was only slow to get out of the way then reads clean, a
    core that is really caught does not. Returns the worst penetration on the way and where."""
    worst, worst_at = 0.0, None
    W.surfaces = [su.S_body] + su.S_ld + [su.S_lid, su.S_wall]
    prev = CLOSING[0] + (CLOSING[0] - CLOSING[1])
    for D in CLOSING:
        keep = [c.V.copy() for c in W.C]
        su.S_lid.offset = su.S_wall.offset = np.array([0, -D, 0])
        W.solve(200)
        pen, where, ww = W.penetration()
        if max(pen, ww) > 0.05:                          # solver lag or a real pinch: give it time to tell
            W.solve(1500)
            pen, where, ww = W.penetration()
        if max(pen, ww) > 0.05 and refine:
            for c, V in zip(W.C, keep):
                c.V = V.copy()
            for Dk in np.linspace(prev, D, refine + 1)[1:]:
                su.S_lid.offset = su.S_wall.offset = np.array([0, -Dk, 0])
                W.solve(400)
                pk, wk, wwk = W.penetration()
                if max(pk, wwk) > 0.05:
                    W.solve(1500)
                    pk, wk, wwk = W.penetration()
                if max(pk, wwk) > worst:
                    worst, worst_at = max(pk, wwk), {"plate_mm": round(float(Dk), 3), "where": wk, "core_core": wwk,
                                                     "refined": True}
        elif max(pen, ww) > worst:
            worst, worst_at = max(pen, ww), {"plate_mm": round(float(D), 2), "where": where, "core_core": ww}
        prev = D
    su.S_lid.offset = su.S_wall.offset = np.zeros(3)
    W.solve(800)
    return worst, worst_at


def seat_process(su, slacks, shapes=tuple(SHAPES), back=2.6, steps=14, closing=True):
    """The assembly as the guide does it: radar already in its frame, the cores pre-bent to their exact
    shape plus the slack; the jacket held just behind the back plane (`back` mm toward the wall: clear of
    it) is pressed into its seat in small steps, its cores following; the slack goes where it goes. Then
    the plate and the wall close (unless `closing` is False: with the exit comb the cores are laid in its
    slots by hand before closing, see run()). `shapes`: how the pre-bent cores first carry their slack."""
    L = su.L
    n = L.n
    out, keep = {}, {}
    for slack in slacks:
        for sh in shapes:
            v = np.array(SHAPES[sh], float)
            v[0] *= L.sx
            t0 = time.time()
            chains, x0s = [], []
            try:
                for k in su.names:
                    P0 = su.exact[k]
                    x0, _ = at(P0, START)
                    xe = L.ld.anchors[k] - n * END
                    Lc = path_len(P0) + slack - START - END
                    xb = x0 + np.array([0, -back, 0])
                    mid = B.bez3(xb, unit(L.ax + v), xe, -n, Lc)
                    chains.append(Chain(xb, L.ax, xe, n, mid, H))
                    x0s.append(x0)
            except AssertionError:
                out[f"{slack:g}_{sh}"] = {"reach": False}
                print(L.side, "seat", slack, sh, out[f"{slack:g}_{sh}"], flush=True)
                continue
            W = Wires(chains, B.R_CORE, [su.S_body] + su.S_ld)
            W.solve(600)
            for t in np.linspace(1.0, 0.0, steps)[1:]:
                for c, x0 in zip(W.C, x0s):
                    c.x0 = x0 + np.array([0, -back * t, 0])
                W.solve(150)
            W.solve(800)
            pen_s, where_s, ww_s = W.penetration()
            gap_s = W.end_gap()
            back_out = max(0.0, float(-min(X[1:, 1].min() for X in W.nodes())))
            seated = {k: [list(map(float, q)) for q in su.full(k, c)] for k, c in zip(su.names, W.C)}
            if not closing:
                rec = {"seated_penetration_mm": round(max(pen_s, ww_s), 3), "seated_where": where_s,
                       "seated_end_gap_mm": round(gap_s, 3), "past_back_before_closing_mm": round(back_out, 2),
                       "seconds": round(time.time() - t0, 1)}
                out[f"{slack:g}_{sh}"] = rec
                keep[f"{slack:g}_{sh}"] = {"seated": seated}
                print(L.side, "seat", slack, sh, rec, flush=True)
                continue
            worst, worst_at = close(su, W)
            pen, where, ww = W.penetration()
            rec = {"seated_penetration_mm": round(max(pen_s, ww_s), 3), "seated_where": where_s,
                   "seated_end_gap_mm": round(gap_s, 3), "past_back_before_closing_mm": round(back_out, 2),
                   "closing_worst_mm": round(worst, 3), "closing_worst_at": worst_at,
                   "closed_penetration_mm": round(max(pen, ww), 3), "closed_where": where,
                   "end_gap_mm": round(W.end_gap(), 3), "min_bend_radius_mm": round(min(W.min_radius()), 2),
                   "out_of_channel": out_of_channel(L, su.names, W.nodes()), "seconds": round(time.time() - t0, 1)}
            out[f"{slack:g}_{sh}"] = rec
            keep[f"{slack:g}_{sh}"] = {"seated": seated,
                                       "closed": {k: [list(map(float, q)) for q in su.full(k, c)]
                                                  for k, c in zip(su.names, W.C)}}
            print(L.side, "seat", slack, sh, rec, flush=True)
    return out, keep


if __name__ == "__main__":
    TMP = sys.argv[1]
    side = sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] in ("seat", "below", "above") else "bows"
    args = sys.argv[4:] if mode != "bows" else sys.argv[3:]
    os.makedirs(TMP, exist_ok=True)
    su = Setup(side, TMP)
    if mode == "seat":
        # usage: ... <side> seat <slack> [<slack> ...] [shape=plain,low,...] [open]
        shapes = tuple(SHAPES)
        sl = []
        for a in args:
            if a.startswith("shape="):
                shapes = tuple(a[6:].split(","))
            elif a != "open":
                sl.append(float(a))
        r_, s_ = seat_process(su, sl or [2.0, 3.0], shapes, closing="open" not in args)
        tag = "_".join(f"{x:g}" for x in sl)
        json.dump({"exact_mm": {k: round(path_len(v), 2) for k, v in su.exact.items()}, "runs": r_},
                  open(os.path.join(TMP, f"seat_sim_{side}_{tag}.json"), "w"), indent=1)
        json.dump(s_, open(os.path.join(TMP, f"seat_shapes_{side}_{tag}.json"), "w"))
    elif mode in ("below", "above"):
        # usage: ... <side> below|above <slack> [<slack> ...]
        slacks = [float(a) for a in args] or [2.0, 3.0, 4.0]
        r_, s_ = run(su, slacks, BELOW_DIRS if mode == "below" else ABOVE_DIRS)
        tag = "_".join(f"{x:g}" for x in slacks)
        json.dump({"exact_mm": {k: round(path_len(v), 2) for k, v in su.exact.items()}, "runs": r_},
                  open(os.path.join(TMP, f"{mode}_sim_{side}_{tag}.json"), "w"), indent=1)
        json.dump(s_, open(os.path.join(TMP, f"{mode}_shapes_{side}_{tag}.json"), "w"))
    else:
        slacks = [float(a) for a in args] or [3.0, 5.0]
        r_, s_ = run(su, slacks)
        rep = {"exact_mm": {k: round(path_len(v), 2) for k, v in su.exact.items()}, "runs": r_}
        json.dump(rep, open(os.path.join(TMP, f"slack_sim_{side}.json"), "w"), indent=1)
        json.dump(s_, open(os.path.join(TMP, f"slack_shapes_{side}.json"), "w"))
