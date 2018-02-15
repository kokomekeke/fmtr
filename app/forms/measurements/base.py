print('IMPORT APP.FORMS.MEASUREMENTS.BASE')
from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import BooleanField
from wtforms import StringField
from app.label_map import TypeLabelMap

labels = TypeLabelMap('base_measure')


class BaseMeasureForm(FlaskForm):
    name = StringField(
        labels.get_label('name'),
        default="" + datetime.now().strftime("%Y%m%d"))
    auto_export = BooleanField(
        labels.get_label('auto_export'),
        default=False)
