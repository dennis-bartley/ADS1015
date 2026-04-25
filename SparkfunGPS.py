import serial

#default baud rate
BAUDRATE = 460800

# updated baud rate ... Java library can't handle anything above 230400
#BAUDRATE = 230400


def checksum(aString):
    result = 0
    for index in range(len(aString)):
        result = result ^ ord(aString[index])
    return "%02x" % result
      
config = "PQTMCFGUART,W,1,230400"  
checksum = checksum(config)
command = "$" + config + "*" + checksum+ "\r\n"


ser = serial.Serial(
    port='/dev/ttyAMA0',  # Replace with the appropriate serial port
    baudrate=BAUDRATE,    # Adjust the baud rate as needed
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS,
    timeout=1
)


try:
    n = 0
    while n < 10:
        # Receive data
        if ser.in_waiting > 0:
            data = ser.readline().decode('utf-8').rstrip()
            print('Received:', data)
            n += 1
            
       
    '''
    #230400 is as fast as Pi4j will allow, so reset the board
    print(command)
    data = ser.write(command.encode('utf-8'))
    #data = ser.write(command)
    print("*** response ***", data)
    
    n = 0
    while n < 10:
        # Receive data
        if ser.in_waiting > 0:
            data = ser.readline().decode('utf-8').rstrip()
            print('Received:', data)
            n += 1
    '''
    

except KeyboardInterrupt:
    ser.close()