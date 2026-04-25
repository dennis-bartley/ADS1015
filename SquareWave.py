# Generate a square wave on a GPIO pin
#
import sys
import time
import RPi.GPIO as GPIO

PIN = 19
dutyCycle = 50 # 50% duty cycle

if len(sys.argv) < 2:
    print("SquareWave <frequency in hz.>")
    exit()

try:    
    freq = float(sys.argv[1])
except Exception as e:
    print("Arg 1 must be an integer", e)
    exit()
    

GPIO.setmode(GPIO.BCM)

# use GPIO 19 (pin 35)
GPIO.setup(PIN, GPIO.OUT, initial=GPIO.LOW)

pwm = GPIO.PWM(PIN, freq)   # Initialize PWM on pwmPin 100Hz frequency
pwm.start(dutyCycle)

try:
    while True:
        time.sleep(60)
        
except:
    pwm.stop()
    GPIO.cleanup(PIN)
    







