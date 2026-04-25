import math

def gettwa(bs, heading, aws, awa):
    if (bs !=  0.0):
        x = bs * bs + aws * aws - (2.0 * bs * aws * math.cos(math.radians(awa))) 
        tws = math.sqrt(x)
        twa = math.degrees( math.acos(( aws*aws - tws*tws - bs*bs) / (2 * tws * bs)) )
    else:
                # if boat speed = 0, tws = aws, and twa = awa
        tws = aws
        twa = awa
        
    if (awa < 0 ):
        tw = (heading - twa)
    else:    
        tw = (heading + twa) % 360.0
        
    if (tw < 0):
        tw = 360.0 + tw

    return (tws, twa, tw)

print( gettwa(5.0, 0.0, 20.0, 35.0) )

print( gettwa(5.0, 90.0, 20.0, 35.0) )

print( gettwa(5.0, 180.0, 20.0, 35.0) )

print( gettwa(5.0, 270.0, 20.0, 35.0) )

print( gettwa(5.0, 330.0, 20.0, 35.0) )

print( gettwa(5.0, 0.0, 20.0, -35.0) )

print( gettwa(5.0, 90.0, 20.0, -35.0) )

print( gettwa(5.0, 180.0, 20.0, -35.0) )

print( gettwa(5.0, 270.0, 20.0, -35.0) )

print( gettwa(5.0, 0.0, 10.0, 30.0))

print( gettwa(0.0, 90.0, 20.0, 35.0) )

print( gettwa(-5.0, 90.0, 10.0, 45.0) )

