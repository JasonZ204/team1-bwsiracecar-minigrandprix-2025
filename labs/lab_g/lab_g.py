"""
MIT BWSI Autonomous RACECAR
MIT License
racecar-neo-outreach-labs

File Name: lab_g.py

Title: Lab G - Autonomous Parking

Author: [Jason Zeng] << [Write your name or team name here]

Purpose: This script provides the RACECAR with the ability to autonomously detect an orange
cone and then drive and park 30cm away from the cone. Complete the lines of code under the 
#TODO indicators to complete the lab.

Expected Outcome: When the user runs the script, the RACECAR should be fully autonomous
and drive without the assistance of the user. The RACECAR drives according to the following
rules:
- The RACECAR detects the orange cone using its color camera, and can navigate to the cone
and park using its color camera and LIDAR sensors.
- The RACECAR should operate on a state machine with multiple states. There should not be
a terminal state. If there is no cone in the environment, the program should not crash.

Environment: Test your code using the level "Neo Labs > Lab G: Cone Parking".
Click on the screen to move the orange cone around the screen.
"""

########################################################################################
# Imports
########################################################################################

import sys
import cv2 as cv
import numpy as np

# If this file is nested inside a folder in the labs folder, the relative path should
# be [1, ../../library] instead.
sys.path.insert(1, "../../library")
import racecar_core
import racecar_utils as rc_utils

########################################################################################
# Global variables
########################################################################################

rc = racecar_core.create_racecar()

# >> Constants
# The smallest contour we will recognize as a valid contour
MIN_CONTOUR_AREA = 100

# TODO Part 1: Determine the HSV color threshold pairs for ORANGE
ORANGE = ((11,1,1), (13,255,255))  # The HSV range for the color ORANGE

# >> Variables
speed = 0.0  # The current speed of the car
angle = 0.0  # The current angle of the car's wheels
contour_center = None  # The (pixel row, pixel column) of contour
contour_area = 0  # The area of contour
STATES = {1: "APPROACH", 2: "REVERSE", 3: "STOP", 4: "SEARCH"}
global current_state
current_state = STATES[1]
########################################################################################
# Functions
########################################################################################

# [FUNCTION] Finds contours in the current color image and uses them to update 
# contour_center and contour_area
def update_contour():
    global contour_center
    global contour_area

    image = rc.camera.get_color_image()

    # TODO Part 2: Complete this function by cropping the image to the bottom of the screen,
    # analyzing for contours of interest, and returning the center of the contour and the
    # area of the contour for the color of line we should follow (Hint: Lab 3)
    global contour_center
    global contour_area

    if image is None:
        contour_center = None
        contour_area = 0
    
    contours = rc_utils.find_contours(image, ORANGE[0], ORANGE[1])
    contour = rc_utils.get_largest_contour(contours, MIN_CONTOUR_AREA)
    
    if contour is not None:
            contour_center = rc_utils.get_contour_center(contour)
            contour_area = rc_utils.get_contour_area(contour)
            rc_utils.draw_contour(image, contour)
            rc_utils.draw_circle(image, contour_center)
    else:
            contour_center = None
            contour_area = 0

    rc.display.show_color_image(image)

# [FUNCTION] The start function is run once every time the start button is pressed
def start():
    global speed
    global angle

    # Initialize variables
    speed = 0
    angle = 0

    # Set initial driving speed and angle
    rc.drive.set_speed_angle(speed, angle)

    # Set update_slow to refresh every half second
    rc.set_update_slow_time(0.5)

    # Print start message
    print(
        ">> Lab G - Autonomous Parking\n"
        "\n"
        "Controls:\n"
        "   A button = print current speed and angle\n"
        "   B button = print contour center and area"
    )


# [FUNCTION] After start() is run, this function is run once every frame (ideally at
# 60 frames per second or slower depending on processing speed) until the back button
# is pressed  
def update():
    global speed
    global angle
    global current_state

    print(f"Contour Area (DISTANCE): {contour_area}")
    
    # Search for contours in the current color image
    update_contour()
    
    # TODO Part 3: Park the car 30cm away from the closest orange cone.
    # You may use a state machine and a combination of sensors (color camera,
    # or LIDAR to do so). Depth camera is not allowed at this time to match the
    # physical RACECAR Neo.

    # PROP CONTROLLER (ANGLE)
    if contour_center is not None:
        setpoint = rc.camera.get_width() // 2
        error = setpoint - contour_center[1] 
        kp = -0.005125
        ut = kp * error
        ut = rc_utils.clamp(ut, -1, 1)
    elif contour_center is None:
        current_state = STATES[4]

    # PROP CONTROLLER (SPEED)
    if contour_center is not None:
        if contour_area > 2000:
            speed = 0.05
        if contour_area > 1000:
            speed = 0.1
        if contour_area > 750:
            speed = 0.25
    
    # STATE MACHINE
    if current_state == "APPROACH":
        speed = 1
        angle = ut
        if contour_area > 2000:
            speed = 0.05
        if contour_area > 1000:
            speed = 0.1
        if contour_area > 750:
            speed = 0.25
        if contour_area > 27360:
            current_state = STATES[3] # stop state
        if contour_center is None:
            current_state = STATES[4] # search
    elif current_state == "REVERSE":
        speed = -1
        angle = -ut
        if contour_area < 27815:
            current_state = STATES[3] # stop state
        if contour_center is None:
            current_state = STATES[4] # search
    elif current_state == "STOP":
        speed = 0
        angle = 0
        if contour_area > 27815:
            current_state = STATES[2] # reverse state
        if contour_area < 27360:
            current_state = STATES[1] # approach state
        if contour_center is None:
            current_state = STATES[4] # search
    elif current_state == "SEARCH":
        speed = 0.75
        angle = 1
        if contour_area != 0 and contour_area > 27815:
            current_state = STATES[2] # reverse state
        if contour_area != 0 and contour_area < 27360:
            current_state = STATES[1] # approach state
        if contour_area != 0 and contour_area > 27360 and contour_area < 27815:
            current_state = STATES[3] # stop state

    # Set the speed and angle of the RACECAR after calculations have been complete
    rc.drive.set_speed_angle(speed, angle)

    # Print the current speed and angle when the A button is held down
    if rc.controller.is_down(rc.controller.Button.A):
        print("Speed:", speed, "Angle:", angle)

    # Print the center and area of the largest contour when B is held down
    if rc.controller.is_down(rc.controller.Button.B):
        if contour_center is None:
            print("No contour found")
        else:
            print("Center:", contour_center, "Area:", contour_area)

# [FUNCTION] update_slow() is similar to update() but is called once per second by
# default. It is especially useful for printing debug messages, since printing a 
# message every frame in update is computationally expensive and creates clutter
def update_slow():
    """
    After start() is run, this function is run at a constant rate that is slower
    than update().  By default, update_slow() is run once per second
    """
    # Print a line of ascii text denoting the contour area and x-position
    if rc.camera.get_color_image() is None:
        # If no image is found, print all X's and don't display an image
        print("X" * 10 + " (No image) " + "X" * 10)
    else:
        # If an image is found but no contour is found, print all dashes
        if contour_center is None:
            print("-" * 32 + " : area = " + str(contour_area))

        # Otherwise, print a line of dashes with a | indicating the contour x-position
        else:
            s = ["-"] * 32
            s[int(contour_center[1] / 20)] = "|"
            print("".join(s) + " : area = " + str(contour_area))

def clamp(value:float, min:float, max:float) -> float:
    if value < min:
        return min
    if value > max:
        return max
    else:
        return value
    
# scales range to fit new range values
# if given old range from [-1,1] and puts to [-100,100], then inputs will be x 100
def ramap_range(val:float, old_min:float, old_max:float, new_min:float, new_max:float)-> float:
    old_range = old_max-old_min
    new_range =  new_max-new_min
    return new_range * (float * (val-old_min) / float(old_range)) + new_min
########################################################################################
# DO NOT MODIFY: Register start and update and begin execution
########################################################################################

if __name__ == "__main__":
    rc.set_start_update(start, update, update_slow)
    rc.go()