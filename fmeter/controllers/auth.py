from flask import (
    render_template,
    jsonify,
    redirect,
    request,
    url_for,
    current_app,
    Blueprint
)
from flask_login import (
    login_user,
    logout_user,
    current_user
)
from flask_principal import (
    Identity,
    identity_changed
)
from fmeter.models import (
    User,
    EventLog,
    EventType,
    db_session
)
from fmeter.service_requests import new_event_log
from flask_babel import gettext as _

from fmeter.forms.login_form import LoginForm
from fmeter.utils import public_route

blueprint = Blueprint(
    name='auth',
    import_name=__name__,
    template_folder='../templates'
)

ACCESS_DENIED = "A megadott hozzáférési kulcsok érvénytelenek."


@blueprint.route("/login", methods=["GET", "POST"])
@public_route
def login():
    """
    Log-in the user
    """
    form = LoginForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            current_app.logger.info("Login submit is validated")
            next_redirect = request.args.get('next')

            try:

                user_candidate = db_session.query(User).filter_by(username=form.username.data).one_or_none()

                if user_candidate and user_candidate.validate_password(password=form.password.data):
                    user = user_candidate  # Login attempt is succesful
                    user.authenticated = True
                    db_session.merge(user)
                    db_session.commit()
                    login_user(user)
                    # Tell Flask-Principal the identity changed
                    identity_changed.send(current_app._get_current_object(), identity=Identity(user.id))

                    new_event_log(
                        message="Felhasználó %s belépett" % user.username,
                        type=EventType.USER_LOGGED_IN
                    )
                    db_session.commit()
                else:
                    return render_template("home/login.html", form=form, error_message=ACCESS_DENIED)

            except Exception as e:
                current_app.logger.error("Login process failed: " + str(e))
                return render_template("home/login.html", form=form, error_message=ACCESS_DENIED)

            return redirect(next_redirect or url_for('home.index'))
        else:
            current_app.logger.info("login is not valid")
            return render_template("home/login.html", form=form)
    else:
        if current_user.is_authenticated:
            return redirect("/")
        current_app.logger.info("get login")
        return render_template("home/login.html", form=form)


@blueprint.route("/logout")
def logout():
    """
    Logout the current user.
    """
    user = current_user
    user.authenticated = False
    db_session.merge(user)
    # db_session.add(user)
    db_session.commit()

    new_event_log(
        message="Felhasználó %s kilépett" % db_session.query(User).filter_by(id=current_user.id).first().username,
        type=EventType.USER_LOGGED_OUT
    )

    logout_user()
    return redirect(url_for('home.index'))


@blueprint.route("/api/user/modify-password", methods=['PUT'])
def modify_password():
    user = current_user
    current_password = request.data.get('current_password')
    new_password = request.data.get('new_password')
    confirm_new_password = request.data.get('confirm_new_password')

    if user.check_password(current_password):

        if new_password == confirm_new_password:

            user.set_password(new_password)
            db_session.commit()

            return jsonify(message=_('password successfully modified'))

        else:

            return jsonify(message=_('confirmation does not match password'))

    else:

        return jsonify(message=_('invalid password'))

