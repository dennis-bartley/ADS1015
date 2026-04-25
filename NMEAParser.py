#
# Parse an NMEA sentence
#
import sys
from Globals import CONFIG

# A table mapping the sentence typ to the values that will be returned
#
valuesBySentenceType = {
    "$GPGLL":["Geographic Position", "lat", "latns", "long", "longew", "time", "status"],
    "$GNGLL":["Geographic Position", "lat", "latns", "long", "longew", "time", "status"],
    "$GPBOD":["Bearing Origin to Destination", "bearingtrue", "t", "bearingmag", "m"],
    "$GPBWC":["Bearing and distance to waypoint", "time", "wptlat", "latns", "wptlong", "longew", "bearingtrue", "t","bearingmag","m", "distance", "n"],
    "$GPVTG":["Track Made Good", "headingtrue", "t", "headingmag", "m", "speedkts", "n", "speedkilo", "k"],
    "$GNVTG":["Track Made Good", "headingtrue", "t", "headingmag", "m", "speedkts", "n", "speedkilo", "k"],
    "$GPHDT":["Heading True", "heading"],
    "$GPZDA":["Date and Time", "time", "day", "month", "year", "zone", "zone minutes"],
    "$GPRMC":["Recommended Minimum Sequence C", "time", "Status", "lat", "latns", "long", "longew", "speed", "headingtrue", "date","magvariation"],
    "$GNRMC":["Recommended Minimum Sequence C", "time", "Status", "lat", "latns", "long", "longew", "speed", "headingtrue", "date","magvariation"],
    "$GPRMB":["Recommended Minimum sequence B", "status", "xte", "LR", "owaypoint", "dwaypoint", "range", "bearing", "vmg", "arrived" ],
    "$GPRMZ":["Altitude", "altitude", "unit", "dimension"],"$GPRMC":["Recommended Minimum Sequence C", "time", "Status", "lat", "latns", "long", "longew", "speed", "headingtrue", "date","magvariation"],
    "$GPGGA":["Data Fix", "time", "lat", "latns", "long", "longew", "GPSQuality", "satelites", "hdop", "altitude"],
    "$GNGGA":["Data Fix", "time", "lat", "latns", "long", "longew", "GPSQuality", "satelites", "hdop", "altitude"],
    "$GPGSA":["Active Sattelites GPS", "Mode1","Mode2","Id1","ID2","ID3","ID4" ],
    "$GLGSA":["Active Sattelites Glonas", "Mode1","Mode2","Id1","ID2","ID3","ID4" ],
    "$GNGSA":["Active Sattelites", "Mode1","Mode2","Id1","ID2","ID3","ID4" ],
    "$GPGSV":["Satellites In View GPS", "TotalMessages", "MessageNumber", "SattelitesInView", "SVPrn", "ElevationDegrees", "AzimuthDegrees", "SNR"],
    "$GAGSV":["Satellites In View Galileo", "TotalMessages", "MessageNumber", "SattelitesInView", "SVPrn", "ElevationDegrees", "AzimuthDegrees", "SNR"],
    "$GBGSV":["Satellites In View BeiDau", "TotalMessages", "MessageNumber", "SattelitesInView", "SVPrn", "ElevationDegrees", "AzimuthDegrees", "SNR"],
    "$GLGSV":["Satellites In View Glonass", "TotalMessages", "MessageNumber", "SattelitesInView", "SVPrn", "ElevationDegrees", "AzimuthDegrees", "SNR"],
    "$GQGSV":["Satellites In View QZSS", "TotalMessages", "MessageNumber", "SattelitesInView", "SVPrn", "ElevationDegrees", "AzimuthDegrees", "SNR"],
    "$GIGSV":["Satellites In View QZSS", "TotalMessages", "MessageNumber", "SattelitesInView", "SVPrn", "ElevationDegrees", "AzimuthDegrees", "SNR"],
    "$PQTMVER":["GPS board version", "Version" "MODULE", "MainVersion", "BuildDate", "BuildTime"],
    }

# Given a NMEA 183 sentence, return a dictionary of the values for that sentence
# If the type isn't defined here, return None
#
def parseSentence(sentence):
    dict = None
    if sentence:
        aray = str(sentence).split(',')
        nmeaType = aray[0]
        if (nmeaType in valuesBySentenceType):
            values = valuesBySentenceType[nmeaType]
            dict = {}
            dict["description"] = values[0]
            dict["type"] = nmeaType
            index = 1
            try:
                for value in values[1:]:
                    dict[value] = aray[index]
                    index += 1
            except Exception as e:
                if CONFIG['debug']:
                    print("NMEAParser caught", e)
                    print(sentence)
                    print(dict)
                #print ("Exception",e, nmeaType)
    return dict

# Test the parser               
if __name__ == "__main__":
    #str = "$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A"
    lines = sys.stdin.readlines()
    for str in lines:
        sen = parseSentence(str)
        print (str)
        print (sen)
        print ("\n")
    