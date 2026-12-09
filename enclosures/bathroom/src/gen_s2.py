"""Bathroom enclosure: LOLIN S2 mini + HLK-LD2410C, flat on a wall ~1 m high, radar straight out,
USB-C plug inside the case.

Layout (a flat bar, one part, can be mounted in any of the four directions):
  - S2 mini flat against the wall plate, components toward the wall (the wires from the
    radar go through its holes from the room side and are soldered on the component side).
    Its VBUS / GND pins are on the +Z long edge; the radar's pad row is on the -Z edge, in the
    same order along X (TX, RX, GND, VCC -> 18, 16, GND, VBUS), so the wires never cross;
  - the USB-C plug lies in line with the board, inside the case; only the cable leaves,
    through the end wall, 2 mm from the wall, pinched by a lid tongue;
  - the LD2410C is in front of the plug, behind a 0.8 mm radome. Nothing sits in front of
    or behind the S2's PCB antenna (the end opposite the USB);
  - the S2 fills the width of the case: the walls locate it in the plane (0.25 / 0.15 mm),
    posts from the front wall and lid fingers hold it in depth. Its buttons sit at the USB end, and
    one of them overhangs the board edge by ~1 mm: a groove in each long wall lets it slide in
    without being pressed.

Frames
  World: X along the case (cable end at +X), Y out of the wall, Z across. Wall Y = 0.
         Seen from the room with Z up, +X (the cable end) is on the LEFT. The case is the
         same part in every direction: turn it to send the cable left, right or up.
  LD:    the HLK-LD2410C STEP (AlexD717/HA-Sensor-Node): x along 22, y thickness (antenna face
         at +3.49), z along 16 (header at -z). Placed with a translation only.
"""
import json
from dataclasses import dataclass

import cadquery as cq

V = cq.Vector
BIG = 400.0


@dataclass
class PS2:
    name: str = "bathroom-s2"
    wall: float = 1.6
    front: float = 1.9          # front wall; the LD2410C rests on it
    skin: float = 0.8           # radome
    open_window: bool = False
    lid: float = 2.0
    clr: float = 0.15
    chamfer: float = 0.6
    gap: float = 0.3
    # wall plate in the back opening: snap ridges into grooves of the walls, and a flange in a rebate of
    # the rim so the plate bears on the body and cannot be pushed into it
    snap_gap: float = 0.10      # plate edge to the walls (0.12 in the first print: too loose)
    snap_h: float = 0.36        # ridge height into the 0.4 mm groove (0.30 in the first print)
    rim_t: float = 0.4          # flange / rebate depth from the wall, before the snap groove (0.45)
    rim_w: float = 0.5          # rebate into the walls; the flange overlaps the opening by this
    rim_gap: float = 0.10       # flange edge to the rebate

    # HLK-LD2410C, landscape: 22 along X, 16 along Z, 1x5 header on a long edge (-Z side)
    ld_l: float = 22.0
    ld_h: float = 16.0
    ld_pcb: float = 1.0
    ld_back_parts: float = 1.6
    ld_header_back: float = 3.5   # header desoldered: wires leaving the pads on the back
    ld_frame: float = 1.0
    hdr_x: tuple = (-6.3, 6.4)    # header strip in the model frame
    hdr_z: tuple = (-7.81, -5.27)

    # LOLIN S2 mini, components toward the wall
    s2_l: float = 34.3
    s2_w: float = 25.4
    s2_pcb: float = 1.2
    s2_parts: float = 2.5
    s2_usb_h: float = 3.3
    s2_usb_w: float = 8.94
    s2_usb_l: float = 7.35
    s2_usb_over: float = 0.3      # receptacle face past the board edge
    s2_side: float = 0.25         # board edge to the side walls
    s2_ant: float = 7.0           # PCB antenna strip at the end opposite the USB: no metal over it
    # buttons (0, RST) at the USB end, on the component side. Button 0 sits on the VBUS edge and
    # overhangs it by ~1 mm (measured on a board, about 1 to 7 mm from the USB end): a groove in that
    # long wall (+Z), from the rim to past the board, lets it slide in unpressed
    btn_groove: bool = True
    btn_x: tuple = (-7.8, 0.2)    # groove along X, from the USB end of the board
    btn_depth: float = 1.0        # into the wall: overhang ~1.0 - side gap 0.25, + 0.25 margin (0.6 mm of wall left)
    btn_over: float = 1.0         # overhang past the board edge (check envelope)

    # USB-C plug inside the case
    plug_l: float = 25.0          # rigid part (shell + hard overmold) from the connector face
    plug_w: float = 12.4
    plug_t: float = 6.6
    usb_cable_d: float = 4.0
    usb_cable_squeeze: float = 0.3
    bridge: float = 1.2           # plate strip between the plug end and the end wall (carries the tongue)

    screw_dx: tuple = (13.0, 29.0)  # screws on the plate, from the antenna end of the board

    # radar wires: each one rises across the S2's bare face to its pin of the VBUS edge; a comb from
    # the front wall keeps the four risers apart (they slide into its slots with the board)
    guides: bool = True
    pins_u: tuple = (23.48, 26.02, 28.56, 31.1)   # 18, 16, GND, VBUS: from the antenna end of the board
    pin_w: float = 11.43                          # outer row, from the board's centre line
    wire_y: float = 0.85                          # risers this far off the S2's bare face (centre)
    comb_slot: float = 1.0
    comb_z: tuple = (-1.5, 4.5)                   # comb along Z, from the box centre line
    comb_gap: float = 0.45                        # comb to the S2's bare face
    comb_lead: float = 0.3


class BoxS2:
    def __init__(self, p: PS2):
        self.p = p
        # depth (Y): plate, S2 receptacle, board; the plug is centred on the receptacle;
        # the LD2410C back parts clear the plug front by `gap`
        self.usb_y0 = p.lid + p.gap                       # receptacle top (wall side)
        self.s2_y0 = self.usb_y0 + p.s2_usb_h             # component surface
        self.s2_y1 = self.s2_y0 + p.s2_pcb                # room-side surface
        self.usb_yc = self.s2_y0 - p.s2_usb_h / 2
        self.plug_y = (self.usb_yc - p.plug_t / 2, self.usb_yc + p.plug_t / 2)
        assert self.plug_y[0] >= 0.3, self.plug_y            # stays off the wall (plate window)
        self.ld_y1 = self.plug_y[1] + p.gap + p.ld_back_parts + p.ld_pcb   # LD antenna face
        self.D = round(self.ld_y1 + p.front, 2)
        # across (Z)
        self.Hz = round(p.s2_w + 2 * p.s2_side + 2 * p.wall, 2)
        self.zc = self.Hz / 2
        # along (X)
        self.s2_x0 = p.wall + p.clr                       # antenna end
        self.s2_x1 = self.s2_x0 + p.s2_l                  # USB end
        self.rz = self.s2_x1 + p.s2_usb_over              # plug face
        self.plug_x1 = self.rz + p.plug_l
        self.x_in = self.plug_x1 + p.gap + p.bridge
        self.Lx = round(self.x_in + p.wall, 2)
        # LD2410C in front of the plug, header strip below the plug's Z range
        self.ld_x = (self.rz + self.plug_x1) / 2
        pa = p.ld_l / 2 + p.clr + p.ld_frame
        assert self.ld_x - pa >= self.s2_x1 - 1.0 and self.ld_x + pa <= self.x_in, (self.ld_x, pa)
        z_hi = self.zc - p.plug_w / 2 - 0.3 - p.hdr_z[1] - 0.1
        z_lo = p.wall + p.ld_h / 2 + p.clr + p.ld_frame
        assert z_lo <= z_hi, (z_lo, z_hi)
        self.ld_z = round(min(z_hi, self.zc), 2)

    # ------------------------------------------------------------ helpers
    def box(self, x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

    def lbox(self, a0, a1, d0, d1, b0, b1):
        """Box around the LD2410C: a along X, d depth behind the outer front face, b along Z."""
        return self.box(self.ld_x + a0, self.ld_x + a1, self.D - d1, self.D - d0, self.ld_z + b0, self.ld_z + b1)

    # ------------------------------------------------------------ build
    def build(self):
        p = self.p
        Lx, D, Hz, zc = self.Lx, self.D, self.Hz, self.zc
        outer = self.box(0, Lx, 0, D, 0, Hz)
        if p.chamfer:
            outer = cq.Workplane(obj=outer).edges().chamfer(p.chamfer).val()
        self.outer_solid = outer
        body = outer.cut(self.box(p.wall, self.x_in, -BIG, D - p.front, p.wall, Hz - p.wall))

        # radome window over the LD2410C antennas (+ strip for the cut header pin tails, -Z side)
        hl, hh = p.ld_l / 2, p.ld_h / 2
        c0 = -1.0 if p.open_window else p.skin
        win = self.lbox(-hl + 0.4, hl - 0.4, c0, p.front + 0.01, -hh + 0.3, hh - 0.3)
        win = win.fuse(self.lbox(-6.9, 6.9, c0, p.front + 0.01, -hh - p.clr, -5.0))      # solder on the pads
        body = body.cut(win)

        # power cable slot through the +X end wall, open to the back rim
        rc = p.usb_cable_d / 2 + 0.2
        yc = self.usb_yc
        slot = self.box(self.x_in - 1, Lx + 1, -1.0, yc, zc - rc, zc + rc).fuse(
            cq.Solid.makeCylinder(rc, p.wall + 2, V(self.x_in - 1, yc, zc), V(1, 0, 0)))
        body = body.cut(slot)
        self.rc = rc

        # snap grooves along the long walls near the back rim, pry slot (bottom, antenna end)
        g0, g1, gd = 0.45, p.lid - 0.15, 0.4
        self.groove = (g0, g1)
        xs = (p.wall + 1.0, self.x_in - 1.0)
        for z0, z1 in ((p.wall - gd, p.wall + 0.01), (Hz - p.wall - 0.01, Hz - p.wall + gd)):
            body = body.cut(self.box(xs[0], xs[1], g0, g1, z0, z1))
        px = self.s2_x0 + 6.0
        body = body.cut(self.box(px - 2.0, px + 2.0, -1.0, 0.9, -1.0, p.wall - gd + 0.01))
        # rebate along the inside of the rim: the plate's flange bears on its floor (Y = rim_t)
        sw = p.rim_w
        body = body.cut(self.box(p.wall - sw, self.x_in + sw, -1.0, p.rim_t, p.wall - sw, Hz - p.wall + sw))
        # groove for button 0 in the VBUS-side long wall (+Z), from the rim to past the board's room-side face
        if p.btn_groove:
            bx0, bx1 = self.s2_x1 + p.btn_x[0], self.s2_x1 + p.btn_x[1]
            yb = self.s2_y1 + 0.5
            body = body.cut(self.box(bx0, bx1, -1.0, yb, Hz - p.wall - 0.01, Hz - p.wall + p.btn_depth))
            self.btn_groove_info = dict(wall="+Z (VBUS edge)", x=(round(bx0, 2), round(bx1, 2)), y=(0.0, round(yb, 2)),
                                        depth=p.btn_depth, wall_left=round(p.wall - p.btn_depth, 2))

        feats = []
        # LD2410C pocket: frame, crush ribs on the long sides, lips at the cable end
        pa, pb = hl + p.clr, hh + p.clr
        ld_back = p.front + p.ld_pcb
        top = ld_back + 0.5
        frame = self.lbox(-pa - p.ld_frame, pa + p.ld_frame, p.front - 0.1, top, -pb - p.ld_frame, pb + p.ld_frame) \
            .cut(self.lbox(-pa, pa, p.front - 0.2, top + 1, -pb, pb))
        feats.append(frame)
        for ac in (-6.0, 0.0, 6.0):
            for sgn in (1, -1):
                b0, b1 = sorted((sgn * (pb - 0.12), sgn * (pb + 0.1)))
                feats.append(self.lbox(ac - 0.4, ac + 0.4, p.front - 0.1, top, b0, b1))
        for sgn in (1, -1):
            b0, b1 = sorted((sgn * 2.0, sgn * (pb + p.ld_frame)))
            feats.append(self.lbox(hl - 0.55, pa + p.ld_frame, ld_back + 0.1, ld_back + 1.0, b0, b1))

        # S2 posts from the front wall onto its room-side face (bare PCB): both corners of the
        # antenna end, one at the USB end edge, clear of the radar wires (they rise just beside it)
        y_post = self.s2_y1
        self.posts = []
        e0, e1 = p.s2_side + p.wall, Hz - p.s2_side - p.wall          # board edges
        for x0, x1, z0, z1 in ((self.s2_x0 + 0.25, self.s2_x0 + 3.75, e0 - 0.1, zc - 5.0),
                               (self.s2_x0 + 0.25, self.s2_x0 + 3.75, zc + 5.0, e1 + 0.1),
                               (self.s2_x0 + p.pins_u[-1] + 1.85, self.s2_x1 - 0.25, zc - 3.0, zc + 3.0)):
            self.posts.append((round(x0, 2), round(x1, 2), round(z0, 2), round(z1, 2)))
            feats.append(self.box(x0, x1, y_post, D - p.front + 0.5, z0, z1))

        if p.guides:
            feats.append(self.comb())
        inner = outer.cut(win)
        for f in feats:
            body = body.fuse(f.intersect(inner))
        self.body = body.clean()

        # ------------------------------------------------ wall plate (lid), inside the back rim
        sg, sw, fg = p.snap_gap, p.rim_w, p.rim_gap
        lid = self.box(p.wall + sg, self.x_in - sg, 0.0, p.lid, p.wall + sg, Hz - p.wall - sg)
        # flange in the rebate: stops the plate flush with the rim
        lid = lid.fuse(self.box(p.wall - sw + fg, self.x_in + sw - fg, 0.0, p.rim_t, p.wall - sw + fg, Hz - p.wall + sw - fg))
        # window behind the plug (the plug sits 0.65 mm off the wall), bridge beyond it
        lid = lid.cut(self.box(self.rz - 0.4, self.plug_x1 + p.gap, -1, p.lid + 1,
                               zc - p.plug_w / 2 - 0.3, zc + p.plug_w / 2 + 0.3))
        # tongue closing the cable slot and pinching the cable
        ty = yc - p.usb_cable_d / 2 + p.usb_cable_squeeze
        lid = lid.fuse(self.box(self.plug_x1 + p.gap + 0.1, Lx - 0.25, 0.0, ty, zc - rc + 0.15, zc + rc - 0.15))
        # bridge under the cable: never above the cable bottom + squeeze
        # snap ridges along both long edges
        sh = p.snap_h
        prof = [(g0 + 0.1, 0.0), (g0 + 0.1 + sh, sh), (g1 - 0.1 - sh, sh), (g1 - 0.1, 0.0)]
        for z_in, sgn in ((p.wall + sg, -1), (Hz - p.wall - sg, 1)):
            ridge = cq.Workplane("YZ").polyline([(y, z_in + sgn * dz) for y, dz in prof]) \
                .close().extrude(xs[1] - xs[0] - 0.6).val().translate(V(xs[0] + 0.3, 0, 0))
            lid = lid.fuse(ridge)
        # fingers on the S2 antenna end (PCB only), 0.3 mm short of the board
        for z0, z1 in ((zc - 11.0, zc - 6.0), (zc + 6.0, zc + 11.0)):
            lid = lid.fuse(self.box(self.s2_x0 + 0.35, self.s2_x0 + 2.55, p.lid - 0.01, self.s2_y0 - 0.3, z0, z1))
        lid = lid.cut(self.screw_holes())
        self.lid = lid.clean()
        return self.body, self.lid

    def comb(self):
        """Block from the front wall, its bottom face comb_gap off the S2's bare face, with one slot
        (open toward the S2, chamfered mouth) per radar wire rising to its pin."""
        p = self.p
        y0, y1 = self.s2_y1 + p.comb_gap, self.D - p.front + 0.5
        xs = [self.s2_x0 + u for u in p.pins_u]
        x0, x1 = xs[0] - 1.27 - 0.25, self.s2_x0 + p.pins_u[-1] + 1.27
        z0, z1 = self.zc + p.comb_z[0], self.zc + p.comb_z[1]
        blk = self.box(x0, x1, y0, y1, z0, z1)
        y_top = self.s2_y1 + p.wire_y + 0.32 + 0.3                   # slot bottom: wire + 0.3
        h = p.comb_slot / 2
        for x in xs:
            prof = [(x - h, y_top), (x + h, y_top), (x + h, y0 + p.comb_lead), (x + h + p.comb_lead, y0 - 0.01),
                    (x - h - p.comb_lead, y0 - 0.01), (x - h, y0 + p.comb_lead)]
            w = cq.Wire.makePolygon([V(a, c, z0 - 0.01) for a, c in prof], close=True)
            blk = blk.cut(cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), V(0, 0, z1 - z0 + 0.02)))
        self.comb_info = dict(x=[round(x, 2) for x in xs], y=(round(y0, 2), round(y_top, 2)), z=(round(z0, 2), round(z1, 2)))
        return blk

    def screw_holes(self):
        p = self.p
        self.screw_xz = [(round(self.s2_x0 + dx, 1), round(self.zc, 1)) for dx in p.screw_dx]
        assert self.screw_xz[-1][0] + 3.4 + 0.5 <= self.rz - 0.4, self.screw_xz
        assert self.screw_xz[0][0] - 3.4 >= self.s2_x0 + p.s2_ant, self.screw_xz
        hs = []
        for x, z in self.screw_xz:
            hs.append(cq.Solid.makeCylinder(1.7, p.lid + 2, V(x, -1, z), V(0, 1, 0)))
            hs.append(cq.Solid.makeCone(1.7, 3.4, 1.7, V(x, p.lid - 1.7 + 0.01, z), V(0, 1, 0)))
        return hs[0].fuse(*hs[1:])

    def screw_metal(self):
        """Screw heads + shanks, for the distance to the S2 antenna."""
        p = self.p
        ss = []
        for x, z in self.screw_xz:
            ss.append(cq.Solid.makeCone(1.5, 3.0, 1.65, V(x, p.lid - 1.65, z), V(0, 1, 0)))
            ss.append(cq.Solid.makeCylinder(1.5, 10, V(x, -10, z), V(0, 1, 0)))
        return ss[0].fuse(*ss[1:])

    # ------------------------------------------------------------ modules
    def ld_module(self, ld_step=None, header=False):
        p = self.p
        if not ld_step:
            return self.lbox(-p.ld_l / 2, p.ld_l / 2, p.front, p.front + p.ld_pcb, -p.ld_h / 2, p.ld_h / 2)
        ld = cq.importers.importStep(ld_step).val()
        keep = cq.Solid.makeBox(40, p.ld_pcb + p.ld_header_back + 0.6, 40, V(-20, 3.49 - p.ld_pcb - p.ld_header_back, -20))
        ld = ld.intersect(keep).translate(V(self.ld_x, self.D - p.front - 3.49, self.ld_z))
        if not header:                      # the header is desoldered (guide): drop it from the model
            back = p.front + p.ld_pcb
            ld = ld.cut(self.lbox(-7.0, 7.0, back + 0.02, back + 8.0, -p.ld_h / 2 - 0.2, p.hdr_z[1] + 0.3))
        return ld

    def s2(self):
        p = self.p
        z0, z1 = p.wall + p.s2_side, self.Hz - p.wall - p.s2_side
        pcb = self.box(self.s2_x0, self.s2_x1, self.s2_y0, self.s2_y1, z0, z1)
        usb = self.box(self.s2_x1 - p.s2_usb_l, self.rz, self.usb_y0, self.s2_y0,
                       self.zc - p.s2_usb_w / 2, self.zc + p.s2_usb_w / 2)
        chip = self.box(self.s2_x0 + 15, self.s2_x0 + 22, self.s2_y0 - 0.9, self.s2_y0, self.zc - 3.5, self.zc + 3.5)
        return pcb.fuse(usb, chip)

    def modules(self, ld_step=None):
        return {"ld2410c": self.ld_module(ld_step), "s2mini": self.s2()}

    def envelopes(self):
        """Volumes that must stay empty of plastic."""
        p = self.p
        z0, z1 = p.wall + p.s2_side, self.Hz - p.wall - p.s2_side
        ld_back = p.front + p.ld_pcb
        hx0, hx1 = p.hdr_x
        hz0, hz1 = p.hdr_z
        return {
            # parts + solder joints on the component side, outside the antenna strip
            "s2_parts": self.box(self.s2_x0 + p.s2_ant, self.s2_x1, self.s2_y0 - p.s2_parts, self.s2_y0, z0, z1),
            "ld_back": self.lbox(-p.ld_l / 2 + 0.6, p.ld_l / 2 - 0.6, ld_back, ld_back + p.ld_back_parts,
                                 -p.ld_h / 2 + 0.6, p.ld_h / 2 - 0.6),
            "ld_header": self.lbox(hx0, hx1, ld_back, ld_back + p.ld_header_back, hz0, hz1),
            # radar wires: from the header, under the plug, then across the S2's room-side face
            "ld_wires": self.box(self.s2_x0 + p.s2_ant + 1.0, self.ld_x + hx1, self.s2_y1 + 0.05,
                                 self.D - ld_back - 0.6, self.ld_z + hz0, self.ld_z + hz1 + 0.3),
            "usb_overmold": self.box(self.rz, self.plug_x1, self.plug_y[0], self.plug_y[1],
                                     self.zc - p.plug_w / 2, self.zc + p.plug_w / 2),
            "usb_shell": self.box(self.rz - 6.5, self.rz, self.usb_yc - 1.25, self.usb_yc + 1.25,
                                  self.zc - 4.15, self.zc + 4.15),
            # button 0, overhanging the VBUS edge (+Z) at the USB end, on the component side
            "s2_buttons": self.box(self.s2_x1 - 6.8, self.s2_x1 - 1.1, self.s2_y0 - 1.6, self.s2_y0, z1, z1 + p.btn_over),
        }

    def antenna_zone(self, pad=0.0):
        """S2 PCB antenna strip (both faces), for the distance to metal (pad: render only)."""
        p = self.p
        z0, z1 = p.wall + p.s2_side, self.Hz - p.wall - p.s2_side
        return self.box(self.s2_x0 - pad, self.s2_x0 + p.s2_ant, self.s2_y0 - pad, self.s2_y1 + pad, z0 - pad, z1 + pad)

    def usb_cable(self):
        p = self.p
        return cq.Solid.makeCylinder(p.usb_cable_d / 2, self.Lx + 10 - self.plug_x1,
                                     V(self.plug_x1, self.usb_yc, self.zc), V(1, 0, 0))

    def report(self):
        p = self.p
        return {
            "name": p.name,
            "outer_LxDxH": [self.Lx, self.D, self.Hz],
            "s2_x": [round(self.s2_x0, 2), round(self.s2_x1, 2)], "s2_y": [round(self.s2_y0, 2), round(self.s2_y1, 2)],
            "antenna_x": [round(self.s2_x0, 2), round(self.s2_x0 + p.s2_ant, 2)],
            "plug_x": [round(self.rz, 2), round(self.plug_x1, 2)], "plug_y": [round(v, 2) for v in self.plug_y],
            "usb_yc": round(self.usb_yc, 2), "zc": round(self.zc, 2),
            "ld_center_xz": [round(self.ld_x, 2), round(self.ld_z, 2)],
            "ld_y": [round(self.D - p.front - p.ld_pcb, 2), round(self.D - p.front, 2)],
            "posts": getattr(self, "posts", None), "comb": getattr(self, "comb_info", None),
            "screws_xz": getattr(self, "screw_xz", None),
            "plate_fit": {"snap_gap": p.snap_gap, "ridge_h": p.snap_h, "groove_d": 0.4,
                          "snap_interference": round(p.snap_h - p.snap_gap, 2),
                          "flange_t": p.rim_t, "flange_overlap": round(p.rim_w - p.rim_gap + p.snap_gap, 2)},
            "button_groove": getattr(self, "btn_groove_info", None),
        }


if __name__ == "__main__":
    b = BoxS2(PS2())
    b.build()
    print(json.dumps(b.report()))
