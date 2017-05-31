from flask import Flask
from app.kernel import Kernel

app = Flask(__name__)
kern = Kernel(app, "config.DevConfig")
