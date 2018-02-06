from flask_login import LoginManager

import app
from app.models import User

# login_manager = LoginManager(app=app.kernel().app)
# login_manager.login_view = "home.login"
#
#
# @login_manager.user_loader
# def load_user(user_id):
#     return User.query.get(user_id)
