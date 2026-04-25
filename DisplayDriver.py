# This could be set up as a systemctl autostart thing 
'''
    Update a display
'''

import urllib2
import sys
import time

from socket import gethostname

hostname = gethostname()
if hostname.find("Ennis-W7", 0) == -1:
#    from LCD7S04 import LCDDisplay
    from SMS040 import LCDDisplay

'''
python DisplayDriver.py url=<url> sleep=<sleep time in seconds>

'''

parameters = {}
for arg in sys.argv:
    keyValue = arg.split('=')
    if len(keyValue) == 2:
        parameters[keyValue[0]] = keyValue[1]
    else:
        if "help" in arg:
            print("python DisplayDriver.py url=http://planxtypi:8000/getvalue/<display name> sleep=<time in seconds>")

#    URL should be like; http://PlanxtyPi:8000/getValue?display=<display name>
if "url" not in parameters.keys():
    print("url=<server url> not found")
    exit()
    
url = parameters['url']

# default sleep time is 10 seconds
sleepTime = 10
if "sleep" in parameters.keys():
    sleepTime = float(parameters['sleep'])
    
if hostname.find("Ennis-W7", 0) == -1:
    display = LCDDisplay()

#try:
if True:
    while True:
        time.sleep(sleepTime)

        getConnection = True
        while getConnection:
            try:
                atime = time.time()
                response = urllib2.urlopen(url)
                delta = time.time()-atime
                getConnection = False
                print("Request status: ",response.code, delta)
            except Exception as e:
                print(e)
        
        if response.code == 200:
            value = response.read()
            value = int(float(value))
        
            if hostname.find("Ennis-W7", 0) == -1:
                print ('writing to display')
                display.writeInt(0, value)
                
        response.close()
        
#except foo as e:
#    print("Caught:", e)
        




