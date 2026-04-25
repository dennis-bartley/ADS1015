# A count down timer/clock
#
from Globals import STATUS, MagtagCfg, NAVDATA
import time
import threading
import Utils
import statistics
import logging
import sys
import traceback

logger = logging.getLogger(__name__)


def rangeBearing():
    try:
        result= "Range/Bearing to %s|%5.2f nm|%3.0f deg  %s Q" \
            %( STATUS['waypoint'],
               STATUS['gpsdistancetomark'],
               STATUS['gpsbearingtomark'], STATUS['gpsquality'])
        return result
    except:
        print("*** waypoint: ", STATUS['waypoint'])
        print("*** distance: ", STATUS["gpsdistancetomark"])
        print("*** bearing: ", STATUS["gpsbearingtomark"])
        return("ooops|zzz|zzz")
    
                                    
            
def latLon():
    # we know we're in western hemisphere, so chop of the - on longitude
    return "Latitude/Longitude|%s lat|%s lon" \
            %(Utils.fromLocation(STATUS['gpslat'], 2), 
              Utils.fromLocation(abs(STATUS['gpslong']), 2))
            
def timeToMark():
    distance = STATUS['gpsdistancetomark']
    speed = STATUS['gpsspeed']
    timeToMark = 999 if speed < .01 else distance / speed
    aTime = Utils.hoursToMinSec(timeToMark)
    return "time/distance to %s|%s|%sn %sk" \
        % (STATUS['waypoint'], aTime, round(distance, 1), round(speed,1))
        

def scrunch(value):
    if value >= 10:
        return ("%2.0f" % value)
    if value >= 1:
        return ("%2.1f" % value)
    return ("%0.2f" % value)[1:]
            
def laylines():
    
    return "Distance/Time to laylines|S%s %s|P%s %s" \
            %(scrunch(STATUS['navstbdlaylinedistance']), STATUS['navstbdlaylinetime'], \
              scrunch(STATUS['navportlaylinedistance']), STATUS['navportlaylinetime'])
            
def speedHeading():
    return "GPS Speed/Heading time|%5.2f kts|%3.0f d %6.0f|alert" \
            %(STATUS['gpsspeed'], STATUS['gpsheading'], float(STATUS['gpstime']))
            
def compassHeel():
    return "Compass/heel/pitch|%3.0f deg|%2dH %2dP" \
            %(STATUS["boatheading"], 
              int(STATUS["heelangle"]), 
              int(STATUS['pitch']))
            
def headings():
    tack = "stbd"
    if STATUS['heelangle'] > 0:
        tack = "port"
        
    return(" tack(%s) now    mode|stbd %3.0f %3.0f|port %3.0f %3.0f" \
           %(tack, STATUS["boatheading"], NAVDATA['stbdUpwind'][1].mode(),
             STATUS["boatheading"], NAVDATA['portUpwind'][1].mode()))
                              
def anemometer():
    return ("bat %2.0f      Angle Speed|App  %3.0f %3.1f|True %3.0f %3.1f" \
            %(STATUS['batteryStatus'], STATUS['awa'], STATUS['aws'], 
            STATUS['twa'], STATUS['tws']))
    
MagtagData = {"RangeBearing": rangeBearing, 
              "LatLon": latLon, 
              "Speed/Heading": speedHeading, 
              "Headings": headings,
              "Compass": compassHeel, 
              "TimeToMark": timeToMark,
              "Layline": laylines,
              "Anemometer": anemometer,
              }
 
def getMagTagData(parms):
    page = 0
    if 'page' in parms:
        page = int(parms['page'])
    result = magtagData(page)
    return result
                     

def magtagData(id):
    # "pipe" delimited
    try:
        displayName = MagtagCfg[id]
        dataFn  = MagtagData[displayName]
        result = dataFn()
    except Exception as e:
        return "Error |%s | " % e

    return(result)
          
                
        
class MagTag():
    
    def __init__(self, httpRequestHandler):
        self.requestHandler = httpRequestHandler


class Writer(threading.Thread):
               
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        
        
    def run(self):
        aFile = None
        while not STATUS['shutdown']:
            try:
                time.sleep(5)
                for id in MagtagCfg.keys():
                    aFile = open("magtag%d.txt" % id, "w")
                    aFile.write(magtagData(id))
                    aFile.close()
            except Exception as e:
                logger.error("MagTag error %s" % e)
                exc_type, exc_value, exc_traceback = sys.exc_info()
                stack = traceback.format_tb(exc_traceback, limit=None)
                for entry in stack:
                    logger.error(entry)

            

            


            