# Driver for a Devantech CMPS12 tilt compensating compass
#
# The beauty of the CMPS12 is that compensation for tilt and roll is already done!
#
# raw values for the magnetometer and accelerometer are also available
#
# For documentation, see: http://www.robot-electronics.co.uk/files/cmps12.pdf
# and smbus protocol: https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/plain/Documentation/i2c/smbus-protocol
#
# Updates of the tilt compensated heading occur at 75hz with the data filtered 
# by means of a 45 sample buffer, this means a complete refresh of the buffer 
# is achieved every 640ms. Raw data from the magnetometer and accelerometer 
# is available every 13.3ms.

import sys
import threading
import time
import Globals

import smbus
import RPi.GPIO as GPIO

from Utils import fixHeading

import logging

logger = logging.getLogger(__name__)


I2C_BUS_ADDRESS = 96 # (default x60)

bus = None

# registers for the CMPS12
#
command = 0
software_version = 0
bearing_8bit = 1
bearing_16bit_high = 2
bearing_16bit_low = 3
pitch = 4
roll = 5
tempcelsius_high = 24
tempcelsius_low = 25
bearing_16bit_bosch_high = 26
bearing_16bit_bosch_low = 27
pitch_16bit_high = 28
pitch_16bit_low = 29
calibration_state = 30
accelx_high = 12
accelx_low = 13
accely_high = 14
accely_low = 15
accelz_high = 16
accelz_low = 17
gyrox_high = 18
gyrox_low = 19
gyroy_high = 20
gyroy_low = 21
gyroz_high = 22
gyroz_low = 23





# A thread which reads the compass values 
# and updates the STATUS 
#
class Compass(threading.Thread):
    
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        Globals.STATUS['compasscalibration'] = (-1, -1, -1)
        self.compassEnabled = initMagnetometer()
        if (self.compassEnabled == False):
            print ("Compass is disabled")
        
    def run(self):
        print("compass running")
        if self.compassEnabled:
            while not Globals.STATUS['shutdown']:
                    if self.compassEnabled:
                        try:
                            time.sleep(Globals.CONFIG['CompassUpdate'])
                            (heading, pitch, heel) = getHeadingPitchHeel()
    
                            #(boschHeading, boschPitch, pitchHigh, pitchLow) = getBoschHeading()
                            heading = fixHeading(heading + Globals.CONFIG['compassoffset'])
                            Globals.STATUS["compassMag"] = heading
                            Globals.STATUS['compassTrue'] = fixHeading(heading - Globals.CONFIG['magDeclination'])
                            Globals.STATUS['boatheading'] = heading
                            Globals.STATUS['heelangle'] = heel + Globals.CONFIG['heeloffset']
                            Globals.STATUS['pitch'] = pitch + Globals.CONFIG['pitchoffset']
                            Globals.STATUS['compasscalibration'] = getCalibrationStatus()                   
                            #print(boschHeading, heel, pitch)
                        except Exception as e:
                            logger.error("CMPS12 error %s" % e)
                            self.compassEnabled = False
            
                    
                    else:
                        # If at first we don't succeed
                        self.compassEnabled = initMagnetometer()
                
                
# Initialize the magnetometer
def initMagnetometer():
    rc = True
    global bus
    
    try:
        rev = GPIO.RPI_REVISION
        print ("rev", rev)
        if rev == 2 or rev == 3:
            bus = smbus.SMBus(1)
        else:
            bus = smbus.SMBus(0)
            
        version = bus.read_byte_data(I2C_BUS_ADDRESS, software_version)
        print ("Version = ", version, I2C_BUS_ADDRESS)
    
    except Exception as e:
        print ("Caught ", e)
        rc = False
    
    return rc


def read_word(high_address, low_address):
    high = bus.read_byte_data(I2C_BUS_ADDRESS, high_address)
    low = bus.read_byte_data(I2C_BUS_ADDRESS, low_address)
    return ((high & 127) << 8) + low

def write_byte(value):
    bus.write_byte_data(I2C_BUS_ADDRESS, value)
    response = bus.read_byte_data(I2C_BUS_ADDRESS)

def toInt(highByte, lowByte):
    return ((highByte & 127) << 8) + lowByte

def getCalibrationStatus():
    # The status byte contains calibration data for the system, 
    # as well as gyro, accelerometer, and magnetometer
    #
    # a value of 3 is calibrated, 0 is not calibrated, 1 or 2 is ??
    #
    status = bus.read_byte_data(I2C_BUS_ADDRESS, calibration_state)
    system = status >> 6
    gyro = (status >> 4) & 3
    accel = (status >> 2) & 3
    mag = (status & 3)
    
    return {'system': system, 'gyro': gyro, 'accel': accel, 'mag':mag}

# Save the current calibration status
def saveCalibrationStatus():
    values = bytearray([0xF0, 0xF5, 0xF6])
    print(values)
    for value in values:
        print(value)
        bus.write_byte_data(I2C_BUS_ADDRESS, command, value)
        time.sleep(.3)
        result = bus.read_byte_data(I2C_BUS_ADDRESS, command)
        print("Result 2", result)
        #result = bus.read_byte_data(I2C_BUS_ADDRESS, )       
    return

def resetCalibrationStatus():
    values = bytearray([0xE0, 0xE5, 0xE2])
    print(values)
    for value in values:
        print(value)
        bus.write_byte_data(I2C_BUS_ADDRESS, command, value)
        time.sleep(.3)
        result = bus.read_byte_data(I2C_BUS_ADDRESS, command)
        print(result)       
    return

def getHeadingPitchHeel():
    global bus
    #abuffer = bus.read_i2c_block_data(I2C_BUS_ADDRESS, bearing_16bit_high, 4)
    #heading = get16BitValue(abuffer, 0)
    bearingHigh = bus.read_byte_data(I2C_BUS_ADDRESS,bearing_16bit_high )
    bearingLow = bus.read_byte_data(I2C_BUS_ADDRESS, bearing_16bit_low )
    xPitch = bus.read_byte_data(I2C_BUS_ADDRESS, pitch)
    xHeel   = bus.read_byte_data(I2C_BUS_ADDRESS, roll) 
    
    if xHeel > 100:
        xHeel = xHeel - 255
    if xPitch > 100:
        xPitch = xPitch - 255
        
    return (toInt(bearingHigh, bearingLow)/10.0) % 360, xPitch, xHeel

# Return the heading from the Bosch BNO055 sensor
# should be a value between 0 and 5759. Divide by 16 to get degrees
#
def getBoschHeading():
    global bus
    boschHigh = bus.read_byte_data(I2C_BUS_ADDRESS, bearing_16bit_bosch_high)
    boschLow = bus.read_byte_data(I2C_BUS_ADDRESS, bearing_16bit_bosch_low)
    
    xPitchHigh = bus.read_byte_data(I2C_BUS_ADDRESS, pitch_16bit_high)
    xPitchLow  = bus.read_byte_data(I2C_BUS_ADDRESS, pitch_16bit_low)
                                    
    return (toInt(boschHigh, boschLow)/16.0) % 360, toInt(xPitchHigh, xPitchLow), xPitchHigh, xPitchLow

def getTemperature():
    tempHigh = bus.read_byte_data(I2C_BUS_ADDRESS, tempcelsius_high)
    tempLow = bus.read_byte_data(I2C_BUS_ADDRESS, tempcelsius_low) & 127
    
    return toInt(tempHigh, tempLow), tempHigh, tempLow

def getAccelData():
    x = read_word(accelx_high, accelx_low)
    y = read_word(accely_high, accely_low)
    z = read_word(accelz_high, accelz_low)
    return(x,y,z)

def getGyroData():
    x = read_word(gyrox_high, gyrox_low)
    y = read_word(gyroy_high, gyroy_low)
    z = read_word(gyroz_high, gyroz_low)
    return (x, y, z)
    
# Test the Compass               
if __name__ == "__main__":
    
    rc = initMagnetometer()
    
    if (rc == True):
        i = 1
        while True:
            print("***")
            print (i, "Calibration", getCalibrationStatus())
            print (i, "Heading    ", getHeadingPitchHeel(), getBoschHeading())
            print (i, "Temperature",getTemperature())
            i += 1
            time.sleep(2)
            #print "heading: %d pitch: %d heel: %d bosch: %d" % (getHeadingPitchHeel(), getBoschHeading())
    
    else:
        print ("Can't initialaize magnetometer... check wires")



            