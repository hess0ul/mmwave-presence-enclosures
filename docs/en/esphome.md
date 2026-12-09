# Firmware, flashing and calibration

[Français](../fr/esphome.md) · [Back to the home page](../../README.md)

The sensors run [ESPHome](https://esphome.io) and report to [Home Assistant](https://www.home-assistant.io). No custom firmware: both radars have an official ESPHome component, [`ld2410`](https://esphome.io/components/sensor/ld2410/) and [`ld2450`](https://esphome.io/components/sensor/ld2450/).

This repository provides ready-to-flash configurations. Every radar setting shows up in Home Assistant: you calibrate without reflashing.

Want help from an AI (ChatGPT, Claude, etc.)? Give it [ai-setup.md](ai-setup.md): it holds the whole context of the project and a form to fill in.

## Contents

1. [What you need](#what-you-need)
2. [The files](#the-files)
3. [Secrets](#secrets)
4. [First flash, over USB](#first-flash-over-usb)
5. [In Home Assistant](#in-home-assistant)
6. [The exposed settings](#the-exposed-settings)
7. [Calibrating an LD2410C (WC, bathroom, bedroom)](#calibrating-an-ld2410c-wc-bathroom-bedroom)
8. [Setting up an LD2450 (hallway)](#setting-up-an-ld2450-hallway)
9. [Switching the lights](#switching-the-lights)
10. [Floor-plan card (optional)](#floor-plan-card-optional)
11. [Common problems](#common-problems)
12. [References](#references)

## What you need

- Home Assistant with the ESPHome integration, or ESPHome on the command line on your PC (`pip install esphome`).
- For the first flash: a USB-C **data** cable (not a charge-only cable). Chrome or Edge if you flash from the browser.
- The sensor built and tested on the bench (each guide has its "Bench test" step).

The configurations were validated with ESPHome 2026.11 (`esphome config`). They run on the bathroom, WC and entrance sensors.

## The files

Everything is in [`esphome/`](../../esphome):

| File | Sensor | Board | Radar(s) |
|---|---|---|---|
| [`wc.yaml`](../../esphome/wc.yaml) | [WC](wc.md), and the hallway entrance satellite option | XIAO ESP32-S3 | LD2410C (+ the [satellite](hallway-satellite.md)'s LD2450) |
| [`bathroom-s2.yaml`](../../esphome/bathroom-s2.yaml) | [Bathroom](bathroom.md), version A | S2 mini | LD2410C |
| [`bathroom-xiao.yaml`](../../esphome/bathroom-xiao.yaml) | [Bathroom](bathroom.md), version B | XIAO ESP32-S3 | LD2410C |
| [`hallway-end.yaml`](../../esphome/hallway-end.yaml) | [Hallway end](hallway-end.md), and the bedroom satellite option | XIAO ESP32-S3 | LD2450 (+ the [bedroom satellite](bedroom-corner.md)'s LD2410C) |
| [`bedroom-s2.yaml`](../../esphome/bedroom-s2.yaml) | [Bedroom satellite](bedroom-corner.md), read by an S2 mini placed where there is power (or by the hallway-end box, version B) | S2 mini | LD2410C |
| [`common/ld2410-tuning.yaml`](../../esphome/common/ld2410-tuning.yaml) | settings of an LD2410C, included by the files above | | |
| [`common/ld2450-tuning.yaml`](../../esphome/common/ld2450-tuning.yaml) | settings of an LD2450, included by the files above | | |
| [`secrets.example.yaml`](../../esphome/secrets.example.yaml) | template of the secrets file | | |

The pins in each file match the wiring of the guides. Change them only if you wired differently.

<details>
<summary><b>No satellite?</b></summary>

Remove the satellite parts from the file:

- **WC without the satellite**: in `wc.yaml`, delete the blocks marked `satellite version only` (the second UART, `ld2450`, its sensors and the `hallway_entrance_tuning` line under `packages`).
- **Hallway end without the satellite**: in `hallway-end.yaml`, the same (the second UART, `ld2410`, its sensors and the `bedroom_tuning` line under `packages`).

</details>

## Secrets

Passwords are never in the configuration files. They are only in `esphome/secrets.yaml`, which `.gitignore` keeps out of the repository.

1. Copy `secrets.example.yaml` to `secrets.yaml`, in the same folder.
2. Fill in your Wi-Fi name and password. Use the 2.4 GHz network: ESP32 boards do not see 5 GHz.
3. `api_key`: 32 random bytes in base64.
   - On Linux or macOS: `openssl rand -base64 32`.
   - With the Home Assistant Device Builder: create an empty device first. It generates a key, which you copy.
4. `ota_password`: a password of your choice, for updates over Wi-Fi.

<details>
<summary><b>One key for all the sensors, or one each?</b></summary>

One `api_key` for all the sensors works. One key per sensor is cleaner: then put it straight in the device's file with `!secret wc_api_key`, etc.

</details>

## First flash, over USB

The first flash is over USB. After that, everything goes over Wi-Fi (OTA), with the case closed on the wall.

**With Home Assistant (ESPHome Device Builder)**
1. Open Settings > Apps (called Add-ons before Home Assistant 2026.2).
2. Install "ESPHome Device Builder" from the store and open it.
3. Copy the `common/` folder and your `secrets.yaml` into ESPHome's configuration folder (`/config/esphome/`).
4. Create a device and paste the content of your sensor's file.
5. Click "Install":
   - the sensor is plugged into the computer you are browsing from: flash over USB from the browser (Web Serial, in Chrome or Edge);
   - otherwise: download the binary (`.bin`) and flash it from [web.esphome.io](https://web.esphome.io).

**On the command line**
```
cd esphome
esphome run wc.yaml          # compiles, then asks for the USB port
esphome logs wc.yaml         # live logs
```
The first build downloads the ESP-IDF toolchain: allow several minutes.

**If the board is not recognised** (no port offered, or the upload fails):
- **XIAO ESP32-S3**: unplug, hold the BOOT button (B), plug back in, release. Flash, then press RESET (R).
- **S2 mini**: hold button 0, press and release RST, release 0. After the flash, press RST.
- Try another cable: many USB-C cables carry power only.

## In Home Assistant

1. The sensor shows up by itself in Settings > Devices & services ("Discovered"). Otherwise: Add integration > ESPHome > the sensor's IP address.
2. Enter the `api_key`.
3. Put the device in its room (area).

Entities are named as in the file. For instance, `WC presence` usually becomes `binary_sensor.wc_presence_wc_presence` (device name + entity name). Check yours on the device page.

## The exposed settings

Each file includes its radar's settings package (`common/ld2410-tuning.yaml` or `common/ld2450-tuning.yaml`). You find these settings on the device page. Open the list for your radar:

<details>
<summary><b>LD2410C: all the entities</b></summary>

| Entity | Role |
|---|---|
| `presence`, `moving target`, `still target` | presence, and its kind: moving, still |
| `detection distance`, `moving distance`, `still distance` | distance of the target (cm) |
| `moving energy`, `still energy` | signal strength (0 to 100) |
| `engineering mode` | turns on the gate-by-gate energies (`g0` to `g8`); turn it off after calibrating |
| `g0 move energy` … `g8 still energy` | energy measured in each distance gate |
| `g0 move threshold` … `g8 still threshold` | threshold of each gate: above it, someone is there |
| `max move gate`, `max still gate` | last gate taken into account (range) |
| `radar timeout` | how long presence stays true after the last detection (s) |
| `distance resolution` | depth of the gates: 0.75 m (default, up to 6 m) or 0.2 m (up to 1.8 m) |
| `bluetooth` | the radar's Bluetooth; turn it off once tuned (the default password is public) |
| `radar restart`, `radar read settings`, `radar factory reset` | restart, read the settings back, back to factory settings |

</details>

A **gate** is a slice of distance. With the default resolution, gate 0 runs from 0 to 0.75 m, gate 1 from 0.75 to 1.5 m, and so on up to gate 8 (6 m).

The settings are written into the radar itself. They survive a restart or a reflash. Only a factory reset erases them.

<details>
<summary><b>LD2450: all the entities</b></summary>

| Entity | Role |
|---|---|
| `presence`, `moving target`, `still target` | overall presence |
| `target count`, `moving target count`, `still target count` | number of people tracked (3 at most) |
| `target 1 X` / `Y` … `target 3 X` / `Y` | position of each person, in mm from the radar |
| `target 1 direction` | approaching, moving away, still |
| `presence timeout` | delay before presence drops (s) |
| `zone 1 x1` … `zone 3 y2` | three rectangles (two corners each), in mm |
| `zone type` | `Disabled`, `Detection` (count only inside the zones) or `Filter` (ignore the zones) |
| `zone 1 target count` … | people in each zone |
| `multi target tracking` | track up to 3 people (otherwise one) |
| `bluetooth`, `radar restart`, `radar factory reset` | as for the LD2410C |

</details>

<details>
<summary><b>Is the list too long?</b></summary>

Once the radar is tuned, two options:

- disable the entities you do not need in Home Assistant;
- or remove the `packages:` line from the file and reflash: the settings stay in the radar.

</details>

## Calibrating an LD2410C (WC, bathroom, bedroom)

The goal: the radar sees a still person anywhere in the room, and nothing else (not the next room, not a curtain, not a fan). Allow 30 to 45 minutes per room.

**1. Prepare.**
- Put the sensor in its final place, case closed.
- Leave the room as usual: door in its normal position, ventilation, heating, fan running.

**2. Range.**
- Measure the longest useful distance from the sensor: the farthest corner of the room.
- Find the gate that contains it: distance ÷ 0.75, rounded up.
- Set `max move gate` and `max still gate` to that gate.

| Room | Farthest useful | Max gate |
|---|---|---|
| 1.5 m WC | ~1.6 m | 2 |
| 2.2 × 2 m bathroom, sensor on the wall | ~2.6 m | 3 or 4 |
| 11 m² bedroom, sensor in the top corner | ~4.7 m (diagonal) | 6 |

**3. Baseline, empty room.**
- Turn on `engineering mode`.
- Go out and close the door as usual.
- Wait 3 minutes, then let it run 5 minutes with nobody inside.
- In Home Assistant, open the history of the `gN move energy` and `gN still energy` entities.
- Write down the highest value reached for each gate. The form in [ai-setup.md](ai-setup.md) has a ready table.

<details>
<summary><b>Another way: the HLKRadarTool app</b></summary>

Alternative to step 3: Hi-Link's **HLKRadarTool** app (Android, iOS) connects to the radar over Bluetooth and shows the energies live. Turn Bluetooth off afterwards.

</details>

**4. Starting thresholds.** For each gate up to the max gate:
- `gN move threshold` = empty max + 10, and at least 15;
- `gN still threshold` = empty max + 10, and at least 10.

These are starting values: you adjust them in step 5.

**5. Tests with someone.** Keep the history open on your phone.

| Test | What you do | What must happen |
|---|---|---|
| Entering | Walk in normally | `presence` turns `on` in less than a second |
| Still | WC: sit 3 min, phone in hand. Bathroom: 2 min at the washbasin. Bedroom: lie 5 min without moving | `still target` stays `on` throughout. Otherwise lower the `still threshold` of the gate you are in by 5, and try again |
| Everywhere | Go into every corner, crouch, sit on the floor | `presence` stays `on` |
| Neighbours | Someone walks and stays behind the partition, in the next room | `presence` stays `off`. Otherwise raise the threshold of the gate that reacts by 5 to 10, or lower the max gate |
| Objects | Moving door, curtain, fan, pet | Nothing. Otherwise, same fix |
| Leaving | Walk out and close the door | `presence` drops after `radar timeout` |

**6. Delay.** Set `radar timeout` to 5 or 10 s. The delay before the light goes off is better set in the automation (see below).

**7. Close.** Turn off `engineering mode` and `bluetooth`: the radar's default Bluetooth password is public.

<details>
<summary><b>Why these precautions</b></summary>

- Case closed while you calibrate: the radome changes the energies a little.
- The switch-off delay in the automation: it is easy to change there.
- Engineering mode off at the end: it loads the ESP for nothing.

</details>

## Setting up an LD2450 (hallway)

The LD2450 tracks up to three people and gives their position (X, Y). But it loses a person who stays still, above all beyond 2 m.

<details>
<summary><b>Why this radar in the hallway</b></summary>

In a hallway, people only pass: this flaw does not matter. The rooms where people stay still have an LD2410C.

</details>

**1. Axes.**
- Y is the distance straight in front of the radar (0 to 6000 mm).
- X is the offset to the side (-3000 to 3000 mm).
- Turn on `multi target tracking`.
- Walk along the hallway walls. Write down X and Y in each corner and in front of each door.

**2. Sign of X.** Stand to the right of the radar (seen from behind it, looking the way it looks) and check the sign of X.
- Entrance satellite in version B (cable on the left): the radar is mounted turned half a turn. X changes sign compared with version A.
- Does your card show the targets mirrored? Add under each `x` in the file: `filters: [multiply: -1]`.

**3. Zones.** You get up to three rectangles. Each is given by two corners, (`x1`, `y1`) and (`x2`, `y2`). Two ways to use them (`zone type`):
- `Detection`: only people inside the zones count. What is seen through the partitions, in the WC or the bathroom, no longer counts.
- `Filter`: people inside the zones are ignored (a passage in front of a door, a radiator, a curtain).

Example of the first case, for the entrance hallway (1.5 m wide, 5 m long, radar in the middle of the width): zone 1 from (-700, 200) to (700, 5000).

One type for all three zones. Keep a small margin (10 to 20 cm) around what you want to cover.

**4. Delay.** Set `presence timeout` to 5 or 10 s.

**5. Test.**
- Walk past, come back, cross someone: the number of targets and their positions must follow.
- Stand still at 1 m, then at 3 m. Note at what distance presence drops.
- Set the automation's delay to match.

**6. Close.** Turn off `bluetooth`.

## Switching the lights

One simple automation per room. Replace the `entity_id` values with yours.

```yaml
alias: WC, automatic light
mode: restart
triggers:
  - trigger: state
    entity_id: binary_sensor.wc_presence_wc_presence
    to: "on"
actions:
  - action: light.turn_on
    target:
      entity_id: light.wc
  - wait_for_trigger:
      - trigger: state
        entity_id: binary_sensor.wc_presence_wc_presence
        to: "off"
        for:
          seconds: 30
  - action: light.turn_off
    target:
      entity_id: light.wc
```

- `mode: restart`: if someone comes back during the wait, everything starts again.
- 30 s after the last presence is comfortable in a WC; use 2 to 5 min in a living room.
- For the night, add a time condition and switch on at low brightness (`brightness_pct: 10`).

## Floor-plan card (optional)

The LD2450's X / Y positions can be drawn on a chart. You need the community [Plotly Graph Card](https://github.com/dbuezas/lovelace-plotly-graph-card), installed from HACS. Here is a minimal example for one target. Adapt the entity names and the axis directions:

```yaml
type: custom:plotly-graph
title: Hallway
refresh_interval: 1
hours_to_show: current_day
layout:
  height: 300
  xaxis:
    range: [3000, -3000]
    fixedrange: true
  yaxis:
    range: [6000, 0]
    scaleanchor: x
    fixedrange: true
entities:
  - entity: ""
    name: Target 1
    marker:
      size: 12
    x:
      - $ex hass.states["sensor.hallway_end_presence_hallway_target_1_x"].state
    y:
      - $ex hass.states["sensor.hallway_end_presence_hallway_target_1_y"].state
```

Duplicate the block for targets 2 and 3. If the target goes left when you go right, flip the `xaxis` range.

## Common problems

| Symptom | Likely cause | Fix |
|---|---|---|
| No data from the radar, everything else works | TX and RX swapped | Swap the two pins in the `uart` block, or the wires |
| Distances and presence update, but `radar firmware`, gates, thresholds and timeout are `Unknown` | The radar was not ready when ESPHome asked at boot (seen on the LD2410C) | Press `radar read settings`. The files do it by themselves 15 s after boot. Never change a threshold while the settings read `Unknown` |
| Same, and `radar read settings` and `radar restart` change nothing | The radar talks but does not hear: the wire to its RX pad (white) is open or on the wrong pin | Continuity between the radar's RX pad and the ESP pin; redo both joints. Swapped TX / RX would give no data at all |
| The sensor is not discovered by Home Assistant | mDNS does not cross VLANs, or the board is still in bootloader mode | Press RST (R on the XIAO) after the first flash; add it by hand: Add integration > ESPHome, its IP address, port 6053 |
| No serial port offered in the browser (Linux) | No rights on `/dev/ttyACM0`, or a Snap / Flatpak browser | `sudo usermod -aG dialout $USER` then log in again (`uucp` on Arch); native Chrome or Chromium package |
| Data drops out now and then (satellite) | Long cable at 256000 baud | Lower the radar's baud rate (`baud_rate`, select), then the `uart` block's, and reflash |
| The XIAO restarts when the satellite is connected | Voltage drop on a long cable | Measure the voltage at the radar; shorter cable or thicker wires |
| USB logs silent on the WC's XIAO | Normal if the logger is on the UART | The file keeps `hardware_uart: USB_SERIAL_JTAG`: GPIO44 is used by the satellite |
| Presence never drops | Threshold too low in one gate, moving object (curtain, fan) | Redo the baseline, raise that gate's threshold or lower the max gate |
| Still person lost | `still` threshold too high, or LD2450 too far | Lower the gate's `still threshold`; for the LD2450, that is its limit |
| Weak Wi-Fi (S2 mini) | Antenna on the board | XIAO version with the N2420 antenna |

## References

- ESPHome [`ld2410`](https://esphome.io/components/sensor/ld2410/) component: every option, default thresholds, engineering mode.
- ESPHome [`ld2450`](https://esphome.io/components/sensor/ld2450/) component: targets, zones, timeouts.
- [HLK-LD2410C manual](https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_manual_v1.00.pdf): gates, mounting, radome.
- [LD2450 zones in Home Assistant](https://esp32.co.uk/ld2450-zones-home-assistant-coordinates-exclusion-zones/): how to read the coordinates.
- [Plotly Graph Card](https://github.com/dbuezas/lovelace-plotly-graph-card) for the floor-plan card.
