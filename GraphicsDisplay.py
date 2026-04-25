#!/usr/bin/env python
#
# https://playground.arduino.cc/Code/LCD12864
# https://www.sparkfun.com/datasheets/LCD/GDM12864H.pdf
# https://projects.drogon.net/raspberry-pi/wiringpi/pins/
# http://playground.arduino.cc/Code/SerLCD



import wiringpi
#2 as wiringpi

#print sys.argv[0]
#exit

# wiringpi numbers

wiringpi.wiringPiSetup()

wiringpi.pinMode(6, 1) # sets WP pin 6 to output

wiringpi.digitalWrite(6, 1)