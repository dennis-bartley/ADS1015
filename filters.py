# A simple low pass filter
# see https://en.wikipedia.org/wiki/Low-pass_filter
#
class LowPassFilter():
    
    def __init__(self, alpha):
        self.lastValue = 0
        self.first = True
        
        # Alpha is the filter's time constant, a value between 0 and 1
        self.alpha = alpha
        
    def __call__(self, x):
        return self.filter(x)
        
    def filter(self, x):
        
        if self.first:
            y = x
            self.first = False
        else:
            y = self.lastValue +  self.alpha * (x - self.lastValue)
            
        self.lastValue = x
        
        return y
        