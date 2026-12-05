### 🛰️ December 2 Session Summary

```yaml
mdate: 2026-12-02 17:00
tags:
  - CubeSat
  - RLGS
  - Logbook

```

**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**

**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - Positioner  
**Subsystem:** Gen 1.5 Kenpro / Yaesu G-5400B Bench Verification & 8-Pin DIN Interface Audit

**Date:** December 2, 2026  
**Time / Duration:** 5:00 PM - 9:00 PM (~4 hours)  
**Lead:** Ryan H, Desert

**Objective:** Verify end-to-end continuity, motor winding resistance, and potentiometer behavior on the newly wired Gen 1.5 Kenpro G-5400B harnesses, diagnose Azimuth response behavior, and audit the legacy 4-transistor breadboard interface and 8-pin DIN connector requirements.

*Another test of the new template. Slopped, minor human edits.*

---

#### 1. Baseline & Changelog

**GitHub Repo:** Unchanged (`open-orbit-rlgs` — hardware bench verification & interface audit session)

[this next section didn’t copy paste properly due to collapsible sections, make sure to tell AI to put everything in plaintext markdown]

<details>
<summary><b>Python Controller (v1.4.2[?])</b> — <code>Unchanged / In Progress</code></summary>

- **Added:** None
- **Changed:** None
- **Fixed:** None

</details>


<details>
<summary><b>Controller Firmware (v1.0.0)</b> — <code>Unchanged / Locked</code></summary>

- **Added:** None
- **Changed:** None
- **Fixed:** None

</details>

<details open>
<summary><b>Rotator Hardware</b> — <code>[Bench-Verified — Gen 1.5]</code></summary>

- **Control Box / Compute:** Audited legacy dual-breadboard 4-channel NPN open-collector driver & analog divider circuit built for Arduino-to-8-pin DIN interfacing; identified required 270° C-style 8-pin Male DIN connector.
- **Gen R1 (28BYJ-48):** Unchanged (5.0V / 3.0A direct rail, calibrated EL limits `-46.0°` to `+51.0°`)
- **Gen 1.5 (Kenpro G-5400B):** Bench-verified Elevation and Azimuth wiring harnesses, potentiometer dividers, and motor windings; confirmed independent channel operation on dedicated AZIMUTH and ELEVATION terminal blocks.
- **Gen R2 (NEMA 17):** Unchanged

</details>

<details>
<summary><b>SDR Subsystem</b> — <code>Unchanged</code></summary>

- **Hardware (RTL-SDR / Coax / Antennas):** Unchanged
- **GNU Radio / Software:** Unchanged (UI mockups drafted for `PASS_SELECT` and `PASS_TRACK`)

</details>

<details>
<summary><b>Satellite Subsystem</b> — <code>Unchanged</code></summary>

- **Heltec Hardware:** Unchanged
- **Firmware:** Unchanged

</details>


**Active Invariants:** Serial `115200` baud (`A`/`a`/`E`/`e`) | Gen R1 Limits: Az `±180.0°`, El `-46.0°` to `+51.0°` (`11.3778` steps per degree) | TUI Width: `69` chars | Heltec TX: `0 dBm` max

#### 2. Key Engineering Decisions (ADR Style)

**Dedicated Axis Terminal Assignment ("Region Lock" Diagnosis):**

* **Context:** After verifying Elevation operation, plugging the Azimuth rotator harness into the control box's `ELEVATION` barrier block failed to actuate the Azimuth motor, despite passing straight-through continuity checks and reading healthy potentiometer/winding resistances (`~400 Ω` across `1–3`; `35 Ω` / `35 Ω` / `70 Ω` across `4–6`).
* **Decision:** Moved the Azimuth control-box harness onto its dedicated `AZIMUTH` barrier block (Terminals `1–6`), restoring normal Azimuth actuation.
* **Trade-off:** Requires sourcing replacement metric machine screws for `AZIMUTH` Terminal `6` (previously borrowed for `ELEVATION` Terminal `6`) so both axes can remain permanently landed simultaneously.

**8-Pin `EXTERNAL CONTROL` DIN Connector Standard (270° C-Style):**

* **Context:** Inspected the rear panel `EXTERNAL CONTROL` jack on the Kenpro G-5400B control box to connect the Arduino breadboard interface cleanly without loose jumper wires.
* **Decision:** Standardized on a full-size **13.2 mm 8-Pin Male DIN Plug with a 270° circular ("C-style") pin pattern** (7 pins in a 270° arc around 1 center pin, top keyway notch) rather than 262° U-style audio DIN plugs or Mini-DIN connectors.
* **Trade-off:** Requires either soldering ribbon leads into compact DIN solder cups or cutting/ringing out a pre-molded 270° Male-to-Male patch cable.

#### 3. Bench Verification Measurements & Breadboard Audit

**Gen 1.5 Kenpro G-5400B Measured Baseline Values:**

| Measurement / Check | Expected Range | Azimuth (`AZ`) Measured | Elevation (`EL`) Measured | Status |
| --- | --- | --- | --- | --- |
| **Straight-Through Continuity (`1→1` to `6→6`)** | `< 1 Ω` (Beep) | `< 1 Ω` (Verified) | `< 1 Ω` (Verified) | Pass |
| **Sensor-to-Motor & Chassis Isolation** | `OL` (No beep) | `OL` (No shorts) | `OL` (No shorts) | Pass |
| **Potentiometer Total (`Pin 1 – Pin 3`)** | `~400 – 500 Ω` | `~400 Ω` | Verified operational | Pass |
| **Potentiometer Low-Wiper (`Pin 1 – Pin 2`)** | `0 – 500 Ω` | `~180 Ω` | Verified operational | Pass |
| **Potentiometer Wiper-High (`Pin 2 – Pin 3`)** | `0 – 500 Ω` | `~250 Ω` | Verified operational | Pass |
| **Motor Phase 1 (`Pin 6 – Pin 4`)** | `~10 – 35 Ω` | `35 Ω` | Verified operational | Pass |
| **Motor Phase 2 (`Pin 6 – Pin 5`)** | `~10 – 35 Ω` | `35 Ω` | Verified operational | Pass |
| **Motor Phase-to-Phase (`Pin 4 – Pin 5`)** | `~20 – 70 Ω` | `70 Ω` | Verified operational | Pass |

**Legacy Arduino-to-DIN Breadboard Interface Audit:**

* Identified the unlabelled dual-breadboard assembly built ~3 months prior as a **4-channel NPN open-collector driver + analog sense interface**:
* **Right Mini-Breadboard:** Four TO-92 NPN transistors (likely `2N2222` / `PN2222A` / `2N3904`) with emitters tied to common `GND`, bases fed via blue metal-film current-limiting resistors from Arduino digital outputs, and collectors switching the 4 directional DIN lines (`Left/CCW`, `Right/CW`, `Up`, `Down`) to ground.
* **Left Breadboard:** Symmetrical resistor network conditioning the `0–5V` Azimuth and Elevation analog feedback lines into Arduino analog inputs (`A0`/`A1`).



#### 4. Anomalies & Open Bugs

* **Initial `OL` Across Pins During Pre-Power Check:** Probing across Pins `1–3` and `4–6` initially appeared open before reseating/verifying terminal screw engagement and active axis routing; confirmed straight-through `1→1` to `6→6` continuity first to rule out harness breaks.
* **Azimuth Non-Response on Elevation Block ("Region Lock"):** Azimuth did not slew when temporarily landed on the control box's `ELEVATION` block, even with valid `35 Ω / 35 Ω / 70 Ω` coil readings, until moved to the `AZIMUTH` terminal block.
* **Undocumented Breadboard Pinout:** The 3-month-old transistor interface breadboard lacked a schematic and wire-color mapping, requiring continuity tracing and component part-number verification before connecting to the Kenpro.

#### 5. Immediate Next Steps (Next Session)

1. Order/pick up a **270° 8-Pin Male DIN Plug** (solder-cup or cut patch cable) plus replacement metric machine screws for control-box `AZIMUTH` Terminal `6`.  
AND NEW CIRCLE SCREW ON TERMINALS FOR WIRES VERY IMPORTANT
3. Verify exact TO-92 transistor part numbers (`E-B-C` vs. `C-B-E` pinout), measure resistor values, and trace every rainbow ribbon wire color on the interface breadboard to create a schematic and pinout table in `docs/`.
4. Power on the Kenpro control box to record `0°` and max-stop `DC V` analog outputs at the 8-pin DIN jack and trim **`OUT VOLTAGE ADJ.`** to `+5.00 V DC` max on both axes.
5. Test the 4-channel NPN breadboard switching on the bench with an Arduino Uno before connecting it to the Kenpro `EXTERNAL CONTROL` DIN port.
