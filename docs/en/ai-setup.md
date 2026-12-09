# Context for an AI: configuring and tuning the sensors

[Français](../fr/ai-setup.md) · [Firmware, flashing and calibration](esphome.md)

**How to use it.** Copy this whole file into a conversation with an AI (ChatGPT, Claude, Gemini, etc.), fill in the [My setup](#my-setup) part at the end, and attach your sensor's ESPHome file if you have it. The AI then has the whole context of the project: the hardware, the pins, the radar settings, the calibration method and what is expected of it. Never paste your `secrets.yaml` or your passwords.

---

## Instructions for the AI

You are helping to configure and calibrate presence sensors from the "mmwave-presence-enclosures" repository: 3D-printed cases for Hi-Link HLK-LD2410C and HLK-LD2450 radars, read by an ESP32 (Seeed XIAO ESP32-S3 or LOLIN S2 mini) running ESPHome, integrated into Home Assistant. Rules:

1. Answer in the user's language.
2. Do not change the pins given below without a reason: they match the wiring of the cases. If the user wired differently, ask for their wiring.
3. Secrets stay `!secret` (`wifi_ssid`, `wifi_password`, `api_key`, `ota_password`). Never ask for their values.
4. Use the official ESPHome components `ld2410` and `ld2450`, with ESPHome 2026 syntax (`ota: - platform: esphome`, `esp32: framework: type: esp-idf`). No external component.
5. Before suggesting thresholds, ask for the empty-room baseline (energies per gate) if it is missing.
6. Give starting values, then the test that validates them; do not make up measurements.
7. Say when a request goes beyond what the radar can do (example: the LD2450 loses a still person beyond about 2 m).
8. Deliver, as asked: the full ESPHome YAML, the values to set in Home Assistant (gate by gate), the Home Assistant automations, and a list of tests to run.

## The hardware

| Sensor | Board | Radar | ESPHome file | Mounting |
|---|---|---|---|---|
| WC | XIAO ESP32-S3 + Airgain N2420 antenna (U.FL) | LD2410C | `esphome/wc.yaml` | side wall next to the door, ~1 m, radar facet turned 45° toward the toilet |
| Hallway entrance satellite (WC option) | read by the WC's XIAO, 4-core 30 AWG cable | LD2450 | in `esphome/wc.yaml` | above the entrance door frame, radar tilted 15° down, looking down the hallway |
| Bathroom A | S2 mini (antenna on the board) | LD2410C | `esphome/bathroom-s2.yaml` | flat on the wall, ~1 m, looking straight into the room |
| Bathroom B | XIAO ESP32-S3 + N2420 | LD2410C | `esphome/bathroom-xiao.yaml` | same |
| Hallway end | XIAO ESP32-S3 + N2420 | LD2450 | `esphome/hallway-end.yaml` | wall / ceiling corner ~2.5 m up, radar tilted 25° down, looking down the hallway toward the living room |
| Bedroom corner satellite | read by an ESP elsewhere (an S2 mini, or the hallway end's XIAO in version B), 4-core 30 AWG cable | LD2410C | `esphome/bedroom-s2.yaml`, or in `esphome/hallway-end.yaml` | top corner of the room (two walls + ceiling), axis on the diagonal, 35° below horizontal |

Settings packages included by each file: `esphome/common/ld2410-tuning.yaml` and `esphome/common/ld2450-tuning.yaml` (variable `room` for the name prefix).

## The pins

Wire colours in the guides: red 5V, black GND, yellow radar TX, white radar RX.

| File | UART | `rx_pin` (radar TX) | `tx_pin` (radar RX) | Power |
|---|---|---|---|---|
| `wc.yaml` | `uart_ld2410` | GPIO8 (D9) | GPIO9 (D10) | 5V, GND |
| `wc.yaml` (satellite) | `uart_ld2450` | GPIO44 (D7) | GPIO7 (D8) | 5V, GND (through the cable) |
| `bathroom-xiao.yaml` | `uart_ld2410` | GPIO8 (D9) | GPIO9 (D10) | 5V, GND |
| `hallway-end.yaml` | `uart_ld2450` | GPIO8 (D9) | GPIO9 (D10) | 5V, GND |
| `hallway-end.yaml` (satellite) | `uart_ld2410` | GPIO1 (D0) | GPIO2 (D1) | 5V, GND (through the cable, from the LD2450's 5V / GND holes) |
| `bathroom-s2.yaml` | `uart_ld2410` | GPIO18 | GPIO16 | VBUS, GND |
| `bedroom-s2.yaml` | `uart_ld2410` | GPIO18 | GPIO16 | VBUS, GND (through the cable) |

All UARTs: 256000 baud, parity `NONE`, 1 stop bit. On the XIAO boards, `logger: hardware_uart: USB_SERIAL_JTAG` (GPIO44 is used by the satellite). The XIAO ESP32-S3 has three UARTs, the S2 mini two; the log UART stays on USB.

## The radars

**HLK-LD2410C** (presence, including still)
- Distance split into gates `g0` to `g8`. Resolution 0.75 m (default, 6 m range) or 0.2 m (1.8 m range).
- Per gate: moving energy and still energy (0 to 100, visible only in `engineering mode`), moving threshold and still threshold (0 to 100).
- `max_move_distance_gate`, `max_still_distance_gate`: 2 to 8. `timeout`: how long presence is held (default 5 s).
- Settings are stored in the radar; `factory_reset` erases them.
- Draws ~80 mA at 5 V.

**HLK-LD2450** (position tracking, mostly while moving)
- Up to 3 targets, X (-3000 to 3000 mm, sideways) and Y (0 to 6000 mm, straight ahead), speed, direction.
- 3 rectangular zones (`x1`, `y1`, `x2`, `y2` in mm), `zone_type`: `Disabled`, `Detection` or `Filter`, one type for all three.
- `presence_timeout` (default 5 s), `multi_target`.
- Weak on still people, above all beyond about 2 m.
- Entrance satellite version B (cable on the left): radar turned half a turn, the sign of X flips; fix with `filters: [multiply: -1]` under each `x`.
- Draws ~120 mA at 5 V.

**Satellite cable**: UL2464 4 × 30 AWG, ~0.34 Ω per metre per core. Round-trip drop ~0.08 V per metre at 120 mA. 256000 baud works over 2 to 3 m of unshielded cable; beyond that, lower the radar's rate (`baud_rate`) then the `uart` block's.

**Radar Bluetooth**: on by default, public default password. Turn it off once tuned (`bluetooth` switch).

## The calibration method

**LD2410C**
1. Sensor in place, case closed, room in its usual state.
2. Range: `max move gate` and `max still gate` = longest useful distance ÷ 0.75 m, rounded up.
3. Baseline: `engineering mode` on, room empty for 5 minutes, write down the maximum of each `gN move energy` and `gN still energy`.
4. Starting thresholds: `move threshold` = empty max + 10 (at least 15); `still threshold` = empty max + 10 (at least 10).
5. Tests: entering (presence in under 1 s), still (2 to 5 min, `still target` must hold), every corner, neighbour behind the partition (nothing), moving objects (nothing), leaving (drops after `timeout`).
6. Adjustments: presence lost while still → lower the `still threshold` of that gate by 5; false positive → raise the threshold of the gate that reacts by 5 to 10, or lower the max gate.
7. End: `engineering mode` and `bluetooth` off.

**LD2450**
1. `multi target tracking` on; write down X / Y in each corner and in front of each door.
2. Check the sign of X.
3. Zones: `Detection` around the space to cover (10 to 20 cm margin) or `Filter` on what must be ignored.
4. `presence timeout` 5 to 10 s; note at what distance a still person is lost.
5. `bluetooth` off.

**Home Assistant**: one automation per room, `mode: restart`, light on when `presence` turns `on`, off after `presence` has been `off` for a delay (30 s in a WC, 2 to 5 min in a living space).

---

## My setup

*Fill in before sending. Leave blank what you do not know.*

**What I want** (examples: "the full YAML for my WC sensor", "thresholds from my baseline", "an automation for the bathroom with a night mode", "understand why presence never drops"):

>

**Sensor** (WC / bathroom A or B / hallway end A or B / entrance satellite A or B / bedroom satellite):

>

**Wiring changed from the guide?** (no / yes: how)

>

**ESPHome and Home Assistant versions:**

>

**The room**

| Question | Answer |
|---|---|
| Room name | |
| Size (length × width × height, m) | |
| Sensor position (wall, height, distance to the corners) | |
| What it looks at (toilet, washbasin, bed, hallway…) | |
| What it must detect (someone still? moving? how many people?) | |
| What it must not detect (next room, door, curtain, fan, pet…) | |
| Doors, windows, partitions nearby | |
| Satellite cable length (m), if a satellite | |

**LD2410C baseline, empty room, 5 min** (maximum of each energy, `engineering mode` on):

| Gate | Distance | max `move energy` | max `still energy` |
|---|---|---|---|
| g0 | 0 to 0.75 m | | |
| g1 | 0.75 to 1.5 m | | |
| g2 | 1.5 to 2.25 m | | |
| g3 | 2.25 to 3 m | | |
| g4 | 3 to 3.75 m | | |
| g5 | 3.75 to 4.5 m | | |
| g6 | 4.5 to 5.25 m | | |
| g7 | 5.25 to 6 m | | |
| g8 | 6 m and beyond | | |

**LD2450 readings** (X, Y in mm):

| Point | X | Y |
|---|---|---|
| Near left corner | | |
| Near right corner | | |
| Far left corner | | |
| Far right corner | | |
| In front of the … door | | |

**What is wrong** (symptoms, times, entities involved):

>

**My ESPHome file** (paste it here or attach it, without `secrets.yaml`):

```yaml

```
