# An driver for an   4 digit 7 segment Display
#
# VDD = positive 2.7 - 5.5 v
# DI  = data in
# VSS = ground
# CLK = Clock
# BLA = Back light Anode (pos)
# BLC = Back light Cathode (neg)
#
#import spidev
import time
import spidev
import sys


SPICLK = 23
SPIMISO = 21
SPIMOSI = 19
SPICS = 24 

# port number for speedo
speedo_adc = 0;

         #   0     1     2     3     4     5     6     7     8     9
nums = [ 0x22, 0xbb, 0x07, 0x13, 0x9a, 0x52, 0xDE, 0x62, 0xFE, 0xF6 ]
dot = 1


class   LCDDisplay(object):
    
    def __init__(self):
        self.spi = spidev.SpiDev()
        self.spi.open(0,0)
        self.spi.bits_per_word = 8
        #print self.spi.bits_per_word
        self.spi.max_speed_hz = 60


    
        
    def write(self, adcnum, digits):    
        adc=self.spi.xfer2(digits)
        return adc

# Test the LCD Display               
if __name__ == "__main__":
    
    s = LCDDisplay()
 
    #         colon  1st   2nd  3rf    4th

    x = [0xff,0xfe,0x22,0x4e,0x4e]
    x = [0xff, 0xbb, 0x07,  0x13, 0x9a]
    
    

    try:

        s.write(speedo_adc, x)

        # = s.readadc(speedo_adc, SPICLK, SPIMOSI, SPIMISO, SPICS)
    except Exception as e:
        print (e)
        sys.exit(0)  

    
    