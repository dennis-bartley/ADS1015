#Driver for the LSM303D accelerometer and magnetometer/compass

#First follow the procedure to enable I2C on R-Pi.
#1. Add the lines "ic2-bcm2708" and "i2c-dev" to the file /etc/modules
#2. Comment out the line "blacklist ic2-bcm2708" (with a #) in the file /etc/modprobe.d/raspi-blacklist.conf
#3. Install I2C utility (including smbus) with the command "apt-get install python-smbus i2c-tools"
#4. Connect the I2C device and detect it using the command "i2cdetect -y 1".  It should show up as 1D or 1E (here the variable LSM is set to 1D).


#The MinIMU-9 v3 encompasses a L3GD20H gyroscope (https://www.pololu.com/file/download/L3GD20H.pdf?file_id=0J731
# along with a L3M303D magnetometer/accelerometer (https://www.pololu.com/file/download/LSM303D.pdf?file_id=0J703
                                                  
#Driver by Fayetteville Free Library Robotics Group

import sys
import threading
import time
import Globals
import filters
from math import cos, sin, asin, atan, atan2, sqrt
from smbus import SMBus

FILTER_TIME_CONSTANT = .4

busNum = 1
b = SMBus(busNum)

LSM = 0x1d # magenetometer/accelerometer
L3G = 0x6b # gyro

LSM_WHOAMI = 0b1001001 #Device self-id

#Control register addresses -- from LSM303D datasheet

CTRL_0 = 0x1F #General settings
CTRL_1 = 0x20 #Turns on accelerometer and configures data rate
CTRL_2 = 0x21 #Self test accelerometer, anti-aliasing accel filter
CTRL_3 = 0x22 #Interrupts
CTRL_4 = 0x23 #Interrupts
CTRL_5 = 0x24 #Turns on temperature sensor
CTRL_6 = 0x25 #Magnetic resolution selection, data rate config
CTRL_7 = 0x26 #Turns on magnetometer and adjusts mode

#Registers holding twos-complemented MSB and LSB of magnetometer readings -- from LSM303D datasheet
MAG_X_LSB = 0x08 # x
MAG_X_MSB = 0x09
MAG_Y_LSB = 0x0A # y
MAG_Y_MSB = 0x0B
MAG_Z_LSB = 0x0C # z
MAG_Z_MSB = 0x0D

#Registers holding twos-complemented MSB and LSB of magnetometer readings -- from LSM303D datasheet
ACC_X_LSB = 0x28 # x
ACC_X_MSB = 0x29
ACC_Y_LSB = 0x2A # y
ACC_Y_MSB = 0x2B
ACC_Z_LSB = 0x2C # z
ACC_Z_MSB = 0x2D

# Registers for the gyroscope
GYR_X_LSB = 0x28 
GYR_X_MSB = 0x29
GYR_Y_LSB = 0x2A
GYR_Y_MSB = 0x2B
GYR_Z_LSB = 0x2c
GYR_Z_MSB = 0x2d

#Registers holding 12-bit right justified, twos-complemented temperature data -- from LSM303D datasheet

TEMP_MSB = 0x05
TEMP_LSB = 0x06

M_PI = 3.14159265


# A thread which reads the compass values 
# and updates the STATUS 
#
class Compass(threading.Thread):
    
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        self.compassEnabled = initMagnetometer()
        if (self.compassEnabled == False):
            print ("Compass is disabled")
        
    def run(self):
        if self.compassEnabled:
            while not Globals.STATUS['shutdown']:
                time.sleep(Globals.CONFIG['CompassUpdate'])
                # (magx, magy, magz, accx, accy, accz, gyrx, gyry, gyrz) = getMagnetometerValues()
                (heading, pitch, heel) = getAdjustedHeading(magx, magy, magz, accx, accy, accz)
                Globals.STATUS['boatheading'] = heading
                Globals.STATUS['heelangle'] = heel
                Globals.STATUS['pitch'] = pitch
            


def twos_comp_combine(msb, lsb):
    twos_comp = 256*msb + lsb
    if twos_comp >= 32768:
        return twos_comp - 65536
    else:
        return twos_comp


# Radians to degrees
#
def degrees(radians):
    return radians * 180 / M_PI

# Initialize the magnetometer
def initMagnetometer():
    rc = False
    
    try:
        if b.read_byte_data(LSM, 0x0f) == LSM_WHOAMI:
            print('LSM303D detected successfully.')

            
            b.write_byte_data(LSM, CTRL_1, 0b1010111) # enable accelerometer, 50 hz sampling
            b.write_byte_data(LSM, CTRL_4, 0b0010100) # +/- 8G full scale: FS = 10 on DLHC, hig
            b.write_byte_data(LSM, CTRL_2, 0x00) #set +/- 2g full scale
            b.write_byte_data(LSM, CTRL_5, 0b01101100) #high resolution mode, thermometer off, 25hz ODR
            b.write_byte_data(LSM, CTRL_6, 0b00100000) # set +/- 4 gauss full scale
            b.write_byte_data(LSM, CTRL_7, 0x00) #get magnetometer out of low power mode
            
            # Enable Gyro
            b.write_byte_data(L3G, CTRL_1, 0b00001111) # Normal power mode, all axes enabled
            b.write_byte_data(L3G, CTRL_4, 0b00110000) # Continuous update, 2000 dps full scale
            
            rc = True
        
        else:
            print ('No LSM303D detected on bus '+str(busNum)+'.')
            rc = False
        
    except Exception as e:
        rc = False
        
    return rc



def getAdjustedHeading( mag_x_raw, mag_y_raw, mag_z_raw, acc_x_raw, acc_y_raw, acc_z_raw):
    
    # see section 1.2 in app note AN3192
    maxMagX =  2673
    minMagX = -3161
    maxMagY =  3070
    minMagY = -2913
    maxMagZ =  3553
    minMagZ = -2806
    offsetMagX = (maxMagX + minMagX) / 2
    offsetMagY = (maxMagY + minMagY) / 2
    offsetMagZ = (maxMagZ + minMagZ) / 2
    
    #offsetMagX = 0
    #offsetMagY = 0
    #offsetMagZ = 0
    
    magValue_x = mag_x_raw - offsetMagX
    magValue_y = mag_y_raw - offsetMagY
    magValue_z = mag_z_raw - offsetMagZ
    
    minAccX = -16159
    maxAccX =  17849
    minAccY = -19542
    maxAccY =  24767
    minAccZ = -17780
    maxAccZ =  23928
    #offsetAccX = (maxAccX + minAccX) / 2
    #offsetAccY = (maxAccY + minAccY) / 2
    #offsetAccZ = (minAccZ + minAccZ) / 2
    
    offsetAccX = 0
    offsetAccY = 0
    offsetAccZ = 0
    
    #accelValue_x = acc_x_raw*0.000976531
    #accelValue_y = acc_y_raw*0.000976531
    #accelValue_z = -acc_z_raw*0.000976531
    accelValue_x = acc_x_raw - offsetAccX
    accelValue_y = acc_y_raw - offsetAccY
    accelValue_z = acc_z_raw - offsetAccZ
    
    #print "accelX, Y, Z=", accelValue_x, accelValue_y, accelValue_z
    
    accelRootSquare = sqrt(accelValue_x * accelValue_x + accelValue_y * accelValue_y + accelValue_z * accelValue_z)
    Axn = accelValue_x/accelRootSquare
    Ayn = accelValue_y/accelRootSquare

    # see appendix A in app note AN3192
    pitch = asin(Axn)
    roll = asin(Ayn/cos(pitch))
    
    
    magRootSquare = sqrt(magValue_x * magValue_x + magValue_y * magValue_y + magValue_z * magValue_z)
    x = magValue_x/ magRootSquare
    y = magValue_y/ magRootSquare
    z = magValue_z/ magRootSquare
     
    xh = x * cos(pitch) + z * sin(pitch)
    yh = x * sin(roll) * sin(pitch) + y* cos(roll) - z * sin(roll) * cos(pitch)
    zh = -x * cos(roll) * sin(pitch) + y * sin(roll) + z * cos(roll) * cos(pitch)
    

    #heading = degrees( atan2(yh,xh) )
    heading = degrees( atan2(yh,xh) )
    
    
    if (heading <0):
        heading += 360;
        
    pitch = degrees(pitch)
    roll = degrees(roll)
    
    #print "magx, magy, magz, sqrt xyz, x, y, z, heading, pitch, heel"
    #print magValue_x, magValue_y, magValue_z, round(magRootSquare,2), round(x,2), round(y,2), round(z,2), heading,  pitch, roll
    Globals.STATUS['magx'] = mag_x_raw
    Globals.STATUS['magy'] = mag_y_raw
    Globals.STATUS['magz'] = mag_z_raw
    Globals.STATUS['accelx'] = acc_x_raw
    Globals.STATUS['accely'] = acc_y_raw
    Globals.STATUS['accelz'] = acc_z_raw
    

    return heading, pitch, roll

# Read values frmom the LM303 magnetometer
#
def getMagnetometerValues():

    try:
        magx = twos_comp_combine(b.read_byte_data(LSM, MAG_X_MSB), b.read_byte_data(LSM, MAG_X_LSB))
        magy = twos_comp_combine(b.read_byte_data(LSM, MAG_Y_MSB), b.read_byte_data(LSM, MAG_Y_LSB))
        magz = twos_comp_combine(b.read_byte_data(LSM, MAG_Z_MSB), b.read_byte_data(LSM, MAG_Z_LSB))
        
        accx = twos_comp_combine(b.read_byte_data(LSM, ACC_X_MSB), b.read_byte_data(LSM, ACC_X_LSB))
        accy = twos_comp_combine(b.read_byte_data(LSM, ACC_Y_MSB), b.read_byte_data(LSM, ACC_Y_LSB))
        accz = twos_comp_combine(b.read_byte_data(LSM, ACC_Z_MSB), b.read_byte_data(LSM, ACC_Z_LSB))
        
        gyroGain = .07 # based on 2000 degrees per ssecond full scale
        gyrx = twos_comp_combine(b.read_byte_data(L3G, GYR_X_MSB), b.read_byte_data(L3G, GYR_X_LSB)) * gyroGain
        gyry = twos_comp_combine(b.read_byte_data(L3G, GYR_Y_MSB), b.read_byte_data(L3G, GYR_Y_LSB)) * gyroGain
        gyrz = twos_comp_combine(b.read_byte_data(L3G, GYR_Z_MSB), b.read_byte_data(L3G, GYR_Z_LSB)) * gyroGain
        
    except Exception as e:
        magx = -1
        magy = -1
        magz = -1
        accx = -1
        accy = -1
        accz = -1
        gyrx = -1
        gyry = -1
        gyrz = -1
    
    return (magx, magy, magz, accx, accy, accz, gyrx, gyry, gyrz)
    
    
# Set the values in the min and max arrays
#
def setMinMax(x, y, z, max, min):
    if x < min[0]:
        min[0] = x
    if x > max[0]:
        max[0] = x
    if y < min[1]:
        min[1] = y
    if y > max[1]:
        max[1] = y
    if z < min[2]:
        min[2] = z 
    if z > max[2]:
        max[2] = z 
        
# Test the Compass               
if __name__ == "__main__":
    print ("Ho")
    magXFilter = filters.LowPassFilter(FILTER_TIME_CONSTANT)
    magYFilter = filters.LowPassFilter(FILTER_TIME_CONSTANT)
    magZFilter = filters.LowPassFilter(FILTER_TIME_CONSTANT)

    parms = sys.argv
    if len(parms) > 1:
        initMagnetometer()
        
        # Calibrate the magnetometer/Accelerometer/gyro
        if parms[1] == "--calibrate":
            magMax = [0,0,0]
            magMin = [0,0,0]
            accMax = [0,0,0]
            accMin = [0,0,0]
            gyrMin = [0,0,0]
            gyrMax = [0,0,0]
            
            i = 0
            while True:
                (magx, magy, magz, accx, accy, accz, gyrx, gyry, gyrz) = getMagnetometerValues()
                #setMinMax((magx, magy, magz), magMax, magMin)
                #setMinMax((accx, accy, accz), accMax, accMin)
                #setMinMax((gyrx, gyry, gyrz), gyrMax, gyrMin)
                
                if (i % 10) == 0:
                    print ("MagxMin %d MagyMin %d MagzMin %d MagxMax %d, MagyMax %d, MagzMax %d" % (magMin[0], magMin[1], magMin[2], magMax[0], magMax[1], magMax[2])) 
                    #print "AccxMin %d AccyMin %d AcczMin %d AccxMax %d, AccyMax %d, AcczMax %d" % (accMin[0], accMin[1], accMin[2], accMax[0], accMax[1], accMax[2])
                    #print "GyrxMin %d GyryMin %d GyrzMin %d GyrxMax %d, GyryMax %d, GyrzMax %d" % (gyrMin[0], gyrMin[1], gyrMin[2], gyrMax[0], gyrMax[1], gyrMax[2])
                i = i+1
                time.sleep(.1)
                
                
                
            
            
            
            
            
    
    rc = initMagnetometer()
    if (rc == True):
        while True:
            print ("GetMag")
            (magx, magy, magz, accx, accy, accz, gyrx, gyry, gyrz) = getMagnetometerValues()
            print ("Got Mag", magx, magy, magz, accx, accy, accz)

            #if (magx >= 0):
            if (True):
                print ("Magnetic field (x, y, z):", magx, magy, magz)
                #print "Acceleration (x, y, z):", accx, accy, accz
                #print "Gyro (x, y, z):", gyrx, gyry, gyrz
                

                
                magx = magXFilter.filter(magx)
                magy = magYFilter.filter(magy)
                magz = magZFilter.filter(magz)
                
                print ("Filtered (Magx, magy, magz): ", magx, magy, magz)
                
                heading = degrees( atan2(magy, magx) )
                if heading < 0:
                    heading += 360
                print ("HEading=", heading)
            
                
                xheading, pitch, roll = getAdjustedHeading(magx, magy, magz, accx, accy, accz)
                print ("Heading, pitch, roll=", xheading, pitch, roll)
                
            time.sleep(1)
            
    else:
        print("Can't initialize the magnetometer. Check connections")
        
    
    