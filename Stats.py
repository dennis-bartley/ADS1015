class rollingMean():
    def __init__(self, size, name):
        self.name = name
        self.size = size
        self.values = []
        self.next = 0
        
    def reset(self):
        self.values = []
        self.next = 0
        
    
    def add(self, x):
        # the array of values grows until it gets to size...
        # and then it becomes circular
        if len(self.values) < self.size:
            self.values.append(x)
        else:
            self.values[self.next] = x
            self.next += 1
            if self.next >= len(self.values):
                self.next = 0
        
    # Don't yet have a solution to 360 degree issue
    def mean(self):
        return mean(self.values[-self.size:])
    
    # median is halfway between min and max
    def median(self):
        return median(self.values[-self.size:])
    
    
    # Compute the heading that has the most number of entries
    def mode(self):
        return 0
        if len(self.values) > 0:
            n = multimode(self.values[-self.size:])
            # if there are multiple values returned, pick the first
            return n[0]
        return -1
    
    """
    def linearRegression(self):
        times = []
        slope, intercept = linear_regression(self.values, times)
        return slope
    """
    
        
    def last(self):
        return self.last