import socketio
import eventlet
import eventlet.wsgi
from flask import Flask
from models import db
from controllers.main import main_blueprint

def create_app(config_object):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)

    app.register_blueprint(main_blueprint)

    return app

if __name__ == "__main__":

    # app.run(debug=True)
    sio = socketio.Server()
    app = socketio.Middleware(sio, app)

    eventlet.wsgi.server(eventlet.listen(('', 5000)), app)

    @sio.on('my event', namespace="fmeter")
    def test_message(message):
        print(message)
        sio.emit('my response', {'data': 'got it!'})
