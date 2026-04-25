
import math
import Globals
#from statistics import mean, median, mode
from collections import Counter
import os
import logging
from GeoPoint import GeoPoint

logger = logging.getLogger(__name__)

# Utility routines

def toNextWaypoint():
    routeName = Globals.STATUS["navRoute"]
    if routeName:
        Globals.LEGDATA.append( {'mark': Globals.STATUS['navWpt'],
        'stbd': 0.0, 
        'port': 0.0, 
        'speed': Globals.STATUS['gpsspeed']} )
        
        waypoints = Globals.ROUTES[routeName][1]
        leg = Globals.STATUS["navLeg"] + 1
        
        # if we've gone past the end, start over
        if leg >= len(waypoints):
            leg = 0
        Globals.STATUS["navLeg"] = leg
        
        waypointName = waypoints[leg]
        Globals.STATUS["waypoint"] = waypointName
        Globals.STATUS['navWpt'] = waypointName
        waypoint = Globals.WAYPOINTS[waypointName]
        logger.info("To next waypoint route: %s waypoint %s" %(routeName ,waypointName))
                
        fromPosition = GeoPoint(Globals.STATUS['gpslat'], Globals.STATUS['gpslong'])
        
        toPosition = GeoPoint(waypoint[0], waypoint[1])
        (rangex,bearing) = fromPosition.rangeBearingToPoint(toPosition)
        Globals.STATUS['gpsdistancetomark'] = round(rangex, 3)
        Globals.STATUS['gpsbearingtomark'] = round(bearing, 1)
        
        
        print("*** toNextWaypoint", Globals.STATUS['navRoute'], waypointName)
        return "displayStatus"
    
    else:
        return ""

# compute the acute angle between 2 headings
def angleFromHeading(alpha, beta):
    delta = alpha - beta
    if delta < 0:
        delta = 360 - delta
    if delta > 180:
        delta = 360 - delta
    return delta

def runShellCommand(cmd):
    try:
        result = os.system(cmd)
        logger.info("runShell cmd: %s result: %s" % (cmd, result))
        
    except Exception as e:
        logger.log("runShell error %s" % e)
        
# converts yymmdd or hhmmss to year, month, day
def toXXYYZZ(value):
    x = int(float(value))
    xx = int(x / 10000)
    yy = int(x % 10000 / 100)
    zz = int(x % 100)
    return (xx, yy, zz)
        
def setDateTime(date, time):
    (day, month, year) = toXXYYZZ(date)
    (hour, minute, second) = toXXYYZZ(time)
    yymmdd = "20%2.0d%2.0d%2.0d" % (year, month, day)
    yymmdd = yymmdd.replace(' ', '0')
    hhmmss = '%2.0d:%2.0d:%2.0d' % (hour, minute, second)
    hhmmss = hhmmss.replace(' ','0')
   
    cmd = 'date --set="%s %s"' % (yymmdd, hhmmss)
    return runShellCommand(cmd)

# convert from a location hours and hundreths to hhmm.hundreds
# return a strung hh mm.xxx
def fromLocation(location, precision = 3):
    loc =abs(float(location))
    hours = math.floor(loc)
    fraction  = loc-hours
    minutes = 60.0 * fraction
    pattern = "%d %." + str(precision) + "f"
    rc =(pattern) % (hours, minutes)
    #print "From Location", loc, rc
    return rc
    
def fromTime(time):
    #print time
    # pad on the left to 8 characters
    time = time.rjust(8, '0')
    print("Time", time)
    hours = time[0:2]
    #print "Hours", hours
    minutes = time[2:4]
    #print "Minutes", minutes
    seconds = time[4:]
    #print "seconds", seconds
    rc =  ("%s %s %s") % (hours, minutes, seconds)
    #print "From Time:", time, rc
    return rc

# convert headings < 0 or > 360
def fixHeading(heading):
    if heading < 0:
        return 360 + heading
    if heading >= 360:
        return heading - 360
    return heading

def hoursToMinSec(aTime):
    hours = int(aTime)
    mins = aTime - hours
    mins = mins * 60
    minutes = int(mins)
    secs = mins - minutes
    seconds = int(secs * 60)
    return "%s:%s:%s" % (hours, minutes, seconds)

def resetHeadingData():
    Globals.NAVDATA['portUpwind'][1].reset()
    Globals.NAVDATA['portDownwind'][1].reset()
    Globals.NAVDATA['stbdUpwind'][1].reset()
    Globals.NAVDATA['stbdDownwind'][1].reset()
    
def multimode(test_list):
    # multimode isn't available until python 3.8
    # Multimode of List
    # using loop + formula 
    res = []
    test_list1 = Counter(test_list) 
    temp = test_list1.most_common(1)[0][1] 
    for ele in test_list:
      if test_list.count(ele) == temp:
        res.append(ele)
    res = list(set(res))
    return(res)

class rollingMean():
    def __init__(self, size, name):
        self.name = name
        self.size = size
        self.values = []
        self.next = 0
        
    def reset(self):
        self.values = []
        self.next = 0
        
    
    def add(self, x):
        # the array of values grows until it gets to size...
        # and then it becomes circular
        if len(self.values) < self.size:
            self.values.append(x)
        else:
            self.values[self.next] = x
            self.next += 1
            if self.next >= len(self.values):
                self.next = 0
        
    # Don't yet have a solution to 360 degree issue
    def mean(self):
        return mean(self.values[-self.size:])
    
    # median is halfway between min and max
    def median(self):
        return median(self.values[-self.size:])
    
    
    # Compute the heading that has the most number of entries
    def mode(self):
        if len(self.values) > 0:
            n = multimode(self.values[-self.size:])
            # if there are multiple values returned, pick the first
            return n[0]
        return -1
    
    """
    def linearRegression(self):
        times = []
        slope, intercept = linear_regression(self.values, times)
        return slope
    """
    
        
    def last(self):
        return self.last
    
class histogram():
    def __init__(self, minValue, maxValue, buckets):
        self.buckets = int(buckets)
        self.bucketSize = int((maxValue - minValue)/buckets)
        self.values = []
        for index in range(self.buckets):
            self.values.append(0)
        
    def add(self, value):
        index = int(value / self.bucketSize)
        self.values[index] += 1
        
    def getMaxValue(self):
        maxCount = 0
        maxBucket = 0
        for bucket in range(self.buckets):
            count = self.values[bucket]
            if count > maxCount:
                maxBucket = bucket
                maxCount = count
                
        # return the value halfway betwwn the bucket
        return maxBucket*self.bucketSize + self.bucketSize/2
            
        
        
            
    
    