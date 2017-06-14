from flask import render_template, Blueprint
from app.models import Antenna

blueprint = Blueprint(
    'workstation_settings.antenna',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/workstation-settings/antenna", methods=['GET'])
def index():
    antennas = Antenna.query.all()

    return render_template('workstation_settings/antenna/index.html', antennas=antennas)


@blueprint.route("/workstation-settings/antenna/create", methods=['GET'])
def create_get():
    return 'get'


@blueprint.route("/workstation-settings/antenna", methods=['POST'])
def create_post():
    return 'post'