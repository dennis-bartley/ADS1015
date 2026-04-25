import time
import threading

from Globals import STATUS

def heading(angle):
    if angle < 0:
        return 360 + angle
    if angle > 360:
        return angle - 360
    
    return angle

class RC():
    
    def __init__(self, httpRequestHandler):
        self.requestHandler = httpRequestHandler
        #Buttons.register("Black 2", self.buttonPressed)
        
        try:
            file = open("rc.html")
            self.displayFile = file.read()
            file.close()
        except:
            self.displayFile = "<br>Welcome to PlanxtyPI 3<b/>"
            
            
    def displayRC(self, parms):
        return self.displayFile
    
    def displayIt(self, boatToPin, pinToBoat):
        return self.displayFile.replace("%boatToPin", str(boatToPin)) \
                .replace("%pinToBoat", str(pinToBoat))
    
    
    def displayRCData(self, form):
        wind = 0
        if 'windDirection' in form:
            try:
                wind = int(form['windDirection'].value)
            except:
                # only possibility is conversion error...
                pass
        
        boatToPin = heading(wind - 90)
        pinToBoat = heading(wind + 90)
        
            
        html = self.displayIt(boatToPin, pinToBoat)
    
        self.requestHandler.write(html)
        return ""