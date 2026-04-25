# A driver for the Adafruit Ultimate GPS
# It has GPS and Glonass 
# Default baud rate is 9600
#
# The PI doesn't seem to be able to recognize the USB port, so use Rx/Tx pins on the PI

import logging
from socket import gethostname
import time

hostname = gethostname()
print ("hostname", hostname, hostname.find("Ennis-W7", 0))
if hostname.find("Limerick", 0) != 0:
    import serial

logger = logging.getLogger(__name__)
    
UART_DEVICE = "/dev/ttyUSB0"
BAUDRATE = 9600

        
class driver:
    def __init__(self):
        print ("Initializing UltimateGPS")
        try:
            self.port = serial.Serial(UART_DEVICE, baudrate=BAUDRATE, timeout=3.0)
        except Exception as e:
            self.port = None
            print ("GPS data in unavailable", e)
    
    def readline(self):
        sentence = self.port.readline().decode().strip()
        return sentence

                
# Test the NMEA port               
if __name__ == "__main__":
    try:
        theDriver = driver()
        while (True):
            now = time.time()
            Line = None
            try:
                line = theDriver.readline()
            except:
                #print("***", line)
                line = None
                pass
            dt = time.time() - now
            if line:
                print (line)
            
    except KeyboardInterrupt:
        print("Interrupt")
        quit()
    except Exception as e:
        print("Exception", e)
        pass
        #print ("Caught ", e)
    
