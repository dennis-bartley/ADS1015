import spidev
import time
from datetime import datetime

# LCD-7S04 (SMS0408E2)
# https://embeddedadventures.com/4_digit_7_segment_lcd_display_lcd-7s04.html
#
# Vdd - 5v
# di  - SPI_MOSI (GPIO10)
# vss - gnd
# clk - SPI_SCLK (GPIO11)
# bla - ? backlight +5
# blk - ? backlight gnd

         #   0     1     2     3     4     5     6     7     8     9 blank all
nums = [ 0x22, 0xbb, 0x07, 0x13, 0x9a, 0x52, 0xc2, 0x3b, 0x02, 0x1a, 0xff, 0x00 ]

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
    
    def writeInt(self, adcnum, value):
        dig1 = int(value/100) %10 
        dig2 = int(value/10) % 10
        dig3 = int(value) % 10
        #print value, dig1, dig2, dig3
        digits = [0xff, 0xff, nums[dig1], nums[dig2], nums[dig3]]
        return self.write(adcnum, digits)
    
    def writeReal(self, adcnum, value):
        dig1 = int(value/100) % 10
        dig2 = int(value/10) % 10
        dig3 = int(value) % 10
        dig4 = int(value * 10) % 10
        #print value, dig1, dig2, dig3, dig4
        # add a decimal point after the 1s place
        digits = [0xff, nums[dig1], nums[dig2], nums[dig3] & 0xfd, nums[dig4]]
        return self.write(adcnum, digits)
        
                                               
    
    def close(self):
        self.spi.close()
    
    


# Test the LCD Display               
if __name__ == "__main__":
    
    s = LCDDisplay()
    n = 0
    try:
        s.write(0, [0xff, 0xff, 0xff, 0xff, 0xff] )
        while True:
                s.writeInt(0, 123)
                time.sleep(.5)
                s.writeReal(0, 123.4)
                time.sleep(.5)
                if (n%60 == 0):
                    print (datetime.now())
                    
                n += 1
            
    except Exception as e:

        print ("Exception", e)
        
    s.close()