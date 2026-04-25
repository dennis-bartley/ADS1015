# Use the PIZero to drive a display
# Get the value to display from the data server
#

import requests
import sys
import time
#import LCD-7S04

url = "http://planxtyPI:8000/getDisplayValue/PIZero"
#display = LCD-7S04.LCDDisplay()

looping = True
while looping:
    try:
        r = requests.get(url)
        print (r.status_code)
        print (r.text)
        #display.write(text)
        time.sleep(1)
        
    except Exception as e:
        print "Exception", e
        looping = False
        
        
        
