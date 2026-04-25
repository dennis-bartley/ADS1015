from datetime import datetime

foo = bytearray(b'\x7b\x04\xf3\x5e\x89\x01\x00\x00')

val = 0
for i in range(8):
    print("i", i, foo[7-i])
    val = val*256 + foo[7-i]
    print (val)
    
val = val / 1000
print(val)
print( datetime.fromtimestamp(val))

