from app.models import db
from flask import Flask
from app.kernel import Server, Shell


flask_app = Flask(__name__)
server = Server(flask_app, "config.DevConfig")
shell = Shell(flask_app, "config.DevConfig", make_context=lambda: dict(app=flask_app, db=db))
