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
def index():
    return """
        <!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{% block title %}{% endblock %}</title>
    <link rel="stylesheet" href="static/node_modules/bootstrap/dist/css/bootstrap.css" />
    <link rel="stylesheet" href="static/node_modules/c3/c3.css" />
    <script type="text/javascript" src="static/node_modules/jquery/dist/jquery.min.js"></script>
    <script type="text/javascript" src="static/node_modules/bootstrap/dist/js/bootstrap.min.js"></script>
    <script type="text/javascript" src="static/node_modules/d3/d3.js"></script>
    <script type="text/javascript" src="static/node_modules/c3/c3.js"></script>
    <script type="text/javascript" src="static/node_modules/socket.io-client/dist/socket.io.slim.js"></script>
</head>
<body>
    <!-- Static navbar -->
    <nav class="navbar navbar-default navbar-static-top">
      <div class="container">
        <div class="navbar-header">
          <button type="button" class="navbar-toggle collapsed" data-toggle="collapse" data-target="#navbar" aria-expanded="false" aria-controls="navbar">
            <span class="sr-only">Toggle navigation</span>
            <span class="icon-bar"></span>
            <span class="icon-bar"></span>
            <span class="icon-bar"></span>
          </button>
          <a class="navbar-brand" href="#">FMeter</a>
        </div>
        <div id="navbar" class="navbar-collapse collapse">
          <ul class="nav navbar-nav">
            <li class="active"><a href="">Home</a></li>
          </ul>
        </div><!--/.nav-collapse -->
      </div>
    </nav>

    <div class="container">
        
    </div>
    <script type="text/javascript">
    var socket = io.connect('http://127.0.0.1:5000');

setTimeout(function() {
socket.emit('my event', { "my": "data" });
}, 2000);


socket.on('other event', function(message) {
    console.log(message);
    socket.emit('my other event', { my: 'data' });
});

</script>

</body>
</html>
    """

if __name__ == '__main__':
    socketio.run(app)