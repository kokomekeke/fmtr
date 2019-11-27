from flask import (
    render_template,
    Blueprint
)


blueprint = Blueprint(
    name='home',
    import_name=__name__,
    template_folder='../templates'
)


# @blueprint.route("/")
# def index():
#    return render_template("home/index.html")

@blueprint.route("/", defaults={'title': ''})
@blueprint.route("/#/<string:title>")
def index(title):
    return render_template("empty.html", title=title)

