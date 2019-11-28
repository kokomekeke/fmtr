from flask import (
    render_template,
    Blueprint,
    redirect,
    url_for
)


blueprint = Blueprint(
    name='home',
    import_name=__name__,
    template_folder='../templates'
)

#
# @blueprint.route("/")
# def root():
#     return redirect(url_for('home.index', title='dashboard'))
#


@blueprint.route('/')
def index():
    return render_template("empty.html")

