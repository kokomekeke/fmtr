from IPython import kernel
from flask import render_template, Blueprint
from app.measurements import Measure1
import threading

main_blueprint = Blueprint(
    'main',
    __name__,
    template_folder='../templates/main'
)


@main_blueprint.route("/")
def home():
    return render_template("index.html")

@main_blueprint.route("/start_stream")
def start_stream():
    post = {}
    # TODO post check / transform

    measure1 = Measure1(post)
    measure1.do_measure()

    return None