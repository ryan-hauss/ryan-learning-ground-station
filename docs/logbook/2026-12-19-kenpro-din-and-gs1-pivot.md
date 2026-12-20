### 🛰️ December 19 Session Summary


**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**


**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - Positioner / Code  
**Subsystem:** Gen 1.5 (Kenpro G-5400B) Harness, 8-Pin DIN Breakout & Control Architecture Planning  


**Date:** December 19, 2026  
**Time / Duration:** 12:30 - 6:00 PM (~5.5 hours)  
**Contributors:** Ryan, Conner


**Objective:** Complete rotator-to-control-box wiring for Gen 1.5 (Kenpro G-5400B), fabricate a breadboard breakout for the rear 8-pin DIN external control port, document the DIN control interface, and record the Dec 18 UNP meeting debrief and GS1/Gen 1.5 integration proposal.  


*Any human added notes go here. (So don’t touch this part)*


---


#### 1. Baseline & Changelog  
**GitHub Repo:** Uncommitted WIP / No code commits this session (documentation update only; reference links, existing breadboard photo, and whiteboard photo pending upload to `docs/`).  


<details>
<summary><b>Python Controller (v1.4.2 last noted in prior logs) — </b> <code>Unchanged</code></summary>


- **Baseline:** No code edited this session; last referenced milestone in prior logs is `v1.4.2` (verify against current repo HEAD). Evaluated running the existing native TUI over SSH on the GS1 site computer and prioritized pass tracking as the next software milestone.
- **Added:** None
- **Changed:** None
- **Fixed:** None


</details>




<details>
<summary><b>Controller Firmware (v1.0.0)</b> — <code>Unchanged</code></summary>


- **Baseline:** Arduino Uno half-step firmware (`uno_halfstep.ino`) remains locked for Gen R1; outlined future unified multi-schema firmware, COM/identity handshake, and idle coil de-energize stop-bit behavior.
- **Added:** None
- **Changed:** None
- **Fixed:** None


</details>




<details open>
<summary><b>Rotator Hardware</b> — <code>Updated</code></summary>


- **Control Box / Compute:** ESP32 (previously logged as ESP32-C3) is currently out of service with header pins removed; Arduino Uno remains the active test controller. Located an undocumented ~4-month-old transistor/resistor breadboard (~August 2026) for future Gen 1.5 DIN switching.
- **Gen R1 (28BYJ-48):** Unchanged mechanically; demonstrated with the laptop controller and locked as the active test rig for pass-tracking software.
- **Gen 1.5 (Kenpro G-5400B):** Both Azimuth and Elevation harnesses are now wired with heat-shrunk ring terminals between the tripod-mounted rotator and the control box (upgrading from the Nov 21 single-axis fork-terminal state). Cut the 8-pin DIN cable, crimped white insulated bootlace ferrules onto all 8 internal conductors, and built a custom perfboard screw-terminal-to-breadboard breakout adapter. Recorded `15.95 V` across Pins 2–8 during initial probing.
- **Gen R2 (NEMA 17):** Unchanged / paused — A4988 integration and hardware upgrades held until pass-tracking software is validated on Gen R1.


</details>




<details>
<summary><b>SDR Subsystem</b> — <code>Unchanged</code></summary>


- **Hardware (RTL-SDR / Coax / Antennas):** No changes to RLGS SDR hardware; noted that campus GS1 already maintains an operational RF/SDR receive path.
- **GNU Radio / Software:** No changes to RLGS `sdr/` code; noted GS1's existing radio pipeline could pair with Gen 1.5 and RLGS control software.


</details>




<details>
<summary><b>Satellite Subsystem</b> — <code>Unchanged</code></summary>


- **Heltec Hardware:** Unchanged (team-level UNP conical SAR CubeSat proposal update logged separately under Section 2).
- **Firmware:** Unchanged.


</details>




**Active Invariants:** Serial 115200 baud (A/a/E/e) | Gen R1 Limits: Az ±180.0°, El -46.0° to +51.0° (11.3778 steps per degree) | TUI Width: 69 chars | Heltec TX: 0 dBm max


---


#### 2. Session Notes

- **Yaesu G-5400B / G-5600B Manual Reference:**
  - Archived the official instruction manual PDF at `docs/references/yaesu-g5400b-manual.pdf` (N3UJJ.COM library copy). Key details not already logged elsewhere:
    - **Speeds (@ 60 Hz):** `G-5400B` Azimuth 360° ≈ **53 s** (`G-5600B` ≈ 50 s); Elevation 180° ≈ **58 s** (PDF p. 3 / printed p. 2).
    - **Duty cycle:** **5 min** max continuous (PDF p. 3 / printed p. 2); up to 10 min only with ≥10 min rest afterward (PDF p. 8 / printed p. 7); internal thermal sensors present in both units (PDF p. 2).
    - **Simultaneous command quirk:** Asserting `UP`+`DOWN` or `LEFT`+`RIGHT` simultaneously drives **UP** or **RIGHT (CW)** (PDF p. 5 / printed p. 4).
    - **Calibration & fuse:** Meter zero via front `0 ADJ` screws (power off) and 180° span via rear `FULL SCALE` pots (PDF p. 5 / printed p. 4); spare fuse **2A** (117V AC) / **1A** (220V AC) (PDF p. 3 / printed p. 2).
    - **Schematic:** Documents the internal `RY1–RY4` relays, `2SA1015` transistors, and rear 8-pin DIN connections (PDF p. 9; useful backup while verifying the DIN breakout pinout).

[Yaesu G-5400B manual](../references/YAESU-g5400b-manual.pdf)

- **Gen 1.5 Rotator Wiring & 8-Pin DIN Breakout Build:**
  - Crimped and heat-shrunk ring terminals onto the rotator/control-box harness wires and connected **both Azimuth and Elevation** between the tripod-mounted Kenpro rotator and the dual-meter control box. In `assembled rotator.jpg`, sleeved black looms route both axes along the tripod to the control box on the bench.

<img src="../images/assembled-rotator.JPG" alt="assembled kenpro rotator" width="400">

  - Cut the 8-pin DIN cable in half, stripped the 8 internal conductors (`White, Green, Brown, Yellow, Blue, Red, Black, Grey`), and crimped ferrules onto each wire.
  - Conner assembled a custom perfboard breakout adapter with two 4-pin green screw terminal blocks soldered to breadboard pin headers underneath, adapting the rear 8-pin DIN port directly to a solderless breadboard.
  - Screw-terminal order left-to-right in `8 pin DIN breakout board.jpg` (`1–8`):
    - Left 4-pin block: **1 = White**, **2 = Green**, **3 = Brown**, **4 = Yellow**
    - Right 4-pin block: **5 = Blue**, **6 = Red**, **7 = Black**, **8 = Grey**
  - Recorded **`15.95 V` across Pins 2–8** during initial probing (see Anomalies for open-circuit vs. short-circuit clarification).

<img src="../images/8-pin-din-breakout-board.jpg" alt="8-pin DIN breakout board" width="500">

- **8-Pin DIN Pinout Comparison (Online Reference vs. Cable Colors vs. Bench Observations):**
  - Online reference diagrams show the rear **female control-box socket** (notch **UP**), whereas the cable-color diagram (`8 Pin / 270°`) was drawn notch **DOWN** and rotated 180° for copying.

| DIN Pin | Online Reference Signal | Online Reference Color | Cable Wire Color (`My Attempt`) | Bench Observations (Unverified) |
| :--- | :--- | :--- | :--- | :--- |
| **1** | Elevation-FB | Orange | **White** | Behaved like a direction control pin (Up/Left or Up/Right) |
| **2** | Right | White | **Green** | Behaved like a direction control pin; `15.95 V` measured across Pins 2–8 |
| **3** | Up | Yellow | **Brown** | Showed potentiometer readout (Azimuth) |
| **4** | Left | Brown | **Yellow** | Unverified |
| **5** | Down | Blue | **Blue** | Unverified |
| **6** | Azimuth-FB | Green | **Red** | Showed unregulated `~15–17 V` power instead of Pin 7 |
| **7** | +VE (`~17 V` unregulated) | Red | **Black** | Showed voltage (possible Elevation potentiometer) |
| **8** | Ground | Black | **Grey** | Ground (to be confirmed with continuity check) |

  - *[Mirror-Flip Hypothesis]*: Viewing the **front mating face of a male plug** instead of the **rear female socket** mirrors left↔right with the notch up—swapping **`6 ↔ 7`**, **`1 ↔ 3`**, and **`4 ↔ 5`**, while leaving **`2`** and **`8`** unchanged. This aligns with the observed Pin 6/7 and Pin 1/3 discrepancies and will be verified via multimeter continuity next session.

<img src="../images/8-pin-din-pinout-attempt.jpg" alt="8-pin DIN pinout attempt" width="500">

[Link to Original Pinout Reference](https://www.george-smart.co.uk/projects/pc_rotator_interface/)

- **External Control Interface Research (Groups.io Reference — `10/30/20`):**
  - **Dave W6OQ (`#13922`):** Notes external control shields use four single-transistor channels with collectors connected to the 8-pin DIN directional pins. Collector voltage is **sourced by the rotator controller** (high when off, pulled to `~2.5 V` or less when commanded on; `10 V` is insufficient). NPN base voltage should read `0 V` off / `0.6–0.7 V` on; verify transistor pinouts prior to assembly.
  - **Steve VE3RX (`#13923`):** Confirms Yaesu AZ/EL controllers (**G5400, G5500, G5600**) activate motion by **pulling control pins to ground** (driving internal transistors that close the relays). Current draw is low (**`~1 mA`**, `±1–2 mA`). External interfaces **must never supply voltage** to the DIN control pins—only conduct to ground when active. Open-circuit voltages across the 4 control lines are typically **`~11–14 V`** depending on line voltage. `ULN2803A` driver arrays are a verified switching option, and internal diodes protect against reverse voltage.
  - Open question (Conner): confirm exact voltage/current behavior when pulling a control line to ground on this specific unit.

[Link to Forum Post](https://groups.io/g/radioartisan/topic/g5400_problems/77899765)

<img src="../images/forum-post.jpg" alt="forum post" width="400">

- **GitHub Reference Schematic & Existing Breadboard:**
  - Reviewed `github schematic.PNG` pairing **`J1` (`MJ-173` 8-pin DIN)** with an **`Arduino_Nano_v3.x`** and four **`Q_NPN_BCE`** transistors (`Q1–Q4`, common-emitter to GND, **`R1–R4 = 10 kΩ`** base resistors):
    - `J1 Pin 1` → Arduino **`A3`** (analog feedback)
    - `J1 Pin 6` → Arduino **`A2`** (analog feedback)
    - `J1 Pin 2` → `Q2` collector (`R3` → **`D4`**)
    - `J1 Pin 3` → `Q3` collector (`R2` → **`D3`**)
    - `J1 Pin 4` → `Q4` collector (`R1` → **`D2`**)
    - `J1 Pin 5` → `Q1` collector (`R4` → **`D5`**)
    - `J1 Pin 7` → **`×` (No Connect)** — unused auxiliary power rail
    - `J1 Pin 8` → **GND** (shared with Arduino GND pins `4` & `29`)
  - Identified an undocumented ~4-month-old breadboard (~August 2026) containing transistors and multiple resistors; left untouched until all 8 DIN pins are verified on the breakout.

[Link to Other Person’s Github](https://github.com/hspil/antenna_rotator_controller/tree/master/controller-schematic)

<img src="../images/github-schematic.jpg" alt="schematic" width="400">


- **GS1 vs. Gen 1.5 Integration Concept:**
  - **Current campus status:** **GS1** (Powerhouse roof) has a working RF/SDR/GNU Radio receive pipeline but relies on an overly complex, non-functional custom control stack. **Gen 1.5** (Kenpro) has reliable commercial hardware with microcontroller-ready DIN control but no RF chain yet.
  - **Proposed architecture:** Pair **GS1's existing RF/SDR pipeline** with **Gen 1.5** driven by the **RLGS Python controller** running directly on the GS1 site computer and accessed via **SSH + native TUI**.

- **3-Tier Control Architecture:**
  - **Tier 1 — Host Computer / Laptop (or GS1 site computer via SSH):** Runs pass calculations, control software, and TUI.
  - **Tier 2 — Microcontroller Box:** Houses Arduino or ESP32; translates host commands into the active rotator schema and handles telemetry/feedback where supported.
  - **Tier 3 — Motor / Rotator Control Box:** Contains motor drivers/relays and high-current power (`ULN2003A`, `A4988`, or Kenpro G-5400B control box).

- **Software & Firmware Backlog Brainstorm:**
  - **Pass tracking (highest priority):** Implement and validate on Gen R1 + Arduino Uno.
  - **Startup / COM-port selection:** Add a startup check that detects serial connections and prompts for port selection instead of hardcoding `COM6`/`COM7`.
  - **Multi-schema firmware / target selection:** Single base firmware supporting manual or auto-configured targets (`Gen R1` half-step `ULN2003A`, `Gen R2` `A4988` STEP/DIR, `Gen 1.5` NPN ground-switching + potentiometer readback).
  - **Stop-bit / idle coil de-energize:** Add an end-of-motion bit to de-energize stepper coils after moves finish (mitigating idle motor heating on Gen R1/R2) and create idle windows for upstream telemetry.
  - **Arduino Uno vs. ESP32 constraints:** On Uno, simultaneous command streaming, continuous pot readback, and GPS polling may exceed bandwidth; workarounds include single boot-time GPS query and reading potentiometers only during idle stop-bit intervals.


- **UNP (University Nanosatellite Program) Proposal Update (Dec 18 Meeting Debrief):**
  - Open Orbit CubeSat team (< 3 years old) was approached by UNP representatives following SmallSat to encourage submitting a proposal (coordinated via Chandra).
  - **Grant scope:** **`$50,000`**. Selected teams send **3 members** to a paid mission-planning workshop.
  - **Proposed concept (Senior Design tie-in):** Conical phased-array **SAR** (Synthetic Aperture Radar) using electronic **beamforming** to sweep a conical scan pattern without moving mechanical parts.


---


#### 3. Decisions, Trade-offs & Options Explored

- **Software-First Pass Tracking vs. Further Hardware Upgrades:**
  - **Chosen:** Pause hardware modifications and focus on **pass-tracking software using Gen R1 + Arduino Uno** (**no ESP32, no A4988s**).
  - **Rejected (for now):** Borrowing Conner's ESP32, repairing the pinless ESP32 immediately, or migrating to A4988 drivers prior to completing pass tracking.
  - **Why & Trade-off:** Gen R1 + Uno is already operational and sufficient to validate pass tracking. Defers concurrent feedback/GPS and multi-schema hardware testing until software is complete.

- **Standalone Offline Microcontroller Software:**
  - **Rejected (deferred):** Stripped-down control software running locally without a host computer.
  - **Why & Trade-off:** Lower immediate impact than pass tracking and Gen 1.5 integration.

- **Keep Gen R1 on ULN2003A vs. Migrating Gen R1 to A4988s:**
  - **Chosen:** Keep **Gen R1 (28BYJ-48)** on `ULN2003A` drivers and reserve **A4988s** for **Gen R2 (NEMA 17)**.
  - **Why & Trade-off:** Cleanly separates discrete stepping (`R1`) from STEP/DIR (`R2`) schemas without modifying working hardware.

- **Unused +15–17 V Auxiliary Power Pin on 8-Pin DIN:**
  - **Chosen:** Leave the unregulated `+VE` pin unconnected (matching `github schematic.PNG`, which leaves Pin 7 NC).
  - **Why & Trade-off:** Microcontroller is powered externally; avoids extra wiring and voltage-regulation risk.

- **GS1 / Gen 1.5 Integration Proposal:**
  - **Chosen:** Introduce RLGS and the Gen 1.5 + GS1 RF pairing concept to Jake and the ground station team alongside Conner.
  - **Why & Trade-off:** Ensures full team alignment before modifying the shared Powerhouse station architecture.


---


#### 4. Anomalies & Open Bugs

- **`15.95 V` Reading Across Pins 2–8:** Recorded as `15.95 V across short pin 2-8`—slightly above the `~11–14 V` open-circuit range noted on Groups.io. Clarify whether this was an open-circuit measurement or a loaded measurement, and measure ground-pull current (`mA` range) before wiring transistors.
- **8-Pin DIN Pinout Mismatch (`6 ↔ 7` & `1 ↔ 3` Suspected Swap):** Online pinout assumes the **female control-box socket** view, while the cable diagram was drawn looking at the **male plug** notch-down. Mirroring left↔right swaps `6↔7`, `1↔3`, and `4↔5` while leaving `2` and `8` unchanged—untested hypothesis pending multimeter continuity check.
- **Non-Standard Ground Wire Color:** Cut DIN cable uses **Grey** on Pin 8 (Ground) rather than black or green.
- **Out-of-Service ESP32:** Header pins remain removed from Ryan's ESP32 (previously logged as ESP32-C3), blocking ESP32-based testing until re-pinned or replaced.
- **Undocumented ~4-Month-Old Transistor/Resistor Breadboard:** Transistor part numbers, pinouts (`BCE` vs. `EBC`/`CBE`), and resistor values are unverified; must be traced before connecting to the Kenpro DIN port.
- **Stepper Idle Heating (Gen R1/R2):** Motor drivers remain energized after moves complete, causing motor heating until a stop-bit / coil-disable command is added to firmware and host software.
- **Arduino Uno Telemetry Bandwidth Uncertainty:** Unverified whether an Uno can handle bidirectional command streaming, potentiometer feedback, and GPS polling simultaneously.
- **Naming Ambiguity:** Standardize terminology across control tiers (Host / MCU / Motor Driver) and station generations (`GS1`, `GS2`/`GS3`, `Gen 1.5`, `Gen R1`/`Gen R2`) before presenting to the full team.



---


#### 5. Immediate Next Steps (Next Session)

1. Implement and test pass-tracking software on Gen R1 + Arduino Uno (deferring ESP32 and A4988 upgrades until pass tracking is operational).
2. Map all 8 Kenpro DIN pins on the breakout breadboard before connecting any transistor circuit: run continuity checks against the **female control-box socket** to test the left↔right mirror hypothesis (`6↔7`, `1↔3`, `4↔5`); measure open-circuit DC voltage on every pin relative to Ground (verifying the `15.95 V` Pin 2–8 reading); jog front-panel controls to confirm the two `0–5 V` potentiometer feedback pins; identify and leave disconnected the unregulated `~15–17 V` supply pin; and briefly jumper each candidate control pin to Ground (measuring current in `mA` mode, expecting `~1 mA`) to verify all four directions.
3. Audit the ~4-month-old transistor/resistor breadboard after the 8 DIN pins are confirmed: identify transistor part numbers/pinouts and resistor values, verify against `github schematic.PNG` (`10 kΩ` base resistors; no voltage sourced into Yaesu control pins), and bench-test with the Arduino Uno before connecting to the control box.
4. Standardize naming & queue software backlog: define unambiguous names for the three control-box tiers and Gen 1.5, then schedule the startup/COM-port selector and idle coil de-energize stop-bit updates after pass tracking is validated.
5. Visit powerhouse to see GS1 and maybe grab computer box / antenna to bring back to lab
