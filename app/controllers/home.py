import logging

import git
from flask import jsonify
from flask import render_template, Blueprint, redirect, flash, request, url_for, current_app, abort
from flask_login import login_user, login_required, logout_user, current_user
from flask_principal import Identity, identity_changed

import app.forms.login_form
from app.models import User, db_session

blueprint = Blueprint(
    'home',
    __name__,
    template_folder='../templates'
)


# @app.errorhandler(500)
# def internal_error(e):
#     return render_template('500.html',e),500

# current_app.logger.setLevel(logging.DEBUG)

# flask_app.logger.addHandler(logging.getLogger(__name__))

@blueprint.route("/")
@login_required
def index():
    current_app.logger.info("get index page")
    return render_template("home/index.html")


@blueprint.route("/get_version")
@login_required
def get_version():
    head_commit_time = git.Repo().head.commit.committed_datetime
    version = git.Git().describe()
    result = jsonify({'version': version, 'time': head_commit_time.strftime('%Y-%m-%d %H:%M:%S')})
    current_app.logger.info("get version=%s" % result)
    return result


@blueprint.route("/get_is_working")
@login_required
def get_is_working():
    measure_list = ['narda', 'field_strength_ek', 'frequency_ek_fft', 'field_strength_esmb', 'field_strength_esmb_fft',
                    'field_strength_hp', 'occupancy_hp']  # TODO:GPS request is missing
    measure_dict = {}
    for meas_name in measure_list:
        measure_dict[meas_name] = app.kernel().service(meas_name).get_is_working()

    return jsonify(measure_dict)


@blueprint.route("/login", methods=["GET", "POST"])
def login():
    form = app.forms.login_form.LoginForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            current_app.logger.info("login submit validated")

            next = request.args.get('next')

            try:
                user = User.query.filter_by(
                    username=form.username.data,
                    password=form.password.data
                ).one()

                user.authenticated = True
                db_session.merge(user)
                # db_session.add(user)
                db_session.commit()

                login_user(user)
                flash('Logged in successfully.')

                # Tell Flask-Principal the identity changed
                identity_changed.send(current_app._get_current_object(), identity=Identity(user.id))
            except Exception as e:
                current_app.logger.warning(str(e))


            finally:
                return redirect(next or url_for('home.index'))
        else:
            current_app.logger.info("login is not valid")
            return render_template("home/login.html", form=form)
    else:
        current_app.logger.info("get login")
        return render_template("home/login.html", form=form)


@blueprint.route("/logout")
@login_required
def logout():
    """Logout the current user."""
    user = current_user
    user.authenticated = False
    db_session.merge(user)
    # db_session.add(user)
    db_session.commit()
    logout_user()
    return redirect(url_for('home.index'))


@app.flask_app.errorhandler(500)
def page_not_found(e):
    current_app.logger.error(e)
    return render_template('500.html'), 500


@app.flask_app.errorhandler(404)
def page_not_found(e):
    current_app.logger.error("404 error")
    return render_template('404.html'), 404


@app.flask_app.errorhandler(403)
def page_forbidden(e):
    if hasattr(current_user, 'username'):
        current_app.logger.error("Access forbidden for user %s" % current_user.username)
    return render_template('403.html'), 403
