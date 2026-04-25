import threading
import time
import RPi.GPIO as GPIO
import Adafruit_ADS1x15
import sys

lastPressed = 0
button = 5

def buttonPressed(channel):
    name =  "Unknown"
    timeNow = time.time() * 1000
    if lastPressed != 0:
        dt = timeNow - LastPressed
        print ("dt = ", dt)
        
    lastPressed = timeNow
    
    print ("Button %s pressed channel=%d" % (name, channel))
    
class SpeedoInterrupt(threading.Thread):
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        print ("Initialzing buttons")
        
        GPIO.setmode(GPIO.BCM)

        # Enable the interrupt

        GPIO.setup(button, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        GPIO.add_event_detect(button, GPIO.RISING, callback=buttonPressed, bouncetime=300)
        

    def run(self):
        while not STATUS['shutdown']:
            # Nothing to really do... events are handled by the call back
            time.sleep(2)
            
lastInterruptTime = 0
adc = 0

def leadingEdge(channel):
    global lastInterruptTime
    timeNow = time.time()
    delta = timeNow - lastInterruptTime
    lastInterruptTime = timeNow
    data = adc.get_last_result()
    print (delta, data)
    
            
if __name__ == "__main__":
    
   adc = Adafruit_ADS1x15.ADS1115()
   GAIN = 1
   
   GPIO.setmode(GPIO.BCM)

   GPIO.setup(13, GPIO.IN, pull_up_down=GPIO.PUD_UP)
   GPIO.add_event_detect(13, GPIO.FALLING, callback=leadingEdge, bouncetime=2)
   
   time.sleep(5)
   
   adc.start_adc_comparator(0,  # Channel number
                         #1000, 500,  # High threshold value, low threshold value
                         2500, 1000,  # High threshold value, low threshold value
                         active_low=True, traditional=True, latching=False,
                         num_readings=1, gain=GAIN)
   
   try:
       while True:
           #data = adc.read_adc(0, gain=GAIN)
           #data = adc.get_last_result()
           #print data
           time.sleep(.1)
   except:
       adc.stop_adc()
       sys.exit(0)


            