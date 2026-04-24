from datetime import datetime
from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField, Field
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

from fmeter.forms import antennas, mixers
from fmeter.forms.measurements.base import BaseMeasureForm
from fmeter.forms.validators import *
import fmeter
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.urh_demoduation import MeasureServiceURHDemodulation
from fmeter.models import Antenna, GlobalVar

MEASUREMENT_SLUG = 'urh_demodulation'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = fmeter.get_kernel()

measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceURHDemodulation
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class URHDemodulationFormFactory():
    def create_form(self, data=None):
        print("urh dem form creating")
        return URHDemodulationForm(data=data)


class URHDemodulationForm(BaseMeasureForm):

    esmb_id = IntegerField()
    rotator_id = IntegerField()
    # miki_id = IntegerField()
    agilent_id = IntegerField()


    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)

    interval = IntegerField(
        label=labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurment length must be greater or equal to Sampling period.'
            )
        ],
        default=10)
