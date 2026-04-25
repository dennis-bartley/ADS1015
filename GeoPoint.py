# A geogrphic point on earth.
#
# Formulas for computing range/bearing/distance shamelessly stolen from
#    http://www.movable-type.co.uk/scripts/latlong.html
#

from math import radians, degrees, sin, cos, asin, atan2, sqrt, pow, copysign

# Radius of the earth at 39 N in nautical miles
R = 3440.0

class GeoPoint:
    
    def __init__(self, latitude, longitude):
        
        # Accept the lat/long as either a string (in hours and minutes, or decimal
        #
        if type(latitude) is str:
            self.latString = latitude
            self.longString = longitude
            
            self.lat = self.toDec(latitude)
            self.long = self.toDec(longitude)
            
        else:
            self.lat = latitude
            self.long = longitude
            
            self.latString = self.toString(latitude)
            self.longString = self.toString(longitude)
     
    # Return a printable version
    #   
    def __str__(self):
        rc = "%f %f" % (self.lat, self.long)
        return rc
    
    def getLatLong(self):
        return (self.lat, self.long)
    
    def getLatLongString(self):
        return (self.latString, self.longString)
        
    # convert a lat or long to decimal
    #
    def toDec(self, x):
        degreesMinutes = x.split(' ')
        degrees = float(degreesMinutes[0])
        minutes = copysign(float(degreesMinutes[1])/60.0, degrees)
        rc = degrees + minutes
        return rc
    
    # Convert a lat or long to string
    #
    def toString(self, x):
        hours = int(x)
        minutes = abs((x-hours) * 60.0)
        rc = "%d %4.2f" % (hours, minutes)
        return rc
        
    # Return the range and bearing to another point
    #
    def rangeBearingToPoint(self, wpt):
        distance = self.computeDistance(wpt)
        bearing = self.computeBearing(wpt)
        
        #print("rangeBearingToPoint", wpt, self)
        return (distance, bearing)
    
    # Return a point given the range and bearing from this one
    #
    def pointFromRangeBearing(self, range, bearing):
        lat1 = radians(self.lat)
        long1 = radians(self.long)
        
        
        lat2 = asin(sin(lat1) * cos(range/R) + cos(lat1) * sin(range/R) * cos(bearing))
        long2 = long1 + atan2( sin(bearing)*sin(range/R) * cos(lat1), cos(range/R) - sin(lat1)*sin(lat2))
        
        rc = GeoPoint(degrees(lat2), degrees(long2))
        return rc
    
    # Compute the distance to a point
    #
    def computeDistance(self, wpt):
        wptLong = wpt.long
        selfLong = self.long
        if wptLong >= 0:
            print("*** wpt long > 0", wptLong)
            wptLong = -wptLong
        if selfLong >= 0:
            print("*** self long > 0", selfLong)
            selfLong = -selfLong
        
        dlat = radians(self.lat - wpt.lat)
        dlon = radians(selfLong - wptLong)
        
        a = pow((sin(dlat/2.0)), 2) + cos(radians(self.lat)) * cos(radians(wpt.lat)) * pow( sin(dlon/2.0), 2)
        c = 2.0 * atan2(sqrt(a), sqrt(1-a))
        distance =  R * c
        if distance > 100:
            print("Distance > 100", wpt, self.lat, self.long)
        return distance
    
    # Compute the bearing to a poing
    #
    def computeBearing(self, wpt):
        lat1 = radians(self.lat)
        lat2 = radians(wpt.lat)
        long1 = radians(self.long)
        long2 = radians(wpt.long)
        dlat = lat2 - lat2
        dlong = long2 - long1
        #print "lat1 %r lat2 %r long1 %r long2 %r dlat %r dlong %r" % (lat1, lat2, long1, long2, dlat, dlong)
        
        y = sin(dlong) * cos(lat2)
        x = cos(lat1) * sin(lat2) - sin(lat1) * cos(lat2) * cos(dlong)
        bearing = degrees( atan2(y, x) )
        if bearing < 0:
            bearing = 360.0 + bearing
            
        return bearing
        
        