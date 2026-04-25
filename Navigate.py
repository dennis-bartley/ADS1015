#
# Navigate a route
#

from Globals import STATUS, ROUTES, WAYPOINTS, NAVDATA, LEGDATA, CONFIG
import time
import threading
import math
import logging
import sys
import traceback

from GeoPoint import GeoPoint
from Utils import hoursToMinSec, resetHeadingData, angleFromHeading, toNextWaypoint

logger = logging.getLogger(__name__)

def setRangeBearing(wpt):
    wptLatLong = WAYPOINTS[wpt]
    toPt = GeoPoint(wptLatLong[0], wptLatLong[1])
    fromPt = GeoPoint(STATUS['gpslat'], STATUS['gpslong'])
    (aRange, bearing) = fromPt.rangeBearingToPoint(toPt)
    ## currentLatLong = Globals.STATUS.?
    STATUS['gpsbearingtomark'] = bearing
    STATUS['gpsdistancetomark'] = aRange
    return (aRange, bearing)


def nextLeg(leg):
    waypoints = ROUTES[STATUS['navRoute']][1]
    if leg >= len(waypoints):
        # we're done
        STATUS['navigating'] = False 
        logger.info("Finished route %s" % STATUS['navRoute'])
    else:
        wpt = waypoints[leg]
        STATUS['navLeg'] = leg
        STATUS['navWpt'] = wpt
        setRangeBearing(wpt)
        logger.info("To next leg %s" % wpt)
    
    
class Navigation():
    
    def __init__(self, httpRequestHandler):
        self.requestHandler = httpRequestHandler
        
        #Buttons.register("Black 2", self.buttonPressed)
        
        try:
            file = open("navigate.html")
            self.displayFile = file.read()
            file.close()
        except:
            self.displayFile = "<br>Welcome to PlanxtyPI 3<b/>"
            
    def displayNavigation(self, parms):
        return self.displayFile
    
    def startNavigation(self, form):
        print("*** startNavigation")
        routeName = STATUS['navRoute']
        STATUS['navRoute'] = routeName
        STATUS['navLeg'] = 0
        route = ROUTES[routeName][1]
        STATUS['navWpt'] = route[0]
        STATUS['navigating'] = True
        return "displayStatus"
    
# The navigator keeps trock of status over time...
# Boatspeed, headings, laylines?
#
class Navigator(threading.Thread):
               
    def __init__(self, name, update):
        threading.Thread.__init__(self)
        self.name = name
        if update:
            self.updater = update
        else:
            self.updater = self.updateData
        

        

        
    def updateData(self, dataName, value):
        time.sleep(CONFIG['navSleepTime'])

        # calculate heading data, min, mean, max for upwind/downwind on port or starboard
        # for now we'll use GPS heading
        data = NAVDATA[dataName][0]
        if value > data['max']:
            data['max'] = value
        if value < data['min'] :
            data['min'] = value
        means = NAVDATA[dataName][1]
        means.add(value)
        #data['mean'] = means.mean()
        
        
        
    def run(self):
        iteration = 0
        while not STATUS['shutdown']:
            try:
                self.updater("speed", STATUS['gpsspeed'])
                    
                # calculate heading data, min, mean, max for upwind/downwind on port or starboard
                # for now we'll use GPS data
                # every 2 seconds
                if (iteration % 2 == 0):
                    # Usw whch way we're heeling to determine which tack we're on
                    heading = STATUS['boatheading']
                    if CONFIG['usegpsheading']:
                        heading = STATUS['gpsheading']
                        # if we don't have a heading from GPS yet, us compass
                        if heading == 999:
                            heading = STATUS['boatheading']
                            
                    heading = STATUS['boatheading']
                     
                    if STATUS['heelangle'] <= 0:
                        self.updateData('stbdUpwind', heading)
                    else:
                        self.updateData('portUpwind', heading)
                    
                    # in prestartm update time to boat, time to pin
                    if STATUS['countdowntimer'] > 0:
                        (lat, lon) = STATUS['boat']
                        if lat != 0:
                            speed = STATUS['gpsspeed']
                            fromPt = GeoPoint(STATUS['gpslat'], STATUS['gpslong'])
                            toPt = GeoPoint(lat, lon)       
                            (aRange, bearing) = fromPt.rangeBearingToPoint(toPt)
                            timex = 999.0 if speed == 0.0 else aRange / speed
                            STATUS['timetoboat'] = hoursToMinSec(timex)
                            
                            (lat, lon) = STATUS('pin')
                            toPt = GeoPoint(lat, lon)
                            (aRange, bearing) = fromPt.reangeBearingToPoint(toPt)
                            timex = 999.0 if speed < 0.01 else aRange / speed
                            STATUS['timetopin'] = hoursToMinSec(timex)
                            
                        
                            # compute range and bearing to boat.
                        
                    
                # UDATE RANGE AND BEARING TO THE MARK
                # EVERY 5 SECONDS    
                if (iteration % 2) == 0:
                    if STATUS['navigating']:
                        (aRange, bearing) = setRangeBearing(STATUS['navWpt'])
                        # logger.(debug"Navagate %s range %5.4f bearing %5.4f" % 
                        #             (STATUS['navWpt'], aRange, bearing))
                        #print('range to %s %f %d degrees %s %s' % (STATUS['navWpt'], aRange, bearing, STATUS['gpslat'], STATUS['gpslong']))
                        if aRange < float(CONFIG['markDelta']):
                            # switch to the next waypoint
                            toNextWaypoint()
                            
                            # wait while we round the mark before clearing the heading data
                            time.sleep(CONFIG['markRoundingPause'])
                            resetHeadingData()
                            
    
                            
                        else:
                            # compute distance and time to mark
                            speed = STATUS['gpsspeed']
                            if NAVDATA['stbdUpwind'][0]['min'] != 999:
                                theta = angleFromHeading(NAVDATA['stbdUpwind'][0]['mean'], STATUS['gpsheading'])
                                distanceToLayline = math.sin(theta) * aRange
                                try:
                                    timeToLayline = 999.0 if speed < .01 else distanceToLayline / speed
                                except Exception as e:
                                    logger.err("Navigate error 1:%s speed=%s" % (e, speed) )
                                    timeToLatline = 999.0
                                STATUS['navstbdlaylinedistance'] = distanceToLayline
                                STATUS['navstbdlaylinetime'] = hoursToMinSec(timeToLayline)
                                
                            if NAVDATA['portUpwind'][0]['min'] != 999:
                                theta = NAVDATA['portUpwind'][0]['mean'] - STATUS['gpsheading']
                                distanceToLayline = math.sin(theta) * aRange
                                timeToLayline = 999.0 if speed < .01 else distanceToLayline / speed
                                STATUS['navportlaylinedistance'] = distanceToLayline
                                STATUS['navportlaylinetime'] = hoursToMinSec(timeToLayline)
                    
                    # calculate VMG & VMC
                    STATUS['vmc'] = STATUS['boatspeed'] * math.cos(STATUS['boatheading'] - STATUS['gpsbearingtomark'])
                    if STATUS['winddir'] > -1 :
                        STATUS['vmg'] = STATUS['boatspeed'] * math.cos(STATUS['boatheading'] - STATUS['winddir'])        
                            
                iteration += 1
                
            except KeyboardInterrupt:
                print("Caught CTL-C")
                quit()
            
                
            except Exception as e:
                print("Navigate Exception", e)
                logger.error("Navigate error %s" % e)
                exc_type, exc_value, exc_traceback = sys.exc_info()
                stack = traceback.format_tb(exc_traceback, limit=None)
                for entry in stack:
                    logger.error(entry)
                        