from Stats import rollingMean


# A waypoint is an name: [id, description, [lat, long]] 
WAYPOINTS = {"SA7":["41 51.1748", "-87 33.4083"],
             "SA3":["41 54.33", "-87 32.38"],
             "R1": ["41 52.26", "-87 33.41"],
             "R2": ["41 51.94", "-87 32.37"],
             "R3": ["41 51.17", "-87 31.95"],
             "R4": ["41 50.40", "-87 32.37"],
             "R5": ["41 50.08", "-87 33.41"],
             "R6": ["41 50.408", "-87 34.445"],
             "R7": ["41 51.1702", "-87 34.8208"],
             "R8": ["41 51.94", "-87 34.44"],
             "R":  ["41 45.60", "-87 28.03", "Northeast Shoal Lighted Buoy (Light List # 19790)"],
             "D":  ["41 46.17", "-87 23.45", "Indiana Shoal Buoy #2 (Light List # 19785)"],
             "C":  ["41 48.41", "-87 32.08", "Clemson Shoal Lighted Bell (Light List # 19910)"],
             "Burnham": ["41 51.1058", "-87 36.5271", "Burnham Harbour"],
             "EI14": ["41 51.7180", "-87 36.6367", "Slip EI14"],
             "1144": ["41 52.0394", "-87 47.1788", "1144 Gunderson, Oak Park, Il."],
             "Calumet": ["41 44.1789", "-87 30.4317"],
             "Crowleys": ["41 43.2972", "-87 32.5374"],
             "O'Brian Locks": ["41 39.1633", "-87 34.1116"],
             "Clemson": ["41 48.41", "-87 32.08"],
             "Hustle": ["41 51.20", "-87 30.10"],
             "South Breakwater": ["41 52.8108", "-87 35.4322"],
             "Four Mile Crib": ["41 52.38", "-87 32.75"],
             }

# a route is an name,  [id, description, [waypoints], [(distance, bearing to next wpt)]]
#
ROUTES = {
          "BC1":["Beer Can N",  ["SA7", "R1", "R8", "R6", "R5", "SA7"],[]],
          "BC2":["Beer Can NE", ["SA7", "R2", "R1", "R7", "R6", "SA7"],[]],
          "BC3":["Beer Can E",  ["SA7", "R3", "R2", "R8", "R7", "SA7"],[]],
          "BC4":["Beer Can SE", ["SA7", "R4", "R3", "R1", "R8", "SA7"],[]],
          "BC5":["Beer Can S",  ["SA7", "R5", "R4", "R2", "R1", "SA7"],[]],
          "BC6":["Beer Can SW", ["SA7", "R6", "R5", "R3", "R2", "SA7"],[]],
          "BC7":["Beer Can W",  ["SA7", "R7", "R6", "R4", "R3", "SA7"],[]],
          "BC8":["Beer Can NW", ["SA7", "R8", "R7", "R5", "R4", "SA7"],[]],
          
          "BS1":["short Beer Can N",  ["SA7", "R1", "R8", "R6", "SA7"],[]],
          "BS2":["short Beer Can NE", ["SA7", "R2", "R1", "R7", "SA7"],[]],
          "BS3":["short Beer Can E",  ["SA7", "R3", "R2", "R8", "SA7"],[]],
          "BS4":["short Beer Can SE", ["SA7", "R4", "R3", "R1", "SA7"],[]],
          "BS5":["short Beer Can S",  ["SA7", "R5", "R4", "R2", "SA7"],[]],
          "BS6":["short Beer Can SW", ["SA7", "R6", "R5", "R3", "SA7"],[]],
          "BS7":["short Beer Can W",  ["SA7", "R7", "R6", "R4", "SA7"],[]],
          "BS8":["short Beer Can NW", ["SA7", "R8", "R7", "R5", "SA7"],[]],
          
          "BWL1":["w/l beer can N",  ["SA7", "R1", "SA7"], []],
          "BWL2":["w/l beer can NE", ["SA7", "R2", "SA7"], []],
          "BWL3":["w/l beer can E",  ["SA7", "R3", "SA7"], []],
          "BWL4":["w/l beer can SE", ["SA7", "R4", "SA7"], []],
          "BWL5":["w/l beer can S",  ["SA7", "R5", "SA7"], []],
          "BWL6":["w/l beer can SW", ["SA7", "R6", "SA7"], []],
          "BWL7":["w/l beer can W",  ["SA7", "R7", "SA7"], []],
          "BWL8":["w/l beer can NW", ["SA7", "R8", "SA7"], []],
          
          "O1":["Triangle w/l N",  ["SA7", "R1", "R7", "R5", "R1", "R5", "SA7"],[]],
          "O2":["Triangle w/l NE", ["SA7", "R2", "R8", "R6", "R2", "R6", "SA7"],[]],
          "O3":["Triangle w/l E",  ["SA7", "R3", "R1", "R7", "R3", "R7", "SA7"],[]],
          "O4":["Triangle w/l SE", ["SA7", "R4", "R2", "R8", "R6", "R8", "SA7"],[]],
          "O5":["Triangle w/l S",  ["SA7", "R5", "R3", "R1", "R5", "R1", "SA7"],[]],
          "O6":["Triangle w/l SW", ["SA7", "R6", "R4", "R2", "R6", "R2", "SA7"],[]],
          "O7":["Triangle w/l W",  ["SA7", "R7", "R5", "R3", "R7", "R3", "SA7"],[]],
          "O8":["Triangle w/l NW", ["SA7", "R8", "R6", "R4", "R8", "R4", "SA7"],[]],
          
          "P1":["Long Trap N",  ["SA7", "R1", "R8", "R6", "R8", "R6", "R5", "SA7"],[]],
          "P2":["Long Trap NE", ["SA7", "R2", "R1", "R7", "R1", "R7", "R6", "SA7"],[]],
          "P3":["Long Trap E",  ["SA7", "R3", "R2", "R8", "R2", "R8", "R7", "SA7"],[]],
          "P4":["Long Trap SE", ["SA7", "R4", "R3", "R1", "R3", "R1", "R8", "SA7"],[]],
          "P5":["Long Trap S",  ["SA7", "R5", "R4", "R2", "R4", "R2", "R1", "SA7"],[]],
          "P6":["Long Trap SW", ["SA7", "R6", "R5", "R3", "R5", "R3", "R2", "SA7"],[]],
          "P7":["Long Trap W",  ["SA7", "R7", "R6", "R4", "R6", "R4", "R3", "SA7"],[]],
          "T8":["Long Trap NW", ["SA7", "R8", "R7", "R5", "R7", "R5", "R4", "SA7"],[]],
          
          
          "T1":["Trap/Beer Can N",  ["SA7", "R1", "R8", "R6", "R5", "SA7"],[]],
          "T2":["Trap/Beer Can NE", ["SA7", "R2", "R1", "R7", "R6", "SA7"],[]],
          "T3":["Trap/Beer Can E",  ["SA7", "R3", "R2", "R8", "R7", "SA7"],[]],
          "T4":["Trap/Beer Can SE", ["SA7", "R4", "R3", "R1", "R8", "SA7"],[]],
          "T5":["Trap/Beer Can S",  ["SA7", "R5", "R4", "R2", "R1", "SA7"],[]],
          "T6":["Trap/Beer Can SW", ["SA7", "R6", "R5", "R3", "R2", "SA7"],[]],
          "T7":["Trap/Beer Can W",  ["SA7", "R7", "R6", "R4", "R3", "SA7"],[]],
          "T8":["Trap/Beer Can NW", ["SA7", "R8", "R7", "R5", "R4", "SA7"],[]],
          
          "S1":["W/L Short N", ["SA7", "R1", "SA7", "R1", "SA7"],[]],  
          "S2":["W/L Short NE", ["SA7", "R2", "SA7", "R2", "SA7"],[]],
          "S3":["W/L Short E",  ["SA7", "R3", "SA7", "R3", "SA7"],[]],
          "S4":["W/L Short SE", ["SA7", "R4", "SA7", "R4", "SA7"],[]],
          "S5":["W/L Short S",  ["SA7", "R5", "SA7", "R5", "SA7"],[]],
          "S6":["W/L Short SW", ["SA7", "R6", "SA7", "R6", "SA7"],[]],
          "S7":["W/L Short W",  ["SA7", "R7", "SA7", "R7", "SA7"],[]],
          "S8":["W/L Short NW", ["SA7", "R8", "SA7", "R8", "SA7"],[]],
          
          "W1":["W/L Long upwind N",  ["SA7", "R1", "R5", "R1", "R5", "SA7"],[]],  
          "W2":["W/L Long upwind NE", ["SA7", "R2", "R6", "R2", "R6", "SA7"],[]],
          "W3":["W/L Long upwind E",  ["SA7", "R3", "R7", "R3", "R7", "SA7"],[]],
          "W4":["W/L Long upwind SE", ["SA7", "R4", "R8", "R4", "R8", "SA7"],[]],
          "W5":["W/L Long upwind S",  ["SA7", "R5", "R1", "R5", "R1", "SA7"],[]],
          "W6":["W/L Long upwind SW", ["SA7", "R6", "R2", "R6", "R2", "SA7"],[]],
          "W7":["W/L Long upwind W",  ["SA7", "R7", "R3", "R7", "R3", "SA7"],[]],
          "W8":["W/L Long upwind NW", ["SA7", "R8", "R4", "R8", "R4", "SA7"],[]],
          
          "X1":["W/L Long downwind N",  ["SA7", "R1", "R5", "R1", "SA7"],[]],  
          "X2":["W/L Long downwind NE", ["SA7", "R2", "R6", "R2", "SA7"],[]],
          "X3":["W/L Long downwind E",  ["SA7", "R3", "R7", "R3", "SA7"],[]],
          "X4":["W/L Long downwind SE", ["SA7", "R4", "R8", "R4", "SA7"],[]],
          "X5":["W/L Long downwind S",  ["SA7", "R5", "R1", "R5", "SA7"],[]],
          "X6":["W/L Long downwind SW", ["SA7", "R6", "R2", "R6", "SA7"],[]],
          "X7":["W/L Long downwind W",  ["SA7", "R7", "R3", "R7", "SA7"],[]],
          "X8":["W/L Long downwind NW", ["SA7", "R8", "R4", "R8", "SA7"],[]],
          
          "Y1":["W/L N",  ["SA7", "R1", "R5", "SA7"],[]],  
          "Y2":["W/L NE", ["SA7", "R2", "R6", "SA7"],[]],
          "Y3":["W/L E",  ["SA7", "R3", "R7", "SA7"],[]],
          "Y4":["W/L SE", ["SA7", "R4", "R8", "SA7"],[]],
          "Y5":["W/L S",  ["SA7", "R5", "R1", "SA7"],[]],
          "Y6":["W/L SW", ["SA7", "R6", "R2", "SA7"],[]],
          "Y7":["W/L W",  ["SA7", "R7", "R3", "SA7"],[]],
          "Y8":["W/L NW", ["SA7", "R8", "R4", "SA7"],[]],
          
          "HUSTLE C":["N & NE", ["SA7", "R1", "R6", "R3", "Hustle", "R5", "SA7"],[]],
          "HUSTLE F":["E SE", ["SA7", "Hustle", "R2", "Clemson", "R5", "SA7"],[]],
          "HUSTLE I":["SE S SW", ["SA7", "R5", "Hustle", "R3", "R6", "R1", "SA7"], []],
          "HUSTLE L":["W NW", ["SA7", "R7", "R4", "R2", "Hustle", "R6", "SA7"],[]],
          
          "Home":["To slip", ["Burnham", "EI14"], []],
          "Rentner": ["To Storage", ["Burnham", "Calumet", "Crowleys", "O'Brian Locks"],[]],
          "CYC BEER CAN": ["Chicago yacht Club Beer can", ["South Breakwater", "Four Mile Crib", "South Breakwater"], []],
        
          }

# magnetic declination for Chicago, . -3.9 derees
#
CONFIG = {"SpeedoFactor": 1.0, "compassoffset": 0.0, "LoggerFreq": 10.0, "UpdateFreq": 1, 
          "heeloffset": 0.0, "pitchoffset": 0.0,
          "DisplayUpdate": 1, 'CompassUpdate': .5,
          "GPSEnabled": True, "SpeedoEnabled": False, "CompassEnabled": True, "DisplayEnabled": False,
          "TimeZone":-5, "loggerEnabled": False,
          "headingTrue": True,
          # 2023 declination for Chicago 
          "magDeclination": -4.05,
          "markDelta": ".016",
          "debug": False,
          "usegpsheading": True,
          "loggerupdate" : "2",
          "name": "Planxty",
          'calypsoAddr': 'D9:59:49:90:8C:A8',
          'CalypsoData': False,
          "navSleepTime": 1.0,
          'markRoundingPause': 30, # seconds to pause the navigator after a mark rounding
          "GPSDriver": "LG290P",
          }

STATUS = {"boatspeed": 9.99, "boatheading": 999, "heelangle": 99, "pitch": 99,
          "compassMag": 999, "compassTrue": 999,
          "gpsspeed": 99, "gpsheading": 999, "gpsTrue": 999, "gpsMag": 999,
          "gpsdistancetomark": 9.99, "gpsbearingtomark": 999, 
          "waypoint": "SA7", "gpsdestination": None,
          "gpslat":41.0, "gpslong":-87.0, "gpsdelta": .05, 
          "gpsdate": "010199", "gpstime": "235959", "gpstimeutc" : "yyyy-mm-ddTHH:MM:SSZ",
          "gpsquality":"0",
          "gpsaltitude": 999.9,
          "gpsFirstFix": True,
          "pin": (0.0, 0.0),
          "boat": (0.0, 0.0),
          "countdowntimer": 0, "clock": 0,
          "shutdown": False, 
          "navigating": False, "navRoute": None, "navLeg": 0, "navWpt":"R1",
          "navLastDelta": 100,
          "navstbdlaylinedistance": .25, "navstbdlaylinetime": "03:15",
          "navportlaylinedistance": 1.75, "navportlaylinetime": "05:10",
          "navBearingToMark": 0, "navDistanceToMark": .01,
          "navWindDirection": 210,
          "compasscalibration": (0,0,0,0),
          "vmc": 0.0, 'vmg': 0.0, 
          'winddir': -1, 'truewind': 90,
          "enableCalypso": False,
          "awa": -1, "aws": -1, "twa": -1, "tws": -1, "batteryStatus": -1,
          }

WINDDATA = []
# at 1 sample every 2 seconds, should be 5 minute rolling avverages
# samples are taken ever 2 seconds, so size of 30 is one minute
headingSize = 30
NAVDATA = { "portUpwind":   [{'min': 999, 'max': -1, 'mean': 0}, rollingMean(headingSize, "portUp")],
            "portDownwind": [{'min': 999, 'max': -1, 'mean': 0}, rollingMean(headingSize, "portDown")],
            "stbdUpwind":   [{'min': 999, 'max': -1, 'mean': 0}, rollingMean(headingSize, "stbdUp")],
            "stbdDownwind": [{'min': 999, 'max': -1, 'mean': 0}, rollingMean(headingSize, "stbdDown")],
            "speed":        [{'min': 999, 'max': -1, 'mean': 0}, rollingMean(headingSize, "speed")],
            }

LEGDATA = [{"mark":"R1", "stbd":45, "port":315, "speed":4.31}]

# Configuration for each display. The display number, id, and value to be displayed, description
#
DISPLAYS = [[1, 0, "boatheading", "1st on mast", 0],
            [2, 0, "boatspeed",  "2nd on mast", 0], 
            [3, 0, "gpsbearingtomark", "1st below", 0], 
            [4, 0, "gpsdistancetomark", "2nd below", 0],
            [5, 0, "countdowntimer", "third on mast", 0],
            [6, 0, "pitch", "downstairs", 0],
            [7, 0, "heel", "downstairs", 0],
            [8, 0, "rangebearing", "on bulkead", 0],
            [9, 0, "gpstime", "downstairs", 0],
            [10, 0, "gpsspeed", "bulkhead", 0],
            [11, 0, "gpsheading", "below1", 0],
            [12, 0, "lat", "below2", 0],
            [13, 0, "long", "below3", 0],
		    [14, 0, "boatspeed", "PIZero", 0],
           ]

              
# Which Magtag display show which data              
MagtagCfg = { 0: "RangeBearing",
               1: "LatLon",
               2: "Speed/Heading",
               3:"Headings",
               4:"Compass",
               5:"TimeToMark",
               6:"Layline",
               7:"Anemometer",
               }

BUTTONS = {"Red": [13,None], "Yellow": [19,None], "Green": [26,None], "Black 1": [16, None], "Black 2": [20, None]}

CRON = [{'starttime': '11:00', 'stoptime': '11:10', 'eventName': 'startLogging', 'fired': False, 'name':'MORF sec 6'},
        {'starttime': '11:10', 'stoptime': '11:20', 'eventName': 'resetHeadings', 'fired': False,'name':'MORF sec 6'},
        {'starttime': '19:00', 'stoptime': '19:10', 'eventName': 'resetHeadings', 'fired': False, 'name': 'Beer can sec 3'},
        {'starttime': '18:40', 'stoptime': '19:10', 'eventName': 'startLogging', 'fired': False, 'name': 'Beer can sec 3'},
       ]

# a list og GPSOUTPUT for each observer
GPSOUTPUT = []

JPEG = "image/jpeg"
HTML = "text/html"
TEXT = "text"
HOSTNAME = None

