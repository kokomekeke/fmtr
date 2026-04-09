from wtforms import IntegerField, SelectField, StringField
from wtforms.validators import DataRequired
import fmeter
from fmeter.forms.measurements.base import BaseMeasureForm
from fmeter.forms.validators import *
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.agilent_selector import MeasureServiceAgilentSELECTOR

MEASUREMENT_SLUG = 'agilent_selector'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceAgilentSELECTOR
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class AgilentSELECTORFormFactory():
    def create_form(self, data=None):
        return AgilentSELECTORForm(data=data)


class AgilentSELECTORForm(BaseMeasureForm):

    interval = IntegerField(
        labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan('period', allow_equal=True,
                        message='Measurement length must be greater or equal to Sampling period.')
        ],
        default=10)

    period = IntegerField(
        labels.get_label('period'),
        validators=[DataRequired('Sampling period is required.')],
        default=1)

    channel_f = SelectField(
        labels.get_label('channel_f'),
        validators=[DataRequired('Channel is required.')],
        default='101',
        choices=[
            ('101', '101'), ('102', '102'), ('103', '103'),
            ('104', '104'), ('105', '105'), ('106', '106'),
            ('107', '107'), ('108', '108'), ('109', '109'),
            ('110', '110'),
        ])