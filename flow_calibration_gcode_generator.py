#!/bin/python3
import yaml
import sys

config = {}

with open(sys.argv[1]) as file:
    config = yaml.safe_load(file)

# nozzle_diameter in mm, default 1
n_d  = config['n_d']
# extrusion rate in mm/s, default 5 (300mm/min)
e_r = config['e_r']
# layer height as percent of n_d 
l_h_p = config['l_h_p']
# travel height in mm
t_h = config['t_h']
# travel rate in mm/s default 1000mm/min = 16.7mm/s
t_r = config['t_r']
# line size
l_l = config['l_l']
# horizontal line gap size
hgap = config['hgap']
# vertical line gap size
vgap = config['vgap']
# columns 
c = config['c']
# rows
r = config['r']
# wait duration in seconds
wait = config['wait']

calibration_gcode = ""
l_h = n_d *(l_h_p/100) 

starting_code = "" \
"G28 ; home all axes\n" \
"G1 Z110 F5000 ; lift nozzle\n" \
"G21 ; set units to millimeters\n" \
"G90 ; use absolute coordinates\n" \
"M82 ; use absolute distances for extrusion\n" \
"G92 E0 ; reset extrusion distance\n"

end_code = "G92 E0 ; reset extrusion distance\n" \
"G1 Z110; \n" \
"G1 X0 Y0; home x and y \n"

start_extrusion = "M62 P0; stop extrusion;\nG4 P0.1;\n" 

stop_extrusion = "M63 P0; stop extrusion;\nG4 P0.1;\n" 


# travels to x,y,z at travel height
def travel(x,y,z):
    cmd = f"G1 F{t_r*60}; set to travel speed\n" \
    f"G1 Z{t_h} F{t_r*60}; go to travel height\n"\
    f"G1 X{x} Y{y} F{t_r*60}; go to target x y\n"\
    f"G1 Z{z} F{t_r*60}; drop to target z\n"
    return cmd

# draws line at centered at x,y of length 20mm long y axis with feedrate e_rate
def draw_line(x,y,z):
    cmd1 = travel(x,y+l_l/2,z)
    cmd2 = f"G1 F{e_r*60}; set speed\n"\
    + start_extrusion +\
    f"G1 X{x} Y{y-l_l/2} Z{z}; go till the end\n"\
    + stop_extrusion
    return cmd1+cmd2

x_1 = 160
y_1 = 32.5

calibration_gcode = starting_code 
for j in range(0,r):
    for i in range(0,c):
        calibration_gcode+= draw_line(x_1-(i*hgap),y_1+(j*(l_l + vgap)),l_h) + "\n"
        calibration_gcode+= f"G4 P{wait}; Dwell for 5s in between\n"
calibration_gcode+= end_code

with open("flow_calibration.nc","w",encoding="UTF-8") as gcode:
    gcode.write(calibration_gcode)

