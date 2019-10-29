from flask_wtf import FlaskForm
from flask_babel import gettext as _
from wtforms import PasswordField, StringField
from wtforms import validators


class LoginForm(FlaskForm):
    error_msg = 'Invalid username or password'

    username = StringField(
        label=_('Username'),
        validators=[validators.DataRequired()]
    )

    password = PasswordField(
        label=_('Password'),
        validators=[validators.DataRequired()]
    )
