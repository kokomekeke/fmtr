from wtforms import IntegerField
from wtforms.validators import DataRequired

import app
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.duodem import MeasureServiceDuodem

MEASUREMENT_SLUG = 'duodem'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceDuodem
# TODO: recheck
labels = TypeLabelMap('gps_request')


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class DuodemFormFactory():
    def create_form(self, data=None):
        print("creating duodem form")
        return DuodemForm(data=data)


class DuodemForm(BaseMeasureForm):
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

    period = IntegerField(
        label=labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)
