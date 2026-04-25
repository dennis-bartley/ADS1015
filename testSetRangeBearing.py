import sys
import xml.dom.minidom
from Globals import WAYPOINTS, STATUS

from GeoPoint import GeoPoint

gpxFile = "Planxty.gpx"


def setRangeBearing(wpt, lat, lon):
    wptLatLong = WAYPOINTS[wpt]
    fromPt = GeoPoint(wptLatLong[0], wptLatLong[1])
    toPt = GeoPoint(float(lat), float(lon))
    (aRange, bearing) = fromPt.rangeBearingToPoint(toPt)
    ## currentLatLong = Globals.STATUS.?

    return (aRange, bearing)


dom = xml.dom.minidom.parse(gpxFile)

trkpts = (dom.getElementsByTagName('trkpt'))

n = 1
for point in trkpts:
    lat = point.getAttribute('lat')
    lon = point.getAttribute('lon')
    
    (aRange, bearing) = setRangeBearing("R1", lat, lon)
    print(n, aRange, bearing)
    n += 1
    
          
