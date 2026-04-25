# A count down timer/clock
#
import threading
import Globals
import time

import Buttons

DOUBLECLICKTIME = 1000.0 # 1 second
timerRunning = False # Is the countdown timer running?
lastButtonPress = 0




        
class ClockConfig():
    
    def __init__(self, httpRequestHandler):
        self.requestHandler = httpRequestHandler
    
    def startTimer(self, parms):
        Globals.STATUS["countdowntimer"] = 120
        return "Started"

    
    
class Clock(threading.Thread):
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        Globals.STATUS["Clock"] = 0
        Globals.STATUS["Countdown"] = 10
        Buttons.register("Yellow", self.buttonPressed)
        
        # A method invoked when a button is pressed
    #
    def buttonPressed(self, channel):
        now = time.time() * 1000.0
        try:
            dt = now - Globals.STATUS['clockbutton']
        except Exception as e:
            dt = 0
    
        Globals.STATUS["clockbutton"] = now
        
        if (dt < 2):
            # just noise
            return
        
        if dt < 500:
            print ("Double Click")
            timerRunning = False
        else:
            # start/reset timer
            print ("Single click")
            Globals.STATUS["countdowntimer"] = 5 * 60
        
    def run(self):
        interval = 1
        while not Globals.STATUS['shutdown']:
            Globals.STATUS["Clock"] += 1
            
            countdown = Globals.STATUS["countdowntimer"] -1
            if countdown < 0:
                countdown = 5 * 60
            Globals.STATUS["countdowntimer"] = countdown
                
            startTime = time.time()
            if interval < 0.0:
                interval = .01
            time.sleep(interval)
                
            dt = time.time()-startTime
            interval = 1.0 - (dt - 1.0)

            
            
        
        
        

