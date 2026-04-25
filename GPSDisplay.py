#    Handle GPSX related functions
#
import traceback
import logging
from Globals import *
from GeoPoint import GeoPoint
import Utils
from pickle import NONE

logger = logging.getLogger(__name__)


class GPSDisplay():
    
    def __init__(self, HTTPRequestHandler):
        self.requestHandler = HTTPRequestHandler
        
        self.NauticalToFeet = 6076.1
        self.knotsToFeetPerSecond = self.NauticalToFeet / 3600.0
        
        try:
            file = open("gpsstatus.html")
            self.gpsstatusFile = file.read()
            file.close()
        except:
            self.gpsstatusFile = "<br>Welcome to PlanxtyPI 1<br>"
            
        try:
            file = open("AddWaypoint.html")
            self.waypointFile = file.read()
            file.close()
        except:
            self.waypointFile = "<br>Welcome to PlanxtyPI 2<br>"
            
        try:
            file = open("line.html")
            self.line = file.read()
            file.close()
        except:
            self.line = "<br>Welcome to PlanxtyPI<br>"
            
        self.computeRangeBearingForRoutes()
            
    # Go to a waypoint
    def gotoWaypoint(self, form):

        try:
            waypointName = form["ActivateWaypoint"].value
            print ("WaypointName ", waypointName)
            if waypointName in WAYPOINTS.keys():
                waypoint = WAYPOINTS[waypointName]
                STATUS["waypoint"] = waypointName
                    
                fromPosition = GeoPoint(STATUS['gpslat'], STATUS['gpslong'])
                toPosition = GeoPoint(waypoint[0], waypoint[1])
                (range,bearing) = fromPosition.rangeBearingToPoint(toPosition)
                STATUS['gpsdistancetomark'] = round(range, 3)
                STATUS['gpsbearingtomark'] = round(bearing, 1)
                STATUS['navRoute'] = None
                STATUS['navLeg'] = 0
                rc = "Go to %s heading=%d distance=%.2f" % (waypointName, bearing, range)
                
        except Exception as e:
            print ("Caught ", e)    
                                          
        return "displayStatus"
        
                
            
    # Set the active route
    #
    def activateRoute(self, form):
        try:
            routeName = form['ActivateRoute'].value
            if routeName in ROUTES.keys():
                STATUS["navRoute"] = routeName
                route = ROUTES[routeName]
                print ("Route", route)
                waypointName = route[1][0]
                STATUS["navWpt"] = waypointName
                STATUS["navLeg"] = 0
                STATUS['navigating'] = True
                logger.info("Activate route: %s waypoint: %s" % (routeName, waypointName) )
                
                if STATUS["gpslat"] != "":
                    fromPosition = GeoPoint(STATUS['gpslat'], STATUS['gpslong'])
                    print ("From Position", fromPosition)
                    waypoint = WAYPOINTS[waypointName]
                    print ("WayPoint", waypoint)
                    toPosition = GeoPoint(waypoint[0], waypoint[1])
                    (range,bearing) = fromPosition.rangeBearingToPoint(toPosition)
                    STATUS['gpsdistancetomark'] = round(range, 3)
                    STATUS['gpsbearingtomark'] = round(bearing, 1)     
            return "displayStatus"
            
        except Exception as e:
            rc = "can't set route"
            print ("Exception", e)
            

            
    def projectWaypoint(self, form):
        rc = ""
        
        try:
            fromWptName = form['fromWpt'].value
            if (fromWptName == ""):
                rc = "Specify the From Waypoint"
                self.requestHandler.wfile.write("<br>%s<br>" % rc)
                return
        except:
            rc = "From Waypoint not given"
            self.requestHandler.wfile.write("<br>%s<br>" % rc)
            return
        
        try:        
            distance = float(form['distance'].value)
        except:
            rc = "Invalid distance"
            self.requestHandler.wfile.write("<br>%s<br>" % rc)
            return
        
        try:
            bearing = float(form['bearing'].value)
            if (bearing < 0.0) | (bearing > 360.0):
                rc = "Invaliud bearing"
                self.requestHandler.wfile.write("<br>%s<br>" % rc)
                return
        except:
            rc = "Invalid bearing"
            self.requestHandler.wfile.write("<br>%s<br>" % rc)
            return
            
        wptName = form['projectName'].value
        
        fromWpt = WAYPOINTS[fromWptName]
        
        fromGeo = GeoPoint(fromWpt[0], fromWpt[1])
        newGeo = fromGeo.pointFromRangeBearing(int(distance), int(bearing))
        latLong = newGeo.getLatLong()
        
        WAYPOINTS[wptName] = [newGeo.toString(latLong[0]), newGeo.toString(latLong[1]) ]
        
        rc = wptName + " defined at " + str(newGeo)
    
        return "defineWaypoint"
        
            
    
    def addWaypoint(self, form):
        description = ""
        rc = None
        try:
            wptName = form['WaypointName'].value
        except:
            rc = "Waypoint name is required"
            
        try:
            lat = form['lat'].value
                      
        except:
            rc = "latitude is required"
            
        try:
            long = form['long'].value
        except:
            rc = "longitude is required"
            
        try:
            description = form['description'].value
        except:
            pass
        
        # if no errors were found
        if rc == None:
            WAYPOINTS[wptName] = [lat, long, description]
            rc = "Waypoint saved"
            
        return "defineWaypoint"
            
    def defineWaypoint(self, parms):
        self.requestHandler.defaultHeaders(HTML)
        
        
        html = "<table><tr><th>Waypoint</th><th>Lat</th><th>Long</th><th>Description</th></tr><tr></tr>"
        for wpt in sorted(WAYPOINTS):
            latLong = WAYPOINTS[wpt]
            html += "<tr><td>%s</td><td>%s<K/td><td>%s</td></tr>" % (wpt, latLong[0], latLong[1])
        nameInput = "<input name='WaypointName' type='text' size='6'>"
        latInput="<input name='lat' type='text' size='6' value='%s'>"
        longInput = "<input name='long' type='text' size='6' value='%s'>"
        description="<input name='description' type='text' size='10'>"
        currentLoc = GeoPoint(STATUS['gpslat'], STATUS['gpslong'])
        (latString, longString) = currentLoc.getLatLongString()
        latInput = latInput % latString
        longInput = longInput % longString
        addButton="<input type='submit' id='addWaypoint' value='addWaypoint' name='formName'>"
        
        fromWpt = "<input name='fromWpt', id='fromWpt', type='text' size='6'>"
        distanceInput = "<input name='distance' type='text' size='6'>"
        bearingInput = "<input name='bearing' type='text' size='6'>"
        projectName = "<input name='projectName' type='text' size='10'>"
        projectButton="<input type='submit' id='projectWaypoint' value='projectWaypoint' name='formName'>"
        
        
        activateWaypointList = "<select name='ActivateWaypoint'>"
        selected = ''
        for waypoint in sorted(WAYPOINTS):
            activateWaypointList += "<option%s>%s</option>" % (selected, waypoint)
        activateWaypointList += "</select>"
        activateWaypoint = "<input type='submit' id='gotoWaypoint' value='gotoWaypoint' name='formName'>"
        
        html += "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (nameInput, latInput, longInput, description,addButton)
        html += "<tr></tr>"
        html += "<tr><td>From WP</td><td>Bearing</td><td>Distance</td><td>Projected Name<td></tr>"
        html += "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (fromWpt, bearingInput, distanceInput, projectName, projectButton)
        
        html += "<tr><td>&nbsp</td></tr>"
        html += "<tr><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>%s</td><td>%s</td></tr>" % (activateWaypointList, activateWaypoint)
        html += "</table>"
        
        response = self.waypointFile.replace("%waypoints", html)
        #self.requestHandler.wfile.write(response)
        return response
                
        
    def defineRoute(self, parms):
        rc = None
        return rc
        
    
    def displayRoutes(self, parms):  
        self.requestHandler.defaultHeaders(HTML)
        
        waypointName = STATUS["waypoint"]
        distanceToWpt = "-1.0"
        bearingToWpt = "0"

        
        if waypointName != "":
            waypoint = WAYPOINTS[waypointName]
            print ("From", STATUS["gpslat"], STATUS["gpslong"])
            fromPoint = GeoPoint(STATUS["gpslat"], STATUS["gpslong"])
            print ("To Point", waypoint)
            toPoint   = GeoPoint(waypoint[0], waypoint[1])
            print ("To", waypointName, waypoint[0], waypoint[1])
            (distanceToWpt, bearingToWpt ) = fromPoint.rangeBearingToPoint(toPoint)
            distanceToWpt = round(distanceToWpt,2)
            bearingToWpt = round(bearingToWpt, 1)
        
        routesString = "<table>"
        routes = ROUTES.keys()
        #routes.sort()
        for route in routes:
            waypoints = " ,".join(ROUTES[route][1])
            description = ROUTES[route][0]
            routesString += "<tr> <td> %s: </td> <td> %s </td><td>&nbsp;&nbsp;%s</td> </tr>" % (route, waypoints, description)   
        routesString += "</table>"
        

        activeRoute = STATUS["navRoute"]
        activateList = "<select name='ActivateRoute'>"
        for route in routes:
            if route == activeRoute:
                selected = " selected"
            else:
                selected = ""
                
            activateList += "<option%s>%s</option>" % (selected, route)
        activateList += "</select>"
        
        # Construct a table of bearing/distance between waypoints for the active route
        bearingDistance = ""
        if activeRoute != None:
            bearingDistance =  "<table><tr><th>GeoPoints</th><th>Bearing</th><th>Distance</th></tr>"
            
            wpts = ROUTES[activeRoute][1]
            brgDst = ROUTES[activeRoute][2]
            
            for index in range(len(wpts) - 1):
                distance, bearing = brgDst[index]
                bearingDistance += "<tr><td>%s -> %s</td><td><center>%3.0f</center></td><td><center>%4.2f</center></td></tr>" % (wpts[index], wpts[index+1], bearing, distance)
            bearingDistance += "<table><br>"
        
            
        routeName = STATUS['navRoute']
        if routeName == None:
            routeName = "None"
        newgpsStatus = self.gpsstatusFile.replace("%distanceToMark", str(distanceToWpt)).\
            replace("%bearingToMark", str(bearingToWpt)).\
            replace("%routes", routesString).\
            replace("%aroute", routeName).\
            replace("%activate", activateList).\
            replace("%bearingDistance", bearingDistance).\
            replace("%latitude", Utils.fromLocation( STATUS['gpslat'])).\
            replace('%longitude', Utils.fromLocation(STATUS['gpslong'])).\
            replace('%gpsspeed', str(STATUS['gpsspeed'])).\
            replace('%gpsheading', str(STATUS['gpsheading']))

        return newgpsStatus
        
    def setStartingLine(self, parms):
        print("Set Starting Line")
        self.requestHandler.defaultHeaders(HTML)
      
        (pinLat, pinLong) = STATUS['pin']
        pinLat = 41.0
        pinLong = 87.0
        pin = GeoPoint(pinLat, pinLong)
        boatLat= STATUS['gpslat']
        boatLong = STATUS['gpslong']
        boatLat = 41.01
        boatLong = 87.0
        boat = GeoPoint(boatLat, boatLong)
        print ("BOAT=", boat)
        (range, bearing) = pin.rangeBearingToPoint(boat)
        perpendicular = (bearing + 90) % 360
        reciprocal = (perpendicular + 180) % 360
        diff = NONE
        bias = "unknown"
        if STATUS['truewind']:
            diff = STATUS['truewind'] - perpendicular
            bias = "pin" if diff < 0 else "boat"
            if diff == 0.0:
                bias = "fair"
            
        
        currentLocation = GeoPoint(STATUS['gpslat'], STATUS['gpslong'])        
        
        # Compute bearing/distance/time to pin
        (rangeToPin, bearingToPin) = currentLocation.rangeBearingToPoint(pin)
        
        # compute bearing/distnce/time to boat    
        (rangeToBoat, bearingToBoat) = currentLocation.rangeBearingToPoint(boat)
        
        outstr = self.line
        outstr = self.line.replace('%pinLatLong', str(pin)).replace('%boatLatLong', str(boat))
        
        outstr = outstr.replace("%bearing", str(int(bearing)) )
        outstr = outstr.replace("%perpendicular", str(round(perpendicular,0)) + "&nbsp; / &nbsp;" +  str(round(reciprocal, 0)) )
        outstr = outstr.replace("%boatBearing", str(int(round(bearingToBoat, 0))))
        outstr = outstr.replace("%boatDistance", str(round(rangeToBoat * self.NauticalToFeet , 2)) + " ft")
        outstr = outstr.replace("%pinBearing", str(int(round(bearingToPin,0))))
        outstr = outstr.replace("%pinDistance", str(round(rangeToPin * self.NauticalToFeet , 2)) + " ft")
        outstr = outstr.replace("%bias", bias)
        outstr = outstr.replace("%diff", str(diff))
        
        if range < .25:
            # Print the distance in feet if less than 1/4 mile
            outstr = outstr.replace("%length", str(round(range * self.NauticalToFeet, 0)) +  " ft.")
        else:
            outstr = outstr.replace("%length", str(round(range, 2)) + " nm.")
            
        if range > 0:
            # Convert the distance to feet, and then get the time to sail that distance
            timeToRunLine = (range * self.NauticalToFeet) / (self.knotsToFeetPerSecond * 5.0)
            outstr = outstr.replace("%timeToRunLine", str(round(timeToRunLine,2)))    

        #self.requestHandler.wfile.write(outstr)
        return outstr
        
    # Save the location of the pin
    def pinPing(self, form):
        print ("Pin Ping")
        pin = GeoPoint(STATUS['gpslat'], STATUS['gpslong'])
        STATUS['pin'] = pin.getLatLong()
        print ("Pin: ",STATUS['pin'])
        return "setLine"

    
    def boatPing(self, form):
        print ("boat ping")
        boat = GeoPoint(STATUS['gpslat'], STATUS['gpslong'])
        STATUS['boat'] = boat.getLatLong()
        print ("Boat: ", STATUS['boat'])
        return "setLine"
        
        
    def computeRangeBearingForRoutes(self):
        routes = ROUTES.keys()
        for routeName in routes:
            
            route = ROUTES[routeName]
            rangeBearings = []
            waypoints = route[1]
            fromWpt = waypoints[0]
            for index in range(1,len(waypoints)):
                toWpt = waypoints[index]
                rb = self.computeRangeBearingBetweenWaypoints(fromWpt, toWpt)
                rangeBearings.append(rb)
                fromWpt = toWpt
                
            # Save the range and bearing between marks back to the ROUTES table
            #print(routeName)
            route[2] = rangeBearings
            
        
        
    def computeRangeBearingBetweenWaypoints(self, wptFrom, wptTo):
        fromStr = WAYPOINTS[wptFrom]
        toStr = WAYPOINTS[wptTo]
        wptFrom = GeoPoint(fromStr[0], fromStr[1])
        wptTo = GeoPoint(toStr[0], toStr[1])
        rangeBearing = wptFrom.rangeBearingToPoint(wptTo)
        return rangeBearing
        
        
