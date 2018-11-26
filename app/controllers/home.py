import traceback
from datetime import datetime
from flask import jsonify
from flask import render_template, Blueprint, redirect, flash, request, url_for, current_app, abort, Response
from flask_login import login_user, login_required, logout_user, current_user
from flask_principal import Identity, identity_changed
from sqlalchemy import asc, desc

from app.models import Equipment, EventLog
import config
import app.forms.login_form
from app.models import User, db_session, Equipment, Role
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

def getEventLogBody(eventLog, columnSeparator, lineSeparator):
    returnString = ""
    for event in eventLog:
        returnString += lineSeparator + str(event.id) + columnSeparator + event.timestamp.strftime("%Y-%m-%d %H:%M:%S") + columnSeparator + event.message + columnSeparator
        if event.equipment is not None: returnString += event.equipment.name + columnSeparator
        else: returnString += columnSeparator
        if event.measure is not None: returnString += event.measure.name
    return returnString
def getEventLogAsCSVString(eventLog):
    returnString = "id;időbélyeg;üzenet;eszköz;mérés" + getEventLogBody(eventLog, ";", "\n")
    return bytes(returnString, "UTF-8")
def getEventLogAsString(eventLog):
    returnString = "id, időbélyeg, üzenet, eszköz, mérés" + getEventLogBody(eventLog, ", ", "\n")
    return bytes(returnString, "UTF-8")
@blueprint.route("/eventlog/export/<string:format>&<string:from_date>&<string:to_date>")
def eventlog_export(format, from_date, to_date):
    from_date = extractDate(from_date)
    to_date = extractDate(to_date)
    if (isDateValid(from_date) and isDateValid(to_date)):
        eventLog = events_between(from_date, to_date)
        if (format == "csv"):
            return Response(b"\xEF\xBB\xBF" + getEventLogAsCSVString(eventLog), mimetype="text/csv", headers={"Content-Type":"text/csv; charset=utf-8", "Content-disposition": "attachment; filename=eventlog_" + from_date + "_" + to_date + ".csv"})
        elif (format == "plain"):
            return Response(getEventLogAsString(eventLog), mimetype="text/plain", headers={"Content-Type":"text/plain; charset=utf-8", "Content-disposition": "attachment; filename=eventlog_" + from_date + "_" + to_date + ".txt"})
    return "FORMAT_ERROR"

def events_between(from_date, to_date):
    return db_session.query(EventLog).filter(EventLog.timestamp.between(from_date, to_date)).order_by(desc(EventLog.timestamp))
def event_count_between(from_date, to_date):
    return db_session.query(EventLog).filter(EventLog.timestamp.between(from_date, to_date)).count()

def extractDate(data):
    return data.split("=")[1]
def isDateValid(date):
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except:
        return False
    return True

MAX_EVENTS_TO_DISPLAY = 10000
@blueprint.route("/eventlog/<string:from_date>&<string:to_date>", methods=["POST"])
def eventlog(from_date, to_date):
    if request.method == "POST":
        from_date = extractDate(from_date)
        to_date = extractDate(to_date)
        if (isDateValid(from_date) and isDateValid(to_date)):
            if (event_count_between(from_date, to_date) > MAX_EVENTS_TO_DISPLAY):
                return "TOO_MANY_RECORD"
            return render_template("partials/event_log.html", from_date_validated = from_date, to_date_validated = to_date)
        return "FORMAT_ERROR";

@blueprint.route("/eventlog/get_events/<string:from_date_validated>&<string:to_date_validated>", methods=["POST"])
def eventlog_get_events(from_date_validated, to_date_validated):
    from_date_validated = extractDate(from_date_validated)
    to_date_validated = extractDate(to_date_validated)
    return render_template("partials/event_log_get_events.html", events = events_between(from_date_validated, to_date_validated))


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
    current_app.logger.info("get index page")
    event_list = events()
    return render_template("home/index.html", events = event_list)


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


@blueprint.route("/get_version")
def get_version():
    """
    Bináris verzió információ
    :return:
    """
    # Modul verzió kinyerése (PEP 396 -- Module Version Numbers)
    version = __import__('app').__version__
    try:
        # TODO: Kell még, csak emiatt a runtime-nak szüksége van rá, hogy git-ben legyen. Miért? Akkor inkább gitből mindig írjuk a setup.cfg-t
        import git
        repo_head = git.Repo().head
        head_commit_time = repo_head.commit.committed_datetime
        sha = repo_head.object.hexsha[:7]
    except BaseException as e:
        current_app.logger.warning(str(e))
        head_commit_time = datetime.now()
        sha = ''
    finally:
        result = jsonify({
            'version': '%s:%s' % (version, sha),
            'time': head_commit_time.strftime('%Y-%m-%d %H:%M:%S')
        })
    return result


@blueprint.route("/get_is_working")
@login_required
def get_is_working():
    if app.all_view_permission.can():
        eq_list = db_session.query(Equipment).filter_by(
            workstation_id=app.kernel().workstation.id
        ).order_by(asc(Equipment.name)).all()
    else:
        eq_list = db_session.query(Equipment).filter_by(
            workstation_id=app.kernel().workstation.id
        ).join(Equipment.roles).join(Role.users).filter_by(
            id=current_user.id
        ).order_by(asc(Equipment.name)).all()

    measure_list_eq = []
    for eq in eq_list:
        measure_list_eq.append(eq.slug)
    measure_dict = {}
    for eq in eq_list:
        measure_dict[eq.name] = {'state': app.kernel().service(eq.slug).get_is_working(),
                                 'alert_level': app.kernel().service(eq.slug).get_alert_level(),
                                 'slug': eq.slug}

    # Getting servertime for frontend indicator
    sys_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    #TODO get automatically the all network status

    #statuses={}
    statuses = [] #append to this field
    i=1
    inst_id=1

    ws_id = app.kernel().workstation.id
    equipments = db_session.query(Equipment).filter(Equipment.workstation_id == ws_id).all()

    while(1):

        try:
            #inst_id=str((equipments[inst_id - 1].id))
            ip_addr=str(equipments[inst_id-1].ip_addr)

            if ip_addr=="None":
                #for serial instruments
                ip_addr = str(equipments[inst_id - 1].port)
                #print('occ first serial exception:' + str(ip_addr))

            eq_slug=str(equipments[inst_id-1].slug)
            eq_name = str(equipments[inst_id - 1].name)


        except IndexError:
            break


        try:
            #eth_last = ip_addr[4]
            currentdict = {}
            slug_dict = {}
            name_dict = {}
            addr_dict={}
            actul_name = 'status'  # TODO name generation

            #print('curr addr:'+str(ip_addr))
            value=currentdict[actul_name] = test_resource_manager(str(ip_addr))  # TODO return the addr state
            value_slug=slug_dict['eq_slug'] = eq_slug  # TODO return the addr state
            value_slug = name_dict['eq_name'] = eq_name  # TODO return the addr state
            addr_dict['ip_addr'] = ip_addr

            if inst_id not in (config.Config.ETH_GPIB2_RESOURCES+config.Config.ETH_GPIB1_RESOURCES):
                ##if the instrument useing the eth-gpib skip
                dict_sum=[currentdict,slug_dict, name_dict, addr_dict]
                statuses.append(dict_sum)

            #statuses[actul_name]=value
            i=i+1


        except:
            inst_id=inst_id

        inst_id = inst_id + 1

    #additional system ip-s
    if(ws_id==1): #case of khrh
        #add gpib-eth 1 and 2
        gpib_ip_addr=[[{'eq_slug': 'eth_gpib1'}, {'eq_name': 'ETH-GPIB-1'}, {'ip_addr': str(config.Config.ETH_GPIB2_HOST)}], [{'eq_slug': 'eth_gpib2'}, {'eq_name': 'ETH-GPIB-2'}, {'ip_addr': str(config.Config.ETH_GPIB2_HOST)}], [{'eq_slug': 'storage'}, {'eq_name': 'STORAGE'}, {'ip_addr': str(config.Config.STORAGE_HOST)}]]
    else:
        gpib_ip_addr = [[{'eq_slug': 'storage'}, {'eq_name': 'STORAGE'}, {'ip_addr': str(config.Config.STORAGE_HOST)}]]
    i_gpib=0
    while(1):
            currentdict = {}
            slug_dict = {}
            name_dict = {}
            addr_dict = {}
            #print('current gpib:'+str(gpib_ip_addr[i_gpib][2]['ip_addr']))

            try:
                currentdict['status'] = test_resource_manager(str(gpib_ip_addr[i_gpib][2]['ip_addr']))  # TODO return the addr state

            except IndexError:
                break

            slug_dict['eq_slug'] = str(gpib_ip_addr[i_gpib][0]['eq_slug'])  # TODO return the addr state
            name_dict['eq_name'] = str(gpib_ip_addr[i_gpib][1]['eq_name'])  # TODO return the addr state
            addr_dict['ip_addr'] = gpib_ip_addr[i_gpib][2]['ip_addr']

            dict_sum = [currentdict, slug_dict, name_dict, addr_dict]

            statuses.append(dict_sum)
            i_gpib=i_gpib+1

    additional_sys = []  # append to this field
    slug_dict = {}
    name_dict = {}
    value_dict={}
    slug_dict['slug'] = 'sys_time'
    name_dict['label_name'] = 'RENDSZER IDŐ'
    value_dict['value'] = sys_time
 
    dict_sum = [slug_dict, name_dict, value_dict]

    additional_sys.append(dict_sum)

    statuses={'inst_statuses':statuses,'sys_statuses':additional_sys}


    #TODO residual addition concatenate to data
    #return the considered json format
    return jsonify(statuses)


@blueprint.route("/login", methods=["GET", "POST"])
def login():
    form = app.forms.login_form.LoginForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            current_app.logger.info("login submit validated")

            next = request.args.get('next')

            try:
                user = User.query.filter_by(
                    username=form.username.data,
                    password=form.password.data
                ).one()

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
                return redirect(next or url_for('home.index'))
        else:
            current_app.logger.info("login is not valid")
            return render_template("home/login.html", form=form)
    else:
        current_app.logger.info("get login")
        return render_template("home/login.html", form=form)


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
