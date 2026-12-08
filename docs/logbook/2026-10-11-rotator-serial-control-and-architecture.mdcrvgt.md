### 🛰️ October 11 Session Summary

```yaml
mdate: 2026-10-11 10:31
tags:
  - CubeSat
  - RLGS
  - Logbook
```

**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**

**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - Code/Positioner  
**Subsystem:** Gen R1 Rotator Control, Serial Protocol & System Architecture

**Date:** October 11, 2026    
**Time / Duration:** 10:31 AM – N/A (Duration N/A)  
**Lead:** Ryan H. (GSN Team Lead, CSU Fort Collins)  

**Objective:** Wire the dual-axis 28BYJ-48 stepper motors without a breadboard, transition from `pyfirmata2` to a custom raw serial protocol (`pyserial`), verify physical motor actuation, and establish a multi-process UDP architecture for telemetry and TUI dashboarding.  

*Slopped, unedited, and this logbook was done retroactively like a month later*  
*Dude this is so messed up I gotta fix this later*

---

#### 1. Baseline & Changelog  
**GitHub Repo:** Uncommitted WIP (`rotator v1.1.py`, `rotator_v1.2.py`, `single_test.py`, `mission_control.py` created locally)  

<details open>
<summary><b>Python Controller (v1.1 ➔ v1.2 / mission_control.py) — </b> <code>Bench-Verified (Single Axis) / Untested (Dual Axis)</code></summary>

  * **Added:** `single_test.py` and `mission_control.py` using `pyserial` (`11.37` steps/degree conversion for 4096 steps/rev) to send single-byte axis movement commands (`A`/`a`/`E`/`e`).
  * **Changed:** Replaced `pyfirmata2` stepper abstraction with direct `pyserial` byte-level streaming and defined a 3-process local UDP architecture (`radio_collector.py` ➔ UDP 5001 ➔ `tracking_engine.py` ➔ UDP 5002 ➔ `dashboard.py`).
  * **Fixed:** Resolved `AttributeError: 'Arduino' object has no attribute 'setup_stepper'` and eliminated non-existent `platformsim` dependency.

</details>


<details open>
<summary><b>Controller Firmware (v1.0)</b> — <code>Bench-Verified</code></summary>

- **Added:** Custom Ground Station Protocol v1.0 C++ sketch listening at `115200` baud for single-character commands (`A`/`a` on pins 2–5, `E`/`e` on pins 6–9) with an 8-step half-step firing matrix.
- **Changed:** Abandoned `ConfigurableFirmata` / `ConfigurableFirmataSerial` in favor of a zero-library, stripped-down serial receiver sketch.
- **Fixed:** Bypassed `Boards.h` compilation failure caused by Windows COM port ghosting (`Arduino Nano 33 BLE`) by manually selecting the standard `Arduino Uno` board profile.

</details>


<details open>
<summary><b>Rotator Hardware</b> — <code>Bench-Verified</code></summary>

- **Control Box / Compute:** Replaced original Arduino Uno (fried digital I/O pins) with an OEM Arduino Uno R3 clone (ATmega328P + CH340 USB-to-Serial converter) and installed CH340 Windows drivers.
- **Gen R1 (28BYJ-48):** Bypassed breadboard using a direct-wire common ground hub across the Arduino's three `GND` pins (Azimuth ULN2003 GND, Elevation ULN2003 GND, and external battery power supply GND). Isolated external 5V/VCC motor power rail from Arduino 5V pin. Verified physical motor rotation via serial test.
- **Gen 1.5 (Kenpro G-5400B):** Unchanged
- **Gen R2 (NEMA 17):** Unchanged

</details>


<details>
<summary><b>SDR Subsystem</b> — <code>Planned / Unchanged</code></summary>

- **Hardware (RTL-SDR / Coax / Antennas):** Unchanged (nRF24L01 SPI integration planned for next session to stream raw radio packets over USB).
- **GNU Radio / Software:** Mapped out multi-process UDP socket architecture (`5001` / `5002`) to decouple radio packet collection from tracking geometry and CLI dashboard output.

</details>


<details>
<summary><b>Satellite Subsystem</b> — <code>Unchanged</code></summary>

- **Heltec Hardware:** Unchanged
- **Firmware:** Unchanged

</details>


**Active Invariants:** Serial 115200 baud (A/a/E/e) | Gen R1 Limits: Az ±N/A°, El -N/A° to +N/A° (11.3778 steps per degree) | TUI Width: 69 chars | Heltec TX: 0 dBm max

---

#### 2. Key Engineering Decisions (ADR Style)

**Custom Raw Serial Protocol over `pyfirmata2`:**
* **Context:** `pyfirmata2` lacked the expected `setup_stepper` attribute, introduced compilation errors (`Boards.h`) on the CH340 Uno clone, and added abstraction bloat/timing overhead.
* **Decision:** Replaced Firmata with a custom, library-free C++ sketch on the Arduino acting as a "dumb muscle" listener at 115200 baud (`A`/`a`/`E`/`e` single-character commands) driven by `pyserial` on the laptop.
* **Trade-off:** Step timing and degree-to-step math (`11.37` steps/deg) are managed host-side in Python (`time.sleep` delays), requiring tight serial loop control, but eliminating library overhead and black-box failures.

**Breadboardless Common Ground Hub:**
* **Context:** Needed a clean, minimal wiring layout for two ULN2003 driver boards and an external battery supply without adding a breadboard to the chassis.
* **Decision:** Used the Arduino Uno's three onboard `GND` header pins to tie Azimuth GND, Elevation GND, and external battery supply GND into a unified reference, while keeping external 5V/VCC isolated from the Arduino's 5V pin.
* **Trade-off:** Requires careful strain relief/insulation on exposed jumper connections near aluminum L-brackets to prevent shorts, and strictly depends on the external supply ground remaining connected to protect the laptop USB port.

**Multi-Process UDP Architecture over In-Process Threading & Heavy GUIs:**
* **Context:** Standard Python GUIs (Tkinter/PyQt) enforce main-thread rendering loops that conflict with background serial/radio threads, and frameworks like Streamlit felt too much like an opaque "black box."
* **Decision:** Split the ground station software into three isolated CLI processes communicating over local UDP sockets (`radio_collector.py` on UDP 5001, `tracking_engine.py` on UDP 5002, and `dashboard.py` printing a raw text TUI).
* **Trade-off:** Requires running three separate terminal processes and managing local UDP packet parsing, but completely eliminates race conditions, GIL/threading bottlenecks, and GUI event-loop freezes while maintaining 100% transparency.

---

#### 3. Anomalies & Open Bugs

* **Swapped Axis Wiring (`single_test.py`):** Sending `'E'` (configured for Elevation pins 6–9) physically actuated the Azimuth motor during the isolated single-axis test because the ULN2003 driver plugs were swapped on the Arduino headers.
* **Dead Original Arduino Uno:** Initial test runs with `rotator_v1.2.py` produced zero movement because the original Arduino Uno had fried digital I/O pins from a previous project.
* **Windows COM Port Ghosting:** Windows initially mislabeled the CH340 Uno clone as an `Arduino Nano 33 BLE` due to cached USB records, causing `ConfigurableFirmata` compilation failures until the IDE board profile was manually forced to `Arduino Uno`.

---

#### 4. Technical Execution

**No-Black-Box 3-Layer Ground Station Architecture:**
```text
 TERMINAL 1                  TERMINAL 2                   TERMINAL 3  
┌──────────────┐            ┌────────────────┐           ┌──────────────────┐  
│  The Radio   │ ──(UDP)──► │  The Tracking  │ ──(UDP)──► │  The Dashboard   │  
│  Collector   │            │     Engine     │            │   (Text Print)   │  
└──────┬───────┘            └───────┬────────┘           └──────────────────┘  
       │                            │  
       ▼ (Raw SPI)                  ▼ (USB Characters)  
 [nRF24L01 Chip]              [Base Arduino]  
```
* **Layer 1 (`radio_collector.py`):** Polls the nRF24L01 over USB serial and forwards raw packets to `UDP Port 5001`.
* **Layer 2 (`tracking_engine.py`):** Listens on `UDP Port 5001`, computes Az/El geometry, sends `A`/`a`/`E`/`e` pulses over USB to the Arduino, and broadcasts status strings to `UDP Port 5002`.
* **Layer 3 (`dashboard.py`):** Listens on `UDP Port 5002` and renders a clean, loop-safe command-line Mission Control readout.

---

#### 5. Immediate Next Steps (Next Session)

1. Swap the Azimuth and Elevation ULN2003 driver jumpers on Arduino digital pins `2–5` and `6–9` (or remap in software) so `A`/`a` controls Azimuth and `E`/`e` controls Elevation.
2. Run `mission_control.py` to verify simultaneous/sequential dual-axis panning and tilting across both axes.
3. Wire the nRF24L01 radio transceiver module to the Arduino Uno clone's SPI pins to begin pulling wireless packets.
4. Implement the initial `radio_collector.py` -> `tracking_engine.py` -> `dashboard.py` UDP pipeline.
