#
#    Handle configuration events
#
from Globals import *
import threading
import json
from datetime import datetime
from urllib.parse import urlparse

class Configuration(): 
    
    def __init__(self, HTTPRequestHandler):
        self.requestHandler = HTTPRequestHandler
        
        try:
            file = open("config.html")
            self.configFile = file.read()
            file.close()
        except:
            self.gpsstatusFile = "<br>Welcome to PlanxtyPI 1<br>"

    
        # Set the configuration values 
    #  
    def setConfig(self, parms):
        boolValues = {"true": True, "yes": True, "y": True, "1": True,
                      "false": False, "no": False, "n": False, "0": False}
        self.requestHandler.defaultHeaders(HTML)
        if self.isLoggedIn():
            # No parameters, serve up the config HTML
            if len(parms) == 0:
                newConfig = str(self.configFile)
    
                
                # Set the initial values from the CONFIG dictionary
                for key in CONFIG.keys():
                    value = str(CONFIG[key])
                    search = "%" + key
                    newConfig = newConfig.replace(search , value)
                    
                self.requestHandler.wfile.write(newConfig)
                
            else:
                for key in parms:
                    if key != "host":
                        value = parms[key]
                        try:
                            CONFIG[key] = float(value)
                            print("Set float")
                        except:
                            if value.lower() in boolValues:
                                CONFIG[key] = boolValues[value.lower()]
                            else:
                                # not a number or bool, just set the value
                                print("Not bool")
                                CONFIG[key] = value
                                
                return "Config values set"
        
        else:
            #self.wfile.write("You are not authorized to update the configuration")
            return "You are not authorized to update the configuration"

        
    def getConfig(self, parms):
        self.requestHandler.defaultHeaders(HTML)
        now = datetime.now()
        return now.strftime("%m/%d/%Y, %H:%M:%S") + "\n" + json.dumps(CONFIG) + json.dumps(STATUS)
        
    def isLoggedIn(self):
        return True
    
    def saveConfig(self, parms):
        aFile = open("planxty.config", "w")
        obj = {'CONFIG': CONFIG, 'WAYPOINTS': WAYPOINTS, 'ROUTES': ROUTES}

        aFile.write(json.dumps(obj))
        return "Done"
        
    
    def loadConfig(self, parms):
        aFile = open("planxty.config", "r")
        obj = aFile.read()
        obj = json.loads(obj)
        CONFIG = obj['CONFIG']
        WAYPOINTS = obj['WAYPOINTS']
        ROUTES = obj['ROUTES']
        
        return "Goodbye World"

      