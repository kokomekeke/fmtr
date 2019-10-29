from flask_wtf import FlaskForm
from wtforms import IntegerField
from wtforms.validators import DataRequired
import fmeter
from fmeter.forms.measurements.base import BaseMeasureForm
from fmeter.forms.validators import *
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.gps_request import MeasureServiceGPSRequest
from fmeter.models import Antenna
from wtforms.validators import DataRequired, Optional
from fmeter.forms.measurements.base import  validate_max_limit_f

kernel = fmeter.get_kernel()
measure = kernel.service('gps_request')  # type: MeasureServiceGPSRequest
labels = TypeLabelMap('gps_request')


@kernel.service_decorator('gps_request_form_factory')
class GPSRequestFormFactory():
    def create_form(self, data=None):
        print("creating gps form")
        return GPSRequestForm(data=data)


def antennas():
    sess = kernel.service("db").session
    antennak = sess.query(Antenna).filter(Antenna.equipments.any(slug=measure.equipment_db.slug)).all()
    return antennak


class GPSRequestForm(BaseMeasureForm):
    interval = IntegerField(
        labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan('period', allow_equal=True,
                        message='Measurment length must be greater or equal to Sampling period.')
        ],
        default=10)

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)

    min_limit_f = IntegerField(
        labels.get_label('min_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
        ],
        default=0)

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_max_limit_f,
        ],
        default=2)
