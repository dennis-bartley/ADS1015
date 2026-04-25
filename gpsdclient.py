import os
from gps import *

x = gps(verbose=1)
response = x.read()
print(x)