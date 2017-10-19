from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import BooleanField, StringField
from app.label_map import TypeLabelMap

labels = TypeLabelMap('base_measure')



class BaseMeasureForm(FlaskForm):
    print("base measure form")
    name = StringField(labels.get_label('name'), default=datetime.now().strftime("%Y%m%d"))

    auto_export = BooleanField(labels.get_label('auto_export'), default=True)