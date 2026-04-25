#
#    Handle Status events
#
from Globals import *
import json
#import Display
import Utils
from urllib.parse import urlparse

class StatusDisplay():
    
    def __init__(self, HTTPRequestHandler):
        self.requestHandler = HTTPRequestHandler
        
        try:
            file = open("status.html")
            self.statusFile = file.read()
            file.close
        except:
            self.statusFile = "<br>No status<br>"
    
    def processRequest(self, form):
        rc = None
        return rc
    
    def proccessInput(self, form):
        rc = None
        return rc
       
    def setStatus(self, parms):
        self.requestHandler.defaultHeaders(HTML)
        print (parms[0])
        aDict = urlparse.parse_qs(parms[0])
        for key in aDict.keys():
            STATUS[key] = aDict[key][0]
        self.requestHandler.wfile.write("Status values set")
        
    def getStatus(self, parms):
        self.requestHandler.defaultHeaders(HTML)
        self.requestHandler.wfile.write(json.dumps(STATUS))
        
    def getDisplayInfo(self,parms):
        displayDict = Display.getDisplayInfo()
        self.requestHandler.defaultHeaders(HTML)
        self.requestHandler.wfile.write(json.dumps(displayDict))
        
    def updateNavData(self, status, key):
        data = NAVDATA[key][0]
        stats = NAVDATA[key][1]
        return status.replace("%" + key + "min", str(data['min'])). \
            replace("%" + key + "max", str(data['max'])). \
            replace("%" + key + "now", "??"). \
            replace("%" + key + "mean", str(stats.mode()))
        
    def displayStatus(self, parms):
        self.requestHandler.defaultHeaders(HTML)
        newStatus = self.statusFile
        
        # confert status entries to printable
        quality = {None: "No Quality", "1":"DGPS Off", "2":"DGPS On"}
        printable = {}
        printable["displaytime"] = Utils.fromTime(STATUS["gpstime"])
        #printable["displaylat"] = Utils.fromLocation(STATUS["gpslat"])
        #printable["displaylong"] = Utils.fromLocation(STATUS["gpslong"])
        printable["displaylat"] = Utils.fromLocation(STATUS["gpslat"])
        printable["displaylong"] = Utils.fromLocation(abs(STATUS["gpslong"]))
        #printable["displayquality"] = quality[STATUS["gpsquality"]]
        printable['gpsroute'] = STATUS['navRoute']
        printable['gpsbearingtomark'] = round(STATUS['gpsbearingtomark'], 1)
        # Set the initial values from printable info
        for key in sorted(printable):
            value = str(printable[key])
            search = "%" + key
            newStatus = newStatus.replace(search , value)

        
        # Set the initial values from the CONFIG dictionary
        for key in sorted(STATUS):
            value = str(STATUS[key])
            search = "%" + key
            newStatus = newStatus.replace(search , value)
            
        newStatus = self.updateNavData(newStatus, "stbdUpwind")
        newStatus = self.updateNavData(newStatus, "portUpwind")
        newStatus = self.updateNavData(newStatus, "stbdDownwind")
        newStatus = self.updateNavData(newStatus, "portDownwind")
        newStatus = self.updateNavData(newStatus, "speed")
        
        legdata = ""
        i = 0
        legdata = "<tr>"
        for data in LEGDATA:
            legdata += "<td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%5.1f</td>" % \
                (i+1, LEGDATA[i]['mark'], LEGDATA[i]['stbd'], \
                 LEGDATA[i]['port'], LEGDATA[i]['speed'])
            i += 1
            legdata += "</tr>"

        newStatus = newStatus.replace("%LEGDATA", legdata)
            
        
        return newStatus
        
    # Return the value from a particular display
    #
    def getDisplayValue(self, parms):
        self.requestHandler.defaultHeaders(HTML)
        value = None
        displayName = parms[1]
        value = "Display number %s not found" % displayName
        for displayEntry in DISPLAYS:
            if str(displayEntry[0]) == displayName:
                valueKey = displayEntry[2]
                value = STATUS[valueKey]
                break
            
        return value
    
    def getValueByName(self, parms):
        self.requestHandler.defaultHeaders(HTML)
        value = None
        displayName = parms[1]
        value = "Status name %s not found" % displayName
        if displayName in STATUS.keys():
            value = STATUS[displayName]
            
        return value
        
        
                
        
        
    
      