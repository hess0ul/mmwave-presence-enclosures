"""Bedroom corner satellite: HLK-LD2410C alone, in the top corner of a room (two walls + ceiling),
wired to an ESP elsewhere with a 4-wire 2.5 mm cable.

Shape: the corner of the room cut by the radar face (a tetrahedron), its three tips cut off.
  - the radar axis follows the room diagonal and points `tilt` degrees below the horizontal
    (35.26: the three edges along the walls / ceiling are the same length);
  - ceiling plate (lid): the top 2 mm slice, against both walls, screwed or taped to the ceiling;
  - body: the radome face + the two faces against the walls, open at the top. It slides up
    along the walls onto the plate and clicks on two skirts of the plate;
  - the cable runs in the corner of the room: along the left or right wall / ceiling edge, or
    down the vertical corner. Where it enters, the case has a channel along that edge, open toward
    the room corner and set `cable_inset` in from both faces: paint rounds the corners of a room,
    so the cable lies a little off them, and the case still sits flat. The case slides over it; the
    jacket butts against a web inside;
  - the two edges against the ceiling are rounded (`ceil_round`): the case clears the paint fillet
    between the ceiling and each wall. Next to the ceiling the round turns into a 45° flat, tangent to
    it: the ceiling plate is printed ceiling face down, and a plain round would hang flat over the bed.

Frames
  World: corner of the room at the origin, ceiling z = 0 (room below, z < 0).
         Wall y = 0 holds the +X edge, wall x = 0 the +Y edge. Seen from the room, facing the
         corner, +X runs to the LEFT along the ceiling and +Y to the RIGHT.
  Face:  origin M on the outer radome face, top edge, symmetry plane. Local x = right along the
         face (u), local y = out of the face (n), local z = down along the face. A depth d behind
         the outer face is local y = -d.
"""
import json
import math
from dataclasses import dataclass

import cadquery as cq
from OCP.gp import gp_Trsf

V = cq.Vector
BIG = 400.0


@dataclass
class PCo:
    name: str = "satellite-coin"
    cable: str = "gauche"         # gauche | droite | bas
    tilt: float = 35.26           # radar axis below the horizontal, deg
    wall: float = 1.6             # faces against the room walls
    end: float = 1.6              # end walls where the tips are cut
    front: float = 1.9            # radar face; the LD2410C rests on it
    skin: float = 0.8             # radome
    open_window: bool = False
    lid: float = 2.0              # ceiling plate
    clr: float = 0.15
    clr_len: float = 0.3          # LD2410C pocket along its 22 mm (0.15 in the first print: tight)
    margin: float = 0.25          # module to the inner walls
    ceil_round: float = 3.0       # radius on the two edges against the ceiling (paint fillet in the room),
                                  # with a 45° flat next to the ceiling (prints on the plate)
    vert_round: float = 0.0       # same on the vertical edge between the walls (0: sharp, no flat)

    # HLK-LD2410C, landscape on the face: 22 across, 16 along the slope
    ld_l: float = 22.0
    ld_h: float = 16.0
    ld_pcb: float = 1.0
    ld_back_parts: float = 1.6
    ld_frame: float = 1.0
    wire_back: float = 1.5        # header removed: wires + solder on the back of the pads
    hdr_x: tuple = (-6.4, 6.4)    # pad row along a long edge
    hdr_w: float = 2.6

    # 4-wire cable
    cable_d: float = 2.5
    cable_inset: float = 0.6      # channel set in from the faces: the jacket stays inside the case outline
    entry_clr: float = 0.2        # end wall hole radius = r + this (the first print pinched it: r - 0.2)
    notch: float = 2.7            # relief past the web, from the faces (+ cable_inset)
    jacket_in: float = 5.0        # jacket length kept inside, past the end wall
    core_relief: float = 3.0      # past the stop web: room for the cores to bend
    seat_clr: float = 0.15        # round seat around the jacket (radius r + seat_clr)
    stop_t: float = 1.2           # web at the end of the seat; the jacket butts against it
    core_slot: float = 1.9        # slot in the web: the 4 cores only (UL2464 30 AWG bundle ~1.6)
    seat_wall: float = 1.2        # plastic around the seat on the cavity side
    core_gap: float = 6.0         # plate skirt removed this far past the relief: the cores cross there

    # wire guides: the 4 cores are laid in after the radar is in its frame
    guides: bool = True
    comb_slot: float = 0.75       # exit comb (left / right): one core (0.65 over insulation) per slot
    comb_pitch: float = 1.55      # slot to slot (0.8 teeth)
    comb_first: float = 1.5       # first slot this far from the web, along the cable
    comb_y: float = 2.7           # comb this far past the wall's inner face (room for the fan)
    comb_t: float = 1.4           # comb thickness along the cores
    comb_depth: float = 1.9       # slots: from the plate down to their floor
    comb_base: float = 0.8        # under the slot floors
    comb_lead: float = 0.3        # chamfer at the slot mouths
    fin_w: float = 1.2            # pad comb (left / right): fins under the ceiling plate, across the pad row
    fin_len: float = 2.2          # along the core rising from its pad
    fin_h: float = 2.4            # below the plate, at most
    fin_gap: float = 1.6          # fin tips to the radar's back (clear of the wire stubs: wire_back)
    rail_slot: float = 0.9        # pad comb (down): slots in a wall on the bottom rail of the frame
    rail_t: float = 1.6           # wall thickness along the slope
    rail_h: float = 5.5           # wall height above the frame rail
    rail_floor: float = 0.6       # slot floors above the frame rail

    # snap skirts of the ceiling plate
    skirt_h: float = 3.0
    skirt_t: float = 1.2
    snap_gap: float = 0.10        # skirt to the wall's inner face (0.12 in the first print: too loose)
    snap_h: float = 0.36          # ridge height into the 0.4 mm groove (0.30 in the first print)

    screws_xy: tuple = ((6.0, 20.0), (20.0, 6.0))


class BoxCoin:
    def __init__(self, p: PCo):
        assert p.cable in ("gauche", "droite", "bas")
        self.p = p
        E = math.radians(p.tilt)
        self.sE, self.cE = math.sin(E), math.cos(E)
        q = 1 / math.sqrt(2)
        self.q = q
        self.n = V(self.cE * q, self.cE * q, -self.sE)        # out of the radar face
        self.u = V(-q, q, 0)                                   # right along the face
        self.w = self.u.cross(self.n)                          # down along the face
        assert self.w.z < 0
        # header toward the cable: up for the ceiling edges, down for the vertical corner
        self.hdr_up = p.cable != "bas"

        # top margin along the slope: the frame back must stay under the ceiling plate
        frame_back = p.front + p.ld_pcb + 0.5
        self.m = (p.lid + 0.3 + frame_back * self.sE) / self.cE
        # board-relative extents (a across, b down the slope from the frame's top, depth)
        fa = p.ld_l / 2 + p.clr_len + p.ld_frame
        self.cable_c = p.cable_d / 2 + p.cable_inset           # jacket axis from the faces it runs along
        fb = p.ld_h + 2 * (p.clr + p.ld_frame)
        self.fa, self.fb = fa, fb
        self.b_top = self.m                                    # frame top along the slope
        self.b_board = self.m + p.clr + p.ld_frame             # board top edge
        pts = []                                               # (a, b, depth) points that must fit
        for a in (-fa, fa):
            for b in (self.m, self.m + fb):
                for dd in (p.front - 0.1, frame_back):
                    pts.append((a, b, dd))
        bb0, bb1 = self.b_board + 0.6, self.b_board + p.ld_h - 0.6
        for a in (-p.ld_l / 2 + 0.6, p.ld_l / 2 - 0.6):
            for b in (bb0, bb1):
                pts.append((a, b, p.front + p.ld_pcb + p.ld_back_parts))
        hb = (self.b_board, self.b_board + p.hdr_w) if self.hdr_up else \
            (self.b_board + p.ld_h - p.hdr_w, self.b_board + p.ld_h)
        for a in p.hdr_x:
            for b in hb:
                pts.append((a, b, p.front + p.ld_pcb + p.wire_back))
        self.fit_pts = pts
        # distance of the face plane from the corner: every point at least wall + margin from both walls
        need = max(abs(a) * q + b * self.sE * q + dd * self.cE * q for a, b, dd in pts)
        self.h0 = p.wall + p.margin + need                    # M.x = M.y
        self.d = round(2 * self.h0 * self.cE * q, 3)          # n . M
        self.M = V(self.h0, self.h0, 0.0)
        # where the tips are cut: past the module + clearance + end wall
        xs = [self.local_to_world(-a if False else a, -dd, b) for a, b, dd in pts]
        self.xa = round(max(max(v.x, v.y) for v in xs) + 0.4 + p.end, 2)
        self.zc = round(max(-v.z for v in xs) + 0.4 + p.end, 2)
        # full tetrahedron legs (for the report)
        self.leg_h = self.d / (self.cE * q)
        self.leg_v = self.d / self.sE
        # sanity: the jacket end inside fits in the cavity corner
        self.check_tips()

    # ------------------------------------------------------------ frames
    def trsf(self):
        t = gp_Trsf()
        u, n, w, M = self.u, self.n, self.w, self.M
        t.SetValues(u.x, n.x, w.x, M.x, u.y, n.y, w.y, M.y, u.z, n.z, w.z, M.z)
        return cq.Location(t)

    def F(self, s):
        return s.moved(self.trsf())

    def local_to_world(self, x, y, z):
        return self.M + self.u * x + self.n * y + self.w * z

    def lbox(self, a0, a1, d0, d1, b0, b1):
        """Box in the face frame: a across (right +), d depth behind the outer face, b down the slope."""
        return self.F(cq.Solid.makeBox(a1 - a0, d1 - d0, b1 - b0, V(a0, -d1, b0)))

    def box(self, x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

    def beyond(self, dist):
        """Half-space in front of the plane parallel to the face, `dist` behind the outer face."""
        return self.F(cq.Solid.makeBox(4 * BIG, BIG, 4 * BIG, V(-2 * BIG, -dist, -2 * BIG)))

    def check_tips(self):
        p = self.p
        # cavity corner at the end wall must hold the notch: front plane clear of the notch corner
        x_in = self.xa - p.end
        k = self.d - p.front - self.n.x * x_in
        cn = p.notch + p.cable_inset
        assert self.n.y * cn - self.n.z * cn <= k - 0.5, ("tip too small for the cable", k)

    # ------------------------------------------------------------ build
    def build(self):
        p = self.p
        xa, zc, L = self.xa, self.zc, p.lid
        outer = self.box(0, xa, 0, xa, -zc, 0).cut(self.beyond(0.0))
        # rounded edges against the room's painted corners. Along the ceiling (u: off the wall, v: below the
        # ceiling) the round of radius R is replaced, from the ceiling down to its 45° point vt, by its
        # tangent u + v = u0: the plate prints ceiling face down, the round would start flat over the bed
        def prism(pts, d):
            f = cq.Face.makeFromWires(cq.Wire.makePolygon([V(*q) for q in pts], close=True))
            return cq.Solid.extrudeLinear(f, d)
        R = p.ceil_round
        if R > 0:
            u0, vt = R * (2 - math.sqrt(2)), R * (1 - 1 / math.sqrt(2))
            # wall y = 0 (edge along X)
            outer = outer.cut(prism([(-1, -1, 1), (-1, u0 + 1, 1), (-1, -1, -u0 - 1)], V(xa + 2, 0, 0)))
            outer = outer.cut(self.box(-1, xa + 1, -1, R, -R, -vt)
                              .cut(cq.Solid.makeCylinder(R, xa + 4, V(-2, R, -R), V(1, 0, 0))))
            # wall x = 0 (edge along Y)
            outer = outer.cut(prism([(-1, -1, 1), (u0 + 1, -1, 1), (-1, -1, -u0 - 1)], V(0, xa + 2, 0)))
            outer = outer.cut(self.box(-1, R, -1, xa + 1, -R, -vt)
                              .cut(cq.Solid.makeCylinder(R, xa + 4, V(R, -2, -R), V(0, 1, 0))))
        if p.vert_round > 0:
            Rv = p.vert_round
            outer = outer.cut(self.box(-1, Rv, -1, Rv, -zc - 1, 1)
                              .cut(cq.Solid.makeCylinder(Rv, zc + 4, V(Rv, Rv, -zc - 2), V(0, 0, 1))))
        self.outer_solid = outer
        cavity = self.box(p.wall, xa - p.end, p.wall, xa - p.end, -zc + p.end, 5.0).cut(self.beyond(p.front))
        top = self.box(-1, xa + 1, -1, xa + 1, -L, 1)                  # ceiling plate slice
        body = outer.cut(top).cut(cavity)

        # radome window over the antennas + strips for header pin tails on both long edges
        hl, hh = p.ld_l / 2, p.ld_h / 2
        bc = self.b_board + hh                                           # board centre along the slope
        c0 = -1.0 if p.open_window else p.skin
        win = self.lbox(-hl + 0.4, hl - 0.4, c0, p.front + 0.01, bc - hh + 0.3, bc + hh - 0.3)
        for sgn in (1, -1):
            b0, b1 = sorted((bc + sgn * (hh + p.clr), bc + sgn * 5.0))
            win = win.fuse(self.lbox(-6.9, 6.9, c0, p.front + 0.01, b0, b1))
        body = body.cut(win)

        # pry slot in the radar face at the joint with the plate (middle of the top edge)
        bj = L / self.cE                                                 # joint on the outer face
        body = body.cut(self.lbox(-2.0, 2.0, -1.0, 1.0, 0.0, bj + 0.9))

        # snap grooves in the inner faces of the two wall faces, just under the plate
        g_hi, g_lo, gd = -L - 0.6, -L - 2.6, 0.4
        assert p.snap_h < gd and p.snap_gap < p.snap_h
        s0, s1 = 3.5, xa - p.end - 1.0
        self.skirt_x = (s0, s1)
        body = body.cut(self.box(s0, s1, p.wall - gd, p.wall + 0.01, g_lo, g_hi))      # wall y = 0
        body = body.cut(self.box(p.wall - gd, p.wall + 0.01, s0, s1, g_lo, g_hi))      # wall x = 0

        feats = []
        # LD2410C pocket: frame, crush ribs on the long sides, lips at the +a short end
        pa, pb = hl + p.clr_len, hh + p.clr
        ld_back = p.front + p.ld_pcb
        topd = ld_back + 0.5
        frame = self.lbox(-pa - p.ld_frame, pa + p.ld_frame, p.front - 0.1, topd,
                          bc - pb - p.ld_frame, bc + pb + p.ld_frame) \
            .cut(self.lbox(-pa, pa, p.front - 0.2, topd + 1, bc - pb, bc + pb))
        feats.append(frame)
        for ac in (-6.0, 0.0, 6.0):
            for sgn in (1, -1):
                b0, b1 = sorted((bc + sgn * (pb - 0.12), bc + sgn * (pb + 0.1)))
                feats.append(self.lbox(ac - 0.4, ac + 0.4, p.front - 0.1, topd, b0, b1))
        for sgn in (1, -1):
            b0, b1 = sorted((bc + sgn * 2.0, bc + sgn * (pb + p.ld_frame)))
            feats.append(self.lbox(hl - 0.55, pa + p.ld_frame, ld_back + 0.1, ld_back + 1.0, b0, b1))
        inner = outer.cut(top).cut(win)
        for f in feats:
            body = body.fuse(f.intersect(inner))

        # ------------------------------------------------ ceiling plate
        lid = outer.intersect(self.box(-1, xa + 1, -1, xa + 1, -L, 1))
        ys = p.wall + p.snap_gap                                        # skirt outer face
        sh = p.snap_h
        prof = [(-L - 0.7, 0.0), (-L - 0.7 - sh, sh), (-L - 2.5 + sh, sh), (-L - 2.5, 0.0)]
        for wall_axis in ("y", "x"):
            sk = self.box(s0 + 0.3, s1 - 0.3, ys, ys + p.skirt_t, -L - p.skirt_h, -L + 0.01)
            ridge = cq.Workplane("YZ").polyline([(ys - dz, z) for z, dz in prof]).close() \
                .extrude(s1 - s0 - 4.0).val().translate(V(s0 + 2.0, 0, 0))
            part = sk.fuse(ridge)
            if wall_axis == "x":                                       # skirt along wall x = 0
                part = part.mirror(V(1, -1, 0))
            lid = lid.fuse(part)
        self.body, self.lid = body.clean(), lid.clean()
        self.inner = inner
        self.cut_cable()
        if p.guides:
            self.wire_guides()
        self.lid = self.lid.cut(self.screw_holes()).clean()
        return self.body, self.lid

    # ------------------------------------------------------------ wire guides
    PADS = ("TX", "RX", "OUT", "GND", "VCC")
    USED = ("TX", "RX", "GND", "VCC")

    def pads(self):
        """Pad centres of the LD2410C in the face frame: name -> (a, b). Back face at depth
        front + ld_pcb. Model: pads at x = -5.03 + 2.54 k, 1.46 mm from the board edge."""
        p = self.p
        out = {}
        for k, nm in enumerate(self.PADS):
            x = -5.03 + 2.54 * k
            if self.hdr_up:
                out[nm] = (x, self.b_board + 1.46)
            else:
                out[nm] = (-x, self.b_board + p.ld_h - 1.46)
        return out

    def slot_cut(self, x, s, y0, y1, z_floor, z_top, lead):
        """Slot through a comb along y, open toward +z, with a chamfered mouth (world, left variant)."""
        h = s / 2
        pts = [(x - h, z_floor), (x + h, z_floor), (x + h, z_top - lead), (x + h + lead, z_top + 0.01),
               (x - h - lead, z_top + 0.01), (x - h, z_top - lead)]
        wire = cq.Wire.makePolygon([V(a, y0, c) for a, c in pts], close=True)
        return cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire), V(0, y1 - y0, 0))

    def wire_guides(self):
        """Left / right:
          - exit comb on the body: a bar under the plate, past the seat, held by the end wall, with one
            slot per core in pad order (TX next to the stop for the left exit). The cores are pushed
            into the slots from the open top; the plate closes them;
          - pad comb on the ceiling plate: fins hanging between the cores where they rise from their
            pads (on the body they would stand in the way of the radar going into its frame).
        Down: one comb, a wall on the bottom rail of the frame with a slot in front of each pad: the
        cores come from the stop below it, drop into their slot and bend into their pad."""
        p = self.p
        L = p.lid
        pads = self.pads()
        if p.cable in ("gauche", "droite"):
            s = self.seat
            x_wall = self.xa - p.end
            x0 = s["xw"] - p.comb_first
            xs = [x0 - i * p.comb_pitch for i in range(4)]
            y0 = p.wall + p.comb_y
            y1 = y0 + p.comb_t
            z_floor = -L - p.comb_depth
            z_bot = z_floor - p.comb_base
            bar = self.box(xs[-1] - p.comb_slot / 2 - 1.0, x_wall + 0.01, y0, y1, z_bot, -L)
            for x in xs:
                bar = bar.cut(self.slot_cut(x, p.comb_slot, y0 - 0.01, y1 + 0.01, z_floor, -L, p.comb_lead))
            if p.cable == "droite":
                bar = bar.mirror(V(1, -1, 0))
            self.body = self.body.fuse(bar.intersect(self.inner)).clean()
            self.comb = dict(x=xs, y=(y0, y1), z_floor=z_floor)
            # fins under the plate, in the gaps of the pad row (one wide fin over the unused OUT pad)
            q = self.q
            d_back = p.front + p.ld_pcb
            a_pad = sorted(a for a, _ in pads.values())
            b_pad = next(iter(pads.values()))[1]
            c = self.local_to_world(0, -d_back, b_pad)
            s_pad = (c.x + c.y) * q
            gaps = [(a_pad[0] - 2.54, a_pad[0])] + list(zip(a_pad[:-1], a_pad[1:])) + [(a_pad[-1], a_pad[-1] + 2.54)]
            spans = []
            for lo, hi in gaps:
                m = (lo + hi) / 2
                spans.append((m - p.fin_w / 2, m + p.fin_w / 2))
            # merge the two fins around OUT into one
            i_out = a_pad.index(min(a_pad, key=abs))
            spans = spans[:i_out] + [(spans[i_out][0], spans[i_out + 1][1])] + spans[i_out + 2:]
            fins = []
            for a0, a1 in spans:
                corners = [(a0, s_pad - p.fin_len), (a1, s_pad - p.fin_len), (a1, s_pad - 0.4), (a0, s_pad - 0.4)]
                xy = [(-q * a + q * s_, q * a + q * s_) for a, s_ in corners]
                wire = cq.Wire.makePolygon([V(x, y, -L - p.fin_h) for x, y in xy], close=True)
                fins.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire), V(0, 0, p.fin_h + 0.01)))
            fin = fins[0].fuse(*fins[1:])
            fin = fin.cut(self.beyond(d_back + p.fin_gap))          # tips parallel to the radar's back
            self.lid = self.lid.fuse(fin).clean()
            self.fins = dict(a=spans, s=(s_pad - p.fin_len, s_pad - 0.4))
        else:
            hl, hh = p.ld_l / 2, p.ld_h / 2
            bc = self.b_board + hh
            pb = hh + p.clr
            topd = p.front + p.ld_pcb + 0.5
            b0, b1 = bc + pb, bc + pb + p.rail_t
            a_pad = sorted(a for nm, (a, _) in pads.items() if nm in self.USED)
            a0, a1 = a_pad[0] - p.rail_slot / 2 - 1.1, a_pad[-1] + p.rail_slot / 2 + 1.1
            d_top = topd + p.rail_h
            d_floor = topd + p.rail_floor
            wall = self.lbox(a0, a1, p.front - 0.1, d_top, b0, b1)
            for a in a_pad:
                h = p.rail_slot / 2
                ld = p.comb_lead
                prof = [(a - h, d_floor), (a + h, d_floor), (a + h, d_top - ld), (a + h + ld, d_top + 0.01),
                        (a - h - ld, d_top + 0.01), (a - h, d_top - ld)]
                # face frame: local x = a, local y = -d, local z = b
                wire = cq.Wire.makePolygon([V(x_, -d_, b0 - 0.01) for x_, d_ in prof], close=True)
                cut = cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire), V(0, 0, p.rail_t + 0.02))
                wall = wall.cut(self.F(cut))
            self.body = self.body.fuse(wall.intersect(self.inner)).clean()
            self.comb = dict(a=a_pad, b=(b0, b1), d_floor=d_floor, d_top=d_top)

    def cut_cable(self):
        """Cable seat where the cable enters, along the room's corner edge, its axis cable_c in from both
        faces (cable_inset past the jacket radius: a painted corner holds the cable a little off it):
        - end wall: a hole r + entry_clr, open toward the room corner: the case slides over the jacket;
        - cradle: jacket_in of round seat (r + seat_clr) hugging the jacket from the cavity side, the
          room corner closing it on the other side;
        - stop: a web stop_t thick at the end of the seat, with a slot for the cores only; the jacket
          butts against it, so it always ends at the same place;
        - core_relief past the web: room for the cores to bend.
        Left / right: the seat sits in the plate's slice (the cable lies against the ceiling), so the
        body grows a tooth up to the ceiling there and the plate gets a pocket for it."""
        p = self.p
        r = p.cable_d / 2
        c = self.cable_c
        rh, rc, rs = r + p.entry_clr, r + p.seat_clr, p.core_slot / 2
        cn, tw = p.notch + p.cable_inset, p.seat_wall
        xa, zc = self.xa, self.zc
        cyl = lambda rad, a, b, c, d: cq.Solid.makeCylinder(rad, b - a, V(*c(a)), V(*d))
        if p.cable in ("gauche", "droite"):
            x_in = xa - p.end
            xj = x_in - p.jacket_in                      # jacket end, against the web
            xw = xj - p.stop_t
            x_rel = xw - p.core_relief
            at = lambda x: (x, c, -c)
            quad = lambda a, b: self.box(a, b, -1, c, -c, 1)          # corner side of the axis
            ty = c + rc + tw
            tooth = self.box(xw, xa, 0, ty, -p.lid - 0.01, 0).intersect(self.outer_solid)
            cut = cyl(rh, x_in - 0.01, xa + 1, at, (1, 0, 0)).fuse(quad(x_in - 0.01, xa + 1))          # end wall
            cut = cut.fuse(cyl(rc, xj, x_in + 0.01, at, (1, 0, 0))).fuse(quad(xj, x_in + 0.01))        # seat
            cut = cut.fuse(cyl(rs, xw - 0.01, xj + 0.01, at, (1, 0, 0))).fuse(quad(xw - 0.01, xj + 0.01))  # web slot
            cut = cut.fuse(self.box(x_rel, xw + 0.01, -1, cn, -cn, 1))                                # relief
            pocket = self.box(xw - p.clr, xa + 1, -1, ty + p.clr, -p.lid - 0.1, 1)
            lid_only = self.box(x_rel - p.core_gap, xa + 1, p.wall - 0.5, p.wall + p.skirt_t + 0.5,
                                -p.lid - p.skirt_h - 0.1, -p.lid - 0.01)
            # snap groove on that wall stops before the seat (the plate's skirt is cut there anyway)
            fill = self.box(xw - 1.0, self.skirt_x[1] + 0.01, p.wall - 0.41, p.wall + 0.01, -p.lid - 2.61, -p.lid - 0.59)
            if p.cable == "droite":
                m = lambda s_: s_.mirror(V(1, -1, 0))
                tooth, cut, pocket, lid_only, fill = m(tooth), m(cut), m(pocket), m(lid_only), m(fill)
            self.body = self.body.fuse(tooth).fuse(fill)
            self.lid = self.lid.cut(lid_only).cut(pocket)
            self.seat = dict(x_in=x_in, xj=xj, xw=xw)
        else:
            z_in = -zc + p.end
            zj = z_in + p.jacket_in
            zw = zj + p.stop_t
            at = lambda z: (c, c, z)
            quad = lambda a, b: self.box(-1, c, -1, c, a, b)
            pw = c + rc + tw
            post = self.box(0, pw, 0, pw, z_in - 0.01, zw).intersect(self.outer_solid)
            cut = cyl(rh, -zc - 1, z_in + 0.01, at, (0, 0, 1)).fuse(quad(-zc - 1, z_in + 0.01))       # end wall
            cut = cut.fuse(cyl(rc, z_in, zj, at, (0, 0, 1))).fuse(quad(z_in, zj))                      # seat
            cut = cut.fuse(cyl(rs, zj - 0.01, zw + 0.01, at, (0, 0, 1))).fuse(quad(zj - 0.01, zw + 0.01))  # web slot
            cut = cut.fuse(self.box(-1, cn, -1, cn, zw, zw + p.core_relief))                         # relief
            self.body = self.body.fuse(post)
            self.seat = dict(z_in=z_in, zj=zj, zw=zw)
        self.body = self.body.cut(cut).clean()
        self.lid = self.lid.cut(cut).clean()

    def screw_holes(self):
        p = self.p
        hs = []
        for x, y in p.screws_xy:
            hs.append(cq.Solid.makeCylinder(1.7, p.lid + 2, V(x, y, -p.lid - 1), V(0, 0, 1)))
            hs.append(cq.Solid.makeCone(3.4, 1.7, 1.7, V(x, y, -p.lid - 0.01), V(0, 0, 1)))
        return hs[0].fuse(*hs[1:])

    # ------------------------------------------------------------ modules
    def ld_board(self):
        p = self.p
        hl = p.ld_l / 2
        return self.lbox(-hl, hl, p.front, p.front + p.ld_pcb, self.b_board, self.b_board + p.ld_h)

    def ld_module(self, ld_step=None, header=False):
        p = self.p
        if not ld_step:
            return self.ld_board()
        ld = cq.importers.importStep(ld_step).val()
        keep = cq.Solid.makeBox(40, p.ld_pcb + 3.5 + 0.6, 40, V(-20, 3.49 - p.ld_pcb - 3.5, -20))
        ld = ld.intersect(keep)
        # model: x along 22, y thickness (antenna face +3.49), z along 16 (header at -z).
        # local z points down the slope: header up = model as is; header down = turned about y
        if not self.hdr_up:
            ld = ld.rotate(V(0, 0, 0), V(0, 1, 0), 180)
        ld = ld.translate(V(0, -(p.front + 3.49), self.b_board + p.ld_h / 2))
        ld = self.F(ld)
        if not header:                      # the header is desoldered (guide step 3): drop it from the model
            back = p.front + p.ld_pcb
            hb = (self.b_board - 0.2, self.b_board + 3.0) if self.hdr_up else \
                (self.b_board + p.ld_h - 3.0, self.b_board + p.ld_h + 0.2)
            ld = ld.cut(self.lbox(-7.0, 7.0, back + 0.02, back + 8.0, *hb))
        return ld

    def envelopes(self):
        p = self.p
        hl = p.ld_l / 2
        ld_back = p.front + p.ld_pcb
        hb = (self.b_board, self.b_board + p.hdr_w) if self.hdr_up else \
            (self.b_board + p.ld_h - p.hdr_w, self.b_board + p.ld_h)
        return {
            "ld_back": self.lbox(-hl + 0.6, hl - 0.6, ld_back, ld_back + p.ld_back_parts,
                                 self.b_board + 0.6, self.b_board + p.ld_h - 0.6),
            "ld_pads": self.lbox(p.hdr_x[0], p.hdr_x[1], ld_back, ld_back + p.wire_back, *hb),
        }

    def cable_solid(self):
        """Jacket: from outside the case, along the corner, to its end inside (on the seat axis)."""
        p = self.p
        r, k = p.cable_d / 2, self.cable_c
        if p.cable in ("gauche", "droite"):
            x_in = self.xa - p.end
            c = cq.Solid.makeCylinder(r, self.xa + 15 - (x_in - p.jacket_in), V(x_in - p.jacket_in, k, -k), V(1, 0, 0))
            return c.mirror(V(1, -1, 0)) if p.cable == "droite" else c
        z_in = -self.zc + p.end
        return cq.Solid.makeCylinder(r, z_in + p.jacket_in - (-self.zc - 15), V(k, k, -self.zc - 15), V(0, 0, 1))

    def boresight(self):
        return (round(self.n.x, 4), round(self.n.y, 4), round(self.n.z, 4))

    def report(self):
        p = self.p
        ctr = self.local_to_world(0, -p.front, self.b_board + p.ld_h / 2)
        return {
            "name": p.name, "cable": p.cable, "tilt": p.tilt,
            "along_walls_at_ceiling": self.xa, "down_the_corner": self.zc,
            "face_to_corner": round(self.d, 2),
            "full_legs_h_v": [round(self.leg_h, 2), round(self.leg_v, 2)],
            "ld_top_margin": round(self.m, 2), "hdr_up": self.hdr_up,
            "ld_center": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)],
            "boresight": self.boresight(), "screws_xy": list(p.screws_xy),
            "cable_axis_from_faces": round(self.cable_c, 2), "cable_entry_d": round(p.cable_d + 2 * p.entry_clr, 2),
            "ceil_round": p.ceil_round, "ld_pocket_len": round(p.ld_l + 2 * p.clr_len, 2),
            "snap": {"gap": p.snap_gap, "ridge_h": p.snap_h, "interference": round(p.snap_h - p.snap_gap, 2)},
        }


if __name__ == "__main__":
    for cab in ("gauche", "droite", "bas"):
        b = BoxCoin(PCo(cable=cab))
        b.build()
        print(json.dumps(b.report()))
