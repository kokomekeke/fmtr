from flask import render_template, Blueprint, redirect, url_for, flash
from flask_login import current_user, login_required

import fmeter
from fmeter.models import db_session, User

blueprint = Blueprint(
    'workstation_settings.user',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/workstation-settings/user", methods=['GET'])
def index():

    return render_template('workstation_settings/user/index.html')
