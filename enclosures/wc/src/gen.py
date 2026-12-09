"""WC enclosure: Seeed XIAO ESP32-S3 + HLK-LD2410C + Airgain N2420 Wi-Fi antenna.

Mounted on the WC side wall next to the door, about 1 m high. The toilet sits
far along that same wall, ~70 deg off the wall normal, so the radar face is a
vertical facet turned by `yaw` toward it (45 deg: the toilet ends up ~25 deg
off axis and the open door stays outside the +-60 deg cone).

Layout (plan = trapezoid, a short tower):
  - radar facet at the x = 0 end, LD2410C portrait behind a 0.8 mm radome,
    lower half of the tower;
  - XIAO flat against the wall plate, components toward the room, USB-C up.
    plug_inside=True (default): the XIAO sits low, right behind the radar,
    and the USB-C plug stands above it inside the case; only the cable
    leaves through the top, 3 mm from the wall, pinched by a lid tongue.
    plug_inside=False: XIAO in the upper half, receptacle in a top slot;
  - N2420 vertical on the inside of the opposite end wall (door side), in a
    pocket that leaves a 1.0 mm skin, >= 5 mm from both boards (Airgain).

Frames
  World: X along the wall, Y out of the wall, Z up. Wall Y = 0, bottom Z = 0.
         Seen from the front (facing the wall) +X is to the LEFT, so this
         build has the radar on the viewer's RIGHT ("capteur a droite").
  Facet: origin on the outer radar face, x = t (along the face, away from the
         wall), y = outward normal, z = up. Ly = -c with c = depth behind the
         outer face. A proper rotation about Z by `yaw`, so modules placed in
         it are physically realisable.
"""
import json
import math
from dataclasses import dataclass

import cadquery as cq

V = cq.Vector
BIG = 400.0


def edge_rib(x_edge, sgn, w, y0, y1, z0, z1, c=0.4):
    """Plate rib standing beside a board edge at X = x_edge, extending w outward (sgn = +1 / -1),
    from Y = y0 to y1, Z = z0..z1. The top inner corner is chamfered to guide the board in."""
    xo = x_edge + sgn * w
    pts = [(x_edge, y0), (xo, y0), (xo, y1), (x_edge + sgn * c, y1), (x_edge, y1 - c)]
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).val().translate(V(0, 0, z0))


@dataclass
class PX:
    name: str = "wc-xiao"
    yaw: float = 45.0           # radar facet turned from the wall normal, deg
    wall: float = 1.6           # top, bottom, front
    end: float = 2.0            # antenna end wall (1.0 pocket + 1.0 skin)
    face: float = 1.9           # radar facet wall; LD2410C rests on it
    skin: float = 0.8           # radome
    open_window: bool = False
    lid: float = 2.0
    clr: float = 0.15
    chamfer: float = 0.6
    # wall plate in the back opening: snap ridges into grooves of the walls, and a flange in a rebate of
    # the rim so the plate bears on the body and cannot be pushed into it
    snap_gap: float = 0.10      # plate edge to the walls (0.12 in the first print: too loose)
    snap_h: float = 0.36        # ridge height into the 0.4 mm groove (0.30 in the first print)
    rim_t: float = 0.4          # flange / rebate depth from the wall, before the snap groove (0.45)
    rim_w: float = 0.5          # rebate into the walls; the flange overlaps the opening by this
    rim_gap: float = 0.10       # flange edge to the rebate

    # HLK-LD2410C (STEP: AlexD717/HA-Sensor-Node), mounted portrait:
    # 16 wide along the facet, 22 tall; 1x5 header on the long edge that is
    # away from the wall. Pins cut flush, wires soldered.
    ld_w: float = 16.0
    ld_h: float = 22.0
    ld_pcb: float = 1.0
    ld_back_parts: float = 1.6
    ld_header_back: float = 3.5
    ld_frame: float = 1.0

    # Seeed XIAO ESP32-S3 (Seeed KiCad PCB + measured model AirMidi):
    # 17.78 x 21.135, PCB 1.2, can/parts 2.7 (2.8 used), USB-C 3.2 (3.3 used)
    # overhanging the edge by 1.51, U.FL front bottom-left.
    x_w: float = 17.78
    x_h: float = 21.135
    x_pcb: float = 1.2
    x_parts: float = 2.8
    x_usb_h: float = 3.3
    x_usb_w: float = 8.94
    x_usb_l: float = 7.35
    x_usb_over: float = 1.51
    usb_recess: float = 0.4     # receptacle face below the top surface
    wire: float = 1.2           # solder / wire room along the pad edges

    # Airgain N2420 (datasheet: 47.8 x 7.4 x 0.5), on 1.6 mm tape
    ant_l: float = 47.8
    ant_w: float = 7.4
    ant_t: float = 0.5
    tape: float = 1.6
    ant_clr: float = 0.3        # pocket clearance per side
    ant_skin: float = 1.0
    keepout: float = 5.0        # Airgain: nothing within 5 mm of the antenna
    ant_wall_gap: float = 1.6   # Airgain: >= 1.6 mm to other case walls
    feed_room: float = 4.0      # coax bend above the feed end (top)

    # 4-wire cable to the hallway LD2450, through the top. cable_pos "coin_porte": in the
    # door-side corner against the wall (antenna moved to the front of its wall so the
    # corner is >= keepout away; the wires turn 90 deg along the wall plate toward the
    # XIAO); "porte": next to the USB-C on the door side; "coin": wall / radar-facet corner.
    # jacket just in front of the wall plate, ends flush with the inside of the top,
    # the conductors run straight down the XIAO edge to its pads
    cable_d: float = 2.5
    cable_clr: float = 0.1      # per side: 2.7 mm hole, snug on the jacket
    cable_skin: float = 1.2     # plastic kept between the hole and the outer radar facet
    cable: bool = True          # False: no hallway cable (bathroom)
    cable_hole: bool = True     # add-on: hole + plate notch for the hallway satellite cable. False: same
                                # layout (antenna at the front of its wall), plain top and plate
    cable_pos: str = "coin_porte"
    cable_edge: float = 1.1     # plastic between the corner hole and the outer faces
    cable_edge_x: float = 1.7   # same, door-side face: under the stop the cores fan out clear of the end wall
    cable_web: float = 1.3      # plastic between the hole and the USB slot / snap groove
    # cable gland inside the top corner: the jacket slides in from the flat top down to a stop lip at
    # the bottom of a boss under the top wall; only the cores go through the lip. The boss depth is
    # set by the antenna: the cores must leave the lip >= keepout from it.
    boss_wall: float = 1.0      # plastic around the jacket bore in the boss
    bore_d: float = 2.6         # jacket bore (prints ~2.5: snug on the 2.5 mm jacket)
    lip: float = 0.6            # stop at the bottom of the boss
    core_hole_d: float = 2.2    # the 4 cores only (UL2464 30 AWG, 2 x 2 bundle ~1.3); < 2.5 jacket: the stop
    core_hole_dy: float = -0.4  # core hole offset toward the wall: the cores stay >= keepout from the antenna
    entry_cs: float = 0.5       # entry chamfer at the top: the jacket finds the bore
    pad_relief: float = 0.8     # plate recess behind the XIAO pad column (solder through the holes)
    fan_drop: float = 3.6       # under the stop the cores fan out down to here (plate notch depth)
    # hallway cores on the plate side: a ribbon under the top wall (4 rows), then one lane each down
    # the XIAO's radar-side edge. Body guides hold them there while the plate is off:
    core_d: float = 0.65        # UL2464 30 AWG core over insulation
    lane_first: float = 0.62    # first lane (5V) from the XIAO edge, centre
    guides: bool = True
    guide_t: float = 0.8        # hook plates / feet, channel walls
    guide_gap: float = 0.15     # cores to guide
    # hooks: two plates as wide as the plug and the USB cable leave room for (first print: 1.2 mm stems,
    # too thin to print well)
    chan_top: float = 1.2       # channel stops this far under the ribbon (room for the cores to turn down)

    # USB-C plug kept INSIDE the case (XIAO beside the radar, plug standing above it,
    # only the power cable leaves through the top, 3 mm from the wall)
    plug_inside: bool = True
    plug_l: float = 25.0        # rigid length from the receptacle face to the soft cable
    plug_w: float = 12.4        # USB-C overmold max 12.35 x 6.5
    plug_t: float = 6.6
    usb_cable_d: float = 4.0
    usb_cable_squeeze: float = 0.3
    wire_face: float = 0.8      # AWG30 wires soldered flat on the component side of the pads
    edge_rib: bool = True       # plate rib along the XIAO's antenna-side edge (PCB height only)
    rib_w: float = 1.0
    rib_clr: float = 0.15


class BoxXiao:
    def __init__(self, p: PX):
        self.p = p
        th = math.radians(p.yaw)
        self.th = th
        self.t = (math.cos(th), math.sin(th))
        self.n = (-math.sin(th), math.cos(th))
        c, s = math.cos(th), math.sin(th)

        # --- radar module position along the facet (s_c) and depth P
        half = p.ld_w / 2 + p.clr + p.ld_frame
        back_wall_side = p.face + p.ld_pcb + p.ld_back_parts + 0.3
        frame_top = p.face + p.ld_pcb + 0.5
        # wall-side end: board back corner and frame must stay in front of the lid
        s_board = (p.lid + 0.3 + back_wall_side * c) / s + p.ld_w / 2 + p.clr
        s_frame = (p.lid + 0.1 + frame_top * c) / s + half
        self.s_c = max(s_board, s_frame)
        s_end = self.s_c + half + 0.3                 # facet must reach past the frame
        self.P = round(s_end * s + 0.05, 2)
        # front corner: LD front-side corner clear of the front wall
        y_corner = (self.s_c + p.ld_w / 2 + p.clr) * s - p.face * c
        assert y_corner <= self.P - p.wall - 0.1, (y_corner, self.P)
        self.x_front = self.P * c / s                 # facet meets the front face

        # --- heights
        self.z_ld = p.wall + p.clr + p.ld_frame + p.ld_h / 2
        self.H = round(p.wall + p.ant_wall_gap + p.ant_l + p.feed_room + p.wall, 2)
        H = self.H
        self.ld_top = self.z_ld + p.ld_h / 2

        # --- XIAO (board plane parallel to the wall)
        self.x_y0 = p.lid + 0.2                       # back face of the PCB
        self.x_y1 = self.x_y0 + p.x_pcb
        # low-X edge (pads + wires) clear of the inner facet plane
        x_min = self.facet_inner_x(self.x_y1 + 1.0) + p.wire
        x_min = max(x_min, self.facet_inner_x(self.x_y1 + p.x_usb_h + 0.3) - (p.x_w / 2 - p.x_usb_w / 2))
        if p.plug_inside:
            # beside the radar (same heights), low on the plate; the plug stands above it
            # each XIAO part (offset of its low-X side from the board edge, height off the wall)
            # must clear the radar block at its own height; pad wires lie flat on the face
            parts = [(0.0, self.x_y1), (0.0, self.x_y1 + p.wire_face), (p.x_w - 14.81, self.x_y1 + 1.14),
                     (p.x_w - 14.48, self.x_y1 + p.x_parts), (p.x_w / 2 - p.x_usb_w / 2, self.x_y1 + p.x_usb_h)]
            x_min = max(self.ld_plan_max_x(yt + 0.3) + 0.3 - dx for dx, yt in parts)
            self.x_z0 = p.wall + 2.7                       # room for the plate tabs below
            self.x_z1 = self.x_z0 + p.x_h
            self.usb_yc = self.x_y1 + p.x_usb_h / 2
            self.rz = self.x_z1 + p.x_usb_over               # receptacle face
            assert self.rz + p.plug_l + 0.3 <= H - p.wall, (self.rz + p.plug_l, H - p.wall)
        else:
            self.x_z1 = H - p.usb_recess - p.x_usb_over    # top PCB edge
            self.x_z0 = self.x_z1 - p.x_h
        self.x_x0 = round(x_min, 2)
        self.x_x1 = self.x_x0 + p.x_w
        if not p.plug_inside:
            assert self.x_z0 > self.ld_top + 3.0, (self.x_z0, self.ld_top)

        # --- antenna on the far end wall
        ant_in = p.ant_skin + p.tape + p.ant_t         # from the outer end face
        self.Lx = round(self.x_x1 + p.keepout + ant_in + 0.05, 2)
        self.a_x1 = self.Lx - p.ant_skin - p.tape      # PCB face against the tape
        self.a_x0 = self.a_x1 - p.ant_t
        cav_y0, cav_y1 = p.lid, self.P - p.wall
        if p.cable and p.cable_pos == "coin_porte":
            self.a_y0 = cav_y1 - p.ant_wall_gap - p.ant_w          # antenna at the front
        else:
            self.a_y0 = (cav_y0 + cav_y1) / 2 - p.ant_w / 2
        self.a_z0 = p.wall + p.ant_wall_gap
        self.a_z1 = self.a_z0 + p.ant_l
        assert self.a_y0 - cav_y0 >= p.ant_wall_gap - 1e-6 and cav_y1 - (self.a_y0 + p.ant_w) >= p.ant_wall_gap - 1e-6

    # ------------------------------------------------------------ helpers
    def ld_plan_max_x(self, y_lim):
        """Largest X reached by the radar block (board, back parts, frame, lips, header)
        among plan points closer to the wall than y_lim."""
        from shapely.geometry import Polygon, box as sbox
        p = self.p
        co, si = math.cos(self.th), math.sin(self.th)
        hw = p.ld_w / 2 + p.clr
        back = p.face + p.ld_pcb
        elems = [(-hw - p.ld_frame, hw + p.ld_frame, p.face - 0.6, max(back + p.ld_back_parts, back + 1.0)),
                 (p.ld_w / 2 - 2.9, p.ld_w / 2, back, back + p.ld_header_back)]
        xm = -BIG
        for a0, a1, c0, c1 in elems:
            pts = [((self.s_c + a) * co + c * si, (self.s_c + a) * si - c * co) for a in (a0, a1) for c in (c0, c1)]
            poly = Polygon([pts[0], pts[1], pts[3], pts[2]]).convex_hull
            cut = poly.intersection(sbox(-BIG, -BIG, BIG, y_lim))
            if not cut.is_empty:
                xm = max(xm, cut.bounds[2])
        return xm

    def facet_inner_x(self, y):
        """x of the inner facet surface at height y (plan)."""
        s, c = math.sin(self.th), math.cos(self.th)
        return (y * c + self.p.face) / s

    def box(self, x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

    def F(self, shape, s_along, z):
        """Facet frame -> world: rotate by yaw about Z, origin on the outer face."""
        o = V(s_along * self.t[0], s_along * self.t[1], z)
        return shape.rotate(V(0, 0, 0), V(0, 0, 1), self.p.yaw).translate(o)

    def lbox(self, a0, a1, c0, c1, b0, b1, s_along=None, z=None):
        """Box in the LD facet frame: a along the face, c depth behind the outer face, b up."""
        s_along = self.s_c if s_along is None else s_along
        z = self.z_ld if z is None else z
        return self.F(cq.Solid.makeBox(a1 - a0, c1 - c0, b1 - b0, V(a0, -c1, b0)), s_along, z)

    def beyond_facet(self, depth):
        """Everything in front of the plane `depth` behind the outer facet."""
        return self.F(cq.Solid.makeBox(2 * BIG, BIG, 2 * BIG, V(-BIG, -depth, -BIG)), 0.0, 0.0)

    # ------------------------------------------------------------ build
    def outer(self):
        p = self.p
        pts = [(0, 0), (self.Lx, 0), (self.Lx, self.P), (self.x_front, self.P)]
        o = cq.Workplane("XY").polyline(pts).close().extrude(self.H).val()
        if p.chamfer:
            try:
                o = cq.Workplane(obj=o).edges().chamfer(p.chamfer).val()
            except Exception:
                o = cq.Workplane(obj=o).edges("not |Z").chamfer(p.chamfer).val()
        return o

    def build(self):
        p = self.p
        H, Lx, P = self.H, self.Lx, self.P
        outer = self.outer()
        self.outer_solid = outer
        cavity = self.box(-BIG, Lx - p.end, -BIG, P - p.wall, p.wall, H - p.wall).cut(self.beyond_facet(p.face))
        body = outer.cut(cavity)

        # radome window over the LD2410C (or open window)
        hw, hh = p.ld_w / 2, p.ld_h / 2
        c0 = -1.0 if p.open_window else p.skin
        win = self.lbox(-hw + 0.3, hw - 0.3, c0, p.face + 0.01, -hh + 0.4, hh - 0.4)
        win = win.fuse(self.lbox(hw - 3.0, hw + p.clr, c0, p.face + 0.01, -6.9, 6.9))   # header pin tails
        body = body.cut(win)

        ux = (self.x_x0 + self.x_x1) / 2
        self.usb_x = ux
        if p.plug_inside:
            # power cable slot through the top wall, open to the back rim
            rc = p.usb_cable_d / 2 + 0.2
            yc = self.usb_yc
            usb = self.box(ux - rc, ux + rc, -1.0, yc, H - p.wall - 1, H + 1).fuse(
                cq.Solid.makeCylinder(rc, p.wall + 2, V(ux, yc, H - p.wall - 1)))
            self.usb_slot = (ux - rc, ux + rc, yc + rc)
        else:
            # USB-C opening in the top wall, open to the back rim
            uw = p.x_usb_w + 0.6
            uy1 = self.x_y1 + p.x_usb_h + 0.4
            usb = cq.Workplane("XY").center(ux, (uy1 - 1.5) / 2).rect(uw, uy1 + 1.5).extrude(p.wall + 2) \
                .edges("|Z").fillet(0.8).val().translate(V(0, 0, H - p.wall - 1))
            self.usb_slot = (ux - uw / 2, ux + uw / 2, uy1)
        body = body.cut(usb)
        r_h = p.cable_d / 2 + p.cable_clr
        if p.cable_pos == "coin":
            cy = p.lid + p.cable_d / 2
            sn, cs = math.sin(self.th), math.cos(self.th)
            cx = (r_h + p.cable_skin + cs * cy) / sn
            assert cx + p.cable_d / 2 < self.x_x0 and cx + r_h < self.usb_slot[0] - 2.0, (cx, self.x_x0)
        elif p.cable_pos == "coin_porte":
            cx = self.Lx - p.cable_edge_x - r_h
            cy = p.cable_edge + r_h
            # jacket ends flush under the top wall: >= keepout from the antenna top end
            d = math.hypot(self.a_y0 - (cy + p.cable_d / 2), (self.H - p.wall) - self.a_z1)
            assert d >= p.keepout or not (p.cable and p.cable_hole), d
        else:
            # door side of the USB slot, clear of the top snap groove, >= keepout from the antenna
            cx = self.usb_slot[1] + p.cable_web + r_h
            cy = (p.lid - 0.15) + p.cable_web + r_h
            assert cx + p.cable_d / 2 <= self.a_x0 - p.keepout, (cx, self.a_x0)
        self.cable_xy = (cx, cy)

        # antenna pocket (1.0 mm skin), centred on the antenna
        ac = p.ant_clr
        pocket = self.box(Lx - p.end - 0.01, Lx - p.ant_skin, self.a_y0 - ac, self.a_y0 + p.ant_w + ac,
                          self.a_z0 - ac, self.a_z1 + ac)
        body = body.cut(pocket)

        # snap grooves near the back rim (top groove beside the USB slot), pry slot
        g0, g1, gd = 0.45, p.lid - 0.15, 0.4
        self.groove = (g0, g1)
        xin0 = self.facet_inner_x(g1) + 1.5
        top_x0 = self.usb_slot[1] + 1.2
        if p.cable and p.cable_hole and p.cable_pos == "coin_porte":
            r_h = p.cable_d / 2 + p.cable_clr
            self.top_spans = [(xin0, self.usb_slot[0] - 1.2), (top_x0, self.cable_xy[0] - r_h - 1.2)]
        elif p.cable and p.cable_pos == "coin_porte":
            self.top_spans = [(xin0, self.usb_slot[0] - 1.2), (top_x0, Lx - p.end - 1.0)]
        else:
            self.top_spans = [(top_x0, Lx - p.end - 1.0)]
        self.top_spans = [(a, b) for a, b in self.top_spans if b - a > 3.0]
        grooves = [self.box(xin0, Lx - p.end - 1.0, g0, g1, p.wall - gd, p.wall + 0.01)]
        grooves += [self.box(a, b, g0, g1, H - p.wall - 0.01, H - p.wall + gd) for a, b in self.top_spans]
        for g in grooves:
            body = body.cut(g)
        self.top_groove_x0 = top_x0
        # rebate along the inside of the rim: the plate's flange bears on its floor (Y = rim_t)
        sw = p.rim_w
        body = body.cut(self.box(-BIG, Lx - p.end + sw, -1.0, p.rim_t, p.wall - sw, H - p.wall + sw)
                        .cut(self.beyond_facet(p.face - sw)))
        pry_x = self.x_x1 - 3.0
        body = body.cut(self.box(pry_x - 2.0, pry_x + 2.0, -1.0, 0.9, -1.0, p.wall - gd + 0.01))

        feats = []
        # LD2410C pocket: frame, crush ribs on the long (vertical) sides, lips at the bottom
        pa, pb = hw + p.clr, hh + p.clr
        ld_back = p.face + p.ld_pcb
        top = ld_back + 0.5
        frame = self.lbox(-pa - p.ld_frame, pa + p.ld_frame, p.face - 0.1, top, -pb - p.ld_frame, pb + p.ld_frame) \
            .cut(self.lbox(-pa, pa, p.face - 0.2, top + 1, -pb, pb))
        feats.append(frame)
        for bc in (-6.0, 0.0, 6.0):
            for sgn in (1, -1):
                a0, a1 = sorted((sgn * (pa - 0.12), sgn * (pa + 0.1)))
                feats.append(self.lbox(a0, a1, p.face - 0.1, top, bc - 0.4, bc + 0.4))
        for sgn in (1, -1):
            a0, a1 = sorted((sgn * 2.0, sgn * (pa + p.ld_frame)))
            feats.append(self.lbox(a0, a1, ld_back + 0.1, ld_back + 1.0, -pb - p.ld_frame, -hh + 0.55))

        # XIAO: fingers from the facet / front wall onto the can (y stop), clear of the pads
        can_x0 = self.x_x1 - 14.48
        can_x1 = self.x_x1 - 3.28
        fz0 = self.x_z0 + 7.0
        y_can = self.x_y1 + p.x_parts + 0.15
        if p.plug_inside:
            # beside the radar: only right of it; one finger on the can, one on the USB receptacle
            x_free = self.ld_plan_max_x(BIG) + 0.4
            fa = max(x_free, can_x0 + 0.5)
            assert fa + 2.0 <= can_x1 - 0.3, (fa, can_x1)
            ux1 = (self.x_x0 + self.x_x1) / 2 + p.x_usb_w / 2
            y_usb = self.x_y1 + p.x_usb_h + 0.15
            self.fingers = [(fa, y_can, fz0), (ux1 - 2.4, y_usb, self.x_z0 + 17.0)]
            assert ux1 - 2.4 >= x_free
        else:
            self.fingers = [(fx, y_can, fz0) for fx in (can_x0 + 1.2, can_x1 - 3.2)]
        for fx, fy, fz in self.fingers:
            feats.append(self.box(fx, fx + 2.0, fy, P - p.wall + 0.5, fz, fz + 4.0))

        inner = outer.cut(win)
        for f in feats:
            body = body.fuse(f.intersect(inner))
        # hallway cable gland, inside: boss under the top wall, jacket bore from the flat top down to
        # the stop lip, core hole through the lip; the lip bottom sits where the cores clear the antenna
        cx, cy = self.cable_xy
        if p.cable and p.cable_hole:
            rb = p.bore_d / 2
            dy = self.a_y0 - (cy + p.core_hole_dy + p.core_hole_d / 2)
            dj = self.a_y0 - (cy + p.cable_d / 2)                        # jacket end, too
            z_lip = max(self.a_z1 + math.sqrt(max(p.keepout ** 2 - dy ** 2, 0.0)) + 0.05,
                        self.a_z1 + math.sqrt(max(p.keepout ** 2 - dj ** 2, 0.0)) + 0.05 - p.lip)
            self.lip_z = z_lip
            rboss = rb + p.boss_wall
            boss = cq.Solid.makeCylinder(rboss, H - p.wall + 0.01 - z_lip, V(cx, cy, z_lip)) \
                .intersect(self.box(-BIG, Lx, 0, BIG, -BIG, BIG))
            bore = cq.Solid.makeCylinder(rb, H + 1 - (z_lip + p.lip), V(cx, cy, z_lip + p.lip)) \
                .fuse(cq.Solid.makeCone(rb, rb + p.entry_cs, p.entry_cs + 0.01, V(cx, cy, H - p.entry_cs)))
            core = cq.Solid.makeCylinder(p.core_hole_d / 2, p.lip + 0.02, V(cx, cy + p.core_hole_dy, z_lip - 0.01))
            body = body.fuse(boss).cut(bore).cut(core)
            self.jacket_end_z = z_lip + p.lip
            self.boss_r = rboss
            if p.guides and p.plug_inside and p.cable_pos == "coin_porte":
                body = body.fuse(self.core_guides().intersect(outer))
        self.body = body.clean()

        # ------------------------------------------------ wall plate (lid)
        sg, sw, fg = p.snap_gap, p.rim_w, p.rim_gap
        lid = self.box(-BIG, Lx - p.end - sg, 0.0, p.lid, p.wall + sg, H - p.wall - sg) \
            .cut(self.beyond_facet(p.face + sg))
        # flange in the rebate: stops the plate flush with the rim
        lid = lid.fuse(self.box(-BIG, Lx - p.end + sw - fg, 0.0, p.rim_t, p.wall - sw + fg, H - p.wall + sw - fg)
                       .cut(self.beyond_facet(p.face - sw + fg)))
        lid = lid.cut(self.box(-BIG, 0.0, -1, p.lid + 1, -1, H + 1))
        sx0, sx1, _ = self.usb_slot
        if p.plug_inside:
            # tongue closing the cable slot and pinching the cable; recess behind the plug
            ty = self.usb_yc - p.usb_cable_d / 2 + p.usb_cable_squeeze
            lid = lid.fuse(self.box(sx0 + 0.15, sx1 - 0.15, 0.0, ty, H - p.wall - 0.2, H - 0.25))
            dip = p.lid + 0.15 - (self.usb_yc - p.plug_t / 2)
            self.plate_dip = round(max(dip, 0.0), 2)
            if dip > 0:
                lid = lid.cut(self.box(ux - p.plug_w / 2 - 0.3, ux + p.plug_w / 2 + 0.3, p.lid - dip, p.lid + 0.1,
                                       self.rz - 0.4, self.rz + p.plug_l + 0.3))
        else:
            # tongue filling the USB slot behind the board
            lid = lid.fuse(self.box(sx0 + 0.15, sx1 - 0.15, 0.0, p.lid, H - p.wall - 0.2, H - 0.25))
        # snap ridges
        spans = [(p.wall + sg, -1, xin0 + 0.3, Lx - p.end - 1.3)]
        spans += [(H - p.wall - sg, 1, a + 0.3, b - 0.3) for a, b in self.top_spans]
        sh = p.snap_h
        for (z_in, sgn, x0, x1) in spans:
            prof = [(g0 + 0.1, 0.0), (g0 + 0.1 + sh, sh), (g1 - 0.1 - sh, sh), (g1 - 0.1, 0.0)]
            ridge = cq.Workplane("YZ").polyline([(y, z_in + sgn * dz) for y, dz in prof]) \
                .close().extrude(x1 - x0).val().translate(V(x0, 0, 0))
            lid = lid.fuse(ridge)
        # corner notch in the plate: the hallway wires turn 90 deg here and run along it
        if p.cable and p.cable_hole and p.cable_pos == "coin_porte":
            r_h = p.cable_d / 2 + p.cable_clr
            lid = lid.cut(self.box(self.cable_xy[0] - (p.bore_d / 2 + p.boss_wall) - 0.6, BIG, -1, p.lid + 1,
                                   self.lip_z - p.fan_drop, H))
        # tabs under the XIAO bottom edge (carry the USB plug-in force)
        for tx in (self.x_x0 + 2.0, self.x_x1 - 7.0):
            lid = lid.fuse(self.box(tx, tx + 3.0, p.lid - 0.01, self.x_y1 - 0.1, self.x_z0 - 2.5, self.x_z0 - 0.15))
        # rib along the antenna-side edge: locates the board along X (the radar block bounds the
        # other side). No higher than the PCB, so it never touches the pads or the wires on them.
        if p.plug_inside and p.edge_rib:
            lid = lid.fuse(edge_rib(self.x_x1 + p.rib_clr, +1, p.rib_w, p.lid - 0.01, self.x_y1 - 0.1,
                                    self.x_z0 + 1.5, self.x_z1 - 1.5))
        # recess behind the XIAO's pad column: wires go through the holes and are soldered on the
        # component side; the cut ends and solder on the back must not lift the board
        if p.plug_inside and p.pad_relief:
            lid = lid.cut(self.box(self.x_x0 - 0.3, self.x_x0 + 2.6, p.lid - p.pad_relief, p.lid + 0.01,
                                   self.x_z0 + 0.3, self.x_z1 - 0.3))
        lid = lid.cut(self.screw_holes())
        self.lid = lid.clean()
        return self.body, self.lid

    def screw_holes(self):
        p = self.p
        xs = (self.x_x0 + self.x_x1) / 2
        if p.plug_inside:
            # one behind the XIAO, one on the plate beside the plug
            lo = (p.lid * math.cos(self.th) + p.face + 0.12) / math.sin(self.th) + 3.4 + 0.5
            hi = xs - p.plug_w / 2 - 0.3 - 3.4 - 0.5
            top = ((lo + hi) / 2, self.H - 12.0) if hi >= lo else (xs, self.x_z1 - 6.0)
            self.screw_xz = [(round(xs, 1), round(self.x_z0 + 6.0, 1)), (round(top[0], 1), round(top[1], 1))]
        else:
            self.screw_xz = [(round(xs, 1), 9.0), (round(xs, 1), round(self.H - 12.0, 1))]
        hs = []
        for x, z in self.screw_xz:
            hs.append(cq.Solid.makeCylinder(1.7, p.lid + 2, V(x, -1, z), V(0, 1, 0)))
            hs.append(cq.Solid.makeCone(1.7, 3.4, 1.7, V(x, p.lid - 1.7 + 0.01, z), V(0, 1, 0)))
        return hs[0].fuse(*hs[1:])

    # ------------------------------------------------------------ modules
    def ld_module(self, ld_step=None):
        p = self.p
        if not ld_step:
            return self.lbox(-p.ld_w / 2, p.ld_w / 2, p.face, p.face + p.ld_pcb, -p.ld_h / 2, p.ld_h / 2)
        ld = cq.importers.importStep(ld_step).val()
        # model: x along 22, y thickness (antenna face +3.49), z along 16 (header at -z)
        # -> facet frame: 22 vertical (b), 16 along the face with the header at +a
        ld = ld.rotate(V(0, 0, 0), V(0, 1, 0), -90)
        ld = ld.translate(V(0, -(p.face + 3.49), 0))
        keep = cq.Solid.makeBox(40, (p.face + p.ld_pcb + p.ld_header_back) - (p.face - 0.6), 40,
                                V(-20, -(p.face + p.ld_pcb + p.ld_header_back), -20))
        return self.F(ld.intersect(keep), self.s_c, self.z_ld)

    def xiao(self):
        """Approximate XIAO ESP32-S3, components toward the room, USB-C up.
        Front view x (from the viewer's left) maps to world X = x_x1 - xf."""
        p = self.p
        X1, z0, y1 = self.x_x1, self.x_z0, self.x_y1

        def fv(xf0, xf1, yb0, yb1, h):
            return self.box(X1 - xf1, X1 - xf0, y1, y1 + h, z0 + yb0, z0 + yb1)
        pcb = self.box(self.x_x0, self.x_x1, self.x_y0, y1, z0, self.x_z1)
        can = fv(3.28, 14.48, 2.0, 15.3, p.x_parts)
        usb = fv(8.89 - p.x_usb_w / 2, 8.89 + p.x_usb_w / 2, p.x_h - p.x_usb_l + p.x_usb_over,
                 p.x_h + p.x_usb_over, p.x_usb_h)
        ufl = fv(4.04 - 1.3, 4.04 + 1.3, 1.73 - 1.3, 1.73 + 1.3, 2.5)          # mated plug
        btb = fv(11.05 - 3.76, 11.05 + 3.76, 1.73 - 1.49, 1.73 + 1.49, 1.14)
        return pcb.fuse(can, usb, ufl, btb)

    def antenna(self):
        p = self.p
        pcb = self.box(self.a_x0, self.a_x1, self.a_y0, self.a_y0 + p.ant_w, self.a_z0, self.a_z1)
        tape = self.box(self.a_x1, self.Lx - p.ant_skin, self.a_y0 + 0.7, self.a_y0 + p.ant_w - 0.7,
                        self.a_z0 + 4, self.a_z1 - 4)
        return pcb, tape

    def modules(self, ld_step=None):
        pcb, tape = self.antenna()
        return {"ld2410c": self.ld_module(ld_step), "xiao": self.xiao(), "antenna": pcb, "tape": tape}

    def envelopes(self):
        """Volumes that must stay empty of plastic (wires, plug, coax bend)."""
        p = self.p
        H = self.H
        return {
            "xiao_wires": (self.box(self.x_x0, self.x_x0 + 2.0, self.x_y1, self.x_y1 + p.wire_face, self.x_z0, self.x_z1)
                           if p.plug_inside else
                           self.box(self.x_x0 - p.wire, self.x_x0, self.x_y0, self.x_y1 + 1.0, self.x_z0, self.x_z1)),
            **self.usb_envelopes(),
            "coax_bend": self.box(self.a_x0 - 4.0, self.a_x1, self.a_y0, self.a_y0 + p.ant_w, self.a_z1,
                                  self.a_z1 + p.feed_room - 0.3),
            "ld_header": self.lbox(p.ld_w / 2 - 2.9, p.ld_w / 2, p.face + p.ld_pcb,
                                   p.face + p.ld_pcb + p.ld_header_back, -6.6, 6.6),
        } | ({"cable_couloir": self.cable()} if self.p.cable and self.p.cable_hole else {}) | (
            {"fils_couloir": self.fils_couloir()}
            if self.p.cable and self.p.cable_hole and self.p.cable_pos == "coin_porte" else {})

    def usb_envelopes(self):
        p = self.p
        H, ux = self.H, self.usb_x
        if not p.plug_inside:
            return {"usb_plug": self.box(ux - 4.2, ux + 4.2, self.x_y1 + p.x_usb_h / 2 - 1.3,
                                         self.x_y1 + p.x_usb_h / 2 + 1.3, H - p.usb_recess, H + 6.5)}
        yc = self.usb_yc
        return {
            "usb_overmold": self.box(ux - p.plug_w / 2, ux + p.plug_w / 2, yc - p.plug_t / 2, yc + p.plug_t / 2,
                                     self.rz, self.rz + p.plug_l),
            "usb_shell": self.box(ux - 4.15, ux + 4.15, yc - 1.25, yc + 1.25, self.rz - 6.5, self.rz),
        }

    def usb_cable(self):
        p = self.p
        return cq.Solid.makeCylinder(p.usb_cable_d / 2, self.H + 10 - (self.rz + p.plug_l),
                                     V(self.usb_x, self.usb_yc, self.rz + p.plug_l))

    def ribbon(self):
        """Where the hallway cores lie against the plate: (y0, y1) off the wall, ribbon (z0, z1) under
        the top wall (4 rows), lanes (x0, x1) beside the XIAO's radar-side edge (4 columns)."""
        p = self.p
        k = p.core_d
        ztop = self.H - p.wall
        xl = self.x_x0 - p.lane_first
        return dict(y=(p.lid, p.lid + k + 0.04), z=(ztop - 4 * k - 0.3, ztop - 0.28),
                    x=(xl - 3 * k - k / 2, xl + k / 2), lanes=[xl - i * k for i in range(4)])

    def core_guides(self):
        """Hallway cores, satellite version: they are laid in from the open back before the plate goes on.
          - 2 hooks under the top wall, either side of the USB plug: a plate in front of the ribbon (as wide
            as the USB cable and the rising cores allow above the plug) and a foot under the ribbon (beside
            the plug, which stands just under it); the wall plate closes the hook;
          - a channel down the XIAO's radar-side edge, above the board: a wall on the radar side (from
            the facet), a lip in front, a wall on the XIAO side; open toward the plate.
        Print (facet down): the hooks grow sideways off the top wall, the channel off the facet; every
        face leans 45 deg at most."""
        p = self.p
        t, g = p.guide_t, p.guide_gap
        r = self.ribbon()
        y0, y1 = r["y"]
        ztop = self.H - p.wall
        ys0, ys1 = y1 + g, y1 + g + t                       # stems / lip, in front of the cores
        yf0 = p.lid + g                                     # feet / side walls: up to the plate (+ gap)
        # hooks: clear of the plug (x) and of the cores rising from the gland (x)
        x_plug0, x_plug1 = self.usb_x - p.plug_w / 2, self.usb_x + p.plug_w / 2
        x_rise = self.cable_xy[0] - self.boss_r - 0.6 - 0.66 * 3 - 0.33
        x_turn = r["x"][1] + 0.6
        zf1 = r["z"][0] - g
        # above the plug top only the USB cable (Ø usb_cable_d) is in the way of the plates
        z_plug = self.rz + p.plug_l + 0.2
        x_cab0, x_cab1 = self.usb_x - p.usb_cable_d / 2 - 0.4, self.usb_x + p.usb_cable_d / 2 + 0.4
        hooks, self.hooks, self.hook_plates = [], [], []
        for fa, fb, pa_, pb_ in ((x_plug1 + 0.3, x_rise - 0.2, x_cab1, x_rise - 0.2),
                                 (x_turn + 0.2, x_plug0 - 0.3, x_turn + 0.2, x_cab0)):
            assert fb - fa >= 1.2 and z_plug < r["z"][1] - 1.0, (fa, fb, z_plug)
            low = self.box(fa, fb, ys0, ys1, zf1 - t, ztop + 0.01)          # beside the plug, down to the foot
            plate = self.box(pa_, pb_, ys0, ys1, z_plug, ztop + 0.01)       # over the plug
            foot = self.box(fa, fb, yf0, ys1, zf1 - t, zf1)
            hooks.append(low.fuse(plate).fuse(foot))
            self.hooks.append((round(fa, 2), round(fb, 2)))
            self.hook_plates.append((round(pa_, 2), round(pb_, 2)))
        # channel
        cx0, cx1 = r["x"][0] - g, r["x"][1] + g
        zc0, zc1 = self.x_z1 + 0.8, r["z"][0] - p.chan_top
        x_f = self.facet_inner_x(ys1) - 0.5                 # into the facet
        side_r = self.box(x_f, cx0, yf0, ys1, zc0, zc1)
        lip = self.box(x_f, cx1 + t, ys0, ys1, zc0, zc1)
        side_x = self.box(cx1, cx1 + t, yf0, ys1, zc0, zc1)
        chan = side_r.fuse(lip).fuse(side_x)
        self.channel = dict(x=(round(cx0, 2), round(cx1, 2)), z=(round(zc0, 2), round(zc1, 2)))
        return chan.fuse(*hooks)

    def fils_couloir(self):
        """Hallway wires: 90 deg turn under the corner hole, along the plate under the top wall,
        then down the XIAO's pad edge (4 lanes)."""
        p = self.p
        H = self.H
        if p.plug_inside:
            r = self.ribbon()
            y0, y1 = r["y"][0] + 0.02, r["y"][1] - 0.02
            down = self.box(r["x"][0], r["x"][1], y0, y1, self.x_z0 + 7.0, r["z"][1])
            if hasattr(self, "lip_z"):
                # out under the stop of the inside gland, beside the boss, then up into the ribbon
                cx = self.cable_xy[0]
                x_b = cx - self.boss_r - 0.3
                turn = self.box(x_b - 0.3, cx + 0.7, p.lid - 0.9, p.lid + 0.55, self.lip_z - p.fan_drop + 0.2,
                                self.lip_z - 0.05)
                run = self.box(r["x"][0], x_b, y0, y1, r["z"][0], r["z"][1])
                return run.fuse(turn).fuse(down)
            run = self.box(r["x"][0], self.cable_xy[0], y0, y1, r["z"][0], r["z"][1])
            return run.fuse(down)
        return self.box(self.x_x1 + 0.15, self.cable_xy[0], p.lid + 0.05, p.lid + 0.55,
                        H - p.wall - 1.0, H - p.wall - 0.05)

    def cable(self):
        """The 2.5 mm hallway cable, from above the top down to the stop lip."""
        p = self.p
        cx, cy = self.cable_xy
        z0 = self.jacket_end_z
        return cq.Solid.makeCylinder(p.cable_d / 2, self.H + 8 - z0, V(cx, cy, z0))

    def report(self):
        p = self.p
        return {
            "name": p.name, "yaw": p.yaw,
            "outer_LxPxH": [self.Lx, self.P, self.H],
            "facet_len": round(self.P / math.sin(self.th), 2), "x_front": round(self.x_front, 2),
            "ld_s_c": round(self.s_c, 2), "ld_z": [round(self.z_ld - p.ld_h / 2, 2), round(self.ld_top, 2)],
            "xiao_x": [self.x_x0, round(self.x_x1, 2)], "xiao_z": [round(self.x_z0, 2), round(self.x_z1, 2)],
            "usb_x": round(self.usb_x, 2),
            "plug_z": [round(self.rz, 2), round(self.rz + p.plug_l, 2)] if p.plug_inside else None,
            "usb_yc": round(self.usb_yc, 2) if p.plug_inside else None,
            "cable_xy": [round(self.cable_xy[0], 2), round(self.cable_xy[1], 2)],
            "antenna_x": [round(self.a_x0, 2), round(self.a_x1, 2)],
            "antenna_y": [round(self.a_y0, 2), round(self.a_y0 + p.ant_w, 2)],
            "antenna_z": [round(self.a_z0, 2), round(self.a_z1, 2)],
            "screws_xz": self.screw_xz,
            "plate_fit": {"snap_gap": p.snap_gap, "ridge_h": p.snap_h, "groove_d": 0.4,
                          "snap_interference": round(p.snap_h - p.snap_gap, 2),
                          "flange_t": p.rim_t, "flange_overlap": round(p.rim_w - p.rim_gap + p.snap_gap, 2)},
            "hooks_x": getattr(self, "hooks", None), "hook_plates_x": getattr(self, "hook_plates", None),
        }


if __name__ == "__main__":
    b = BoxXiao(PX())
    b.build()
    print(json.dumps(b.report()))
