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
    measure_narda = app.kernel().service('narda') # type: MeasureNarda
    ek_measure = app.kernel().service('field_strength_ek')  # type: MeasureFieldStrengthEK
    ek_fft_measure = app.kernel().service('frequency_ek_fft')  # type: MeasureFFTfrequencycorrection
    measure_esmb = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB
    measure_hp = app.kernel().service('field_strength_hp')  # type: MeasureFieldStrengthHP
    measure_oc_hp = app.kernel().service('occupancy_hp')  # type: MeasureOccupancyHP
    return render_template("home/index.html",ek_measure= ek_measure,measure_narda = measure_narda,measure_esmb = measure_esmb,measure_hp = measure_hp,measure_oc_hp = measure_oc_hp,ek_fft_measure = ek_fft_measure)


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
