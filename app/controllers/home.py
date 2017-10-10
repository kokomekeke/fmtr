from flask import render_template, Blueprint, redirect, flash, request, url_for
from flask_login import login_user, logout_user, login_required
import app.forms.login_form
from app.models import User


blueprint = Blueprint(
    'home',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/")
def index():
    print("home index render")
    return render_template("home/index.html")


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
