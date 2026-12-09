"""Hallway-end enclosure: Seeed XIAO ESP32-S3 + HLK-LD2450 + Airgain N2420 Wi-Fi antenna.

Mounted ~2.5 m high in the wall / ceiling corner at the end of the hallway,
looking down the hallway toward the living room.

Layout (side view = trapezoid, extruded along the wall):
  - radar facet tilted `tilt` degrees down, LD2450 landscape (44 mm along the
    wall) behind a 0.8 mm radome;
  - XIAO flat against the wall plate, on its side (USB-C toward one end wall),
    components toward the room. The USB-C plug stays INSIDE the case; only the
    cable leaves, through a slot in the end wall, close to the wall, clamped by
    a tongue of the wall plate;
  - radar wires: from the LD2450 pads (header removed, wires through the holes from the
    back, soldered on the antenna side) to the round holes of the XIAO's bottom pin column
    (in from the component side, cut flush underneath, plate recess behind the column).
    They run as a vertical stack in front of the plug: 5V lowest, then GND, RX, TX, so
    that none crosses another at either end. Wire guide: a shelf of the wall plate under
    the stack, engaged as the plate goes on (its chamfered front edge scoops a sagging wire
    up); it keeps the wires > 5 mm above the antenna. (A comb at the XIAO pins was tried:
    with the XIAO front posts it leaves no way in for the radar.)
  - N2420 flat in a pocket of the bottom wall (1.0 mm skin), facing the floor,
    >= 5 mm from the boards, the plug and the wires (Airgain). The top face sits
    against the ceiling, so the antenna cannot go there.
  - XIAO front stops: two ribs from the radar facet (above the radar frame) to the top
    wall, their back face on the shield can. Joined to the facet, they print from the bed
    up (a stop hanging from the top wall alone would start in mid-air).

Version B (satellite=True): also the hub of a bedroom corner satellite (LD2410C on a 4-core
Ø 2.5 mm cable). The cable comes along the wall / ceiling corner and enters the -X end wall in
its top-back corner, above the USB cable, through a slot open toward the wall: the jacket is
laid in from the back once everything is soldered, and a tongue of the plate pinches it. Inside,
a seat (room-side lip) holds the jacket up to a stop that lets only the cores through.
  - satellite TX / RX: over the plug, under the top wall, on a ledge of the wall plate, to the
    round holes of D0 / D1 (top pin row, next to the USB);
  - satellite 5V / GND: forward over the plug to the LD2450's 5V / GND holes, beside the radar's
    own wires (the XIAO's 5V / GND pads are on its bottom edge, 5 mm from the antenna: no room).

Frames
  World: X along the wall, Y out of the wall, Z up. Wall Y = 0, bottom Z = 0,
         ceiling Z = H. Seen from the hallway (facing the case) +X is on the
         LEFT; this build has the USB cable leaving on the viewer's RIGHT (-X).
  Facet: x = X, y = outward normal of the radar face, z = up the slope (sigma),
         origin on the outer face at the bottom edge (Y = Db, Z = 0).
         depth d behind the outer face is y = -d. A proper rotation about X.
"""
import json
import math
from dataclasses import dataclass

import cadquery as cq

V = cq.Vector
BIG = 400.0


@dataclass
class PC:
    name: str = "hallway-end"
    tilt: float = 25.0          # radar face tilted down, deg
    wall: float = 1.6           # top, end walls
    bottom: float = 2.0         # bottom wall: 1.0 antenna pocket + 1.0 skin
    face: float = 1.8           # radar facet wall; LD2450 rests on it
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

    # HLK-LD2450 (STEP: P. Laurey, besi/kicad-ld2450): 44 x 15, PCB 1.25,
    # 0.8 mm parts on the antenna side; back: white 1.25 mm socket at one end
    # (4.55 tall), 2.0 mm header holes at the other end (header removed, wires
    # soldered flush).
    ld_l: float = 44.0
    ld_h: float = 15.0
    ld_pcb: float = 1.25
    ld_front_parts: float = 0.8
    ld_socket_u: tuple = (12.6, 20.75)
    ld_socket_w: float = 4.6
    ld_socket_h: float = 4.55
    ld_header_u: tuple = (-18.9, -14.9)
    ld_header_w: float = 4.0
    ld_solder: float = 1.4      # solder joints + AWG30 wires behind the header holes
    ld_margin: float = 0.9      # PCB edge band the frame / lips may touch
    ld_frame: float = 1.0

    # Seeed XIAO ESP32-S3
    x_w: float = 17.78
    x_h: float = 21.135
    x_pcb: float = 1.2
    x_parts: float = 2.8
    x_usb_h: float = 3.3
    x_usb_w: float = 8.94
    x_usb_l: float = 7.35
    x_usb_over: float = 1.51
    wire_face: float = 0.5      # solder joints on the component side of the wired pads
    pad_relief: float = 0.8     # plate recess behind the XIAO bottom pin column (wire ends cut flush)

    # radar wires: vertical stack in front of the plug, then each drop into its XIAO pin
    run_y: float = 9.3          # stack centre, off the wall
    lane_dz: float = 0.7        # stack pitch (cores 0.64 over insulation)
    lane_up: float = 1.2        # lowest lane above the XIAO hole row
    # LD2450 pads used, in the module frame before the 180 deg turn (x, z): header at +x
    ld_pads_xz: tuple = (("5V", 15.9, 3.52), ("GND", 15.9, -2.48), ("RX", 17.9, 3.52), ("TX", 17.9, 1.52))
    # stack order (bottom first) and XIAO pin of each wire (right column, row from the 5V end)
    wires: tuple = (("5V", "5V", 0), ("GND", "GND", 1), ("RX", "D10", 3), ("TX", "D9", 4))

    guides: bool = True         # shelf of the wall plate under the wire stack
    shelf_t: float = 1.0
    shelf_gap: float = 0.1      # lowest core to the shelf
    shelf_x: tuple = (-18.6, -0.6)
    shelf_y1: float = 10.4      # shelf front edge (chamfered: it scoops sagging wires up as the plate goes on)

    # XIAO front stops: ribs from the facet to the top wall (see the docstring)
    post_rib_slope: float = 0.33    # underside rises toward the facet (prints from the facet, <= 45 deg)

    # version B: bedroom satellite cable (4 x 30 AWG, Ø 2.5) into the -X end wall, top-back corner
    satellite: bool = False
    sat_d: float = 2.5
    sat_clr: float = 0.1            # slot radius = jacket radius + this
    sat_gap: float = 0.2            # jacket to the plate and to the top wall
    sat_in: float = 4.0             # jacket inside the end wall, up to the stop
    sat_stop: float = 0.8           # stop web
    sat_slot: float = 0.9           # core slot of the stop: half height, and depth past the jacket centre
    sat_lip: float = 0.8            # seat lip on the room side of the jacket
    sat_squeeze: float = 0.3        # plate tongue into the jacket
    sat_core_r: float = 0.33        # core radius over insulation
    sat_lane_z: float = 25.4        # data cores under the top wall
    sat_lane_y: tuple = (4.8, 5.55) # D0 core, D1 core (D1 outside: no crossing at the drops)
    sat_pins: tuple = (("TX", "D0", 0), ("RX", "D1", 1))   # satellite TX -> D0 (GPIO1), RX -> D1 (GPIO2)
    ledge_x: tuple = (-19.5, -0.6)  # plate ledge under the data cores, above the plug
    ledge_y1: float = 6.4
    ledge_gap: float = 0.3          # to the plug top

    # USB-C cable: the plug (overmold + rigid boot) stays inside
    plug_l: float = 25.0        # rigid length from the receptacle face to the soft cable
    plug_w: float = 12.4        # USB-C overmold max 12.35 x 6.5
    plug_t: float = 6.6
    plug_gap: float = 0.3
    usb_cable_d: float = 4.0
    usb_slot_clr: float = 0.05  # slot radius = cable radius + this (0.2 in the first print: loose)
    usb_cable_squeeze: float = 0.3

    # Airgain N2420 on 1.6 mm tape
    ant_l: float = 47.8
    ant_w: float = 7.4
    ant_t: float = 0.5
    tape: float = 1.6
    ant_clr: float = 0.3
    ant_skin: float = 1.0
    keepout: float = 5.0
    ant_wall_gap: float = 1.6
    feed_room: float = 4.0      # coax bend at the feed end (+X)


# thin-cable variant: Apple 60W USB-C Charge Cable (woven, 1 m), 3.2 to 3.3 mm over the braid; its plug is
# shorter than plug_l, which only leaves more room inside (the XIAO is held by the plate, not by the plug)
THIN_CABLE = {"usb_cable_d": 3.3}


class BoxCX:
    def __init__(self, p: PC):
        self.p = p
        t = math.radians(p.tilt)
        self.s, self.c, self.tn = math.sin(t), math.cos(t), math.tan(t)

        # --- along the wall: the antenna sets the inner length
        self.Lin = p.ant_wall_gap + p.ant_l + p.feed_room + 2 * p.ant_clr
        self.Lo = round(self.Lin + 2 * p.wall, 2)
        hx = self.Lo / 2
        self.xin = hx - p.wall
        assert p.ld_l + 2 * (p.clr + p.ld_frame) <= self.Lin

        # --- antenna (world)
        self.a_x0 = -hx + p.wall + p.ant_clr + p.ant_wall_gap
        self.a_x1 = self.a_x0 + p.ant_l
        self.a_y0 = p.lid + p.ant_wall_gap
        self.a_y1 = self.a_y0 + p.ant_w
        self.a_z0 = p.ant_skin + p.tape
        self.a_z1 = self.a_z0 + p.ant_t

        # --- XIAO on the wall plate, USB toward -X, plug inside
        self.x_y0 = p.lid + 0.2
        self.x_y1 = self.x_y0 + p.x_pcb
        self.X_r = -self.xin + p.plug_gap + p.plug_l              # receptacle face
        self.x_u0 = self.X_r + p.x_usb_over                        # PCB, USB end
        self.x_u1 = self.x_u0 + p.x_h
        assert self.x_u1 <= self.xin - 2.0, (self.x_u1, self.xin)
        self.z0 = self.a_z1 + p.keepout + 0.05                     # pad wires lie on the face, inside
        self.z1 = self.z0 + p.x_w
        self.usb_yc = self.x_y1 + p.x_usb_h / 2
        self.usb_zc = self.z1 - 8.89
        self.H = round(self.z1 + 0.3 + p.wall, 2)
        assert self.usb_zc - p.plug_w / 2 - self.a_z1 >= p.keepout

        self.ld_front = p.face
        self.ld_back = p.face + p.ld_pcb
        # XIAO front stops hanging from the top wall onto the shield can. Wedge-shaped
        # (wider at the bottom) so they print without support, radar face on the bed.
        # both on the can, the second one clear of the radar's white socket (it passes beside it on
        # the radar's way in, along the facet axis)
        self.posts_x = (self.x_u1 - 15.3 + 1.65, min(self.x_u1 - 2.0 - 2.5, p.ld_socket_u[0] - 1.2 - 0.6))
        self.post_y = self.x_y1 + p.x_parts + 0.15
        self.post_zb = self.z1 - 3.28 - 3.3
        self.post_wt = 1.6
        self.post_wb = self.post_wt + (self.H - p.wall - self.post_zb) * math.tan(math.radians(30))
        self.solve()
        if p.satellite:
            r = p.sat_d / 2
            self.sat_y = p.lid + p.sat_gap + r
            self.sat_z = self.H - p.wall - p.sat_gap - r
            assert self.sat_z - r - (self.usb_zc + p.plug_w / 2) >= 0.25, "jacket on the plug"
            self.sat_x0 = -self.xin + p.sat_in                     # jacket end, stop face
            self.sat_x1 = self.sat_x0 + p.sat_stop

    # ------------------------------------------------------------ layout
    def lane_z(self, k):
        """Height of stack lane k (0 = 5V, then GND, RX, TX)."""
        return self.z0 + 1.27 + self.p.lane_up + k * self.p.lane_dz

    def ld_pads(self, d=None):
        """LD2450 pads used: world point on the back face (d = None) or at depth d behind the outer face."""
        p = self.p
        d = self.ld_back if d is None else d
        out = {}
        for k, x, z in p.ld_pads_xz:
            y_, z_ = self.P(self.sL + p.ld_h / 2 - z, d, self.Db)
            out[k] = (-x, y_, z_)
        return out

    def xiao_holes(self):
        """XIAO round holes of the wired pins (component side): name -> world point."""
        p = self.p
        out = {}
        for k, pin, row in p.wires:
            out[pin] = (self.x_u1 - (18.19 - 2.54 * row), self.x_y1, self.z0 + 1.27)
        if p.satellite:
            for k, pin, row in p.sat_pins:
                out[pin] = (self.x_u1 - (18.19 - 2.54 * row), self.x_y1, self.z1 - 1.27)
        return out

    def sat_plan(self):
        """Corner points of each satellite core, from the jacket end (stop face) to its hole:
        TX / RX to the XIAO D0 / D1 holes, 5V / GND to the LD2450 5V / GND holes (back face)."""
        p = self.p
        holes, pads = self.xiao_holes(), self.ld_pads()
        n = (0.0, self.c, -self.s)                       # out of the radar face
        t = (0.0, self.s, self.c)                        # up the radar face
        y0, z0, xs, xe = self.sat_y, self.sat_z, self.sat_x0, self.sat_x1
        q = 0.36
        zl = p.sat_lane_z
        out = {}
        # bundle at the stop: TX back-top, RX front-top (data up to the lanes), GND back-bottom, 5V front-bottom
        for (k, pin, row), yl in zip(p.sat_pins, p.sat_lane_y):
            h = holes[pin]
            dy, xt = (-q, xe + 0.9) if k == "TX" else (q, xe + 0.4)     # RX (in front) turns out first
            out[k] = [(xs, y0 + dy, z0 + q), (xt, y0 + dy, z0 + q), (xe + 5.0, yl, zl), (h[0] - 1.2, yl, zl),
                      (h[0], yl, zl - 0.3), (h[0], h[1] + 1.4, h[2]), h]
        # 5V comes down beside the radar's GND wire (which drops from the GND pad in the plane of the
        # pad column), on the +X side; GND comes down onto its pad from above
        for k, dy, mid, sx in (("5V", q, [(-21.0, 9.6, 24.0)], 1.0), ("GND", -q, [(-20.6, y0 - q + 0.2, 24.1),
                                                                                (-20.0, 9.6, 24.3)], 0.0)):
            a = pads[k]
            pre = tuple(a[i] - n[i] * 1.0 + t[i] * 0.9 + (0.5 * sx if i == 0 else 0.0) for i in range(3))
            far = tuple(a[i] - n[i] * 2.6 + t[i] * 3.0 + (1.6 * sx if i == 0 else 0.0) for i in range(3))
            out[k] = [(xs, y0 + dy, z0 - q), (xe + 0.6, y0 + dy, z0 - q)] + mid + [far, pre, a]
        return out

    def wire_plan(self):
        """Corner points of each radar wire, LD pad (back face) -> stack lane -> XIAO hole."""
        p = self.p
        n = (0.0, self.c, -self.s)                       # out of the radar face
        pads, holes = self.ld_pads(), self.xiao_holes()
        out = {}
        for lane, (k, pin, row) in enumerate(p.wires):
            a, h = pads[k], holes[pin]
            zl = self.lane_z(lane)
            off = (a[0], a[1] - n[1] * 1.2, a[2] - n[2] * 1.2)
            out[k] = [a, off, (a[0], p.run_y + 1.0, zl + 0.3), (a[0] + 1.0, p.run_y, zl), (h[0] - 1.0, p.run_y, zl),
                      (h[0], p.run_y, zl - 1.0), (h[0], p.run_y - 1.0, h[2]), (h[0], h[1] + 1.4, h[2]), h]
        return out

    def P(self, sig, d, Db):
        return (Db + sig * self.s - d * self.c, sig * self.c + d * self.s)

    def obstacles(self):
        """XIAO side: (x0, x1, ymax, z0, z1) boxes standing on the wall plate."""
        p = self.p
        u1, z1 = self.x_u1, self.z1
        return [
            (self.x_u0, self.x_u1, self.x_y1 + p.wire_face, self.z0, self.z1),                 # PCB + pad wires
            (u1 - 15.3, u1 - 2.0, self.x_y1 + p.x_parts, z1 - 14.48, z1 - 3.28),                 # can
            (self.x_u0 - p.x_usb_over, self.x_u0 + p.x_usb_l - p.x_usb_over, self.x_y1 + p.x_usb_h,
             self.usb_zc - p.x_usb_w / 2, self.usb_zc + p.x_usb_w / 2),                          # receptacle
            (u1 - 3.03, u1 - 0.43, self.x_y1 + 2.5, z1 - 5.34, z1 - 2.74),                       # U.FL plug
            (self.X_r - p.plug_l, self.X_r, self.usb_yc + p.plug_t / 2,
             self.usb_zc - p.plug_w / 2, self.usb_zc + p.plug_w / 2),                            # plug
        ] + [(xc - 1.4, xc + 1.4, self.post_y + self.post_wb, self.post_zb, self.H) for xc in self.posts_x] + [
            # radar wire stack in front of the plug and the shelf lip of the plate
            (p.shelf_x[0], self.x_u1, p.run_y + 0.32 + 0.3, self.z0 + 1.27 - 0.5, self.lane_z(3) + 0.32)]

    def ld_elements(self, sL):
        """LD2450 parts in the facet frame: (u0, u1, d0, d1, g0, g1)."""
        p = self.p
        m = sL + p.ld_h / 2
        pa = p.ld_l / 2 + p.clr + p.ld_frame
        return [
            (-p.ld_l / 2, p.ld_l / 2, p.face - p.ld_front_parts, self.ld_back, sL, sL + p.ld_h),
            (*p.ld_socket_u, self.ld_back, self.ld_back + p.ld_socket_h, m - p.ld_socket_w, m + p.ld_socket_w),
            (p.ld_header_u[0] - 0.5, p.ld_header_u[1] + 0.5, self.ld_back, self.ld_back + p.ld_solder,
             m - p.ld_header_w, m + p.ld_header_w),
            (-pa, pa, p.face - 0.1, self.ld_back + 1.0, sL - p.clr - p.ld_frame, sL + p.ld_h + p.clr + p.ld_frame),
        ]

    def dist_ant(self, y, z):
        dy = max(self.a_y0 - y, 0.0, y - self.a_y1)
        dz = max(z - self.a_z1, 0.0)
        return math.hypot(dy, dz)

    def ok(self, Db, sL):
        p = self.p
        obs = self.obstacles()
        for k, (u0, u1, d0, d1, g0, g1) in enumerate(self.ld_elements(sL)):
            pts = [self.P(g0 + (g1 - g0) * i / 6, d0 + (d1 - d0) * j / 4, Db) for i in range(7) for j in range(5)]
            if k < 3 and min(self.dist_ant(y, z) for y, z in pts) < p.keepout + 0.05:
                return False
            if max(z for _, z in pts) > self.H - p.wall - 0.2:
                return False
            if k == 3 and min(z for _, z in pts) < p.bottom + 0.3:
                return False
            for (ox0, ox1, oy, oz0, oz1) in obs:
                if u1 < ox0 - 0.3 or u0 > ox1 + 0.3:
                    continue
                for y, z in pts:
                    if oz0 - 0.3 <= z <= oz1 + 0.3 and y < oy + 0.3:
                        return False
        return True

    def solve(self):
        """Smallest bottom depth Db, then the lowest LD2450 position that clears everything."""
        p = self.p
        s, c = self.s, self.c
        Db_min = self.a_y1 + p.ant_clr - self.a_z1 * s / c + (p.face + p.ant_wall_gap) / c
        for i in range(0, 300):
            Db = round(Db_min + i * 0.05, 3)
            for j in range(0, 600):
                sL = j * 0.05
                if self.ok(Db, sL):
                    self.Db, self.sL = Db, sL
                    self.Dt = round(self.Db + self.H * self.tn, 2)
                    return
        raise AssertionError("no layout")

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

    def wpt(self, sig, d):
        return self.P(sig, d, self.Db)

    def xcyl(self, y, z, r, x0, x1):
        return cq.Solid.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))

    # ------------------------------------------------------------ build
    def outer(self):
        p = self.p
        pts = [(0, 0), (self.Db, 0), (self.Dt, self.H), (0, self.H)]
        o = cq.Workplane("YZ").polyline(pts).close().extrude(self.Lo / 2, both=True).val()
        if p.chamfer:
            o = cq.Workplane(obj=o).edges().chamfer(p.chamfer).val()
        return o

    def build(self):
        p = self.p
        H, hx, xin = self.H, self.Lo / 2, self.xin
        outer = self.outer()
        self.outer_solid = outer

        cavity = self.box(-xin, xin, -BIG, BIG, p.bottom, H - p.wall).cut(self.beyond_facet(p.face))
        body = outer.cut(cavity)

        # radome window over the LD2450 antennas
        sL, m = self.sL, p.ld_margin
        d0 = -1.0 if p.open_window else p.skin
        win = self.lbox(-p.ld_l / 2 + m, p.ld_l / 2 - m, d0, p.face + 0.01, sL + m, sL + p.ld_h - m)
        body = body.cut(win)

        # USB cable slot in the -X end wall, open to the back rim, rounded end
        rc = p.usb_cable_d / 2 + p.usb_slot_clr
        yc, zc = self.usb_yc, self.usb_zc
        slot = self.box(-hx - 1, -xin + 0.5, -1.0, yc, zc - rc, zc + rc).fuse(self.xcyl(yc, zc, rc, -hx - 1, -xin + 0.5))
        body = body.cut(slot)

        # antenna pocket (1.0 mm skin)
        ac = p.ant_clr
        body = body.cut(self.box(self.a_x0 - ac, self.a_x1 + ac, self.a_y0 - ac, self.a_y1 + ac,
                                 p.ant_skin, p.bottom + 0.01))

        # snap grooves near the back rim, pry slot (bottom, cable side)
        g0, g1, gd = 0.45, p.lid - 0.15, 0.4
        top_x0 = -xin + 1.0
        for g in (self.box(-xin + 1.0, xin - 1.0, g0, g1, p.bottom - gd, p.bottom + 0.01),
                  self.box(top_x0, xin - 1.0, g0, g1, H - p.wall - 0.01, H - p.wall + gd)):
            body = body.cut(g)
        self.grooves = (g0, g1, gd, top_x0)
        # rebate along the inside of the rim: the plate's flange bears on its floor (Y = rim_t)
        sw = p.rim_w
        body = body.cut(self.box(-xin - sw, xin + sw, -1.0, p.rim_t, p.bottom - sw, H - p.wall + sw))
        self.pry_x = -12.0
        body = body.cut(self.box(self.pry_x - 2.0, self.pry_x + 2.0, -1.0, 0.9, -1.0, p.bottom - gd + 0.01))

        feats = []
        # LD2450 frame + crush ribs on the long edges + hold-down lips at the socket end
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

        # XIAO front stops: ribs from the facet (above the radar frame) to the top wall, back face on
        # the shield can; the underside rises toward the facet, so they print up from the bed
        for xc in self.posts_x:
            feats.append(self.post_rib().translate(V(xc - 1.2, 0, 0)))
        if p.satellite:
            feats += self.sat_seat()

        inner = outer.cut(win)
        for f in feats:
            body = body.fuse(f.intersect(inner))
        if p.satellite:
            body = body.cut(self.sat_slot())
        self.body = body.clean()

        # ------------------------------------------------ wall plate (lid)
        sg, sw, fg = p.snap_gap, p.rim_w, p.rim_gap
        lid = self.box(-xin + sg, xin - sg, 0.0, p.lid, p.bottom + sg, H - p.wall - sg)
        # flange in the rebate: stops the plate flush with the rim
        lid = lid.fuse(self.box(-xin - sw + fg, xin + sw - fg, 0.0, p.rim_t, p.bottom - sw + fg, H - p.wall + sw - fg))
        # recess behind the plug if its overmold dips into the plate
        dip = p.lid + 0.15 - (yc - p.plug_t / 2)
        if dip > 0:
            lid = lid.cut(self.box(self.X_r - p.plug_l - 0.4, self.X_r + 0.3, p.lid - dip, p.lid + 0.1,
                                   zc - p.plug_w / 2 - 0.3, zc + p.plug_w / 2 + 0.3))
        self.plate_dip = round(max(dip, 0.0), 2)
        # tongue in the cable slot: closes it and pinches the cable
        ty = yc - p.usb_cable_d / 2 + p.usb_cable_squeeze
        lid = lid.fuse(self.box(-hx + 0.25, -xin + 0.3, 0.0, ty, zc - rc + 0.15, zc + rc - 0.15))
        # snap ridges
        sh = p.snap_h
        for (z_in, sgn, x0) in ((p.bottom + sg, -1, -xin + 1.3), (H - p.wall - sg, 1, top_x0 + 0.3)):
            prof = [(g0 + 0.1, 0.0), (g0 + 0.1 + sh, sh), (g1 - 0.1 - sh, sh), (g1 - 0.1, 0.0)]
            ridge = cq.Workplane("YZ").polyline([(y, z_in + sgn * dz) for y, dz in prof]) \
                .close().extrude(xin - 1.3 - x0).val().translate(V(x0, 0, 0))
            lid = lid.fuse(ridge)
        # XIAO seat: tabs under both ends of the bottom edge (no pads there), end stop
        # for the plug-in force at the far end
        for a, b in ((self.x_u0 + 0.2, self.x_u0 + 1.7), (self.x_u1 - 1.7, self.x_u1 - 0.2)):
            lid = lid.fuse(self.box(a, b, p.lid - 0.01, self.x_y1 - 0.1, self.z0 - 2.0, self.z0 - 0.15))
        zm = (self.z0 + self.z1) / 2
        lid = lid.fuse(self.box(self.x_u1 + 0.15, self.x_u1 + 1.65, p.lid - 0.01, self.x_y1 - 0.1, zm - 4, zm + 4))
        # recess behind the XIAO bottom pin column: wire ends cut flush, solder through the holes
        if p.pad_relief:
            holes = self.xiao_holes()
            for zh in sorted({round(h[2], 3) for h in holes.values()}):
                hx = [h[0] for h in holes.values() if abs(h[2] - zh) < 1e-3]
                lid = lid.cut(self.box(min(hx) - 1.2, max(hx) + 1.2, p.lid - p.pad_relief, p.lid + 0.01, zh - 1.3, zh + 1.3))
        if p.guides:
            lid = lid.fuse(self.shelf())
        if p.satellite:
            # tongue in the satellite slot: closes it and pinches the jacket; ledge under the data cores
            r = p.sat_d / 2
            rs = r + p.sat_clr
            ty = self.sat_y - r + p.sat_squeeze
            lid = lid.fuse(self.box(-self.Lo / 2 + 0.25, -xin + 0.3, 0.0, ty, self.sat_z - rs + 0.15, self.sat_z + rs - 0.15))
            if p.guides:
                lid = lid.fuse(self.ledge())
        lid = lid.cut(self.screw_holes())
        self.lid = lid.clean()
        return self.body, self.lid

    def shelf(self):
        """Shelf of the wall plate under the wire stack, in front of the plug: holds the wires > 5 mm
        above the antenna. Its front top edge is chamfered: a sagging wire rides up onto it as the
        plate goes on."""
        p = self.p
        z1 = self.lane_z(0) - 0.32 - p.shelf_gap
        z0 = z1 - p.shelf_t
        y0, y1 = p.lid - 0.01, p.shelf_y1
        x0, x1 = p.shelf_x
        prof = [(y0, z0), (y1, z0), (y1, z1 - 0.7), (y1 - 0.7, z1), (y0, z1)]
        sh = cq.Workplane("YZ").polyline(prof).close().extrude(x1 - x0).val().translate(V(x0, 0, 0))
        self.shelf_info = {"x": list(p.shelf_x), "y": [round(y0, 2), y1], "z": [round(z0, 2), round(z1, 2)]}
        return sh

    def post_rib(self):
        """XIAO front stop, 2.4 mm wide at X = 0: back face on the can (Y = post_y) from post_zb to the top
        wall, top along the top wall to the facet, underside rising toward the facet (post_rib_slope)."""
        p = self.p
        yp, zb, zt = self.post_y, self.post_zb, self.H - p.wall + 0.01
        k, A = p.post_rib_slope, self.Db - p.face / self.c          # facet inner face: Y = A + Z tan(tilt)
        ym = (A + self.tn * (zb - k * yp)) / (1 - self.tn * k)        # underside meets the facet
        zm = zb + k * (ym - yp)
        self.post_meet = (round(ym, 2), round(zm, 2))
        prof = [(yp, zb), (ym + 0.8, zm + 0.8 * k), (A + zt * self.tn + 0.8, zt), (yp, zt)]
        return cq.Workplane("YZ").polyline(prof).close().extrude(2.4).val()

    def sat_seat(self):
        """Satellite jacket seat at the -X end, under the top wall: a lip on the room side of the jacket
        (front face leaning 30 deg: prints without support, facet down) and the stop web with its core
        slot, open toward the plate."""
        p = self.p
        r = p.sat_d / 2
        zt = self.H - p.wall + 0.01
        y0 = self.sat_y + r + 0.15
        y1 = y0 + p.sat_lip
        z_lo = self.sat_z - r
        prof = [(y0, z_lo), (y1 + (zt - z_lo) * math.tan(math.radians(30)), z_lo), (y1, zt), (y0, zt)]
        lip = cq.Workplane("YZ").polyline(prof).close().extrude(self.sat_x1 - (-self.xin - 0.5)).val() \
            .translate(V(-self.xin - 0.5, 0, 0))
        web = self.box(self.sat_x0, self.sat_x1, p.lid + 0.15, y0 + 0.01, z_lo, zt) \
            .cut(self.box(self.sat_x0 - 0.1, self.sat_x1 + 0.1, p.lid - 0.5, self.sat_y + p.sat_slot,
                          self.sat_z - p.sat_slot, self.sat_z + p.sat_slot))
        self.sat_seat_info = {"lip_y": [round(y0, 2), round(y1, 2)], "z": [round(z_lo, 2), round(zt, 2)],
                              "stop_x": [round(self.sat_x0, 2), round(self.sat_x1, 2)]}
        return [lip, web]

    def sat_slot(self):
        """Slot for the satellite jacket through the -X end wall, open toward the wall (back rim)."""
        p = self.p
        rs = p.sat_d / 2 + p.sat_clr
        hx = self.Lo / 2
        y, z = self.sat_y, self.sat_z
        return self.box(-hx - 1, -self.xin + 0.3, -1.0, y, z - rs, z + rs).fuse(self.xcyl(y, z, rs, -hx - 1, -self.xin + 0.3))

    def ledge(self):
        """Ledge of the wall plate under the two data cores, above the plug: holds them under the top wall.
        Chamfered front top edge: a sagging core rides up onto it as the plate goes on."""
        p = self.p
        z0 = self.usb_zc + p.plug_w / 2 + p.ledge_gap
        z1 = p.sat_lane_z - p.sat_core_r - 0.35
        y0, y1 = p.lid - 0.01, p.ledge_y1
        x0, x1 = p.ledge_x
        c = min(0.6, (z1 - z0) / 2)
        prof = [(y0, z0), (y1, z0), (y1, z1 - c), (y1 - c, z1), (y0, z1)]
        self.ledge_info = {"x": list(p.ledge_x), "y": [round(y0, 2), y1], "z": [round(z0, 2), round(z1, 2)]}
        return cq.Workplane("YZ").polyline(prof).close().extrude(x1 - x0).val().translate(V(x0, 0, 0))

    def sat_cable(self):
        """Satellite jacket for the checks: straight along X at the slot, from outside to the stop."""
        p = self.p
        return self.xcyl(self.sat_y, self.sat_z, p.sat_d / 2, -self.Lo / 2 - 12, self.sat_x0)

    def sat_wire_solids(self, r=None):
        r = r or self.p.sat_core_r
        out = {}
        for k, pts in self.sat_plan().items():
            sol = []
            for a, b in zip(pts, pts[1:]):
                va, vb = V(*a), V(*b)
                ln = (vb - va).Length
                if ln > 1e-6:
                    sol.append(cq.Solid.makeCylinder(r, ln, va, (vb - va).normalized()))
            sol += [cq.Solid.makeSphere(r, V(*q), angleDegrees1=-90, angleDegrees2=90) for q in pts[1:-1]]
            out[k] = sol[0].fuse(*sol[1:]).clean()
        return out

    def wire_solids(self, r=0.32):
        """The planned radar wires (straight segments + round joints), for the fit checks."""
        out = {}
        for k, pts in self.wire_plan().items():
            sol = []
            for a, b in zip(pts, pts[1:]):
                va, vb = V(*a), V(*b)
                ln = (vb - va).Length
                if ln > 1e-6:
                    sol.append(cq.Solid.makeCylinder(r, ln, va, (vb - va).normalized()))
            sol += [cq.Solid.makeSphere(r, V(*q), angleDegrees1=-90, angleDegrees2=90) for q in pts[1:-1]]
            out[k] = sol[0].fuse(*sol[1:]).clean()
        return out

    def screw_holes(self):
        """Behind the XIAO, clear of the plug recess and the antenna."""
        p = self.p
        z = round((self.z0 + self.z1) / 2, 1)
        self.screw_xz = [(round(self.x_u0 + 4.0, 1), z), (round(self.x_u1 - 4.0, 1), z)]
        hs = []
        for x, zz in self.screw_xz:
            hs.append(cq.Solid.makeCylinder(1.7, p.lid + 2, V(x, -1, zz), V(0, 1, 0)))
            hs.append(cq.Solid.makeCone(1.7, 3.4, 1.7, V(x, p.lid - 1.7 + 0.01, zz), V(0, 1, 0)))
        return hs[0].fuse(*hs[1:])

    # ------------------------------------------------------------ modules
    def ld_module(self, ld_step=None):
        p = self.p
        if not ld_step:
            pcb = self.lbox(-p.ld_l / 2, p.ld_l / 2, self.ld_front, self.ld_back, self.sL, self.sL + p.ld_h)
            sock = self.lbox(*p.ld_socket_u, self.ld_back, self.ld_back + p.ld_socket_h,
                             self.sL + p.ld_h / 2 - p.ld_socket_w, self.sL + p.ld_h / 2 + p.ld_socket_w)
            return pcb.fuse(sock)
        ld = cq.importers.importStep(ld_step).val()
        # model: x along 44, y thickness (antenna side +1.425, PCB front +0.625), z along 15.
        # 180 deg about the depth axis: header at -X (cable end), socket at +X.
        ld = ld.rotate(V(0, 0, 0), V(0, 1, 0), 180).translate(V(0, -(p.face + 0.625), self.sL + p.ld_h / 2))
        keep = cq.Solid.makeBox(80, BIG, 40, V(-40, -BIG / 2, self.sL - 10))
        cut = cq.Solid.makeBox(p.ld_header_u[1] + 2.0 - (-30), 20, 40,
                               V(-30, -(self.ld_back + 20), self.sL - 10))
        return self.F(ld.intersect(keep).cut(cut))

    def fv(self, x0, x1, y0, y1, h):
        """XIAO component-side feature from front-view coordinates (components up, USB at the top).
        Board on its side, USB toward -X: X = x_u1 - yf, Z = z1 - xf."""
        return self.box(self.x_u1 - y1, self.x_u1 - y0, self.x_y1, self.x_y1 + h, self.z1 - x1, self.z1 - x0)

    def xiao(self):
        p = self.p
        pcb = self.box(self.x_u0, self.x_u1, self.x_y0, self.x_y1, self.z0, self.z1)
        can = self.fv(3.28, 14.48, 2.0, 15.3, p.x_parts)
        usb = self.fv(8.89 - p.x_usb_w / 2, 8.89 + p.x_usb_w / 2, p.x_h - p.x_usb_l + p.x_usb_over,
                      p.x_h + p.x_usb_over, p.x_usb_h)
        ufl = self.fv(4.04 - 1.3, 4.04 + 1.3, 1.73 - 1.3, 1.73 + 1.3, 2.5)
        btb = self.fv(11.05 - 3.76, 11.05 + 3.76, 1.73 - 1.49, 1.73 + 1.49, 1.14)
        return pcb.fuse(can, usb, ufl, btb)

    def plug(self):
        """USB-C plug: overmold inside the case + metal shell in the receptacle."""
        p = self.p
        yc, zc = self.usb_yc, self.usb_zc
        om = self.box(self.X_r - p.plug_l, self.X_r, yc - p.plug_t / 2, yc + p.plug_t / 2,
                      zc - p.plug_w / 2, zc + p.plug_w / 2)
        shell = self.box(self.X_r, self.X_r + 6.5, yc - 1.25, yc + 1.25, zc - 4.15, zc + 4.15)
        return om, shell

    def usb_cable(self):
        p = self.p
        return self.xcyl(self.usb_yc, self.usb_zc, p.usb_cable_d / 2, -self.Lo / 2 - 15, self.X_r - p.plug_l)

    def antenna(self):
        p = self.p
        pcb = self.box(self.a_x0, self.a_x1, self.a_y0, self.a_y1, self.a_z0, self.a_z1)
        tape = self.box(self.a_x0 + 4, self.a_x1 - 4, self.a_y0 + 0.7, self.a_y1 - 0.7, p.ant_skin, self.a_z0)
        return pcb, tape

    def modules(self, ld_step=None):
        pcb, tape = self.antenna()
        return {"ld2450": self.ld_module(ld_step), "xiao": self.xiao(), "antenna": pcb, "tape": tape}

    def envelopes(self):
        p = self.p
        om, shell = self.plug()
        return {
            # solder joints on the component side of the wired pins, wire ends cut flush underneath
            "xiao_joints": self.xiao_joints(),
            # solder joints + wires behind the LD2450 header holes
            "ld_header": self.lbox(p.ld_header_u[0] - 0.5, p.ld_header_u[1] + 0.5, self.ld_back,
                                   self.ld_back + p.ld_solder, self.sL + p.ld_h / 2 - p.ld_header_w,
                                   self.sL + p.ld_h / 2 + p.ld_header_w),
            "usb_overmold": om,
            "usb_shell": shell,
            "coax_bend": self.box(self.a_x1, self.a_x1 + p.feed_room - 0.3, self.a_y0, self.a_y1,
                                  self.a_z1, self.a_z1 + 4.0),
        }

    def xiao_joints(self):
        p = self.p
        bs = []
        for x, y, z in self.xiao_holes().values():
            bs.append(self.box(x - 0.65, x + 0.65, y, y + p.wire_face, z - 0.65, z + 0.65))
            bs.append(self.box(x - 0.45, x + 0.45, self.x_y0 - 0.3, self.x_y0, z - 0.45, z + 0.45))
        return bs[0].fuse(*bs[1:])

    def report(self):
        p = self.p
        return {
            "name": p.name, "tilt": p.tilt,
            "outer_LxDbxDtxH": [self.Lo, round(self.Db, 2), self.Dt, self.H],
            "facet_len": round(self.H / self.c, 2),
            "sL": round(self.sL, 2),
            "ld_center_yz": [round(v, 2) for v in self.wpt(self.sL + p.ld_h / 2, p.face)],
            "xiao_x": [round(self.x_u0, 2), round(self.x_u1, 2)],
            "xiao_y": [round(self.x_y0, 2), round(self.x_y1 + p.x_usb_h, 2)],
            "xiao_z": [round(self.z0, 2), round(self.z1, 2)],
            "plug_x": [round(self.X_r - p.plug_l, 2), round(self.X_r, 2)],
            "usb_center_yz": [round(self.usb_yc, 2), round(self.usb_zc, 2)],
            "plate_dip": getattr(self, "plate_dip", None),
            "plate_fit": {"snap_gap": p.snap_gap, "ridge_h": p.snap_h, "groove_d": 0.4,
                          "snap_interference": round(p.snap_h - p.snap_gap, 2),
                          "flange_t": p.rim_t, "flange_overlap": round(p.rim_w - p.rim_gap + p.snap_gap, 2)},
            "usb_cable_d": p.usb_cable_d, "usb_slot_w": round(p.usb_cable_d + 2 * p.usb_slot_clr, 2),
            "antenna_x": [round(self.a_x0, 2), round(self.a_x1, 2)],
            "antenna_y": [round(self.a_y0, 2), round(self.a_y1, 2)],
            "antenna_z": [round(self.a_z0, 2), round(self.a_z1, 2)],
            "screws_xz": getattr(self, "screw_xz", None),
            "stack": {"y": p.run_y, "z": [round(self.lane_z(k), 2) for k in range(4)],
                      "order": [w[0] for w in p.wires]},
            "shelf": getattr(self, "shelf_info", None),
            "boresight_yz": [round(self.c, 4), round(-self.s, 4)],
            "posts_x": [round(x, 2) for x in self.posts_x], "post_meet_yz": getattr(self, "post_meet", None),
            "satellite": ({"jacket_yz": [round(self.sat_y, 2), round(self.sat_z, 2)],
                           "stop_x": [round(self.sat_x0, 2), round(self.sat_x1, 2)],
                           "seat": getattr(self, "sat_seat_info", None), "ledge": getattr(self, "ledge_info", None),
                           "pins": {k: pin for k, pin, _ in p.sat_pins}}
                          if p.satellite else None),
        }


if __name__ == "__main__":
    b = BoxCX(PC())
    print(json.dumps(b.report()))
    b.build()
    print(json.dumps(b.report()))
