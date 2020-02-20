from flask import (
    Blueprint,
    request,
    jsonify
)
from flask_babel import _


bp = Blueprint(
    name='db_replication',
    import_name=__name__,
    template_folder='../templates'
)


@bp.route('/api/services/db_replication/set-dsn', methods=['PATCH'])
def set_dsn():
    from fmeter.models import Setting
    Setting.set('db_replication_target_dsn', request.json.get('newDSN'))
    return jsonify(message=_('New DB replication target DSN successfully set!'))
