import traceback
import json
import re

from datetime import datetime
from flask import jsonify
from flask import render_template, Blueprint, redirect, flash, request, url_for, current_app, abort, Response
from flask_login import login_user, login_required, logout_user, current_user
from flask_principal import Identity, identity_changed
from sqlalchemy import asc, desc

from app.models import db_session
from app.models import User
from app.models import EventLog
from app.models import Role
from app.models import Equipment

import config
import app.forms.login_form

from eth_gpib import test_resource_manager


print('IMPORT APP.CONTROLLERS.HOME')

blueprint = Blueprint(
    'home',
    __name__,
    template_folder='../templates'
)


@current_app.before_first_request
def force_logout_users():
    config_name = app.kernel().app.config["CONFIG_NAME"]
    if config_name != "STAGING" and config_name != "DEVELOPMENT":
        for row in db_session.query(User):
            row.authenticated = False
        db_session.commit()


@current_app.before_request
def check_route_access():
    if request.endpoint and (request.endpoint.startswith('static') or
                             getattr(current_app.view_functions[request.endpoint], 'is_public', False)) or \
            current_user.is_authenticated:
        return
    else:
        return redirect(url_for('home.login'))


def public_route(decorated_function):
    decorated_function.is_public = True
    return decorated_function

# @app.errorhandler(500)
# def internal_error(e):
#     return render_template('500.html',e),500

# current_app.logger.setLevel(logging.DEBUG)

# flask_app.logger.addHandler(logging.getLogger(__name__))


@blueprint.route("/api/audio-toggle/<slug>", methods=['GET'])
def toggle_audio_view(slug):
    current_app.is_working.toggle_audio(slug)
    return jsonify(dict(
        msg="Success"
    ))


@blueprint.route("/events", methods=['GET'])
def events():
    return db_session.query(EventLog).order_by(desc(EventLog.timestamp)).all()


@blueprint.route("/event/<int:event_id>", methods=['GET','POST'])
def event_approve(event_id):
    if request.method == 'POST':
        try:
            event = db_session.query(EventLog).get(event_id)  # type: EventLog
            event.approve = True
            db_session.commit()
            return jsonify(event.to_json('alert', blacklisted_attributes='serialized_alert'))
        except BaseException as e:
            app.kernel().app.logger.error(e)
            traceback.print_exc()
    else:
        return jsonify(db_session.query(EventLog).get(event_id).to_json(additional_attributes='alert', blacklisted_attributes='serialized_alert'))


@blueprint.route("/")
def index():
    return render_template("home/index.html")


STATION_CONTROLLER_STATES = {
    'running': 'Fut',
    'error': 'Hiba',
    'pending': 'Initicializálás'
}


@blueprint.route("/station_controller_state")
def station_controller_state():
    """
    Current state of the station contoller
    :return:
    """
    station_controller_state = app.kernel().state
    return jsonify({
        'state': station_controller_state,
        'message': STATION_CONTROLLER_STATES[station_controller_state]
    })


@blueprint.route("/login", methods=["GET", "POST"])
@public_route
def login():
    form = app.forms.login_form.LoginForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            current_app.logger.info("login submit validated")

            next_redirect = request.args.get('next')

            try:
                user_candidate = db_session.query(User).filter_by(username=form.username.data).one_or_none()
                if user_candidate and user_candidate.authenticated:
                    return render_template("home/login.html", form=form)
                user = db_session.query(User).filter_by(username=form.username.data, password=form.password.data).one()

                user.authenticated = True
                db_session.merge(user)
                # db_session.add(user)
                db_session.commit()
                
                login_user(user)

                # Tell Flask-Principal the identity changed
                identity_changed.send(current_app._get_current_object(), identity=Identity(user.id))
            except Exception as e:
                current_app.logger.warning(str(e))

            finally:
                return redirect(next_redirect or url_for('home.index'))
        else:
            current_app.logger.info("login is not valid")
            return render_template("home/login.html", form=form)
    else:
        current_app.logger.info("get login")
        return render_template("home/login.html", form=form)


@blueprint.route('/list-instruments')
def inst_test():
    equipments = db_session.query(Equipment).all()

    rtrn = ""

    for equipment in equipments:
        rtrn += "<strong>" + equipment.name + "</strong><br>"
        for instrument in equipment.instruments:
            rtrn += ("-" + instrument.name + "<br>")

        rtrn += "<hr>"
    return rtrn


@blueprint.route("/logout")
def logout():
    """Logout the current user."""
    user = current_user
    user.authenticated = False
    db_session.merge(user)
    # db_session.add(user)
    db_session.commit()
    logout_user()
    return redirect(url_for('home.index'))


@app.flask_app.errorhandler(500)
def page_not_found(e):
    current_app.logger.error(e)
    return render_template('500.html'), 500


@app.flask_app.errorhandler(404)
def page_not_found(e):
    current_app.logger.error("404 error")
    return render_template('404.html'), 404


@app.flask_app.errorhandler(403)
def page_forbidden(e):
    if hasattr(current_user, 'username'):
        current_app.logger.error("Access forbidden for user %s" % current_user.username)
    return render_template('403.html'), 403
