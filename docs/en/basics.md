# Getting started

[Français](../fr/basics.md) · [Back to the home page](../../README.md)

The moves that come back in every guide, explained once. Never soldered? Practise first on a scrap of cable and an old board: ten minutes is enough to get the knack.

## Contents

1. [The tools](#the-tools)
2. [Reading a guide](#reading-a-guide)
3. [Soldering a wire into a hole](#soldering-a-wire-into-a-hole)
4. [Removing a pin header](#removing-a-pin-header)
5. [Stripping and tinning thin wire](#stripping-and-tinning-thin-wire)
6. [Checking with a multimeter](#checking-with-a-multimeter)
7. [Clipping a U.FL antenna](#clipping-a-ufl-antenna)
8. [Putting down a dot of hot glue](#putting-down-a-dot-of-hot-glue)
9. [Safety](#safety)

## The tools

| Tool | What it is for here | Tip |
|---|---|---|
| Temperature-controlled soldering iron, fine tip (conical or 1 mm chisel) | Every solder joint | 330 to 350 °C with lead-free solder, 300 to 320 °C with leaded |
| Thin flux-core solder (0.5 to 0.8 mm) | The joints | The flux in the core is enough; a flux pen helps for desoldering |
| Desoldering wick and/or pump | Removing the radars' headers | Wick is gentler on the pads |
| Wire stripper that goes down to 30 AWG | Stripping the thin wires | Otherwise a knife (see below) |
| Flush cutters | Cutting wire tails flush with the board | |
| Tweezers | Holding and bending wires | Straight or bent tips |
| Multimeter | Continuity, shorts | The beeping "continuity" mode is enough |
| Hot glue gun | Locking the satellites' cables | Low temperature if you can |
| Knife, steel ruler, calipers | Measuring and cutting wires, checking parts | |
| Small flat screwdriver | Unclipping a case from its plate | |
| Masking tape, poster putty | Holding parts while you solder | Essential: you never have enough hands |

## Reading a guide

- **Pick your version at the top** (cable side, ESP board): the guide then follows one version only, from start to finish.
- **Follow the order of the steps.** The assembly sets it. Everything is soldered on the bench, then the parts go into the case one by one, in the only order that works.
- **The pictures come from the 3D model.** Wire lengths, positions and paths are those of the real case. If your build does not look like the picture, stop and compare.
- **Lengths are measured with a ruler**, to ±1 mm, from the end of the jacket or from the edge given.

## Soldering a wire into a hole

This is the main move. The radars and the ESPs have no connector: each wire goes through a hole in the board and is soldered there.

1. **Tin the tip**: melt a little solder on it, wipe it on the sponge or the brass wool. It must shine.
2. **Prepare the wire**: stripped and tinned (see below).
3. **Put the wire through the hole** from the side given in the guide, until the insulation touches the board. Hold it with masking tape or poster putty.
4. **Heat the pad and the wire together** with the tip, 1 to 2 seconds.
5. **Feed the solder** on the other side of the pad (not onto the tip): it melts, flows into the hole and forms a small shiny cone.
6. **Take the solder away, then the tip.** Do not move the wire for 2 or 3 seconds.
7. **Cut the tail** flush with the cone, with the flush cutters.

A good joint is a small, smooth, shiny cone that hugs the pad. A dull grey ball that does not touch the pad is a cold joint: reheat it with a little flux.

## Removing a pin header

The radars come with a pin header soldered on, too tall for the cases. Two methods:

**With wick or a pump** (the board stays intact, so does the header)
1. Add a little fresh solder to each joint: new solder helps the old one melt.
2. Remove the solder:
   - wick: lay it on the joint and press with the tip. The solder rises into the wick;
   - pump: cock it, heat the joint, bring the nozzle in and trigger.
3. One row at a time. Never pull a pin before its solder is liquid: the pad would come off with it.

**By cutting the header** (easier when you start)
1. Cut the black plastic of the header with the flush cutters, then each pin flush with the plastic.
2. Heat each piece of pin and pull it out with the tweezers, one by one.
3. Clear each hole with the pump or the wick.

At the end every hole must be open: the copper of a 30 AWG wire must go through without forcing.

## Stripping and tinning thin wire

The satellites use 30 AWG: 7 strands of 0.1 mm. A nicked strand breaks at the first bend.

- **With the stripper**: take the 30 AWG notch (or the smallest), squeeze, pull. Without that notch, do not force it with the 28 notch: use the knife.
- **With a knife**: lay the wire on the table, roll it under the blade pressing very lightly, just enough to cut the insulation all round. Pull the insulation off with your fingernails.
- **Twist** the strands between two fingers, one way.
- **Tin**: touch the copper with the tip carrying a little solder, one second. The strands must set together, with no big drop at the end.

The cut and strip lengths are given in each guide.

## Checking with a multimeter

In continuity mode (the beeping symbol):
- **Short**: one probe on 5V, the other on GND. It must not beep. A beep: a solder bridge between two pads, to remove with the wick.
- **Continuity**: one probe on a pad, the other at the end of the wire (or on the ESP's pin). It must beep. For each wire.

Do it before you power anything, every time.

## Clipping a U.FL antenna

The XIAO cases use an external Wi-Fi antenna on a U.FL socket, tiny and fragile.

- **Clip on**: line the connector up straight above the socket, then press straight down with a fingernail or the flat of a small screwdriver. A small click.
- **Unclip**: slip a point under the edge of the connector and lift straight up. Never pull on the cable.
- A U.FL socket takes few cycles: clip it only when the guide says so.

## Putting down a dot of hot glue

The satellites have their cable jacket locked by a dot of glue. If the cable is pulled, the force stops there, never at the solder joints.

- Let the gun heat up fully.
- Put the glue where the guide says, a small amount. Do not rest the nozzle on the printed plastic: it can mark it.
- Keep the glue within the plane of the case's back (the back sits against the wall or the ceiling). Wipe off what sticks out while it is hot, or trim it with a knife once cold.
- Let it cool for a minute before handling.

## Safety

- Solder in a ventilated room; flux fumes are irritating.
- Wear glasses when cutting wire tails: the copper bits fly far.
- Always put the iron back in its stand.
- Wash your hands after handling leaded solder.
- Never work on a powered assembly: unplug the USB before soldering.
