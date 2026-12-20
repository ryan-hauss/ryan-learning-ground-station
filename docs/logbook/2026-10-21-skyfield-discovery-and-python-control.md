### 🛰️ October 21 Session Summary


**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**


**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - Code / Positioner  
**Subsystem:** Gen R1 Manual Control, Software Limits, Python Fundamentals & Skyfield Ephemeris Planning  


**Date:** October 21, 2026  
**Time / Duration:** N/A – N/A (~N/A hrs)  
**Contributors:** Ryan H. (GSN Team Lead, CSU Fort Collins)  


**Objective:** Return to the lab with the mini positioner, define a step-by-step control roadmap starting with manual keyboard movement and software limits, and build foundational understanding of the Python constructs needed to write the controller without black boxes.  


*Retroactively reconstructed from session chat logs, needs to be edited*  


---


#### 1. Baseline & Changelog  
**GitHub Repo:** Uncommitted WIP (no confirmed disk commits; AI proposed draft scripts `iss_pass_player.py`, `manual_test.py`, and `positioner_control.py` in chat)  


<details open>
<summary><b>Python Controller (v1.0.0) — </b> <code>Untested</code></summary>


- **Baseline:** Prior dual-axis `pyserial` protocol (`'A'/'a'/'E'/'e'` at 115200 baud, ~11.37–11.38 steps/deg) drafted in earlier sessions.
- **Added:** Drafted (not confirmed run on hardware) three progressive scripts in chat: `iss_pass_player.py` (Skyfield ISS pass simulation using `de421.bsp`), `manual_test.py` (minimal `input()` → `ser.write()` console), and `positioner_control.py` (both linear and modular `send_safe_step(axis, direction)` versions with `W/A/S/D` 50-step bursts, `0.003` s delay, and software limit checks). All drafts include a `time.sleep(2.0)` boot delay after `serial.Serial('COM3', 115200, timeout=1)`.
- **Changed:** Shifted focus away from an auto-generated Skyfield pass script back to Step 1 (manual keyboard control and software wire-protection limits) so the user writes and understands the code directly.
- **Fixed:** None


</details>




<details>
<summary><b>Controller Firmware (v1.0.0)</b> — <code>Unchanged</code></summary>


- **Baseline:** Zero-library custom C++ Arduino sketch on the OEM Arduino Uno R3 clone (ATmega328P / CH340, `COM3`), listening at 115200 baud for single-byte commands (`'A'` +1 Az CW, `'a'` −1 Az CCW on pins `2–5`; `'E'` +1 El Up, `'e'` −1 El Down on pins `6–9`). Reviewed its three sections (pin mapping/8-step half-step matrix, `void setup()`, `void loop()`).
- **Added:** None
- **Changed:** None
- **Fixed:** None


</details>




<details>
<summary><b>Rotator Hardware</b> — <code>Unchanged</code></summary>


- **Control Box / Compute:** Arduino Uno R3 clone (CH340) in the lab; assumed to start at Home (`0, 0`) on every wakeup since stepper motors lack position feedback sensors.
- **Gen R1 (28BYJ-48):** Back on the lab bench with the dual-axis balsa wood/bracket gimbal.
- **Gen 1.5 (Kenpro G-5400B):** Unchanged.
- **Gen R2 (NEMA 17):** Unchanged.


</details>




<details>
<summary><b>SDR Subsystem</b> — <code>Unchanged</code></summary>


- **Hardware (RTL-SDR / Coax / Antennas):** Unchanged (at home; verified prior session).
- **GNU Radio / Software:** Unchanged (learned real team ground stations use **Skyfield** in Python rather than Gpredict exports to generate timed Az/El pass lists).


</details>




<details>
<summary><b>Satellite Subsystem</b> — <code>Unchanged</code></summary>


- **Heltec Hardware:** Unchanged (at home).
- **Firmware:** Unchanged.


</details>




**Active Invariants:** Serial 115200 baud (A/a/E/e) | Gen R1 Limits: Az ±N/A°, El N/A° to N/A° (drafted ±2048 Az / 0–1024 El steps; ~11.38 steps per degree) | Heltec TX: 0 dBm max


---


#### 2. Session Notes
*(Main lab-notebook log: small bench discoveries, hardware quirks, pinout maps, measurement tables, ASCII diagrams, or embedded photos)*


- **Team Ephemeris Discovery (`Skyfield`):** Learned that the real university ground stations use **Skyfield** (a Python astronomy library) to calculate their timed Az/El pointing lists directly from TLEs instead of manually exporting files from Gpredict.
  - Drafted `iss_pass_player.py` (`pip install skyfield`, `de421.bsp`, `Topos('40.5853 N', '105.0844 W')`, `topocentric.altaz()`, 1-minute arc in 5-second intervals), though set aside for now in favor of learning control basics first.
- **3-Step Sequential Roadmap (User-Defined):**
  1. **Control basics & software limits:** Prevent the positioner from spinning far enough to pull wires; assume it boots at Home (`0, 0`) every time it wakes up.
  2. **Pre-set satellite tracking:** Track a satellite using pre-set points (e.g., Skyfield) and potentially the bigger standalone Adafruit GPS chip.
  3. **Live mini-satellite tracking:** Follow/track the handheld mini satellite using both the satellite's GPS and the ground station's own GPS over a `0 dBm` (`1 mW`, `915 MHz`) Heltec LoRa link.
- **Arduino Firmware Recap (Confirmed Mental Model):**
  - `az_pins[] = {2, 3, 4, 5}` and `el_pins[] = {6, 7, 8, 9}`, 8-row half-step matrix.
  - `void setup()`: Opens `Serial` at `115200` baud and sets pins `2–9` as `OUTPUT`.
  - `void loop()`: Polls `Serial.available() > 0`, reads one byte (`Serial.read()`), and runs `stepAxis()` for `'A'` (+1, Az CW), `'a'` (−1, Az CCW), `'E'` (+1, El Up), or `'e'` (−1, El Down). Does not care whether bytes come from a keyboard, script, or joystick.
- **Python Control Fundamentals Reviewed:**
  - `try` / `except KeyboardInterrupt`: Safety net so `Ctrl+C` cleanly closes the serial port (`ser.close()`) instead of leaving `COM3` jammed open.
  - `global`: Allows a function (`send_safe_step`) to modify top-level memory counters (`current_az`, `current_el`).
  - `def send_safe_step(axis, direction)`: Function definition with placeholder parameters (`axis`, `direction`).
  - `command = 'A' if direction == 1 else 'a'`: One-line conditional (ternary) expression equivalent to `if/else`.
  - `ser.write(command.encode())`: `.encode()` converts a human string to raw ASCII bytes; `ser.write()` sends those bytes over USB serial.
- **Pre-Execution Boundary Gate Pattern (`positioner_control.py` draft):**
  - Drafted software limit constants: `MAX_AZ_STEPS = 2048` (+180°), `MIN_AZ_STEPS = -2048` (−180°), `MAX_EL_STEPS = 1024` (+90°), `MIN_EL_STEPS = 0` (0°).
  - Opens `serial.Serial('COM3', 115200, timeout=1)` followed by `time.sleep(2.0)` to allow the Arduino to finish booting.
  - Calculates `predicted_position = current_pos + direction` and only commits/sends `ser.write()` if within bounds; otherwise prints a warning.
  - `W/A/S/D` input loop runs `for _ in range(50)` safe-step checks per keystroke with `time.sleep(0.003)`.
- **Mission Handoff Brief:** Generated a portable context brief summarizing user role/learning style, current hardware state (positioner base, Uno clone firmware, home SDR/Heltec setup, antenna inventory), and the 3-step roadmap for future AI chats.


---


#### 3. Decisions, Trade-offs & Options Explored
*(Capture both finalized choices and rejected paths so future sessions don't re-explore dead ends)*


- **Learning Approach (Write-It-Yourself Control Basics vs. Full Generated Script):**
  - **Chosen:** Start back at Step 1 (manual keyboard control + software limits) and write/understand each Python piece directly.
  - **Rejected:** Immediately running the AI-generated `iss_pass_player.py` Skyfield tracker.
  - **Why & Trade-off:** Prevents black-box code and builds real ownership before adding Skyfield or dual-GPS math.
- **Code Style Preference (Intermediate Python with Explanations vs. Strictly Linear):**
  - **Chosen:** Okay to use intermediate Python tools (`def`, `global`, `try/except`, ternary expressions) as long as each construct is clearly explained.
  - **Explored:** A completely linear `if/else` Azimuth-only script (`left`/`right`) without functions or `try/except`.
  - **Why & Trade-off:** Modular `send_safe_step()` avoids duplicating boundary logic across axes and plugs cleanly into Steps 2 and 3 later.
- **Ephemeris Tooling (`Skyfield` vs. `Gpredict` Exports):**
  - **Chosen (future Step 2):** `Skyfield` inside Python to match the real team ground stations.
  - **Why & Trade-off:** Eliminates manual GUI text exports from Gpredict and keeps orbital math inside the Python backend.


---


#### 4. Anomalies & Open Bugs


- **Unverified Draft Software Limits:** Drafted limits (`±2048` Az steps, `0–1024` El steps) are generic kit approximations and have not yet been verified against the physical balsa wood/bracket gimbal clearances.
- **Draft Scripts Not Confirmed Run:** `iss_pass_player.py`, `manual_test.py`, and `positioner_control.py` were drafted in chat, with no confirmation of execution or hardware test results in this session.
- **No Hardware Homing Sensors:** Steppers have no encoders or physical limit switches, so the rig depends on manually starting at Home (`0, 0`) on every boot.


---


#### 5. Immediate Next Steps (Next Session)


1. Run and verify basic manual keyboard control (`manual_test.py` or `positioner_control.py`) on `COM3` with the Uno R3 clone in the lab.
2. Measure/verify the actual physical safe travel limits for both Azimuth and Elevation on the balsa wood gimbal and update the software step constants accordingly.
3. Implement clean, non-blocking/uninterrupting keyboard input and better step calibration (leading into `v1.1.0`).
4. Once Step 1 is solid, move to Step 2: integrate `Skyfield` (`topocentric.altaz()`) to compute a Fort Collins satellite pass and feed those timed Az/El targets through the safe-step gatekeeper.
~~~[cite: 5, 6]
