#!/usr/bin/python


#
#    A web server for a boat data system. 
#
#from BaseHTTPServer import BaseHTTPRequestHandler,HTTPServer
from http.server import BaseHTTPRequestHandler, HTTPServer
#from urlparse import urlparse
from urllib.parse import urlparse
import cgi
import signal
import sys
from socket import gethostname
from collections import deque
import time
import logging

hostname = gethostname()

import Configuration
import StatusDisplay
from Globals import *
import GPSDisplay
import MagTag
import Course
import Navigate
import Globals
import RC
import logger
from Utils import resetHeadingData, setDateTime

# Sensors/displays
#if hostname.find("Ennis-W7", 0) == -1:
print("***", hostname, hostname.find("Limerick", 0))
if not hostname in ['Limerick', 'Ennis-W7']:
    #import Display
    #import Compass
    import CMPS12
    import Speedo
    import Buttons
    import Calypso

import DisplayConfiguration
import GPSX
import Navigate
import Events
import Utils

import Clock

PORT_NUMBER = 80

# Display and what is shown
DISPLAYS = {}

# List of valid users
VALIDUSERS= {"dbartley": "23994"}


VERBOSE = False

THREADS = []

log = None

class PostHandler(BaseHTTPRequestHandler):
    
    def __init__(self, request, client_address, server):
        #print ("POST", request)
        self.GPSDisplay = GPSDisplay.GPSDisplay(self)
        #self.StatusDisplay = StatusDisplay.StatusDisplay(self)
        self.Config = Configuration.Configuration(self)
        self.DisplayConfig = DisplayConfiguration.Configuration(self)
        self.ClockConfig = Clock.ClockConfig(self)
        self.MagTag = MagTag.MagTag(self)
        self.StatusDisplay = StatusDisplay.StatusDisplay(self)
        self.courseDisplay = Course.Course(self)
        self.navigate = Navigate.Navigation(self)
        self.rc = RC.RC(self)
        self.routingTable = {#"setConfig": self.Config.setConfig, 
                             "getConfig": self.Config.getConfig, 
                             #"saveConfig": self.Config.saveConfig, "loadConfig": self.Config.loadConfig,
                             #"setStatus": self.StatusDisplay.setStatus, 
                             #"getStatus": self.StatusDisplay.getStatus, 
                             #"getDisplayInfo": self.StatusDisplay.getDisplayInfo,
                             "displayStatus":  self.StatusDisplay.displayStatus,
                             "defineWaypoint": self.GPSDisplay.defineWaypoint, 
                             #"showWaypoints": self.GPSDisplay.displayWaypoints,
                             "defineRoute": self.GPSDisplay.defineRoute, 
                             "showRoutes": self.GPSDisplay.displayRoutes, 
                             #"displayConfiguration": self.DisplayConfig.displayConfiguration,
                             #"defineRoute": self.GPSX.defineRoute, 
                             #"defineWaypoint": self.GPSX.defineWaypoint,
                             "help": self.help, 
                             "login": self.login,
                             #"setLine": self.GPSDisplay.setStartingLine,
                             #"startTimer": self.ClockConfig.startTimer,
                             #"getDisplayValue": self.StatusDisplay.getDisplayValue,
                             #"getValueByName" : self.StatusDisplay.getValueByName,
                             "magtagDisplay" : self.magTag,
                             "courseDisplay" : self.courseDisplay.displayCourse,
                             "navigate" : self.navigate.displayNavigation,
                             "resetHeadings": self.resetHeadings,
                             "rc" : self.rc.displayRC,
                             "startLog" : self.startLogging,
                             "stopLog"  : self.stopLogging,
                             #"saveCompassCalibration": self.saveCalibrationStatus,
                             #"resetCompassCalibration": self.resetCalibrationStatus,
                             "setDateTime": self.setDT,
                             "saveWindData": self.saveWindData,
                             #"displayGPS": self.displayGps,
                             "toNextWaypoint": self.toNextWaypoint,
                             }
        
        self.postHandlers = {
                             "ActivateRoute": self.GPSDisplay.activateRoute,
                             "addWaypoint": self.GPSDisplay.addWaypoint, 
                             "projectWaypoint": self.GPSDisplay.projectWaypoint,
                             "gotoWaypoint": self.GPSDisplay.gotoWaypoint,
                             "pinPing": self.GPSDisplay.pinPing,
                             "boatPing": self.GPSDisplay.boatPing,
                             "displaysUpdate": self.DisplayConfig.config, 
                             "DisplayCourse" : self.courseDisplay.displayCoursePost,
                            "login": self.processLogin,
                            "startNavigation": self.navigate.startNavigation,
                            "toNextWaypoint" : self.toNextWaypoint,
                            "rc": self.rc.displayRCData,
                            }
        
        BaseHTTPRequestHandler.__init__(self, request, client_address, server)

    
    # Turn off log messages unless VERBOSE is set
    def log_message(self, format, *args):
        if VERBOSE:
            print (format % args)
        

    def defaultHeaders(self, contentType):
        self.send_response(200)
        self.send_header("Content-type", contentType)
        #self.send_header('transfer-encoding', 'chunked')
        #self.send_header('content-encoding', 'gzip')
        self.end_headers()
        
    # Determine of the session is logged in 
    def isLoggedIn(self):
        return False
    
    # Route requests to the appropriate handler    
    def routeURL(self, path, headers):
        params={'hostname': headers['host']}
        #print ("*** headers: %s\n" % headers)
        #print ("*** PATH",path, headers)
        # look for paramaters passed
        pieces = path.split("?")
        if len(pieces) > 1:
            params = self.parseParams(pieces[1])
            #print("params =", params)
        pieces = pieces[0].split("/")
        #print ("*** Pieces1", pieces[1])
        if pieces[1] in self.routingTable: 
            fn = self.routingTable[pieces[1]]
            # Invoke the handler, passing it the arguments
            pieces[1] = headers['Host']
            #print (pieces)
            params['host'] = headers['host']
            response = fn(params)
            if response != "":
                self.send_response(200)
                self.send_header("Content-type", HTML)
                self.send_header('Content-length', str(len(response)))
                self.end_headers()
                self.write(response)
        else:
            # No handler found, send a 404 response
            self.send_response(404)
            self.send_header('Content-type', HTML)
            self.end_headers()
            self.write("Error 404")
            
        #Handler for the GET requests
    def do_GET(self):
        #print ("Get", self.headers)

        # Route this request to the appropriate handler
        response = self.routeURL(self.path, self.headers)         
        return
    
    def do_POST(self):
        # Parse the form data posted
        #print ("Post", self.headers)
        form = cgi.FieldStorage(
            fp=self.rfile, 
            headers=self.headers,
            environ={'REQUEST_METHOD':'POST',
                     'CONTENT_TYPE':self.headers['Content-Type'],
                     })

        # Begin the response
        #self.send_response(200)
        #self.end_headers()
        
        # Echo back information about what was posted in the form
        rc = "updated"
        #print (form)
        name = form["formName"].value
        
        
    
        if name in self.postHandlers:
            fn = self.postHandlers[name]
            rc = fn(form)
                        # after processing the request, go to the proper display
            #print ("Return from Post Handler", rc)
            
            if not rc or rc == "" or rc not in self.routingTable:
                rc = "help"
            
            # after processing the request, go to the proper display
            fn = self.routingTable[rc]
            # Invoke the handler, passing it the arguments
            #pieces[1] = headers['Host']
            #print (pieces)
            #print ("Invoking handler")
            response = fn([self.headers['Host']])
            if response != "":
                self.send_response(200)
                self.send_header('Content-type', HTML)
                
                self.end_headers()

                self.write(response)

            
            
        else:
            print ("Can't find handler for ", name)
            self.send_response(404)
            self.end_headers()
         
    # parse a comma separated list of key/value pairs into a dictionary
    def parseParams(self, params):
        result = {}
        pieces = params.split(',')
        for parm in pieces:
            keyValue = parm.split('=')
            if len(keyValue) == 2:
                result[keyValue[0]] = keyValue[1]
                       
        return result
        

    def processLogin(self, form):
        try:
            user =  form["UserName"].value
            if user in VALIDUSERS:
                if VALIDUSERS[user] == form["Password"].value:
                    rc = "Credentials accepted"
                    # This doesn't seem to keep the username around for a session
                    self.headers["username"] = user

                else:
                    rc = "Invalid user/password 1"
            else:
                rc = "Invalid user/password 2"
                
        except Exception as e:
            print ("Exception", e)
            rc = "Invalid users/password 3"
            
        self.write("<br>%s<br>" % rc)
        

    def setDT(self, parms):
        if Globals.STATUS['gpsquality'] in {"1","2"}:
            result = setDateTime(Globals.STATUS['gpsdate'], Globals.STATUS['gpstime'])
            return "Date/Time set"
        else:
            return "Date/Time not set. No GPS lock"
    
    def saveWindData(self, parms):
        calypso.saveWindData()
        return "OK"
        
    def displayGps(self, parms):
        adeque = deque()
        Globals.GPSOUTPUT.append(adeque)
        try:
            sentence = adeque.popleft()
            self.write(sentence)
        except Exception as e:
            time.sleep(1)
        
        
            
        
    def index(self,parms):
        self.defaultHeaders(HTML)
        self.write(indexFile)
        
    def login(self, parms):
        self.defaultHeaders(HTML)
        self.write(loginFile)
        
    def help(self, parms):
        # Add the Host and port
        host = "http://" +  parms['host'] if 'host' in parms else "unknown"
        self.defaultHeaders(HTML)
        self.write("<br>Commands are:<br><br>")
        for key in self.routingTable.keys():
            self.write("&nbsp;&nbsp;&nbsp <a href='%s/%s'>%s</a><br>" % (host,key, key))
        return ""
    
    def resetHeadings(self, parms):
        self.defaultHeaders(HTML)
        self.write("DONE")
        resetHeadingData()
        print("*** headings reset")
        return ""
        
    def saveCalibrationStatus(self, parms):
        if hostname.find("Ennis-W7", 0) == -1:
            CMPS12.saveCalibrationStatus()
            return "Done"
        return "Can't do"
    
    def resetCalibrationStatus(self, parms):
        if hostname.find("Ennis-W7", 0) == -1:
            CMPS12.resetCalibrationStatus()
            return "Done"
        return "Can't do"
    
    def magTag(self, parms):
        text = MagTag.getMagTagData(parms)
        #print('Mag Tge response', text)
        self.send_response(200)
        self.send_header('Content-type','text/plain; charset=utf-8')
        self.send_header('Content-length', str(len(text)))
        self.end_headers()
        self.write(text)
        return ""
    
    def startLogging(self, parms):
        print("Server start logging")
        return log.startLogging(parms)
        
    def stopLogging(self, parms):
        print("Server stop logging")
        return log.stopLogging(parms)
    
    def toNextWaypoint(self, parms):
        if STATUS['navigating']:
            Utils.toNextWaypoint()
            return "Done"
        else:
            return "Not Navigating"
        
    def write(self, obj):
        if obj:
            self.wfile.write(obj.encode("utf-8"))
            
            
                             
            #except:
            #    self.wfile.write(obj)

    
    """      
    def favicon(self, parms):
        if iconFile:
            self.requestHandler.defaultHeaders(JPEG)
            self.send_header('Content-type', 'image/jpeg')
            self.wfile.write(iconFile)   
    """                 


def signal_handler(signal, frame):
        print('You pressed Ctrl+C!')
        
        # Tell the threads to shut down
        STATUS['shutdown'] = True
        sys.exit(0)

# Start of main Server program    
args = sys.argv

for arg in args:
    if arg == "-c":
        STATUS["enableCalypso"] = True
    else:
        # It might be a confige option
        pair = arg.split("=")
        if len(pair) > 1:
            print("Setting ", pair[0], " to ", "pair[1]")
            Globals.CONFIG[pair[0]] = pair[1]
            
logname = Globals.CONFIG['name'] + '.log'
logging.basicConfig(format='%(asctime)s %(levelname)s:%(message)s', filename=logname, 
                    datefmt='%Y-%m-%d %H:%M:%S', level=logging.DEBUG)
logging.info("Starting Server")
try:
    # Get some base HTML
    #
    try:
        file = open("config.html")
        configFile = file.read()
        file.close()
    except:
        configFile = "<br>No Config</br>"
        
    try:    
        file = open("index.html")
        indexFile = file.read()
        file.close
    except:
        indexFile = "<br>Welcome to PlanxtyPI<br>"
        
    try:
        file = open("login.html")
        loginFile = file.read()
        file.close()
    except:
        loginFile = "<br>Welcome to PlanxtyPI<br>"
        

        

    signal.signal(signal.SIGINT, signal_handler)

    # If we're not running on the test system, start the threads for sensors
    #
    if not hostname in ['Limerick', 'Ennis-W7']:
        #display = Display.Display('Display 1')
        #THREADS.append(display)
        
        compass = CMPS12.Compass('Compass 1')
        #THREADS.append(compass)
        
        buttons = Buttons.Buttons('Buttons 1')
        THREADS.append(buttons)
        
        gps = GPSX.GPSX("GPS 1")
        THREADS.append(gps)
        
        speedo = Speedo.Speedo("Knotmeter 1")
        #THREADS.append(speedo)

        clock = Clock.Clock("Clock 1")
        #THREADS.append(clock)
        
        calypso = Calypso.Calypso("Anemometer 1")
        #THREADS.append(calypso)
        print("Enable Calypso", STATUS['enableCalypso'])
        if STATUS['enableCalypso']:
            calypso.connect()
        
    log = logger.Log("Log 1")
    THREADS.append(log)
        
    magtagWriter = MagTag.Writer("Magtag 1")
    #THREADS.append(magtagWriter)
        
    navigator = Navigate.Navigator('Navigator', None)
    THREADS.append(navigator)
    
    cron = Events.Events('CRON Scheduler')
    #THREADS.append(cron)
            
    for thread in THREADS:
        print ("Starting " + thread.name)
        thread.start()


    #Create a web server and define the handler to manage the
    #incoming request
    server = HTTPServer(('', PORT_NUMBER), PostHandler)
    print ('Started httpserver on port ' , PORT_NUMBER)
    
    #Wait forever for incoming htto requests
    server.serve_forever()

except KeyboardInterrupt:
    print ('^C received, shutting down the web server')
    server.socket.close()
    logging.info("Shutting down")
    STATUS['shutdown'] = True