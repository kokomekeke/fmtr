from flask import (
    render_template,
    Blueprint,
    jsonify
)

bp = Blueprint(
    name='home',
    import_name=__name__,
    template_folder='../templates'
)


@bp.route('/')
def index():
    return render_template("empty.html")


@bp.route('/api/changelog')
def changelog():
    with open('changelog') as f:
        return jsonify({
            'content': "".join(f.readlines()),
            'last_modified': f.name
        })
