import app
from flask import (
    render_template,
    Blueprint
)


blueprint = Blueprint(
    'home',
    __name__,
    template_folder='../templates'
)

kernel = app.kernel()


@blueprint.route("/")
def index():
    return render_template("home/index.html")
