from flask_wtf import FlaskForm
from wtforms import IntegerField
from wtforms.validators import DataRequired
import app
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.duodem import MeasureDuodem

kernel = app.kernel()
measure = kernel.service('duodem')  # type: MeasureDuodem
labels = TypeLabelMap('gps_request')


@kernel.service_decorator('duodem_form_factory')
class DuodemFormFactory():
    def create_form(self, data=None):
        print("creating duodem form")
        return DuodemForm(data=data)


def antennas():
    print("antennas for duodem")
    # return measure.equipment_db.antennas.all()
    return measure.equipment_db.antennas


class DuodemForm(BaseMeasureForm):

    interval = IntegerField(labels.get_label('interval'), validators=[
        DataRequired('Measurement length is required.'),
        GreaterThan('period', allow_equal=True, message='Measurment length must be greater or equal to Sampling period.')
    ], default=10)

    period = IntegerField(labels.get_label('period'), validators=[DataRequired('Sampling period is required.')], default=1)
