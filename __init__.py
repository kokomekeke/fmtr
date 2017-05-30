from flask import Flask
from models import db
from controllers.main import main_blueprint
from flask_socketio import SocketIO, emit

def create_app(config_object):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)

    app.register_blueprint(main_blueprint)

    return app

if __name__ == "__main__":
    app.run(debug=True)
    socketio = SocketIO(app)

    @socketio.on('my event')
    def test_message(message):
        print(message)
        emit('my response', {'data': 'got it!'})

    socketio.run(app)
