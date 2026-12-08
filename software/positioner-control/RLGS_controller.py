#====================================================================
# RLGS Gen 1 Controller v1.3.2 (TUI drawing experimentation + date and time implementation)
#====================================================================
# Open Orbit RLGS (Ryan Learning Ground Station)
# Coded by Ryan H
#-----------------------------------------------------
# Thanks to:
# Google Gemini I guess
# GNU radio guided tutorials
# I will add websites / people / youtube channels etc here as resources are found and used
# And my friend Conner who gave me lots of advice and spent several hours helping me first learn python
#-----------------------------------------------------
# Notes:
# You need time and serial installed on your python venv
# You need to install the custom Arduino Positioner Controller Firmware on the Arduino
# This program will not work without an Arduino connected (or if you have the wrong port!)
# You need to set your laptop port as the port = variable
# V1.0 is made for Gen R1 positioner with 28BYJ-48 stepper motors, and ULN2003A controllers, and 9V battery
# Azimuth pins are digital pins 2, 3, 4, 5
# Elevation pins are digital pins 6, 7, 8, 9
# You will need an external power supply connected to the motor drivers and grounded to the Arduino
# To end the program, ctrl C
# In case of emergency, unplug the Arduino from the laptop or unplug the affected item from the Arduino
#====================================================================
# Import a bunch of stuff
#--------------------------------------------
# For eeping
import time
# To communicate with Arduino
import serial

import msvcrt
from datetime import datetime, timezone

#====================================================================
# Bunch of Variables
#--------------------------------------------
# 4096 half-steps per 360-degree rotation
STEPS_PER_DEGREE = 4096.0 / 360.0  # ~11.3778 steps per degree

# 4096 steps = 360 degrees on these kit gears (~11.38 steps per degree)
MAX_AZ_STEPS = 2048   # +180° Max Right
MIN_AZ_STEPS = -2048  # -180° Max Left

# --- Physical Rig Clearance Limits (Degrees) ---
MAX_EL_DEG = 90.0    # Soft stop before mechanical collision
MIN_EL_DEG = -90.0   # Soft stop before antenna touches base

# Automatic step limit calculation
MAX_EL_STEPS = round(MAX_EL_DEG * STEPS_PER_DEGREE)
MIN_EL_STEPS = round(MIN_EL_DEG * STEPS_PER_DEGREE)

# Shared Memory Tracking Variables (Assume we boot up pointing at Home 0,0)
current_az = 0
current_el = 0

# --- Speed & Jog Configuration ---
STEP_DELAY = 0.008  # Time per step in seconds (0.002 = fast/max, 0.004 = slower/high torque)
JOG_BURST = 4        # Number of steps dispatched per keyboard hit

# other stuff
active_mode = "CONFIG"
az_limit_alerted = False
el_limit_alerted = False

#====================================================================
# Arduino board initialization
#--------------------------------------------
# set port
port = 'COM7'

# Open the raw USB pipe to board
ser = serial.Serial(port, 115200, timeout=1)
time.sleep(2.0) # Hold for 2 seconds to let the Arduino finish booting

#====================================================================
# Functions
#--------------------------------------------
# Coded "Limit Switches"
def send_safe_step(axis, direction):
    # Pull the memory counters out of the main brain so this function can modify them
    global current_az, current_el, az_limit_alerted, el_limit_alerted

    if axis == 'AZ':
        # Calculate what the position WOULD be if we took this step
        predicted_position = current_az + direction
        
        # LOGIC GATE: Is the predicted spot safely inside our wire limits?
        if MIN_AZ_STEPS <= predicted_position <= MAX_AZ_STEPS:
            current_az = predicted_position  # Commit the step to memory
            az_limit_alerted = False  # Re-arm the alert because we are moving safely
            # SHORTCUT: If direction is 1, send 'A' (CW). Otherwise, send 'a' (CCW)
            command = 'A' if direction == 1 else 'a'
            ser.write(command.encode())      # Wrap the letter into bytes and ship it
        else:
            if not az_limit_alerted:
                print("[WARN] Azimuth limit reached! Wire safety mechanism engaged.")
                az_limit_alerted = True  # Disarm so it won't print again until re-armed
            
    elif axis == 'EL':
        predicted_position = current_el + direction
        
        # LOGIC GATE: Is the predicted tilt safely between flat horizon and the ceiling?
        if MIN_EL_STEPS <= predicted_position <= MAX_EL_STEPS:
            current_el = predicted_position  # Commit the step to memory
            el_limit_alerted = False  # Re-arm the alert because we are moving safely
            # SHORTCUT: If direction is 1, send 'E' (Up). Otherwise, send 'e' (Down)
            command = 'E' if direction == 1 else 'e'
            ser.write(command.encode())      # Wrap the letter into bytes and ship it
        else:
            if not el_limit_alerted:
                print("[WARN] Azimuth limit reached! Wire safety mechanism engaged.")
                az_limit_alerted = True  # Disarm so it won't print again until re-armed

# Angle move function, uses send_safe_step
def move_to_angle(target_az_deg, target_el_deg):
    # Pull the memory counters out so this function can modify them
    global current_az, current_el

    #grab time for updating
    local_str = datetime.now().strftime("%I:%M%p")            # e.g., "10:29AM" (7 chars)
    utc_str   = datetime.now(timezone.utc).strftime("%H:%M")  # e.g., "17:29"   (5 chars)

    # Convert degrees to target steps
    target_az_steps = round(target_az_deg * STEPS_PER_DEGREE)
    target_el_steps = round(target_el_deg * STEPS_PER_DEGREE)

    # Check limits
    if not (MIN_AZ_STEPS <= target_az_steps <= MAX_AZ_STEPS and MIN_EL_STEPS <= target_el_steps <= MAX_EL_STEPS):
        err_msg = "ERROR: Target angle exceeds safe limits! Try again"
        print(f"\033[s\033[2A\r│ │ {err_msg:<61} │ │\033[u", end="", flush=True)
        return

    # Calculate deltas, step counts, and directions for BOTH axes:
    delta_az = target_az_steps - current_az
    steps_az = abs(delta_az)
    dir_az = 1 if delta_az > 0 else -1

    delta_el = target_el_steps - current_el
    steps_el = abs(delta_el)
    dir_el = 1 if delta_el > 0 else -1

    # initialize two "buckets" starting at zero
    accum_az = 0
    accum_el = 0

    # compare the positive step distances (abs(delta_az) and abs(delta_el) using max() function:
    total_ticks = max(steps_az, steps_el)

    # Zero-Move Guard (total_ticks == 0):
    # if total_ticks == 0:
        #print("[INFO] Dish is already at target angle.")
        #return

    # Accumulator Loop!
    for tick in range(total_ticks):
        # Track if either motor moved on this tick:
        stepped = False

        # Pour into the Azimuth bucket 
        accum_az += steps_az
        # & check for overflow:
        if accum_az >= total_ticks:
            accum_az -= total_ticks
            send_safe_step('AZ', dir_az)
            stepped = True

        # Pour into the Elevation bucket
        accum_el += steps_el
        # & check for overflow:
        if accum_el >= total_ticks:
            accum_el -= total_ticks
            send_safe_step('EL', dir_el)
            stepped = True

        # Pause for coil dwell time (STEP_DELAY):
        if stepped:
            time.sleep(STEP_DELAY)
        # Update TUI telemetry & progress box every 4 ticks + on the very last tick:
        if tick % 4 == 0 or tick == total_ticks - 1:
            az_deg = round(current_az / STEPS_PER_DEGREE)
            el_deg = round(current_el / STEPS_PER_DEGREE)
            tgt_az_int = round(target_az_deg)
            tgt_el_int = round(target_el_deg)
            prompt_msg = "Enter target Azimuth and Elevation angles (AZ EL or AZ, EL)"

            print(
                f"\033[s"
                f"\033[12A\r│ │EL: {el_deg:+4d}° ({current_el:4d} step)││AZ: {az_deg:+4d}° ({current_az:4d} step)││{local_str:>7} {utc_str:>5} UTC│ │"
                f"\033[5B\r│ │ Moving AZ: {az_deg:+4d}°/{tgt_az_int:+4d}° ({current_az:+5d}/{target_az_steps:+5d} step) │                     │"
                f"\n\r│ │ Moving EL: {el_deg:+4d}°/{tgt_el_int:+4d}° ({current_el:+5d}/{target_el_steps:+5d} step) │                     │"
                f"\033[3B\r│ │ {prompt_msg:<61} │ │"
                f"\033[u",
                end="",
                flush=True
            )
    
    
#====================================================================
# UI Time yay
#--------------------------------------------

def run_config_mode():
    global current_az, current_el, az_limit_alerted, el_limit_alerted
    # grab global stuff
    az_deg = round(current_az / STEPS_PER_DEGREE)
    el_deg = round(current_el / STEPS_PER_DEGREE)

    # grab date
    local_spaced = datetime.now().strftime("%I:%M %p")
    utc_str      = datetime.now(timezone.utc).strftime("%H:%M")


    print("╭────────────────────────────────────────────────────────────.✧ ★ ｡─╮")
    print("│ RLGS Controller          ╭──────╮╭────╮╭─────╮╭─────╮╭────╮╭────╮ │")
    print("│ Configuration Menu       │Config││Home││ Jog ││Angle││Pass││Docs│ │")
    print("╞══════════════════════════╛      ╘╧════╧╧═════╧╧═════╧╧════╧╧════╧═╡")
    print("│ ╭─────────────────────┐┌─────────────────────╮      ╭───────────╮ │")
    print(f"│ │EL: {el_deg:+4d}° ({current_el:4d} step)││AZ: {az_deg:+4d}° ({current_az:4d} step)│      │ {local_spaced}  │ │")    
    print(f"│ ╰─────────────────────┘└─────────────────────╯      │ {utc_str} UTC │ │")
    print("│  Option 1: Jog Mode                                 ╰───────────╯ │")
    print("│  Option 2: Angle Input Mode                                       │")
    print("│  Option 3: Set Current Position as Zero                           │")
    print("│  Option 4: Quit the Program (or press Q)                          │")
    print("│                                                                   │")
    print("│                                                                   │")
    print("│ ╭───────────────────────────────────────────────────────────────╮ │")
    print("│ │ Enter a number to select a mode                               │ │")
    print("│ ╰───────────────────────────────────────────────────────────────╯ │")
    print("╰─.✧ ★ ｡────────────────────────────────────────────────────────────╯")

    while True:
        # get input
        choice = input().strip().lower()
        # Erase what the user typed and return cursor to the resting line below the box
        print("\033[1A\r\033[K", end="", flush=True)

        #keep updating time
        local_spaced = datetime.now().strftime("%I:%M %p")
        utc_str      = datetime.now(timezone.utc).strftime("%H:%M")

        # choices
        if choice == "1":
            return "JOG"
        elif choice == "2":
            return "ANGLE"
        elif choice == "3":
            current_az = 0
            current_el = 0
            az_limit_alerted = False
            el_limit_alerted = False
            az_deg = 0
            el_deg = 0

            # info_msg   = "[INFO] Home origin calibrated to current position (0.0°, 0.0°)"
            # prompt_msg = "Enter a number to select a mode"
            print(
                f"\033[s"
                f"\033[12A\r│ │EL: {el_deg:+4d}° ({current_el:4d} step)││AZ: {az_deg:+4d}° ({current_az:4d} step)│      │ {local_spaced}  │ │"
                f"\n\r│ ╰─────────────────────┘└─────────────────────╯      │ {utc_str} UTC │ │"
                f"\033[6B\r│  [INFO] Home origin calibrated to current position (0.0°, 0.0°)   │"
                f"\033[2B\r│ │ Enter a number to select a mode                               │ │"
                f"\033[u",
                end="",
                flush=True
            )

        elif choice in ("4", "q"):
            return "QUIT"
        else:
            az_deg = round(current_az / STEPS_PER_DEGREE)
            el_deg = round(current_el / STEPS_PER_DEGREE)

            #err_msg = "Invalid option, please type a number"
            print(
                f"\033[s"
                f"\033[12A\r│ │EL: {el_deg:+4d}° ({current_el:4d} step)││AZ: {az_deg:+4d}° ({current_az:4d} step)│      │ {local_spaced}  │ │"
                f"\n\r│ ╰─────────────────────┘└─────────────────────╯      │ {utc_str} UTC │ │"
                f"\033[6B\r│  {'':<65}│"
                f"\033[2B\r│ │ Invalid option, please type a number                          │ │"
                #f"\033[2B\r│ │ {err_msg:<61} │ │"
                f"\033[u",
                end="",
                flush=True
            )

def run_jog_mode():
    global current_az, current_el
    az_deg = round(current_az / STEPS_PER_DEGREE)
    el_deg = round(current_el / STEPS_PER_DEGREE)

    # grab time for updating
    local_spaced = datetime.now().strftime("%I:%M %p")          # e.g., "10:29 AM" (8 chars)
    utc_str = datetime.now(timezone.utc).strftime("%H:%M") # e.g., "17:29"    (5 chars)

    INPUT_LABELS = {
    'w': "[W], +EL ( UP )",
    's': "[S], -EL (DOWN)",
    'd': "[D], +AZ ( CW )",
    'a': "[A], -AZ (CCW )",
    }
    print("╭────────────────────────────────────────────────────────────.✧ ★ ｡─╮")
    print("│ RLGS Controller          ╭──────╮╭────╮╭─────╮╭─────╮╭────╮╭────╮ │")
    print("│ Manual Jog Mode          │Config││Home││ Jog ││Angle││Pass││Docs│ │")
    print("╞══════════════════════════╧══════╧╧════╧╛     ╘╧═════╧╧════╧╧════╧═╡")
    print("│ ╭─────────────────────┐┌─────────────────────╮      ╭───────────╮ │")
    print(f"│ │EL: {el_deg:+4d}° ({current_el:4d} step)││AZ: {az_deg:+4d}° ({current_az:4d} step)│      │ ##:## PM  │ │")
    print("│ ╰─────────────────────┘└─────────────────────╯      │ ##:## UTC │ │")  
    print("│  Hold W/A/S/D OR Arrow Keys to manually jog axes.   ╰───────────╯ │")
    print("│  Press Q to quit.                                                 │")
    print("│                                                                   │")
    print("│ ╭────────────────────────────────╮                                │")
    print("│ │ Current Input: [#], +## (####) │                                │")
    print("│ ╰────────────────────────────────╯                                │")
    print("│ ╭───────────────────────────────────────────────────────────────╮ │")
    print("│ │ Hold WASD OR Arrow Keys to jog, press Q to quit               │ │")
    print("│ ╰───────────────────────────────────────────────────────────────╯ │")
    print("╰─.✧ ★ ｡────────────────────────────────────────────────────────────╯")
    
    while True:
        if msvcrt.kbhit():
            key = msvcrt.getch().decode('utf-8', errors='ignore').lower()

            if key == 'q':
                return "CONFIG"

            # Pulse a burst of steps for each keystroke event
            for _ in range(JOG_BURST):
                if key == 'd': send_safe_step('AZ', 1)
                elif key == 'a': send_safe_step('AZ', -1)
                elif key == 'w': send_safe_step('EL', 1)
                elif key == 's': send_safe_step('EL', -1)
                
                time.sleep(STEP_DELAY)
            az_deg = round(current_az / STEPS_PER_DEGREE)
            el_deg = round(current_el / STEPS_PER_DEGREE)
            # update top telemetry and live input thingy
            if key in INPUT_LABELS:
                az_deg = round(current_az / STEPS_PER_DEGREE)
                el_deg = round(current_el / STEPS_PER_DEGREE)
                label = INPUT_LABELS[key]
                print(
                    f"\033[s"
                    f"\033[12A\r│ │EL: {el_deg:+4d}° ({current_el:4d} step)││AZ: {az_deg:+4d}° ({current_az:4d} step)│      │ {local_spaced}  │ │"
                    f"\n\r│ ╰─────────────────────┘└─────────────────────╯      │ {utc_str} UTC │ │"
                    f"\033[5B\r│ │ Current Input: {label} │                                │"
                    f"\033[u",
                    end="",
                    flush=True
                )
        else:
            time.sleep(0.01)

def run_angle_mode():
    # To calculate with:
    global current_az, current_el
    # Calculate current angles
    az_deg = round(current_az / STEPS_PER_DEGREE)
    el_deg = round(current_el / STEPS_PER_DEGREE)

    local_str = datetime.now().strftime("%I:%M%p")            # e.g., "10:29AM" (7 chars)
    utc_str   = datetime.now(timezone.utc).strftime("%H:%M")  # e.g., "17:29"   (5 chars)

    print("╭────────────────────────────────────────────────────────────.✧ ★ ｡─╮")
    print("│ RLGS Controller          ╭──────╮╭────╮╭─────╮╭─────╮╭────╮╭────╮ │")
    print("│ Angle Input Mode         │Config││Home││ Jog ││Angle││Pass││Docs│ │")
    print("╞══════════════════════════╧══════╧╧════╧╧═════╧╛     ╘╧════╧╧════╧═╡")
    print("│ ╭─────────────────────┐┌─────────────────────╮╭─────────────────╮ │")
    print(f"│ │EL: {el_deg:+4d}° ({current_el:4d} step)││AZ: {az_deg:+4d}° ({current_az:4d} step)││{local_str:>7} {utc_str:>5} UTC│ │")
    print("│ ╰─────────────────────┘└─────────────────────╯╰─────────────────╯ │")  
    print("│  Move positioner using angles. [Absolute Degree Selected]         │")
    print("│  (To change to relative degree, enter S and select from the menu) │")
    print("│ ╭───────────────────────────────────────────╮                     │")
    print("│ │ Moving AZ: +###°/+###° (+####/#### step)  │                     │")
    print("│ │ Moving EL: -###°/-###° (-####/#### step)  │                     │")
    print("│ ╰───────────────────────────────────────────╯                     │")
    print("│ ╭───────────────────────────────────────────────────────────────╮ │")
    print("│ │ Enter target Azimuth and Elevation angles (AZ EL or AZ, EL)   │ │")
    print("│ ╰───────────────────────────────────────────────────────────────╯ │")
    print("╰─.✧ ★ ｡────────────────────────────────────────────────────────────╯")

    while True:
        az_deg = current_az / STEPS_PER_DEGREE
        el_deg = current_el / STEPS_PER_DEGREE

        # Prompt for input 
        raw_input = input().strip()
        print("\033[1A\r\033[K", end="", flush=True)
        # Check for 'q'
        if raw_input.lower() == 'q':
            return "CONFIG"

        # Split into two parts 
        parts = parts = raw_input.replace(',', ' ').split()

        # Check that you got both numbers
        if len(parts) != 2:
            err_msg = "ERROR: Enter two numbers (e.g., '30 20' or '30, 20')"
            print(f"\033[s\033[3A\r│ │ {err_msg:<61} │ │\033[u", end="", flush=True)
            continue

        try:
            target_az = float(parts[0])
            target_el = float(parts[1])
        except ValueError:
            err_msg = "ERROR: Invalid numbers! Enter Azimuth & Elevation"
            print(f"\033[s\033[3A\r│ │ {err_msg:<61} │ │\033[u", end="", flush=True)
            continue

        # Move the positioner!
        move_to_angle(target_az, target_el)



while active_mode != "QUIT":
    if active_mode == "CONFIG":
        active_mode = run_config_mode()
    elif active_mode == "ANGLE":
        active_mode = run_angle_mode()
    elif active_mode == "JOG":
        active_mode = run_jog_mode()
