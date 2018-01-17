import jsonpickle
from flask import request, url_for
from werkzeug.routing import BuildError
from app import kernel
from datetime import datetime
from app.label_map import LabelMap
from app.models import Equipment
app = kernel().app
print("utils py,some overrids for template filtsr and context processors")

def redirect_url(default='home.index'):
    return request.args.get('next') or \
           request.referrer or \
           url_for(default)


@app.template_filter('datetime')
def _datetime(s, format='%Y-%m-%d %H:%M:%S'):
    print("datetiem")
    s = s.timestamp() if isinstance(s, datetime) else s

    return datetime.fromtimestamp(s).strftime(format)


@app.template_filter('bool2text')
def bool_to_text(bool):
    print("bool to text")
    return "On" if bool else "Off"


@app.template_filter('hertz')
def hertz(value):
    print("hertzing")
    value = float(value)
    if value < 1000:
        return "%.2f Hz" % value
    elif value < 1000000:
        return "%.2f kHz" % (value / 1000)
    else:
        return "%.2f MHz" % (value / 1000000)


@app.template_filter('choices')
def choices(key, choices):
    print("choices")
    l = [y for x, y in choices if x == key]
    return ", ".join(l)


@app.template_filter('from_json')
def from_json(string):
    print("from json jsonpickle decode")
    return jsonpickle.decode(string)


@app.template_filter('to_json')
def to_json(data):
    print("to json jsonpikcle encode")
    return jsonpickle.encode(data)

@app.template_filter('to_name')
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
    else:
        return equipment_slug


@app.context_processor
def inject_label_map():
    print("inject label map")
    return dict(label_map=LabelMap)


@app.context_processor
def inject_url_for_other_page():
    print("inject url for other page")
    def url_for_other_page(page):
        args = request.view_args.copy()
        args['page'] = page
        return url_for(request.endpoint, **args)

    return dict(url_for_other_page=url_for_other_page)

@app.context_processor
def inject_equipments():
    print("injecting eq s")
    def get_equipments():
        return Equipment.query.all()

    return dict(get_equipments=get_equipments)
@app.context_processor
def query_equipment():
    def query_eq(slug):
        equipment = Equipment.query.filter(Equipment.slug == slug).first()
        return equipment
    return dict(query_eq=query_eq)

@app.context_processor
def inject_try_url_for():
    print("injecting url fors")
    def try_url_for(endpoint, **values):
        try:
            return url_for(endpoint, **values)
        except BuildError:
            return None

    return dict(try_url_for=try_url_for)

@app.context_processor
def inject_now():
    print("injecting now")
    def now():
        return datetime.now()

    return dict(now=now)