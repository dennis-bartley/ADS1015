#    Populatate the display with their appropriate values
import abc
import Globals
import threading
import time
import traceback
from GPSX import decimalToHHMM


from Adafruit_LEDBackpack.Adafruit_7Segment import SevenSegment
# A Base class for displays
#  
class AbstractDisplayType():
    
    # Constructor
    def __init__(self):
        pass
        
    # Return a value 
    def getValue(self):
        raise NotImplementedError()
    
    # Return true if there should be a colon between the 2nd and 3rd digits (like a clock)
    @abc.abstractmethod
    def hasColon(self):
        return False
    
    # Return true if there should be a decimal point after this digit (0-3)
    @abc.abstractmethod
    def isDot(self, digit):
        return False
    
    # Return true if the digit is blank (no segments lit)
    def isBlank(self, digit):
        return False
    
    # Return true if the digit should be a negative sign
    def isNegative(self, digit):
        return False
    
    # A safe function to return a value from the Status dictionary
    def valueFromStatus(self, key):
        try:
            return  Globals.STATUS[key]
        except:
            return 8888
        
# Classes for each display type
#

class   GpsLat(AbstractDisplayType):
    def getValue(self):
        lat = self.valueFromStatus("gpslat")
        #lat =0.0
        (hours, minutes) = decimalToHHMM(lat)
        return hours*100 + minutes
    
    def hasColon(self):
        return True
    
class   GpsLong(AbstractDisplayType):
    def getValue(self):
        long = -self.valueFromStatus("gpslong")
        #long = 0.0
        (hours, minutes) = decimalToHHMM(long)
        return hours*100 + minutes
        
    
    def hasColon(self):
        return True
    
class  BoatSpeed(AbstractDisplayType):
    def getValue(self):
        return self.valueFromStatus("boatspeed")*100 
    
    # set a decimal after the 2nd digit  ( 01.34 )
    def isDot(self, digit):
        return digit == 2
    
class   GpsSpeed(AbstractDisplayType):
    def getValue(self):
        return self.valueFromStatus("gpsspeed")
    
    # set a decimal after the 2nd digit  ( 01.34 )
    def isDot(self, digit):
        return digit == 2
    
class   GpsHeading(AbstractDisplayType):
    def getValue(self):
        return self.valueFromStatus("gpsheading")
    
    def isBlank(self, digit):
        return (digit == 0)
        
    
class   BearingToMark(AbstractDisplayType):
    def getValue(self):
        return round(self.valueFromStatus("gpsbearingtomark"), 1)
    
    def isBlank(self, digit):
        return (digit == 0)
    
class   DistanceToMark(AbstractDisplayType):
    def getValue(self):
        return self.valueFromStatus("gpsdistancetomark")*100
    
    # set a decimal point after the 2nd digit ( 12.35 )
    def isDot(self, digit):
        return digit == 2
        
    
class   CompassHeading(AbstractDisplayType):
    def getValue(self):
        return self.valueFromStatus("boatheading")
    
    def isBlank(self, digit):
        return (digit == 0)

#Time of day clock
class   Clock(AbstractDisplayType):
    def getValue(self):
        return self.valueFromStatus("timeofday")
    
    def hasColon(self):    
        return True
    
# A countdown timer
class   Timer(AbstractDisplayType):
    def getValue(self):
        x = self.valueFromStatus("countdowntimer")
        minutes  = int(x/60)
        seconds= x % 60
        return int(minutes * 100 + seconds)
    
    def hasColon(self):
        return True
    
class   Pitch(AbstractDisplayType):
    def getValue(self):
        self.value = self.valueFromStatus("pitch")
        return abs(self.value)
    
    def isNegative(self, digit):
        return ((digit == 0) & (self.value < 0))
    
    def isBlank(self, digit):
        return digit == 0
        
    
class   Heel(AbstractDisplayType):
    def getValue(self):
        self.value = self.valueFromStatus("heelangle")
        return abs(self.value)
    
    def isNegative(self, digit):
        return ((digit == 0) & (self.value < 0))
    
    def isBlank(self, digit):
        return digit == 0
    
# Range and bearing to mark will swap between range and bearing
#
class   RangeBearingToMark(AbstractDisplayType):  
    def __init__(self):
        self.count = 0
        
    def getValue(self):
        self.count += 1
        if (self.count % 2) == 0:
            self.value = int(self.valueFromStatus("gpsbearingtomark"))
        else:
            self.value = int(self.valueFromStatus("gpsdistancetomark") * 100)
        return self.value
            
    def isDot(self, digit):
        if (self.count % 2) == 0:
            return False
        else:
            return digit == 2
        
    def isBlank(self, digit):
        if (self.count % 2) == 0:
            return (digit == 0)
        else:
            return False
        
class   TimeMinutesSeconds(AbstractDisplayType):

    def getValue(self):
        try:
            # The time is a string in the format: hhmmss.ss
            # Display only minutes/seconds
            time = Globals.STATUS['gpstime']
            self.value = int(time[2:6])
            return self.value
        except:
            return 9999
        
    def hasColon(self):
        return True
        
        

        

displayTypes = {"boatheading": CompassHeading(), 
                "boatspeed": BoatSpeed(), 
                "timer": Timer(), 
                "gpsbearingtomark": BearingToMark(), 
                "gpsdistancetomark": DistanceToMark(),
                "countdowntimer": Timer(),
                "pitch": Pitch(),
                "heel": Heel(),
                "rangebearing": RangeBearingToMark(),
                "gpstime": TimeMinutesSeconds(),
                "gpsheading": GpsHeading(),
                "gpsspeed": GpsSpeed(),
                "lat": GpsLat(),
                "long": GpsLong(), }     


#
# For all active displays, get the value of each one as a character string
#
# Return a dictioniory where the key is the display name
#
def getDisplayInfo():
    dict = {}
    for display in Globals.DISPLAYS:
        location = display[3]
        displayType = display[2]
        #print ("Location", location, " Display type", displayType)
        if displayType in displayTypes.keys():
            displayer = displayTypes[displayType]
            value = str(displayer.getValue())
            #print ("Value", value)
            dict[location] = (display[2], value)
        
    return dict
    

# A display driver...
#
# Using an Adafruit 7 segment display with backpack. A single GPIO port can drive up to 8 displays.
#
# Set the value for each of the displays
# based on the configuration in Globals.Displays
#
#    Each display configuration has: display #, display address, display value, SevenSegment object for that display
#
class Display(threading.Thread):
    
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        
        # Set up the SevenSegment objects for each configured display
        for display in Globals.DISPLAYS:
            try:
                if (display[1] != 0):
                    display[4] = SevenSegment(address= display[1])
                    #display[4].setBrightness(14)
                    print ("Initialized " + display[2], display[3])
            except:
                print ("Unable to initialize " + display[2])
                display[1] = 0

    def run(self):
        # bang out the least significant digit first
        displayIndex = [4, 3, 1, 0]
        
        # a blank digit (no segments lit)
        blank = 0
        minus = 64
        
        while not Globals.STATUS['shutdown']:
            time.sleep(Globals.CONFIG["DisplayUpdate"])
            
            # Update each display
            #
            for display in Globals.DISPLAYS:
                # If the display is enabled
                if (display[1] != 0):
                    # Get the value configured for this display...
                    # A string of 4 characters
                    try:
                        displayer = display[2]
                        #print (displayer)
                        if (displayer in displayTypes.keys()):
                            displayType = displayTypes[display[2]]
                            xvalue = displayType.getValue()
                            if type(xvalue) is str:
                                value = int(xvalue)
                            else:
                                value = xvalue
    
                            for index in range(0,4):
                                # The 4th element in a display is a SevenSegment object
                                digit = int(value % 10)
                                if displayType.isNegative(displayIndex[index]):
                                    rc = display[4].writeDigitRaw(displayIndex[index], minus)
                                    
                                elif displayType.isBlank(displayIndex[index]):
                                    rc = display[4].writeDigitRaw(displayIndex[index], blank)
                                    
                                else:
                                    try:
                                        #print (value, digit, index)
                                        rc = display[4].writeDigit(displayIndex[index], digit, dot=displayType.isDot(index))
                                    except:
                                        print ("HI")
                                        print (traceback.print_exc())
                                value = value / 10
                                
                                # This display is not working, turn it off
                                if (rc == -1):
                                    print ("Display at address %xx : %s is not working, disabled" % (display[1], display[3]))
                                    display[1] = 0
    
                                    break
                                
                            
                            # Turn the colon on or off appropriately
                            rc = display[4].setColon(displayType.hasColon())
                        else:
                            print ("Cant find displayer for", displayer)
                    except Exception as e:
                        print (traceback.print_exc())
                        print ("Caught exception", e)
                        
        # finish up:w
        
        clearDisplays()

# Reset all of the displays to blank           
def clearDisplays():
    blank = 0
    for display in Globals.DISPLAYS:
        if display[1] != 0:
            for index in [0, 1, 3, 4]:
                display[4].writeDigitRaw(index, blank)
        
# Test the display                
if __name__ == "__main__":
    values = [1111, 2222, 3333, 4444, 5555, 6666, 7777, 8888, 9999, 3141]
    blank = 0
    
    try:
        display = SevenSegment(address = 0x70)
        
        while True:
            for value in values:
                index = [4, 3, 1, 0]
                for digit in range(0,4):
                    display.writeDigit(index[digit], value % 10)
                    value = value / 10
                time.sleep(1)
            
    except Exception as e:
        print ("Exception", e) 
        
        
    except KeyboardInterrupt:
        display.writeDigitRaw(0, blank)
        display.writeDigitRaw(1, blank)
        display.writeDigitRaw(3, blank)
        display.writeDigitRaw(4, blank)
        
                                