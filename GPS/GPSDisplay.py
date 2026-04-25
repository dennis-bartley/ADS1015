
#from BaseHTTPServer import BaseHTTPRequestHandler,HTTPServer
#from Server import ROUTES, STATUS, HTML


class GPSDisplay():
    
    def __init__(self):
        try:
            file = open("gpsstatus.html")
            self.gpsstatusFile = file.read()
            file.close()
        except:
            self.gpsstatusFile = "<br>Welcome to PlanxtyPI<br>"
    
    def defineWaypoint(self):
        rc = None
        return rc
        
    def defineRoute(self):
        rc = None
        return rc
        
    def displayStatus(self):
        rc = None
        return rc
    
    def displayRoutes(self, parms):    
        self.defaultHeaders(HTML)
        
        routesString = "<table>"
        for route in ROUTES.keys():
            waypoints = " ,".join(ROUTES[route])
            routesString += "<tr> <td> %s: </td> <td> %s </td> </tr>" % (route, waypoints)   
        routesString += "</table>"
        

        activeRoute = STATUS["gpsroute"]
        activateList = "<select name='ActivateRoute'>"
        for route in ROUTES.keys():
            if route == activeRoute:
                selected = " selected"
            else:
                selected = ""
                
            activateList += "<option%s>%s</option>" % (selected, route)
        activateList += "</select>"
        
        # Construct a table of bearing/distance between waypoints for the active route
        bearingDistance = ""
        if activeRoute != "None":
            bearingDistance =  "<table><tr><th>GeoPoint</th><th>Bearing</th><th>Distance</th></tr>"
            wpts = ROUTES[activeRoute]
            
            for wp in wpts:
                bearingDistance += "<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (wp, "1", "091")
            bearingDistance += "<table><br>"
        
            
        newgpsStatus = self.gpsstatusFile.replace("%routes", routesString).\
            replace("%aroute", STATUS["navRoute"]).\
            replace("%activate", activateList).\
            replace("%bearingDistance", bearingDistance)
            
    
        self.wfile.write(newgpsStatus)
            
            
        
        