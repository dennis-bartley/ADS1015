#
#   Process button presses
#
import threading
import time
#import RPi.GPIO as GPIO
from Globals import BUTTONS, STATUS
from socket import gethostname

hostname = gethostname()
if hostname.find("Limerick", 0) != 0:
    import RPi.GPIO as GPIO


# Pins for buttons
#
# 3 = Common
# 1 = red
# 2 = Black 1
# 5 = Yellow
# 6 = Green
# 7 = Black 2


# A callback function invoked asynchronously when button was pressed... notify the appropriate handler
#
def buttonPressed(channel):
    name =  "Unknown"
    for buttonName in BUTTONS:
        button = BUTTONS[buttonName]
        if (channel == button[0]):
            name = button
            if (button[1] != None):
                button[1](channel)
                break
    print ("Button %s pressed channel=%d" % (name, channel))
            
            
def register(name, method):
    try:
        button = BUTTONS[name]
        print (button)
        if button[1] == None:
            button[1] = method
        else:
            print ("Button %s is already registered" % n)
    except Exception as e:
        print ("No %s button found" % name, e.message)
        
class Buttons(threading.Thread):
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        print ("Initialzing buttons")
        
        GPIO.setmode(GPIO.BCM)

        # Enable the buttons
        for buttonName in BUTTONS:
            button = BUTTONS[buttonName]
            GPIO.setup(button[0], GPIO.IN, pull_up_down=GPIO.PUD_UP)
            GPIO.add_event_detect(button[0], GPIO.RISING, callback=buttonPressed, bouncetime=300)
            

    def run(self):
        while not STATUS['shutdown']:
            # Nothing to really do... events are handled by the call back
            time.sleep(2)
            
        # Clean up
        #
        #for button in BUTTONS:
        #    GPIO.remove_event_detect(button[0])
            
        time.sleep(1)
            
            
# Test out button presses
def testButtonPressed(channel):
    buttonName = "Unknown button"
    for button in testButtons:
        if channel == button[1]:
            buttonName = button[0]
            break
        
    print ("Button Pressed", channel, buttonName)
  
#
if __name__ == "__main__":
    
    testButtons = [["Red", 13,None], ["Yellow", 19,None], ["Green", 26,None], ["Black 1", 16, None], ["Black 2", 20, None] ]
    GPIO.setmode(GPIO.BCM)


    # Enable the buttons
    for button in testButtons:
        GPIO.setup(button[1], GPIO.IN, pull_up_down=GPIO.PUD_UP)
        GPIO.add_event_detect(button[1], GPIO.RISING, callback=testButtonPressed, bouncetime=300)
        
    time.sleep(60)
    
    