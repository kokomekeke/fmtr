from flask_wtf import Form
from wtforms import PasswordField, StringField
from wtforms import validators
from app.models import User


class LoginForm(Form):
    error_msg = 'Invalid username or password'

    username = StringField(
        'Username',
        validators=[validators.DataRequired()]
    )

    password = PasswordField(
        'Password',
        validators=[validators.DataRequired()]
    )

    def validate(self):
        print("validating login form")
        check_validate = super(LoginForm, self).validate()

        if not check_validate:
            return False

        user = User.query.filter_by(username=self.username.data).first()
        if not user:
            self.username.errors.append(self.error_msg)
            return False

        if not user.check_password(self.password.data):
            self.username.errors.append(self.error_msg)
            return False

        return True
