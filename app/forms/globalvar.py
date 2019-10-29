from flask_wtf import FlaskForm
from wtforms import DecimalField, StringField,IntegerField
from wtforms.ext.sqlalchemy.fields import QuerySelectMultipleField
from wtforms.validators import DataRequired,InputRequired,NumberRange
from app.models import Equipment, GlobalVar
from app import kernel
from flask import current_app

def equipments():

    return kernel().service("db").session.query(Equipment).all()


class GlobalVarForm(FlaskForm):
    name = StringField(
              label="Name",
              validators=[DataRequired('Name field is required')]
           )

    k_factor = DecimalField(
                  label="K factor",
                  validators=[
                      InputRequired('K factor field is required'),
                      NumberRange(min=-10000, max=30000000)
                  ]
               )


