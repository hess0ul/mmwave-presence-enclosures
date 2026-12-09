"""Bathroom enclosure: Seeed XIAO ESP32-S3 + HLK-LD2410C + Airgain N2420, flat on a wall ~1 m high,
radar looking straight out from the wall. Same parts and wiring as the WC box (radar TX -> D9,
RX -> D10, VCC -> 5V, GND -> GND), radar straight out instead of turned.

Layout (a flat-fronted tower):
  - LD2410C portrait at the bottom, behind a 0.8 mm radome in the front face, pad column on the
    side away from the antenna;
  - XIAO upright, flat against the wall plate right behind the radar, components toward the
    room. The USB-C plug stands above it inside the case and only the cable leaves through the
    top, 3 mm from the wall, pinched by a tongue of the plate. The XIAO is stopped toward the
    room by four posts from the front wall on its edges, on pads that carry no wire (D7 / D8
    and 3V3 on one side, D2 / D5 / D6 on the other); its pad column sits against the side wall.
    The radar wires go into the XIAO's round holes from the component side, soldered there,
    cut flush underneath: the plate has a recess behind that column;
  - N2420 vertical on the inside of the other end wall, in a pocket leaving a 1.0 mm
    skin, edge-on to the wall, >= 5 mm from both boards (Airgain).

Frames
  World: X along the wall, Y out of the wall, Z up. Wall Y = 0, bottom Z = 0.
         Seen from the front (facing the wall) +X is on the LEFT: the antenna end
         (X = Lx) is on the viewer's left, the side USB exit (X = 0) on the right.
  Front: local x = X - ld_x, y = outward normal (+Y), z = Z - ld_z, origin on the
         outer front face; depth d behind the front face is y = -d.
"""
import json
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
class PS:
    name: str = "bathroom-xiao"
    wall: float = 1.6
    end: float = 2.0            # antenna end wall (1.0 pocket + 1.0 skin)
    front: float = 1.9          # front wall; LD2410C rests on it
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

    # HLK-LD2410C, portrait: 16 wide, 22 tall, 1x5 header on the long edge away from the antenna
    ld_w: float = 16.0
    ld_h: float = 22.0
    ld_pcb: float = 1.0
    ld_back_parts: float = 1.6
    ld_header_back: float = 3.5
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
    usb_recess: float = 0.4
    wire: float = 1.2

    # Airgain N2420 on 1.6 mm tape
    ant_l: float = 47.8
    ant_w: float = 7.4
    ant_t: float = 0.5
    tape: float = 1.6
    ant_clr: float = 0.3
    ant_skin: float = 1.0
    keepout: float = 5.0
    ant_wall_gap: float = 1.6
    feed_room: float = 4.0

    # USB-C plug inside the case
    plug_l: float = 25.0        # rigid part (shell + hard overmold) from the connector face
    plug_w: float = 12.4
    plug_t: float = 6.6
    usb_cable_d: float = 4.0
    usb_cable_squeeze: float = 0.3
    wire_face: float = 0.8      # solder joints on the component side of the wired pads
    pad_relief: float = 0.8     # plate recess behind the XIAO pad column (wire ends cut flush there)
    edge_rib: bool = True       # plate rib along the XIAO's antenna-side edge (PCB height only)
    rib_w: float = 1.0
    rib_clr: float = 0.15
    side_gap: float = 0.25      # XIAO edge to the side wall
    post_w: float = 2.0         # antenna-side posts, along X
    post_on_pcb: float = 0.7    # how far the posts reach over the board edge
    # posts on unused pads, front-view y from the bottom edge (pads at 2.95 + k * 2.54)
    post_bands: tuple = ((1.2, 6.2), (12.1, 14.1))
    # pads carrying wires (right column, front view): D9, D10, GND, 5V
    wired_pads: tuple = (8.03, 10.57, 15.65, 18.19)


class BoxSdb:
    def __init__(self, p: PS):
        self.p = p
        # depth: the antenna (7.4 wide, edge-on to the wall) with 1.6 mm each side
        self.D = round(p.lid + 2 * p.ant_wall_gap + p.ant_w + p.front, 2)
        self.H = round(p.wall + p.ant_wall_gap + p.ant_l + p.feed_room + p.wall, 2)
        H = self.H
        self.x_y0 = p.lid + 0.2
        self.x_y1 = self.x_y0 + p.x_pcb

        # upright behind the radar, pad column against the side wall away from the antenna,
        # low enough for the plug to stand above it: X = x_x1 - xf, Z = x_z0 + yf
        self.x_x0 = p.wall + p.side_gap
        self.x_x1 = self.x_x0 + p.x_w
        self.x_z0 = p.wall + 2.7                       # room for the plate tabs below
        self.x_z1 = self.x_z0 + p.x_h
        self.usb_yc = self.x_y1 + p.x_usb_h / 2
        self.rz = self.x_z1 + p.x_usb_over             # receptacle face = plug face
        assert self.rz + p.plug_l + 0.3 <= H - p.wall, (self.rz + p.plug_l, H - p.wall)

        # antenna on the far end wall
        self.a_x0 = self.x_x1 + p.keepout + 0.05
        self.a_x1 = self.a_x0 + p.ant_t
        self.Lx = round(self.a_x1 + p.tape + p.ant_skin, 2)
        self.a_y0 = p.lid + p.ant_wall_gap
        self.a_z0 = p.wall + p.ant_wall_gap
        self.a_z1 = self.a_z0 + p.ant_l

        # LD2410C: bottom, centred under the XIAO, clear of the antenna keep-out
        half = p.ld_w / 2 + p.clr + p.ld_frame
        self.ld_x = max(p.wall + half, min((self.x_x0 + self.x_x1) / 2, self.a_x0 - p.keepout - p.ld_w / 2 - 0.05))
        self.ld_z = p.wall + p.clr + p.ld_frame + p.ld_h / 2
        self.ld_top = self.ld_z + p.ld_h / 2
        # stacked in depth: tallest XIAO part (USB-C) clear of the LD header pins / wires
        assert self.x_y1 + p.x_usb_h + 1.0 < self.D - p.front - p.ld_pcb - p.ld_header_back
        assert self.ld_x - p.ld_w / 2 - p.clr - p.ld_frame >= p.wall - 1e-6

    # ------------------------------------------------------------ helpers
    def box(self, x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

    def lbox(self, a0, a1, d0, d1, b0, b1):
        """Box in the front frame around the LD2410C: a along X, d depth behind the front, b up."""
        return self.box(self.ld_x + a0, self.ld_x + a1, self.D - d1, self.D - d0, self.ld_z + b0, self.ld_z + b1)

    def fv(self, x0, x1, y0, y1, h):
        """XIAO component-side feature from front-view coordinates (components up, USB at the top)."""
        p = self.p
        y1w = self.x_y1
        return self.box(self.x_x1 - x1, self.x_x1 - x0, y1w, y1w + h, self.x_z0 + y0, self.x_z0 + y1)

    # ------------------------------------------------------------ build
    def build(self):
        p = self.p
        H, Lx, D = self.H, self.Lx, self.D
        outer = self.box(0, Lx, 0, D, 0, H)
        if p.chamfer:
            outer = cq.Workplane(obj=outer).edges().chamfer(p.chamfer).val()
        self.outer_solid = outer
        cavity = self.box(p.wall, Lx - p.end, -BIG, D - p.front, p.wall, H - p.wall)
        body = outer.cut(cavity)

        # radome window over the LD2410C (+ strip for the cut header pin tails)
        hw, hh = p.ld_w / 2, p.ld_h / 2
        c0 = -1.0 if p.open_window else p.skin
        win = self.lbox(-hw + 0.3, hw - 0.3, c0, p.front + 0.01, -hh + 0.4, hh - 0.4)
        win = win.fuse(self.lbox(-hw - p.clr, -hw + 3.0, c0, p.front + 0.01, -6.9, 6.9))
        body = body.cut(win)

        # power cable slot through the top wall, open to the back rim
        ux = (self.x_x0 + self.x_x1) / 2
        rc = p.usb_cable_d / 2 + 0.2
        yc = self.usb_yc
        slot = self.box(ux - rc, ux + rc, -1.0, yc, H - p.wall - 1, H + 1).fuse(
            cq.Solid.makeCylinder(rc, p.wall + 2, V(ux, yc, H - p.wall - 1)))
        self.usb_c = (ux, None)
        uw = 2 * rc
        body = body.cut(slot)
        self.uw = uw

        # antenna pocket
        ac = p.ant_clr
        body = body.cut(self.box(Lx - p.end - 0.01, Lx - p.ant_skin, self.a_y0 - ac, self.a_y0 + p.ant_w + ac,
                                 self.a_z0 - ac, self.a_z1 + ac))

        # snap grooves near the back rim, pry slot (bottom, antenna side)
        g0, g1, gd = 0.45, p.lid - 0.15, 0.4
        top_x = (p.wall + 1.0, self.usb_c[0] - uw / 2 - 1.2), (self.usb_c[0] + uw / 2 + 1.2, Lx - p.end - 1.0)
        grooves = [self.box(p.wall + 1.0, Lx - p.end - 1.0, g0, g1, p.wall - gd, p.wall + 0.01)]
        grooves += [self.box(a, b, g0, g1, H - p.wall - 0.01, H - p.wall + gd) for a, b in top_x if b - a > 3]
        for g in grooves:
            body = body.cut(g)
        self.top_x = [(a, b) for a, b in top_x if b - a > 3]
        px = Lx - p.end - 5.0
        body = body.cut(self.box(px - 2.0, px + 2.0, -1.0, 0.9, -1.0, p.wall - gd + 0.01))
        # rebate along the inside of the rim: the plate's flange bears on its floor (Y = rim_t)
        sw = p.rim_w
        body = body.cut(self.box(p.wall - sw, Lx - p.end + sw, -1.0, p.rim_t, p.wall - sw, H - p.wall + sw))

        feats = []
        # LD2410C pocket: frame, crush ribs on the long sides, lips at the bottom
        pa, pb = hw + p.clr, hh + p.clr
        ld_back = p.front + p.ld_pcb
        top = ld_back + 0.5
        frame = self.lbox(-pa - p.ld_frame, pa + p.ld_frame, p.front - 0.1, top, -pb - p.ld_frame, pb + p.ld_frame) \
            .cut(self.lbox(-pa, pa, p.front - 0.2, top + 1, -pb, pb))
        feats.append(frame)
        for bc in (-6.0, 0.0, 6.0):
            for sgn in (1, -1):
                a0, a1 = sorted((sgn * (pa - 0.12), sgn * (pa + 0.1)))
                feats.append(self.lbox(a0, a1, p.front - 0.1, top, bc - 0.4, bc + 0.4))
        for sgn in (1, -1):
            a0, a1 = sorted((sgn * 2.0, sgn * (pa + p.ld_frame)))
            feats.append(self.lbox(a0, a1, ld_back + 0.1, ld_back + 1.0, -pb - p.ld_frame, -hh + 0.55))

        # XIAO: the can is behind the radar, so posts from the front wall stop the board toward the
        # room, on both board edges beside the LD2410C, landing on pads that carry no wire
        y_post = self.x_y1 + 0.15
        xa0 = self.ld_x + pa + 0.05                                    # antenna side
        xb1 = min(self.x_x0 + p.post_on_pcb, self.ld_x - pa - 0.05)    # side wall side
        assert self.x_x1 - xa0 >= 0.5 and xb1 - self.x_x0 >= 0.5, (self.x_x1 - xa0, xb1 - self.x_x0)
        self.posts = []
        for b0, b1 in p.post_bands:
            for x0, x1 in ((xa0, xa0 + p.post_w), (p.wall - 0.01, xb1)):
                self.posts.append((round(x0, 2), round(x1, 2), round(self.x_z0 + b0, 2), round(self.x_z0 + b1, 2)))
                feats.append(self.box(x0, x1, y_post, D - p.front + 0.5, self.x_z0 + b0, self.x_z0 + b1))
        # posts clear of the wired pads (right column, X = x_x0 side)
        for b0, b1 in p.post_bands:
            for yp in p.wired_pads:
                assert b1 <= yp - 0.75 - 0.7 or b0 >= yp + 0.75 + 0.7, (b0, b1, yp)

        inner = outer.cut(win)
        for f in feats:
            body = body.fuse(f.intersect(inner))
        self.body = body.clean()

        # ------------------------------------------------ wall plate (lid)
        sg, sw, fg = p.snap_gap, p.rim_w, p.rim_gap
        lid = self.box(p.wall + sg, Lx - p.end - sg, 0.0, p.lid, p.wall + sg, H - p.wall - sg)
        # flange in the rebate: stops the plate flush with the rim
        lid = lid.fuse(self.box(p.wall - sw + fg, Lx - p.end + sw - fg, 0.0, p.rim_t, p.wall - sw + fg, H - p.wall + sw - fg))
        # tongue closing the cable slot and pinching the cable; recess behind the plug
        ux = self.usb_c[0]
        rc = uw / 2
        ty = self.usb_yc - p.usb_cable_d / 2 + p.usb_cable_squeeze
        lid = lid.fuse(self.box(ux - rc + 0.15, ux + rc - 0.15, 0.0, ty, H - p.wall - 0.2, H - 0.25))
        dip = p.lid + 0.15 - (self.usb_yc - p.plug_t / 2)
        self.plate_dip = round(max(dip, 0.0), 2)
        if dip > 0:
            lid = lid.cut(self.box(ux - p.plug_w / 2 - 0.3, ux + p.plug_w / 2 + 0.3, p.lid - dip, p.lid + 0.1,
                                   self.rz - 0.4, self.rz + p.plug_l + 0.3))
        # snap ridges
        sh = p.snap_h
        for (z_in, sgn, spans) in ((p.wall + sg, -1, [(p.wall + 1.3, Lx - p.end - 1.3)]),
                                   (H - p.wall - sg, 1, [(a + 0.3, b - 0.3) for a, b in self.top_x])):
            prof = [(g0 + 0.1, 0.0), (g0 + 0.1 + sh, sh), (g1 - 0.1 - sh, sh), (g1 - 0.1, 0.0)]
            for a, b in spans:
                ridge = cq.Workplane("YZ").polyline([(y, z_in + sgn * dz) for y, dz in prof]) \
                    .close().extrude(b - a).val().translate(V(a, 0, 0))
                lid = lid.fuse(ridge)
        # XIAO supports on the plate: tabs under the board edge (carry the USB plug-in force)
        for tx in (self.x_x0 + 2.0, self.x_x1 - 7.0):
            lid = lid.fuse(self.box(tx, tx + 3.0, p.lid - 0.01, self.x_y1 - 0.1, self.x_z0 - 2.5, self.x_z0 - 0.15))
        if p.edge_rib:
            # rib along the antenna-side edge (the side wall is 0.25 mm from the other edge).
            # No higher than the PCB: clear of the pads and of the wires soldered on them.
            lid = lid.fuse(edge_rib(self.x_x1 + p.rib_clr, +1, p.rib_w, p.lid - 0.01, self.x_y1 - 0.1,
                                    self.x_z0 + 1.5, self.x_z1 - 1.5))
        # recess behind the pad column: the wire ends cut flush and the solder must not lift the board
        if p.pad_relief:
            lid = lid.cut(self.box(self.x_x0 - 0.3, self.x_x0 + 2.6, p.lid - p.pad_relief, p.lid + 0.01,
                                   self.x_z0 + 0.3, self.x_z1 - 0.3))
        lid = lid.cut(self.screw_holes())
        self.lid = lid.clean()
        return self.body, self.lid

    def can_xz(self):
        """XIAO shield can footprint (X0, X1, Z0, Z1) on the component side."""
        c = self.fv(3.28, 14.48, 2.0, 15.3, self.p.x_parts).BoundingBox()
        return c.xmin, c.xmax, c.zmin, c.zmax

    def screw_holes(self):
        p = self.p
        # both on the plug axis: one behind the XIAO, one behind the plug (head sunk into the recess)
        xs = round(self.usb_c[0], 1)
        self.screw_xz = [(xs, round(self.x_z0 + 6.0, 1)), (xs, round(self.H - 12.0, 1))]
        sink = [0.0, self.plate_dip]
        hs = []
        for (x, z), s in zip(self.screw_xz, sink):
            hs.append(cq.Solid.makeCylinder(1.7, p.lid + 2, V(x, -1, z), V(0, 1, 0)))
            hs.append(cq.Solid.makeCone(1.7, 3.4, 1.7, V(x, p.lid - s - 1.7 + 0.01, z), V(0, 1, 0)))
        return hs[0].fuse(*hs[1:])

    # ------------------------------------------------------------ modules
    def ld_module(self, ld_step=None, header=False):
        p = self.p
        if not ld_step:
            return self.lbox(-p.ld_w / 2, p.ld_w / 2, p.front, p.front + p.ld_pcb, -p.ld_h / 2, p.ld_h / 2)
        ld = cq.importers.importStep(ld_step).val()
        # model: x along 22, y thickness (antenna face +3.49), z along 16 (header at -z)
        # -> 22 vertical, 16 along X with the header at -X (away from the antenna)
        ld = ld.rotate(V(0, 0, 0), V(0, 1, 0), 90).translate(V(0, -(p.front + 3.49), 0))
        keep = cq.Solid.makeBox(40, (p.front + p.ld_pcb + p.ld_header_back) - (p.front - 0.6), 40,
                                V(-20, -(p.front + p.ld_pcb + p.ld_header_back), -20))
        ld = ld.intersect(keep).translate(V(self.ld_x, self.D, self.ld_z))
        if not header:                      # the header is desoldered (guide): drop it from the model
            back = p.front + p.ld_pcb
            ld = ld.cut(self.lbox(-p.ld_w / 2 - 0.3, -4.97, back + 0.02, back + 8.0, -7.0, 7.0))
        return ld

    def xiao(self):
        p = self.p
        pcb = self.box(self.x_x0, self.x_x1, self.x_y0, self.x_y1, self.x_z0, self.x_z1)
        can = self.fv(3.28, 14.48, 2.0, 15.3, p.x_parts)
        usb = self.fv(8.89 - p.x_usb_w / 2, 8.89 + p.x_usb_w / 2, p.x_h - p.x_usb_l + p.x_usb_over,
                      p.x_h + p.x_usb_over, p.x_usb_h)
        ufl = self.fv(4.04 - 1.3, 4.04 + 1.3, 1.73 - 1.3, 1.73 + 1.3, 2.5)
        btb = self.fv(11.05 - 3.76, 11.05 + 3.76, 1.73 - 1.49, 1.73 + 1.49, 1.14)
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
        p = self.p
        H = self.H
        yc = self.x_y1 + p.x_usb_h / 2
        ux = self.usb_c[0]
        return {
            "xiao_wires": self.wire_pads(),
            "ld_wires": self.ld_wires_run(False),
            "usb_overmold": self.box(ux - p.plug_w / 2, ux + p.plug_w / 2, yc - p.plug_t / 2, yc + p.plug_t / 2,
                                     self.rz, self.rz + p.plug_l),
            "usb_shell": self.box(ux - 4.15, ux + 4.15, yc - 1.25, yc + 1.25, self.rz - 6.5, self.rz),
            "coax_bend": self.box(self.a_x0 - 4.0, self.a_x1, self.a_y0, self.a_y0 + p.ant_w, self.a_z1,
                                  self.a_z1 + p.feed_room - 0.3),
            "ld_header": self.lbox(-p.ld_w / 2, -p.ld_w / 2 + 2.9, p.front + p.ld_pcb,
                                   p.front + p.ld_pcb + p.ld_header_back, -6.6, 6.6),
        }

    def wire_pads(self):
        """Solder joints on the component side of the wired pads (right column, X = x_x0 side)."""
        p = self.p
        bs = [self.box(self.x_x0, self.x_x0 + 2.0, self.x_y1, self.x_y1 + p.wire_face,
                       self.x_z0 + yp - 0.75, self.x_z0 + yp + 0.75) for yp in p.wired_pads]
        return bs[0].fuse(*bs[1:])

    def ld_wires_run(self, mirror):
        """Room for the 4 wires between the XIAO pads and the LD2410C header, between the boards.
        mirror=True: in the mirrored case (XIAO only shifted, LD turned), the wires cross the width."""
        p = self.p
        pa = p.ld_w / 2 + p.clr
        zlo = min(self.ld_z - 6.6, self.x_z0 + min(p.wired_pads)) - 0.75
        zhi = max(self.ld_z + 6.6, self.x_z0 + max(p.wired_pads)) + 0.75
        y0, y1 = self.x_y1, self.D - p.front - p.ld_pcb - 0.6
        if not mirror:
            return self.box(max(self.x_x0 + 0.8, self.ld_x - pa + 0.25), self.ld_x - p.ld_w / 2 + 2.9, y0, y1, zlo, zhi)
        Lx = self.Lx
        return self.box(Lx - self.x_x1 + 0.8, Lx - (self.ld_x - pa + 0.25), y0, y1, zlo, zhi)

    def usb_cable(self):
        p = self.p
        return cq.Solid.makeCylinder(p.usb_cable_d / 2, self.H + 10 - (self.rz + p.plug_l),
                                     V(self.usb_c[0], self.usb_yc, self.rz + p.plug_l))

    def report(self):
        p = self.p
        return {
            "name": p.name,
            "plug_z": [round(self.rz, 2), round(self.rz + p.plug_l, 2)],
            "usb_yc": round(self.usb_yc, 2),
            "posts": getattr(self, "posts", None),
            "plate_dip": getattr(self, "plate_dip", None),
            "outer_LxDxH": [self.Lx, self.D, self.H],
            "ld_center_xz": [round(self.ld_x, 2), round(self.ld_z, 2)],
            "ld_z": [round(self.ld_z - p.ld_h / 2, 2), round(self.ld_top, 2)],
            "xiao_x": [round(self.x_x0, 2), round(self.x_x1, 2)],
            "xiao_z": [round(self.x_z0, 2), round(self.x_z1, 2)],
            "usb_x": round(self.usb_c[0], 2),
            "antenna_x": [round(self.a_x0, 2), round(self.a_x1, 2)],
            "antenna_y": [round(self.a_y0, 2), round(self.a_y0 + p.ant_w, 2)],
            "antenna_z": [round(self.a_z0, 2), round(self.a_z1, 2)],
            "screws_xz": getattr(self, "screw_xz", None),
            "plate_fit": {"snap_gap": p.snap_gap, "ridge_h": p.snap_h, "groove_d": 0.4,
                          "snap_interference": round(p.snap_h - p.snap_gap, 2),
                          "flange_t": p.rim_t, "flange_overlap": round(p.rim_w - p.rim_gap + p.snap_gap, 2)},
        }


if __name__ == "__main__":
    b = BoxSdb(PS())
    b.build()
    print(json.dumps(b.report()))
