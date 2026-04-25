import CMPS12
from time import sleep

if __name__ == "__main__":
       
    rc = CMPS12.initMagnetometer()
    
    if (rc == True):
        i = 1
        while True:
            heading = CMPS12.getBoschHeading()
            accel = CMPS12.getAccelData()
            gyro = CMPS12.getGyroData()
            print(i, heading, accel, gyro)
            i += 1
            sleep(1)

            #print "heading: %d pitch: %d heel: %d bosch: %d" % (getHeadingPitchHeel(), getBoschHeading())
    
    else:
        print ("Can't initialaize magnetometer... check wires")
