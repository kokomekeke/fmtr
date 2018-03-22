from wtforms import IntegerField
from wtforms import SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import app
from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.antenna_rotator import MeasureServiceAntennaROTATOR

MEASUREMENT_SLUG = 'antenna_rotator'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceAntennaROTATOR
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class AntennaROTATORFormFactory():
    def create_form(self, data=None):
        print("creating antenna form")
        return AntennaROTATORForm(data=data)


class AntennaROTATORForm(BaseMeasureForm):
    print("create only ant rot form")

    interval = IntegerField(
        labels.get_label('interval'), validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurment length must be greater or equal to Sampling period.')
        ], default=10)

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)

    set_pos_f = IntegerField(
        labels.get_label('set_pos_f'),
        validators=[
            DataRequired('Measurement time is required')
        ], default=0)

    act_pos_f = IntegerField(
        labels.get_label('act_pos_f'),
        validators=[
            DataRequired('Measurement time is required')
        ], default=0)
