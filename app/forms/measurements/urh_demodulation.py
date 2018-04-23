from datetime import datetime
from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField, Field
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

from app.forms import antennas, mixers
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.urh_demoduation import MeasureServiceURHDemodulation
from app.models import Antenna, GlobalVar

MEASUREMENT_SLUG = 'urh_demodulation'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()

measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceURHDemodulation
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class URHDemodulationFormFactory():
    def create_form(self, data=None):
        print("urh dem form creating")
        return URHDemodulationForm(data=data)


class URHDemodulationForm(BaseMeasureForm):
    print("esmb fft form")

    esmb_id = IntegerField()
    rotator_id = IntegerField()
    miki_id = IntegerField()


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
