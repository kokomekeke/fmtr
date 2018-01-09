from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, BooleanField ,StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.gps_request import MeasureGPSRequest
from datetime import datetime
kernel = app.kernel()
measure = kernel.service('gps_request')  # type: MeasureGPSRequest
labels = TypeLabelMap('gps_request')


@kernel.service_decorator('gps_request_form_factory')
class GPSRequestFormFactory():
    def create_form(self, data=None):

        return GPSRequestForm(data=data)



class GPSRequestForm(BaseMeasureForm):


    interval = IntegerField(labels.get_label('interval'), validators=[
        DataRequired('Measurement length is required.'),
        GreaterThan('period', allow_equal=True, message='Measurment length must be greater or equal to Sampling period.')
    ], default=10)

    period = IntegerField(labels.get_label('period'), validators=[DataRequired('Sampling period is required.')], default=1)


    name = StringField(labels.get_label('name'), default="GPS_request"+datetime.now().strftime("%Y%m%d"))