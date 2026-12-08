#====================================================================
# RLGS Gen 1 Controller v1.2.1 (steps -> degree conversion, + display current rotator position in config screen)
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


#====================================================================
# Bunch of Variables
#--------------------------------------------
# 4096 half-steps per 360-degree rotation
STEPS_PER_DEGREE = 4096.0 / 360.0  # ~11.3778 steps per degree

# 4096 steps = 360 degrees on these kit gears (~11.38 steps per degree)
MAX_AZ_STEPS = 2048   # +180° Max Right
MIN_AZ_STEPS = -2048  # -180° Max Left

# --- Physical Rig Clearance Limits (Degrees) ---
MAX_EL_DEG = 51.0    # Soft stop before mechanical collision
MIN_EL_DEG = -46.0   # Soft stop before antenna touches base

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
port = 'COM6'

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
            if not az_limit_alerted:
                print("[WARN] Azimuth limit reached! Wire safety mechanism engaged.")
                az_limit_alerted = True  # Disarm so it won't print again until re-armed
#====================================================================
# UI Time yay
#--------------------------------------------

def run_config_mode():
    global current_az, current_el
    az_deg = current_az / STEPS_PER_DEGREE
    el_deg = current_el / STEPS_PER_DEGREE
    print("\n╭───────────────────────────────────.★ ..─╮")
    print("│Configuration Menu")
    print(f"│ Status: Az: {az_deg:+6.1f}° ({current_az:5d} steps) | El: {el_deg:+6.1f}° ({current_el:5d} steps)")
    print("│Option 1: Jog Mode")
    print("│Option 2: Quit the Program")
    print("╰─..★ .───────────────────────────────────╯")
    while True:
        choice = input()
        if choice == "1":
            return "JOG"
        elif choice == "2":
            return "QUIT"
        else:
            print("\n╭───────────────────────────────────.★ ..─╮")
            print("│ Invalid option, please type a number:")
            print("│ Option 1: Jog Mode")
            print("│ Option 2: Quit the Program")
            print("╰─..★ .───────────────────────────────────╯")


    
def run_jog_mode():
    print("\n╭───────────────────────────────────.★ ..─╮")
    print("│ [ACTIVE] Continuous Jog Mode Online.")
    print("│ Hold W/A/S/D to move. Press Q to quit.")
    print("╰─..★ .───────────────────────────────────╯")

    while True:
        if msvcrt.kbhit():
            key = msvcrt.getch().decode('utf-8', errors='ignore').lower()

            if key == 'q':
                print("\nExiting jog mode...")
                return "CONFIG"

            # Pulse a burst of steps for each keystroke event
            for _ in range(JOG_BURST):
                if key == 'd': send_safe_step('AZ', 1)
                elif key == 'a': send_safe_step('AZ', -1)
                elif key == 'w': send_safe_step('EL', 1)
                elif key == 's': send_safe_step('EL', -1)
                
                time.sleep(STEP_DELAY)
        else:
            time.sleep(0.01)

while active_mode != "QUIT":
    if active_mode == "CONFIG":
        active_mode = run_config_mode()
    elif active_mode == "JOG":
        active_mode = run_jog_mode()
