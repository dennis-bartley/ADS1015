# A driver for the SparkFun LG290P
# It has L3 and L5 capable receiver
# Default baud rate is 460800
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
    
UART_DEVICE = "/dev/ttyAMA0"
BAUDRATE = 460800

        
class driver:
    def __init__(self):
        print ("Initializing LG290P")
        try:
            self.port = serial.Serial(UART_DEVICE, baudrate=BAUDRATE, timeout=3.0)
        except Exception as e:
            self.port = None
            print ("GPS data in unavailable", e)
    
    def readline(self):
        sentence = None
        try:
            sentence = self.port.readline().decode().strip()

        except Exception as e:
            print("LG290P caught", e)
            return None
        
        return sentence

                
            
if __name__ == "__main__":
    try:
        theDriver = driver()
        now = time.time()
        while (True):
            try:
                line = theDriver.readline()
            except Exception as e:
                print("LG290P caught ", e)
                line = None
                break

            dt = time.time() - now
            if line:
                print (line)
            now = time.time()
            
    except KeyboardInterrupt:
        raise
    except Exception as e:
        print("Exception", e)
                
# Test the NMEA port               
if __name__ == "__main__":
    try:
        driver = LG290P()
        while(True):
            record = driver.readline()
            print(record)
            
    except KeyboardInterrupt:
        quit()
    except Exception as e:
        print ("Caught ", e)
    

            
        
    
            
        


    
    
    
        
