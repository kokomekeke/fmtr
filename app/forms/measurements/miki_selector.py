from wtforms import IntegerField
from wtforms import SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import app
from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.miki_selector import MeasureServiceMikiSELECTOR

MEASUREMENT_SLUG = 'miki_selector'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceMikiSELECTOR
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class MikiSELECTORFormFactory():
    def create_form(self, data=None):
        print("creating miki form")
        return MikiSELECTORForm(data=data)


class MikiSELECTORForm(BaseMeasureForm):
    print("miki form")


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


    ant_addr_f = IntegerField(
        labels.get_label('ant_addr_f'),
        validators=[
            DataRequired('Antenna addr is required')
        ], default=1)
