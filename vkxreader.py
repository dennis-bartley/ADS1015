from datetime import datetime
import struct
from math import atan2, asin

RADIANS_TO_DEGREES = 180.0 / 3.14159265
METERS_TO_FEET = 3.2084
METERS_PER_SECOND_TO_KNOTS = 1.94384

TIMER_EVENTS = {0: 'Reset',
                1: 'Start',
                2: 'Sync',
                3: 'Race start',
                4: 'Race end'}

LINE_END_TYPE = {0: 'Pin',
                 1: 'Boat'}

def getTimestamp(bytes):
    timestamp = int.from_bytes(bytes, byteorder='little', signed=False)
    return datetime.fromtimestamp(timestamp / 1000.0)

def convertLatLon(value):
    pos = value / 10000000.0
    hours = int(pos)
    minutes = abs((pos - hours)) * 60.0
    return "%d %.2f" % (hours, minutes)
    

def getInt(bytes):
    return int.from_bytes(bytes, byteorder='little', signed=True)

def getUint(bytes):
    rc = int.from_bytes(bytes, byteorder='little', signed=False)
    return rc

def getFloat(bytes):
    f = struct.unpack("f", bytes)
    return f[0]


class   VKXReader:
    
    def __init__(self):
        self.start_race = False
        self.max_sog = 0
        self.max_heel = 0
        self.max_pitch = 0
        
    def process(self, fileName):
        recordMap = {255: [self.pageHeader, 7],
             254: [self.pageTerminator, 2],
             0: [self.stop, 0],
             1: [self.internal1, 32],
             2: [self.position, 44],
             3: [self.declination, 20],
             4: [self.timerEvent, 13],
             5: [self.linePosition, 17],
             6: [self.shiftAngle, 18],
             7: [self.internal7, 12],
             8: [self.configuration, 13],
             10: [self.wind, 16], 
             11: [self.speed, 16],
             12: [self.depth, 12],
             13: [self.temperature, 12],
             14: [self.internal14, 16],
             15: [self.loadCell, 16],
             }
        
        afile = open(fileName, 'rb')
        reading = True
        self.location = 0
        while reading:
            recordType = int.from_bytes(afile.read(1))
            self.location += 1
            if recordType in recordMap:
                fn, length = recordMap[recordType]
                if length > 0:
                    data = afile.read(length)
                    fn(data)
                    self.location += length
                else:
                    fn(0)
            else:
                moreData = afile.read(100)
                print(moreData)
                quit()
            
    def pageHeader(self, data):
        #print("Header", data)
        return
        
    def stop(self, data):
        print("DONE")
        print("Max speed %.2f Max heel %.2f Max pitch %.2f" % 
              (self.max_sog, self.max_heel, self.max_pitch))
        quit()
        
    def pageTerminator(self, data):
        len = getUint(data[0:2])
        #print("Terminator", len)
        
    def internal1(self, data):
        #print("Internal1", data)
        return
        
    def internal7(self, data):
        #print("Internal 7", data)
        return
        
    def position(self, data):
        time = getTimestamp(data[0:8])
        lat =  convertLatLon( getInt(data[8:12]) )
        long = convertLatLon( getInt(data[12:16]) )
        # from meters/second to knots
        sog = getFloat(data[16:20]) * METERS_PER_SECOND_TO_KNOTS
        # from radians to degrees
        cog = getFloat(data[20:24]) * RADIANS_TO_DEGREES
        # convert meters to feet
        altitude = getFloat(data[24:28]) * METERS_TO_FEET
        
        Qw = getFloat(data[28:32])
        Qx = getFloat(data[32:36])
        Qy = getFloat(data[36:40])
        Qz = getFloat(data[40:44])
        
        heading = atan2(2.0 * (Qz * Qw + Qx * Qy) , - 1.0 + 2.0 * (Qw * Qw + Qx * Qx)) * RADIANS_TO_DEGREES
        heading = heading if heading > 0 else 360.0 + heading
        pitch =   asin(2.0 * (Qy * Qw - Qz * Qx)) * RADIANS_TO_DEGREES;
        heel =    atan2(2.0 * (Qz * Qy + Qw * Qx) , 1.0 - 2.0 * (Qx * Qx + Qy * Qy)) * RADIANS_TO_DEGREES;
        
        if self.start_race:
            self.max_sog = sog if sog > self.max_sog else self.max_sog
            self.max_heel = abs(heel) if abs(heel) > self.max_heel else self.max_heel
            self.max_pitch = abs(pitch) if abs(pitch) > self.max_pitch else self.max_pitch
            #print("Position %s %s %s %.2f %.0f %.0f %.0f" % ( time, lat, long, sog, cog, heading, altitude))
            #print("... heel %.1f  pitch %.1f" % (heel, pitch))
            pass
        return {"timestamp": time, "lat": lat, "long": long, 
                "sog": sog, "cog": cog, "heading": heading, "heel": heel, "pitch": pitch, 
                "altitude": altitude, }
    
        
    def declination(self, data):
        print("declination", data)
        
    def timerEvent(self, data):
        time = getTimestamp(data[0:8])
        eventType = getUint(data[8:9])
        timerValue = getInt(data[9:12])
        if eventType == 3:
            self.start_race = True
        if eventType == 4:
            self.start_race = False
        print("Timer event", time, TIMER_EVENTS[eventType], timerValue)
        return {"timestamp": time, "EventType": eventType, "TimerValue": timerValue}
        
    def linePosition(self, data):
        timestamp = getTimestamp(data[0:8])
        endType = getUint(data[8:9])
        lat = getInt(data[9:13])
        long = getInt(data[13:17])
        print("LinePosition", timestamp, LINE_END_TYPE[endType], lat, long)
        
    def shiftAngle(self, data):
        print("Shift angle", data)
        
    def configuration(self, data):
        #print("Configuration", data)
        return
        
    def wind(self, data):
        print("Wind", data)
        
    def speed(self, data):
        # this timestamp isn't valid
        #timestamp = getTimestamp(data[0:8])
        speedForward = int.from_bytes(data[8:11])
        speedHorizontal = int.from_bytes(data[12:15])
        #print("Speed", timestamp, speedForward, speedHorizontal)

        
    def depth(self, data):
        print("Depth", data)
        
    def temperature(self, data):
        print("Temperature", data)
        
    def internal14(self, data):
        #print("Internal 14", data)
        return
        
    def loadCell(self, data):
        print('Load cell', data)
        
    
reader = VKXReader()
reader.process('LS5.vkx')