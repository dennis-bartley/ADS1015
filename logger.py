import threading
import time
import datetime
import logging
from Globals import STATUS, CONFIG, WAYPOINTS
from GeoPoint import GeoPoint

logger = logging.getLogger(__name__)

class   Log(threading.Thread):
               
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        self.file = None
        print("init")

        
    def startLogging(self, params):
        if not self.file:
            logger.info("Start GPS logging")
            now = datetime.datetime.now
            fn = CONFIG['name'] + "-" + time.strftime("%Y-%m-%d %H-%M") + ".gpx"
    
            self.file = open(fn, "w")
            header = '<?xml version="1.0" encoding="UTF-8"?>\n'\
                     '<gpx creator="Wikiloc - http://www.wikiloc.com" version="1.1" xmlns="http://www.topografix.com/GPX/1/1" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.topografix.com/GPX/1/1 http://www.topografix.com/GPX/1/1/gpx.xsd">\n'
            self.file.write(header)
            
            keys = WAYPOINTS.keys()
            elevation = STATUS['gpsaltitude']
            for waypointname in keys:
                wpt = WAYPOINTS[waypointname]
                point = GeoPoint(wpt[0], wpt[1])
                (lat, lon) = point.getLatLong()
                
                wptstr = '<wpt lat="%s" lon="%s">\n' % (lat, lon)+\
                         '  <ele>%s</ele>\n' % elevation+\
                         '  <time>%s</time>\n' % self.dateTime()+\
                         '  <name>%s</name>\n' % waypointname+\
                         '</wpt>\n'
                self.file.write(wptstr)
                
            trailer = '<trk>\n'\
                     '   <name>Example GPX Document</name>\n'\
                     '   <trkseg>\n'
            self.file.write(trailer)
                         
            return "Logging on"
        else:
            return "Already logging"
        
    def stopLogging(self, params):
        logger.info("Stop GPS logging")
        if self.file:
            entry = '   </trkseg>\n'\
                    '  </trk>\n'\
                    '</gpx>'
            self.file.write(entry)
            self.file.close()
            self.file = None
            return "Logging off"
        else:
            return "Not logging"
    
    def gpstime(self):
        return time.strftime("%Y-%m-%dT%H:%M:%S")
    
    def dateTime(self):
        return time.strftime("%Y-%m-%dT%H:%M:%S")
        
        
    def run(self):
        while not STATUS['shutdown']:
            time.sleep(int(CONFIG['loggerupdate']))
            
            if self.file:
                entry = '     <trkpt lat="%10.6f" lon="%9.6f">\n' % (STATUS['gpslat'], STATUS['gpslong'])+\
                        '       <ele>%s</ele>\n' % (STATUS['gpsaltitude'])+\
                        '       <time>%s</time>\n' % self.dateTime()+\
                        '       <course>%s</course>\n' % (STATUS['gpsheading'])+\
                        '       <speed>%s</speed>\n' % (STATUS['gpsspeed'])+\
                        '     </trkpt>\n'
                self.file.write(entry)
                    
            
        self.stopLogging("parms")
            
        
        
 
