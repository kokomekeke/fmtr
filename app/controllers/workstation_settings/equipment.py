from flask import render_template, Blueprint, jsonify
from flask_login import current_user

import app
from app.models import Equipment, db_session, Role
from app import kernel


blueprint = Blueprint(
    'workstation_settings.equipment',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/api/settings/equipments", methods=['GET'])
def index():

    if app.all_view_permission.can():
        equipments = db_session.query(Equipment).filter_by(
            workstation_id=app.kernel().workstation.id
        ).all()
    else:
        equipments = db_session.query(Equipment).filter_by(
            workstation_id=app.kernel().workstation.id
        ).join(Equipment.roles).join(Role.users).filter_by(
            id=current_user.id
        ).all()

    kernel().app.logger.info('Index equipments on workstation[slug=%s] as user[username=%s], result count: %d' % (
        kernel().workstation.slug,
        current_user.username,
        len(equipments)
    ))

    return jsonify([eq.to_json(additional_attributes=['antennas']) for eq in equipments])
