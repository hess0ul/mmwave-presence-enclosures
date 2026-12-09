"""Hallway entrance satellite: HLK-LD2450 alone, on the wall above the entrance door frame, wired to
the WC box (XIAO ESP32-S3) by a 4-core Ø 2.5 mm cable.

Layout (side view = trapezoid, extruded along the wall), same family as the hallway-end box:
  - radar facet tilted `tilt` degrees down, LD2450 landscape (44 mm along the wall) behind a 0.8 mm
    radome. Header desoldered: the four cores go through the pad holes from the back and are
    soldered on the antenna side;
  - the cable runs along the wall and comes in through the end wall, at the bottom back corner, next
    to the header end of the radar. Cable seat, as in the bedroom satellite: the end wall pinches the
    jacket, a round seat open toward the wall holds `jacket_in` of it, a web stops it (a slot lets
    the cores through, not the jacket), a dot of hot glue bonds the jacket to the web. The wall
    closes the seat. The seat block stays low: the radar goes in from the open back above it;
  - wall plate (lid), screwed or taped to the wall, notched over the seat block and where the cores
    leave it (they are in the plate's slice there); the body snaps on (ridges top and bottom).
    Wire guides. Exit comb on the body, past the stop and as low as the seat block (the radar goes in
    above it): one slot per pad column, open toward the wall; each pair of cores is laid into its slot.
    Three fins of the plate behind the pad columns, their tips 0.9 mm from the radar's back: with the
    plate behind and the radar in front, each pair rides in its channel up to its pads, slack included;
    a core that ends up across a fin tip is not pinched (0.9 mm > a core). On the body the fins would
    stand in the radar's way in. The cores are cut to their exact length + a margin;
    sim_hallway_satellite.py (tools/guide) checks where it goes.

Versions: cable on the viewer's right (A, side "droite") or left (B, "gauche"). Everything is built in
a local frame where the cable end is at -X; B is its mirror image, except the radar: a PCB cannot be
mirrored, so in B the board is turned 180 deg about its axis (header still at the cable end). Its pad
rows come in the other order (5V / RX on top) and the sign of its X readings flips.

Frames
  World (A = local; B = local mirrored in X): X along the wall, Y out of the wall, Z up. Wall Y = 0,
  bottom of the case Z = 0. Seen from the hallway, facing the case, +X is on the LEFT.
  Facet: x = X, d = depth behind the outer face, sigma = up the slope from the bottom edge.
"""
import json
import math
from dataclasses import dataclass

import cadquery as cq

V = cq.Vector
BIG = 400.0


@dataclass
class PS:
    name: str = "hallway-satellite"
    side: str = "droite"        # droite: cable leaves on the viewer's right (A); gauche: on the left (B)
    tilt: float = 15.0          # radar face tilted down, deg
    wall: float = 1.6           # top, bottom, end walls
    face: float = 1.8           # radar facet wall; the LD2450 rests on it
    skin: float = 0.8           # radome
    open_window: bool = False
    lid: float = 2.0            # wall plate
    clr: float = 0.15
    chamfer: float = 0.6

    # HLK-LD2450 (STEP: P. Laurey, besi/kicad-ld2450): 44 x 15, PCB 1.25, 0.8 mm parts on the antenna
    # side; back: white 1.25 mm socket at one end (4.55 tall), 2.0 mm header holes at the other end
    ld_l: float = 44.0
    ld_h: float = 15.0
    ld_pcb: float = 1.25
    ld_front_parts: float = 0.8
    ld_socket_u: tuple = (12.6, 20.75)
    ld_socket_w: float = 4.6
    ld_socket_h: float = 4.55
    ld_header_u: tuple = (-18.9, -14.9)
    ld_header_w: float = 4.0
    ld_solder: float = 1.4      # cores + solder behind the header holes
    ld_margin: float = 0.9
    ld_frame: float = 1.0
    # pads used, model frame (x, z): header at +x
    ld_pads_xz: tuple = (("5V", 15.9, 3.52), ("GND", 15.9, -2.48), ("RX", 17.9, 3.52), ("TX", 17.9, 1.52))

    # cable seat (UL2464 4 x 30 AWG, 2.5 mm overall)
    cable_d: float = 2.5
    squeeze: float = 0.2        # the end wall pinches the jacket
    jacket_in: float = 3.0      # jacket held in the seat, past the end wall
    seat_clr: float = 0.1       # seat radius r + seat_clr
    stop_t: float = 1.0         # web at the end of the seat
    core_slot: float = 1.9      # slot in the web: the 4 cores only (bundle ~1.6)
    seat_floor: float = 1.0     # plastic under the seat
    seat_front: float = 1.1     # plastic between the seat and the cavity (thinnest)
    seat_top: float = 1.0       # plastic over the seat
    seat_slope: float = 35.0    # front face of the seat block leans back (prints without support)
    core_gap: float = 5.0       # plate notch this far past the web: the cores rise out of its slice there
    notch_up: float = 0.3       # plate notch this much above the seat block (the fins start right above it)

    # wire guides: exit comb on the body (under the radar's way in) + fins of the plate making a channel
    # per pad column (plate behind, radar's back in front, fins on the sides)
    guides: bool = True
    fin_w: float = 1.0
    fin_gap: float = 0.9        # fin tips to the radar's back: more than a core (0.65) + print tolerance, so a
                                # core across a tip is never pinched; less than 2 cores
    fin_lead: float = 0.4       # pointed tips: a core slightly off its channel slides into it
    fin_top: float = 0.35       # fins up to this far under the top wall: no core can loop over them
    fin_end_fill: bool = True   # the fin on the cable-end side fills the plate out to the end wall: no room
                                # beyond it for a core to loop into and be caught by the fin as it closes
    comb_z0: float = 3.3        # exit comb: a bar from the stop block, under the radar's way in
    comb_z1: float = 4.4        # top of the bar (the board's lower edge passes 0.45 mm over it, going in)
    comb_slot: float = 0.85     # one slot per pad column, two cores deep, open toward the wall
    comb_y1: float = 3.4        # slot floor: both cores in front of the plate's face (Y = lid)
    comb_front: float = 1.5     # plastic in front of the slot floor, at the bottom of the bar
    comb_lead: float = 0.3      # chamfered slot mouths
    notch_lead: float = 1.0     # 45 deg lead on the plate's notch top edge, over each comb slot (between the
                                # fins): a core leaving the comb toward the wall rides over it, never caught

    screws_x: tuple = (-7.0, 15.0)


class BoxSat:
    def __init__(self, p: PS):
        assert p.side in ("droite", "gauche")
        self.p = p
        self.flip = p.side == "gauche"          # B: pad rows reversed (board turned 180 deg)
        t = math.radians(p.tilt)
        self.s, self.c, self.tn = math.sin(t), math.cos(t), math.tan(t)
        self.Lin = round(p.ld_l + 2 * (p.clr + p.ld_frame), 3)
        self.xin = self.Lin / 2
        self.Lo = round(self.Lin + 2 * p.wall, 2)
        self.ld_front = p.face
        self.ld_back = p.face + p.ld_pcb

        # cable seat (local: cable end at -X)
        r = p.cable_d / 2
        self.r = r
        self.rc = r + p.seat_clr
        self.rh = r - p.squeeze
        self.zc = round(p.seat_floor + self.rc, 3)
        # the 2 x 2 core bundle leaves the web above the bottom wall
        assert self.zc - 0.325 - 0.32 >= p.wall + 0.1, self.zc
        self.xj = -self.xin + p.jacket_in                 # jacket end, on the web
        self.x_w = self.xj + p.stop_t                     # web end: the cores come out here
        self.z_block = round(self.zc + self.rc + p.seat_top, 3)
        ta = math.tan(math.radians(p.seat_slope))
        self.y_fc = r + (self.rc + p.seat_front) / math.cos(math.radians(p.seat_slope))
        self.y_front = lambda z: self.y_fc - (z - self.zc) * ta
        self.notch_x = self.x_w + p.core_gap
        self.notch_top = round(self.z_block + p.notch_up, 2)
        self.solve()

    # ------------------------------------------------------------ layout
    def P(self, sig, d, Db=None):
        Db = self.Db if Db is None else Db
        return (Db + sig * self.s - d * self.c, sig * self.c + d * self.s)

    def solve(self):
        """Lowest radar position (sL along the slope) that leaves a way in above the seat block: from the
        open back straight in (along -Y reversed), then `way_k` along the facet axis into the frame. The
        frame then sets the height; the socket on the back sets the depth."""
        p = self.p
        s, c = self.s, self.c
        k_min = (self.ld_back + 0.5) - p.face + 0.3        # board front out of the frame rim
        for j in range(0, 400):
            sL = round(j * 0.05, 3)
            zf = self.P(sL - p.clr - p.ld_frame, p.face - 0.1, 0.0)[1]
            if zf < p.wall + 0.3:
                continue
            z_frame = max(self.P(sL + p.ld_h + p.clr + p.ld_frame, d, 0.0)[1] for d in (p.face - 0.1, self.ld_back + 1.0))
            H = math.ceil((z_frame + 0.2 + p.wall) * 20) / 20
            k_lo = max(k_min, (self.z_block + 0.3 - sL * c - (p.face - p.ld_front_parts) * s) / s)
            k_hi = (H - p.wall - 0.3 - (sL + p.ld_h) * c - self.ld_back * s) / s
            if k_lo <= k_hi:
                self.sL, self.H, self.way_k = sL, H, round(k_lo, 2)
                break
        else:
            raise AssertionError("no layout")
        # depth: socket and the cores behind the header clear the plate
        sig_sock = self.sL + p.ld_h / 2 - p.ld_socket_w
        need = [p.lid + 0.3 - (sig_sock * s - (self.ld_back + p.ld_socket_h) * c)]
        sig_pads = [self.pad_sig(z) for _, _, z in p.ld_pads_xz]
        need.append(p.lid + 0.3 + 2.0 - (min(sig_pads) * s - (self.ld_back + p.ld_solder) * c))   # fins >= 2 mm long
        self.Db = math.ceil(max(need) * 20) / 20
        self.Dt = round(self.Db + self.H * self.tn, 2)

    def pad_sig(self, z_model):
        """Slope position of a pad from its model z (A: board turned 180 deg, B: as modelled)."""
        cen = self.sL + self.p.ld_h / 2
        return cen + z_model if self.flip else cen - z_model

    def ld_pads_local(self, Db=None, d=None):
        p = self.p
        d = self.ld_back if d is None else d
        out = {}
        for k, x, z in p.ld_pads_xz:
            y_, z_ = self.P(self.pad_sig(z), d, Db)
            out[k] = (-x, y_, z_)
        return out

    def ld_pads(self, d=None):
        return self.ld_pads_local(None, d)

    # ------------------------------------------------------------ helpers
    def F(self, shape):
        return shape.rotate(V(0, 0, 0), V(1, 0, 0), -self.p.tilt).translate(V(0, self.Db, 0))

    def lbox(self, u0, u1, d0, d1, g0, g1):
        """Box in the facet frame: u along X, d depth behind the outer face, g up the slope."""
        return self.F(cq.Solid.makeBox(u1 - u0, d1 - d0, g1 - g0, V(u0, -d1, g0)))

    def beyond_facet(self, depth):
        return self.F(cq.Solid.makeBox(2 * BIG, BIG, 2 * BIG, V(-BIG, -depth, -BIG)))

    def box(self, x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

    def xcyl(self, y, z, r, x0, x1):
        return cq.Solid.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))

    def world(self, s):
        """Local -> world: B is the mirror image."""
        return s.mirror("YZ") if self.flip else s

    def wpt(self, q):
        q = tuple(q)
        return (-q[0], q[1], q[2]) if self.flip else q

    # ------------------------------------------------------------ build (local frame)
    def outer(self):
        p = self.p
        pts = [(0, 0), (self.Db, 0), (self.Dt, self.H), (0, self.H)]
        o = cq.Workplane("YZ").polyline(pts).close().extrude(self.Lo / 2, both=True).val()
        if p.chamfer:
            o = cq.Workplane(obj=o).edges().chamfer(p.chamfer).val()
        return o

    def seat_block(self):
        """Block in the bottom back corner, from the end wall to the web: holds the seat and the web."""
        p = self.p
        z0, z1 = 0.4, self.z_block
        prof = [(0.0, z0), (self.y_front(z0), z0), (self.y_front(z1), z1), (0.0, z1)]
        blk = cq.Workplane("YZ").polyline(prof).close().extrude(self.x_w - (-self.xin - 0.01)).val() \
            .translate(V(-self.xin - 0.01, 0, 0))
        return blk

    def seat_cut(self):
        """End-wall grip (r - squeeze), seat (r + clr), slot of the web (cores only): all open toward the wall."""
        p = self.p
        r, zc = self.r, self.zc
        hx = self.Lo / 2

        def half(rad, x0, x1):
            return self.xcyl(r, zc, rad, x0, x1).fuse(self.box(x0, x1, -1.0, r, zc - rad, zc + rad))
        cut = half(self.rh, -hx - 1.0, -self.xin + 0.01)
        cut = cut.fuse(half(self.rc, -self.xin, self.xj))
        cut = cut.fuse(half(p.core_slot / 2, self.xj - 0.01, self.x_w + 0.01))
        return cut

    def build(self):
        p = self.p
        H, hx, xin = self.H, self.Lo / 2, self.xin
        outer = self.outer()
        self.outer_solid = outer
        cavity = self.box(-xin, xin, -BIG, BIG, p.wall, H - p.wall).cut(self.beyond_facet(p.face))
        body = outer.cut(cavity)

        sL, m = self.sL, p.ld_margin
        d0 = -1.0 if p.open_window else p.skin
        win = self.lbox(-p.ld_l / 2 + m, p.ld_l / 2 - m, d0, p.face + 0.01, sL + m, sL + p.ld_h - m)
        body = body.cut(win)

        # snap grooves near the back rim (the bottom one stops before the plate notch), pry slot
        g0, g1, gd = 0.45, p.lid - 0.15, 0.4
        bot_x0 = self.notch_x + 0.3
        for g in (self.box(bot_x0, xin - 1.0, g0, g1, p.wall - gd, p.wall + 0.01),
                  self.box(-xin + 1.0, xin - 1.0, g0, g1, H - p.wall - 0.01, H - p.wall + gd)):
            body = body.cut(g)
        self.grooves = (g0, g1, gd, bot_x0)
        self.pry_x = 12.0
        body = body.cut(self.box(self.pry_x - 2.0, self.pry_x + 2.0, -1.0, 0.9, -1.0, p.wall - gd + 0.01))

        feats = []
        pa = p.ld_l / 2 + p.clr
        g_lo, g_hi = sL - p.clr, sL + p.ld_h + p.clr
        top = self.ld_back + 0.5
        frame = self.lbox(-pa - p.ld_frame, pa + p.ld_frame, p.face - 0.1, top, g_lo - p.ld_frame, g_hi + p.ld_frame) \
            .cut(self.lbox(-pa, pa, p.face - 0.2, top + 1, g_lo, g_hi))
        feats.append(frame)
        for uc in (-12.0, 0.0, 12.0):
            for g in (g_lo, g_hi):
                a, b = (g - 0.1, g + 0.12) if g == g_lo else (g - 0.12, g + 0.1)
                feats.append(self.lbox(uc - 0.5, uc + 0.5, p.face - 0.1, top, a, b))
        for (a, b) in ((g_lo - p.ld_frame, sL + m - 0.3), (sL + p.ld_h - m + 0.3, g_hi + p.ld_frame)):
            feats.append(self.lbox(p.ld_socket_u[1] - 0.2, pa + p.ld_frame, self.ld_back + 0.1, self.ld_back + 1.0, a, b))
        feats.append(self.seat_block())
        if p.guides:
            feats.append(self.comb())
        inner = outer.cut(win)
        for f in feats:
            body = body.fuse(f.intersect(inner))
        body = body.cut(self.seat_cut())
        self.body = body.clean()

        # ------------------------------------------------ wall plate (lid)
        lid = self.box(-xin + 0.12, xin - 0.12, 0.0, p.lid, p.wall + 0.12, H - p.wall - 0.12)
        lid = lid.cut(self.box(-xin - 1.0, self.notch_x, -1.0, p.lid + 1.0, -1.0, self.notch_top))
        for (z_in, sgn, x0) in ((p.wall + 0.12, -1, bot_x0 + 0.3), (H - p.wall - 0.12, 1, -xin + 1.3)):
            prof = [(g0 + 0.1, 0.0), (g0 + 0.4, gd - 0.1), (g1 - 0.4, gd - 0.1), (g1 - 0.1, 0.0)]
            ridge = cq.Workplane("YZ").polyline([(y, z_in + sgn * dz) for y, dz in prof]) \
                .close().extrude(xin - 1.3 - x0).val().translate(V(x0, 0, 0))
            lid = lid.fuse(ridge)
        if p.guides:
            lid = lid.fuse(self.fins())
            lid = lid.cut(self.notch_leads())
        lid = lid.cut(self.screw_holes())
        self.lid = lid.clean()
        return self.world(self.body), self.world(self.lid)

    def fins(self):
        """Three fins standing off the plate behind the two pad columns (one between them, one on each
        side), from the top of the notch to just under the top wall (a core's slack cannot loop over
        them). Their tips follow the radar's back, fin_gap short of it: more than a core, so a core that
        ends up across a tip rides there, never pinched; the pairs stay in their channels. Pointed tips:
        a core slightly off its channel slides into it. Above the board they keep clear of the frame.
        `fin_end_fill`: the outer fin (cable end) widened out to the end wall, its face flat at the same
        depth, so the RX / TX channel has a solid side and nothing lies beyond it."""
        p = self.p
        pads = self.pads_both()
        xs = sorted({round(v[0], 3) for v in pads})
        xa, xb = xs[0], xs[1]
        self.fin_x = [xa - (xb - xa) / 2, (xa + xb) / 2, xb + (xb - xa) / 2]
        z1 = round(self.H - p.wall - p.fin_top, 2)
        assert z1 > max(v[2] for v in pads) + 1.0
        z0 = self.notch_top
        dt = self.ld_back + p.fin_gap
        h, ld = p.fin_w / 2, p.fin_lead
        frame = self.lbox(-BIG, BIG, -1.0, self.ld_back + 0.5 + 0.3, self.sL + p.ld_h - 0.3, BIG)
        out = []
        x_end = -self.xin + 0.12                                   # the plate's edge at the end wall
        for i, xf in enumerate(self.fin_x):
            # profile in the facet frame (x, -d): nose at depth dt, back far toward the wall
            prof = [(xf - h, -(dt + ld)), (xf - 0.1, -dt), (xf + 0.1, -dt), (xf + h, -(dt + ld)), (xf + h, -40.0),
                    (xf - h, -40.0)]
            if i == 0 and p.fin_end_fill:
                prof = [(x_end, -dt), (xf + 0.1, -dt), (xf + h, -(dt + ld)), (xf + h, -40.0), (x_end, -40.0)]
            f = cq.Workplane("XY").polyline(prof).close().extrude(80).val().translate(V(0, 0, -20))
            f = self.F(f).intersect(self.box(-BIG, BIG, p.lid - 0.01, BIG, z0, z1)).cut(frame)
            out.append(f)
        self.fin_info = {"x": [round(self.wpt((v, 0, 0))[0], 2) for v in self.fin_x], "z": [z0, z1],
                         "tip_depth": round(dt, 2)}
        return out[0].fuse(*out[1:])

    def notch_leads(self):
        """Over each slot of the comb, between its two fins: the top edge of the plate's notch cut back at
        45 deg (`notch_lead` high), so a core leaving its slot toward the wall meets a slope, not an edge.
        Faces up as printed (wall face on the bed)."""
        p = self.p
        c, nt = p.notch_lead, self.notch_top
        w = (self.comb_x()[1] - self.comb_x()[0]) / 2 - p.fin_w / 2 - 0.02     # 0.02 short of the fins
        tri = [(p.lid - c, nt - 0.01), (p.lid + 0.01, nt - 0.01), (p.lid + 0.01, nt + c + 0.01)]
        out = []
        for x in self.comb_x():
            out.append(cq.Workplane("YZ").polyline(tri).close().extrude(2 * w).val().translate(V(x - w, 0, 0)))
        self.notch_lead_info = {"x": [round(self.wpt((x, 0, 0))[0], 2) for x in self.comb_x()], "lead": c}
        return out[0].fuse(*out[1:])

    def comb_x(self):
        pads = self.pads_both()
        return sorted({round(v[0], 3) for v in pads})

    def comb(self):
        """Exit comb: a bar from the side of the stop block, at the block's height (under the radar's way
        in), with one slot per pad column. The cores leave the stop under the bar, turn up into the slot
        of their column (two cores deep: the one to the lower pad against the floor) and rise into their
        channel. Slots open toward the wall (the cores are laid in from the open back, the wall closes
        them). Front face leaning back like the block's (prints without support)."""
        p = self.p
        xs = self.comb_x()
        x0 = self.x_w - 0.01
        x1 = xs[-1] + p.comb_slot / 2 + 1.0
        assert x1 <= self.notch_x - 0.3, (x1, self.notch_x)
        z0, z1 = p.comb_z0, p.comb_z1
        ta = math.tan(math.radians(p.seat_slope))
        yb = p.comb_y1 + p.comb_front
        prof = [(0.0, z0), (yb, z0), (yb - (z1 - z0) * ta, z1), (0.0, z1)]
        assert yb - (z1 - z0) * ta >= p.comb_y1 + 0.5
        bar = cq.Workplane("YZ").polyline(prof).close().extrude(x1 - x0).val().translate(V(x0, 0, 0))
        h, ld = p.comb_slot / 2, p.comb_lead
        for x in xs:
            pr = [(x - h, p.comb_y1), (x + h, p.comb_y1), (x + h, ld), (x + h + ld, -0.01), (x - h - ld, -0.01),
                  (x - h, ld)]
            cut = cq.Workplane("XY").polyline(pr).close().extrude(z1 - z0 + 2).val().translate(V(0, 0, z0 - 1))
            bar = bar.cut(cut)
        self.comb_info = {"x": [round(self.wpt((x, 0, 0))[0], 2) for x in xs], "slot": p.comb_slot,
                          "y_floor": p.comb_y1, "z": [z0, z1]}
        return bar

    def pads_both(self):
        """Pads of both versions, local frame (the fins serve A and B alike)."""
        keep = self.flip
        pts = []
        for f in (False, True):
            self.flip = f
            pts += list(self.ld_pads().values())
        self.flip = keep
        return pts

    def screw_holes(self):
        p = self.p
        z = round((p.wall + self.H - p.wall) / 2, 1)
        self.screw_xz = [(x, z) for x in p.screws_x]
        hs = []
        for x, zz in self.screw_xz:
            hs.append(cq.Solid.makeCylinder(1.7, p.lid + 2, V(x, -1, zz), V(0, 1, 0)))
            hs.append(cq.Solid.makeCone(1.7, 3.4, 1.7, V(x, p.lid - 1.7 + 0.01, zz), V(0, 1, 0)))
        return hs[0].fuse(*hs[1:])

    # ------------------------------------------------------------ modules (world)
    def ld_module(self, ld_step=None):
        p = self.p
        if not ld_step:
            pcb = self.lbox(-p.ld_l / 2, p.ld_l / 2, self.ld_front, self.ld_back, self.sL, self.sL + p.ld_h)
            sock = self.lbox(*p.ld_socket_u, self.ld_back, self.ld_back + p.ld_socket_h,
                             self.sL + p.ld_h / 2 - p.ld_socket_w, self.sL + p.ld_h / 2 + p.ld_socket_w)
            return self.world(pcb.fuse(sock))
        ld = cq.importers.importStep(ld_step).val()
        # model: x along 44, y thickness (antenna side +1.425, PCB front +0.625), z along 15, header at +x.
        # A: turned 180 deg about the depth axis (header at -X). B, local frame: the mirror image of the
        # board as modelled, so that the world (mirrored again) holds the real board, header at +X.
        ld = ld.mirror("YZ") if self.flip else ld.rotate(V(0, 0, 0), V(0, 1, 0), 180)
        ld = ld.translate(V(0, -(p.face + 0.625), self.sL + p.ld_h / 2))
        keep = cq.Solid.makeBox(80, BIG, 40, V(-40, -BIG / 2, self.sL - 10))
        cut = cq.Solid.makeBox(p.ld_header_u[1] + 2.0 - (-30), 20, 40, V(-30, -(self.ld_back + 20), self.sL - 10))
        return self.world(self.F(ld.intersect(keep).cut(cut)))

    def cable(self, out=15.0):
        """Jacket: from its end on the web, out through the end wall and along the wall."""
        x0 = -self.Lo / 2 - out
        return self.world(self.xcyl(self.r, self.zc, self.r, x0, self.xj))

    def envelopes(self):
        """Back of the radar where the cores go in: the end of the insulation and the solder that comes
        through, around each pad used (r 0.75, 0.3 mm proud)."""
        out = []
        for k, (x, y, z) in self.ld_pads().items():
            sig = (z - self.ld_back * self.s) / self.c
            c = cq.Solid.makeCylinder(0.75, 0.3, V(x, -(self.ld_back + 0.3), sig), V(0, 1, 0))
            out.append(self.F(c))
        return {"pad_joints": self.world(out[0].fuse(*out[1:]))}

    # ------------------------------------------------------------ cores (local corner points)
    def core_plan(self):
        """Corner points of each core, local frame: in the jacket -> out of the web (2 x 2 bundle) -> up
        its column (5V / GND, or RX / TX) in its lane -> into its hole from the back.
        Bundle: the RX / TX pair on top (it turns up first, nearer the end wall), the 5V / GND pair below;
        in each pair the core to the higher pad nearer the wall (it passes behind the other one)."""
        p = self.p
        n = (0.0, self.c, -self.s)
        pads = self.ld_pads()
        xs = sorted({round(v[0], 3) for v in pads.values()})
        out = {}
        for k, (X, Y, Z) in pads.items():
            col = [q for q, v in pads.items() if abs(v[0] - X) < 0.01]
            upper = Z >= max(pads[q][2] for q in col) - 1e-6
            dz = 0.325 if abs(X - xs[0]) < 0.01 else -0.325
            dy = -0.325 if upper else 0.325
            r, zc = self.r, self.zc
            # lanes parallel to the radar's back, inside the fin channel: the lower pad's core in front
            d_lane = self.lane_depth(upper)
            z_s = self.notch_top + 1.3 if p.guides else self.notch_top - 0.6
            lane0 = self.P((z_s - d_lane * self.s) / self.c, d_lane)
            sig = (Z - self.ld_back * self.s) / self.c                 # the pad's slope position
            turn = self.P(sig, d_lane)
            pts = [(self.xj - 1.0, r + dy, zc + dz), (self.xj, r + dy, zc + dz), (self.x_w + 0.3, r + dy, zc + dz)]
            if p.guides:
                # under the bar of the comb, up through the slot of its column (lower pad's core on the floor)
                y_s = p.comb_y1 - 0.33 - (0.65 if upper else 0.0)
                zb = p.comb_z0 - 0.4
                if abs(X - xs[1]) < 0.01:                      # 5V / GND: on under the other pair first
                    pts.append((X - 1.0, r + dy, zc + dz))
                pts += [(X, y_s, zb), (X, y_s, p.comb_z1 + 0.6)]
            else:
                if abs(X - xs[1]) < 0.01:
                    pts.append((X - 1.0, r + dy, zc + dz))
                pts += [(X, r + dy + (0.5 if upper else 1.4), zc + dz + 1.2)]
            pts += [(X, *lane0), (X, *turn), (X, Y - n[1] * 0.5, Z - n[2] * 0.5), (X, Y, Z)]
            out[k] = pts
        return out

    def lane_depth(self, upper):
        """Depth (behind the outer face) of the lane a core rises in, in its channel: 1.95 mm behind the
        radar's back (past the fin tips) for the lower pad of a column, 0.75 mm further back for the
        higher one (it passes behind)."""
        return self.ld_back + 1.95 + (0.75 if upper else 0.0)

    def wire_solids(self, r=0.32):
        """Planned cores (world): straight segments + round joints, from the jacket end to the pad."""
        out = {}
        for k, pts in self.core_plan().items():
            pts = pts[1:]
            sol = []
            for a, b in zip(pts, pts[1:]):
                va, vb = V(*a), V(*b)
                ln = (vb - va).Length
                if ln > 1e-6:
                    sol.append(cq.Solid.makeCylinder(r, ln, va, (vb - va).normalized()))
            sol += [cq.Solid.makeSphere(r, V(*q), angleDegrees1=-90, angleDegrees2=90) for q in pts[1:-1]]
            out[k] = self.world(sol[0].fuse(*sol[1:]).clean())
        return out

    def glue_dots(self):
        """Hot glue where the jacket meets the web, on the wall side, above and below the core slot
        (world): (centre, radius)."""
        x = self.xj - 0.4
        dots = [((x, 0.7, self.zc + 1.05), 0.6), ((x, 0.7, self.zc - 1.05), 0.6), ((x, 0.62, self.zc), 0.45)]
        return [(self.wpt(c_), r_) for c_, r_ in dots]

    def report(self):
        p = self.p
        return {
            "name": p.name, "side": p.side, "tilt": p.tilt,
            "outer_LxDbxDtxH": [self.Lo, self.Db, self.Dt, self.H],
            "sL": self.sL, "way_in_k": self.way_k,
            "ld_center_yz": [round(v, 2) for v in self.P(self.sL + p.ld_h / 2, p.face)],
            "pads": {k: [round(a, 2) for a in self.wpt(v)] for k, v in self.ld_pads().items()},
            "seat": {"axis_yz": [self.r, self.zc], "x_end_wall": round(self.wpt((-self.xin, 0, 0))[0], 2),
                     "x_jacket_end": round(self.wpt((self.xj, 0, 0))[0], 2),
                     "x_web_end": round(self.wpt((self.x_w, 0, 0))[0], 2), "block_top": self.z_block},
            "plate_notch": {"x_to": round(self.wpt((self.notch_x, 0, 0))[0], 2), "z_to": self.notch_top,
                            "lead_45_over_slots_mm": p.notch_lead if p.guides else 0},
            "fins": getattr(self, "fin_info", None), "comb": getattr(self, "comb_info", None),
            "screws_xz": [(round(self.wpt((x, 0, 0))[0], 1), z) for x, z in getattr(self, "screw_xz", [])],
            "boresight_yz": [round(self.c, 4), round(-self.s, 4)],
        }


if __name__ == "__main__":
    for side in ("droite", "gauche"):
        b = BoxSat(PS(side=side))
        b.build()
        print(json.dumps(b.report()))
