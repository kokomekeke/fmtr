import threading
import abc

class Measure:
    __metaclass__ = abc.ABCMeta
    name = None

    def __init__(self, params):
        self.config_gadget(params)

    @abc.abstractmethod
    def config_gadget(self, config):
        pass

class Measure1(metaclass=Measure):
    name = 'meres1'

    def store_in_db(self, data):
        return

    def config_gadget(self, config):
        return

    def do_measure(self):
        thread = threading.Thread(target=self.run, args=())
        thread.daemon = True
        thread.start()

    def run(self):
        global kernel
        data = {'bla': 'bla'}
        self.store_in_db(data)
        kernel.socketio.emit('m_'+self.name, data)
        return ''

    def call_gadget(self):
        return

