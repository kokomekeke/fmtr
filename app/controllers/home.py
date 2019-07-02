import app
import json

from flask import (
    render_template,
    jsonify,
    Blueprint,
    current_app
)


blueprint = Blueprint(
    'home',
    __name__,
    template_folder='../templates'
)

kernel = app.kernel()


@blueprint.route("/")
def index():
    json_queue_ids = json.dumps(kernel.current_workstation.queue_ids)

    return render_template(
        "home/index.html",
        queue_ids=json_queue_ids
    )
