from flask import current_app
from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField
from wtforms import validators
from app.models import User, db_session


class LoginForm(FlaskForm):
    error_msg = 'Invalid username or password'

    username = StringField(
        'Felhasználónév',
        validators=[validators.DataRequired()]
    )

    password = PasswordField(
        'Jelszó',
        validators=[validators.DataRequired()]
    )
