from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.field_strength_esmb_fft import FieldStrengthESMBFFTForm
from app.measurements.field_strength_esmb_fft import MeasureFieldStrengthESMBFFT
from app.forms.scheduler_form import SchedulerForm
from app.scheduler import Scheduler
import datetime


blueprint = Blueprint(
    'measurements.field_strength_esmb_fft',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/field_strength_esmb_fft")
def index():
    measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT
    sched_form = SchedulerForm()

    if measure.is_working:
        form = FieldStrengthESMBFFTForm(**measure.config)
    else:
        form = FieldStrengthESMBFFTForm()

    return render_template("measurements/field_strength_esmb_fft/index.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure
                           )


@blueprint.route("/measurements/field_strength_esmb_fft/validate", methods=['POST'])
def validate():
    form = FieldStrengthESMBFFTForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/field_strength_esmb_fft/start_stream", methods=['POST'])
def start_stream():
    form = FieldStrengthESMBFFTForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(int(form.data['avg_time_f']) + 5)
    scheduler.set_measure_data(form)
    scheduler.set_immediate_run_type()
    sched_form = SchedulerForm(data={'run_date': datetime.datetime.now(), 'type': 'date'})
    scheduler.set_schedule_data(sched_form)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    # try:
    #     # print(form.data)
    #     measure.config_equipment(config=form.data)
    #     measure.do_measure()
    # except MeasureException as e:
    #     return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})


@blueprint.route("/measurements/field_strength_esmb_fft/schedule", methods=['POST'])
def schedule():
    measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    chart_form = FieldStrengthESMBFFTForm(prefix='chart_data_')

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(int(chart_form['avg_time_f'])+5)  # TODO mérés időtartamának számítása / becslése
    scheduler.set_measure_data(chart_form)
    scheduler.set_schedule_data(sched_form)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})
