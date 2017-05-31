import threading
# import abc
import app
from random import randint
import eventlet
eventlet.monkey_patch()

class Measure:
    # __metaclass__ = abc.ABCMeta
    # name = None

    def __init__(self, params):
        self.config_gadget(params)

    # @abc.abstractmethod
    def config_gadget(self, config):
        pass


class Measure1(Measure):
    name = 'meres1'

    def store_in_db(self, data):
        return

    def config_gadget(self, config):
        pass

    def do_measure(self):
        eventlet.spawn(self.run)

        thread = threading.Thread(target=self.run, args=())
        thread.daemon = True
        thread.start()
        return True

    def run(self):
        data = {'bla': 'bla'}
        # TODO data = call_gadget() műszeradatok

        for x in range(0, 1000):
            app.kern.socketio.emit('m_meres1', {
                "dbm": [
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    10 * randint(0, 9),
                    20 * randint(0, 9),
                    30 * randint(0, 9),
                    5 * randint(0, 9),
                    100 * randint(0, 9),
                    80 * randint(0, 9),
                    70 * randint(0, 9)
                ]
            })
            eventlet.sleep(1)

        # self.store_in_db(data)
        return ''

    def call_gadget(self):
        return

