from flask import Flask, render_template
from flask_socketio import SocketIO

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO()
socketio.init_app(app)

@socketio.on('my event')
def handle_message(message):
    #print('received message: ' + message)
    socketio.emit("other event", {"data": "my"})

@app.route('/')
def home():
    return render_template("home.html")

if __name__ == '__main__':
    socketio.run(app)