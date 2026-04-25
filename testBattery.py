import time
import datetime

aFile = open("battery.txt", "w")

while True:
    aFile.write(str(datetime.datetime.now()))
    aFile.write('\n')
    aFile.flush()
    time.sleep(60)
    
aFile.close()
    