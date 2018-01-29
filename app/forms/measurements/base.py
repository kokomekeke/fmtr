from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import BooleanField, StringField
from app.label_map import TypeLabelMap

labels = TypeLabelMap('base_measure')



class BaseMeasureForm(FlaskForm):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("base measure form")


    auto_export = BooleanField(labels.get_label('auto_export'), default=True)