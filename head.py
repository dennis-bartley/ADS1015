import sys

n = int(sys.argv[1])
fn = sys.argv[2]

file = open(fn)
lines = file.readlines()
for i in range(n):
    print((lines[i].rstrip()))