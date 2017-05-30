from flask import Flask
from models import db
from controllers.main import main_blueprint
from flask_socketio import SocketIO

# import eventlet
#from eventlet import wsgi
#eventlet.monkey_patch()
# import threading

# background_thread = threading.Thread()


class Kernel():
    app = None
    socketio = None

    def __init__(self, config_object):
        self.app = Flask(__name__)
        self.socketio = SocketIO()
        self.app.config.from_object(config_object)
        self.socketio.init_app(self.app)
        # db.init_app(app)

    def run(self):
        self.socketio.run(self.app)

    @socketio.on('my event', namespace="fmeter")
    def test_message(self, message):
        # print(message)
        self.socketio.emit('my response', {'data': 'got it!'})

"""
socketio = None
def create_app(config_object):
    global socketio
    app = Flask(__name__)
    socketio = SocketIO()
    app.config.from_object(config_object)
    socketio.init_app(app)

    #db.init_app(app)

    app.register_blueprint(main_blueprint)

    @socketio.on('my event', namespace="fmeter")
    def test_message(message):
        # print(message)
        socketio.emit('my response', {'data': 'got it!'})

    return app
"""

# if __name__ == "__main__":
    # app.run(threaded=True)
    # socketio.run(app)
    #wsgi.server(eventlet.listen(('', 5000)), app)


