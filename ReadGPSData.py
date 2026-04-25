import serial

# Read GPSX sentences and save the results
#
def readGPSData():
    print(serial.__dict__)
    ser = serial.Serial(
                        port="/dev/usb0",
                        baudrate=4800,
                        parity=serial.PARITY_NONE,
                        stopbits=serial.STOPBITS_NONE,
                        bytesize=serial.EIGHTBITS,
                        timeout=1)
    
    while True:
       try:
            text = ser.readline()
            print(text) 
       except:
            print("EXCEPTION")
            return
    
readGPSData()    
