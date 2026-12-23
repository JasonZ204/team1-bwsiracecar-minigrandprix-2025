# Team 1 (Line Leaders) - BWSI RACECAR Outreach 2025
 
My labs from the Beaver Works Summer Institute (BWSI) RACECAR Neo outreach program. They start with printing to the terminal and end with a car that drives a course on its own using a camera, LIDAR and AR tags.
 
## Final Mini Grand Prix: 1st place
 
| Result | Time |
| --- | --- |
| Fastest final time | **85.73 s** |
| Fastest overall time | **81.12 s** |
 
[Watch the event on YouTube](https://www.youtube.com/watch?v=XaliQEh2cRk&t=1456s)
 
Code: [`grand_prix.py`](grand_prix.py)
 
### How it works
 
The course is split into stages. The car reads **AR tags** to know which stage it is in, then picks a driving strategy and a top speed for that stage.
 
| AR tag seen | Behavior | Max speed |
| --- | --- | --- |
| None yet | Follow the blue line with a sideways offset | 0.6 |
| 1 or 2 | Follow the blue line | 0.6 |
| 3 | Follow the blue line at full speed | 1.0 |
| 4 | Multi-part final stage (below) | 0.08 to 0.47 |
 
**The final stage** is a small state machine:
 
1. **Follow the line** (red first, then blue) slowly, using a taller camera crop to see farther ahead.
2. **Center with LIDAR** when the line disappears, by comparing the distances to the front-left and front-right.
3. **Make a timed left turn** once the line reappears.
4. **Follow the line** again to the finish, at a higher speed.
 
### What made it fast
 
- **Speed set per stage.** The car runs at full speed where it can and slows down where it has to.
- **Proportional steering.** The steering angle scales with how far the line is from a target column in the image.
- **Tuned offsets.** Each section aims slightly off center by its own amount, which shapes the racing line.
- **Sensor fallback.** LIDAR takes over where the camera has no line to follow.
 
## Labs
 
### [Lab A: Printing Statements](lab_a.py)
An introduction to the `start()`, `update()` and `update_slow()` structure that every RACECAR program uses. It prints a welcome message and tracks elapsed time.
 
### [Lab B: Controller Input](lab_b.py)
Prints messages in response to button presses. It shows the difference between `was_pressed`, `was_released` and `is_down`.
 
### [Lab C: RACECAR Controller](lab_c.py)
Manual driving with the triggers for throttle and the left joystick for steering. The face buttons raise or lower the speed and turning angle.
 
### [Lab D: Driving in Shapes](lab_d.py)
Drives the Zigzag, Spiral, Hallway and Maze courses using a queue of timed `[time, speed, angle]` instructions. This is open-loop control: the car follows the script without sensing its surroundings.
 
### [Lab E: Stoplight Challenge](lab_e.py)
Uses HSV color masks and contours to find the largest traffic light. Blue turns right, orange turns left, green goes straight and red stops.
 
### [Lab F: Line Follower](lab_f.py)
Follows colored lines with a proportional controller, prioritizing red, then green, then blue. The triggers control speed while the code steers.
 
### [Lab G: Cone Parking](lab_g.py)
Finds an orange cone and parks in front of it, using the cone's size in the image to judge distance. A state machine switches between approach, reverse, stop and search.
 
### [Lab I: Grand Prix Iteration](lab_i.py)
An earlier version of the Grand Prix program, with AR tag stages and LIDAR wall following. It was refined into `grand_prix.py`.
 
## Tools and starter files
 
These support the labs and are largely program-provided.
 
| File | Purpose |
| --- | --- |
| [`template.py`](template.py) | Blank starting point for a new program |
| [`demo.py`](demo.py) | Checks that the setup works |
| [`hsv-p_tuner.py`](hsv-p_tuner.py) | Live tuning of color thresholds and steering gains |
| [`dashboard.py`](dashboard.py), [`dashboard.html`](dashboard.html) | Browser dashboard for sensors and controls |
| [`test_core.py`](test_core.py) | Manual test of core library features |
| [`test_sensors.py`](test_sensors.py) | Pass/fail checks for sensors and actuators |
| [`test_async_core_real.ipynb`](test_async_core_real.ipynb) | Notebook test for the physical car |
 
## Try It
 
This code needs the BWSI `racecar_core` and `racecar_utils` libraries, so run it from inside the `labs` folder of your racecar folder:
 
```
git clone https://github.com/JasonZ204/team1-bwsiracecar-outreach-2025
cd team1-bwsiracecar-outreach-2025
 
racecar sim grand_prix.py
```
 
## Credits
 
Built with Allen Sunil, Ashwin Suresh and Mia Dimitroski at BWSI 2025.
 
Thanks to all of the BWSI staff, instructors Paul Thai, Chris Lai, Chris Watson, Koneshka and Ali Qattan, and the TAs for making everything happen.
 
## License
 
This project is licensed under [MIT License](LICENSE).
