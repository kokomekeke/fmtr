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


# @app.errorhandler(500)
# def internal_error(e):
#     return render_template('500.html',e),500

# current_app.logger.setLevel(logging.DEBUG)

# flask_app.logger.addHandler(logging.getLogger(__name__))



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
@login_required
def index():
    equipment_info = json.dumps(get_equipment_info())
    return render_template("home/index.html",
                           equipment_info=equipment_info)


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


@blueprint.route("/api/equipment-info", methods=['GET'])
@login_required
def equipment_info_endpoint():
    equipment_info = get_equipment_info()
    return jsonify(equipment_info)


@blueprint.route("/login", methods=["GET", "POST"])
def login():
    form = app.forms.login_form.LoginForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            current_app.logger.info("login submit validated")

            next_redirect = request.args.get('next')

            try:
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
@login_required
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


def get_equipment_info():
    statuses = []
    i = 1
    inst_id = 1

    current_workstation_id = app.kernel().workstation.id
    equipments = db_session.query(Equipment).filter(Equipment.workstation_id == current_workstation_id).all()

    while True:

        try:

            address = str(equipments[inst_id - 1].ip_addr)

            regex = re.compile(
                "^(([0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])\.){3}([0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])$")
            connection_type = "IP" if regex.match(address) else "GPIB"

            if address == "None":
                # for serial instruments
                connection_type = "SERIAL"
                address = str(equipments[inst_id - 1].port)

            eq_slug = str(equipments[inst_id - 1].slug)
            eq_name = str(equipments[inst_id - 1].name)

        except IndexError:
            break

        try:
            status = test_resource_manager(str(address))

            equipment = dict(
                slug=eq_slug,
                name=eq_name,
                status=status,
                connection=dict(type=connection_type, address=address)
            )

            if inst_id not in (config.Config.ETH_GPIB2_RESOURCES + config.Config.ETH_GPIB1_RESOURCES):
                # if the instrument useing the eth-gpib skip
                statuses.append(equipment)

            i += 1

        except:
            inst_id = inst_id

        inst_id = inst_id + 1

    # System IP-s
    if (current_workstation_id == 1):  # case of khrh
        # add gpib-eth 1 and 2
        gpib_ip_addr = [[{'eq_slug': 'eth_gpib1'},
                         {'eq_name': 'ETH-GPIB-1'},
                         {'ip_addr': str(config.Config.ETH_GPIB2_HOST)}],
                        [{'eq_slug': 'eth_gpib2'},
                         {'eq_name': 'ETH-GPIB-2'},
                         {'ip_addr': str(config.Config.ETH_GPIB2_HOST)}],
                        [{'eq_slug': 'storage'}, {'eq_name': 'STORAGE'},
                         {'ip_addr': str(config.Config.STORAGE_HOST)}]]
    else:
        gpib_ip_addr = [[{'eq_slug': 'storage'},
                         {'eq_name': 'STORAGE'},
                         {'ip_addr': str(config.Config.STORAGE_HOST)}]]

    i_gpib = 0
    while True:

        try:
            status = test_resource_manager(str(gpib_ip_addr[i_gpib][2]['ip_addr']))

        except IndexError:
            break

        equipment = dict(
            status=status,
            slug=str(gpib_ip_addr[i_gpib][0]['eq_slug']),
            name=str(gpib_ip_addr[i_gpib][1]['eq_name']),
            connection=dict(type="IP", address=gpib_ip_addr[i_gpib][2]['ip_addr'])
        )

        statuses.append(equipment)
        i_gpib += 1

    return statuses
