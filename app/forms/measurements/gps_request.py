from flask_wtf import FlaskForm
from wtforms import IntegerField
from wtforms.validators import DataRequired
import app
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.gps_request import MeasureGPSRequest

kernel = app.kernel()
measure = kernel.service('gps_request')  # type: MeasureGPSRequest
labels = TypeLabelMap('gps_request')


@kernel.service_decorator('gps_request_form_factory')
class GPSRequestFormFactory():
    def create_form(self, data=None):
        print("creating gps form")
        return GPSRequestForm(data=data)


def antennas():
    print("antennas for gps")
    # return measure.equipment_db.antennas.all()
    return measure.equipment_db.antennas


class GPSRequestForm(BaseMeasureForm):

    interval = IntegerField(labels.get_label('interval'), validators=[
        DataRequired('Measurement length is required.'),
        GreaterThan('period', allow_equal=True, message='Measurment length must be greater or equal to Sampling period.')
    ], default=10)

    period = IntegerField(labels.get_label('period'), validators=[DataRequired('Sampling period is required.')], default=1)
