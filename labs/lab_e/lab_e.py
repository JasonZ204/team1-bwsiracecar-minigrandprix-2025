"""
MIT BWSI Autonomous RACECAR
MIT License
racecar-neo-outreach-labs


File Name: lab_e.py


Title: Lab E - Stoplight Challenge


Author: [Jason Zeng] << [Write your name or team name here]


Purpose: Write a script to enable autonomous behavior from the RACECAR. When
the RACECAR sees a stoplight object (colored cube in the simulator), respond accordingly
by going straight, turning right, turning left, or stopping. Append instructions to the
queue depending on whether the position of the RACECAR relative to the stoplight reaches
a certain threshold, and be able to respond to traffic lights at consecutive intersections.


Expected Outcome: When the user runs the script, the RACECAR should control itself using
the following constraints:
- When the RACECAR sees a BLUE traffic light, make a right turn at the intersection
- When the RACECAR sees an ORANGE traffic light, make a left turn at the intersection
- When the RACECAR sees a GREEN traffic light, go straight
- When the RACECAR sees a RED traffic light, stop moving,
- When the RACECAR sees any other traffic light colors, stop moving.


Considerations: Since the user is not controlling the RACECAR, be sure to consider the
following scenarios:
- What should the RACECAR do if it sees two traffic lights, one at the current intersection
and the other at the intersection behind it?
- What should be the constraint for adding the instructions to the queue? Traffic light position,
traffic light area, or both?
- How often should the instruction-adding function calls be? Once, twice, or 60 times a second?


Environment: Test your code using the level "Neo Labs > Lab 3: Stoplight Challenge".
By default, the traffic lights should direct you in a counterclockwise circle around the course.
For testing purposes, you may change the color of the traffic light by first left-clicking to
select and then right clicking on the light to scroll through available colors.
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
# The smallest contour we will recognize as a valid contour (Adjust threshold!)
MIN_CONTOUR_AREA = 50


# TODO Part 1: Determine the HSV color threshold pairs for ORANGE, GREEN, RED, YELLOW, and PURPLE
# Colors, stored as a pair (hsv_min, hsv_max)
BLUE = ((90, 150, 100), (120, 255, 255), "BLUE")  # The HSV range for the color blue
GREEN = ((40,150,100), (70,255,255), "GREEN")  # The HSV range for the color green
RED = ((0,150,100), (10,255,255), "RED")  # The HSV range for the color red
ORANGE = ((10,150,100), (20,255,255), "ORANGE") # The HSV range for the color orange
YELLOW = ((20,150,100), (30,255,255), "YELLOW") # The HSV range for the color yellow
PURPLE = ((130,150,100), (160,255,255), "PURPLE") # The HSV range for the color purple

# >> Variables
global contour_center
global contour_area
global max_contourID
global max_contour
global stoplight_color
global dimension
global speed
global angle
contour_center = None  # The (pixel row, pixel column) of contour
contour_area = None  # The area of contour
max_contourID = None
max_contour = None
dimension = None
THRESHOLDS = [BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE] 
queue = [] # The queue of instructions
stoplight_color = "" # The current color of the stoplight

########################################################################################
# Functions
########################################################################################

# [FUNCTION] Finds contours in the current color image and uses them to update 
# contour_center and contour_area
def update_contour():
    global contour_center
    global contour_area
    global max_contourID
    global max_contour
    global stoplight_color
    global dimension

    image = rc.camera.get_color_image()
    stoplight = [None, 0, ""]
    dimension = image.shape

    if image is None:
        contour_center = None
        contour_area = None
    else:
        # TODO Part 2: Search for line colors, and update the global variables
        # contour_center and contour_area with the largest contour found
        
        hsv = cv.cvtColor(image, cv.COLOR_BGR2HSV)
        blueMask = cv.inRange(hsv, BLUE[0], BLUE[1])
        greenMask = cv.inRange(hsv, GREEN[0], GREEN[1])
        redMask = cv.inRange(hsv, RED[0], RED[1])
        orangeMask = cv.inRange(hsv, ORANGE[0], ORANGE[1])
        masks = {
            "BLUE": blueMask,
            "ORANGE": orangeMask,
            "GREEN": greenMask,
            "RED": redMask,
        }
        index = 0
        max_contour = [(0.0,""),(0.0, ""),(0.0, ""),(0.0, "")]
        big_contours = [(None), (None), (None), (None)]
        for color, mask in masks.items():
            contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
            if len(contours) <= 0: continue
            else: 
                max = cv.contourArea(contours[0])
                for contour in contours:
                    if(cv.contourArea(contour) >= max):
                        max = cv.contourArea(contour)
                        big_contours[index] = contour
                max_contour[index] = max,color
            index += 1
        full_max = max_contour[0][0]
        max_contourID = max_contour[0][1]
        biggest = big_contours[0]
        for i in range(4):
            if(full_max < max_contour[i][0]):
                full_max, max_contourID = max_contour[i]
                biggest = big_contours[i]
        stoplight_color = max_contourID
        if biggest is not None:
            contour_area = cv.contourArea(biggest)
            print(contour_area)
        contour_center = rc_utils.get_contour_center(biggest)
        cv.drawContours(hsv, biggest, -1, (0,255,0), 3)
        rc.display.show_color_image(orangeMask)
        
# [FUNCTION] The start function is run once every time the start button is pressed
def start():
    global queue
    global stoplight_color
    global contour_center
    global contour_area
    global max_contourID
    global max_contour
    global speed
    global angle
    # Set initial driving speed and angle
    rc.drive.set_speed_angle(0,0)

    # Set update_slow to refresh every half second
    rc.set_update_slow_time(0.5)
    # Print start message (You may edit this to be more informative!)
    print(
        ">> Lab 3 - Stoplight Challenge\n"
        "\n"
        "Controls:\n"
        "   A button = print current speed and angle\n"
        "   B button = print contour center and area"
    )

# [FUNCTION] After start() is run, this function is run once every frame (ideally at
# 60 frames per second or slower depending on processing speed) until the back button
# is pressed  
def update():
    global queue
    global stoplight_color
    global contour_center
    global contour_area
    global max_contourID
    global max_contour
    global speed
    global angle
    update_contour()
    #print(stoplight_color)
    # TODO Part 2: Complete the conditional tree with the given constraints.
    if stoplight_color == "BLUE" and contour_area > 20000:
        turnRight()
    elif stoplight_color == "GREEN" and contour_area > 20000:
        goStraight()
    elif stoplight_color == "RED":
        stopNow()
    elif stoplight_color == "ORANGE" and contour_area > 20000:
        turnLeft()
    # ... You may need more elif/else statements
    
    # TODO Part 3: Implement a way to execute instructions from the queue once they have been placed
    # by the traffic light detector logic (Hint: Lab 2)
    if len(queue) > 0:
        speed = queue[0][1]
        angle = queue[0][2]
        queue[0][0] -= rc.get_delta_time()
        if queue[0][0] <= 0:
            queue.pop(0)
    else:
        speed = 1
        if contour_center is not None:
            if contour_center[1] < dimension[1] // 2:
                angle =- 0.1
            elif contour_center[1] > dimension[1] // 2:
                angle = 0.1
            else:
                angle = 0
        else:
            angle = 0
    # Send speed and angle commands to the RACECAR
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

# [FUNCTION] Appends the correct instructions to make a 90 degree right turn to the queue
# TODO Part 4: Complete the rest of this function with the instructions to make a right turn

def turnRight():
    global queue
    if len(queue) == 0:
        queue.append([1.25, 1, 1])

# [FUNCTION] Appends the correct instructions to make a 90 degree left turn to the queue
# TODO Part 5: Complete the rest of this function with the instructions to make a left turn

def turnLeft():
    global queue
    if len(queue) == 0:
        queue.append([1.25, 1, -1])

# [FUNCTION] Appends the correct instructions to go straight through the intersectionto the queue
# TODO Part 6: Complete the rest of this function with the instructions to make a left turn

def goStraight():
    global queue
    if len(queue) == 0:
        queue.append([1.25, 1, 0])

# [FUNCTION] Clears the queue to stop all actions
def stopNow():
    global queue
    if len(queue) == 0:
        queue.append([2.75, 0, 0])
    
def update_slow():
    pass
########################################################################################
# DO NOT MODIFY: Register start and update and begin execution
########################################################################################

if __name__ == "__main__":
    rc.set_start_update(start, update, update_slow)
    rc.go()