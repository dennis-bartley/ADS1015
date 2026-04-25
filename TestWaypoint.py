import GeoPoint


x = GeoPoint.GeoPoint("42 0.0", "-87 0.0")
y = GeoPoint.GeoPoint("43 0.0", "-87 0.0")

(range, bearing) =  x.rangeBearingToPoint(y)

print ("Should be north at 60 nm - Range", range, "Bearing", bearing)

(range, bearing) = y.rangeBearingToPoint(x)
print ("Should be south at 60 nm - Range", range, "Bearing", bearing)

x = GeoPoint.GeoPoint("42 0.0", "-87 0.0")
y = GeoPoint.GeoPoint("42 0.0", "-86 0.0")
(range, bearing) = x.rangeBearingToPoint(y)
print ("should be east at 44.61 - Range", range, "Bearing", bearing)

(range, bearing) = y.rangeBearingToPoint(x)
print ("should be west at 44.61 miles - range", range, "Bearing", bearing)


SA7 = GeoPoint.GeoPoint("41 51.17", "-87 33.41")
R3  = GeoPoint.GeoPoint("41 51.17", "-87 31.95")

(range, bearing) = SA7.rangeBearingToPoint(R3)
print ("Range/bearing from SA7 to R3 range=", range, "bearing=", bearing)

aPoint =  x.pointFromRangeBearing(1.0, 0.0)
print "Waypoint projection:", aPoint.latString

print (x.toString(42.97))

KC = GeoPoint.GeoPoint(39.099912, -94.581213)
STL = GeoPoint.GeoPoint(38.627089, -90.200203)

(range, bearing) = KC.rangeBearingToPoint(STL)
print ("From KC to STL: range=", range, "Bearing=", bearing)

