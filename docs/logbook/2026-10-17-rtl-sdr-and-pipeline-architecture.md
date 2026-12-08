### 🛰️ October 17 Session Summary


```yaml
mdate: 2026-10-17 00:00
tags:
  - CubeSat
  - RLGS
  - Logbook

```


**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**


**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - SDR/RF & Code  
**Subsystem:** RTL-SDR V4 Integration, Telemetry Architecture & Rotator Failsafes


**Date:** October 17, 2026  
**Time / Duration:** N/A – N/A (~10 hrs)  
**Lead:** Ryan H. (GSN Team Lead, CSU Fort Collins)  


**Objective:** Acquire and integrate a Genuine RTL-SDR Blog V4 dongle to replace the planned nRF24L01 receiver path, define indoor/outdoor telemetry and positioning strategies, design software rotator failsafes, and split development into lab (mechanical/serial) and at-home (SDR/GNU Radio) tracks.  


*Retroactive, slopped, unedited.*


---


#### 1. Baseline & Changelog  
**GitHub Repo:** Uncommitted WIP (`mission_control.py` updated locally with boundary failsafes and relative delta tracking)  


<details open>
<summary><b>Python Controller (v1.2 ➔ v1.3 / mission_control.py) — </b> <code>Untested</code></summary>


  * **Added:** Software boundary limits (`MIN_AZIMUTH = -180`, `MAX_AZIMUTH = 180`, `MIN_ELEVATION = 0`, `MAX_ELEVATION = 90`) in `update_rotator_position()` to prevent cable wrap/damage.
  * **Changed:** Refactored `mission_control.py` to track global step state (`current_az_steps`, `current_el_steps`) and compute relative step deltas (`delta_az`, `delta_el`) instead of returning to home between coordinates.
  * **Fixed:** Prevented full-reset jitter between sequential coordinate updates.


</details>




<details>
<summary><b>Controller Firmware (v1.0)</b> — <code>Unchanged / Locked</code></summary>


- **Added:** Unchanged
- **Changed:** Unchanged
- **Fixed:** Unchanged


</details>


<details>
<summary><b>Rotator Hardware</b> — <code>Unchanged</code></summary>


- **Control Box / Compute:** Left in lab for subsequent mechanical testing.
- **Gen R1 (28BYJ-48):** Unchanged (left on lab workbench).
- **Gen 1.5 (Kenpro G-5400B):** Unchanged
- **Gen R2 (NEMA 17):** Unchanged


</details>


<details open>
<summary><b>SDR Subsystem</b> — <code>Acquired / Hardware Staged</code></summary>


- **Hardware (RTL-SDR / Coax / Antennas):** Acquired Genuine RTL-SDR Blog V4 dongle (`500 kHz – 1.76 GHz`), Sub-GHz (`915 MHz / 868 MHz`) long whip antenna + SMA adapter, coax cables, Adafruit Ultimate GPS, and legacy transmitters; packed for at-home bench testing.
- **GNU Radio / Software:** Defined real-RF ground station pipeline (`Heltec 915 MHz LoRa TX` ➔ `RTL-SDR V4` ➔ `GNU Radio Companion` ➔ `UDP` ➔ `Python Tracking Engine` ➔ `Arduino Serial`).


</details>


<details open>
<summary><b>Satellite Subsystem</b> — <code>Hardware Staged</code></summary>


- **Heltec Hardware:** Heltec V4 (with Quectel L76K GPS) and older white Heltec V3 packed for at-home RF/LoRa transmission testing.
- **Firmware:** Unchanged (planned simple LoRa TX beacon / simulated orbital coordinate test sketch for home testing).


</details>




**Active Invariants:** Serial 115200 baud (A/a/E/e) | Gen R1 Limits: Az ±180.0°, El 0.0° to +90.0° (11.3778 steps per degree) | TUI Width: 69 chars | Heltec TX: 0 dBm max

---

#### 2. Key Engineering Decisions (ADR Style)


**Replace nRF24L01 Ground Receiver with Genuine RTL-SDR Blog V4:**
* **Context:** Acquired a Genuine RTL-SDR Blog V4 dongle (`500 kHz – 1.76 GHz`), eliminating the need to simulate an SDR using an Arduino-bridged 2.4 GHz nRF24L01 module.
* **Decision:** Dropped the nRF24L01 ground station receiver plan and routed RF reception directly through the RTL-SDR V4 into GNU Radio Companion over USB, leaving the Arduino Uno clone strictly as a dedicated motor actuator.
* **Trade-off:** Requires Zadig WinUSB driver setup and GNU Radio demodulation flowgraphs, but authentically mirrors the university ground station architecture and receives real Sub-GHz (`915 MHz`) LoRa packets directly from the Heltec V4.

**Hot-Swappable Input & Hardware-in-the-Loop (HIL) Telemetry Strategy:**
* **Context:** Real GPS suffers from indoor signal blockage ("No Fix") and a ~2.5–5 m error window that exceeds tabletop demonstration dimensions, while a pure Bluetooth GPS bypass would hide the RF/SDR learning stack.
* **Decision:** Keep the real LoRa ➔ RTL-SDR ➔ GNU Radio RF pipeline intact while supporting swappable coordinate sources: live Quectel L76K GPS for outdoor courtyard showcases, simulated orbital paths flashed to the Heltec V4 for indoor RF testing, and optional local joystick/mouse input or Differential GPS ("Poor Man's RTK" subtracting stationary Adafruit Ultimate GPS drift from the Heltec rover) for indoor tracking demos.
* **Trade-off:** Adds software input abstraction to the Python tracking engine, but preserves full RF transparency while avoiding indoor GPS jitter.

**Software Failsafes & Relative Delta Tracking in Python:**
* **Context:** Unconstrained rotation commands risk twisting/ripping the coax cable connected to the moving antenna bracket, and resetting to `(0, 0)` between updates wastes time and causes mechanical wear.
* **Decision:** Clamped Azimuth (`-180°` to `+180°`) and Elevation (`0°` to `+90°`) in `mission_control.py` and introduced stateful step tracking (`delta_az`, `delta_el`) so the rotator moves only the incremental difference between coordinates.
* **Trade-off:** Software step tracking is open-loop (no physical limit switches or encoders yet), so manual mechanical zeroing is required before starting a session.

---

#### 3. Anomalies & Open Bugs


* **2.4 GHz vs. 915 MHz Antenna Mismatch:** The small yellow-ring antenna initially attached to the SDR is tuned for 2.4 GHz Wi-Fi/nRF bands and will attenuate 915 MHz LoRa signals; must swap to the long Sub-GHz whip antenna via SMA adapter before transmitting.
* **Indoor GPS Precision Window:** Standard GPS error (~2.5–5 m) is larger than the indoor lab test space and prone to indoor dropouts, requiring simulated coordinates or outdoor range testing to avoid erratic motor hunting.
* **Untested Rotator Failsafe Code:** The updated `mission_control.py` with boundary clamping and relative step deltas has not yet been executed on the physical lab rig (end of ~10-hour lab shift).

---

#### 4. Technical Execution


**Updated End-to-End Real SDR Ground Station Pipeline:**
```text
[ Heltec Satellite Prop ] ──(Real LoRa Radio Packet @ 915 MHz)──► [ Black RTL-SDR V4 Dongle ]
                                                                           │
                                                                (Raw USB Digital IQ Data)
                                                                           │
                                                                           ▼
                                                               [ TERMINAL 1: GNU Radio ]
                                                                Decodes the real signal bits.
                                                                           │
                                                                   (Local UDP Network)
                                                                           │
                                                                           ▼
                                                               [ TERMINAL 2: Python Engine ]
                                                                Calculates tracking math angles.
                                                                           │
                                                                   (USB / 5V Logic)
                                                                           │
                                                                           ▼
                                                                [ Ground Station Arduino ]
                                                                Pulses the 28BYJ-48 motors.
```

**Dual-Track Lab vs. Home Hardware Split:**
* **Lab Bench (Retained):** Arduino Uno CH340 clone, dual ULN2003 drivers, 28BYJ-48 balsa/bracket gimbal, and external power supply.
* **Home Bench (Packed):** RTL-SDR Blog V4 + Sub-GHz whip antenna, Heltec V4 + Heltec V3, Adafruit Ultimate GPS, coax cables, legacy transmitters (plus Micro-USB, USB-C, and CR1220 coin cell).

---

#### 5. Immediate Next Steps (Next Session)


1. **At Home (SDR Setup):** Install Zadig WinUSB drivers (and any required `rtlsdr.dll` V4 patches) per the RTL-SDR Blog V4 Quickstart Guide.
2. **At Home (GNU Radio):** Build an initial GRC listener flowgraph (`RTL-SDR Source` tuned to `915e6` ➔ `QT GUI Frequency/Waterfall Sink`) and verify live RF spectrum spikes from a basic Heltec LoRa TX sketch.
3. **In Lab (Rotator Verification):** Test the updated `mission_control.py` on the physical Gen R1 rig to confirm relative delta tracking and `±180°` Az / `0°–90°` El software failsafes.
