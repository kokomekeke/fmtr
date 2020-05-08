from flask_wtf import Form
from wtforms import PasswordField, StringField
from wtforms import validators
from fmeter.models import User


class RegisterForm(Form):
    error_msg = 'Invalid username or password'

    username = StringField(
        label='Username',
        validators=[validators.DataRequired(), validators.Length(max=255)]
    )

    password = PasswordField(
        label='Password',
        validators=[validators.DataRequired(), validators.Length(min=8)]
    )

    confirm = PasswordField(
        label='Password',
        validators=[validators.DataRequired(), validators.EqualTo('password')]
    )

    def validate(self):
        check_validate = super(RegisterForm, self).validate()

        if not check_validate:
            return False

        user = User.query.filter_by(username=self.username.data).first()
        if user:
            self.username.errors.append("User with that name already exists.")
            return False

        return True
