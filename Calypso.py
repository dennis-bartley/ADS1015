import time
import threading
import datetime
import sys
#from Utils import rollingMean

from bluepy.btle import Scanner, DefaultDelegate, Peripheral, ADDR_TYPE_RANDOM

from Globals import CONFIG, STATUS, WINDDATA
import logging

WINDSPEED_HANDLE = 38
DIRECTION_HANDLE = 42
BATTERY_HANDLE = 34
METERS_PER_SECOND_TO_KNOTS = 1.94384
MAX_RETRIES = 2

logger = logging.getLogger(__name__)

#meanWindSpeed = rollingMean(5, "Wind Speed")
#meanWindDirection = rollingMean(5, "Wind direction")

class DataDelegate(DefaultDelegate):
    def __init__(self):
        DefaultDelegate.__init__(self)
        
    def handleNotification(handle, data):
        try:
            foo = bytearray(data)
            now = time.time()
            # convert little endian
            #print("got notice", handle, foo[1]*256 + foo[0])
            if handle == WINDSPEED_HANDLE:
                #print(now, "Wind speed", convertWindSpeed(data))
                #meanWindSpeed.add(convertWindSpeed(data))
                STATUS['aws'] = convertWindSpeed(data)
                print("Notification aws", STATUS['aws'])
                
            if handle == DIRECTION_HANDLE:
                #print(now, "Direction", convertWindDirection(data))
                #meanWindDirection.add(convertWindDirection(data))
                STATUS['awa'] = convertWindDirection(data)
                print('notification awa', STATUS['awa'])
        except Exception as e:
            logger.error("Calypso handle notifications error: %s" % e)
        

class Calypso(threading.Thread):
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        self.connected = False
        self.calypso = None
        
    def enable(self):
        if not self.connected:
            self.calypso = self.connect()
            
    def disable(self):
        if self.connected:
            self.disconnect(self.calypso)
        
    def connect(self):
        print("*** connect ***")
        self.connected = False
        print('Anemometer starting, waiting for a connection')

        self.calypso = getConnected()
        try:
            if self.calypso:
                self.connected = True
                STATUS['batteryStatus'] = getBatteryStatus(self.calypso) 
                print('Connected to anemometer battery = %d' % STATUS['batteryStatus'])
                        
                self.calypso.withDelegate(DataDelegate)
                # this is a bit weird... in order tp regoster fpr notifications, write a 1 to the handle + 1
                self.calypso.writeCharacteristic(DIRECTION_HANDLE + 1 , (1).to_bytes(2, byteorder='little'))
                self.calypso.writeCharacteristic(WINDSPEED_HANDLE + 1 , (1).to_bytes(2, byteorder='little'))
        except Exception as e:
            logger.error("Calypso exception during connect: %s" % e)
            
        if self.calypso:
            self.calypso.disconnect()
            print("Anemometer disconnected")
        self.connected = False
        logging.info("Anemometer disconnected")
        
    def saveWindData(self):
        if STATUS['enableCalypso']:
            n = 0
            fn = CONFIG['name'] + "-" + time.strftime("%Y-%m-%d %H-%M") + ".wind.tsv"
            afile = open(fn, "w")
            afile.write('sec\taws\tawa\ttws\ttwd\n')
            for rec in WINDDATA:
                afile.write("%d\t %3.0f \t %3.1f \t 0 \t 0 \n" % 
                            (n, rec['aws'], rec['awa']))
                n += 1
            afile.close()

    def run(self):
        while not STATUS['shutdown']:
            try:
                if self.connected:
                    STATUS['awa'] = getWindDirection(self.calypso)
                    STATUS['aws'] = getWindSpeed(self.calypso)
                    WINDDATA.append({"awa":STATUS['awa'], "aws": STATUS['aws']})
            except Exception as e:
                logger.error("Calypso Run exception: %s" % e)
                if "Broken pipe" in e:
                    calypso = getConnected()
            time.sleep(1)
                
            
        self.disconnect()
        
def convertWindSpeed(data):
    ws = bytearray(data)
    value =  ((ws[1]*256 + ws[0]) / 100.0) * METERS_PER_SECOND_TO_KNOTS
    return value

def convertWindDirection(data):
    wdir = bytearray(data)
    value = (wdir[1]*256 + wdir[0]) * .01
    if value > 180.0:
        value = value - 360.0
    return value
                
def getWindSpeed(calypso):
    rc = -1
    if calypso:
        rc = (convertWindSpeed(calypso.readCharacteristic(WINDSPEED_HANDLE)))
    return rc

def getWindDirection(calypso):  
    rc = -1
    if calypso:
        rc = (convertWindDirection(calypso.readCharacteristic(DIRECTION_HANDLE)))
    return rc

def getBatteryStatus(calypso):
    rc = -1
    if (calypso):
        bat = calypso.readCharacteristic(BATTERY_HANDLE)
        value = bytearray(bat)
        rc = value[0]
    return rc

def getConnected():
    print("*** Connect 2 ***")
    connected = False
    calypsoObject = None
    retries = 0
    while retries < MAX_RETRIES:
        try:
            print("Trying to connect %d" % retries)
            calypsoObject = Peripheral(CONFIG['calypsoAddr'], ADDR_TYPE_RANDOM)
            connected = True
            battery = getBatteryStatus(calypsoObject)
            STATUS['batteryStatus'] = battery
            print("Battery", battery)
            logger.info("Battery: %d" % battery)
            logger.info("Anemometer started. Battery = %d" % battery)
            return calypsoObject
        except Exception as e:
            print("Caught ", e)
            retries += 1
            logger.error("Calypso error during connect: %s" % e)
            time.sleep(5)    
            
    return calypsoObject       
             
  
if __name__ == "__main__":
    args = sys.argv
    connected = False
    calypso = None
    
    calypso = getConnected()
    print(calypso)    

    fn = CONFIG['name'] + "-" + time.strftime("%Y-%m-%d %H-%M") + ".wind.tsv"
    afile = open(fn, "w")
    afile.write('sec\taws\tawa\ttws\ttwd\n')
    n = 0
    while True:
        try:
            print("Battery", getBatteryStatus(calypso))
            while True:
                #calypso.waitForNotifications(60)
                #print("ws", meanWindsSpeed.mean())
                #print("dir", meanWindDirection.mean())
                n += 1
                aws = getWindSpeed(calypso)
                awa = getWindDirection(calypso)
                afile.write("%d\t %2.1f \t %3.0f \t 0 \t 0 \n" % 
                            (n, aws, awa))
                print(n, aws, awa)
                time.sleep(1)
                
                
        except Exception as e:
            print(e)
            calypso.disconnect()
            quit()
                
    afile.close()
    calypso.disconnect()
    
