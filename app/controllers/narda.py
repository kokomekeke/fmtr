from flask import render_template, Blueprint, request
from app.measurements import MeasureNarda

blueprint = Blueprint(
    'narda',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/narda")
def index():
    return render_template("narda/index.html")


@blueprint.route("/narda/start_stream")
def start_stream():
    post = request.form
    # TODO post check / transform

    measure = MeasureNarda(post)
    measure.do_measure()

    return ''
