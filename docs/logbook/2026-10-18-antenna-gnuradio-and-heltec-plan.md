### 🛰️ October 18 Session Summary


**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**


**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - SDR / Satellite / RF 
 **Subsystem:** RTL-SDR Blog V4 Bring-Up, GNU Radio Companion Flowgraph, Antenna Benchmarking & Heltec V4 Low-Power LoRa Prep  


**Date:** October 18, 2026 
 **Time / Duration:** N/A – N/A (~N/A hrs; spanned into the next morning) 
 **Contributors:** Ryan H. (GSN Team Lead, CSU Fort Collins)  


**Objective:** Identify and characterize the home antenna/coax collection, install WinUSB drivers and GNU Radio Companion (via Radioconda) for the RTL-SDR Blog V4, build and debug a live spectrum/waterfall analyzer flowgraph, benchmark antenna behavior across local RF bands, and prepare a safe low-power (`0 dBm`) Heltec V4 LoRa/GPS transmit sketch.  


*Retroactively reconstructed from session chat logs, needs to be edited*  


---


#### 1. Baseline & Changelog  
**GitHub Repo:** Uncommitted WIP (local flowgraph generated to `C:\Users\RyanB\Documents\Ground Control\radio stuff tests\hardwaretutorial.py`)  


<details>
<summary><b>Python Controller (mission_control.py draft) — </b> <code>Unchanged</code></summary>


- **Baseline:** Prior dual-axis `pyserial` script left in the lab (drafted with `'A'/'a'/'E'/'e'` at 115200 baud); not worked on during this home SDR session.
- **Added:** None
- **Changed:** None
- **Fixed:** None


</details>




<details>
<summary><b>Controller Firmware (Custom Ground Station Protocol v1.0)</b> — <code>Unchanged</code></summary>


- **Baseline:** Zero-library dual-axis Arduino sketch on the OEM Arduino Uno R3 clone (ATmega328P / CH340), left in the lab.
- **Added:** None
- **Changed:** None
- **Fixed:** None


</details>




<details>
<summary><b>Rotator Hardware</b> — <code>Unchanged</code></summary>


- **Control Box / Compute:** Left in the lab.
- **Gen R1 (28BYJ-48):** Left in the lab.
- **Gen 1.5 (Kenpro G-5400B):** Unchanged.
- **Gen R2 (NEMA 17):** Unchanged.


</details>




<details open>
<summary><b>SDR Subsystem</b> — <code>Updated</code></summary>


- **Hardware (RTL-SDR / Coax / Antennas):** Inventoried 5 antennas (1× ~22 cm 868/915 MHz Sub-GHz whip, 1× flat wideband 4G/LTE/5G/Wi-Fi paddle, 2× medium 2.4 GHz dipole cylinders, 1× compact 2.4 GHz stubby) and 2 coax cables (pink/tan RG-316 pigtail with gold SMA male/female connectors—no magnetic base—and black RG-174 thin-wire cable). Confirmed only **one** giant 915 MHz whip is in the kit, so it must stay prioritized for the Heltec transmitter while the flat paddle serves as the SDR receiver antenna. Benchmarked antennas across FM (99.1–107.9 MHz), NOAA Weather Radio (162.55 MHz), UHF dispatch (453–461 MHz), and ADS-B (1090 MHz) / 915 MHz.
- **GNU Radio / Software:** Selected `Bulk-In, Interface (Interface 0)` in Zadig and flashed WinUSB driver onto the RTL-SDR Blog V4. Installed GNU Radio Companion via **Radioconda** (native V4 driver support; keep Direct Sampling off). Built and debugged `hardwaretutorial.py` following the *Guided Tutorial Hardware Considerations* wiki page using `Soapy RTLSDR Source` + `QT GUI Sink` (with `Show Msg Ports` = `True`, `Ch0: AGC` = `Disabled`, `Ch0: Antenna` blank or `RX`). Captured live waterfall displays and compiled test results in `sdr the sloppening.pdf`.


</details>




<details open>
<summary><b>Satellite Subsystem</b> — <code>Updated</code></summary>


- **Heltec Hardware:** Reviewed datasheet snippets for `HTIT-WB32LAF` (Heltec WiFi LoRa 32 V4, `ESP32-S3` MCU): max output power is `28 ± 1 dBm` (~630 mW), and board includes two separate IPEX1.0 ports (`LoRa ANT` and `2.4G ANT`). "Low-power version: 433–510 MHz" in datasheet refers to a separate hardware frequency variant (still ~21–22 dBm / ~125 mW), not a software setting.
- **Firmware:** Drafted (not yet flashed/tested) an Arduino C++ LoRa + GPS broadcaster sketch using `RadioLib` (`SX1262`, pins `8, 14, 12, 13`, `915.0 MHz`, `radio.setOutputPower(0)`) and original `TinyGPSPlus` by Mikal Hart (`HardwareSerial SerialGPS(2)` on pins `RX=45, TX=46`, 9600 baud) sending `"LAT:...,LON:..."` every 3 seconds.


</details>




**Active Invariants:** Serial 115200 baud (A/a/E/e) | Gen R1 Limits: Az ±N/A°, El N/A° to N/A° (~11.37 steps per degree) | Heltec TX: 0 dBm max


---


#### 2. Session Notes
*(Main lab-notebook log: small bench discoveries, hardware quirks, pinout maps, measurement tables, ASCII diagrams, or embedded photos)*


- **Kit Antenna Inventory & Frequency Characterization:**

| Antenna | Band / Type | Wave Pattern & Polarization | Benchmark Observations |
| :--- | :--- | :--- | :--- |
| **1. Giant Whip (~22 cm)** | `868/915 MHz` Sub-GHz LoRa | Omnidirectional donut, vertically polarized | Rejects `102.2 MHz` FM broadcast (chokes out-of-band noise); optimal for Heltec TX |
| **2. Flat Paddle** | Wideband Cellular (`700–960 MHz`+) | Squashed/planar directional lobes | Strongest reception across `99–107 MHz` FM, `453–461 MHz` UHF, and `915 MHz` |
| **3 & 4. Twin Cylinders** | `2.4 GHz` Dipole (nRF24L01) | Omnidirectional donut | Heavily attenuates `99.9 MHz` FM; dim/thin response on `453 MHz` UHF |
| **5. Tiny Stubby** | `2.4 GHz` Helical | Omnidirectional | Nearly deaf to `< 500 MHz` bands; safe for `915 MHz` desk TX only at `0 dBm` |

- **Coax & Standalone GPS:**
  - *Pink/Tan Coax:* RG-316 pigtail extension with gold SMA connectors (**no magnetic base**—just a straight wire terminal).
  - *Black Coax:* RG-174 thin-wire coax cable.
  - *Standalone GPS:* Brought home without a CR1220 coin cell battery.
- **Verified Working GRC Spectrum Analyzer Flowgraph:**
```text
┌─────────────────────────┐      ┌─────────────────────────┐
│  Soapy RTLSDR Source    │      │      QT GUI Sink        │
│  Freq: tuning (e6)      │ ───► │  Show Msg Ports: True   │
│  Rate: samp_rate (2.4e6)│      │  (Waterfall + Spectrum) │
│  Gain: rf_gain (0-49.6) │      └─────────────────────────┘
│  AGC: Disabled          │
└─────────────────────────┘
```
- **Why Flat Paddle vs. 915 MHz Whip Looked Completely Different on FM (102.2 MHz):**
  - Swapping in the wideband flat paddle at 102.2 MHz immediately lit up the waterfall with bright red commercial FM columns.
  - Swapping the tuned 915 MHz whip back on choked out the ~10-ft-wavelength FM waves, leaving faint ghostly orange outlines.
- **Direct-to-Dongle vs. Coax Extension (Laptop RFI):**
  - Removing the pink RG-316 cable and screwing the antenna directly onto the RTL-SDR V4 dongle caused signals to drop out even with gain increased. Root cause: placing the antenna inches from the laptop chassis pulls it inside the laptop's close-range RFI cloud (note: corrected earlier AI assumption—the pink RG-316 pigtail does not have a magnetic ground-plane base). Holding/mounting the antenna away from the laptop via the pigtail restored clean traces.
- **Hand Proximity / Multipath Test (102.1–102.5 MHz):**
  - Grabbing the antenna casing altered impedance and turned the body into a temporary parasitic/reflective element, dimming/shifting the main 102.5 MHz trace and making a faint second trace (~102.1 MHz) pop out of the noise floor.
- **Local Fort Collins RF Captures & `sdr the sloppening.pdf` Benchmark Results:**
  - *FM Broadcast Wall (99.1, 99.9, 100.7, 107.0 MHz):* Wide fuzzy red columns (~200 kHz stereo FM bandwidth). Flat paddle pulled them in brightly; 2.4 GHz cylinders faded them; stubby was essentially deaf; 915 MHz whip choked them down.
  - *NOAA Weather Radio (162.55 MHz):* Received indoors as a solid continuous carrier. On p. 22, cranking gain to max caused it to disappear/reappear due to **desensitization** (amplifying room noise floor with mismatched antenna).
  - *NOAA APT Weather Satellites (137.100 / 137.620 MHz) & ISS Voice Pass (145.800 MHz):* Listed in the Fort Collins frequency tour; 137 MHz noted alongside 1090 MHz as heavily attenuated indoors by roofs/walls.
  - *UHF Dispatch / Telemetry Grid (453–461 MHz):* Narrow sharp vertical chirps/bursts (`454.0 MHz`, `461 MHz`) and faint continuous control channel carrier (`460.8 MHz`). On p. 14, bright burst chirps caused horizontal **yellow bands** across the waterfall (**front-end receiver overload**); lowering gain (pp. 15, 18) reduced clipping and made traces clearer.
  - *1090 MHz ADS-B & 915 MHz Smart Grid:* Not reliably received indoors or on balcony (likely building obstruction / LoS limits).
  - *1090 MHz / Vertical Polarization Note:* Whip is omnidirectional horizontally (360°), but vertically polarized—must stand upright to match vertical aircraft/dispatch transmissions.
- **GNU Radio Setup Quirks & Fixes (`hardwaretutorial.py`):**
  - Ignored Windows `xterm` executable warning (harmless on Windows; falls back to console).
  - `SyntaxError: invalid decimal literal` on `self.tuning = tuning = 102.1M` → `QT GUI Range` sliders emit raw text into Python, so always use scientific notation (`102.1e6`, `70e6`, `2.4e6`, `200e3`) in sliders/variables (standard `M`/`k` shorthand only works inside parsed block fields).
  - `soapy_rtlsdr_source_0.set_sample_rate(0, samp_rate)` crash → RTL-SDR V4 rejects sample rates outside roughly `900 kHz – 3.2 MHz`. Replaced `samp_rate` slider with a fixed `Variable` block set to `2.4e6`.
  - Runtime crash when sliding controls too fast: `Gain out of range: 0 <= gain <= 49.6`, `No valid PLL values for 1820615000 Hz! r82xx_set_freq: failed=-1`, and `RuntimeError: setFrequency failed` (`return code 3221226505`). Fixed slider stops to `rf_gain` `Stop = 49.6` (`Default = 30`) and `tuning` `Stop = 1.7e9` (`Step = 1e6`).
- **HackRF vs. RTL-SDR V4 & Team Workflow Context:**
  - *RTL-SDR V4:* Receive-only, `500 kHz – 1.76 GHz`, `~2.4 MHz` bandwidth (`RTL-SDR Source` / `Soapy RTLSDR Source`).
  - *HackRF (real ground stations):* Half-duplex transceiver, `1 MHz – 6 GHz`, `~20 MHz` bandwidth (`HackRF Source`).
  - Confirmed team historically captures raw **I/Q baseband recordings** during a pass and post-processes later. Also learned GSN uses **Gpredict** TLEs to generate timed Az/El pass schedules (pre-programmed ephemeris tracking).
  - *Team Whiteboard Review:* Reviewed phase modulation (`0°`/`180°`), frequency mixing/downconversion via heterodyning (`437 MHz − 436.5 MHz = 0.5 MHz` IF, preserving phase flips like a guitar beat frequency), waterfall time slots, and digital bandpass filtering to pull beacons out of noise.
  - *Useful GNU Radio Guided Tutorials flagged:* *Your First Flowgraph*, *Signal Data Types*, *Using GNU Radio with SDRs*, *IQ and Complex Signals*, *Reading and Writing Binary Files*, and *Understanding ZMQ Blocks*. Skip Modulation/Demodulation and Creating Python Blocks for now.
- **Organization & Coursework Note:**
  - Team President visibly cringed at the idea of emulating the current undocumented GSN GitHub codebase—reinforced decision to build from industry-standard fundamentals (GNU Radio, I/Q, ZMQ/UDP, Gpredict) instead.
  - Discussed taking entrepreneurship classes/certificate vs. management classes for leadership, funding, and conference presentation skills ("I'm not a scammer, I'm a tech founder").


---


#### 3. Decisions, Trade-offs & Options Explored
*(Capture both finalized choices and rejected paths so future sessions don't re-explore dead ends)*


- **SDR Software Stack (GNU Radio Companion via Radioconda vs. SDR#):**
  - **Chosen:** GNU Radio Companion (Radioconda) with native RTL-SDR V4 support.
  - **Rejected:** SDR# (only recommended in quickstart guide for casual listening) and manual V4 DLL patching.
  - **Why & Trade-off:** Aligns directly with the team's HackRF/I/Q workflow; Radioconda bundles V4 support out of the box.
- **Heltec V4 Transmitter Safety & Antenna Allocation:**
  - **Chosen:** Keep the single giant 915 MHz whip on the Heltec transmitter and use the flat wideband paddle on the RTL-SDR receiver; clamp software TX power to `radio.setOutputPower(0)` (0 dBm / 1 mW) before ever testing the tiny 2.4 GHz stubby antenna.
  - **Rejected:** Using onboard 2.4 GHz Wi-Fi/BLE instead of LoRa (defeats learning purpose); running default `28 dBm` (~630 mW) or datasheet "low-power version" `21–22 dBm` (~125 mW) into a mismatched antenna (risks reflected-power chip damage).
  - **Why & Trade-off:** Receivers cannot be fried by mismatched antennas, whereas transmitters can. Software clamping to 0 dBm makes short-range desk tests safe even with poor efficiency.
- **GPS Library Choice (`TinyGPSPlus` vs. `TinyGPSPlus-esp32`):**
  - **Chosen:** Original `TinyGPSPlus` by Mikal Hart (paired with `RadioLib`).
  - **Rejected:** `TinyGPSPlus-esp32` fork.
  - **Why & Trade-off:** Standard library does pure NMEA parsing with no board-specific pin handling and works cleanly on ESP32-S3.
- **Control & Tracking Approach:**
  - **Chosen direction:** Focus on industry-standard building blocks (GNU Radio, I/Q recordings, ZMQ/UDP, Gpredict pre-programmed TLE passes) rather than reverse-engineering the undocumented GSN GitHub.


---


#### 4. Anomalies & Open Bugs


- **Single 915 MHz Whip Antenna:** Only one giant 915 MHz whip is in the kit (earlier chat mistakenly assumed two), preventing simultaneous matched 915 MHz antennas on both Heltec and SDR.
- **Pink RG-316 Cable Has No Magnetic Base:** Unlike an earlier AI assumption, the pink RG-316 pigtail is a bare SMA wire extension, so holding or taping it upright (e.g., against a ruler/stand) is needed to stay out of laptop RFI.
- **Heltec V4 Sketch Untested:** `RadioLib` + `TinyGPSPlus` low-power (`0 dBm`) GPS broadcaster sketch is drafted but has not yet been compiled, flashed, or observed on the 915 MHz waterfall.
- **No Indoors/Balcony ADS-B (1090 MHz) or 915 MHz Smart Grid Reception:** Could not pull in 1090 MHz aircraft ticks or 915 MHz utility bursts from room or balcony; likely building blockage / line-of-sight limitations.
- **Receiver Overload & Desensitization on Gain:** High RF gain caused yellow horizontal overload bands on 453 MHz bursts and desensitized 162.55 MHz NOAA reception. Must keep gain tuned down (e.g., 0–10 dB when Heltec is close on the desk).
- **Standalone GPS Missing CR1220 Battery:** Brought home without a coin cell battery (warm-start not tested).


---


#### 5. Immediate Next Steps (Next Session)


1. Install `RadioLib` and `TinyGPSPlus` (by Mikal Hart) in the Arduino IDE and flash the drafted `0 dBm` 915 MHz LoRa/GPS broadcaster sketch to the Heltec V4.
2. Attach the single giant 915 MHz whip to the Heltec V4 and the flat paddle (on the pink RG-316 extension, kept away from laptop RFI) to the RTL-SDR V4.
3. Run `hardwaretutorial.py` tuned to `915e6` (low gain, ~0–10 dB) to verify the 3-second Heltec LoRa packet burst on the waterfall display, then optionally compare against the tiny stubby antenna at `0 dBm`.
4. Build a 3-block raw I/Q recorder flowgraph (`Soapy RTLSDR Source` / `RTL-SDR Source` → `Throttle` → `File Sink`) at `2.4e6` sps to record a `.raw` test pass for offline decoding practice.
5. Explore `Gpredict` TLE pass export and `ZMQ` blocks for connecting GNU Radio output to Python.
~~~[cite: 4, 6]


