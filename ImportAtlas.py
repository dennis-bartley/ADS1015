import csv
from Globals import WAYPOINTS



afile = open('ls5.csv')
out = open('ls5.gpx', 'w')

out.write('<?xml version="1.0" encoding="UTF-8"?>\n')
out.write('<gpx creator="Wikiloc - http://www.wikiloc.com" version="1.1" xmlns="http://www.topografix.com/GPX/1/1" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.topografix.com/GPX/1/1 http://www.topografix.com/GPX/1/1/gpx.xsd">\n')
out.write('<exif></exif>\n')
try:
    wayfile = open('waypoints.xml')
    waypoints = wayfile.readlines()
    for waypoint in waypoints:
        out.write('%s' % waypoint)
    out.write('\n')
except Exception as e:
    pass
    


reader = csv.DictReader(afile)

out.write(' <trk> \n')
out.write('  <trkseg>\n')

for record in reader:
    out.write('   <trkpt lat="%s" lon="%s">\n' % (record['latitude'], record['longitude']))
    out.write('       <time>%s</time>\n' % record['timestamp'])
    if 'altitude_mm' in record:
        out.write('       <ele>%s</ele>\n' % record['altitude_mm'])
    out.write('        <extensions>\n')
    out.write('            <course>%s</course>\n' % record['cog'])
    out.write('            <speed>%s</speed>\n' % record['sog_kts'])
    if 'roll' in record:
        out.write('            <heel>%s</heel>\n' % record['roll'])
    if 'pitch' in record:
        out.write('            <pitch>%s</pitch>\n' % record['pitch'])
    out.write('         </extensions>\n')
    out.write('   </trkpt>\n')
    
out.write('  </trkseg>\n')
out.write(' </trk>\n')
    
out.write('</gpx>\n')
