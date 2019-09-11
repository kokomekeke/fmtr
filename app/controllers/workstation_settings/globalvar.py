from flask import Blueprint, jsonify
from app.models import db_session, GlobalVar


blueprint = Blueprint(
    'workstation_settings.globalvar',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/api/settings/global_variables")
def index():
    global_variables = db_session.query(GlobalVar).all()
    return jsonify(global_variables)
