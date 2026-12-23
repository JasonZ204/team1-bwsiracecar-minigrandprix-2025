import sys
import cv2 as cv
import numpy as np
sys.path.insert(1, "../../library")
import racecar_core
import racecar_utils as rc_utils









#######################################################################################
# Global variables
########################################################################################

rc = racecar_core.create_racecar()
MIN_CONTOUR_AREA = 70
CROP_FLOOR = ((420, 0), (rc.camera.get_height(), rc.camera.get_width()))
CROP_FLOOR2 = ((320, 50), (rc.camera.get_height(), rc.camera.get_width()))
CROP_FLOOR3 = ((360, 0), (rc.camera.get_height(), rc.camera.get_width()))

# Colors, stored as a pair (hsv_min, hsv_max)
BLUE = ((95, 200, 200), (120, 255, 255),"BLUE")
GREEN = ((30,200,200),(80,255,255),"GREEN")
ORANGE = ((10,200,200),(20,255,255),"ORANGE")
RED = ((160,200,200),(10,255,255),"RED")
ALL = ((0,0,0),(179,255,255),"ALL")


# >> Variables
speed = 0.0                 # The current speed of the car
angle = 0.0                 # The current angle of the car's wheels
contour_center = None       # The (pixel row, pixel column) of contour
contour_area = 0            # The area of contour
arID=None
currentColor=None
front=None
frontLeft=None
frontRight=None
back=None
count5=0
count=0
que=[]

def start():
    global speed
    global angle

    speed = 0
    angle = 0
    rc.drive.set_speed_angle(speed, angle)
    rc.set_update_slow_time(1)

  
def update_contourVar(color_list):
    global contour_center
    global contour_area
    image = rc.camera.get_color_image()
    if image is None:
        contour_center = None
        contour_area = 0
    else:
        image = rc_utils.crop(image, CROP_FLOOR[0], CROP_FLOOR[1])
        for color in color_list: #goes through every color in color priority
            cur_contour=rc_utils.find_contours(image,color[0],color[1])
            biggest_one=rc_utils.get_largest_contour(cur_contour,MIN_CONTOUR_AREA) 

            if biggest_one is not None:
                contour_center=rc_utils.get_contour_center(biggest_one)
                contour_area=rc_utils.get_contour_area(biggest_one)
                #cv.drawContours(image,biggest_one,-1,(255,0,255),5)
                #rc_utils.draw_circle(image,contour_center)
                #print(color)
                break
            else:
                contour_center=None
                contour_area=None
        #rc.display.show_color_image(image)

def update_contourVarTall(color_list):
    global contour_center
    global contour_area
    image = rc.camera.get_color_image()
    if image is None:
        contour_center = None
        contour_area = 0
    else:
        image = rc_utils.crop(image, CROP_FLOOR2[0], CROP_FLOOR2[1])
        for color in color_list: #goes through every color in color priority
            cur_contour=rc_utils.find_contours(image,color[0],color[1])
            biggest_one=rc_utils.get_largest_contour(cur_contour,MIN_CONTOUR_AREA) 

            if biggest_one is not None:
                contour_center=rc_utils.get_contour_center(biggest_one)
                contour_area=rc_utils.get_contour_area(biggest_one)
                #cv.drawContours(image,biggest_one,-1,(255,0,255),5)
                #rc_utils.draw_circle(image,contour_center)
                #print(color)
                break
            else:
                contour_center=None
                contour_area=None
        #rc.display.show_color_image(image)

def update_contourVarWide(color_list):
    global contour_center
    global contour_area
    image = rc.camera.get_color_image()
    if image is None:
        contour_center = None
        contour_area = 0
    else:
        image = rc_utils.crop(image, CROP_FLOOR3[0], CROP_FLOOR3[1])
        for color in color_list: #goes through every color in color priority
            cur_contour=rc_utils.find_contours(image,color[0],color[1])
            biggest_one=rc_utils.get_largest_contour(cur_contour,MIN_CONTOUR_AREA) 

            if biggest_one is not None:
                contour_center=rc_utils.get_contour_center(biggest_one)
                contour_area=rc_utils.get_contour_area(biggest_one)
                #cv.drawContours(image,biggest_one,-1,(255,0,255),5)
                #rc_utils.draw_circle(image,contour_center)
                #print(color)
                break
            else:
                contour_center=None
                contour_area=None
        #rc.display.show_color_image(image)


def checkMarkerColor():
    global speed
    global angle
    global arID
    global currentColor
    image = rc.camera.get_color_image()
    image = rc_utils.crop(image, (0,50),(rc.camera.get_height()-300, rc.camera.get_width()-50) )
    markers = rc_utils.get_ar_markers(image) # Markers object contains ID, corners, color, and color area params

    if markers is not None:
        for marker in markers:
            marker.detect_colors(image, [BLUE, RED, GREEN, ORANGE,ALL])
            arID=marker.get_id()
            #print(f"AR FOUND: {arID}, COLOR: {marker.get_color()}")
            if marker.get_color()=="RED":
                currentColor="RED"
            elif marker.get_color()=="BLUE":
                currentColor="BLUE"
                print("HOW DID THIS SEE BLUE")
            elif marker.get_color()=="ORANGE":
                currentColor="ORANGE"
    else:
        currentColor=None
    # Draw AR Markers
    #rc_utils.draw_ar_markers(image, markers)
    #rc.display.show_color_image(image)






def colorCrossroads():
    global angle
    global speed
    global que
    update_contourVar([BLUE])
    if contour_center is not None:
        setpoint=rc.camera.get_width()//2-55   #end location we want
        error=setpoint-contour_center[1]    #how far we off we are
        kp=-0.003125                        #weight for error
        angle=kp*error                      #how much to turn to compensate
        angle=rc_utils.clamp(angle,-1,1)
    #rt = rc.controller.get_trigger(rc.controller.Trigger.RIGHT)
    #lt = rc.controller.get_trigger(rc.controller.Trigger.LEFT)
    speed = 1
    rc.drive.set_speed_angle(speed, angle)


def stage5():
    global count5
    update_contourVarTall([RED,BLUE])
    speed=1
    if count5==0:
        if contour_center is not None:
            setpoint=rc.camera.get_width()//2-40  #end location we want
            error=setpoint-contour_center[1]    #how far we off we are
            kp=-0.063125                        #weight for error
            angle=kp*error                      #how much to turn to compensate
            angle=rc_utils.clamp(angle,-0.1,1)
        else:
            angle=0
            count5=1
    elif count5==1:
        lidar()
        if contour_center is not None:
            count5=2
            angle=0
            turnLeft()
        elif frontRight<(frontRight+frontLeft)//2:
            error=(frontRight+frontLeft)//2-frontRight    #how far we off we are
            kp=-0.003125                        #weight for error
            angle=kp*error                      #how much to turn to compensate
            angle=rc_utils.clamp(angle,-1,1)
        elif frontLeft<(frontRight+frontLeft)//2:
            error=(frontRight+frontLeft)//2-frontLeft    #how far we off we are
            kp=0.003125                        #weight for error
            angle=kp*error                      #how much to turn to compensate
            angle=rc_utils.clamp(angle,-1,1)
        else:
            angle=0
    elif count5==2:
        if len(que)>0: #if que has instructions, run them
            speed = que[0][1]
            angle = que[0][2]
            que[0][0]-=rc.get_delta_time()
            if(que[0][0]<=0):
                que.pop(0)
        else:
            if contour_center is not None:
                setpoint=rc.camera.get_width()//2+10  #end location we want
                error=setpoint-contour_center[1]    #how far we off we are
                kp=-0.006125                        #weight for error
                angle=kp*error                      #how much to turn to compensate
                angle=rc_utils.clamp(angle,-1,1)
                print(f"Angle: {angle}")
            else:
                angle=0
    #print(f"Count{count5}")
    rc.drive.set_speed_angle(speed, angle)

def blueLine():
    global angle
    global speed
    update_contourVar([BLUE])
    if contour_center is not None:
        setpoint=rc.camera.get_width()//2-60   #end location we want
        error=setpoint-contour_center[1]  #how far we off we are
        kp=-0.004                        #weight for error
        angle=kp*error                      #how much to turn to compensate
        angle=rc_utils.clamp(angle,-1,1)

    speed = 1
    rc.drive.set_speed_angle(speed, angle)



def update():
    global arID
    global count
    checkMarkerColor()
    if arID==None:
        rc.drive.set_max_speed(0.6)
        colorCrossroads()
    elif arID==1:
        rc.drive.set_max_speed(0.6)
        blueLine()
    elif arID==2:
        rc.drive.set_max_speed(0.6)
        blueLine()
    elif arID==3:
        rc.drive.set_max_speed(1)
        blueLine()
    elif arID==4:
        if count5==0:
            rc.drive.set_max_speed(0.08)
            if count<30:
                stage5()
        elif count5==1:
            count+=1
            if count<30:
                stage5()
            if count>30:
                rc.drive.set_max_speed(0.26)
                stage5()
        elif count5==2:
            rc.drive.set_max_speed(0.47)
            stage5()
        


    
    
def turnLeft():
    global que
    que.clear()
    que.append([0.2,0,0])
    que.append([1.2,0.7,-0.6])








# [FUNCTION] update_slow()
def update_slow():
    global arID

        
    
    


def lidar():
    global front
    global back
    global frontRight
    global frontLeft
    scan=rc.lidar.get_samples()
    back=scan[rc.lidar.get_num_samples()//2]
    front=scan[0]
    frontRight=scan[rc.lidar.get_num_samples()//7]
    frontLeft=scan[(rc.lidar.get_num_samples()//7)*6]







def clamp(value:float, min:float, max:float) ->float: #keeps values in range
    if value<min:
        return min
    elif value>max:
        return max
    else:
        return value






#scales range to fit new range values
#if given old range from [-1,1] and puts to [-100,100], then inputs will be x100
def ramap_range(val:float, old_min:float, old_max:float, new_min:float, new_max:float)-> float:
    old_range=old_max-old_min
    new_range=new_max-new_min
    return new_range*(float*(val-old_min)/float(old_range))+new_min








########################################################################################
# DO NOT MODIFY: Register start and update and begin execution
########################################################################################

if __name__ == "__main__":
    rc.set_start_update(start, update, update_slow)
    rc.go()