from flask import (
    Blueprint,
    jsonify
)
from app.models import Antenna, db_session
from app import kernel


blueprint = Blueprint(
    name='workstation_settings.antenna',
    import_name=__name__,
    template_folder='../templates'
)


@blueprint.route("/api/settings/antennas", methods=['GET'])
def index():
    workstation_id = kernel().workstation.id

    antennas = db_session.query(Antenna).filter_by(workstation_id=workstation_id).all()
    return jsonify([antenna.to_json(additional_attributes=['equipments']) for antenna in antennas])
