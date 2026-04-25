from Globals import STATUS
from Utils import vmg, rollingMean

print("1 kt at 0 degrees", vmg(0, 1))
print("1 kt at 90 degrees", vmg(90,1))
print("1 kt at 45 degrees", vmg(45, 1))
print("1 kt at 180 degrees", vmg(180, 1))
print("1 kt at 270 degrees", vmg(270,1))
print("1 kt at -90 degrees", vmg(-90, 1))

