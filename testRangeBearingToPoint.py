from GeoPoint import GeoPoint


fromPt = GeoPoint('42 00.00', '-87 00.00')

toPt = GeoPoint('42 01.00', '-87 00.00')
    
print(fromPt.rangeBearingToPoint(toPt))

toPt = GeoPoint('41 59.00', '-87 00.00')
print(fromPt.rangeBearingToPoint(toPt))

toPt = GeoPoint('42 00.00', '-86 59.00')
print(fromPt.rangeBearingToPoint(toPt))

toPt = GeoPoint('42 00.00', '-87 01.00')
print(fromPt.rangeBearingToPoint(toPt))

# Gunderson
fromPt = GeoPoint('41 52.04528', '-87 47.1768')

#SA7
toPt = GeoPoint("41 51.17", "-87 33.41")

print(" 1144 to SA7", fromPt.rangeBearingToPoint(toPt))
    
