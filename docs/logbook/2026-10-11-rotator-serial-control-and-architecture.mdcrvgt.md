### 🛰️ October 11 Session Summary


**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**


**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - Code / Positioner  
**Subsystem:** Gen R1 Stepper Control, Grounding, Firmware & Control Architecture  


**Date:** October 11, 2026 (Start date; end date unknown, next retrievable date is October 17, 2026)  
**Time / Duration:** 10:31 AM – N/A (~N/A hrs)  
**Contributors:** Ryan H. (GSN Team Lead, CSU Fort Collins)  


**Objective:** Wire Gen R1 stepper drivers without a breadboard, bring up Python-to-Arduino motor control, troubleshoot hardware and firmware issues, and establish a transparent, conflict-free control/data architecture for future tracking and radio integration.  


*Retroactively reconstructed from session chat logs, needs to be edited*


---


#### 1. Baseline & Changelog  
**GitHub Repo:** Uncommitted WIP (local scripts in `c:\Users\RyanB\Documents\open orbit\`)  


<details open>
<summary><b>Python Controller (v1.1–v1.2 / single_test.py / mission_control.py) — </b> <code>Bench-Verified (single-axis) / Untested (dual-axis)</code></summary>


- **Baseline:** Attempted initial `pyfirmata2` control (`test_rotator.py` / `rotator v1.1.py`) over `COM3` with `board.setup_stepper(4, 4096, ...)`, then pivoted to raw `pyserial` at 115200 baud.
- **Added:** `rotator_v1.2.py` (manual `HALF_STEP_SEQ` array via `pyfirmata2`), `single_test.py` (isolated 512-step `'E'` command test over `pyserial`), and `mission_control.py` (dual-axis `'A'/'a'/'E'/'e'` protocol using `11.37` steps/deg conversion).
- **Changed:** Replaced `pyfirmata2` dependency approach with direct `pyserial` single-byte commands; removed non-existent `platformsim` package from pip install command (`pip install pyfirmata2 pyserial`).
- **Fixed:** Resolved `AttributeError: 'Arduino' object has no attribute 'setup_stepper'` in `rotator v1.1.py` by removing `setup_stepper()` and ultimately switching to raw `pyserial`.


</details>




<details open>
<summary><b>Controller Firmware (Custom Ground Station Protocol v1.0)</b> — <code>Updated</code></summary>


- **Baseline:** Initially attempted to install and upload `ConfigurableFirmata` (`ConfigurableFirmataSerial`) along with dependencies (Servo, Wire, SPI).
- **Added:** Minimal isolated single-axis elevation test sketch (`el_pins[] = {6, 7, 8, 9}`, 8-step half-step matrix, 115200 baud, `'E'`/`'e'`), followed by unified Custom Ground Station Protocol v1.0 dual-axis sketch (`az_pins[] = {2, 3, 4, 5}`, `el_pins[] = {6, 7, 8, 9}`, `'A'/'a'/'E'/'e'`).
- **Changed:** Replaced `ConfigurableFirmataSerial` with zero-library custom Serial listener sketch.
- **Fixed:** Bypassed `Boards.h:825` `#error "Please edit Boards.h with a hardware abstraction for this board"` compilation failure by abandoning `ConfigurableFirmata` and explicitly targeting standard `Arduino Uno`.


</details>




<details open>
<summary><b>Rotator Hardware</b> — <code>Updated</code></summary>


- **Control Box / Compute:** Original Arduino had fried digital pins (from the previous year). Swapped in an OEM Arduino Uno R3 clone (ATmega328P) with a CH340 USB-to-Serial chip; CH340 drivers installed. Direct-wire ground hub using the Arduino's multiple onboard GND pins (Pin 1: Azimuth ULN2003 GND, Pin 2: Elevation ULN2003 GND, Pin 3: external MB102 battery power supply board GND), bypassing the breadboard. Positive 5V/VCC from ULN2003 drivers kept strictly on external MB102 power supply (not Arduino 5V).
- **Gen R1 (28BYJ-48):** First physical motor rotation achieved using `single_test.py` (512 steps at 6 ms delay). Sending `'E'` (intended for Elevation on pins 6, 7, 8, 9) physically rotated the Azimuth motor instead, indicating swapped wiring between the two drivers and pins 2–5 vs. 6–9.
- **Gen 1.5 (Kenpro G-5400B):** Unchanged (future target; referenced as "Kenmore rotator box" in chat).
- **Gen R2 (NEMA 17):** Unchanged.


</details>




<details>
<summary><b>SDR Subsystem</b> — <code>Unchanged</code></summary>


- **Hardware (RTL-SDR / Coax / Antennas):** Unchanged (discussed future wiring of nRF24L01 module to SPI pins on the Arduino Uno clone as a raw USB pass-through).
- **GNU Radio / Software:** Unchanged (outlined future architecture routing telemetry from Arduino -> GNU Radio / UDP ports -> Python).


</details>




<details>
<summary><b>Satellite Subsystem</b> — <code>Unchanged</code></summary>


- **Heltec Hardware:** Unchanged.
- **Firmware:** Unchanged.


</details>




**Active Invariants:** Serial 115200 baud (A/a/E/e) | Gen R1 Limits: Az ±180.0°, El -46.0° to +51.0° (11.3778 steps per degree) | TUI Width: 69 chars | Heltec TX: 0 dBm max


---


#### 2. Session Notes
*(Main lab-notebook log: small bench discoveries, hardware quirks, pinout maps, measurement tables, ASCII diagrams, or embedded photos)*


- **Breadboard-Free Grounding Options:** Discussed skipping the breadboard using either unused blue screw terminal blocks (on L298N or red LM2596 buck converter boards) as passive splice junctions, chaining jumper wires between driver headers, or plugging directly into the Arduino's multiple onboard GND pins (all internally tied to the same copper layer). Went with the Arduino GND pins:
  - GND Pin 1 → Azimuth ULN2003 driver GND
  - GND Pin 2 → Elevation ULN2003 driver GND
  - GND Pin 3 → External MB102 battery power supply board GND (required to complete the current return path and prevent current from trying to return via laptop USB).
  - Positive 5V/VCC wires from both ULN2003 boards remain strictly on the external MB102 power supply (never Arduino 5V). Loose bare wire strands must be kept away from aluminum L-brackets on the balsa/cardboard chassis.
- **ULN2003 Electrical Isolation:** Confirmed ULN2003 Darlington transistor arrays isolate heavy motor current from Arduino logic pins (<1 mA trigger signal), and built-in clamp diodes protect against inductive kickback when coils turn off.
- **Original Arduino Failure:** After `rotator_v1.2.py` produced zero movement, realized the original Arduino's digital pins had been fried the previous year.
- **Uno R3 Clone & Windows Port Ghosting:** Replacement lab board is an OEM Arduino Uno R3 clone (ATmega328P) with a CH340 USB-to-Serial converter chip. After plugging in, Windows miscached the port label as `Arduino Nano 33 BLE` from a prior project. Installed CH340 drivers; troubleshooting included selecting `Arduino Uno` explicitly in the IDE dropdown and/or uninstalling the ghosted device in Device Manager.
- **ConfigurableFirmata Error:** Installing `ConfigurableFirmata` pulled in dependencies (Servo, Wire, SPI), but compiling failed with `C:\Users\RyanB\Documents\Arduino\libraries\ConfigurableFirmata\src/utility/Boards.h:825:2: error: #error "Please edit Boards.h with a hardware abstraction for this board"`.
- **First Successful Bench Test:** Isolated `single_test.py` (512 steps of `'E'`, `0.006` s delay, 115200 baud) with the stripped-down raw Serial Arduino sketch moved the motor on the first try. However, it moved the **Azimuth** axis instead of **Elevation**, showing pins `6, 7, 8, 9` are currently wired to the Azimuth driver.
- **28BYJ-48 Stepping Notes:** Half-step mode (8-step matrix) gives 4096 steps per 360° revolution (64 bare motor steps × 64:1 internal gear reduction), ~11.37 steps/degree (active invariant: `11.3778`). Note: `rotator_v1.2.py` snippet in chat log lost the literal lists inside `for p in]` and `HALF_STEP_SEQ = [,,,,,,,]`.
- **Target 3-Process UDP Architecture (No Black Boxes):**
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
  - `radio_collector.py` → reads raw SPI/USB from nRF24L01/Arduino, broadcasts to UDP Port `5001`.
  - `tracking_engine.py` → listens on UDP `5001`, computes Az/El, sends `'A'/'a'/'E'/'e'` to Arduino over USB, publishes status string to UDP Port `5002`.
  - `dashboard.py` → listens on UDP `5002`, clears terminal and prints status via raw `print()` statements.


---


#### 3. Decisions, Trade-offs & Options Explored
*(Capture both finalized choices and rejected paths so future sessions don't re-explore dead ends)*


- **Grounding Strategy (Direct-to-Arduino vs. Breadboard vs. Screw Terminals):**
  - **Chosen:** Direct wiring to the Arduino's three onboard GND pins.
  - **Why & Trade-off:** Simplest and cleanest with zero extra boards needed. Requires keeping the external MB102 power supply GND tied to the third Arduino GND pin and keeping all positive 5V driver wires off the Arduino.
- **Control Protocol (Raw Custom Serial vs. `pyfirmata2` / `ConfigurableFirmata`):**
  - **Chosen:** Raw `pyserial` with custom single-byte character commands (`'A'/'a'/'E'/'e'`) at 115200 baud.
  - **Rejected:** `ConfigurableFirmata` / `pyfirmata2`.
  - **Why & Trade-off:** Firmata caused `setup_stepper` `AttributeError` and `Boards.h` compilation errors, plus added bloat and latency. Raw Serial is zero-library, transparent, and worked immediately on the Uno clone.
- **Concurrency & UI Architecture (Multi-Process UDP + TUI vs. Threading / Classic GUI / Streamlit):**
  - **Chosen:** 3-process architecture communicating over local UDP sockets (`5001`, `5002`) with a plain terminal dashboard.
  - **Rejected:** Single-threaded loop (blocks incoming telemetry during motor steps), Python `threading` + `queue.Queue()` (previous hurdle, race-condition risk), classic GUI event loops like Tkinter/PyQt (`mainloop()` conflicts with background threads), and Streamlit (felt too much like a "black box" similar to the existing team ground station dashboard).
  - **Why & Trade-off:** Eliminates threading bugs, GUI event-loop freezes, and black-box abstractions. OS handles scheduling separate terminal processes natively; makes debugging transparent layer-by-layer.


---


#### 4. Anomalies & Open Bugs


- **Swapped Azimuth / Elevation Motor Wiring:** Sending `'E'` to Arduino pins `6, 7, 8, 9` during `single_test.py` physically moved the Azimuth motor instead of Elevation. Needs either a physical wire swap between pins `2–5` and `6–9` or updated software command mapping.
- **Windows COM Port Ghosting:** Windows miscached the CH340 Uno R3 clone's COM port as `Arduino Nano 33 BLE`. Needs verification that it enumerates cleanly as CH340/Uno (or uninstalling the ghosted Device Manager entry) before further runs.
- **Dual-Axis Protocol Untested:** `mission_control.py` and the unified Custom Ground Station Protocol v1.0 Arduino sketch were drafted but not yet uploaded and bench-tested on both axes.
- **Non-existent Package Reference:** Earlier instructions referenced `platformsim`, which does not exist and was removed from the pip install command.
- **Missing List Literals in Chat Log Snippet:** In the chat transcript for `rotator_v1.2.py`, the pin lists and `HALF_STEP_SEQ` inner lists were stripped/collapsed (`for p in]`, `[,,,,,,,]`).


---


#### 5. Immediate Next Steps (Next Session)


1. Fix the swapped Azimuth/Elevation pin assignment (either swap physical wires between Arduino pins `2–5` and `6–9`, or swap command letters in software).
2. Upload the unified dual-axis Custom Ground Station Protocol v1.0 Arduino sketch (`'A'/'a'/'E'/'e'`, 115200 baud) to the blue Uno R3 clone.
3. Run `mission_control.py` (with the verified COM port) to confirm both Azimuth and Elevation axes sweep smoothly.
4. Wire the nRF24L01 radio module to the remaining SPI pins on the Arduino Uno clone to begin the raw telemetry pass-through layer.
