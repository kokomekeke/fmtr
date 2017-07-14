import jsonpickle
from flask import request, url_for
from werkzeug.routing import BuildError
from app import kernel
from datetime import datetime
from app.label_map import LabelMap
from app.models import Equipment

app = kernel().app


def redirect_url(default='home.index'):
    return request.args.get('next') or \
           request.referrer or \
           url_for(default)


@app.template_filter('datetime')
def _datetime(s, format='%Y-%m-%d %H:%M:%S'):
    s = s.timestamp() if isinstance(s, datetime) else s

    return datetime.fromtimestamp(s).strftime(format)


@app.template_filter('bool2text')
def bool_to_text(bool):
    return "On" if bool else "Off"


@app.template_filter('hertz')
def hertz(value):
    value = float(value)
    if value < 1000:
        return "%.2f Hz" % value
    elif value < 1000000:
        return "%.2f kHz" % (value / 1000)
    else:
        return "%.2f MHz" % (value / 1000000)


@app.template_filter('choices')
def choices(key, choices):
    l = [y for x, y in choices if x == key]
    return ", ".join(l)


@app.template_filter('from_json')
def from_json(string):
    return jsonpickle.decode(string)


@app.template_filter('to_json')
def to_json(data):
    return jsonpickle.encode(data)


@app.context_processor
def inject_label_map():
    return dict(label_map=LabelMap)


@app.context_processor
def inject_url_for_other_page():
    def url_for_other_page(page):
        args = request.view_args.copy()
        args['page'] = page
        return url_for(request.endpoint, **args)

    return dict(url_for_other_page=url_for_other_page)

@app.context_processor
def inject_equipments():

    def get_equipments():
        return Equipment.query.all()

    return dict(get_equipments=get_equipments)


@app.context_processor
def inject_try_url_for():

    def try_url_for(endpoint, **values):
        try:
            return url_for(endpoint, **values)
        except BuildError:
            return None

    return dict(try_url_for=try_url_for)

@app.context_processor
def inject_now():

    def now():
        return datetime.now()

    return dict(now=now)