import threading
import time
import Globals
import filters
import spidev

import RPi.GPIO as GPIO


"""
Using a MCP3008 chip runs on the SPI interface of the RaspberryPI

MCP3008 to RaspberryPI connections

MCP3008 pins        Raspberry PI

 1 Ch 0  inp         Positive on sensor
16 VDD               5V
15 Vref              3.5 v or 5 v
14 Analog Grnd       to negative on sensor
13 clk               SCLK -   GPIO11 pin 23
12 Dout              MISO -   GPIO9  pin 21
11 Din               MOSI -   GPIO10 pin 19
10 CS/Shdn           SPI_CE0- GPIO8  pin 24
 9 DGrnd             GRND
"""

# change these as desired - they're the pins connected from the
# SPI port on the ADC to the RaspberryPI
#SPICLK = 18
#SPIMISO = 23
#SPIMOSI = 24
#SPICS = 25 

SPICLK = 23
SPIMISO = 21
SPIMOSI = 19
SPICS = 24 


FILTER_CONSTANT = .6

# port number for speedo
speedo_adc = 0;

MAX_VOLTAGE = 5
ADC_PRECISION = 1024 # (2^10)

VALUE_TO_VOLTAGE = MAX_VOLTAGE / ADC_PRECISION

# Parameters for a linear fit from speedo value to boatspeed
M = 1
B = 0

fileNo = 0

# The speedometer uses a Signet impeller. It produces a voltage proprtional to the boat speed
# Use a MPC3008 chip 10 bit Analog to Digital converter to sample the speedo 
#
class Speedo(threading.Thread):
 
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        self.spi = spidev.SpiDev()
        self.spi.open(0,0)
        self.filter = filters.LowPassFilter(1.0)
        
    def readadc(self, adcnum, clockpin, mosipin, misopin, cspin):
        adc = self.spi.xfer2([1, (8+adcnum)<<4,0])
        data = ((adc[1]&3) << 8) + adc[2]
        return data
    
    def run(self):
        while not Globals.STATUS['shutdown']:
            time.sleep(.1)
            
            # Average the last 10 entries
            speedoValue = self.readadc(speedo_adc, SPICLK, SPIMOSI, SPIMISO, SPICS)
            
            # Use a filter to stabalize the boat speed
            if self.filter:
                filteredValue = self.filter(speedoValue)
            else:
                speedoValue = speedoValue
            
            # convert to volts if anyone's interested
            voltage = speedoValue * VALUE_TO_VOLTAGE
            Globals.STATUS["speedovalue"] = speedoValue
            boatSpeed = self.speedoToBoatSpeed(filteredValue)
            
    # Given the ADC's value, convert it to boatspeed
    # It may not be a linear function, but for now, assume it is
    #
    def speedoToBoatSpeed(self, value):
        speed = value * M + B
        return speed
    
if __name__ == "__main__":
    
    startTime = time.time()
    s = Speedo("Test")
    while True:
        y = s.readadc(speedo_adc, SPICLK, SPIMOSI, SPIMISO, SPICS)
        x = time.time() - startTime
        print (x, ",", y)

                
                

            