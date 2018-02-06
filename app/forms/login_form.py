from flask import current_app
from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField
from wtforms import validators
from app.models import User


class LoginForm(FlaskForm):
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
        check_validate = super(LoginForm, self).validate()

        user_authenticated = False

        if check_validate is True:
            user = User.query.filter_by(username=self.username.data).first()
            if not user:
                self.username.errors.append(self.error_msg)
                user_authenticated = False
                current_app.logger.warning('User[username=%s] authentication failed: %s' % (self.username.data, self.error_msg))
            else:
                user_authenticated = True
                current_app.logger.info('User[username=%s] authenticated successfully' % self.username.data)
        else:
            current_app.logging.warning('LoginForm validation failed')

        return check_validate and user_authenticated

