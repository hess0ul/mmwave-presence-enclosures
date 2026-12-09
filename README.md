<div align="center">

# 📡 mmWave presence sensor enclosures

**Lights that follow you room by room, even when you sit still.**

![ESPHome](https://img.shields.io/badge/ESPHome-000000?style=for-the-badge&logo=esphome&logoColor=white)
![Home Assistant](https://img.shields.io/badge/Home_Assistant-18BCF2?style=for-the-badge&logo=homeassistant&logoColor=white)
![Espressif](https://img.shields.io/badge/ESP32--S2_%7C_S3-E7352C?style=for-the-badge&logo=espressif&logoColor=white)
![3D printing](https://img.shields.io/badge/3D_printing-PLA_%7C_PETG-F28C28?style=for-the-badge)

**English** · [Français](README.fr.md)

<img src="docs/img/home/overview.png" width="880" alt="A flat seen from above, the sensors numbered 1 to 8, each room tinted with the colour of its Home Assistant area">

</div>

Five small 3D-printed enclosures, each drawn for one place in a home. Inside: a radar that costs a few euros and an ESP32 board. Everything reports to Home Assistant, which switches the lights.

You get the files to print, an illustrated build guide for each enclosure, and ready-to-flash ESPHome configurations.

**New to this?** Start with [the basics](docs/en/basics.md).

## 🏠 The sensors

<table>
<tr>
<td><img src="docs/img/home/entrance.png" width="380" alt="Entrance satellite above the front door frame"></td>
<td><img src="docs/img/home/wc.png" width="380" alt="WC box on the wall next to the door"></td>
</tr>
<tr>
<td><b>1 · Hallway entrance</b><br>Above the front door, looking down the hallway.</td>
<td><b>2 · WC</b><br>Next to the door, facing the toilet.</td>
</tr>
<tr>
<td><img src="docs/img/home/bathroom.png" width="380" alt="Bathroom box on the wall next to the door"></td>
<td><img src="docs/img/home/hallway_end.png" width="380" alt="Hallway-end box in the wall and ceiling corner"></td>
</tr>
<tr>
<td><b>3 · Bathroom</b><br>Next to the door, looking at the washbasin and the shower.</td>
<td><b>4 · Hallway end</b><br>In the ceiling corner, looking toward the living room.</td>
</tr>
<tr>
<td><img src="docs/img/home/bedroom.png" width="380" alt="Bedroom satellite in the top corner above the door"></td>
<td><b>5 and 6 · Bedrooms</b><br>In a ceiling corner, covering the whole room.<br><br><b>7 and 8 · Living room and kitchen</b><br>Two off-the-shelf Aqara FP2 flashed with ESPHome: see <a href="https://github.com/hess0ul/aqara-fp2-esphome">aqara-fp2-esphome</a>.</td>
</tr>
</table>

## 🛠️ The guides

Each guide covers everything for one sensor: parts, printing, then the build step by step, with a picture every time.

| | Sensor | Electronics | Cost* | Level | Time | |
|---|---|---|---|---|---|---|
| 1 | Hallway entrance | LD2450 radar | €6 to 10 | intermediate | 1 h 30 | [guide](docs/en/hallway-satellite.md) |
| 2 | WC | XIAO ESP32-S3, LD2410C radar, antenna | €17 to 20 | advanced | 2 h | [guide](docs/en/wc.md) |
| 3 | Bathroom | S2 mini, LD2410C radar | €7 to 9 | intermediate | 1 h 30 | [guide](docs/en/bathroom.md) |
| 4 | Hallway end | XIAO ESP32-S3, LD2450 radar, antenna | €20 to 24 | advanced | 2 h to 2 h 30 | [guide](docs/en/hallway-end.md) |
| 5, 6 | Bedroom | LD2410C radar | €3 to 5 | intermediate | 1 h 30 | [guide](docs/en/bedroom-corner.md) |

\* Prices seen in 2026, without shipping, USB cable or charger. The full list opens each guide.

Sensors 1, 5 and 6 are **satellites**: a radar alone at the end of a cable, read by the ESP of a nearby box. Handy where there is no socket.

## 🚀 Where to start

1. **Pick** a sensor in the table.
2. **Print** the enclosure: [printing guide](docs/en/printing.md). Plain PLA or PETG, no supports.
3. **Build it** with its guide.
4. **Flash and tune** the radar: [ESPHome guide](docs/en/esphome.md).
5. **Fix it to the wall** and write your light automation.

## 🧭 Which radar for which room

| | LD2410C | LD2450 |
|---|---|---|
| It gives | presence and distance, no direction | the position (X, Y) of up to 3 people |
| Someone sitting still | detected | lost beyond about 2 m |
| For | WC, bathroom, bedroom | hallways, entrances |

The LD2410C holds on to a still person better, but it does not know **where** they are: it gives a distance, not a position. So it cannot tell its own room from the one next door (see the [limits](#️-known-limits)).

## 📍 Project status

| Sensor | Printed | Built | Running |
|---|---|---|---|
| Hallway entrance | ✅ | ✅ | ✅ |
| WC | ✅ | ✅ | ✅ |
| Bathroom (S2 mini) | ✅ | ✅ | ✅ |
| Hallway end | ✅ | to come | |
| Bedrooms | ✅ | to come | |

What it gives in real life, settings and tests included: [field notes](docs/en/field-notes.md). Photos of the builds are on the way.

## ⚠️ Known limits

- **The LD2410C only gives a distance.** You cannot draw it a zone: if it sees through a partition, it does not know the person is in the next room. In my flat the WC and the bathroom are side by side, and their two sensors trigger each other. Today this is the main flaw of the project: details in the [field notes](docs/en/field-notes.md).
- **The LD2450 loses someone who sits still** beyond about 2 m. Fine in a hallway, not in a living room.
- **A radar sees through thin partitions.** Gates and zones must be tuned to limit what it sees next door: allow 30 to 45 minutes per room, and it is not always enough.
- **The enclosures fit these exact boards.** Another ESP or radar will not fit without changing the model.
- **You have to solder**, with thin wire. The guides explain everything, but this is not a snap-together kit.
- **The S2 mini's Wi-Fi is weak** in a closed case far from the router. The XIAO versions have an external antenna for that.
- **The LD2410C sometimes answers too late at boot**: its settings then read "Unknown". The ESPHome files read them again by themselves.

### If I did it again

- **ESP32-S3 boards everywhere**, no more S2 mini.
- **The LD2410C only** for a small room, with no neighbouring room to confuse, and when price comes first.
- **Elsewhere, a radar that gives a position**: a newer Hi-Link model, or a millimetre-wave radar from another brand. That is what would fix the confusion between rooms.

Want to adapt an enclosure to another board or radar? Give [this file](docs/en/ai-design.md) to an AI: it holds the dimensions, the design rules and the mistakes already made here.

Something wrong? The troubleshooting table closes the [ESPHome guide](docs/en/esphome.md#common-problems).

## ❓ FAQ

<details>
<summary><b>Why not ordinary motion detectors (PIR)?</b></summary>

A PIR only sees movement: read on the toilet and the light goes off. A radar also picks up breathing, so someone sitting still stays detected.
</details>

<details>
<summary><b>Does the plastic in front of the radar get in its way?</b></summary>

Very little with plain PLA or PETG. Avoid silk, metallic and carbon-filled filaments. Details in the [printing guide](docs/en/printing.md#why-these-choices).
</details>

<details>
<summary><b>Can I use another board or radar?</b></summary>

Not in these enclosures as they are. The models are parametric: see "Changing the model" at the end of each guide, or the [design file for an AI](docs/en/ai-design.md).
</details>

<details>
<summary><b>How long can a satellite cable be?</b></summary>

2 to 3 m with nothing to change. Beyond that, see the satellite's guide.
</details>

<details>
<summary><b>Is the radar's Bluetooth a problem?</b></summary>

It is on out of the factory, with a public default password. A switch in Home Assistant turns it off: do it once tuning is done.
</details>

<details>
<summary><b>Can an AI help me tune my sensors?</b></summary>

Yes: give it [this file](docs/en/ai-setup.md), it holds the whole context of the project and a form to fill in.
</details>

## 🔬 Going further

<details>
<summary><b>How it works</b></summary>

```mermaid
flowchart LR
  R["24 GHz radar<br/>LD2410C / LD2450"] -- "4 wires (UART)" --> E["ESP32"]
  S["Satellite radar"] -. "4-wire cable" .-> E
  E -- "Wi-Fi (ESPHome)" --> HA["Home Assistant"]
  HA --> L["💡 Lights"]
```

The radar talks to the ESP over a serial link. The ESP runs [ESPHome](https://esphome.io) with its official [`ld2410`](https://esphome.io/components/sensor/ld2410/) and [`ld2450`](https://esphome.io/components/sensor/ld2450/) components: no custom firmware. Every radar setting is an entity in Home Assistant, so you tune without reflashing.
</details>

<details>
<summary><b>What the enclosures take care of</b></summary>

- Each shape follows its wall, its ceiling and its viewing angle.
- Wires are soldered straight onto the radar, cut to a computed length and held by printed guides.
- A 0.8 mm wall in front of the radar; external Wi-Fi antenna at least 5 mm from metal in the XIAO boxes.
- A plate goes on the wall (screws or tape) and the body clips onto it: no visible screw.
- Fits are checked by computation against the manufacturers' 3D models before printing.
</details>

<details>
<summary><b>Placement rules</b></summary>

- The radar looks at where people stay (toilet, washbasin, bed), not at the door.
- The next room and moving objects (curtains, fans) stay out of its field when possible.
- Wall boxes at about 1 m, near a socket; corner boxes high up, tilted down.
</details>

<details>
<summary><b>Repository layout</b></summary>

```
enclosures/<name>/stl/    files to print, already oriented
enclosures/<name>/step/   assemblies, for your CAD software
enclosures/<name>/src/    CadQuery generator and checks
docs/en, docs/fr          guides
esphome/                  ESPHome configurations
tools/                    rendering of the guide pictures
```
</details>

## 🧩 The whole project

This repository is one part of a setup described in **[home](https://github.com/hess0ul/home)**:

- [aqara-fp2-esphome](https://github.com/hess0ul/aqara-fp2-esphome): the two Aqara FP2 of the living room and kitchen;
- [home-assistant-config](https://github.com/hess0ul/home-assistant-config): floor-plan card and automations.

## 📄 Licence and credits

- Models, pictures and guides: [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0.md).
- Code and ESPHome files: [MIT](LICENSE).
- Thanks to the [ESPHome](https://esphome.io) and [Home Assistant](https://www.home-assistant.io) projects.

Feedback and issues are welcome.
