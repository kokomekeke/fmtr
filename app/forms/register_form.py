from flask_wtf import Form
from wtforms import PasswordField, StringField
from wtforms import validators
from app.models import User


class RegisterForm(Form):
    error_msg = 'Invalid username or password'

    username = StringField(
        'Username',
        validators=[validators.DataRequired(), validators.Length(max=255)]
    )

    password = PasswordField(
        'Password',
        validators=[validators.DataRequired(), validators.Length(min=8)]
    )

    confirm = PasswordField(
        'Password',
        validators=[validators.DataRequired(), validators.EqualTo('password')]
    )

    def validate(self):
        print("validating register form")
        check_validate = super(RegisterForm, self).validate()

        if not check_validate:
            return False

        user = User.query.filter_by(username=self.username.data).first()
        if user:
            self.username.errors.append("User with that name already exists.")
            return False

        return True
