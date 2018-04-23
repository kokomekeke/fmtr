import time
from equipments import  triggerable_function

class EventSystem(object):
    '''
    Imagine this is a Base class provided by some library (e.g. SocketIO)
    '''
    def __init__(self):
        self.eventListeners = {}
    def on(self, event, func):
        if event in self.eventListeners:
            self.eventListeners[event].append(func)
        else:
            #make a list w/ our function so we can have an arbitrary number of callbacks
            self.eventListeners[event] = [func]
    def trigger(self, event):
        if event in self.eventListeners:
            for fn in self.eventListeners[event]:
                fn()



class Dog(object):
    def __init__(self):
        self.saying = "woof"
    def speak(self):
        print(self.saying)

if __name__ == "__main__":
    dog = Dog()
    cat = triggerable_function.Cat()
    cat.on("speakEvent", dog.speak) #register the dog's callback
    cat.speak() #calling cat's "speak" method triggers a callback