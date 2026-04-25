import threading
import traceback
import math
import logging

import Globals
import GeoPoint
from NMEAParser import parseSentence
from Utils import setDateTime
import UltimateGPS
import LG290P

METERS_TO_FEET = 3.28084



logger = logging.getLogger(__name__)

def latToDecimal(astr):
    hours = astr[:2]
    minutes = astr[2:]
    return float(hours) + float(minutes)/60.0

def longToDecimal(astr):
    hours = astr[:3]
    minutes = astr[3:]
    return float(hours) + float(minutes)/60.0

# Given a lat or long in decimal, return Hours and minutes
def decimalToHHMM(x):
    hours = math.floor(x)
    minutes = (x-hours) * 60.0
    return (hours, minutes)
        
class GPSX(threading.Thread):
    
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        self.processType = {"$GPGLL": self.currentPosition,
                            "$GNGLL": self.currentPosition,
                            "$GPRMC": self.basicData,
                            "$GNRMC": self.basicData,
                            "$GPRMB": self.waypointData,
                            "$GPBOD": self.bearingToDest,
                            "$GPGGA": self.essentialFix,
                            "$GNGGA": self.essentialFix,
                            "$GPBWC": self.bearingToDest,
                            }
        
        print ("Initializing GPS")
        gpsDriverName = Globals.CONFIG["GPSDriver"]
        
        # for now, we'll assume it's the Sparkfun LG290P
        # a factory for this might be better... 
        if gpsDriverName == "LG290P":
            self.gpsDriver = LG290P.driver()
            self.port = True
        else:
            self.gpsDriver = UltimateGPS.driver()
            self.port = True

    def run(self):
        while not Globals.STATUS['shutdown']:
            try:
                sen = None
                sentence = self.readGPS()
                if sentence:
                    sen = parseSentence(sentence)
                
                sentenceType = None
                if sen:
                    sentenceType = sen['type']
                    try:
                        self.processType[sentenceType](sen)
                    except Exception as e:
                        #print("Caught", e)
                        pass
                else:
                    print("parse failure", sentence)
                    pass
            except Exception as e:
                logger.error("GPSX error %s" % e)
                
            
            # Add the sentence to any observers
            #for deque in Globals.GPSOUTPUT:
            #    deque.append(sentence)
            
    def readGPS(self):
        while not Globals.STATUS['shutdown']:
            sentence = None
            if self.port:
                try:
                    try:
                        sentence = self.gpsDriver.readline()

                    except Exception as e:
                        print("GPSX caught", e)
                except Exception as e:
                    print ("GPSX 2 caught", e.message)
                    logger.error("read GPS Caught exception: %s" % e)
        
                return sentence
    
    def currentPosition(self, adict):
        try:
            if len(adict['lat']) > 0:
                lat = latToDecimal(adict["lat"])
                lng = -longToDecimal(adict["long"])
                  
                # Update the current position
                # should probably lock access to the STATUS dictionary
                #
                Globals.STATUS['gpslat'] = lat
                Globals.STATUS['gpslong'] = lng
                #print "Current Position", "Lat", lat, "long ", long

                
                # Update the GPS Info
                # Calculate the range and bearing to the next waypoint
                #
                dest = Globals.STATUS["gpsdestination"]
                if dest:
                    fromWpt = GeoPoint(Globals.STATUS['gpsLat'], Globals.STATUS['gpslong'])
                    wpt = Globals.WAYPOINTS[dest]
                    toWpt = GeoPoint(wpt[0], wpt[1])
                    distance, bearing = fromWpt.rangeBearingToPoint(toWpt)
                    
                    Globals.STATUS['gpsdistancetomark'] = round(distance,3)
                    Globals.STATUS['gpsbearingtomark'] = round(bearing,1)
                    
                    if (distance < Globals.STATUS['gpsdelta']):
                        self.switchToNextWaypoint()
                    
                
        except Exception as e:
            print ("Exception caught while processing a GPGLL sentence: ", e)
            traceback.print_exc()
            
    def GMTtoLocal(self, gmt):
        gmtOffset = Globals.CONFIG["TimeZone"] * 10000
        time = round(float(gmt) + gmtOffset, 2)
        if time < 0:
            time = time + 240000.0
        return str(time)
        
        
    def basicData(self, adict):
        latx = adict['lat']
        if Globals.STATUS['gpsquality'] == '0':
            print(adict)
        try:
            foo = float(adict['lat'])
        except Exception as e:
            logger.warning("Can't conver lat %s value: %s" % (e, adict['lat']))
            return
        
        try:
            bar = float(adict['long'])
        except Exception as e:
            logger.warning("Can't convert long %s value %s" % (e, adict['long']))
            return
        
        atime = adict["time"]
        try:
            foo = float(atime)
            Globals.STATUS["gpstime"] = self.GMTtoLocal(atime)
            Globals.STATUS["gpstimeutc"] = adict['time']
            Globals.STATUS['gpsdate'] = adict['date']
        except Exception as e:
            logger.warn("Invalid time %s %s " % (e, atime))
            return
        
        try:
            lat = latToDecimal(adict['lat'])
            lng = -longToDecimal(adict['long'])

            
            if Globals.STATUS['gpsFirstFix']:
                Globals.STATUS["gpslat"] = lat
                Globals.STATUS["gpslong"] = lng
                Globals.STATUS['gpsFirstFix'] = False
                logger.info('GPS first fix')
                
                # automatically set the date/time
                setDateTime( Globals.STATUS['gpsdate'], Globals.STATUS['gpstime'])
                
            else:    
                # Make sure the new location is reasonable                
                newLoc = GeoPoint.GeoPoint(lat, lng)
                current = GeoPoint.GeoPoint(Globals.STATUS['gpslat'], Globals.STATUS['gpslong'])
                (aRange, bearing) = current.rangeBearingToPoint(newLoc)
                if aRange < .1:
                    Globals.STATUS["gpslat"] = lat
                    Globals.STATUS["gpslong"] = lng
                else:
                    logger.warning("GPS possible invalid lat/lon ignored %s %f new (%f, %f) last (%f, %f) "
                                   % (adict['type'], aRange, lat, lng, Globals.STATUS['gpsLat'], Globals.STATUS['gpsLong']))       
            self.updateWaypointInfo(lat, lng)
        except Exception as e:
            logger.warn("Invalid lat/lon data %s %s" % (e, adict))    
            return
        
        try:
            speed = float(adict["speed"])
            Globals.STATUS["gpsspeed"] = speed
            Globals.STATUS['boatspeed'] = speed
        except Exception as e:
            logger.warning("Invalid speed: %s %s %s" % (e, adict['type'], adict['spped'] ))
            return

        try:
            headingTrue = adict['headingtrue']
            variation = adict['magvariation']
            Globals.STATUS['gpsTrue'] = headingTrue
            heading = headingTrue
            '''
            if len(heading) > 0:
                if len(variation) > 0:
                    headingMag = heading - float(variation)
                    Globals.STATUS['gpsMag'] = headingMag
                if Globals.CONFIG['headingTrue']:
                    Globals.STATUS["gpsheading"] = float(heading)
            
                else:
                    Globals.STATUS['gpsheading'] = \
                        fixHeading(float(heading) + \
                                   float(Globals.CONFIG['magDeclination']))
            '''
            Globals.STATUS['gpsMag'] = heading
            Globals.STATUS["gpsheading"] = float(heading)
            
        except Exception as e:
            logger.warn("invalid heading data: %s %s" % (e, adict))
            return
                                    
    def waypointData(self, adict):
        Globals.STATUS["gpsdistancetomark"] = round(float(adict["range"]),3)
        Globals.STATUS["gpsbearingtomark"] = round(float(adict["bearing"]),3)
        
    def bearingToDest(self, adict):
        if (Globals.CONFIG['bearingsTrue']):
            Globals.STATUS["gpsbearingtomark"] = float(adict["bearingtrue"])
        else:
            Globals.STATUS["gpsbearingtomark"] = float(adict["bearingmag"])
        Globals.STATUS['gpsdistancetomark'] = float(adict["distance"])
        
    def essentialFix(self, adict):
        quality = adict['GPSQuality']
        if quality in ["1", "2"]:
            Globals.STATUS["gpsquality"] = quality
        else:
            Globals.STATUS['gpsquality'] = 0
           
        try:
            alt = float(adict['altitude'])
            Globals.STATUS["gpsaltitude"] = alt * METERS_TO_FEET
        except Exception as e:
            logger.warning("Bad altitude %s %s" % (e, adict) )
            return
            
        try:
            satelites = int(adict['satelites'])
            Globals.STATUS['gpssatelites'] = satelites
        except Exception as e:
            logger.warning("invalid satelites %s %s" %(e,adict))
            return
        
        try:
            hdop = float(adict['hdop'])
            Globals.STATUS['gpshdop'] = hdop
        except Exception as e:
            logger.warning("invalid hdop %s %s" % (e, adict))
            return 

    def updateWaypointInfo(self, fromLat, fromLong):
        waypoint = Globals.STATUS["waypoint"]
        #print "Waypoint=", waypoint
        if (waypoint != ""):
            try:
                waypointLocation = Globals.WAYPOINTS[waypoint]
                fromLoc = GeoPoint.GeoPoint(fromLat, fromLong)
                toLoc =   GeoPoint.GeoPoint(waypointLocation[0], waypointLocation[1])
                (distance, bearing) = fromLoc.rangeBearingToPoint(toLoc)
            
                Globals.STATUS["gpsbearingtomark"] = round(bearing, 1)
                Globals.STATUS["gpsdistancetomark"] = round(distance, 3)
                
                heading = Globals.STATUS["gpsheading"]
                speed = Globals.STATUS["gpsspeed"]
                headingDiff = bearing - heading
                vmg = speed * math.cos(math.radians(headingDiff))
                Globals.STATUS["vmg"] = vmg
                
                if (distance < Globals.STATUS['gpsdelta']):
                    # If we're close, switch to the next waypoint along the route
                    self.toNextWaypointInRoute()
                else:
                    pass
                 
            except Exception as e:
                # The waypoint probably doesn't exist'
                print ("Exception", e.message)
                traceback.print_exc()
            
    def toNextWaypointInRoute(self):
        routeName = Globals.STATUS['navRoute']
        if routeName:
            if routeName in Globals.ROUTES.keys():
                leg = Globals.STATUS["navLeg"]
                route = Globals.ROUTES[routeName]
                waypoints = route[1]
                leg += 1
                if leg < len(waypoints):
                    # set the next waypoint
                    nextWaypoint = waypoints[leg]
                    Globals.STATUS["waypoint"] = nextWaypoint
                    Globals.STATUS['navleg'] = leg
                    print ("Switching to waypoint %s" % nextWaypoint)
                
                else:
                    # finished the route
                    print("Finished route:", routeName)
                    Globals.STATUS['navRoute'] = None
        