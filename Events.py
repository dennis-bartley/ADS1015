import threading
import time
from Globals import CONFIG, STATUS, CRON
from Utils import resetHeadingData
import logging
import traceback

logger = logging.getLogger(__name__)


class Events(threading.Thread):
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name
        self.eventHandlers = {'startLogging': self.startLogging,
                 'stopLogging': self.stopLogging,
                 'resetHeadings': resetHeadingData}
        
    def startLogging(self):
        pass
    
    def stopLogging(self):
        pass
    
    def hhmmssToInt(self, atime):
        hhmmss = atime.split(':')
        if len(hhmmss) == 3:
            return int(hhmmss[0]*3600) + int(hhmmss[1])* 60 + int(hhmmss[2])
        if len(hhmmss) == 2:
            return int(hhmmss[0]*3600) + int(hhmmss[1])* 60
        return int(hhmmss[0])*3600
            
        
        
    def run(self):
        while not STATUS['shutdown']:
            try:
                time.sleep(1)
                hhmm = time.strftime("%H:%M")
                now = self.hhmmssToInt(hhmm)
                
                
                for cronTask in CRON:
                    if cronTask['fired'] == False:
                        startTime = self.hhmmssToInt(cronTask['starttime'])
                    
                        if startTime <= now:
                            stopTime = self.hhmmssToInt(cronTask['stoptime'])
                            if stopTime >= now:
                                cronTask['fired'] = True
                            
                                #fire the even
                                handler = cronTask['eventName']
        
                                if handler in self.eventHandlers:
                                    fn = self.eventHandlers[handler]
                                    fn()
                                    print('event %s %s fired' % (handler, cronTask['name']))
                                else:
                                    print("no handler for %s" % handler)
            except Exception as e:
                logger.error("Events error %s" % e)
                logger.error(traceback.format_exc())
                quit()
        
                            
                    
                    
            