import time
import sys
import xml.dom.minidom
from Globals import WAYPOINTS, STATUS, CONFIG

from Navigate import Navigator



running = True
trkpts = None
trknum = 0
maxSpeed = 0


def update(varName, value):
    global trkpts
    global trknum
    global running
    global maxSpeed
    try:
        state = trkpts[trknum]
        trknum += 1
        if state:
            # update STATUS
            lat = state.getAttribute('lat')
            lon = state.getAttribute('lon')
            course = state.getElementsByTagName('course')[0].firstChild.nodeValue
            speed = float(state.getElementsByTagName('speed')[0].firstChild.nodeValue)
            if speed > maxSpeed:
                maxSpeed = speed
            
            STATUS['gpslat'] = float(lat)
            STATUS['gpslong'] = float(lon)
            STATUS['boatheading'] = float(course)
            STATUS['gpsheading'] = float(course)
            STATUS['boatspeed'] = speed
            STATUS['gpsspeed'] = speed

        else:
            running = False
            quit()
        return
    except Exception as e:
        print("testNavigator Exception", e)
        running = False
        print("Max speed", maxSpeed)
        STATUS['shutdown'] = True
        quit()

gpxFile = "comm2.gpx"

dom = xml.dom.minidom.parse(gpxFile)

trkpts = (dom.getElementsByTagName('trkpt'))

STATUS['gpsquality'] = "1"
STATUS['navigating'] = True
STATUS['navRoute'] = "BC1"
STATUS['navLeg'] = 0
STATUS["navWpt"] = "SA7"
STATUS['winddirection'] = 180
CONFIG['markDelta'] = .016
CONFIG['navSleepTime'] = .01

CONFIG['markDelta'] = .012
CONFIG['markRoundingPause'] = 5
STATUS['navLeg'] = 0
STATUS['navWpt'] = 'SA7'




navigator = Navigator("lS5.gpx", update)
navigator.start()

while running:
    pass
    
STATUS['shutdown'] = True
    

