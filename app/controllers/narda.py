from flask import render_template, Blueprint, request
from app.measurements import Measure1

blueprint = Blueprint(
    'narda',
    __name__,
    template_folder='../templates/narda'
)


@blueprint.route("/narda")
def index():
    return render_template("narda/index.html")


@blueprint.route("/narda/start_stream")
def start_stream():
    post = request.form
    # TODO post check / transform

    measure1 = Measure1(post)
    measure1.do_measure()

    return ''
