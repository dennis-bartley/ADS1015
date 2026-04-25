import math

feetPerNauticalMile = 6076.12

def fixAngle(degrees):
    if (degrees < 0):
        return abs(360 + degrees)
    
    if (degrees > 359):
        degrees = degrees-360
        
    return degrees
    

def distanceToLayline(markangle, rangeToMark, bearingToMark, tackingAngle):
    # assume we're on port tack...
    alpha = bearingToMark - (markangle - tackingAngle) 
    print ("alpha0", alpha)
    alpha = fixAngle(alpha)
    print ("alpha1", alpha)
    # if the angle seems absurd, flip over to startboard tack
    if alpha > (tackingAngle + 10):
        alpha = (markangle + tackingAngle) - bearingToMark
        alpha = fixAngle(alpha) 
        
    print ("Alpha", alpha)
    print ("radians", math.radians(alpha), math.sin(math.radians(alpha)))
    A = rangeToMark * math.sin(math.radians(alpha))
    
    return A

def timeToLayline(markangle, rangeToMark, bearingToMark, tackingAngle, speed):
    nm = distanceToLayline(markangle, rangeToMark, bearingToMark, tackingAngle)
    feet = nm * feetPerNauticalMile
    timeToLaylineHours = nm / speed
    timeToLaylineMinutes = timeToLaylineHours * 60
    return timeToLaylineMinutes

# on the layline
timeToLay = timeToLayline(90, 1, 45, 45, 1)
print ("On the layline", timeToLay)

# on port tack
# mark is East, Angles all positive
timeToLay = timeToLayline(90, 1, 50, 45, 1)
print ("time", timeToLay)

# past the layline
timeToLay = timeToLayline(90, 1, 40, 45, 1)
print ("time", timeToLay)

# Mark is North, Should be same as previous, but angles < 0
timeToLay = timeToLayline(0, 1, 320, 45, 1)
print ("time", timeToLay)

# mark is south, should be same as previous, but angles < 0
timeToLay = timeToLayline(180, 1, 140, 45, 1)
print ("time", timeToLay)

# mark is west, should be same as previous, but angles < 0
timeToLay = timeToLayline(270, 1, 230, 45, 1)
print ("time", timeToLay)

# now lets flip over to starboard tack
# Should be same as previous, but angles < 0
timeToLay = timeToLayline(180, 1, 220, 45, 1)
print ("time", timeToLay)

# now lets try going downwind on starboard
# gybing through 30 degrees
timeToLay = timeToLayline(90, 1, 65, 30, 1)
print("Downwind, mark at 90, gybing through 30 degree", timeToLay)
