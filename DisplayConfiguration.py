#
# Configure the displays
#    What is displayed where, the address of the display
#

import Globals
import Buttons

class Configuration():
    
    def __init__(self, httpRequestHandler):
        self.requestHandler = httpRequestHandler
        
        #Buttons.register("Black 2", self.buttonPressed)
        
        try:
            file = open("displayConfiguration.html")
            self.displayFile = file.read()
            file.close()
        except:
            self.displayFile = "<br>Welcome to PlanxtyPI 3<br>"
            
    # Switch display 0
    def buttonPressed(self, channel):
        print ("button rotate display")
        Globals.DISPLAYS[0][2] = "rangebearing"
        
            
    # handle a post from the config form
    def config(self, form):
        self.requestHandler.defaultHeaders(Globals.HTML)
        
        # Run through all of the displays...
        # See if there is an entry for each display
        #
        #    Theoretically, one should lock the display dictionary over this
        #    Update operation
        #
        for display in Globals.DISPLAYS:
            id = str(display[0])
            try:
                which = form[id]
                display[2]=which.value
                where = form["%swhere" % id]
                #display[3] = where.value
            except Exception as e:
                print ("Exceptuon", e)
                print ("Cant find value for ", id)
        
    # Construct the page for displaying the Display's configuration
    #
    def displayConfiguration(self, parms):
        self.requestHandler.defaultHeaders(Globals.HTML)
        print ("Display Config")
        html = "<table><tr><th>ID</th><th>address</th><th>Value</th><th>Where</th></tr><tr></tr>"
        
        for display in Globals.DISPLAYS:
            if display[1] == 0:
                address = "disabled"
            else:
                address = "%xx" % display[1]
            html += "<tr><td>%d</td><td>%s</td><td>" % (display[0], address)
            html += "<select name=%d>" % (display[0])
            for possibleDisplay in Globals.DISPLAYS:
                selected = ""
                if possibleDisplay[2] == display[2]:
                    selected = "selected"
                html += "<option %s value='%s'>%s</option>" % (selected, possibleDisplay[2], possibleDisplay[2]) 
            html += "</select>"
            
            html += "</td><td><input type='text' name='%dwhere' value='%s'></td></tr>" % (display[0],display[3])
            
        html += "</table>"
        print ("replacing")
        text = ""
        try:
            text = self.displayFile.replace("%displays", html)
        except Exception as e:
            print ("Caught ", e)
        
        #self.requestHandler.wfile.write(text)
        return text
        