from flask import render_template, Blueprint, redirect, flash, request, url_for
from flask_login import login_user, logout_user, login_required
from werkzeug.local import LocalProxy

import app.forms.login_form
from app import flask_app
from app.models import User,Equipment
from flask import jsonify
import os
import datetime
import git
import logging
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
def index():
    flask_app.logger.info("get index page")
    return render_template("home/index.html")


@blueprint.route("/get_version")
def get_version():
    head_commit_time = git.Repo().head.commit.committed_datetime
    version = git.Git().describe()
    result = jsonify({'version':version,'time':head_commit_time.strftime('%Y-%m-%d %H:%M:%S')})
    flask_app.logger.info("get version=%s" % result)
    return result

@blueprint.route("/get_is_working")
def get_is_working():
    #TODO: hogy lehet h itt be vannak egetve meres nevek es nem az adatbazisbol veszi ki oket...
    measure_list = ['narda','field_strength_ek','frequency_ek_fft','field_strength_esmb','field_strength_esmb_fft','field_strength_hp','occupancy_hp'] # TODO:GPS request is missing
    measure_dict = {}
    for meas_name in measure_list:
        measure_dict[meas_name] = app.kernel().service(meas_name).get_is_working()

    return jsonify(measure_dict)



@blueprint.route("/login", methods=["GET", "POST"])
def login():
    print("home login render")
    form = app.forms.login_form.LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).one()

        login_user(user)
        flash("Logged in successfully.", "success")
        return redirect(request.args.get("next") or url_for(".home"))

    return render_template("home/login.html", form=form)

@app.flask_app.errorhandler(500)
def page_not_found(e):
    logging.getLogger('app').error(e)
    return render_template('500.html'), 500

@app.flask_app.errorhandler(404)
def page_not_found(e):
    logging.getLogger('app').error("404 error")
    return render_template('404.html'), 404

