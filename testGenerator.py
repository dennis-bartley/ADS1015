class MyGen:

    def __init__(self):
        self.a = 0

    def create_generator(self):
        for i in range(10):
            yield i

if __name__ == "__main__":
    myGenInstance = MyGen()
    myGen = myGenInstance.create_generator()
    for x in myGen:
        print(x)