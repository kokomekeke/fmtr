import re
from sqlalchemy import asc

from app.measurements.base import MeasureService

from datetime import datetime
import json
import jsonpickle
import unicodedata

from flask import (
    request,
    url_for,
    redirect,
    current_app
)

from flask_login import current_user
from werkzeug.routing import BuildError

from app.label_map import LabelMap, labels
from app.models import (
    Equipment,
    Role,
    db_session,
    Antenna,
    GlobalVar
)

import app

kernel = app.kernel()


def redirect_url(default='home.index'):
    return request.args.get('next') or request.referrer or url_for(default)


def fs_friendly_str(input_str):
    """ 
    Removes accents, makes strings lowercase and replaces spaces with underscore
    :param input_str: String to be formatted
    :return: Formatted string
    """
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    return u"".join([c for c in nfkd_form if not unicodedata.combining(c)])\
              .replace(" ", "_")\
              .replace(":", "_")\
              .lower()


@kernel.app.template_filter('datetime')
def _datetime(s, format='%Y-%m-%d %H:%M:%S'):
    if s is not None:
        s = s.timestamp() if isinstance(s, datetime) else s
        return datetime.fromtimestamp(s).strftime(format)
    else:
        return 'Végtelen'


@kernel.app.template_filter('bool2text')
def bool_to_text(boolean_value: bool) -> str:
    return "On" if boolean_value else "Off"


@kernel.app.template_filter('antenna')
def antenna_filter(value) -> str:
    return db_session.query(Antenna).get(value).name


# @kernel.app.template_filter('variable_name')
# def variable_name_filter(value):
#     return db_session.query(GlobalVar).filter_by(slug=value).one().name


@kernel.app.template_filter('hertz')
def hertz(value) -> str:
    value = float(value)
    return ('%.' + str(MeasureService.EQUIPMENT_PARAMETER_DISPLAY_PRECISION) + 'f Hz') % value


@kernel.app.template_filter('label')
def labelmap_filter(value, name):
    return labels[name][value]


@kernel.app.template_filter('increment')
def increment_filter(value, p):
    return float(value) + p


@kernel.app.template_filter('choices')
def choices(key, choices):
    l = [y for x, y in choices if x == key]
    return ", ".join(l)


@kernel.app.template_filter('from_json')
def from_json(string):
    return jsonpickle.decode(string)


@kernel.app.template_filter('to_json')
def to_json(data):
    return jsonpickle.encode(data)


@kernel.app.template_filter('to_name')
def to_name(equipment_slug):
    if equipment_slug == 'occupancy_hp':
        return 'HP sávfoglaltsági'
    elif equipment_slug == 'narda':
        return 'Narda'
    elif equipment_slug == 'field_strength_hp':
        return 'HP térerősség'
    elif equipment_slug == 'field_strength_esmb':
        return 'ESMB térerősség'
    elif equipment_slug == 'field_strength_esmb_fft':
        return 'ESMB+FFT térerősség'
    elif equipment_slug == 'frequency_ek_fft':
        return 'EK895+FFT frekvencia'
    elif equipment_slug == 'field_strength_ek':
        return 'EK895 térerősség'
    elif equipment_slug == 'fft_frequency_corr':
        return 'FFT frekvencia korrekció'
    elif equipment_slug == 'esmb_fft_frequency_corr':
        return 'ESMBFFT frekvencia korrekció'
    else:
        return equipment_slug


@kernel.app.context_processor
def inject_label_map():
    return dict(label_map=LabelMap)

# TODO: Ez itt mindenképp általánosítani kell
@kernel.app.context_processor
def inject_url_for_other_page():
    def url_for_other_page(page, opened_measure_id=None, outer_page=None):
        args = request.view_args.copy()
        
        if outer_page and opened_measure_id:
            args['active_result_page'] = page
            args['page'] = outer_page
            args['opened_measure_id'] = opened_measure_id
        else:
            args['page'] = page

        return url_for(request.endpoint, **args)

    return dict(url_for_other_page=url_for_other_page)


@kernel.app.context_processor
def inject_equipments():
    def get_equipments():

        kernel.app.logger.warning('Show all measurements: %s' % kernel.app.config['SHOW_ALL_MEASUREMENT'])

        if kernel.app.config['SHOW_ALL_MEASUREMENT']:
            return db_session.query(Equipment).order_by(asc(Equipment.workstation_id)).order_by(asc(Equipment.name)).all()
        else:
            user = current_user

            if current_user.is_authenticated:
                if app.all_view_permission.can():
                    equipments = db_session.query(Equipment).filter_by(
                        workstation_id=kernel.current_workstation.id,
                        visible=True
                    ).order_by(asc(Equipment.name)).all()
                else:
                    equipments = db_session.query(Equipment).filter_by(
                        workstation_id=app.kernel().workstation.id,
                        visible=True
                    ).join(Equipment.roles).join(Role.users).filter_by(
                        id=user.id
                    ).order_by(asc(Equipment.name)).all()

                kernel.app.logger.info(
                    'Inject equipments on workstation[slug=%s] as user[username=%s], result count: %d' % (
                        kernel.workstation.slug,
                        current_user.username,
                        len(equipments)
                    ))

                return equipments

            else:
                return []

    return dict(get_equipments=get_equipments)


@kernel.app.context_processor
def query_equipment():
    def query_eq(slug):
        equipment = db_session.query(Equipment).filter_by(
            slug=slug,
            workstation_id=app.kernel().workstation.id
        ).first()
        return equipment

    return dict(query_eq=query_eq)


def try_url_for(endpoint, **values):
    try:
        return url_for(endpoint, **values)
    except BuildError:
        return None


@kernel.app.context_processor
def inject_try_url_for():
    return dict(try_url_for=try_url_for)


@kernel.app.context_processor
def inject_now():
    def now():
        return datetime.now()
    return dict(now=now)


@kernel.app.context_processor
def inject_kernel():
    return dict(kernel=app.kernel())


@kernel.app.context_processor
def inject_system_clock():
    return dict(system_clock=dict(
        date=current_app.extensions['system_clock'].date,
        time=current_app.extensions['system_clock'].time
    ))


@kernel.app.context_processor
def inject_base():
    """
    Layout level Jinja variables injected to template context
    :return:
    """
    # Modul verzió kinyerése (PEP 396 -- Module Version Numbers)
    version = __import__('app').__version__
    try:
        # TODO: Kell még, csak emiatt a runtime-nak szüksége van rá, hogy git-ben legyen.
        #       Miért? Akkor inkább gitből mindig írjuk a setup.cfg-t
        import git
        repo_head = git.Repo().head
        head_commit_time = repo_head.commit.committed_datetime
        sha = repo_head.object.hexsha[:7]
    except BaseException as e:
        current_app.logger.warning(str(e))
        head_commit_time = datetime.now()
        sha = ''
    finally:
        return dict(
            base=dict(
              version='%s:%s' % (version, sha),
              last_update=head_commit_time.strftime('%Y-%m-%d %H:%M:%S'),
              error_reporting_tel=kernel.current_workstation.error_reporting_tel,
              error_reporting_email=kernel.current_workstation.error_reporting_email
            )
        )


@kernel.app.context_processor
def inject_equipment_states():
    if current_app.config['DISABLE_IS_WORKING']:
        return dict(equipment_states=None)
    else:
        return dict(equipment_states=json.dumps(current_app.extensions['is_working'].dao.equipments))


@kernel.app.context_processor
def inject_is_working():
    if current_app.config['DISABLE_IS_WORKING']:
        return dict(is_working=None)
    else:
        return dict(is_working=dict(instruments=json.dumps(current_app.extensions['is_working'].dao.instruments),
                                    devices=json.dumps(current_app.extensions['is_working'].dao.devices),
                                    logged_in_users=json.dumps(current_app.extensions['is_working'].dao.logged_in_users)))


@kernel.app.context_processor
def globalvariable():
    def _get_globalvariable(variable_slug):
        return db_session.query(GlobalVar).filter_by(slug=variable_slug).one()

    return dict(globalvariable=_get_globalvariable)


def __str2time(string, time_format='%Y-%m-%d_%H:%M:%S'):
    if string is None:
        string = ''
    try:
        time = datetime.strptime(string, time_format)
    except ValueError:
        if not string == '':
            kernel.app.logger.error('Input string does not match time_format... inpstr: "{}"'.format(string))
        time = None

    return time


def public_route(decorated_function):
    decorated_function.is_public = True
    return decorated_function


def route_not_available_on_storage(decorated_function):
    """
    Guard decorator for routes which are not meant to be used on the storage server.
    :param decorated_function:
    :return: if on Storage server then redirect certain routes otherwise just passing fwd the decorated_function.
    """
    if kernel.current_workstation.slug == "hun_tarnok_data":
        return redirect("/")
    else:
        return decorated_function


@kernel.app.context_processor
def storage():
    return dict(storage=kernel.app.config['DISABLE_UI_EDIT'])
