### 🛰️ Fall Break Session Summary

```yaml
mdate: 2026-11-24 19:41
tags:
- CubeSat
- RLGS
- Logbook

```

**━━━━━━ . °‧ 𓆝 𝙻𝚘𝚐𝚋𝚘𝚘𝚔 °‧ 𓆝 𓆟 𓆞 ·。**

**Project:** Open Orbit RLGS (Ryan Learning Ground Station) - Code  
**Subsystem:** Data-Driven TUI Architecture, Dispatch Tables & State-Loop Stabilization  
**Date:** Fall Break (Nov 24 – Dec 4, 2026)  
**Time / Duration:** Multi-session (started Nov 24)  
**Lead:** Ryan H. (GSN Team Lead, CSU Fort Collins)  
**Objective:** Transitioning the v1.4.0 TUI controller into a modular, dictionary-driven rendering architecture (`v1.4.2`) [?] with an 8-line middle body for override-only alerts, dispatch tables for mode routing, and stabilized sub-mode loops in Angle Mode.  

*First test of new logbook format. + Slopped, not human edited. May be missing changes from Nov 28/29.*

---

#### 1. Baseline & Changelog  
**GitHub Repo:** Uncommitted WIP (`RLGS controller v1.4.2.py` — local controller iteration)  

<details open>
<summary><b>Python Controller (v1.4.0 ➔ v1.4.2) — </b> <code>Bench-Verified / WIP</code></summary>

- **Added:** `DRAW_PROFILES` and `SCREEN_BODIES` dictionaries; unified `profile_screen_draw(MODE_KEY, wip=False)` renderer; standalone `draw_alert()` override helper and one-shot global `pending_alert` cross-mode handoff; `error=False` tab-sealing parameter in `draw_header()`; `.get()` fallback in `draw_footer()` for blank prompt bars; `wip=True` construction-gate swap; full 8-line screen layouts for `PASS_SELECT`, `PASS_TRACK`, `DOCS_SELECT`, `DOCS_VIEW`, `ERROR`, and `CONSTRUCTION`; inline mode-key taxonomy (`[MODE, body, footer, WIP, update, SCROLL]`).
- **Changed:** Replaced `elif` chains in `run_config_mode()` and the master loop with `CONFIG_CHOICES` and `MODE_HANDLERS` dispatch tables; condensed individual `draw_*_screen()` functions into `profile_screen_draw()`; expanded middle body geometry from 6 lines to **8 lines** (19 lines total frame height); removed early zero-move `return` in `move_to_angle()`; collapsed duplicate nested `while True:` loops in `run_angle_mode()` into a single loop with `last_drawn` sub-mode tracking; updated COM port to `'COM7'`.
- **Fixed:** False `"Dish is already at target angle"` trigger on negative moves in `move_to_angle()`; `UnboundLocalError` on `pending_alert` inside `profile_screen_draw()` via `global pending_alert`; `profile_screen_draw("ANGLE_ABS")` overwriting live slew progress on every loop iteration.

</details>


<details>
<summary><b>Controller Firmware (v1.0.0)</b> — <code>Unchanged / Locked</code></summary>

- **Added:** None
- **Changed:** None
- **Fixed:** None

</details>

<details>
<summary><b>Rotator Hardware</b> — <code>Unchanged</code></summary>

- **Control Box / Compute:** Laptop COM port set to `'COM7'` (COM6 and COM7 are ports on either side of my laptop)
- **Gen R1 (28BYJ-48):** Unchanged (5.0V / 3.0A direct rail, calibrated EL limits `-46.0°` to `+51.0°`)
- **Gen 1.5 (Kenpro G-5400B):** Unchanged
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


**Active Invariants:** Serial 115200 baud (A/a/E/e) | Gen R1 Limits: Az ±180.0°, El -46.0° to +51.0° (11.3778 steps per degree) | TUI Width: 69 chars (19 lines tall) | Heltec TX: 0 dBm max

#### 2. Key Engineering Decisions (ADR Style)

**Dictionary-Driven Rendering (`DRAW_PROFILES` + `SCREEN_BODIES`):**
- **Context:** Individual `draw_*_screen()` functions duplicated `draw_header`, `draw_telemetry`, and `draw_footer` calls and required manual border padding math.
- **Decision:** Store pre-formatted 69-character body templates in `SCREEN_BODIES` and drive screen rendering through a single `profile_screen_draw(MODE_KEY, wip=False)` function backed by `DRAW_PROFILES`.
- **Trade-off:** Larger static template dictionary in the script, but zero runtime border-padding math and support for swapping in the `"CONSTRUCTION"` body via `wip=True`.

**19-Line Frame & Override-Only Line 8 Alerts (`draw_alert` + `pending_alert`):**
- **Context:** Printing `[WARN]` messages directly to stdout broke the TUI frame borders, and returning `"CONFIG"` from `HOME` immediately overwrote status updates on screen redraw.
- **Decision:** Expanded `SCREEN_BODIES` from 6 lines to 8 lines with line 8 left blank by default for override-only alerts injected via ANSI cursor jump (`\033[5A`), paired with a global `pending_alert` one-shot handoff popped at the end of `profile_screen_draw()`.
- **Trade-off:** Shifts ANSI cursor jump offsets by +2 rows across the 19-line frame until migrating to `rich.live.Live`.

**Single-Loop Sub-Mode Rendering (`last_drawn` Guard in `run_angle_mode`):**
- **Context:** Calling `profile_screen_draw("ANGLE_ABS")` inside the `while True` loop immediately erased live slew progress updates after `move_to_angle()` returned.
- **Decision:** Collapsed the duplicate outer `while True` loop into one loop and added a `last_drawn` state tracker so `profile_screen_draw(submode)` only runs when entering or switching sub-modes.
- **Trade-off:** Sub-modes that manually alter screen content (such as bypassing the `"UNDER CONSTRUCTION"` screen) must reset `last_drawn = None` to trigger a clean redraw.

#### 3. Anomalies & Open Bugs

- **`ANGLE_REL` Input Trap on `"S"`:** An inner `while True:` loop inside `elif submode == "ANGLE_REL":` catches `continue` statements after pressing `"1"` (*Continue Anyways*), preventing `"S"` from returning to `ANGLE_SELECT` in the outer loop.
- **Unfinished `HOME` Alert Hooks:** `run_home_mode()` still contains a placeholder `input(); return "CONFIG"` instead of executing options `1` (`move_to_angle(0, 0)`) and `2` (zero origin) with `pending_alert` messages.
- **Legacy `print("[WARN]...")` in `send_safe_step()`:** Soft-limit warnings in `send_safe_step()` still print raw text lines to stdout instead of calling `draw_alert()`.
- **`JOG` Live Input Box Alignment:** `SCREEN_BODIES["JOG"]` is missing bottom spacer lines (`####### COME BACK TO FIX THIS #######`), offsetting its 8-line height and ANSI jump coordinates.

#### 4. Technical Execution

**Mode-Key Taxonomy & Dictionary Ownership:**
- Formalized inline tag annotations in the controller header to track which dictionaries and behaviors own each state:
  - `[MODE]` = Has header tab and handler in `MODE_HANDLERS` (`CONFIG`, `HOME`, `JOG`, `ANGLE`, `PASS`, `DOCS`, `QUIT`)
  - `[body]` / `[footer]` = Has dedicated entries in `SCREEN_BODIES` / `FOOTER_PROMPTS`
  - `[WIP]` = Uses the shared `"CONSTRUCTION"` gate (`CALIBRATE_LIMITS`, `ANGLE_REL`, `PASS`, `DOCS`)
  - `[alert]` / `[update]` / `[SCROLL]` = Uses line-8 override alerts, live in-place ANSI updates, or paginated table scrolling

**19-Line Terminal Frame Geometry:**
- **Lines 1–4:** Header + dynamic tab bar (`draw_header`)
- **Lines 5–7:** Telemetry cards + stacked/linear clock (`draw_telemetry`)
- **Lines 8–15:** 8-line body (`SCREEN_BODIES`, with **Line 15** reserved for `draw_alert()`)
- **Lines 16–19:** Footer prompt box + optional `│Debug│` badge (`draw_footer`)

#### 5. Immediate Next Steps (Next Session)

1. **Flatten `ANGLE_REL` in `run_angle_mode()`:** Remove the nested `while True:` loop and track `wip_bypassed` so pressing `"1"` sets `last_drawn = None` to draw the real `ANGLE_REL` screen and `"S"` / `"Q"` exit cleanly.
2. **Wire Up `run_home_mode()` Alerts:** Implement Option `1` (`move_to_angle(0, 0)`) and Option `2` (zero origin) in `run_home_mode()` to set `pending_alert` before returning `"CONFIG"`.
3. **Route `send_safe_step()` Warnings to `draw_alert()`:** Replace `print("[WARN]...")` with `draw_alert(...)` on boundary hit and `draw_alert("")` when reversing back into the safe range.
4. **Fix `JOG` Body Padding & Arrow Key Scanning:** Pad `SCREEN_BODIES["JOG"]` to 8 lines, verify ANSI jump offsets for the `Current Input` box, and add the two-byte extended scan reader (`\x00` / `\xe0`) for Arrow Keys.
