for x in range(1, 100):
    y = 49**x - 42**x
    print(x, y) 
    if y == 36**x:
        print("found", x, y)
        quit()
print("done")