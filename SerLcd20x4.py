'''
Use a serial interface:
see: https://learn.sparkfun.com/tutorials/pic-based-serial-enabled-character-lcd-hookup-guide#firmware-overview

'''


import spidev
import time
import serial
import Globals

rows = [0, 64, 20, 80]

# Brightness goes from 0 (no backlight) to 29 (full on)
brightness = 10


class SerLcd20x4:
    def __init__(self): 

        self.ser = serial.Serial(
         port='/dev/ttyAMA0',
         baudrate = 9600,
         parity=serial.PARITY_NONE,
         stopbits=serial.STOPBITS_ONE,
         bytesize=serial.EIGHTBITS,
         timeout=1
        )
        
        if "LCDBrightness" in Globals.CONFIG:
            brightness = Globals.CONFIG["LCDBrightness"]
            self.ser.write(chr(124))
            self.ser.write(chr(128 + brightness))
    # Write lines to the display
    # Each line starts a new row on the display
    #
    def write(self, adcnum, data):
        self.ser.write('|')
        self.ser.write('-')
        
        self.ser.write(data)

                
     


        
    def close(self):
        pass
    
    
# Test the NMEA port               
if __name__ == "__main__":

    
    lcd = SerLcd20x4()
    
    lcd.write(0, 'Bearing: 123\r\rDistance: 2.1')
    #lcd.write(0, 'SparkFun SerLCD 9600   Planxty Sailing')
        


