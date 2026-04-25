#
#    A test app that reads values from channel 0 on an analogue input
#
#    see https://github.com/adafruit/Adafruit_Python_ADS1x15/blob/master/Adafruit_ADS1x15/ADS1x15.py
#
import sys
import time
import RPi.GPIO as GPIO

#import filters

import Adafruit_ADS1x15

# An ADS1015 gives 12 bit precision, at up to 3300 samples/sec

programmableGain = 1
conversionToMilliVolts = 0.1875
samplesPerSecond = 1600
interruptPort = 19

# thresholds are in millivolts?
thresholdHigh = 10
thresholdLow  = 0
channel = 0
lastInterruptTime = 0
dt = 1
adc = None
#filter =  filters.LowPassFilter(.8)


#
# amplifier  Gain 
# 2/3 =    +/- 6.144 v
# 1   =    +/-4.096 v
# 2   =    +/-2.048 v
# 4   =    +/-1.024 v
# 8   =    +/-0.512 v
# 16  =    +/-0.256 v

# Lets try 4096 ... +- 2048v
ads1015_gain = 2

delayTime = .004 # 4 milliseconds

# The default data rate for a 1015 is 1660 samples/second, which should be
#  sufficient. Other options are: 128, 250, 490, 920, 1600, 2400, 3300
#
dataRate = 1600

lastInterruptTime = 0

resolution = {2/3: 6.144,
              1:   4.096,
              2:   2.048,
              4:   1.024,
              8:   0.512,
              16:  0.256}

def voltsToValue(volts):
    return int(resolution[ads1015_gain]/volts)

def valueToVolts(value):
    return float(value)/resolution[ads1015_gain]

# 
def buttonPressed(channel):
    global lastInterruptTime
    global dataRate
    global ads1015_gain
    global dt
    
    now= time.time() * 1000
    
    if (lastInterruptTime > 0):
        dt = now - lastInterruptTime

        
        # Get the ADCs value when the interrupt was generated
        #time.sleep(delayTime)
        lastInterruptTime = now
        y = adc.read_adc(0, gain=ads1015_gain, data_rate=dataRate)
        volts = valueToVolts(y)
        hz = 1000.0/dt
        
        capturedInts.append({"DT": dt, "v": volts, "hz": hz, "now": now})
        
    #print ("Pressed", dt, y, volts, hz, filtered)

# construct an ADS1015 A to D converter
parms = sys.argv
if len(parms) > 1:
    thresholdLow = int(sys.argv[1])
    
if len(parms) > 2:
    thresholdHigh = int(sys.argv[2])
    
adc = Adafruit_ADS1x15.ADS1015()

# setup the interrupt port
GPIO.setmode(GPIO.BCM)
    
GPIO.setup(interruptPort , GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.add_event_detect(interruptPort, GPIO.RISING, callback=buttonPressed, bouncetime=300)

print ("Low=", thresholdLow, "High=", thresholdHigh)
adc.start_adc_comparator(channel, thresholdHigh, thresholdLow, gain=ads1015_gain)
#adc.start_adc(channel, gain=ads1015_gain, data_rate=dataRate)

capturedInts = []
print("WAITING")

time.sleep(20)
print(len(capturedInts))
for event in capturedInts:
    print(event)
exit()


try:
    while True:
        # wait for interrupts
        time.sleep(1)
        value = adc.read_adc(channel, gain=ads1015_gain)
        print ("HI", value)
        #print value
        

except KeyboardInterrupt:
    adc.stop_adc()