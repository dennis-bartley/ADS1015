callback = None

class foobar():
    
    def callback(self,n):
        print("In callback", self.i, n)
        
    def setup(self):
        self.i = 1
        setupcallback(self.callback)
        
def setupcallback(fn):
    global callback
    callback = fn
    
def invokeCallback():
    global callback
    callback(10)
    
x = foobar()
x.setup()
invokeCallback()