from flask import (
    Blueprint,
    jsonify,
    request
)
from fmeter.models import Antenna, db_session
from fmeter import get_kernel


blueprint = Blueprint(
    name='workstation_settings.antenna',
    import_name=__name__,
    template_folder='../templates'
)


@blueprint.route("/api/settings/antennas", methods=['GET'])
def index():
    workstation_id = get_kernel().workstation.id

    antennas = db_session.query(Antenna).filter_by(workstation_id=workstation_id).all()
    return jsonify([antenna.to_json(additional_attributes=['equipments']) for antenna in antennas])


@blueprint.route("/api/antennas/<int:antenna_id>", methods=['PATCH'])
def patch(antenna_id: int):
    antenna = db_session.query(Antenna).get(antenna_id)
    payload = request.get_json()

    antenna.k_factor = float(payload.get('k_factor'))
    antenna.a = float(payload.get('a'))
    antenna.b = float(payload.get('b'))
    db_session.commit()

    return jsonify(antenna.to_json())
