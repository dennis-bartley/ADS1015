# Given a course. display the heading distance, and wind angles
#
import traceback
from Globals import *
from GeoPoint import GeoPoint

windPointOfSail = [ [50, "beat"], 
                    [80, "jib reach"],
                    [100, "close reach"],
                    [120, "reach"],
                    [160, "broad reach"],
                    [181, "run"],
                ]

class Course:
    
    def __init__(self, HTTPRequestHandler):
        self.requestHandler = HTTPRequestHandler
        
        try:
            file = open("course.html")
            self.courseFile = file.read()
            file.close()
        except:
            self.displayFile = "<br>Welcome to PlanxtyPI 3<br>"
            
    def getState(self, angle):
        for pos in self.windPointOfSail:
            if amgle < pos[0]:
                return pos[1]
        return "???"
        
    # find the point of sail fiven the apparent wind angle
    def getStatus(self, angle):        
        if angle >= 0:
            tack = 'stbd'
        else:
            tack = 'port'
            
            
        pointOfSail = "wtf"    
        for pos in windPointOfSail:
            if abs(angle) < pos[0]:
                pointOfSail = pos[1]
                break
        
        return "%s tack %s" % (tack, pointOfSail)
            
    def displayCourse(self, params):
        return self.displayIt('S1', 0)
        
    def displayIt(self, course, trueWind):
        
        result = ""
        message = ''
        
        course = course.upper()
        if (course not in ROUTES):
            message = "%s is not a valid course," % course
            
        if trueWind < 0 or trueWind > 360:
            message = message + " True wind must be between 0 and 360"
            
        if (message != ''):
            result = self.courseFile.replace('%course', message)
            result = result.replace('%id', course)
            result = result.replace('%trueWind', str(trueWind))
            return result
            
        route = ROUTES[course]
        waypoints = route[1]
        label = route[0]
        
        html = ""
        totalDistance = 0
        
        for i in range(len(waypoints)-1):
            fromWaypointName = waypoints[i]
            toWaypointName = waypoints[i+1]
            fromLatLon = WAYPOINTS[fromWaypointName]
            toLatLon = WAYPOINTS[toWaypointName]
            fromPt = GeoPoint(fromLatLon[0], fromLatLon[1])
            toPt = GeoPoint(toLatLon[0], toLatLon[1])
            
            (distance, bearing) = fromPt.rangeBearingToPoint(toPt)
            windAngle = trueWind - bearing 
            if (windAngle < 0):
                 windAngle = windAngle + 360
            
            if (windAngle > 180):
                windAngle = windAngle - 360
                
            status = self.getStatus(windAngle)
            totalDistance = totalDistance + distance
                
            print(fromWaypointName, toWaypointName, distance, bearing, windAngle, status)
            html = html + "<tr><td>%s</td><td>%s</td> \
            <td align='center'>%5.2f</td><td align='center'>%.3d</td> \
            <td align='center'>%.3d</td><td>%s</td></tr>" % \
            (fromWaypointName, toWaypointName, distance, bearing, windAngle, status)
            
        return self.courseFile.replace('%course', html). \
            replace('%id', course).\
            replace('%trueWind', str(trueWind)). \
            replace('%totalDistance', "%5.2f" % totalDistance). \
            replace( '%label', label)
    
    def displayCoursePost(self, form):
        
        courseID = 'S1'
        if 'courseID' in form:
            courseID = form['courseID'].value
        
        trueWind = 0
        if 'wind' in form:
            trueWind = form['wind'].value
            
        html = self.displayIt(courseID, int(trueWind))
    
        self.requestHandler.write(html)
        return ""
        
        
                        
            
    

            
            
            
            
            
            
        
        
        
        