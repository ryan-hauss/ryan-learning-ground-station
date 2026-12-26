2026-10-17-rtl-sdr-v4-acquisition-gps-tradeoffs-and-dual-location-plan.md


### 🛰️ October 17 Session Summary


**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**


**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - SDR / Code / Positioner  
**Subsystem:** RTL-SDR Blog V4 Acquisition, RF Pipeline Pivot, GPS/RTK Trade-offs & Dual-Location Plan  


**Date:** October 17, 2026  
**Time / Duration:** N/A – N/A (~10 hrs in lab)  
**Contributors:** Ryan H. (GSN Team Lead, CSU Fort Collins)  


**Objective:** Integrate a newly acquired RTL-SDR Blog V4 into the ground station plan, evaluate indoor/outdoor GPS and demonstration trade-offs, and split near-term work between lab rotator development and at-home SDR/GNU Radio learning.  


*Retroactively reconstructed from session chat logs, needs to be edited*


---


#### 1. Baseline & Changelog  
**GitHub Repo:** Uncommitted WIP (draft Python update proposed in chat; not confirmed as run on hardware)  


<details open>
<summary><b>Python Controller (mission_control.py draft) — </b> <code>Untested</code></summary>


- **Baseline:** Prior dual-axis `pyserial` script (`mission_control.py`) drafted using single-byte `'A'/'a'/'E'/'e'` commands at 115200 baud (~11.37 steps/deg).
- **Added:** Software failsafe clamps (`MIN_AZIMUTH = -180`, `MAX_AZIMUTH = 180`, `MIN_ELEVATION = 0`, `MAX_ELEVATION = 90` in the chat draft) and global position tracking (`current_az_steps`, `current_el_steps`) to calculate relative step deltas (`delta_az`, `delta_el`) instead of returning to home every update.
- **Changed:** Updated the proposed `mission_control.py` loop to test incremental target moves (`(30, 20)` → `(35, 45)` → `(0, 0)`) with a `0.005` s pulse delay.
- **Fixed:** None


</details>




<details>
<summary><b>Controller Firmware (Custom Ground Station Protocol v1.0)</b> — <code>Unchanged</code></summary>


- **Baseline:** Zero-library dual-axis Arduino sketch listening for `'A'/'a'/'E'/'e'` at 115200 baud on the OEM Arduino Uno R3 clone (ATmega328P / CH340).
- **Added:** None
- **Changed:** None
- **Fixed:** None


</details>




<details>
<summary><b>Rotator Hardware</b> — <code>Unchanged</code></summary>


- **Control Box / Compute:** Left in the lab; Arduino is now strictly a dedicated motor actuator (removed from the RF/telemetry data path).
- **Gen R1 (28BYJ-48):** Left in the lab with stepper motors, ULN2003 driver boards, and power supplies; still pending full dual-axis software integration.
- **Gen 1.5 (Kenpro G-5400B):** Unchanged.
- **Gen R2 (NEMA 17):** Unchanged.


</details>




<details open>
<summary><b>SDR Subsystem</b> — <code>Updated</code></summary>


- **Hardware (RTL-SDR / Coax / Antennas):** Acquired a genuine **RTL-SDR Blog V4 dongle** (500 kHz – 1.76 GHz), replacing the nRF24L01 modules for the ground station base. Noted a mismatched 2.4 GHz/Wi-Fi antenna (yellow ring at tip) was attached; needs swapping to the long Sub-GHz whip antenna (915 MHz / 868 MHz) on the golden SMA adapter. Brought home the SDR, antennas, coax cables, Adafruit Ultimate GPS, and old transmitters.
- **GNU Radio / Software:** Planned next steps for home setup: install WinUSB driver via Zadig (and `rtlsdr.dll` patches if required for V4 architecture) per the RTL-SDR Blog V4 Quickstart Guide, then build a basic GRC waterfall flowgraph (`RTL-SDR Source` at `915e6` → `QT GUI Sink`).


</details>




<details open>
<summary><b>Satellite Subsystem</b> — <code>Updated</code></summary>


- **Heltec Hardware:** Brought the Heltec unit home ("heltek with thingy") for at-home LoRa transmit testing alongside the RTL-SDR V4. Recommended bringing both USB Type-C (Heltec V4) and Micro-USB cables (older white Heltec V3 / GPS boards) plus a CR1220 coin cell battery for the Adafruit Ultimate GPS.
- **Firmware:** Unchanged (planned a simple LoRa transmit example sketch at home for the RTL-SDR waterfall "Light Up Test").


</details>




**Active Invariants:** Serial 115200 baud (A/a/E/e) | Gen R1 Limits: Az ±180.0°, El -46.0° to +51.0° (11.3778 steps per degree) | TUI Width: 69 chars | Heltec TX: 0 dBm max


---


#### 2. Session Notes
*(Main lab-notebook log: small bench discoveries, hardware quirks, pinout maps, measurement tables, ASCII diagrams, or embedded photos)*


- **New SDR Data Pipeline (No nRF24L01 Needed):** Acquiring the RTL-SDR Blog V4 removes the nRF24L01 hobby radio modules and takes the Arduino completely out of the telemetry data path:
```text
[ Heltec Satellite Prop ] ──(Real LoRa Radio Packet)──► [ Black RTL-SDR V4 Dongle ]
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
- **Antenna Mismatch Warning:** The small antenna attached to the RTL-SDR V4 has a **yellow ring around the tip** — a generic 2.4 GHz / Wi-Fi antenna likely from the nRF modules or a dev kit. It is too short for 915 MHz LoRa; swap it for the **long 915 MHz / 868 MHz Sub-GHz whip antenna** onto the golden SMA adapter before testing.
- **Why GPS Struggles Indoors / Short Range:** Based on feedback from knowledgeable friends, GPS signals (~12,000 miles away) struggle through concrete/metal roofs ("No Fix"), and standard GPS accuracy is roughly **2.5 to 5 meters (8 to 16 feet)** — larger than a ~5-foot lab table. At short range, readings can jump erratically or show no motion.
- **Friend's Outdoor Showcase Note:** At a previous outdoor showcase, the team walked far away to clear the GPS error window and used manually set offsets, which worked.
- **GPS RTK & Budget Options:** A friend mentioned GPS RTK (centimeter-level / <1 inch accuracy using a fixed Base Station + moving Rover), though it is typically expensive. Notes recorded for potential future exploration:
  - Current inventory already has two GPS modules: **Quectel L76K** (on Heltec) and **Adafruit Ultimate GPS** (ground station), which could potentially be used for Python-side differential error subtraction ("Poor Man's RTK").
  - Budget RTK breakout upgrades to keep in mind: **u-blox NEO-M8P** or **ZED-F9P** (~$50–$100).
- **Bookmarked Reference Resources:**
  - *Lab / Serial:* PySerial Documentation; Arduino Serial Communication Guide.
  - *Home / SDR:* RTL-SDR Blog V4 Official Quickstart Guide (Zadig / WinUSB / `rtlsdr.dll` notes); GNU Radio Guided Tutorials (Tutorial 1: Digital Modulation, Tutorial 2: Working with Blocks); Radiosonde / weather-balloon tracking community guides for RTL-SDR GPS packet decoding.
- **Equipment Split (End of 10-Hour Shift):**
  - *Taken home:* RTL-SDR V4, Heltec unit ("heltek with thingy"), antennas and coax cables, Adafruit Ultimate GPS ("big gps"), old transmitters. (Also suggested to pack: USB Type-C cable, Micro-USB cable, and a CR1220 coin cell battery for GPS warm-start testing.)
  - *Left in lab:* Arduino base, 28BYJ-48 stepper motors, ULN2003 driver boards, power supplies.


---


#### 3. Decisions, Trade-offs & Options Explored
*(Capture both finalized choices and rejected paths so future sessions don't re-explore dead ends)*


- **Ground Station RF Receiver (RTL-SDR Blog V4 vs. nRF24L01):**
  - **Chosen:** RTL-SDR Blog V4 directly into GNU Radio on the laptop.
  - **Rejected:** nRF24L01 radio modules on the Arduino base.
  - **Why & Trade-off:** Matches the real university ground station stack (500 kHz – 1.76 GHz covers 433/868/915 MHz LoRa), removes the Arduino from the data path, and eliminates the nRF simulation layer. Requires installing Zadig WinUSB drivers (and V4-specific `rtlsdr.dll` patches if needed).
- **GPS / Demonstration Strategy (Real LoRa+GPS vs. Bluetooth vs. Simulated Path vs. Hot-Swappable Input):**
  - **Explored:**
    - *Bluetooth GPS ("gimmick"):* Reliable for demos, but bypasses real RF/SDR decoding.
    - *Simulated Orbital Path (HIL):* Smooth indoor demo while keeping real 915 MHz LoRa → RTL-SDR → GNU Radio pipeline, but doesn't let a bystander move the prop by hand.
    - *Hot-Swappable Input Architecture:* Mode 1 outdoor (real GPS → LoRa → RTL-SDR → GNU Radio), Mode 2 indoor (hobby joystick / mouse / simulated path feeding the same Python tracking engine).
  - **Chosen direction for now:** Focus on building the real LoRa → SDR → GNU Radio pipeline while accepting imprecise indoor tracking as long as failsafes prevent runaway rotation.
- **Work Split (Dual-Location Focus):**
  - **Chosen:** (a) In the lab: get the physical rotator base working reliably with software failsafes; (b) At home: learn RTL-SDR V4 + GNU Radio LoRa reception and packet decoding.
  - **Why & Trade-off:** Keeps hardware storage simple and breaks the project into two manageable, decoupled tracks.


---


#### 4. Anomalies & Open Bugs


- **Draft Elevation Limit Mismatch:** The drafted `mission_control.py` snippet uses `MIN_ELEVATION = 0` to `MAX_ELEVATION = 90`, which conflicts with the active Gen R1 hardware invariant (`El -46.0° to +51.0°`). Update the code constants to match the physical bracket limits before running on the rig.
- **Mismatched SDR Antenna:** Yellow-ringed 2.4 GHz/Wi-Fi antenna is currently attached to the RTL-SDR V4; must swap to the long 915 MHz/868 MHz whip antenna before LoRa testing.
- **Rotator Still Pending Full Dual-Axis Integration:** After a 10-hour lab session, the dual-axis rotator is still not fully working end-to-end; software limit/delta-step script is drafted but untested.
- **Indoor GPS Limitations:** Standard GPS accuracy (2.5–5 m) and indoor signal attenuation remain unresolved constraints for live tabletop hand-tracking demonstrations.


---


#### 5. Immediate Next Steps (Next Session)


1. **At home (Task B — SDR/LoRa):** Swap the yellow-ring 2.4 GHz antenna on the RTL-SDR V4 for the long Sub-GHz whip antenna on the golden SMA adapter.
2. **At home (Task B — Drivers):** Follow the RTL-SDR Blog V4 Official Quickstart Guide to install the WinUSB driver via Zadig (and `rtlsdr.dll` patches if needed).
3. **At home (Task B — GRC Test):** Build a basic GNU Radio Companion flowgraph (`RTL-SDR Source` at `915e6` → `QT GUI Sink`) and run a Heltec LoRa transmit sketch to verify the RF spike on the waterfall display.
4. **In the lab (Task A — Rotator):** Reconcile elevation software limits (`-46.0°` to `+51.0°` active invariant vs. `0°`–`90°` draft) and test the updated delta-step `mission_control.py` on the dual-axis Gen R1 rig.
