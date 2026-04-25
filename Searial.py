import serial

ser = serial.Serial('/dev/ttyAMA0', 9600, timeout=20.0)

while True:
    str = ser.readline()
    print (str)