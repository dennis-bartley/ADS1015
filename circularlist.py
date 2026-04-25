# A simple circular list which returns the next element in the list
# until it gets to the end, when it starts over
#
class circularlist:

    def __init__(self):
        self.list = []
        self.current = 0
        
    def add(self, x):
        self.list.append(x)
        
    # return the next entry in the list, or None if the list is empty
    def pop(self):
        rc = None
        
        if len(self.list) > 0:
            rc = self.list[self.current]
            self.current += 1
            
            # If we served the last element in the list, go back to start
            if self.current > len(self.list)-1:
                self.current = 0
                
        return rc
                
                
a = circularlist()
    
a.add(1)
a.add(2)
a.add(3)

for x in range(1,10):
    print (a.pop())
    
b = circularlist()
print(b.pop())

        
        